# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

import json
import sys
from pathlib import Path

from fromfive import __version__
from fromfive.rhythm import MIN_RHYTHM_MINUTES

ROOT = Path(__file__).resolve().parents[2]


def validate_repo(root: Path = ROOT) -> list[str]:
    errors: list[str] = []
    sample = root / "examples" / "default-rhythms.json"
    if not sample.exists():
        errors.append("Missing examples/default-rhythms.json")
        return errors

    data = json.loads(sample.read_text(encoding="utf-8"))
    for item in data.get("rhythms", []):
        if item.get("interval_minutes", 0) < MIN_RHYTHM_MINUTES:
            errors.append(f"Task {item.get('id')} interval below {MIN_RHYTHM_MINUTES}m")
        if item.get("extension") not in {"browser", "vault", "voice", "tasks"}:
            errors.append(f"Task {item.get('id')} has invalid extension {item.get('extension')}")
    return errors


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    cmd = args[0] if args else "status"

    if cmd == "validate":
        errors = validate_repo()
        if errors:
            for e in errors:
                print(f"ERROR: {e}", file=sys.stderr)
            return 1
        print("OK: FromFive standalone specs and example rhythms validated.")
        return 0

    if cmd == "init":
        print(f"FromFive {__version__} initialized (standalone mode, optional plugins: 0 enabled).")
        return 0

    if cmd == "status":
        print(f"FromFive {__version__} | mode=standalone | core_extensions=browser,vault,voice,tasks")
        return 0

    print(f"Unknown command: {cmd}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
