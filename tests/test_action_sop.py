import tempfile
import unittest
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from fromfive.action_sop import list_action_sops, load_action_sop


class ActionSopTest(unittest.TestCase):
    def test_load_and_list_action_sop(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td) / "scheduled-actions" / "daily-check"
            d.mkdir(parents=True)
            (d / "action.md").write_text(
                "---\nschedule: '0 9 * * *'\nrisk_level: L0\nscript_path: scripts/check.py\ntimeout_sec: 15\n---\n# Daily Check\nRun zero-token probe.\n",
                encoding="utf-8",
            )
            sop = load_action_sop(td, "daily-check")
            self.assertEqual(sop.risk_level, "L0")
            self.assertEqual(sop.script_path, "scripts/check.py")
            self.assertEqual(sop.timeout_sec, 15)
            self.assertEqual(len(list_action_sops(td)), 1)

    def test_blocks_traversal_and_unsafe_script_path(self):
        with tempfile.TemporaryDirectory() as td:
            with self.assertRaises(ValueError):
                load_action_sop(td, "../evil")
            d = Path(td) / "scheduled-actions" / "bad-sop"
            d.mkdir(parents=True)
            (d / "action.md").write_text(
                "---\nscript_path: ../../bin/sh\nrisk_level: L0\n---\nBad\n",
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                load_action_sop(td, "bad-sop")


if __name__ == "__main__":
    unittest.main()
