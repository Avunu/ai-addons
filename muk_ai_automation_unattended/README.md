# MuK AI - Unattended Agent Actions

Adds **Unattended** to MuK AI's _Run AI Agent_ server actions. A chat such an action
starts never stops to ask a question and never waits for a write to be approved.

## Why

`muk_ai_automation` runs an AI agent from an automation rule, a scheduled action or the
Actions menu, one chat per record if you like. Nobody watches those chats, but MuK AI
only treats a chatter mention and a writing helper as unattended (`muk_ai_chatter`). An
agent action's chat can still call `ask_user`, or write to a model under the approval
gate, and then sits in _Waiting_ until someone happens to open it. An enrichment rule
that runs on every new product would leave a trail of stalled chats.

## What it does

- **`ir.actions.server.agent_unattended`**, _Unattended_, on the agent settings of an
  agent action. Off by default, so every existing action behaves as before.
- A chat started by an unattended action:
  - is refused `ask_user` (`muk_ai.session._can_ask_user()`), as MuK AI refuses it in a
    mention: the call fails with `ask_user_unavailable` and the agent goes on;
  - runs with approvals off (`_effective_approval_mode()`), whatever its agent's
    _Approval Mode_.

Everything else stays as MuK AI does it: the chat is linked to its record and announced
in the record's chatter, and runs as the action's user.

Approvals off means the agent writes what its tools allow. Give an unattended action an
agent of its own whose _Tool Filter_ holds only the tools it may use on its own, and
whose instructions say what it may change.

## Tests

`tests/test_unattended.py` runs an agent action against a scripted provider: an
unattended chat that calls `ask_user` finishes instead of waiting, and runs with
approvals off; an attended one, and a chat started by hand, still ask.
