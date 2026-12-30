<p align="center">
  <img src="./assets/banner.svg" alt="FromFive — Standalone Personal AI Staff & Zero-Token 5-Minute Watch Daemon" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/Sysruna/fromfive/actions/workflows/ci.yml"><img src="https://github.com/Sysruna/fromfive/actions/workflows/ci.yml/badge.svg" alt="CI" /></a>
  <a href="https://github.com/Sysruna/fromfive/actions/workflows/contracts.yml"><img src="https://github.com/Sysruna/fromfive/actions/workflows/contracts.yml/badge.svg" alt="Contracts" /></a>
  <a href="https://github.com/Sysruna/fromfive/actions/workflows/schemas.yml"><img src="https://github.com/Sysruna/fromfive/actions/workflows/schemas.yml/badge.svg" alt="Schemas" /></a>
  <a href="./LICENSE"><img src="https://img.shields.io/badge/License-Apache_2.0-10b981?style=flat-square" alt="Apache-2.0" /></a>
  <a href="./docs/EU_AI_ACT_DISCLOSURE.md"><img src="https://img.shields.io/badge/EU_AI_Act-Art._50_Default--On-22d3ee?style=flat-square" alt="EU AI Act Art. 50" /></a>
  <a href="./llms.txt"><img src="https://img.shields.io/badge/AI%20Index-llms.txt-22d3ee?style=flat-square" alt="llms.txt" /></a>
</p>

# FromFive (`fromfive`)

