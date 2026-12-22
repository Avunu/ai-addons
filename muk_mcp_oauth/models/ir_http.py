# Copyright 2026 Avunu LLC (avu.nu)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).

from werkzeug.datastructures import WWWAuthenticate

from odoo import models
from odoo.http import request


class IrHttp(models.AbstractModel):
    _inherit = "ir.http"

    @classmethod
    def _get_mcp_challenge(cls, token):
        """Point an unauthenticated MCP client at the protected resource metadata.

        RFC 9728 clients follow ``resource_metadata`` to find the authorization
        server. A bare ``Bearer`` challenge gives them nothing to follow.
        """
        base = request.env["ir.config_parameter"].sudo().get_base_url().rstrip("/")
        return WWWAuthenticate(
            "Bearer",
            {"resource_metadata": f"{base}/.well-known/oauth-protected-resource/mcp"},
        )
