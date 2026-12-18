# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from typing import Optional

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
    quiet_hours: Optional[QuietHours] = None
    last_run_at: Optional[datetime] = None

    def __post_init__(self) -> None:
        if self.interval_minutes < MIN_RHYTHM_MINUTES:
            raise ValueError(f"interval_minutes must be >= {MIN_RHYTHM_MINUTES} (FromFive floor)")
        if self.extension not in {"browser", "vault", "voice", "tasks"}:
            raise ValueError(f"Unknown built-in extension: {self.extension}")


class RhythmEngine:
    """Multi-rhythm scheduler starting from 5-minute intervals."""

    def __init__(self) -> None:
        self._tasks: dict[str, RhythmTask] = {}

    def register(self, task: RhythmTask) -> None:
        self._tasks[task.id] = task

    def due_tasks(self, now: datetime) -> list[RhythmTask]:
        due: list[RhythmTask] = []
        for task in self._tasks.values():
            if task.quiet_hours and task.quiet_hours.is_quiet(task.quiet_hours.local_hour(now)):
                continue
            if task.last_run_at is None:
                due.append(task)
            elif now - task.last_run_at >= timedelta(minutes=task.interval_minutes):
                due.append(task)
        return due

    def mark_ran(self, task_id: str, at: datetime) -> None:
        self._tasks[task_id].last_run_at = at

    def list_tasks(self) -> list[RhythmTask]:
        return list(self._tasks.values())


@dataclass
class MeteredBudget:
    """P7/P8 Fail-Closed runtime turn, token & daily cost circuit breaker."""
    max_turns: int = 12
    max_tokens: int = 60_000
    daily_cost_cap_usd: float = 2.0
    turns_used: int = 0
    tokens_used: int = 0
    cost_usd: float = 0.0

    def record(self, *, turns: int = 1, tokens: int = 0, cost_usd: float = 0.0) -> None:
        self.turns_used += turns
        self.tokens_used += tokens
        self.cost_usd += cost_usd
        if self.turns_used > self.max_turns or self.tokens_used > self.max_tokens or self.cost_usd > self.daily_cost_cap_usd:
            raise RuntimeError("COST_CIRCUIT_BREAKER_TRIPPED")


def ai_disclosure_headers(disclosed: bool = True) -> dict[str, str]:
    """EU AI Act Art. 50 default AI disclosure header."""
    return {"X-AI-Generated": "true" if disclosed else "false"}
