from odoo.addons.muk_ai_decision.providers import REGISTRY

from .decision import CloudflareDecisionProvider

REGISTRY[CloudflareDecisionProvider.name] = CloudflareDecisionProvider
