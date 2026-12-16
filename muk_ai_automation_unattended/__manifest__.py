# Copyright 2026 Avunu LLC (avu.nu)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
{
    "name": "MuK AI - Unattended Agent Actions",
    "summary": "Let an AI agent action run with nobody watching: it never stops "
    "to ask a question or to wait for approval.",
    "version": "18.0.1.0.0",
    "category": "Productivity",
    "author": "Avunu LLC",
    "website": "https://github.com/Avunu/ai-addons",
    "license": "AGPL-3",
    "installable": True,
    "depends": [
        # ir.actions.server's ai_agent state, muk_ai.session.action_server_id
        "muk_ai_automation",
    ],
    "data": [
        "views/ir_actions_server_views.xml",
    ],
}
