# FromFive (`fromfive`)

> **Your open-source personal AI staff, working on your rhythm — starting from 5 minutes.**

`FromFive` is a **100% standalone, open-source personal AI staff** designed for mobile/web-first daily use with strict data sovereignty. It benchmarks the core user experience of commercial personal AI assistants while running cleanly on your own official API keys (BYOK) or local LLMs (Ollama / vLLM) — no closed-platform lock-in and no ToS-violating OAuth workarounds.

> **Status: `v0.2.2` is the contract-version close-out on top of the `v0.2.1` hotfix.** It ships the
> shared contracts, the pulse wire schema and the new `POST /v2/claim` lease schema as byte-identical
> copies of `sysruna-shared-contracts-v0.2.2.zip` (14 URN kinds, reverse-domain namespaces,
> `receipt_version: "0.2.2"`), and pins the two pulse details a tick can otherwise get wrong: the
> conditional token is the server's `ETag`, and an empty work set has the standard digest
> `sha256(JCS([]))`. The runtime package remains `0.1.0a1`;
> [`docs/P0_CONFORMANCE.md`](docs/P0_CONFORMANCE.md) states exactly which items are implemented and
> which are locked for the runtime owner. No module under `src/fromfive/` changed in this release.

## Core Principles

1. **Standalone First (Zero Forced Dependencies):** Installs and runs completely on its own with built-in HITL confirmation, global kill-switch, and zero-echo secret vault.
2. **Multi-Rhythm Autonomous Execution:** Wake up on your schedule — `5m`, `15m`, `60m`, or custom intervals — with quiet hours, idempotency guards, and isolated failure handling. The 5-minute tick is a **0-token deterministic watcher**: it never calls a model ([`docs/PULSE_WATCHER.md`](docs/PULSE_WATCHER.md)).
3. **Data & Model Sovereignty:** Bring your own official API keys (BYOK) or local models (Ollama/vLLM). Your personal locker and secrets never leak into LLM prompts.
4. **Optional Ecosystem Plugins:** Integrations with [`rolemd`](https://github.com/wgd85/rolemd), [`vestmd`](https://github.com/wgd85/vestmd), [`syncdok`](https://github.com/wgd85/syncdok), [`agentapis`](https://github.com/wgd85/agentapis) and [`vroker`](https://github.com/wgd85/vroker) are strictly optional adapters, off by default.
5. **It stops instead of guessing:** three hard cost ceilings per run, a disclosure on everything it
   sends in your name, and a local server that only the loopback interface can reach.

## Built-In Core Extensions

| Module | Purpose | Built-In Safety |
| :--- | :--- | :--- |
| **Browser Agent** | Web lookup, booking, and form automation where no official API exists | Isolated browser profile + 1-tap HITL confirmation before submit/payment |
| **Personal Vault** | Notes, receipts, reservations, long-term memory, and secret handles | `{{vault:<key>}}` late-binding substitution + zero-echo log redaction |
| **Phone & Voice** | Voice interface, call handling, and call summarization | Explicit user approval before outbound calls; AI notice spoken first |
| **Tasks & Rhythm Engine** | `5m` / `15m` / `60m` recurring monitoring, tasks, and daily digests | Quiet hours, per-task failure isolation, hard cost ceilings, global kill-switch |

## Safety contracts (`v0.2.2`)

| Contract | Rule | Document / schema |
| :--- | :--- | :--- |
| **0-token 5-minute watch** | The tick reads `GET /v2/pulse` with `If-None-Match` set to the server's last `ETag` (`304 Not Modified` = nothing changed) and only `has_work: true` may start a worker or an LLM session | [`docs/PULSE_WATCHER.md`](docs/PULSE_WATCHER.md) · [`schemas/pulse.schema.json`](schemas/pulse.schema.json) |
| **No duplicate runs** | `work_digest` idempotency key (empty set = `sha256(JCS([]))`) plus an optional `SyncDok` `claim/lease` shaped by `schemas/claim.schema.json`, so `5m` and `15m` cannot run the same job twice | [`docs/PULSE_WATCHER.md`](docs/PULSE_WATCHER.md) §3 · [`schemas/claim.schema.json`](schemas/claim.schema.json) |
| **Polling that stops** | `401`/`403` (`retryable: false`) stops polling and tells the owner; only `429`/`503` back off with `Retry-After` | [`docs/PULSE_WATCHER.md`](docs/PULSE_WATCHER.md) §2 |
| **Cost circuit breaker** | `max_turns` (12), `max_tokens` (60 000), `daily_cost_cap_usd` (2.00) — reaching any one halts the run and notifies the owner | [`docs/COST_CIRCUIT_BREAKER.md`](docs/COST_CIRCUIT_BREAKER.md) · [`spec/cost-budget.schema.json`](spec/cost-budget.schema.json) |
| **Local daemon hardening** | Loopback-only bind, strict `Origin` allowlist (WebSocket upgrades included), `Host` check against DNS rebinding, secrets only in the OS keychain | [`docs/LOCAL_DAEMON_SECURITY.md`](docs/LOCAL_DAEMON_SECURITY.md) |
| **AI disclosure, default on** | Every outbound channel carries `X-AI-Generated` plus a plain-language sentence; turning it off is an owner action and is recorded | [`docs/EU_AI_ACT_DISCLOSURE.md`](docs/EU_AI_ACT_DISCLOSURE.md) · [`spec/outbound-notice.schema.json`](spec/outbound-notice.schema.json) |

## Shared lightweight contracts (`v0.2.2`)

Five JSON Schema contracts with zero runtime dependencies, shipped **byte-identically** by all six
repositories of the standard (`vestmd`, `fromfive`, `rolemd`, `agentapis`, `syncdok`, `vroker`) at the
single path `schemas/contracts/`, with one `contracts.lock.json` that pins the SHA-256 of every file.
Every contract carries the same `$id` under `https://schemas.sysruna.com/contracts/0.2.2/`, so the same
document resolves to the same URL from every product — no per-repository variant, and a drift between
two products is visible as a diff.

| Contract | Bytes | `sha256` prefix |
| :--- | ---: | :--- |
| [`schemas/contracts/identifier.schema.json`](schemas/contracts/identifier.schema.json) — URN + digest | 1329 | `e9075b28…` |
| [`schemas/contracts/schema-pin.schema.json`](schemas/contracts/schema-pin.schema.json) — version & pin | 1221 | `92320fc9…` |
| [`schemas/contracts/authzen-decision.schema.json`](schemas/contracts/authzen-decision.schema.json) — AuthZEN 1.0 decision | 1319 | `79dc5061…` |
| [`schemas/contracts/problem.schema.json`](schemas/contracts/problem.schema.json) — RFC 9457 problem | 1855 | `9100d00d…` |
| [`schemas/contracts/receipt.schema.json`](schemas/contracts/receipt.schema.json) — receipt envelope | 3322 | `f93a9137…` |

Two wire schemas are shared with another product rather than owned here, both recorded in the lock
under `wire_schemas`:

- [`schemas/pulse.schema.json`](schemas/pulse.schema.json) — the `GET /v2/pulse` body of the 5-minute
  0-token watcher (`sha256:d5ddb715…`, 1482 bytes), shared with `syncdok`.
- [`schemas/claim.schema.json`](schemas/claim.schema.json) — the `POST /v2/claim` lease request and
  response (`sha256:e96c965f…`, 2358 bytes), shared with `syncdok`; examples live at
  [`schemas/examples/`](schemas/examples/).

Rules (full text in [`docs/CONTRACTS.md`](docs/CONTRACTS.md), digests in
[`schemas/contracts/contracts.lock.json`](schemas/contracts/contracts.lock.json)): a policy **denial**
is `HTTP 200` with `{"decision": false}` (OpenID AuthZEN 1.0); `401`/`403` are transport/authentication
failures carrying RFC 9457 `application/problem+json` with `retryable` and `trace_id` (plus an RFC 6750
`WWW-Authenticate` challenge on `401`); numbers are compared only after RFC 8785 canonicalisation and an
Invariant-Culture parse, and anything unparsable fails closed. Product-specific specs live in
[`spec/`](spec/README.md); the shared wire schema is verified by
[`tools/verify_contracts.py`](tools/verify_contracts.py) together with its example.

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
- `vroker` adapter — post a personal staff's results and questions to a team hub, and read what the
  hub queues for this instance (same `GET /v2/pulse` signal as `syncdok`)

The list above is documentation: the runtime registry in `src/fromfive/plugins.py` still declares
four slots, and adding the fifth is the runtime owner's change, not this contract release.

## Docs

- [`docs/CONTRACTS.md`](docs/CONTRACTS.md) — the shared contract set, the lock and its digests, URN grammar, the decision-vs-error table and the six-repository change policy.
- [`docs/P0_CONFORMANCE.md`](docs/P0_CONFORMANCE.md) — every P0 item with status (done / partial / locked).
- [`docs/PULSE_WATCHER.md`](docs/PULSE_WATCHER.md) · [`docs/COST_CIRCUIT_BREAKER.md`](docs/COST_CIRCUIT_BREAKER.md) · [`docs/LOCAL_DAEMON_SECURITY.md`](docs/LOCAL_DAEMON_SECURITY.md) · [`docs/EU_AI_ACT_DISCLOSURE.md`](docs/EU_AI_ACT_DISCLOSURE.md)
- [`docs/RELEASING.md`](docs/RELEASING.md) — OIDC Trusted Publishing, manual approval gate, immutable tags.
- [`DISPUTES.md`](DISPUTES.md) — how a disagreement is raised, decided and recorded.
- [`SECURITY.md`](SECURITY.md) — private advisory process and guarantees.
- [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md) — the Contributor Covenant 2.1 this project follows, and how to report.

## License

Apache-2.0 — Copyright 2026 Sysruna. See [LICENSE](./LICENSE) and
[`LICENSES/Apache-2.0.txt`](./LICENSES/Apache-2.0.txt) and [`.reuse/dep5`](./.reuse/dep5). Contributions require DCO sign-off
(`git commit -s`). See [NOTICE](./NOTICE) for cited standards.

## Topics

The repository's GitHub topics are `ai-agents` · `ai-assistant` · `byok` · `cost-control` · `fromfive` ·
`local-llm` · `open-source` · `personal-assistant` · `self-hosted`. `data-sovereignty` and `eu-ai-act`
are the terms this release is written around; they are declared in the safety contracts above until they
are added to the repository topics.
