# SPDX-License-Identifier: Apache-2.0
"""Verify this product's own specs in `spec/` and the shared pulse wire schema.

Run from the repository root:

    pip install jsonschema
    python3 tools/verify_specs.py

`spec/` holds the formats only this product fixes (rhythm, cost budget, outbound notice), each pinned
to an immutable tag raw URL. `GET /v2/pulse` is not one of them: its body is the shared wire schema at
`schemas/pulse.schema.json`, shared with `syncdok`, so this script checks that example against that
schema and leaves the byte identity of the schema itself to `tools/verify_contracts.py`.
"""
from __future__ import annotations

import json
import os
import pathlib
import re
import sys

import jsonschema

DRAFT = "https://json-schema.org/draft/2020-12/schema"
PIN = re.compile(
    r"^https://raw\.githubusercontent\.com/[A-Za-z0-9][A-Za-z0-9-]{0,38}/[A-Za-z0-9._-]{1,100}"
    r"/v(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)/[A-Za-z0-9._/-]+$"
)
PULSE_SCHEMA = pathlib.Path("schemas/pulse.schema.json")
PULSE_EXAMPLE = pathlib.Path("schemas/examples/pulse.example.json")

OWNER = os.environ.get("OWNER", "Sysruna")
REPO = os.environ.get("REPO_NAME", "fromfive")
SPEC = pathlib.Path("spec")


def main() -> int:
    errors: list[str] = []
    schemas: dict[str, dict] = {}

    for path in sorted(SPEC.glob("*.schema.json")):
        doc = json.loads(path.read_text(encoding="utf-8"))
        name = path.name
        if doc.get("$schema") != DRAFT:
            errors.append(f"{name}: $schema must be JSON Schema Draft 2020-12")
        sid = str(doc.get("$id", ""))
        if not PIN.match(sid):
            errors.append(f"{name}: $id is missing or not a tag-pinned raw URL: {sid!r}")
        elif f"/{OWNER}/{REPO}/" not in sid:
            errors.append(f"{name}: $id must point at {OWNER}/{REPO}")
        try:
            jsonschema.Draft202012Validator.check_schema(doc)
        except jsonschema.exceptions.SchemaError as exc:
            errors.append(f"{name}: invalid JSON Schema: {exc.message}")
        schemas[name] = doc

    examples = sorted((SPEC / "examples").glob("*.example.json"))
    for ex in examples:
        target = ex.name.split(".")[0] + ".schema.json"
        if target not in schemas:
            errors.append(f"{ex.name}: no {target} to validate against")
            continue
        inst = json.loads(ex.read_text(encoding="utf-8"))
        for err in jsonschema.Draft202012Validator(schemas[target]).iter_errors(inst):
            errors.append(f"{ex.name}: {err.json_path}: {err.message}")

    # The shared pulse wire schema and its example travel together.
    wire_checked = 0
    if PULSE_SCHEMA.is_file() and PULSE_EXAMPLE.is_file():
        pulse_schema = json.loads(PULSE_SCHEMA.read_text(encoding="utf-8"))
        pulse = json.loads(PULSE_EXAMPLE.read_text(encoding="utf-8"))
        wire_checked = 1
        for err in jsonschema.Draft202012Validator(pulse_schema).iter_errors(pulse):
            errors.append(f"schemas/examples/pulse.example.json: {err.json_path}: {err.message}")
    else:
        errors.append("schemas/pulse.schema.json and schemas/examples/pulse.example.json must both be present")

    def ok(target: str, instance: dict) -> bool:
        return jsonschema.Draft202012Validator(schemas[target]).is_valid(instance)

    budget = json.loads((SPEC / "examples" / "cost-budget.example.json").read_text(encoding="utf-8"))
    notice = json.loads((SPEC / "examples" / "outbound-notice.example.json").read_text(encoding="utf-8"))
    pulse = json.loads(PULSE_EXAMPLE.read_text(encoding="utf-8")) if wire_checked else {}

    negatives: list[tuple[str, dict, str]] = []
    no_cap = dict(budget)
    no_cap.pop("daily_cost_cap_usd", None)
    negatives.append(("cost-budget.schema.json", no_cap, "budget missing the daily cost cap"))
    negatives.append(
        ("cost-budget.schema.json", dict(budget, on_breach="continue_quietly"),
         "breach behaviour other than halt_and_notify"))
    negatives.append(
        ("outbound-notice.schema.json", dict(notice, ai_generated=False),
         "outbound notice not marked AI-generated"))
    negatives.append(
        ("outbound-notice.schema.json", {k: v for k, v in notice.items() if k != "headers"},
         "outbound notice without machine-readable headers"))
    if pulse:
        no_digest = dict(pulse)
        no_digest.pop("work_digest", None)
        negatives.append(("pulse", no_digest, "pulse without work_digest"))
        negatives.append(("pulse", dict(pulse, next_min_poll_sec=30),
                          "pulse polling faster than the 60s floor"))
        negatives.append(("pulse", dict(pulse, policy_rev=-1), "pulse with a negative policy_rev"))

    checked = 0
    for target, instance, label in negatives:
        checked += 1
        if target == "pulse":
            valid = jsonschema.Draft202012Validator(
                json.loads(PULSE_SCHEMA.read_text(encoding="utf-8"))).is_valid(instance)
        elif target in schemas:
            valid = ok(target, instance)
        else:
            errors.append(f"negative control skipped, {target} missing: {label}")
            continue
        if valid:
            errors.append(f"negative control wrongly accepted by {target}: {label}")

    if errors:
        for e in errors:
            print(f"::error::{e}")
        return 1
    print(f"OK: {len(schemas)} spec schemas pinned, {len(examples)} spec examples valid, "
          f"{wire_checked} shared wire schema example valid, {checked} negative controls rejected")
    return 0


if __name__ == "__main__":
    sys.exit(main())
