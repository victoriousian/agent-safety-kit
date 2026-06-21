from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

from .redaction import contains_secret, redact
from .reporting import read_json, write_json


BLOCK_KEYWORDS = {
    "autoresponder",
    "autonomous-executor",
    "credential",
    "password",
    "token",
    "keychain",
    "1password",
    "bitwarden",
    "browser-control",
    "social-agent",
}

APPROVAL_KEYWORDS = {
    "contacts",
    "health",
    "focus",
    "calendar",
    "gmail",
    "email",
    "messages",
    "beeper",
    "whatsapp",
    "telegram",
    "slack",
}

AUDIT_KEYWORDS = {
    "mcp",
    "security",
    "scanner",
    "gateway",
    "auth",
    "network",
    "shell",
    "daemon",
    "browser",
}


@dataclass
class IntakeResult:
    name: str
    decision: str
    risk: str
    reason: str
    source: str = ""
    next_action: str = ""


def now() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def field_text(candidate: dict[str, Any]) -> str:
    parts = [
        candidate.get("name", ""),
        candidate.get("description", ""),
        candidate.get("source", ""),
        " ".join(candidate.get("capabilities", []) if isinstance(candidate.get("capabilities"), list) else []),
    ]
    return redact(" ".join(str(part) for part in parts)).lower()


def classify(candidate: dict[str, Any]) -> IntakeResult:
    name = redact(candidate.get("name") or "unnamed")
    source = redact(candidate.get("source") or "")
    text = field_text(candidate)

    if contains_secret(json.dumps(candidate, ensure_ascii=False)):
        return IntakeResult(
            name=name,
            source=source,
            decision="blocked",
            risk="secret-material",
            reason="candidate metadata appears to contain a secret-like value",
            next_action="remove the secret, rotate it if real, and review from clean metadata",
        )

    if any(keyword in text for keyword in BLOCK_KEYWORDS):
        return IntakeResult(
            name=name,
            source=source,
            decision="blocked",
            risk="high-blast-radius",
            reason="candidate can touch credentials, external actions, or broad automation",
            next_action="do not install without a separate security review and explicit approval",
        )

    if any(keyword in text for keyword in APPROVAL_KEYWORDS):
        return IntakeResult(
            name=name,
            source=source,
            decision="needs-approval",
            risk="private-data",
            reason="candidate may read personal communications, calendar, contacts, health, or activity state",
            next_action="obtain owner/admin approval and prefer export-based or read-only access first",
        )

    if any(keyword in text for keyword in AUDIT_KEYWORDS):
        return IntakeResult(
            name=name,
            source=source,
            decision="audit-before-use",
            risk="system-or-network",
            reason="candidate may affect auth, network, shell, browser, daemon, or security tooling",
            next_action="inspect source, permissions, install script, and network behavior before use",
        )

    return IntakeResult(
        name=name,
        source=source,
        decision="safe-to-review",
        risk="low",
        reason="no obvious private-data, credential, external-action, or system-control marker found",
        next_action="review source and tests before installation",
    )


def build_report(candidates: list[dict[str, Any]]) -> dict[str, Any]:
    results = [classify(candidate) for candidate in candidates]
    counts = {decision: sum(1 for result in results if result.decision == decision) for decision in {
        "safe-to-review",
        "needs-approval",
        "audit-before-use",
        "blocked",
    }}
    return {
        "schema": "agent-safety-kit.skill-intake.v1",
        "generated_at": now(),
        "status": "ok",
        "summary": {
            "total": len(results),
            **counts,
            "install_performed": False,
            "external_send": False,
            "secret_values_logged": False,
        },
        "results": [asdict(result) for result in results],
    }


def load_candidates(path: Path) -> list[dict[str, Any]]:
    data = read_json(path)
    if isinstance(data, list):
        return [item for item in data if isinstance(item, dict)]
    if isinstance(data, dict) and isinstance(data.get("candidates"), list):
        return [item for item in data["candidates"] if isinstance(item, dict)]
    raise ValueError("expected a JSON list or an object with a candidates list")


def add_parser(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    parser = subparsers.add_parser("skill-intake", help="classify community skills before installation")
    parser.add_argument("input", type=Path, help="JSON file containing candidate skills")
    parser.add_argument("--out", type=Path, default=Path("reports/skill-intake.json"), help="output JSON report")
    parser.set_defaults(func=run)


def run(args: argparse.Namespace) -> int:
    payload = build_report(load_candidates(args.input))
    write_json(args.out, payload)
    print(json.dumps(payload["summary"], ensure_ascii=False, sort_keys=True))
    return 0

