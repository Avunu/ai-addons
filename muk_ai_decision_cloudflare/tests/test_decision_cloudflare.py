# Copyright 2026 Avunu LLC (avu.nu)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
from unittest.mock import Mock, patch

from odoo.exceptions import UserError
from odoo.tests import TransactionCase, tagged

from odoo.addons.muk_ai.providers.base import ProviderBase

ANSWER = {
    "model": "clef-2",
    "answers": {"ok": {"type": "noul", "noul": 0.9}},
    "usage": {"input_tokens": 1000, "output_tokens": 0},
}
QUESTIONS = {"ok": {"type": "noul", "instructions": "Is it ok?"}}


@tagged("post_install", "-at_install")
class TestDecisionCloudflare(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.env["muk_ai.provider"].search([]).active = False
        cls.provider = cls.env["muk_ai.provider"].create(
            {
                "name": "cloudflare",
                "code": "decision-test",
                "cloudflare_account_id": "acct123",
                "cloudflare_api_token": "workers-ai-token",
                "cloudflare_gateway_id": "shop",
            }
        )
        cls.provider._ensure_cloudflare_decision_model()

    def _decide(self, payload, ok=True, status=200):
        response = Mock(ok=ok, status_code=status, text="nope", headers={})
        response.json.return_value = payload
        session = Mock()
        session.post.return_value = response
        with patch.object(ProviderBase, "_http_session", lambda *a: session):
            return self.env["muk_ai.decision"]._decide("text", QUESTIONS), session

    def test_the_default_model_is_added_once(self):
        model = self.provider.default_decision_model_id
        self.assertEqual(model.technical_name, "@cf/cloudflare/clef-2")
        self.provider._ensure_cloudflare_decision_model()
        self.assertEqual(
            self.env["muk_ai.model"].search_count(
                [("provider_id", "=", self.provider.id), ("modality", "=", "decision")]
            ),
            1,
        )

    def test_a_chosen_default_is_kept(self):
        other = self.provider.default_decision_model_id.copy(
            {"technical_name": "@cf/cloudflare/clef"}
        )
        self.provider.default_decision_model_id = other
        self.provider._ensure_cloudflare_decision_model()
        self.assertEqual(self.provider.default_decision_model_id, other)

    def test_a_decision_goes_to_the_run_route(self):
        # Bare, as the model's schema has it, and wrapped, as the REST API does.
        for payload in (ANSWER, {"success": True, "errors": [], "result": ANSWER}):
            result, session = self._decide(payload)
            self.assertEqual(result["answers"]["ok"]["noul"], 0.9)
            (url,), kwargs = session.post.call_args
            self.assertEqual(
                url,
                "https://api.cloudflare.com/client/v4/accounts/acct123/ai/run/"
                "@cf/cloudflare/clef-2",
            )
            self.assertEqual(kwargs["json"]["model"], "clef-2")
            self.assertEqual(kwargs["json"]["questions"], QUESTIONS)
            self.assertEqual(
                kwargs["headers"]["Authorization"], "Bearer workers-ai-token"
            )
            self.assertEqual(kwargs["headers"]["cf-aig-gateway-id"], "shop")
        log = self.env["muk_ai.decision.log"].browse(result["log_id"])
        self.assertAlmostEqual(log.total_cost, 0.00024)

    def test_an_error_or_no_answers_is_a_user_error(self):
        with self.assertRaises(UserError):
            self._decide({}, ok=False, status=400)
        with self.assertRaises(UserError):
            self._decide({"success": True, "result": {}})
