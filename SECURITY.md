# Security Policy — `FromFive`

[![OpenSSF Scorecard](https://api.securityscorecards.dev/projects/github.com/Sysruna/fromfive/badge)](https://securityscorecards.dev/viewer/?uri=github.com/Sysruna/fromfive)

## Reporting a vulnerability

Open a **private security advisory** on GitHub (Security → Advisories → Report a vulnerability).
Do not open a public issue, and do not put exploit detail in a pull request description.

Include: version or commit, the configuration involved (channel, extension, binding), what you did,
what happened, and what should have happened.

| Stage | Target |
|---|---|
| Acknowledgement | 3 days |
| Triage and severity | 10 days |
| Fix or mitigation in `main` | 30 days (critical), 90 days (others) |
| Coordinated public disclosure | with the reporter, after a fix is available |

## Core security guarantees

- **Zero-Echo Vault:** secret values are referenced only by handle (`{{vault:<name>}}`) and redacted
  from logs and outputs; a resolved value never enters a prompt or a transcript.
- **Built-In HITL & Kill-Switch:** payments, outbound calls and destructive writes require explicit
  approval and halt immediately when the kill-switch is armed.
- **Cost ceilings:** every autonomous run carries `max_turns`, `max_tokens` and `daily_cost_cap_usd`
  and stops when one is reached (`docs/COST_CIRCUIT_BREAKER.md`).
- **Disclosure by default:** outbound content is marked AI-generated, machine-readably and in plain
  words (`docs/EU_AI_ACT_DISCLOSURE.md`).

## In scope

- Local daemon exposure: a non-loopback bind without opt-in, a missing `Host` check (DNS rebinding),
  a WebSocket upgrade accepted from an unlisted `Origin` (the `ClawJacked` class), CORS that echoes
  `*` with credentials.
- Secret leakage: a resolved vault value appearing in a log, an error message, a crash dump, a model
  request, or a rendered UI element.
- Cost and runaway control: a run that continues past a ceiling, a budget check that can be skipped
  by a crafted task, a dedupe key that lets the same job run repeatedly.
- Disclosure bypass: an outbound message that leaves without headers or without the human-readable
  sentence, or a switch that can be turned off by the agent instead of the owner.
- Data at rest: a file with secrets readable by other local users, or an export that includes secrets
  without saying so.

## Out of scope

- Findings that require an already-compromised host or an unlocked machine.
- A user deliberately configuring a LAN bind and ignoring the printed warning.
- Provider-side issues in a BYOK API or a local LLM runtime (report those upstream).

## This repository holds no credentials

`FromFive` is BYOK: keys belong to the user and live in the OS keychain. If a token, key or personal
record is pasted into an issue, comment or pull request, it is removed and must be rotated.

## Supported versions

| Version | Supported |
|---|---|
| `v0.2.0` (contracts, specs and governance lock) | yes |
| `v0.1.0-alpha` | security fixes only, until `v0.2.0` runtime is released |

The `v0.2.0` tag pins the contracts, specs and governance; the runtime in this repository is still the
`0.1.0a1` package (see `docs/P0_CONFORMANCE.md`).
