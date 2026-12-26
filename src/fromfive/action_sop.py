# SPDX-License-Identifier: Apache-2.0
"""Static SOP loader for scheduled-actions/<slug>/action.md (Tier 2 zero-token compiled script binding)."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re
from typing import Dict, List, Optional

_SAFE_SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,63}$")


@dataclass(frozen=True)
class ActionSop:
    slug: str
    schedule: str
    risk_level: str
    script_path: Optional[str]
    timeout_sec: int
    body: str


def _parse_frontmatter(raw: str) -> tuple[Dict[str, str], str]:
    m = re.match(r"^---\s*\r?\n([\s\S]*?)\r?\n---\s*\r?\n?([\s\S]*)$", raw or "")
    if not m:
        return {}, (raw or "").strip()
    meta: Dict[str, str] = {}
    for line in m.group(1).splitlines():
        kv = re.match(r"^([A-Za-z_][A-Za-z0-9_-]*)\s*:\s*(.*)$", line)
        if kv:
            meta[kv.group(1).strip()] = kv.group(2).strip().strip('"').strip("'")
    return meta, m.group(2).strip()


def load_action_sop(base_dir: str | Path, slug: str) -> ActionSop:
    """Load scheduled-actions/<slug>/action.md safely without path traversal."""
    clean = str(slug or "").strip().lower()
    if not _SAFE_SLUG_RE.match(clean):
        raise ValueError(f"Invalid action slug: {slug!r}")
    root = Path(base_dir).resolve()
    sop_path = (root / "scheduled-actions" / clean / "action.md").resolve()
    if not str(sop_path).startswith(str(root)):
        raise ValueError("Path escapes base_dir")
    if not sop_path.is_file():
        raise FileNotFoundError(f"action.md not found for '{clean}'")
    meta, body = _parse_frontmatter(sop_path.read_text(encoding="utf-8"))
    risk = meta.get("risk_level", "L1").upper()
    if risk not in ("L0", "L1", "L2", "L3"):
        raise ValueError(f"Invalid risk_level '{risk}' in action.md")
    script_raw = meta.get("script_path") or None
    if script_raw:
        if script_raw.startswith("/") or ".." in script_raw.split("/"):
            raise ValueError(f"Unsafe script_path '{script_raw}' in action.md")
    timeout = max(1, min(300, int(meta.get("timeout_sec", "30"))))
    return ActionSop(
        slug=clean,
        schedule=meta.get("schedule", ""),
        risk_level=risk,
        script_path=script_raw,
        timeout_sec=timeout,
        body=body,
    )


def list_action_sops(base_dir: str | Path) -> List[ActionSop]:
    sa_dir = Path(base_dir) / "scheduled-actions"
    if not sa_dir.is_dir():
        return []
    out: List[ActionSop] = []
    for child in sorted(sa_dir.iterdir()):
        if child.is_dir() and (child / "action.md").is_file() and _SAFE_SLUG_RE.match(child.name.lower()):
            out.append(load_action_sop(base_dir, child.name.lower()))
    return out
