# Copyright 2026 Avunu LLC (avu.nu)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).

import base64
import hashlib
import json
import re
import secrets
from urllib.parse import parse_qs, urlencode, urlsplit

from odoo.tests import HttpCase, tagged
from odoo.tests.common import new_test_user

REDIRECT_URI = "https://client.example/callback"
PASSWORD = "mcp-oauth-test-password"
MCP_INITIALIZE = {
    "jsonrpc": "2.0",
    "id": 1,
    "method": "initialize",
    "params": {
        "protocolVersion": "2025-06-18",
        "capabilities": {},
        "clientInfo": {"name": "test", "version": "0"},
    },
}


@tagged("post_install", "-at_install")
class TestMcpOAuth(HttpCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.user = new_test_user(
            cls.env,
            login="mcp_oauth_user",
            password=PASSWORD,
            groups="base.group_user",
        )

    # ----------------------------------------------------------
    # Helper
    # ----------------------------------------------------------

    @staticmethod
    def _pkce():
        verifier = secrets.token_urlsafe(48)
        digest = hashlib.sha256(verifier.encode()).digest()
        return verifier, base64.urlsafe_b64encode(digest).rstrip(b"=").decode()

    def _register(self):
        response = self.url_open(
            "/mcp/oauth/register",
            data=json.dumps({"client_name": "Gemini", "redirect_uris": [REDIRECT_URI]}),
            headers={"Content-Type": "application/json"},
        )
        self.assertEqual(response.status_code, 201)
        return response.json()["client_id"]

    @staticmethod
    def _consent_url(client_id, challenge):
        query = urlencode(
            {
                "client_id": client_id,
                "redirect_uri": REDIRECT_URI,
                "response_type": "code",
                "state": "xyz",
                "code_challenge": challenge,
                "code_challenge_method": "S256",
            }
        )
        return f"/mcp/oauth/authorize?{query}"

    def _authorize(self, client_id, challenge, decision="allow"):
        """Log in, show the consent page and submit the decision.

        Returns the redirect response of the submitted decision.
        """
        self.authenticate("mcp_oauth_user", PASSWORD)
        consent = self.url_open(self._consent_url(client_id, challenge))
        self.assertEqual(consent.status_code, 200)
        hidden = dict(
            re.findall(
                r'<input type="hidden" name="([^"]+)" value="([^"]*)"', consent.text
            )
        )
        self.assertIn("csrf_token", hidden)
        return self.url_open(
            "/mcp/oauth/authorize",
            data={**hidden, "decision": decision},
            allow_redirects=False,
        )

    def _exchange(self, client_id, code, verifier):
        return self.url_open(
            "/mcp/oauth/token",
            data={
                "grant_type": "authorization_code",
                "code": code,
                "client_id": client_id,
                "redirect_uri": REDIRECT_URI,
                "code_verifier": verifier,
            },
        )

    def _mcp(self, token):
        return self.url_open(
            "/mcp",
            data=json.dumps(MCP_INITIALIZE),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {token}",
            },
        )

    # ----------------------------------------------------------
    # Tests
    # ----------------------------------------------------------

    def test_unauthenticated_mcp_challenge_names_resource_metadata(self):
        response = self.url_open(
            "/mcp",
            data=json.dumps(MCP_INITIALIZE),
            headers={"Content-Type": "application/json"},
        )
        self.assertEqual(response.status_code, 401)
        self.assertIn("resource_metadata=", response.headers["WWW-Authenticate"])
        self.assertIn(
            "/.well-known/oauth-protected-resource/mcp",
            response.headers["WWW-Authenticate"],
        )

    def test_metadata_documents(self):
        resource = self.url_open("/.well-known/oauth-protected-resource/mcp").json()
        self.assertTrue(resource["resource"].endswith("/mcp"))
        self.assertEqual(resource["authorization_servers"], [resource["resource"][:-4]])

        server = self.url_open("/.well-known/oauth-authorization-server").json()
        self.assertEqual(server["issuer"], resource["authorization_servers"][0])
        self.assertEqual(server["code_challenge_methods_supported"], ["S256"])
        self.assertTrue(server["registration_endpoint"].endswith("/mcp/oauth/register"))

    def test_register_rejects_plain_http_redirect(self):
        response = self.url_open(
            "/mcp/oauth/register",
            data=json.dumps({"redirect_uris": ["http://client.example/cb"]}),
            headers={"Content-Type": "application/json"},
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["error"], "invalid_redirect_uri")

    def test_full_flow_issues_working_mcp_token(self):
        client_id = self._register()
        verifier, challenge = self._pkce()

        redirect = self._authorize(client_id, challenge)
        self.assertEqual(redirect.status_code, 303)
        location = urlsplit(redirect.headers["Location"])
        self.assertEqual(
            f"{location.scheme}://{location.netloc}{location.path}", REDIRECT_URI
        )
        query = parse_qs(location.query)
        self.assertEqual(query["state"], ["xyz"])

        token = self._exchange(client_id, query["code"][0], verifier)
        self.assertEqual(token.status_code, 200)
        access_token = token.json()["access_token"]

        self.logout()
        self.assertEqual(self._mcp(access_token).status_code, 200)

    def test_wrong_verifier_and_code_reuse_are_rejected(self):
        client_id = self._register()
        verifier, challenge = self._pkce()
        query = parse_qs(
            urlsplit(self._authorize(client_id, challenge).headers["Location"]).query
        )
        code = query["code"][0]

        # A wrong verifier is refused and does not consume the code.
        wrong = self._exchange(client_id, code, verifier + "x")
        self.assertEqual(wrong.status_code, 400)
        self.assertEqual(wrong.json()["error"], "invalid_grant")

        first = self._exchange(client_id, code, verifier)
        self.assertEqual(first.status_code, 200)
        replay = self._exchange(client_id, code, verifier)
        self.assertEqual(replay.status_code, 400)
        self.assertEqual(replay.json()["error"], "invalid_grant")

    def test_denied_consent_redirects_with_access_denied(self):
        client_id = self._register()
        _verifier, challenge = self._pkce()
        redirect = self._authorize(client_id, challenge, decision="deny")
        query = parse_qs(urlsplit(redirect.headers["Location"]).query)
        self.assertEqual(query["error"], ["access_denied"])
        self.assertNotIn("code", query)

    def test_consent_form_is_not_a_login_form(self):
        # web's login widget disables the first submit button of any
        # oe_login_form while it submits, and browsers then drop that button's
        # value: Allow would arrive as a Deny. The consent form must not carry
        # that class. Posting decision=allow directly (as _authorize does) never
        # runs that script, so this check is what guards the browser path.
        client_id = self._register()
        _verifier, challenge = self._pkce()
        self.authenticate("mcp_oauth_user", PASSWORD)
        consent = self.url_open(self._consent_url(client_id, challenge))
        self.assertEqual(consent.status_code, 200)
        form = re.search(r'<form[^>]*action="/mcp/oauth/authorize"[^>]*>', consent.text)
        self.assertIsNotNone(form)
        self.assertNotIn("oe_login_form", form.group(0))
        self.assertRegex(consent.text, r'name="decision"\s+value="allow"')

    def test_consent_route_is_a_website_route(self):
        # With Website installed, web.login_layout renders website.layout, which
        # raises KeyError: 'website' on any other route. Website is not a
        # dependency, so the other tests only catch that where it is installed.
        routing = next(
            rule.endpoint.routing
            for rule in self.env["ir.http"].routing_map().iter_rules()
            if rule.rule == "/mcp/oauth/authorize"
        )
        self.assertTrue(routing.get("website"))

    def test_unknown_client_never_redirects(self):
        self.authenticate("mcp_oauth_user", PASSWORD)
        response = self.url_open(
            "/mcp/oauth/authorize?"
            + urlencode(
                {
                    "client_id": "not-registered",
                    "redirect_uri": REDIRECT_URI,
                    "response_type": "code",
                    "code_challenge": "x",
                    "code_challenge_method": "S256",
                }
            ),
            allow_redirects=False,
        )
        self.assertEqual(response.status_code, 400)
        self.assertNotIn("Location", response.headers)
