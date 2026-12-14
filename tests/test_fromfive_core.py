# SPDX-License-Identifier: Apache-2.0
import unittest
from datetime import datetime, timedelta

from fromfive.cli import validate_repo
from fromfive.hitl import StandaloneSafetyGate
from fromfive.plugins import PluginRegistry
from fromfive.rhythm import QuietHours, RhythmEngine, RhythmTask
from fromfive.vault import PersonalVault


class TestFromFiveStandalone(unittest.TestCase):
    def test_rhythm_floor_and_quiet_hours(self):
        with self.assertRaises(ValueError):
            RhythmTask(id="too-fast", name="1m", interval_minutes=1, extension="tasks")

        engine = RhythmEngine()
        task = RhythmTask(
            id="triage-5m",
            name="5m check",
            interval_minutes=5,
            extension="tasks",
            quiet_hours=QuietHours(23, 7),
        )
        engine.register(task)

        # Quiet at 02:00
        self.assertEqual(engine.due_tasks(datetime(2026, 12, 15, 2, 0)), [])
        # Due at 08:00
        t0 = datetime(2026, 12, 15, 8, 0)
        self.assertEqual(len(engine.due_tasks(t0)), 1)
        engine.mark_ran("triage-5m", t0)
        # Not due after 4 minutes, due after 5 minutes
        self.assertEqual(engine.due_tasks(t0 + timedelta(minutes=4)), [])
        self.assertEqual(len(engine.due_tasks(t0 + timedelta(minutes=5))), 1)

    def test_vault_zero_echo_and_late_binding(self):
        vault = PersonalVault()
        handle = vault.put_secret("api_key", "sk-live-secret-12345")
        self.assertEqual(handle, "{{vault:api_key}}")
        resolved = vault.resolve_for_execution(f"Bearer {handle}")
        self.assertEqual(resolved, "Bearer sk-live-secret-12345")
        redacted = vault.redact("Auth failed with sk-live-secret-12345")
        self.assertNotIn("sk-live-secret-12345", redacted)
        self.assertIn("[REDACTED:{{vault:api_key}}]", redacted)

    def test_standalone_hitl_and_kill_switch(self):
        gate = StandaloneSafetyGate()
        self.assertTrue(gate.check("act-1", "read_note").allowed)
        self.assertFalse(gate.check("act-2", "payment").allowed)

        gate.approve_once("act-2")
        self.assertTrue(gate.check("act-2", "payment").allowed)
        # One-time approval consumed
        self.assertFalse(gate.check("act-2", "payment").allowed)

        gate.arm_kill_switch()
        self.assertFalse(gate.check("act-3", "read_note").allowed)

    def test_zero_forced_plugins_and_repo_validation(self):
        reg = PluginRegistry()
        self.assertEqual(reg.enabled_names(), [])
        self.assertEqual(validate_repo(), [])


if __name__ == "__main__":
    unittest.main()
