# Copyright 2026 Avunu LLC (avu.nu)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
from odoo import fields, models


class IrActionsServer(models.Model):
    _inherit = "ir.actions.server"

    agent_unattended = fields.Boolean(
        string="Unattended",
        help="Nobody watches the chats this action starts, as when an automation "
        "rule or a scheduled action runs it. The agent then never stops to ask a "
        "question, which nobody would answer, and never waits for approval of a "
        "write: it writes what its agent's tools allow, so keep those to what it "
        "may change on its own.",
    )
