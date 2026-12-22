# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

import base64
import json
import os
import re
import sqlite3
import urllib.parse
from pathlib import Path
from typing import Protocol

HANDLE_PATTERN = re.compile(r"\{\{vault:([a-zA-Z0-9_.-]+)\}\}")


class SecretBackend(Protocol):
    def get(self, key: str) -> str | None: ...
    def set(self, key: str, value: str) -> None: ...
    def items(self) -> dict[str, str]: ...


class PersonalVault:
    """Standalone locker & zero-echo secret store with optional 0600 SQLite persistence and multi-encoding redaction."""

    def __init__(self, db_path: str | Path | None = None) -> None:
        self._notes: dict[str, str] = {}
        self._secrets: dict[str, str] = {}
        self._conn: sqlite3.Connection | None = None
        if db_path is not None:
            p = Path(db_path)
            p.parent.mkdir(parents=True, exist_ok=True)
            self._conn = sqlite3.connect(str(p))
            try:
                os.chmod(p, 0o600)
            except OSError:
                pass
            self._conn.execute("PRAGMA journal_mode=WAL")
            self._conn.execute("CREATE TABLE IF NOT EXISTS vault_notes (k TEXT PRIMARY KEY, v TEXT NOT NULL)")
            self._conn.execute("CREATE TABLE IF NOT EXISTS vault_secrets (k TEXT PRIMARY KEY, v TEXT NOT NULL)")
            self._conn.commit()
            for k, v in self._conn.execute("SELECT k, v FROM vault_notes"):
                self._notes[k] = v
            for k, v in self._conn.execute("SELECT k, v FROM vault_secrets"):
                self._secrets[k] = v

    def put_note(self, key: str, value: str) -> None:
        self._notes[key] = value
        if self._conn is not None:
            self._conn.execute("INSERT OR REPLACE INTO vault_notes (k, v) VALUES (?, ?)", (key, value))
            self._conn.commit()

    def get_note(self, key: str) -> str | None:
        return self._notes.get(key)

    def put_secret(self, key: str, secret_value: str) -> str:
        self._secrets[key] = secret_value
        if self._conn is not None:
            self._conn.execute("INSERT OR REPLACE INTO vault_secrets (k, v) VALUES (?, ?)", (key, secret_value))
            self._conn.commit()
        return f"{{{{vault:{key}}}}}"

    def resolve_for_execution(self, template: str) -> str:
        """Substitute {{vault:key}} handles strictly at execution time (never pass output to LLM)."""
        def _repl(match: re.Match[str]) -> str:
            key = match.group(1)
            if key not in self._secrets:
                raise KeyError(f"Secret handle not found in vault: {key}")
            return self._secrets[key]
        return HANDLE_PATTERN.sub(_repl, template)

    def redact(self, text: str) -> str:
        """Scrub raw, URL-encoded, Base64-encoded, and JSON-escaped secret literals (longest first)."""
        out = text
        sorted_items = sorted(self._secrets.items(), key=lambda kv: len(kv[1]), reverse=True)
        for key, secret in sorted_items:
            if not secret:
                continue
            tag = f"[REDACTED:{{{{vault:{key}}}}}]"
            variants = {secret}
            url_enc = urllib.parse.quote(secret, safe="")
            if url_enc != secret:
                variants.add(url_enc)
            if len(secret) >= 4:
                b64 = base64.b64encode(secret.encode("utf-8")).decode("ascii")
                variants.add(b64)
            json_esc = json.dumps(secret)[1:-1]
            if json_esc != secret:
                variants.add(json_esc)
            for v in sorted(variants, key=len, reverse=True):
                if v in out:
                    out = out.replace(v, tag)
        return out

    def close(self) -> None:
        if self._conn is not None:
            self._conn.close()
            self._conn = None
