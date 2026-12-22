---
title: "Avunu AI addons"
description: "Addons for MuK's AI and MCP modules on Odoo 19.0."
---

Addons for [MuK's](https://github.com/muk-it/odoo-modules) AI and MCP modules. This
branch holds the Odoo 19.0 modules, built and maintained by
[Avunu LLC](https://avunu.net) for our own client work and published for anyone to use.
The repository sits alongside [OCA/ai](https://github.com/OCA/ai), but its modules build
on MuK's rather than on an OCA module.

## Modules

| Module                              | What it does                                                                                                  | Licence           |
| ----------------------------------- | ------------------------------------------------------------------------------------------------------------- | ----------------- |
| [`muk_mcp_oauth`](muk_mcp_oauth.md) | OAuth 2.1 authorization for the MuK MCP endpoint, so clients that require standard OAuth (Gemini) can connect | AGPL-3.0-or-later |

Each module's README explains why it exists and how it works. The other modules of the
`18.0` branch (`muk_ai_automation_unattended` and `muk_ai_cloudflare_gateway`) are not
ported to 19.0.

## Branches

Each Odoo series has its own branch, and pull requests go to the series they are for:
`19.0` for these modules, `18.0` for the Odoo 18.0 ones. A release is a tag,
`<module>-19.0.x.y.z`, with the module's zip and wheel attached to its GitHub release.

## Install

Requires Odoo 19.0 and a PostgreSQL database. Installing a module pulls in the modules
it depends on (see below), and those must be on your `addons_path` first.

With a plain Odoo checkout, clone this repository on its `19.0` branch and add it to the
addons path:

```sh
git clone --branch 19.0 https://github.com/Avunu/ai-addons.git
odoo-bin --addons-path=odoo/addons,/path/to/ai-addons,<your other addons paths> \
  -d <database> -i muk_mcp_oauth --stop-after-init
```

With [odoo-nix](https://github.com/Avunu/odoo-nix), add the repository from the dev
shell. `odoo module add` accepts an `owner/repo` and a branch, adds it as a submodule,
and the addons path is regenerated from the folders present (run `direnv reload`
afterwards):

```sh
odoo module add Avunu/ai-addons 19.0
```

`muk_mcp` is not an OCA module, so add its repository the same way:
`odoo module add muk-it/odoo-modules 19.0`.

## Dependencies

Each module's `__manifest__.py` is the source of truth. The repository listed is the
19.0 branch.

| Module          | Needs from OCA or others                                                           | Python packages |
| --------------- | ---------------------------------------------------------------------------------- | --------------- |
| `muk_mcp_oauth` | `muk_mcp` ([muk-it/odoo-modules](https://github.com/muk-it/odoo-modules), not OCA) | none            |

`muk_mcp` in turn needs `muk_web_utils`, from the same repository.

## Development

The repository carries its own development environment, built by
[odoo-nix](https://github.com/Avunu/odoo-nix) in addons mode. OCB and the repositories
these modules depend on are flake inputs pinned in `flake.lock`, and the Python
environment is locked in `nix/`. You need Nix with flakes, and optionally direnv.

```sh
git clone --branch 19.0 https://github.com/Avunu/ai-addons.git && cd ai-addons
direnv allow                  # or: nix develop --no-pure-eval
devenv up                     # PostgreSQL, Odoo and Mailpit
odoo db provision             # a database with every module here installed
odoo test muk_mcp_oauth
```

After `nix flake update`, or when a module gains a `depends` or a Python requirement,
run `odoo project relock` and commit `flake.lock` and `nix/`. A new dependency on
another repository also needs its input and an `externalSources` entry in `flake.nix`.
See odoo-nix's
[A repository of addons](https://github.com/Avunu/odoo-nix/blob/main/docs/scaffolding/addons-repository.md).

## Tests

Odoo runs a module's tests when you install or update it with `--test-enable`. Select a
module's tests with a `--test-tags` filter and use a throwaway database:

```sh
odoo-bin -c odoo.conf -d <testdb> -i muk_mcp_oauth \
  --test-enable --test-tags /muk_mcp_oauth --stop-after-init
```

`odoo-nix gate test` runs every module's tests, as CI does.

## Licence

Every module is licensed under the
[GNU Affero General Public License v3.0 or later](https://github.com/Avunu/ai-addons/blob/19.0/LICENSE),
as its `__manifest__.py` also states (`AGPL-3`, Odoo's identifier for version 3).

## Provenance

`muk_mcp_oauth` was written for 18.0 in this repository and ported to 19.0.
