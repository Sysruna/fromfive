# FromFive (`fromfive`)

> **Your open-source personal AI staff, working on your rhythm — starting from 5 minutes.**

`FromFive` is a **100% standalone, open-source personal AI staff** designed for mobile/web-first daily use with strict data sovereignty. It benchmarks the core user experience of commercial personal AI assistants while running cleanly on your own official API keys (BYOK) or local LLMs (Ollama / vLLM) — no closed-platform lock-in and no ToS-violating OAuth workarounds.

## Core Principles

1. **Standalone First (Zero Forced Dependencies):** Installs and runs completely on its own with built-in HITL confirmation, global kill-switch, and zero-echo secret vault.
2. **Multi-Rhythm Autonomous Execution:** Wake up on your schedule — `5m`, `15m`, `60m`, or custom intervals — with quiet hours, idempotency guards, and isolated failure handling.
3. **Data & Model Sovereignty:** Bring your own official API keys (BYOK) or local models (Ollama/vLLM). Your personal locker and secrets never leak into LLM prompts.
4. **Optional Ecosystem Plugins:** Integrations with [`rolemd`](https://github.com/wgd85/rolemd), [`vestmd`](https://github.com/wgd85/vestmd), [`syncdok`](https://github.com/wgd85/syncdok), and [`agentapis`](https://github.com/wgd85/agentapis) are strictly optional adapters.

## Built-In Core Extensions

| Module | Purpose | Built-In Safety |
| :--- | :--- | :--- |
| **Browser Agent** | Web lookup, booking, and form automation where no official API exists | Isolated browser profile + 1-tap HITL confirmation before submit/payment |
| **Personal Vault** | Notes, receipts, reservations, long-term memory, and secret handles | `{{vault:<key>}}` late-binding substitution + zero-echo log redaction |
| **Phone & Voice** | Voice interface, call handling, and call summarization | Explicit user approval before outbound calls |
| **Tasks & Rhythm Engine** | `5m` / `15m` / `60m` recurring monitoring, tasks, and daily digests | Quiet hours, per-task failure isolation, and global kill-switch |

## Quickstart (`v0.1.0-alpha`)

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

## License

Apache-2.0 — Copyright 2026 Sysruna. See [LICENSE](./LICENSE). Contributions require DCO sign-off (`git commit -s`).
