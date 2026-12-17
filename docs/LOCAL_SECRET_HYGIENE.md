<!--
SPDX-FileCopyrightText: 2026 Sysruna
SPDX-License-Identifier: Apache-2.0
-->

# Standalone Local Secret Hygiene & Optional Webhook Triggers

`FromFive` is designed to run 100% standalone on the owner's rhythm (5m / 15m / 60m) with zero mandatory cloud dependencies.

## 1. Secret & Ratchet State File Permissions (`0600`)
- Never keep long-lived seeds or tokens only in ephemeral process memory when rotating stateful protocols (such as UFQ-ID `S_0` + `counter`), and never print raw secrets to stdout/stderr or logs.
- Persist local state files with strict owner-only permissions (`chmod 600`) and atomic write-then-rename updates so interrupted runs cannot corrupt counter state.

## 2. Optional Local Webhook Trigger
- Default operation remains pull-based polling on your chosen rhythm.
- Users who run `FromFive` on an always-on host may optionally place a private reverse proxy (e.g., Tailscale Funnel or Cloudflare Tunnel) in front of a lightweight local trigger endpoint that verifies HMAC-SHA256 signatures before waking a run.
