# MuK MCP OAuth

OAuth 2.1 authorization for the MuK MCP endpoint (`/mcp`). Clients that require standard
OAuth, such as Gemini, can then connect. Bearer keys keep working as before.

MuK sells an addon with the same technical name, `muk_mcp_oauth`. Odoo loads only one of
the two, so never put both on the same `addons_path`. The **MCP OAuth** switch in
`muk_mcp`'s settings installs or uninstalls whichever one is there.

## Endpoints

| Path                                                                                              | Purpose                                           |
| ------------------------------------------------------------------------------------------------- | ------------------------------------------------- |
| `/.well-known/oauth-protected-resource[/mcp]`                                                     | RFC 9728 metadata of `/mcp`                       |
| `/.well-known/oauth-authorization-server[/mcp]` and `/mcp/.well-known/oauth-authorization-server` | RFC 8414 metadata                                 |
| `POST /mcp/oauth/register`                                                                        | Dynamic client registration (RFC 7591)            |
| `GET/POST /mcp/oauth/authorize`                                                                   | Login and consent, then the code with PKCE (S256) |
| `POST /mcp/oauth/token`                                                                           | Code exchange (`authorization_code` only)         |

An unauthenticated `/mcp` request gets `401` with
`WWW-Authenticate: Bearer resource_metadata="…"`.

## Tokens

The access token is a `muk_mcp.key` of the user who approved the request, with scope
`write` and the client's name. It shows up in the MCP keys list, and deleting it revokes
the access. Tokens do not expire and there are no refresh tokens.

Authorization codes are single-use and last five minutes. Only their SHA-256 hash is
stored.
