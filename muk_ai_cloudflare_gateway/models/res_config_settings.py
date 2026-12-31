# Copyright 2026 Avunu LLC (avu.nu)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    ai_search_url = fields.Char(
        help="Base URL of the self-hosted instance, e.g. http://searxng:8080. For "
        "Cloudflare Web Search, your Cloudflare account id, optionally followed by "
        "/<gateway id> (else the account's default gateway). The vendor APIs "
        "answer at their own endpoint and ignore this value.",
    )
