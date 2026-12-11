# Copyright 2026 Avunu LLC (avu.nu)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).

from odoo import fields, models


class McpOauthCode(models.Model):
    """A single-use authorization code, stored hashed, until it is exchanged."""

    _name = "millrun.mcp.oauth.code"
    _description = "MCP OAuth Authorization Code"

    code_hash = fields.Char(required=True, readonly=True, index=True)
    client_id = fields.Char(required=True, readonly=True)
    user_id = fields.Many2one(
        "res.users", required=True, readonly=True, ondelete="cascade"
    )
    redirect_uri = fields.Char(required=True, readonly=True)
    code_challenge = fields.Char(required=True, readonly=True)
    expires_at = fields.Datetime(required=True, readonly=True)
    used = fields.Boolean(readonly=True, default=False)
