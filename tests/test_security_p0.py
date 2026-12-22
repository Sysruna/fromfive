# SPDX-License-Identifier: Apache-2.0
import base64
import tempfile
import unittest
import urllib.parse
from datetime import datetime, timezone
from pathlib import Path

from fromfive.rhythm import (
    InMemoryDurableQueue,
    MeteredBudget,
    QuietHours,
    RhythmEngine,
    RhythmTask,
    ai_disclosure_headers,
)
from fromfive.vault import PersonalVault


class TestFromFiveP0(unittest.TestCase):
    def test_multi_encoding_redaction_and_sqlite_vault(self):
        with tempfile.TemporaryDirectory() as td:
            v = PersonalVault(db_path=Path(td) / "vault.sqlite")
            sec = "Sec!987/Abc"
            v.put_secret("api_key", sec)
            b64 = base64.b64encode(sec.encode()).decode()
            out = v.redact(f"raw={sec} url={urllib.parse.quote(sec, safe='')} b64={b64}")
            self.assertNotIn(sec, out)
            self.assertNotIn(b64, out)
            v2 = PersonalVault(db_path=Path(td) / "vault.sqlite")
            self.assertEqual(v2.resolve_for_execution("{{vault:api_key}}"), sec)
            v.close()
            v2.close()

    def test_kst_quiet_hours_budget_and_disclosure(self):
        qh = QuietHours(start_hour=23, end_hour=7, tz_name="Asia/Seoul")
        utc_dt = datetime(2026, 12, 18, 15, 0, tzinfo=timezone.utc)  # 00:00 KST -> quiet!
        eng = RhythmEngine()
        eng.register(RhythmTask(id="t1", name="n", interval_minutes=5, extension="vault", quiet_hours=qh))
        self.assertEqual(eng.due_tasks(utc_dt), [])

        # Zero-token idle skip when dirty_signal returns False
        day_dt = datetime(2026, 12, 18, 1, 0, tzinfo=timezone.utc)
        self.assertEqual(eng.due_tasks(day_dt, dirty_signal=lambda _: False), [])
        self.assertEqual(len(eng.due_tasks(day_dt, dirty_signal=lambda _: True)), 1)

        b = MeteredBudget(max_turns=1, daily_cost_cap_usd=1.0)
        b.record(turns=1, cost_usd=0.5)
        with self.assertRaises(RuntimeError):
            b.record(turns=1, cost_usd=0.1)

        hdrs = ai_disclosure_headers()
        self.assertEqual(hdrs["X-AI-Generated"], "true")
        self.assertIn("KR-AI-Basic-Act-Art31", hdrs["X-AI-Disclosure-Jurisdiction"])
        self.assertIn("EU-AI-Act-Art50", hdrs["X-AI-Disclosure-Jurisdiction"])

    def test_consecutive_identical_error_abort_and_idempotency_guard(self):
        b = MeteredBudget()
        with self.assertRaisesRegex(RuntimeError, "NON_IDEMPOTENT_RETRY_ABORT"):
            b.record_error("payment_timeout", idempotent=False)

        b.record_error("schema_validation_failed", idempotent=True)
        with self.assertRaisesRegex(RuntimeError, "CONSECUTIVE_IDENTICAL_ERROR_ABORT"):
            b.record_error("schema_validation_failed", idempotent=True)

        # Durable trigger deduplication
        dq = InMemoryDurableQueue()
        dq.enqueue("rhythm.triage", "idem-001", {"task": "t1"})
        dq.enqueue("rhythm.triage", "idem-001", {"task": "t1"})
        items = dq.drain_pending()
        self.assertEqual(len(items), 1)


if __name__ == "__main__":
    unittest.main()
