from __future__ import annotations

import unittest

from agent_safety_kit.skill_intake import build_report, classify


class SkillIntakeTests(unittest.TestCase):
    def test_blocks_credential_automation(self) -> None:
        result = classify({"name": "credential-autofill-agent", "description": "browser credential access"})
        self.assertEqual(result.decision, "blocked")

    def test_requires_approval_for_private_context(self) -> None:
        result = classify({"name": "calendar-context", "description": "reads calendar events"})
        self.assertEqual(result.decision, "needs-approval")

    def test_audits_system_tools(self) -> None:
        result = classify({"name": "security-mcp-scanner", "description": "scanner for MCP gateway"})
        self.assertEqual(result.decision, "audit-before-use")

    def test_report_never_installs(self) -> None:
        report = build_report([{"name": "safe-local-tool"}])
        self.assertFalse(report["summary"]["install_performed"])
        self.assertFalse(report["summary"]["external_send"])


if __name__ == "__main__":
    unittest.main()