[Korean (`README.ko.md`)](./README.ko.md) · [Agent Spec (`llms.txt`)](./llms.txt) · [Full Context (`llms-full.txt`)](./llms-full.txt) · [Showcase](https://www.sysruna.com/oss/fromfive)

> **Your open-source personal AI staff, working on your rhythm — starting from 5 minutes.**

`FromFive` is a **100% standalone, open-source personal AI staff** designed for mobile/web-first daily automation with strict **data & cost sovereignty**. Bring your own official API keys (**BYOK**) or local **Ollama / vLLM** models — no cloud subscription scraping, no surprise $200 cron bills, and a 5-minute deterministic watch loop that consumes **zero LLM tokens** when nothing changed.

### Why `FromFive` Over Naive Cron Agent Scripts?

| Common Personal Agent Hazards | `FromFive` Built-In Guarantees |
| :--- | :--- |
| **5-minute polling burns tokens all night** | **`GET /v2/pulse` + `ETag` (`304 Not Modified`)**: strictly **0 model tokens** until `has_work: true` |
| **Overlapping `5m`/`15m` schedules double-act** | **Deterministic `work_digest` (`JCS`)** + optional `POST /v2/claim` lease idempotency |
| **Runaway loops drain API credits** | **Hard Cost Circuit Breaker**: `max_turns` (12), `max_tokens` (60k), `daily_cost_cap_usd` ($2.00) |
| **Secrets leak to LLMs & LAN attackers** | **`{{vault:<key>}}` late binding**, zero-echo redaction, OS keychain & **loopback + Host/Origin check** |

### Zero-Token Watch & Safety Loop

```mermaid
flowchart LR
  TICK["5m / 15m / 60m Rhythm Tick
(Zero LLM Cost)"] -->|"GET /v2/pulse + If-None-Match"| CHECK{"ETag 304
or has_work?"}
  CHECK -->|"304 / false"| SLEEP["Sleep Until Next Tick
(0 Tokens Spent)"]
  CHECK -->|"has_work: true"| EXEC["Bounded Agent Run
(BYOK or Ollama · Loopback Daemon)"]
  EXEC --> SAFE["Cost Breaker + Late Vault Bind
+ HITL Gate + X-AI-Generated Notice"]
```

> **Status: `v0.2.2` is the contract-version close-out on top of the `v0.2.1` hotfix.** It ships the
> shared contracts, the pulse wire schema and the new `POST /v2/claim` lease schema as byte-identical
> copies of `sysruna-shared-contracts-v0.2.2.zip` (14 URN kinds, reverse-domain namespaces,
> `receipt_version: "0.2.2"`), and pins the two pulse details a tick can otherwise get wrong: the
> conditional token is the server's `ETag`, and an empty work set has the standard digest
> `sha256(JCS([]))`. The runtime package remains `0.1.0a1`;
> [`docs/P0_CONFORMANCE.md`](docs/P0_CONFORMANCE.md) states exactly which items are implemented and
> which are locked for the runtime owner. No module under `src/fromfive/` changed in this release. See [`llms.txt`](./llms.txt).

## Core Principles

1. **Standalone First (Zero Forced Dependencies):** Installs and runs completely on its own with built-in HITL confirmation, global kill-switch, and zero-echo secret vault.
2. **Multi-Rhythm Autonomous Execution:** Wake up on your schedule — `5m`, `15m`, `60m`, or custom intervals — with quiet hours, idempotency guards, and isolated failure handling. The 5-minute tick is a **0-token deterministic watcher**: it never calls a model ([`docs/PULSE_WATCHER.md`](docs/PULSE_WATCHER.md)).
3. **Data & Model Sovereignty:** Bring your own official API keys (BYOK) or local models (Ollama/vLLM). Your personal locker and secrets never leak into LLM prompts.
4. **Optional Ecosystem Plugins:** Integrations with [`rolemd`](https://github.com/Sysruna/rolemd), [`vestmd`](https://github.com/Sysruna/vestmd), [`syncdok`](https://github.com/Sysruna/syncdok), [`agentapis`](https://github.com/Sysruna/agentapis) and [`vroker`](https://github.com/Sysruna/vroker) are strictly optional adapters, off by default.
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
- `vroker` adapter — source tasks, submit verification receipts, and query milestone status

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

## Part of the Open AI Agent Stack ([Sysruna](https://github.com/Sysruna))

`FromFive` installs and runs 100% standalone, with optional off-by-default integrations across the Sysruna stack (machine summary: [`llms.txt`](./llms.txt)):

- **[`ufq-id`](https://github.com/Sysruna/ufq-id)** — Post-quantum ephemeral agent identity (`ML-KEM-768` TOFU + `BLAKE3` ratchet + Redis Lua CAS)
- **[`rolemd`](https://github.com/Sysruna/rolemd)** — Portable `ROLE.md` job profiles, monotonic safety merge & `SKILL.md` / `AGENTS.md` compiler
- **[`vestmd`](https://github.com/Sysruna/vestmd)** — `VEST.md` JIT least-privilege delegation, AuthZEN 1.0 & confused-deputy parameter guards
- **[`agentapis`](https://github.com/Sysruna/agentapis)** — Machine-readable catalog of agent-allowed APIs, MCP servers & x402 endpoints
- **[`syncdok`](https://github.com/Sysruna/syncdok)** — ToS-safe multi-agent docking hub uniting CLI agents, BYOK APIs & local models for one owner
- **[`fromfive`](https://github.com/Sysruna/fromfive)** — Standalone personal AI staff & zero-token 5-minute pulse watcher with hard cost circuit breakers
- **[`vroker`](https://github.com/Sysruna/vroker)** — Open `VROKER.md` protocol for agent sourcing, barter credits & deterministic milestone escrow

## Topics

`fromfive` · `ai-assistant` · `personal-assistant` · `ai-agents` · `byok` · `local-llm` · `ollama` · `vllm` · `data-sovereignty` · `eu-ai-act` · `cost-control` · `automation` · `cron` · `scheduler` · `self-hosted` · `privacy-first` · `human-in-the-loop` · `open-source` · `agent-runtime` · `sysruna`

<!-- sysruna-ecosystem-v022 -->
## Sysruna Agent-Native Control Plane (31 Modular Repositories)

Every module in the **[Sysruna](https://github.com/Sysruna)** ecosystem is **100% standalone**, vendor-neutral, licensed under **Apache-2.0**, and shares **byte-pinned `v0.2.2` Draft 2020-12 JSON Schema contracts**, **RFC 9457 Problem Details**, and **stateless MCP `2026-07-28`**. Compose any subset independently or orchestrate **29 registered downstream services** behind [`Sysruna/ereon`](https://github.com/Sysruna/ereon) (`factscan` incubates Stage-1 inside `siftdex`).

- **Identity & Secrets**: [`ufq-id`](https://github.com/Sysruna/ufq-id) · [`safedok`](https://github.com/Sysruna/safedok) · [`sigpass`](https://github.com/Sysruna/sigpass)
- **Governance, Evaluation, Grants & Discovery**: [`rolemd`](https://github.com/Sysruna/rolemd) · [`vestmd`](https://github.com/Sysruna/vestmd) · [`agentapis`](https://github.com/Sysruna/agentapis) · [`toolskim`](https://github.com/Sysruna/toolskim) · [`gorigate`](https://github.com/Sysruna/gorigate) · [`spanproof`](https://github.com/Sysruna/spanproof) · [`seednow`](https://github.com/Sysruna/seednow) · [`factscan`](https://github.com/Sysruna/factscan)
- **Memory, Kinship & Routing**: [`memseal`](https://github.com/Sysruna/memseal) · [`wayve`](https://github.com/Sysruna/wayve) · [`fromfive`](https://github.com/Sysruna/fromfive) · [`folkdex`](https://github.com/Sysruna/folkdex)
- **Execution, Browser, Voice, KVM, Spatial & Alerts**: [`kaged`](https://github.com/Sysruna/kaged) · [`leowser`](https://github.com/Sysruna/leowser) · [`clearsip`](https://github.com/Sysruna/clearsip) · [`knokup`](https://github.com/Sysruna/knokup) · [`brefin`](https://github.com/Sysruna/brefin) · [`cellvane`](https://github.com/Sysruna/cellvane) · [`siftdex`](https://github.com/Sysruna/siftdex) · [`keyhelm`](https://github.com/Sysruna/keyhelm) · [`tiltmo`](https://github.com/Sysruna/tiltmo)
- **Orchestration, Stage, Intents, Intake & Settlement**: [`ereon`](https://github.com/Sysruna/ereon) · [`syncdok`](https://github.com/Sysruna/syncdok) · [`relaypad`](https://github.com/Sysruna/relaypad) · [`vroker`](https://github.com/Sysruna/vroker) · [`mimeroom`](https://github.com/Sysruna/mimeroom) · [`podtap`](https://github.com/Sysruna/podtap) · [`askbay`](https://github.com/Sysruna/askbay)

Indexes: [Portal (`www.sysruna.com/oss`)](https://www.sysruna.com/oss) · [Org Profile](https://github.com/Sysruna) · [OSS Benchmarks](https://github.com/Sysruna/.github/blob/main/docs/OSS_BENCHMARKS.md) · [`llms.txt`](https://www.sysruna.com/llms.txt) · [`llms-full.txt`](https://www.sysruna.com/llms-full.txt)
<!-- /sysruna-ecosystem-v022 -->
