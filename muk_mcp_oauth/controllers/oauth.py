# Copyright 2026 Avunu LLC (avu.nu)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
"""OAuth 2.1 authorization server for the MuK MCP endpoint (``/mcp``).

Clients that need standard OAuth (Gemini among them) do this:

1. ``GET /mcp`` without a token gets a 401 whose ``WWW-Authenticate`` names the
   protected resource metadata (RFC 9728).
2. They read that metadata, then the authorization server metadata (RFC 8414).
3. They register (RFC 7591) and send the user to ``/mcp/oauth/authorize`` with a
   PKCE challenge (S256). The user approves on a consent page.
4. They exchange the single-use code at ``/mcp/oauth/token``.

The access token is a ``muk_mcp.key`` of the approving user, so the existing key
list, scope and revocation in Odoo apply to it.
"""

import base64
import hashlib
import hmac
import json
import logging
import secrets
import time
from datetime import timedelta
from urllib.parse import urlencode, urlsplit

from odoo import fields, http
from odoo.http import request

from ..models.mcp_oauth_client import redirect_uri_is_acceptable

_logger = logging.getLogger(__name__)

CODE_TTL = timedelta(minutes=5)
# Scope of the MCP key an approved client receives: the connect wizard's default.
KEY_SCOPE = "write"


def _sha256_hex(value):
    return hashlib.sha256(value.encode()).hexdigest()


def _pkce_s256(verifier):
    digest = hashlib.sha256(verifier.encode()).digest()
    return base64.urlsafe_b64encode(digest).rstrip(b"=").decode()


def _base_url():
    return request.env["ir.config_parameter"].sudo().get_base_url().rstrip("/")


def _json(data, status=200):
    return request.make_json_response(
        data, status=status, headers=[("Cache-Control", "no-store")]
    )


def _oauth_error(error, description, status=400):
    return _json({"error": error, "error_description": description}, status)


def _request_body(**kw):
    """Merge the JSON body (when sent) with the form and query arguments."""
    try:
        data = request.get_json_data()
    except ValueError:
        data = None
    return {**kw, **(data if isinstance(data, dict) else {})}


def _with_query(uri, params):
    separator = "&" if urlsplit(uri).query else "?"
    return uri + separator + urlencode({k: v for k, v in params.items() if v})


