# Specs — `FromFive`

Wire and configuration contracts that an implementer, an adapter or a counterpart product codes
against. All are **JSON Schema Draft 2020-12** with a `$id` pinned to an immutable `v0.2.0` raw URL.
The cross-product contracts live in [`../schemas/contracts/`](../schemas/contracts/), and the wire
schema this product shares with `syncdok` lives in [`../schemas/pulse.schema.json`](../schemas/pulse.schema.json);
this folder holds only the ones specific to `FromFive`.

| Spec | What it fixes | Governing document |
|---|---|---|
| [`rhythm.schema.json`](./rhythm.schema.json) | A rhythm task: ≥ 5-minute interval, built-in extension, quiet hours, HITL flag | `README.md` §Core Principles |
| [`cost-budget.schema.json`](./cost-budget.schema.json) | The three hard ceilings (`max_turns`, `max_tokens`, `daily_cost_cap_usd`), pricing, `halt_and_notify` | [`../docs/COST_CIRCUIT_BREAKER.md`](../docs/COST_CIRCUIT_BREAKER.md) |
| [`outbound-notice.schema.json`](./outbound-notice.schema.json) | The AI disclosure every outbound adapter attaches (headers + human-readable sentence) | [`../docs/EU_AI_ACT_DISCLOSURE.md`](../docs/EU_AI_ACT_DISCLOSURE.md) |

Index at this tag (full URL):

- `https://raw.githubusercontent.com/wgd85/fromfive/v0.2.0/spec/rhythm.schema.json`
- `https://raw.githubusercontent.com/wgd85/fromfive/v0.2.0/spec/cost-budget.schema.json`
- `https://raw.githubusercontent.com/wgd85/fromfive/v0.2.0/spec/outbound-notice.schema.json`

## Where the pulse schema went

Until `v0.2.0` this folder held a product-private `pulse.schema.json` (`ok`, `pulse_version`,
`etag`, `next_after_seconds`). `v0.2.1` retires that copy: `GET /v2/pulse` is a signal two products
read, so its body is the shared wire schema at
[`../schemas/pulse.schema.json`](../schemas/pulse.schema.json) — one file, one `$id`
(`https://schemas.sysruna.com/syncdok/2.0/pulse.schema.json`), one digest in
`../schemas/contracts/contracts.lock.json` under `wire_schemas`. The body is
`schema_version`, `workspace_cursor`, `has_work`, `pending_count`, `pending_ids`, `wake_hashes`,
`work_digest`, `policy_rev`, `next_min_poll_sec`; [`../docs/PULSE_WATCHER.md`](../docs/PULSE_WATCHER.md)
§2 says how a tick reads it. Its example lives with the schema at
[`../schemas/examples/pulse.example.json`](../schemas/examples/pulse.example.json) and is validated by
[`../tools/verify_contracts.py`](../tools/verify_contracts.py).

## Examples

`spec/examples/` holds one valid instance per product spec (`cost-budget`, `outbound-notice`, and the
rhythm defaults under `examples/`). `.github/workflows/schemas.yml` validates every example in this
folder against its schema on each push and pull request, so an example and its schema cannot drift
apart unnoticed; the shared wire example is validated by the contracts job.

## Changing a spec

A spec change that an implementer already codes against is a **contract** change:
[`../docs/CONTRACTS.md`](../docs/CONTRACTS.md) §6 and [`../DISPUTES.md`](../DISPUTES.md). A published
`$id` is never reused for different content — a new version means a new filename and a new `$id`.

## Validating locally

```bash
pip install jsonschema
python3 - <<'PY'
import json, jsonschema, pathlib
for p in sorted(pathlib.Path("spec").glob("*.schema.json")):
    jsonschema.Draft202012Validator.check_schema(json.loads(p.read_text()))
    print("ok", p.name)
PY
```
