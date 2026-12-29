<!-- odoo-nix:begin header -->

<div align="center">

<img src="muk_ai_automation_unattended/static/description/icon.png" width="80" alt="">

# Avunu AI addons

Cloudflare models, unattended agents and OAuth for MuK AI in Odoo

[![CI](https://github.com/Avunu/ai-addons/actions/workflows/ci.yml/badge.svg?branch=18.0)](https://github.com/Avunu/ai-addons/actions/workflows/ci.yml)
[![License: AGPL-3](https://img.shields.io/badge/license-AGPL--3-blue)](LICENSE)
[![Odoo 18.0](https://img.shields.io/badge/Odoo-18.0-blue)](https://github.com/odoo/odoo/tree/18.0)
[![Documentation](https://img.shields.io/badge/docs-docs.avunu.net-blue)](https://docs.avunu.net/ai-addons/)

</div>

<!-- odoo-nix:end header -->

## Overview

These addons extend MuK AI (`muk_ai`, from [muk-it/odoo-modules](https://github.com/muk-it/odoo-modules)). They run its chats and decisions on Cloudflare Workers AI, let agent actions work unattended, and open its MCP endpoint to clients that need standard OAuth.

MuK's repository is not part of OCA, so a project built with odoo-nix adds it from the dev shell:

```sh
odoo module add muk-it/odoo-modules 18.0
```

<!-- odoo-nix:begin addons -->

## Addons

### [MuK AI - Unattended Agent Actions](muk_ai_automation_unattended/README.md)

`muk_ai_automation_unattended`

Adds **Unattended** to MuK AI's _Run AI Agent_ server actions. A chat such an action
starts never stops to ask a question and never waits for a write to be approved.

### [MuK AI - Cloudflare AI Gateway Provider](muk_ai_cloudflare_gateway/README.md)

`muk_ai_cloudflare_gateway`

Adds Cloudflare Workers AI as a selectable provider in **MuK AI > Configuration >
Providers**, optionally routed through a Cloudflare AI Gateway so usage is
tracked/billed under a named gateway.

### [MuK AI - Cloudflare Decision Models](muk_ai_decision_cloudflare/README.md)

`muk_ai_decision_cloudflare`

Lets MuK AI's decisions (`muk_ai_decision`) be answered by
[Clef](https://developers.cloudflare.com/workers-ai/models/clef-2/), Cloudflare's
decision models on Workers AI, through the Cloudflare provider of
`muk_ai_cloudflare_gateway`: one account, token and gateway for chats, web search and
decisions.

### [MuK MCP OAuth](muk_mcp_oauth/README.md)

`muk_mcp_oauth`

OAuth 2.1 authorization for the MuK MCP endpoint (`/mcp`). Clients that require standard
OAuth, such as Gemini, can then connect. Bearer keys keep working as before.

<!-- odoo-nix:end addons -->

<!-- odoo-nix:begin installation -->

## Installation

In a project built with [odoo-nix](https://github.com/Avunu/odoo-nix):

```sh
odoo module add Avunu/ai-addons 18.0-release
```

Anywhere else, clone the repository and add it to your `addons_path`:

```sh
git clone --branch 18.0-release https://github.com/Avunu/ai-addons.git
```

Each addon is also a zip and a wheel on the [releases page](https://github.com/Avunu/ai-addons/releases).

The addons build on others from [muk-it/odoo-modules](https://github.com/muk-it/odoo-modules). Each addon's `__manifest__.py` lists what it needs.

<!-- odoo-nix:end installation -->

<!-- odoo-nix:begin support -->

## Support

- Documentation: [docs.avunu.net/ai-addons/](https://docs.avunu.net/ai-addons/)
- Bug reports and questions: [GitHub issues](https://github.com/Avunu/ai-addons/issues)
- E-mail: <mail@avu.nu>

<!-- odoo-nix:end support -->

<!-- odoo-nix:begin development -->

## Development

```sh
direnv allow         # or: nix develop --no-pure-eval
devenv up            # PostgreSQL, Odoo and Mailpit
odoo db provision    # a database with every addon here installed
odoo test muk_ai_automation_unattended
```

Pull requests go to `18.0`. The managed files, checks and release flow are described in the [standards documentation](https://docs.avunu.net/odoo-nix/docs/standards/).

<!-- odoo-nix:end development -->

<!-- odoo-nix:begin license -->

## License

AGPL-3, Copyright (c) Avunu LLC → [LICENSE](LICENSE)

<!-- odoo-nix:end license -->