class McpOAuthController(http.Controller):
    # ----------------------------------------------------------
    # Metadata
    # ----------------------------------------------------------

    @http.route(
        [
            "/.well-known/oauth-protected-resource",
            "/.well-known/oauth-protected-resource/mcp",
        ],
        type="http",
        auth="none",
        methods=["GET"],
        cors="*",
        csrf=False,
    )
    def protected_resource_metadata(self, **kw):
        base = _base_url()
        return _json(
            {
                "resource": f"{base}/mcp",
                "authorization_servers": [base],
                "bearer_methods_supported": ["header"],
                "resource_name": "Odoo MCP",
            }
        )

    @http.route(
        [
            "/.well-known/oauth-authorization-server",
            "/.well-known/oauth-authorization-server/mcp",
            "/mcp/.well-known/oauth-authorization-server",
        ],
        type="http",
        auth="none",
        methods=["GET"],
        cors="*",
        csrf=False,
    )
    def authorization_server_metadata(self, **kw):
        base = _base_url()
        return _json(
            {
                "issuer": base,
                "authorization_endpoint": f"{base}/mcp/oauth/authorize",
                "token_endpoint": f"{base}/mcp/oauth/token",
                "registration_endpoint": f"{base}/mcp/oauth/register",
                "response_types_supported": ["code"],
                "grant_types_supported": ["authorization_code"],
                "code_challenge_methods_supported": ["S256"],
                "token_endpoint_auth_methods_supported": ["none"],
            }
        )

    # ----------------------------------------------------------
    # Dynamic client registration (RFC 7591)
    # ----------------------------------------------------------

    @http.route(
        "/mcp/oauth/register",
        type="http",
        auth="none",
        methods=["POST"],
        cors="*",
        csrf=False,
        readonly=False,
    )
    def register(self, **kw):
        body = _request_body(**kw)
        uris = body.get("redirect_uris")
        if (
            not isinstance(uris, list)
            or not uris
            or not all(
                isinstance(u, str) and redirect_uri_is_acceptable(u) for u in uris
            )
        ):
            return _oauth_error(
                "invalid_redirect_uri",
                "redirect_uris must be https or loopback http URIs.",
            )
        name = str(body.get("client_name") or "MCP client")[:128]
        client = (
            request.env["muk.mcp.oauth.client"]
            .sudo()
            .create(
                {
                    "name": name,
                    "client_id": secrets.token_urlsafe(24),
                    "redirect_uris": json.dumps(uris),
                }
            )
        )
        return _json(
            {
                "client_id": client.client_id,
                "client_id_issued_at": int(time.time()),
                "client_name": name,
                "redirect_uris": uris,
                "grant_types": ["authorization_code"],
                "response_types": ["code"],
                "token_endpoint_auth_method": "none",
            },
            status=201,
        )

    # ----------------------------------------------------------
    # Authorization (consent) and token exchange
    # ----------------------------------------------------------

    @http.route(
        "/mcp/oauth/authorize",
        type="http",
        auth="user",
        methods=["GET", "POST"],
        # The consent page uses web.login_layout, which Website replaces with
        # website.layout. That layout only renders on a website route.
        website=True,
        readonly=False,
    )
    def authorize(self, **kw):
        client_id = kw.get("client_id") or ""
        client = (
            request.env["muk.mcp.oauth.client"]
            .sudo()
            .search([("client_id", "=", client_id)], limit=1)
        )
        redirect_uri = kw.get("redirect_uri") or ""
        # Until the redirect URI is known to belong to the client, never redirect.
        if not client or not client._allows_redirect_uri(redirect_uri):
            response = request.make_response(
                "Unknown client or redirect URI.",
                headers=[("Content-Type", "text/plain")],
            )
            response.status_code = 400
            return response

        state = kw.get("state") or ""
        error = None
        if kw.get("response_type") != "code":
            error = (
                "unsupported_response_type",
                "Only response_type=code is supported.",
            )
        elif not kw.get("code_challenge") or kw.get("code_challenge_method") != "S256":
            error = (
                "invalid_request",
                "PKCE with code_challenge_method=S256 is required.",
            )
        if error:
            return request.redirect(
                _with_query(
                    redirect_uri,
                    {"error": error[0], "error_description": error[1], "state": state},
                ),
                303,
                local=False,
            )

        if request.httprequest.method == "GET":
            params = {
                key: kw.get(key) or ""
                for key in (
                    "client_id",
                    "redirect_uri",
                    "response_type",
                    "state",
                    "code_challenge",
                    "code_challenge_method",
                    "scope",
                    "resource",
                )
            }
            return request.render(
                "muk_mcp_oauth.consent",
                {
                    "client_name": client.name,
                    "user_name": request.env.user.name,
                    "redirect_host": urlsplit(redirect_uri).netloc
                    or urlsplit(redirect_uri).scheme,
                    "csrf_token": request.csrf_token(),
                    "params": params,
                },
            )

        if kw.get("decision") != "allow":
            return request.redirect(
                _with_query(
                    redirect_uri,
                    {
                        "error": "access_denied",
                        "error_description": "The user denied the request.",
                        "state": state,
                    },
                ),
                303,
                local=False,
            )

        code = secrets.token_urlsafe(32)
        codes = request.env["muk.mcp.oauth.code"].sudo()
        codes.search(
            [("expires_at", "<", fields.Datetime.now() - timedelta(days=1))]
        ).unlink()
        codes.create(
            {
                "code_hash": _sha256_hex(code),
                "client_id": client.client_id,
                "user_id": request.env.user.id,
                "redirect_uri": redirect_uri,
                "code_challenge": kw["code_challenge"],
                "expires_at": fields.Datetime.now() + CODE_TTL,
                "used": False,
            }
        )
        return request.redirect(
            _with_query(redirect_uri, {"code": code, "state": state}),
            303,
            local=False,
        )

    @http.route(
        "/mcp/oauth/token",
        type="http",
        auth="none",
        methods=["POST"],
        cors="*",
        csrf=False,
        readonly=False,
    )
    def token(self, **kw):
        body = _request_body(**kw)
        if body.get("grant_type") != "authorization_code":
            return _oauth_error(
                "unsupported_grant_type",
                "Only grant_type=authorization_code is supported.",
            )
        client_id = str(body.get("client_id") or "")
        code = str(body.get("code") or "")
        verifier = str(body.get("code_verifier") or "")
        codes = request.env["muk.mcp.oauth.code"].sudo()
        record = (
            codes.search(
                [("code_hash", "=", _sha256_hex(code)), ("client_id", "=", client_id)],
                limit=1,
            )
            if code and client_id
            else codes
        )
        if (
            not record
            or not verifier
            or record.expires_at < fields.Datetime.now()
            or record.redirect_uri != body.get("redirect_uri")
            or not hmac.compare_digest(_pkce_s256(verifier), record.code_challenge)
        ):
            return _oauth_error(
                "invalid_grant",
                "The authorization code is invalid, expired or already used.",
            )
        # Redeem atomically: of two concurrent exchanges only one may succeed.
        codes.env.cr.execute(
            f"UPDATE {record._table} SET used = TRUE WHERE id = %s AND used = FALSE",
            (record.id,),
        )
        if codes.env.cr.rowcount != 1:
            return _oauth_error(
                "invalid_grant",
                "The authorization code is invalid, expired or already used.",
            )
        client = (
            request.env["muk.mcp.oauth.client"]
            .sudo()
            .search([("client_id", "=", client_id)], limit=1)
        )
        key = (
            request.env["muk_mcp.key"]
            .with_user(record.user_id)
            .generate_playground_key(f"{client.name} (OAuth)"[:64], KEY_SCOPE)
        )
        _logger.info(
            "Issued an MCP key for user %s to OAuth client %s.",
            record.user_id.id,
            client.id,
        )
        return _json({"access_token": key["plaintext"], "token_type": "Bearer"})
