# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ActionDecision:
    allowed: bool
    reason: str


class StandaloneSafetyGate:
    """Built-in HITL confirmation gate and global kill-switch (zero external deps)."""

    SENSITIVE_ACTIONS = frozenset({"payment", "outbound_call", "form_submit", "destructive_write"})

    def __init__(self) -> None:
        self.kill_switch_armed: bool = False
        self._one_time_approvals: set[str] = set()

    def arm_kill_switch(self) -> None:
        self.kill_switch_armed = True
        self._one_time_approvals.clear()

    def disarm_kill_switch(self) -> None:
        self.kill_switch_armed = False

    def approve_once(self, action_id: str) -> None:
        if self.kill_switch_armed:
            raise RuntimeError("Cannot approve action while kill-switch is armed")
        self._one_time_approvals.add(action_id)

    def check(self, action_id: str, action_type: str, requires_hitl: bool = False) -> ActionDecision:
        if self.kill_switch_armed:
            return ActionDecision(False, "blocked_by_kill_switch")
        needs_approval = requires_hitl or action_type in self.SENSITIVE_ACTIONS
        if not needs_approval:
            return ActionDecision(True, "allowed_low_risk")
        if action_id in self._one_time_approvals:
            self._one_time_approvals.remove(action_id)
            return ActionDecision(True, "allowed_by_hitl_once")
        return ActionDecision(False, "hitl_approval_required")
