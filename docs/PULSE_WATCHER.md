# The 5-minute tick is a 0-token deterministic watcher (`v0.2.2`)

The reason `FromFive` can run every 5 minutes without a monthly LLM bill is a hard rule:

> **A 5-minute tick never calls a model.** It reads cheap, deterministic signals and answers one
> question: *is there work?* Only a `yes` may start a 15m/60m worker or an LLM session.

A 5-minute rhythm is 288 ticks a day. If each tick woke a model for even 2k tokens, one user would
burn well over half a million tokens a day on "nothing happened". The rule is what makes the 5-minute
rhythm affordable at all.

## 1. The signal set

| Detector | Reads | Cost |
|---|---|---|
| `sync_room` pulse | `GET /v2/pulse` with `If-None-Match: <ETag from the previous 200>`; `304 Not Modified` = nothing changed | one conditional GET, no body |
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
| `work_digest` | `sha256:` over the canonical (RFC 8785) description of the pending work; the idempotency key of §3, and `sha256(JCS([]))` when the set is empty |
| `policy_rev` | monotonic revision of the policy set the pulse was computed under; a change means re-read policy |
| `next_min_poll_sec` | server-advised delay before the next pulse, floor `60` |

The body carries **no message text and no personal data**: the pulse says *that* there is work, never
*what* the work is. Reading it costs one request and zero tokens, which is what makes 288 ticks a day
affordable.

**`ETag`, not `workspace_cursor`, is the conditional token.** A `200` carries the body's entity tag
in the response `ETag` header, and the next conditional request echoes **that header value verbatim**
in `If-None-Match`. `workspace_cursor` is a body member that describes the state; it is not an entity
tag, it is not required to match the `ETag`, and a tick must never assume `ETag == workspace_cursor` or
fabricate a tag from it. `ETag` is a header and not a body member on purpose: the body schema is
shared and closed, so adding an `etag` member there would be a contract change for two products. A
tick stores the `ETag` of the last `200` it saw (opaque string, quotes included) and sends it back
unchanged; when it has no stored `ETag` yet, it sends no `If-None-Match` at all.

Request:

```
GET /v2/pulse HTTP/1.1
If-None-Match: "7f3a-2026-12-15T08:15:00Z"
Accept: application/json
```

(The value above is the server's `ETag` as it came back on the previous `200` — opaque, quoted, and
not parsed by the client.)

| Response | Meaning | Tick action |
|---|---|---|
| `304 Not Modified` | the `ETag` is unchanged: nothing changed since that response | do nothing; sleep to `next_min_poll_sec` |
| `200` + `has_work: false` | polled, nothing pending | store the new `ETag` (and `workspace_cursor`, for logs), do nothing |
| `200` + `has_work: true` | work exists, `work_digest` identifies it | claim it (§3), then start a worker |
| `401` / `403` (`retryable: false`) | credentials wrong or revoked | **stop the loop**, tell the owner |
| `429` / `503` (`retryable: true`) | throttled or unavailable | wait `Retry-After`, exponential backoff with jitter |
| other `4xx` | contract violation | stop, tell the owner, do not spin |
| `5xx` | server fault | bounded backoff, then stop and tell the owner |

`304` carries no body and is only an optimisation on top of the body contract: a tick that receives it
must not then "just check" with a model call — that would defeat the whole design. `ETag`,
`workspace_cursor` and `work_digest` are opaque: compare them, never parse them. The rhythm floor still
applies, so a `next_min_poll_sec` of `60` does not turn a 5-minute rhythm into a 1-minute one.

Errors follow the shared problem contract
([`../schemas/contracts/problem.schema.json`](../schemas/contracts/problem.schema.json)): a problem body
carries `retryable` and `trace_id`, and `retryable: false` is the instruction to stop rather than poll.

## 3. One job runs once (multi-rhythm de-duplication)

Three rhythms (`5m`, `15m`, `60m`) observing the same mailbox will eventually collide. Before doing
work, a tick must acquire the job:

1. **Local idempotency key** — `work_digest` from the pulse, or `sha256(JCS(source, cursor))` when
   the detector is local. Keep a small store of recently completed digests; a digest seen within the
   dedupe window is a no-op, not a second run.

   **The empty work set has one standard digest.** When `pending_count` is `0`, `work_digest` is the
   digest of the empty list: `sha256(JCS([]))` — the bytes `[]`, so
   `sha256:4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945`. A server writes that
   constant rather than an arbitrary hash of "nothing", and a tick treats it as *no work*: it is not
   a job to dedupe, not a cache miss, and never a reason to start a worker. Because the value is a
   function of the empty set alone, two products agree on it without sharing a private salt.
2. **Lease when a room exists** — with `SyncDok`, take a short `claim/lease` on the work item
   (`POST /v2/claim`, request and response shaped by the shared
   [`../schemas/claim.schema.json`](../schemas/claim.schema.json), example
   [`../schemas/examples/claim.example.json`](../schemas/examples/claim.example.json)); the lease
   expires, the digest does not. The response carries `status` (`acquired` / `already_claimed` /
   `expired`), the `work_digest` it is about, a `lease_id` and an `expires_at` timestamp (RFC 3339
   `Z`), and optionally `holder_agent_id`; only `acquired` means *this* caller holds the lease, and a
   `lease_ttl_sec` outside 30–3600 is refused by the schema. Two agents cannot both hold the same
   lease.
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

## 5. Conformance status (`v0.2.2`)

| Requirement | Status |
|---|---|
| Rhythm floor of 5 minutes, quiet hours, per-task last-run bookkeeping | **implemented** (`src/fromfive/rhythm.py`) |
| Kill-switch before any autonomous action | **implemented** (`src/fromfive/hitl.py`) |
| Pulse request/response contract, `ETag` / `304` handling | **locked** — this document + `schemas/pulse.schema.json`; the tick loop is the runtime owner's work |
| `POST /v2/claim` lease contract (`acquired` / `already_claimed` / `expired`) | **locked** — `schemas/claim.schema.json`, §3 |
| `work_digest` dedupe store and lease | **locked** (rules §3) |
| Error-class polling rules (`401`/`403` stop, `429`/`503` backoff) | **locked** (table §2) |
