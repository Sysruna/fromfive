# Changelog

All notable changes are recorded here. Versions follow the release tags; a contract change is called
out separately because consumers pin a digest, not a branch.

## v0.2.1 — 2026-12-15 — contract hotfix (byte identity, shared pulse, governance)

Documentation, schema and governance only. **No module under `src/fromfive/` changed**; the package
version stays `0.1.0a1`.

Changed
- Shared contracts moved from `contracts/` to the single standard path `schemas/contracts/`, and from
  four files to five: `identifier`, `schema-pin`, `authzen-decision`, `problem` and `receipt`. The
  bytes are identical to the published standard ZIP (`sysruna-shared-contracts-v0.2.1.zip`) and to the
  other five repositories that ship them.
- One `schemas/contracts/contracts.lock.json` (`lock_version` `0.2.1`) replaces the per-repository
  lock: each entry carries the SHA-256 **of the file bytes**, the byte count and the `$id`, so a
  consumer verifies with `sha256sum` and the six copies stay comparable.
- Every contract `$id` is now the same URI for all products,
  `https://schemas.sysruna.com/contracts/0.2.1/<name>`, instead of a per-repository raw URL.
- The dual standard error contract is split in two: `authzen-decision.schema.json` (a denial is
  `200` + `{"decision": false}`, `additionalProperties: false`) and `problem.schema.json` (RFC 9457,
  extension members allowed, `status` bounded to 400–599).
- `receipt.schema.json` gains `receipt_type: revocation`, `outcome: closed` / `partial` / `unknown`,
  `prev_receipt_digest` and `span_id`; `identifier.schema.json` gains the `role`, `overlay`, `api`,
  `catalog` and `task` URN kinds and allows pre-release/build suffixes.
- **The pulse wire schema is no longer product-private.** `spec/pulse.schema.json` and
  `spec/examples/pulse.example.json` are retired; `GET /v2/pulse` now has the shared
  `schemas/pulse.schema.json` (`sha256:d5ddb715…`, 1482 bytes, `$id`
  `https://schemas.sysruna.com/syncdok/2.0/pulse.schema.json`), recorded in the lock under
  `wire_schemas` as shared by `syncdok` and `fromfive`. The body is `schema_version`,
  `workspace_cursor`, `has_work`, `pending_count`, `pending_ids`, `wake_hashes`, `work_digest`,
  `policy_rev`, `next_min_poll_sec` — no message text, no personal data. `docs/PULSE_WATCHER.md` §2
  and `spec/README.md` follow the new path, and `304 Not Modified` stays a valid optimisation on top
  of it.
- README, `CONTRIBUTING.md`, `DISPUTES.md`, `NOTICE`, `LICENSES/README.md`, `docs/RELEASING.md`,
  `docs/P0_CONFORMANCE.md` and `.github/PULL_REQUEST_TEMPLATE.md` point at the new paths;
  `docs/P0_CONFORMANCE.md` is the `v0.2.1` record (18 of 18 documentation items).

Added
- `schemas/examples/pulse.example.json` — a valid `2.0` pulse, next to the schema it belongs to.
- `tools/verify_contracts.py` — the contract check as a runnable script: byte identity against the
  lock, the shared `$id` prefix, Draft 2020-12 validity, lock/disk agreement, the shared pulse schema
  and its example, and 13 negative / 7 positive controls. `.github/workflows/contracts.yml` calls it.
- `tools/verify_specs.py` — this product's own spec check as a runnable script: tag-pinned `$id`,
  Draft 2020-12 validity, the `spec/examples/` pairings, the shared pulse schema with its example, and
  7 negative controls. `.github/workflows/schemas.yml` calls it instead of carrying the logic inline.
- `docs/CONTRACTS.md` — the normative contract document (rules, the five contracts, URN grammar,
  identity digest, decision-vs-error table, receipt envelope, six-repository change policy,
  verification), replacing `contracts/README.md`.
- `CODE_OF_CONDUCT.md` — Contributor Covenant 2.1, with this project's reporting route.
- `.reuse/dep5` — SPDX/REUSE coverage for files that cannot carry a header (JSON schemas, GitHub
  metadata, verbatim licence texts).
- `README.md` lists `vroker` among the optional adapters, as documentation; the runtime registry in
  `src/fromfive/plugins.py` still declares four slots and adding the fifth is the runtime owner's
  change, not this contract release.

## v0.2.0 — 2026-12-15 — P0 contract, spec & governance lock

Documentation, schema and governance only. **No module under `src/fromfive/` changed**; the package
version stays `0.1.0a1`.

Added
- Shared lightweight contracts (`contracts/`): identifier (URN + SHA-256), schema version & tag pin,
  dual standard error (AuthZEN `200` + `{"decision": false}` vs RFC 9457 + RFC 6750), and the common
  receipt envelope. Zero runtime dependencies.
- `contracts/contracts.lock.json` — the four contract digests, **identical** to the lock published by
  `wgd85/vestmd`.
- `spec/pulse.schema.json` — the `GET /v2/pulse` body (`has_work`, `work_digest`, `etag`,
  `next_after_seconds`, detector sources) plus `spec/examples/pulse.example.json`.
- `spec/cost-budget.schema.json` — `max_turns` / `max_tokens` / `daily_cost_cap_usd`, pricing, and
  `on_breach: halt_and_notify`.
- `spec/outbound-notice.schema.json` — the machine-readable and human-readable AI disclosure every
  outbound adapter must attach.
- `docs/PULSE_WATCHER.md` — 0-token 5-minute tick, `304` handling, multi-rhythm de-duplication,
  error-class polling rules.
- `docs/COST_CIRCUIT_BREAKER.md` — the three ceilings, per-turn metering, halt-and-notify, overrides.
- `docs/LOCAL_DAEMON_SECURITY.md` — loopback bind, `Origin`/`Host` checks, WebSocket upgrade
  rejection, OS-keychain zero-echo secrets, data at rest.
- `docs/EU_AI_ACT_DISCLOSURE.md` — Article 50 disclosure, per-channel placement, default-on switch.
- `docs/P0_CONFORMANCE.md`, `docs/RELEASING.md`, `docs/decisions/`, `spec/README.md`.
- `LICENSES/` (verbatim Apache-2.0), `NOTICE`, `DISPUTES.md`, `CHANGELOG.md`.
- `.github/workflows/dco.yml` — DCO 1.1 on every commit of a push or pull request.
- `.github/workflows/contracts.yml` — Draft 2020-12, tag pin, digest-versus-lock, examples, negative
  controls.
- `.github/workflows/schemas.yml` — every `spec/*.schema.json` is a valid Draft 2020-12 schema and
  every `spec/examples/*.json` validates against its schema.

Changed
- `spec/rhythm.schema.json` gained a tag-pinned `$id`.
- `SECURITY.md` now states the guarantees this release locks (cost ceilings, disclosure, local
  binding) and the in-scope findings that follow from them.
- `README.md` documents the safety contracts, the contract index and the per-release status;
  `CONTRIBUTING.md` states the DCO 1.1 rules, the two-repository contract policy and the
  safety-default rule.

## v0.1.0-alpha — 2026-12-14 — initial public release

Standalone personal AI staff: multi-rhythm engine (`5m`/`15m`/`60m`) with quiet hours and a
5-minute floor, HITL confirmation with a global kill-switch, a handle-based personal vault with
zero-echo redaction, and optional `rolemd`/`vestmd`/`syncdok`/`agentapis` plugins that stay off by
default.
