# Copyright 2026 Avunu LLC (avu.nu)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).

import json
from urllib.parse import urlsplit

from odoo import fields, models


class McpOauthClient(models.Model):
    """A client that registered itself through dynamic registration (RFC 7591)."""

    _name = "millrun.mcp.oauth.client"
    _description = "MCP OAuth Client"
    _order = "id desc"

    name = fields.Char(required=True, readonly=True)
    client_id = fields.Char(required=True, readonly=True, copy=False, index=True)
    redirect_uris = fields.Text(
        required=True,
        readonly=True,
        help="JSON list of the redirect URIs the client registered.",
    )

    _sql_constraints = [
        ("client_id_unique", "unique(client_id)", "The client ID must be unique."),
    ]

    def _allows_redirect_uri(self, uri):
        self.ensure_one()
        return uri in json.loads(self.redirect_uris or "[]")


def redirect_uri_is_acceptable(uri):
    """Accept https, loopback http (RFC 8252) and app schemes; refuse the rest."""
    parts = urlsplit(uri)
    if parts.fragment or not parts.scheme:
        return False
    if parts.scheme == "https":
        return bool(parts.netloc)
    if parts.scheme == "http":
        return parts.hostname in ("localhost", "127.0.0.1", "::1")
    return parts.scheme not in ("javascript", "data", "file", "vbscript")
