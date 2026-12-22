# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

from collections import OrderedDict
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any, Callable, Optional, Protocol
from zoneinfo import ZoneInfo

MIN_RHYTHM_MINUTES = 5


@dataclass(frozen=True)
class QuietHours:
    start_hour: int
    end_hour: int
    tz_name: str = "UTC"

    def local_hour(self, now: datetime) -> int:
        if now.tzinfo is None:
            return now.hour
        return now.astimezone(ZoneInfo(self.tz_name)).hour

    def is_quiet(self, hour: int) -> bool:
        if self.start_hour == self.end_hour:
            return False
        if self.start_hour < self.end_hour:
            return self.start_hour <= hour < self.end_hour
        return hour >= self.start_hour or hour < self.end_hour


@dataclass
class RhythmTask:
    id: str
    name: str
    interval_minutes: int
    extension: str
    requires_hitl: bool = False
    idempotent: bool = True
    quiet_hours: Optional[QuietHours] = None
    last_run_at: Optional[datetime] = None

    def __post_init__(self) -> None:
        if self.interval_minutes < MIN_RHYTHM_MINUTES:
            raise ValueError(f"interval_minutes must be >= {MIN_RHYTHM_MINUTES} (FromFive floor)")
        if self.extension not in {"browser", "vault", "voice", "tasks"}:
            raise ValueError(f"Unknown built-in extension: {self.extension}")


class RhythmEngine:
    """Multi-rhythm scheduler starting from 5-minute intervals with 0-LLM-token idle check."""

    def __init__(self) -> None:
        self._tasks: dict[str, RhythmTask] = {}

    def register(self, task: RhythmTask) -> None:
        self._tasks[task.id] = task

    def due_tasks(self, now: datetime, *, dirty_signal: Optional[Callable[[str], bool]] = None) -> list[RhythmTask]:
        """Return due tasks; when dirty_signal(task_id) is False, skip with 0 LLM tokens spent."""
        due: list[RhythmTask] = []
        for task in self._tasks.values():
            if task.quiet_hours and task.quiet_hours.is_quiet(task.quiet_hours.local_hour(now)):
                continue
            is_due = task.last_run_at is None or (now - task.last_run_at >= timedelta(minutes=task.interval_minutes))
            if not is_due:
                continue
            if dirty_signal is not None and not dirty_signal(task.id):
                continue
            due.append(task)
        return due

    def mark_ran(self, task_id: str, at: datetime) -> None:
        self._tasks[task_id].last_run_at = at

    def list_tasks(self) -> list[RhythmTask]:
        return list(self._tasks.values())


@dataclass
class MeteredBudget:
    """Fail-closed runtime turn, token, daily cost & 2-consecutive-identical-error circuit breaker."""
    max_turns: int = 12
    max_tokens: int = 60_000
    daily_cost_cap_usd: float = 2.0
    max_consecutive_identical_errors: int = 2
    turns_used: int = 0
    tokens_used: int = 0
    cost_usd: float = 0.0
    _last_error_code: Optional[str] = field(default=None, init=False, repr=False)
    _consecutive_errors: int = field(default=0, init=False, repr=False)

    def record(self, *, turns: int = 1, tokens: int = 0, cost_usd: float = 0.0) -> None:
        self.turns_used += turns
        self.tokens_used += tokens
        self.cost_usd = round(self.cost_usd + cost_usd, 6)
        if (
            self.turns_used > self.max_turns
            or self.tokens_used > self.max_tokens
            or int(round(self.cost_usd * 100)) > int(round(self.daily_cost_cap_usd * 100))
        ):
            raise RuntimeError("COST_CIRCUIT_BREAKER_TRIPPED")

    def record_error(self, error_code: str, *, idempotent: bool = True) -> None:
        """Pre-retry idempotency check + 2-consecutive-identical-error hard abort."""
        if not idempotent:
            raise RuntimeError("NON_IDEMPOTENT_RETRY_ABORT")
        norm = (error_code or "unknown_error").strip()
        if self._last_error_code == norm:
            self._consecutive_errors += 1
        else:
            self._last_error_code = norm
            self._consecutive_errors = 1
        if self._consecutive_errors >= self.max_consecutive_identical_errors:
            raise RuntimeError("CONSECUTIVE_IDENTICAL_ERROR_ABORT")

    def record_success(self) -> None:
        self._last_error_code = None
        self._consecutive_errors = 0


class DurableTriggerBackend(Protocol):
    """Pluggable durable execution trigger adapter (Hatchet / Temporal / local queue compatible)."""

    def enqueue(self, workflow_name: str, idempotency_key: str, payload: dict[str, Any]) -> str: ...
    def drain_pending(self, limit: int = 10) -> list[dict[str, Any]]: ...


class InMemoryDurableQueue:
    """Zero-dependency deduplicating durable trigger queue compatible with Hatchet/Temporal adapters."""

    def __init__(self) -> None:
        self._items: "OrderedDict[str, dict[str, Any]]" = OrderedDict()

    def enqueue(self, workflow_name: str, idempotency_key: str, payload: dict[str, Any]) -> str:
        if idempotency_key not in self._items:
            self._items[idempotency_key] = {
                "id": idempotency_key,
                "workflow": workflow_name,
                "payload": dict(payload),
            }
        return idempotency_key

    def drain_pending(self, limit: int = 10) -> list[dict[str, Any]]:
        out: list[dict[str, Any]] = []
        while self._items and len(out) < limit:
            _, item = self._items.popitem(last=False)
            out.append(item)
        return out


def ai_disclosure_headers(
    disclosed: bool = True,
    *,
    agent_urn: str = "urn:x-sysruna:agent:sysruna/fromfive@0.2.2",
) -> dict[str, str]:
    """KR AI Basic Act Art. 31 & EU AI Act Art. 50 default AI disclosure headers."""
    return {
        "X-AI-Generated": "true" if disclosed else "false",
        "X-AI-Disclosure-Version": "1",
        "X-AI-Disclosure-Jurisdiction": "KR-AI-Basic-Act-Art31,EU-AI-Act-Art50",
        "X-AI-Agent": agent_urn,
    }
