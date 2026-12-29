<!-- odoo-nix:begin header -->

<div align="center">

<img src="muk_mcp_oauth/static/description/icon.png" width="80" alt="">

# Avunu AI addons

OAuth for the MuK MCP endpoint in Odoo

[![CI](https://github.com/Avunu/ai-addons/actions/workflows/ci.yml/badge.svg?branch=19.0)](https://github.com/Avunu/ai-addons/actions/workflows/ci.yml)
[![License: AGPL-3](https://img.shields.io/badge/license-AGPL--3-blue)](LICENSE)
[![Odoo 19.0](https://img.shields.io/badge/Odoo-19.0-blue)](https://github.com/odoo/odoo/tree/19.0)
[![Documentation](https://img.shields.io/badge/docs-docs.avunu.net-blue)](https://docs.avunu.net/ai-addons/)

</div>

<!-- odoo-nix:end header -->

## Overview

This repository extends MuK MCP (`muk_mcp`, from [muk-it/odoo-modules](https://github.com/muk-it/odoo-modules)).

MuK's repository is not part of OCA, so a project built with odoo-nix adds it from the dev shell:

```sh
odoo module add muk-it/odoo-modules 19.0
```

<!-- odoo-nix:begin addons -->

## Addons

### [MuK MCP OAuth](muk_mcp_oauth/README.md)

`muk_mcp_oauth`

OAuth 2.1 authorization for the MuK MCP endpoint (`/mcp`). Clients that require standard
OAuth, such as Gemini, can then connect. Bearer keys keep working as before.

<!-- odoo-nix:end addons -->

<!-- odoo-nix:begin installation -->

## Installation

In a project built with [odoo-nix](https://github.com/Avunu/odoo-nix):

```sh
odoo module add Avunu/ai-addons 19.0-release
```

Anywhere else, clone the repository and add it to your `addons_path`:

```sh
git clone --branch 19.0-release https://github.com/Avunu/ai-addons.git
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
odoo test muk_mcp_oauth
```

Pull requests go to `19.0`. The managed files, checks and release flow are described in the [standards documentation](https://docs.avunu.net/odoo-nix/docs/standards/).

<!-- odoo-nix:end development -->

<!-- odoo-nix:begin license -->

## License

AGPL-3, Copyright (c) Avunu LLC → [LICENSE](LICENSE)

<!-- odoo-nix:end license -->
