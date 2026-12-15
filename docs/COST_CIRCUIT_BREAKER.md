# Cost circuit breaker (`v0.2.0`)

An autonomous agent with a payment card is a bug waiting for a bill. `FromFive` therefore refuses to
run a session without three hard ceilings, and reaching a ceiling **stops the run** — it never
silently continues at a smaller model, a shorter prompt, or "just one more turn".

Contract: [`../spec/cost-budget.schema.json`](../spec/cost-budget.schema.json) ·
Example: [`../spec/examples/cost-budget.example.json`](../spec/examples/cost-budget.example.json)

## 1. The three ceilings

| Field | Meaning | Default | Unit |
|---|---|---|---|
| `max_turns` | model round trips in one session | **12** | turns |
| `max_tokens` | input + output tokens in one session | **60 000** | tokens |
| `daily_cost_cap_usd` | spend in one UTC day across all runs | **2.00** | USD |

Defaults are deliberately low. A personal assistant that needs more than 12 turns for a routine task
is looping, and a user who wants a larger budget says so. Raising a ceiling is an **owner decision**;
an agent may lower its own ceiling, never raise it.

`warn_at_ratio` (default `0.8`) warns the owner *before* the stop, so the stop is rarely a surprise.

## 2. Where the counter is checked

```
tick ─► detector says has_work ─► acquire work (digest/lease) ─► check budget
                                                                   │
                    ┌──────────────────────────────────────────────┤
                    ▼                                              ▼
              under every ceiling                          any ceiling reached
                    │                                              │
          run turn; after each turn:                     halt_and_notify:
            turns += 1, tokens += n,                       stop the session
            day_cost += priced(n, model)                   notify the owner
                    │                                      record why in the audit entry
                    └─ check again before the next turn
```

Checked **before every turn**, not once per session: a single turn can be expensive, and a session
that plans before checking is already over budget. Also checked **before the session starts**, using
the price table (`pricing`) to estimate the first turn, because a run that cannot afford its first
turn must not begin.

## 3. Pricing

`pricing` maps a model id to `usd_per_1k_input` / `usd_per_1k_output`. Cost is computed per turn from
the actual usage reported by the provider, in **minor units (integer cents)**, never by adding
floating-point strings. An unknown model id has no price: the run is halted and the owner is asked to
add the price, rather than guessed at. BYOK and local models (Ollama/vLLM) are priced at `0`, which
is a fact about the deployment, not an assumption.

## 4. On breach

`on_breach` is fixed to `halt_and_notify`:

1. Stop before the next turn — the current turn is not extended to "finish the thought".
2. Tell the owner what was being attempted, which ceiling stopped it, and how much was spent
   (`turns`, `tokens`, `day_cost_usd`, the pricing used).
3. Record an audit entry with the same numbers and the `work_digest`, so a repeated attempt is
   visible.
4. Do **not** retry the same work in the next tick with the same budget — the next tick must see the
   recorded halt and stay quiet until the owner changes something.

## 5. Overrides

An `override` object (`scope: run|day`, `approved_by`, `approved_at`) is the only way a larger budget
exists. It is written by an owner-facing action (a confirmation in the app), never by the agent
itself, and it is scoped: a `run` override does not lift the day cap, and it does not persist.

## 6. Why fail-closed, not degrade

Degrading (switching to a cheaper model, truncating context) keeps producing work whose quality the
owner cannot see, and moves the decision about costs from the owner to the agent. Stopping is
observable, reversible and cheap: the owner wakes up to one message, not to a bill.

## 7. Conformance status (`v0.2.0`)

| Requirement | Status |
|---|---|
| Budget contract with the three ceilings and `halt_and_notify` | **locked** — `spec/cost-budget.schema.json`, this document |
| Kill-switch and per-action HITL that a halt can reuse | **implemented** (`src/fromfive/hitl.py`) |
| Per-turn metering and halt | **locked** (runtime owner) |
| Pricing table and minor-unit arithmetic | **locked** (runtime owner) |
