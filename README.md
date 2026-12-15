# FromFive (`fromfive`)

> **Your open-source personal AI staff, working on your rhythm — starting from 5 minutes.**

`FromFive` is a **100% standalone, open-source personal AI staff** designed for mobile/web-first daily use with strict data sovereignty. It benchmarks the core user experience of commercial personal AI assistants while running cleanly on your own official API keys (BYOK) or local LLMs (Ollama / vLLM) — no closed-platform lock-in and no ToS-violating OAuth workarounds.

> **Status: `v0.2.0` is a contract, spec and governance lock.** It pins the shared lightweight
> contracts, the P0 audit decisions (0-token 5-minute watcher, cost circuit breaker, local daemon
> hardening, EU AI Act disclosure) and the repository governance. The runtime package remains
> `0.1.0a1`; [`docs/P0_CONFORMANCE.md`](docs/P0_CONFORMANCE.md) states exactly which items are
> implemented and which are locked for the runtime owner. No module under `src/fromfive/` changed in
> this release.

## Core Principles

1. **Standalone First (Zero Forced Dependencies):** Installs and runs completely on its own with built-in HITL confirmation, global kill-switch, and zero-echo secret vault.
2. **Multi-Rhythm Autonomous Execution:** Wake up on your schedule — `5m`, `15m`, `60m`, or custom intervals — with quiet hours, idempotency guards, and isolated failure handling. The 5-minute tick is a **0-token deterministic watcher**: it never calls a model ([`docs/PULSE_WATCHER.md`](docs/PULSE_WATCHER.md)).
3. **Data & Model Sovereignty:** Bring your own official API keys (BYOK) or local models (Ollama/vLLM). Your personal locker and secrets never leak into LLM prompts.
4. **Optional Ecosystem Plugins:** Integrations with [`rolemd`](https://github.com/wgd85/rolemd), [`vestmd`](https://github.com/wgd85/vestmd), [`syncdok`](https://github.com/wgd85/syncdok), and [`agentapis`](https://github.com/wgd85/agentapis) are strictly optional adapters, off by default.
5. **It stops instead of guessing:** three hard cost ceilings per run, a disclosure on everything it
   sends in your name, and a local server that only the loopback interface can reach.

## Built-In Core Extensions

| Module | Purpose | Built-In Safety |
| :--- | :--- | :--- |
| **Browser Agent** | Web lookup, booking, and form automation where no official API exists | Isolated browser profile + 1-tap HITL confirmation before submit/payment |
| **Personal Vault** | Notes, receipts, reservations, long-term memory, and secret handles | `{{vault:<key>}}` late-binding substitution + zero-echo log redaction |
| **Phone & Voice** | Voice interface, call handling, and call summarization | Explicit user approval before outbound calls; AI notice spoken first |
| **Tasks & Rhythm Engine** | `5m` / `15m` / `60m` recurring monitoring, tasks, and daily digests | Quiet hours, per-task failure isolation, hard cost ceilings, global kill-switch |

## Safety contracts (`v0.2.0`)

| Contract | Rule | Document / schema |
| :--- | :--- | :--- |
| **0-token 5-minute watch** | The tick reads `GET /v2/pulse` (`304 Not Modified` = nothing changed) and only `has_work: true` may start a worker or an LLM session | [`docs/PULSE_WATCHER.md`](docs/PULSE_WATCHER.md) · [`spec/pulse.schema.json`](spec/pulse.schema.json) |
| **No duplicate runs** | `work_digest` idempotency key plus an optional `SyncDok` `claim/lease`, so `5m` and `15m` cannot run the same job twice | [`docs/PULSE_WATCHER.md`](docs/PULSE_WATCHER.md) §3 |
| **Polling that stops** | `401`/`403` (`retryable: false`) stops polling and tells the owner; only `429`/`503` back off with `Retry-After` | [`docs/PULSE_WATCHER.md`](docs/PULSE_WATCHER.md) §2 |
| **Cost circuit breaker** | `max_turns` (12), `max_tokens` (60 000), `daily_cost_cap_usd` (2.00) — reaching any one halts the run and notifies the owner | [`docs/COST_CIRCUIT_BREAKER.md`](docs/COST_CIRCUIT_BREAKER.md) · [`spec/cost-budget.schema.json`](spec/cost-budget.schema.json) |
| **Local daemon hardening** | Loopback-only bind, strict `Origin` allowlist (WebSocket upgrades included), `Host` check against DNS rebinding, secrets only in the OS keychain | [`docs/LOCAL_DAEMON_SECURITY.md`](docs/LOCAL_DAEMON_SECURITY.md) |
| **AI disclosure, default on** | Every outbound channel carries `X-AI-Generated` plus a plain-language sentence; turning it off is an owner action and is recorded | [`docs/EU_AI_ACT_DISCLOSURE.md`](docs/EU_AI_ACT_DISCLOSURE.md) · [`spec/outbound-notice.schema.json`](spec/outbound-notice.schema.json) |

## Shared lightweight contracts (`v0.2.0`)

Four JSON Schema contracts, zero runtime dependencies, identical to the ones published by
[`vestmd`](https://github.com/wgd85/vestmd) except for their `$id`. Each is pinned to an immutable tag
raw URL and carries a `sha256:` identity digest in
[`contracts/contracts.lock.json`](contracts/contracts.lock.json) — the same four digests as `vestmd`,
so a drift between the two products is visible as a diff.

| Contract | URN | Pinned raw URL at `v0.2.0` |
| :--- | :--- | :--- |
| Identifier (URN + digest) | `urn:x-sysruna:schema:shared/identifier@0.2.0` | `https://raw.githubusercontent.com/wgd85/fromfive/v0.2.0/contracts/identifier.schema.json` |
| Schema version & pin | `urn:x-sysruna:schema:shared/schema-pin@0.2.0` | `https://raw.githubusercontent.com/wgd85/fromfive/v0.2.0/contracts/schema-pin.schema.json` |
| Dual standard error | `urn:x-sysruna:schema:shared/dual-error@0.2.0` | `https://raw.githubusercontent.com/wgd85/fromfive/v0.2.0/contracts/error.schema.json` |
| Receipt envelope | `urn:x-sysruna:schema:shared/receipt@0.2.0` | `https://raw.githubusercontent.com/wgd85/fromfive/v0.2.0/contracts/receipt.schema.json` |

Rules (full text in [`contracts/README.md`](contracts/README.md)): a policy **denial** is `HTTP 200`
with `{"decision": false}` (OpenID AuthZEN 1.0); `401`/`403` are transport/authentication failures
carrying RFC 9457 `application/problem+json` with `retryable` and `trace_id` (plus an RFC 6750
`WWW-Authenticate` challenge on `401`); numbers are compared only after RFC 8785 canonicalisation and
an Invariant-Culture parse, and anything unparsable fails closed. Product-specific specs live in
[`spec/`](spec/README.md).

## Quickstart (`v0.1.0-alpha` runtime)

```bash
python3 -m fromfive.cli init
python3 -m fromfive.cli validate
python3 -m fromfive.cli status
python3 -m unittest discover -s tests -v
```

## Optional Plugins (Off by Default)

- `rolemd` adapter — import portable `ROLE.md` job profiles and overlays
- `vestmd` adapter — enforce scoped JIT session leases and parameter guards
- `syncdok` adapter — coordinate multiple personal AI staff in a shared room
- `agentapis` adapter — discover agent-allowed APIs, MCP servers, and x402 services

## Docs

- [`docs/P0_CONFORMANCE.md`](docs/P0_CONFORMANCE.md) — every P0 item with status (done / partial / locked).
- [`docs/PULSE_WATCHER.md`](docs/PULSE_WATCHER.md) · [`docs/COST_CIRCUIT_BREAKER.md`](docs/COST_CIRCUIT_BREAKER.md) · [`docs/LOCAL_DAEMON_SECURITY.md`](docs/LOCAL_DAEMON_SECURITY.md) · [`docs/EU_AI_ACT_DISCLOSURE.md`](docs/EU_AI_ACT_DISCLOSURE.md)
- [`docs/RELEASING.md`](docs/RELEASING.md) — OIDC Trusted Publishing, manual approval gate, immutable tags.
- [`DISPUTES.md`](DISPUTES.md) — how a disagreement is raised, decided and recorded.
- [`SECURITY.md`](SECURITY.md) — private advisory process and guarantees.

## License

Apache-2.0 — Copyright 2026 Sysruna. See [LICENSE](./LICENSE) and
[`LICENSES/Apache-2.0.txt`](./LICENSES/Apache-2.0.txt). Contributions require DCO sign-off
(`git commit -s`). See [NOTICE](./NOTICE) for cited standards.

## Topics

The repository's GitHub topics are `ai-agents` · `ai-assistant` · `byok` · `cost-control` · `fromfive` ·
`local-llm` · `open-source` · `personal-assistant` · `self-hosted`. `data-sovereignty` and `eu-ai-act`
are the terms this release is written around; they are declared in the safety contracts above until they
are added to the repository topics.
