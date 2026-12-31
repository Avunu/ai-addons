# Copyright 2026 Avunu LLC (avu.nu)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
from odoo import models


class AISession(models.Model):
    _inherit = "muk_ai.session"

    def _agent_action_unattended(self):
        """Whether an unattended agent action started this chat."""
        return bool(self.sudo().action_server_id.agent_unattended)

    def _can_ask_user(self):
        """A question in a chat nobody watches would never be answered: the
        dispatcher refuses the call and the agent goes on."""
        if self._agent_action_unattended():
            return False
        return super()._can_ask_user()

    def _effective_approval_mode(self):
        """A chat nobody watches would wait for approval forever."""
        if self._agent_action_unattended():
            return "off"
        return super()._effective_approval_mode()
