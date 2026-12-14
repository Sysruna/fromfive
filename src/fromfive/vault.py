# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

import re

HANDLE_PATTERN = re.compile(r"\{\{vault:([a-zA-Z0-9_.-]+)\}\}")


class PersonalVault:
    """Standalone locker & zero-echo secret store."""

    def __init__(self) -> None:
        self._notes: dict[str, str] = {}
        self._secrets: dict[str, str] = {}

    def put_note(self, key: str, value: str) -> None:
        self._notes[key] = value

    def get_note(self, key: str) -> str | None:
        return self._notes.get(key)

    def put_secret(self, key: str, secret_value: str) -> str:
        self._secrets[key] = secret_value
        return f"{{{{vault:{key}}}}}"

    def resolve_for_execution(self, template: str) -> str:
        """Substitute {{vault:key}} handles strictly at execution time."""

        def _repl(match: re.Match[str]) -> str:
            key = match.group(1)
            if key not in self._secrets:
                raise KeyError(f"Secret handle not found in vault: {key}")
            return self._secrets[key]

        return HANDLE_PATTERN.sub(_repl, template)

    def redact(self, text: str) -> str:
        """Scrub any stored secret literal from logs or model-facing output."""
        out = text
        for key, secret in self._secrets.items():
            if secret:
                out = out.replace(secret, f"[REDACTED:{{{{vault:{key}}}}}]")
        return out
