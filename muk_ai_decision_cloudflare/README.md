# MuK AI - Cloudflare Decision Models

Lets MuK AI's decisions (`muk_ai_decision`) be answered by
[Clef](https://developers.cloudflare.com/workers-ai/models/clef-2/), Cloudflare's
decision models on Workers AI, through the Cloudflare provider of
`muk_ai_cloudflare_gateway`: one account, token and gateway for chats, web search and
decisions.

## Why

Clef speaks the System One API that `muk_ai_decision` already supports, but not at the
`/v1/systemone` address its _System One Compatible_ provider calls: Workers AI serves it
at `/ai/run/<model>`. Without an adapter, a decision given to a Cloudflare provider
falls back to a chat model's structured output, which this provider does not implement.

## What it does

- Sends a Cloudflare provider's decisions to Workers AI's run route, with the provider's
  **API Token** and **Gateway ID**.
- **Fetch Models** on a Cloudflare provider also adds **Clef 2**, with its price, and
  makes it the provider's **Default Decision Model** unless it has one. Any other Clef
  model works: add it under the provider with the modality _Decision_ and its id, such
  as `@cf/cloudflare/clef-flash`, as the technical name.

Providers are asked in list order, the next one when one fails. To keep TypeSafe first
and Clef as its fallback, list the TypeSafe provider above the Cloudflare one.

Installs by itself where both modules it depends on are installed.

## Tests

`tests/test_decision_cloudflare.py` runs decisions against a scripted HTTP session: the
address, headers and body sent, an answer with and without the REST API's `result`
wrapper, and errors. Cloudflare's documentation shows no REST response, so both forms
are accepted.
