# P0 Conformance Status — `v0.2.2`

Scope of this tag: the P0 audit items of `P0_AUDIT_SPEC_v0.2.md` are **locked as documents, schemas
and governance**. Runtime code is owned separately (implementation/CLI owner) and is untouched here;
every item says which side of that line it is on.

`v0.2.2` is a mini patch on top of the `v0.2.1` hotfix: no requirement was dropped. The shared
contracts moved one contract version (`0.2.2`, with the `agent` / `owner` / `adapter` URN kinds and
reverse-domain namespaces), and the lock now names **two** wire schemas shared with `syncdok`:
`schemas/pulse.schema.json` and the `POST /v2/claim` lease at `schemas/claim.schema.json`.

Legend: **DONE** = implemented and testable in this repository · **LOCKED** = contract written and
pinned here, runtime not yet written against it · **GAP** = required and missing on both sides.

## 1. Documentation, schema and governance (this release) — 100%

| # | P0 requirement | Status | Artefact |
|---|---|---|---|
| G1 | Five shared lightweight contracts (zero runtime dependencies) | **DONE** | `schemas/contracts/` (identifier, schema-pin, authzen-decision, problem, receipt) + `contracts.lock.json` |
| G2 | `urn:x-sysruna:<kind>:<namespace>/<name>@<semver>` + `sha256:<hex>` | **DONE** | `schemas/contracts/identifier.schema.json` (14 kinds, reverse-domain namespaces), `docs/CONTRACTS.md` §3 |
| G3 | JSON Schema Draft 2020-12 + `schema_version` MAJOR.MINOR + versioned `$id` | **DONE** | `schemas/contracts/schema-pin.schema.json`; every contract `$id` under `https://schemas.sysruna.com/contracts/0.2.2/` |
| G4 | Dual standard error contract (AuthZEN `200`/decision vs RFC 9457 + RFC 6750) | **DONE** (contract) | `schemas/contracts/authzen-decision.schema.json` + `problem.schema.json` |
| G5 | Common receipt envelope (execution / decision / settlement / sync / revocation) | **DONE** (contract) | `schemas/contracts/receipt.schema.json` |
| G6 | `LICENSES/` with the verbatim Apache-2.0 text | **DONE** | `LICENSES/`, `LICENSES/README.md` |
| G7 | `NOTICE` | **DONE** | `NOTICE` |
| G8 | `CONTRIBUTING.md` — DCO 1.1, contract change policy, standalone-first rule | **DONE** | `CONTRIBUTING.md` |
| G9 | `DISPUTES.md` — dispute and decision record | **DONE** | `DISPUTES.md`, `docs/decisions/` |
| G10 | DCO 1.1 check on every commit of a push/PR | **DONE** | `.github/workflows/dco.yml` (whole range) alongside the Gate 3 HEAD check in `ci.yml` |
| G11 | Contracts and specs verified in CI | **DONE** | `.github/workflows/contracts.yml` → `tools/verify_contracts.py`, `.github/workflows/schemas.yml` |
| G12 | OIDC Trusted Publishers, no long-lived publish token, manual release approval | **DONE** (policy) | `docs/RELEASING.md` |
| G13 | README index and GitHub Topics aligned | **DONE** | `README.md` §Shared lightweight contracts |
| G14 | Shared wire schemas with `syncdok` — `GET /v2/pulse` body and `POST /v2/claim` lease | **DONE** | `schemas/pulse.schema.json`, `schemas/claim.schema.json`, both in `contracts.lock.json` (`wire_schemas`) |
| G15 | `CODE_OF_CONDUCT.md` | **DONE** | `CODE_OF_CONDUCT.md` (Contributor Covenant 2.1) |
| G16 | REUSE/SPDX coverage for files that cannot carry a header | **DONE** | `.reuse/dep5`, `LICENSES/` |
| G17 | Optional-plugin list states `vroker` as an adapter | **DONE** (documentation) | `README.md` §Core Principles, §Optional Plugins; the runtime slot is the runtime owner's change |
| G18 | `v0.2.2` annotated tag | **DONE** | release tag `v0.2.2` |

