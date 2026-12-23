# Copyright 2026 Avunu LLC (avu.nu)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
from __future__ import annotations

import time

import requests

from odoo.addons.muk_ai_decision.providers.base import elapsed_ms
from odoo.addons.muk_ai_decision.providers.systemone import (
    MAX_RETRIES,
    RETRY_STATUS,
    SystemOneDecisionProvider,
    retry_delay,
)


class CloudflareDecisionProvider(SystemOneDecisionProvider):
    """Clef, Cloudflare's decision models, on Workers AI.

    Clef reads and answers the System One API's bodies, but on Workers AI's run
    route: one URL per model (``…/ai/run/@cf/cloudflare/clef-2``), with the
    model's short name (``clef-2``) in the body. The token and the AI Gateway
    header are the ones the provider's chats use.
    """

    name = "cloudflare"

    def _outcome(self, response):
        """The System One answer, out of the ``result`` that Cloudflare's REST API
        wraps a response in."""
        if isinstance(response, Exception) or not response.ok:
            return super()._outcome(response)
        try:
            payload = response.json()
        except ValueError as error:
            return self._error(error)
        if isinstance(payload, dict) and isinstance(payload.get("result"), dict):
            payload = payload["result"]
        if isinstance(payload, dict) and isinstance(payload.get("answers"), dict):
            return payload
        return self._error(self.provider.env._("no answers returned"))

    def decide_many(self, model: str, states: list, questions: dict) -> list[tuple]:
        """POST each state to the model's run route, retrying a busy server."""
        # api_url is the chat's OpenAI-compatible base, …/accounts/<id>/ai/v1
        url = f"{self.client.api_url.removesuffix('/v1')}/run/{model}"
        headers = self.client.headers()
        timeout = self.provider.request_timeout
        session = self.client._http_session()
        short_name = model.rsplit("/", 1)[-1]

        def post(state) -> tuple:
            started = time.monotonic()
            body = {"model": short_name, "state": state, "questions": questions}
            for attempt in range(MAX_RETRIES + 1):
                try:
                    response = session.post(
                        url, headers=headers, json=body, timeout=timeout
                    )
                except requests.RequestException as error:
                    return error, elapsed_ms(started)
                if response.status_code not in RETRY_STATUS or attempt == MAX_RETRIES:
                    break
                time.sleep(retry_delay(response, attempt))
            return response, elapsed_ms(started)

        return [
            (self._outcome(response), duration)
            for response, duration in self._run_parallel(post, states)
        ]
