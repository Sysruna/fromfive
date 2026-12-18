# SPDX-License-Identifier: Apache-2.0
import base64, tempfile, unittest, urllib.parse
from datetime import datetime, timezone
from pathlib import Path
from fromfive.rhythm import MeteredBudget, QuietHours, RhythmEngine, RhythmTask, ai_disclosure_headers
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

    def test_kst_quiet_hours_budget_and_disclosure(self):
        qh = QuietHours(start_hour=23, end_hour=7, tz_name="Asia/Seoul")
        utc_dt = datetime(2026, 12, 18, 15, 0, tzinfo=timezone.utc)  # 00:00 KST -> quiet!
        eng = RhythmEngine()
        eng.register(RhythmTask(id="t1", name="n", interval_minutes=5, extension="vault", quiet_hours=qh))
        self.assertEqual(eng.due_tasks(utc_dt), [])
        b = MeteredBudget(max_turns=1, daily_cost_cap_usd=1.0)
        b.record(turns=1, cost_usd=0.5)
        with self.assertRaises(RuntimeError):
            b.record(turns=1, cost_usd=0.1)
        self.assertEqual(ai_disclosure_headers()["X-AI-Generated"], "true")

if __name__ == "__main__":
    unittest.main()
