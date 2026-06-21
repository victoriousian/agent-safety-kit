from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from agent_safety_kit.session_watchdog import build_checkpoint


class SessionWatchdogTests(unittest.TestCase):
    def test_checkpoint_warns_on_missing_report(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "README.md").write_text("demo\n", encoding="utf-8")
            checkpoint = build_checkpoint(
                {
                    "root": str(root),
                    "artifacts": ["README.md"],
                    "reports": ["missing.json"],
                    "next_reads": ["README.md"],
                }
            )
            self.assertEqual(checkpoint["status"], "warn")
            self.assertEqual(checkpoint["summary"]["missing_count"], 1)
            self.assertFalse(checkpoint["summary"]["external_send"])


if __name__ == "__main__":
    unittest.main()

