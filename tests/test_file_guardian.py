from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from agent_safety_kit.file_guardian import do_delete, do_rollback, do_write, load_action


class FileGuardianTests(unittest.TestCase):
    def test_write_delete_and_rollback(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "state"
            target = Path(tmp) / "demo.txt"

            write = do_write(target, "hello", "unit test", root)
            self.assertEqual(write["status"], "ok")
            self.assertEqual(target.read_text(encoding="utf-8"), "hello")

            delete = do_delete(target, "unit test delete", root)
            self.assertEqual(delete["status"], "ok")
            self.assertFalse(target.exists())

            rollback = do_rollback(delete["id"], "unit test rollback", root)
            self.assertEqual(rollback["status"], "ok")
            self.assertEqual(target.read_text(encoding="utf-8"), "hello")

            self.assertIsNotNone(load_action(write["id"], root))


if __name__ == "__main__":
    unittest.main()