## 2. P0 protocol items

| # | P0 requirement | Status | Where |
|---|---|---|---|
| P1 | 5-minute tick performs **zero LLM calls** | **LOCKED** | `docs/PULSE_WATCHER.md` §1; rhythm floor and quiet hours are **DONE** (`src/fromfive/rhythm.py`) |
| P2 | `GET /v2/pulse` + `If-None-Match: <server ETag>` → `304 Not Modified`, `has_work` gate | **LOCKED** | `schemas/pulse.schema.json` (shared wire schema), `docs/PULSE_WATCHER.md` §2 |
| P3 | Only `has_work: true` may start a 15m/60m worker | **LOCKED** | `docs/PULSE_WATCHER.md` §1–2 |
| P4 | Duplicate-launch prevention across rhythms (`work_digest` idempotency key, empty set = `sha256(JCS([]))`; `claim/lease`) | **LOCKED** | `docs/PULSE_WATCHER.md` §3, `schemas/claim.schema.json` |
| P5 | `401`/`403` (`retryable: false`) stops polling and notifies the owner | **LOCKED** | `docs/PULSE_WATCHER.md` §2 table |
| P6 | `429`/`503` only: `Retry-After` + exponential backoff with jitter | **LOCKED** | `docs/PULSE_WATCHER.md` §2 table |
| P7 | Hard ceilings `max_turns`, `max_tokens`, `daily_cost_cap_usd` on every run | **LOCKED** | `spec/cost-budget.schema.json`, `docs/COST_CIRCUIT_BREAKER.md` |
| P8 | Ceiling reached → halt (fail-closed) + owner notification | **LOCKED** | `docs/COST_CIRCUIT_BREAKER.md` §4 (`on_breach: halt_and_notify`) |
| P9 | Local management server bound to `127.0.0.1` only | **LOCKED** | `docs/LOCAL_DAEMON_SECURITY.md` §1 |
| P10 | Strict `Origin` allowlist on local WebSocket / HTTP (anti-hijack) | **LOCKED** | `docs/LOCAL_DAEMON_SECURITY.md` §2 |
| P11 | Secrets in OS keychain, injected outside the LLM context (zero-echo) | **PARTIAL** — handle vault + redaction **DONE** (`src/fromfive/vault.py`); keychain binding **LOCKED** | `docs/LOCAL_DAEMON_SECURITY.md` §3 |
| P12 | Outbound adapters attach machine + human readable AI notice, default on (EU AI Act Art. 50) | **LOCKED** | `spec/outbound-notice.schema.json`, `docs/EU_AI_ACT_DISCLOSURE.md` |
| P13 | Kill-switch and HITL before sensitive actions | **DONE** | `src/fromfive/hitl.py`, `tests/test_fromfive_core.py` |
| P14 | Standalone-first: no forced dependency on the sibling specs | **DONE** | `src/fromfive/plugins.py` (off by default), `CONTRIBUTING.md` |

**Counts.** Documentation/schema/governance: 18 of 18 done. P0 protocol: 2 done, 1 partial, 11 locked
for the runtime owner, 0 unassigned gaps.

## 3. What "LOCKED" means for the next owner

A locked item has a normative document, a machine-checkable schema where applicable, and an example
validated in CI. The implementation either satisfies it or changes it through `DISPUTES.md` §4 —
diverging silently is a defect, because a downstream consumer verifies the contract digest in
`schemas/contracts/contracts.lock.json`.

## 4. Verification performed for this tag

```bash
PYTHONPATH=src python3 -m fromfive.cli validate
PYTHONPATH=src python3 -m unittest discover -s tests -v
# contracts workflow: draft + pin + digest + examples + negative controls
# schemas workflow:   every spec/*.schema.json is Draft 2020-12, every example validates
gh run list -R Sysruna/fromfive
```

No module under `src/fromfive/` was modified for `v0.2.2`. The package version stays `0.1.0a1`:
`v0.2.2` is a contract-version close-out, not a runtime feature release. Nothing under `tests/`
changed either.
