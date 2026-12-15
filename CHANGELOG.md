# Changelog

All notable changes are recorded here. Versions follow the release tags; a contract change is called
out separately because consumers pin a digest, not a branch.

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
