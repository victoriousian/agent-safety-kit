from __future__ import annotations

import argparse
import json
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Any

from .redaction import redact
from .reporting import read_json, write_json


def now() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def path_snapshot(path: Path) -> dict[str, Any]:
    target = path.expanduser()
    exists = target.exists()
    return {
        "path": redact(str(target)),
        "exists": exists,
        "mtime": datetime.fromtimestamp(target.stat().st_mtime).astimezone().isoformat(timespec="seconds") if exists else None,
        "size_bytes": target.stat().st_size if exists else None,
    }


def run_git_status(cwd: Path) -> dict[str, Any]:
    try:
        proc = subprocess.run(["git", "status", "--short"], cwd=str(cwd), text=True, capture_output=True, timeout=8)
        lines = [line for line in proc.stdout.splitlines() if line.strip()]
        return {"available": proc.returncode == 0, "dirty_count": len(lines), "sample": [redact(line) for line in lines[:12]]}
    except Exception as exc:
        return {"available": False, "error": redact(str(exc))}


def build_checkpoint(config: dict[str, Any]) -> dict[str, Any]:
    root = Path(config.get("root") or ".").expanduser().resolve()
    artifact_paths = [Path(item) for item in config.get("artifacts", []) if isinstance(item, str)]
    report_paths = [Path(item) for item in config.get("reports", []) if isinstance(item, str)]
    next_reads = [redact(item) for item in config.get("next_reads", []) if isinstance(item, str)]

    artifacts = [path_snapshot(root / path if not path.is_absolute() else path) for path in artifact_paths]
    reports = [path_snapshot(root / path if not path.is_absolute() else path) for path in report_paths]
    missing = [item for item in artifacts + reports if not item["exists"]]

    status = "ok" if not missing else "warn"
    return {
        "schema": "agent-safety-kit.session-watchdog.v1",
        "generated_at": now(),
        "status": status,
        "root": redact(str(root)),
        "summary": {
            "artifact_count": len(artifacts),
            "report_count": len(reports),
            "missing_count": len(missing),
            "external_send": False,
            "runtime_mutation": False,
            "secret_values_logged": False,
        },
        "git": run_git_status(root),
        "artifacts": artifacts,
        "reports": reports,
        "next_reads": next_reads,
        "notes": [redact(item) for item in config.get("notes", []) if isinstance(item, str)],
    }


def add_parser(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    parser = subparsers.add_parser("checkpoint", help="write a local session continuity checkpoint")
    parser.add_argument("--config", type=Path, required=True, help="checkpoint config JSON")
    parser.add_argument("--out", type=Path, default=Path("reports/checkpoint.json"), help="output JSON report")
    parser.set_defaults(func=run)


def run(args: argparse.Namespace) -> int:
    payload = build_checkpoint(read_json(args.config))
    write_json(args.out, payload)
    print(json.dumps(payload["summary"], ensure_ascii=False, sort_keys=True))
    return 0

