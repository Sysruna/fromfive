# The 5-minute tick is a 0-token deterministic watcher (`v0.2.1`)

The reason `FromFive` can run every 5 minutes without a monthly LLM bill is a hard rule:

> **A 5-minute tick never calls a model.** It reads cheap, deterministic signals and answers one
> question: *is there work?* Only a `yes` may start a 15m/60m worker or an LLM session.

A 5-minute rhythm is 288 ticks a day. If each tick woke a model for even 2k tokens, one user would
burn well over half a million tokens a day on "nothing happened". The rule is what makes the 5-minute
rhythm affordable at all.

## 1. The signal set

| Detector | Reads | Cost |
|---|---|---|
| `sync_room` pulse | `GET /v2/pulse` with `If-None-Match: "<workspace_cursor>"`; `304 Not Modified` = nothing changed | one conditional GET, no body |
| `webhook_queue` | local queue depth and head digest | local file read |
| `local_hash` | SHA-256 of watched files/folders (notes, exports, inbox drop folder) | local hash |
| `file_mtime` | mtime of a watch list, used only as a cheap pre-filter before hashing | `stat` |
| `calendar` | next event boundary already cached from the last 60m tick | cache read |
| `clock` | a task whose `interval_minutes` boundary has passed | arithmetic |

None of these may call an LLM, an embedding model, or a paid API. A detector that would need one is
not a detector; it belongs in the 15m worker.

## 2. `GET /v2/pulse` contract

Pulse is served by an index and a queue — never by a model. Body schema:
[`../schemas/pulse.schema.json`](../schemas/pulse.schema.json) — the **shared** wire schema, byte
identical in `syncdok` and recorded in `../schemas/contracts/contracts.lock.json`; example:
[`../schemas/examples/pulse.example.json`](../schemas/examples/pulse.example.json).

| Member | Meaning |
|---|---|
| `schema_version` | `"2.0"`. A different value is a contract change, not something to guess at |
| `workspace_cursor` | opaque cursor of the workspace state this answer describes |
| `has_work` | the only member that may start a worker or an LLM session |
| `pending_count` | how many work items are pending (`0` when quiet) |
| `pending_ids`, `wake_hashes` | optional short handles, so a tick can log *which* items without reading them |
| `work_digest` | `sha256:` over the canonical (RFC 8785) description of the pending work; the idempotency key of §3 |
| `policy_rev` | monotonic revision of the policy set the pulse was computed under; a change means re-read policy |
| `next_min_poll_sec` | server-advised delay before the next pulse, floor `60` |

The body carries **no message text and no personal data**: the pulse says *that* there is work, never
*what* the work is. Reading it costs one request and zero tokens, which is what makes 288 ticks a day
affordable.

Request:

```
GET /v2/pulse HTTP/1.1
If-None-Match: "2026-12-15T08:15:00Z-7f3a"
Accept: application/json
```

| Response | Meaning | Tick action |
|---|---|---|
| `304 Not Modified` | nothing changed since that cursor | do nothing; sleep to `next_min_poll_sec` |
| `200` + `has_work: false` | polled, nothing pending | store the new cursor, do nothing |
| `200` + `has_work: true` | work exists, `work_digest` identifies it | claim it (§3), then start a worker |
| `401` / `403` (`retryable: false`) | credentials wrong or revoked | **stop the loop**, tell the owner |
| `429` / `503` (`retryable: true`) | throttled or unavailable | wait `Retry-After`, exponential backoff with jitter |
| other `4xx` | contract violation | stop, tell the owner, do not spin |
| `5xx` | server fault | bounded backoff, then stop and tell the owner |

`304` carries no body and is only an optimisation on top of the body contract: a tick that receives it
must not then "just check" with a model call — that would defeat the whole design. `workspace_cursor`
and `work_digest` are opaque: compare them, never parse them. The rhythm floor still applies, so a
`next_min_poll_sec` of `60` does not turn a 5-minute rhythm into a 1-minute one.

Errors follow the shared problem contract
([`../schemas/contracts/problem.schema.json`](../schemas/contracts/problem.schema.json)): a problem body
carries `retryable` and `trace_id`, and `retryable: false` is the instruction to stop rather than poll.

## 3. One job runs once (multi-rhythm de-duplication)

Three rhythms (`5m`, `15m`, `60m`) observing the same mailbox will eventually collide. Before doing
work, a tick must acquire the job:

1. **Local idempotency key** — `work_digest` from the pulse, or `sha256(JCS(source, cursor))` when
   the detector is local. Keep a small store of recently completed digests; a digest seen within the
   dedupe window is a no-op, not a second run.
2. **Lease when a room exists** — with `SyncDok`, take a short `claim/lease` on the work item; the
   lease expires, the digest does not. Two agents cannot both hold the same lease.
3. **Release on finish, not on start** — a crashed run leaves an expired lease, so the work is
   retried; a successful run records the digest so the next tick sees `done`.
4. **Never dedupe the owner's request.** An explicit instruction from the owner is always admissible,
   even if it looks like the previous one.

Deduplication is about *work items*, never about *time*: "I already ran at 08:15" is not a reason to
skip a different job at 08:20.

## 4. Failure isolation

- A detector that raises is `changed: false` with a warning, not a crash of the tick loop.
- A worker that fails does not stop the rhythm; it records the failure and alerts after N
  consecutive failures (default 3).
- The kill-switch (`fromfive.hitl`) is checked before any worker starts, so a quiet system stays
  quiet even while the watchdog ticks.

## 5. Conformance status (`v0.2.1`)

| Requirement | Status |
|---|---|
| Rhythm floor of 5 minutes, quiet hours, per-task last-run bookkeeping | **implemented** (`src/fromfive/rhythm.py`) |
| Kill-switch before any autonomous action | **implemented** (`src/fromfive/hitl.py`) |
| Pulse request/response contract, `304` handling | **locked** — this document + `schemas/pulse.schema.json`; the tick loop is the runtime owner's work |
| `work_digest` dedupe store and lease | **locked** (rules §3) |
| Error-class polling rules (`401`/`403` stop, `429`/`503` backoff) | **locked** (table §2) |
