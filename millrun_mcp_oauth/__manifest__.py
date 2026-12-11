# Copyright 2026 Avunu LLC (avu.nu)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
{
    "name": "Millrun MCP OAuth",
    "summary": "OAuth 2.1 authorization for the MuK MCP endpoint, so clients that "
    "require standard OAuth (Gemini) can connect.",
    "version": "18.0.1.0.0",
    "category": "Tools/API",
    "author": "Avunu LLC",
    "website": "https://github.com/Avunu/ai-addons",
    "license": "AGPL-3",
    "depends": ["muk_mcp"],
    "data": [
        "security/ir.model.access.csv",
        "views/consent.xml",
    ],
    "installable": True,
}
