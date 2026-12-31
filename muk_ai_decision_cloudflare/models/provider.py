# Copyright 2026 Avunu LLC (avu.nu)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
from odoo import models

# Cloudflare's model search does not say which models answer decisions, so the
# current one is named here, with its price: input tokens only.
# https://developers.cloudflare.com/workers-ai/models/clef-2/
DECISION_MODEL = {
    "name": "Clef 2",
    "technical_name": "@cf/cloudflare/clef-2",
    "modality": "decision",
    "input_rate": 0.24,
    "output_rate": 0.0,
    "currency": "USD",
}


class AIProvider(models.Model):
    _inherit = "muk_ai.provider"

    def action_fetch_cloudflare_models(self) -> dict:
        action = super().action_fetch_cloudflare_models()
        self._ensure_cloudflare_decision_model()
        return action

    def _ensure_cloudflare_decision_model(self) -> None:
        """Add Clef to the Cloudflare providers among these, as their default
        decision model unless they have one."""
        models_env = self.env["muk_ai.model"].with_context(active_test=False)
        for provider in self.filtered(lambda p: p.name == "cloudflare"):
            model = models_env.search(
                [
                    ("provider_id", "=", provider.id),
                    ("technical_name", "=", DECISION_MODEL["technical_name"]),
                    ("modality", "=", "decision"),
                ],
                limit=1,
            ) or models_env.create({**DECISION_MODEL, "provider_id": provider.id})
            if not provider.default_decision_model_id and model.active:
                provider.default_decision_model_id = model
