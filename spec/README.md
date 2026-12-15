# Specs — `FromFive`

Wire and configuration contracts that an implementer, an adapter or a counterpart product codes
against. All are **JSON Schema Draft 2020-12** with a `$id` pinned to an immutable `v0.2.0` raw URL.
The cross-product contracts live in [`../contracts/`](../contracts/); this folder holds the ones
specific to `FromFive`.

| Spec | What it fixes | Governing document |
|---|---|---|
| [`rhythm.schema.json`](./rhythm.schema.json) | A rhythm task: ≥ 5-minute interval, built-in extension, quiet hours, HITL flag | `README.md` §Core Principles |
| [`pulse.schema.json`](./pulse.schema.json) | `GET /v2/pulse` body: `has_work`, `work_digest`, `etag`, `next_after_seconds`, detector sources | [`../docs/PULSE_WATCHER.md`](../docs/PULSE_WATCHER.md) |
| [`cost-budget.schema.json`](./cost-budget.schema.json) | The three hard ceilings (`max_turns`, `max_tokens`, `daily_cost_cap_usd`), pricing, `halt_and_notify` | [`../docs/COST_CIRCUIT_BREAKER.md`](../docs/COST_CIRCUIT_BREAKER.md) |
| [`outbound-notice.schema.json`](./outbound-notice.schema.json) | The AI disclosure every outbound adapter attaches (headers + human-readable sentence) | [`../docs/EU_AI_ACT_DISCLOSURE.md`](../docs/EU_AI_ACT_DISCLOSURE.md) |

Index at this tag (full URL):

- `https://raw.githubusercontent.com/wgd85/fromfive/v0.2.0/spec/rhythm.schema.json`
- `https://raw.githubusercontent.com/wgd85/fromfive/v0.2.0/spec/pulse.schema.json`
- `https://raw.githubusercontent.com/wgd85/fromfive/v0.2.0/spec/cost-budget.schema.json`
- `https://raw.githubusercontent.com/wgd85/fromfive/v0.2.0/spec/outbound-notice.schema.json`

## Examples

`spec/examples/` holds one valid instance per schema (`pulse`, `cost-budget`, `outbound-notice`).
`.github/workflows/schemas.yml` validates every example against its schema on each push and pull
request, so an example and its schema cannot drift apart unnoticed.

## Changing a spec

A spec change that an implementer already codes against is a **contract** change:
[`../contracts/README.md`](../contracts/README.md) §6 and [`../DISPUTES.md`](../DISPUTES.md). A
published `$id` is never reused for different content — a new version means a new filename and a new
`$id`.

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
