# Copyright 2026 Avunu LLC (avu.nu)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
from odoo.tests import tagged

from odoo.addons.muk_ai_automation.tests.common import (
    AutomationTestCommon,
    text_payload,
    tool_payload,
)


@tagged("post_install", "-at_install")
class TestUnattended(AutomationTestCommon):
    def _chat(self, *, unattended, payloads):
        action = self._make_action(
            agent_dispatch_mode="per_record",
            agent_record_domain=self._domain_for(self.partners[0]),
            agent_unattended=unattended,
        )
        with self._mock_responses(payloads):
            action.run()
        return self._sessions_of(action)

    def test_an_unattended_chat_goes_on_without_an_answer(self):
        question = tool_payload("ask_user", {"question": "Which address is right?"})

        attended = self._chat(
            unattended=False, payloads=[question, text_payload("done")]
        )
        unattended = self._chat(
            unattended=True, payloads=[question, text_payload("done")]
        )

        self.assertEqual(attended.state, "waiting")
        self.assertEqual(unattended.state, "done")
        self.assertFalse(unattended.pending_ask)

    def test_an_unattended_chat_never_waits_for_approval(self):
        self.agent.approval_mode = "ask"

        attended = self._chat(unattended=False, payloads=[text_payload()])
        unattended = self._chat(unattended=True, payloads=[text_payload()])

        self.assertEqual(attended._effective_approval_mode(), "ask")
        self.assertEqual(unattended._effective_approval_mode(), "off")

    def test_a_chat_started_by_hand_can_still_ask(self):
        chat = self.env["muk_ai.session"].create(
            {"name": "By hand", "agent_id": self.agent.id}
        )

        self.assertTrue(chat._can_ask_user())
        self.assertEqual(chat._effective_approval_mode(), "ask")
