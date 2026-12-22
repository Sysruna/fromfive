# Changelog

## [0.2.2-ecosystem] - 2026-12-22
- Synchronized `README.md` with the 18-module `Sysruna` Agent-Native Control Plane (`toolskim`, `memseal`, `sigpass`, `clearsip`).


All notable changes are recorded here. Versions follow the release tags; a contract change is called
out separately because consumers pin a digest, not a branch.

## v0.2.2 — 2026-12-15 — contract version close-out (claim lease, ETag, empty work digest)

Documentation, schema and REUSE only. **No module under `src/fromfive/` and no test changed**; the
package version stays `0.1.0a1`.

Changed
- The five shared contracts and `schemas/contracts/contracts.lock.json` are replaced with the `0.2.2`
  release, byte-identical to `sysruna-shared-contracts-v0.2.2.zip` and to the other five
  repositories: identifier `1329` B `sha256:e9075b28…`, schema-pin `1221` B `sha256:92320fc9…`,
  authzen-decision `1319` B `sha256:79dc5061…`, problem `1855` B `sha256:9100d00d…`, receipt `3322` B
  `sha256:f93a9137…`, lock `0.2.2`.
- `identifier.schema.json` / `schema-pin.schema.json` gain the `agent`, `owner` and `adapter` URN kinds
  (14 kinds in total) and allow a dot inside `<namespace>`, so a reverse-domain label such as
  `com.stripe/rest` is a valid namespace. `receipt.schema.json` pins `receipt_version` to `"0.2.2"`,
  and every contract `$id` moves to `https://schemas.sysruna.com/contracts/0.2.2/`.
- `schemas/pulse.schema.json` is re-verified byte-identical (`sha256:d5ddb715…`, 1482 bytes); its body
  is unchanged.
- `docs/PULSE_WATCHER.md` now pins the two details a 5-minute tick can otherwise get wrong: the
  conditional request sends the **server's `ETag`** verbatim (`workspace_cursor` is a body member, not
  an entity tag, and may differ), and an empty work set has one standard digest,
  `sha256(JCS([])) = sha256:4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945`, which a
  tick treats as *no work*. §3 also describes the `POST /v2/claim` lease against the shipped schema
  (`acquired` / `already_claimed` / `expired`, 30–3600 s TTL).
- `docs/CONTRACTS.md`, `docs/P0_CONFORMANCE.md`, `README.md` state contract version `0.2.2`, the real
  byte counts and digest prefixes, and the two wire schemas shared with `syncdok`.
- `tools/verify_contracts.py`: receipt controls use `0.2.2` (the previous `0.2.1` is the negative
  control), the positives cover the `agent` / `owner` / `adapter` kinds, a reverse-domain namespace and
  one claim request / response, and the negatives cover a sub-30-second lease and a status outside the
  enum — 12 positive / 18 negative controls, up from 7 / 13.

Added
- `schemas/claim.schema.json` — the `POST /v2/claim` lease contract, shared with `syncdok` and pinned
  in the lock under `wire_schemas` (`sha256:e96c965f…`, 2358 bytes).
- `schemas/examples/claim.example.json` — a valid claim request, validated against the schema by
  `tools/verify_contracts.py` on every push and pull request.

Verification at this tag
- `PYTHONPATH=src python3 -m fromfive.cli validate` — standalone specs and example rhythms OK
- `PYTHONPATH=src python3 -m unittest discover -s tests` — 4/4
- `python3 tools/verify_contracts.py` — 7 documents byte-identical to the lock at `0.2.2`, 2 wire
  schemas verified, 2 wire examples valid, 12 positive and 18 negative controls behaved
- `python3 tools/verify_specs.py` — 3 spec schemas pinned, 2 spec examples valid, 1 shared wire
  schema example valid, 7 negative controls rejected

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
  `Sysruna/vestmd`.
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
