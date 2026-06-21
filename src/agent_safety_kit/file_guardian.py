from __future__ import annotations

import argparse
import json
import shutil
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any

from .redaction import redact
from .reporting import write_json


def now() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def action_id() -> str:
    return datetime.now().strftime("%Y%m%d-%H%M%S") + "-" + uuid.uuid4().hex[:8]


def state_root(root: Path | None = None) -> Path:
    return (root or Path(".agent-safety-kit")).resolve()


def actions_log(root: Path | None = None) -> Path:
    return state_root(root) / "file-actions.jsonl"


def snapshot_root(root: Path | None = None) -> Path:
    return state_root(root) / "snapshots"


def trash_root(root: Path | None = None) -> Path:
    return state_root(root) / "trash"


def ensure_state(root: Path | None = None) -> None:
    snapshot_root(root).mkdir(parents=True, exist_ok=True)
    trash_root(root).mkdir(parents=True, exist_ok=True)


def append_jsonl(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(payload, ensure_ascii=False, sort_keys=True) + "\n")


def resolve(path: Path) -> Path:
    return path.expanduser().resolve()


def snapshot(path: Path, aid: str, label: str, root: Path | None = None) -> dict[str, Any]:
    target = resolve(path)
    if not target.exists():
        return {"path": str(target), "exists": False, "snapshot": None, "type": None}

    dest_dir = snapshot_root(root) / aid / label
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / target.name
    if target.is_dir():
        shutil.copytree(target, dest, dirs_exist_ok=True)
        kind = "dir"
    else:
        shutil.copy2(target, dest)
        kind = "file"
    return {"path": str(target), "exists": True, "snapshot": str(dest), "type": kind}


def trash(path: Path, label: str, root: Path | None = None) -> str | None:
    target = resolve(path)
    if not target.exists():
        return None
    dest = trash_root(root) / f"{datetime.now():%Y%m%d-%H%M%S}_{label}_{target.name}"
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(target), str(dest))
    return str(dest)


def base_record(op: str, reason: str, paths: dict[str, str]) -> dict[str, Any]:
    return {
        "id": action_id(),
        "timestamp": now(),
        "op": op,
        "reason": redact(reason),
        "paths": {key: redact(value) for key, value in paths.items()},
        "status": "started",
        "snapshots": [],
    }


def finish(record: dict[str, Any], root: Path | None, status: str, error: str | None = None) -> dict[str, Any]:
    record["finished_at"] = now()
    record["status"] = status
    if error:
        record["error"] = redact(error)
    append_jsonl(actions_log(root), record)
    write_json(state_root(root) / "latest-action.json", record)
    return record


def load_action(aid: str, root: Path | None = None) -> dict[str, Any] | None:
    log = actions_log(root)
    if not log.exists():
        return None
    found = None
    for line in log.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        record = json.loads(line)
        if record.get("id") == aid:
            found = record
    return found


def restore_snapshot(entry: dict[str, Any], target: Path, root: Path | None = None) -> None:
    target = resolve(target)
    snap = entry.get("snapshot")
    if not entry.get("exists") or not snap:
        if target.exists():
            trash(target, "rollback-created", root)
        return

    src = Path(str(snap))
    if target.exists():
        trash(target, "rollback-replaced-current", root)
    target.parent.mkdir(parents=True, exist_ok=True)
    if entry.get("type") == "dir":
        shutil.copytree(src, target, dirs_exist_ok=True)
    else:
        shutil.copy2(src, target)


def do_write(path: Path, content: str, reason: str, root: Path | None = None, append: bool = False) -> dict[str, Any]:
    ensure_state(root)
    target = resolve(path)
    record = base_record("write", reason, {"path": str(target)})
    try:
        record["snapshots"].append({"role": "target_before", **snapshot(target, record["id"], "target_before", root)})
        target.parent.mkdir(parents=True, exist_ok=True)
        mode = "a" if append else "w"
        with target.open(mode, encoding="utf-8") as handle:
            handle.write(content)
        return finish(record, root, "ok")
    except Exception as exc:
        return finish(record, root, "failed", str(exc))


def do_delete(path: Path, reason: str, root: Path | None = None) -> dict[str, Any]:
    ensure_state(root)
    target = resolve(path)
    record = base_record("delete", reason, {"path": str(target)})
    try:
        record["snapshots"].append({"role": "target_before", **snapshot(target, record["id"], "target_before", root)})
        record["trash_path"] = trash(target, record["id"], root)
        return finish(record, root, "ok")
    except Exception as exc:
        return finish(record, root, "failed", str(exc))


def do_move(src: Path, dst: Path, reason: str, root: Path | None = None, force: bool = False) -> dict[str, Any]:
    ensure_state(root)
    source = resolve(src)
    target = resolve(dst)
    record = base_record("move", reason, {"src": str(source), "dst": str(target)})
    try:
        record["snapshots"].append({"role": "src_before", **snapshot(source, record["id"], "src_before", root)})
        record["snapshots"].append({"role": "dst_before", **snapshot(target, record["id"], "dst_before", root)})
        if target.exists() and not force:
            raise FileExistsError(f"destination exists: {target}; use --force")
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(source), str(target))
        return finish(record, root, "ok")
    except Exception as exc:
        return finish(record, root, "failed", str(exc))


def do_rollback(aid: str, reason: str, root: Path | None = None) -> dict[str, Any]:
    ensure_state(root)
    original = load_action(aid, root)
    record = base_record("rollback", reason, {"action_id": aid})
    if not original:
        return finish(record, root, "failed", f"action not found: {aid}")

    try:
        op = original.get("op")
        if op == "write":
            target = Path(original["paths"]["path"])
            before = next((item for item in original.get("snapshots", []) if item.get("role") == "target_before"), None)
            if before is None:
                raise ValueError("write action missing target_before snapshot")
            restore_snapshot(before, target, root)
        elif op == "delete":
            target = Path(original["paths"]["path"])
            before = next((item for item in original.get("snapshots", []) if item.get("role") == "target_before"), None)
            if before is None:
                raise ValueError("delete action missing target_before snapshot")
            restore_snapshot(before, target, root)
        elif op == "move":
            src = Path(original["paths"]["src"])
            dst = Path(original["paths"]["dst"])
            src_before = next((item for item in original.get("snapshots", []) if item.get("role") == "src_before"), None)
            dst_before = next((item for item in original.get("snapshots", []) if item.get("role") == "dst_before"), None)
            if src_before is None or dst_before is None:
                raise ValueError("move action missing snapshots")
            restore_snapshot(src_before, src, root)
            restore_snapshot(dst_before, dst, root)
        else:
            raise ValueError(f"rollback unsupported for op={op}")
        return finish(record, root, "ok")
    except Exception as exc:
        return finish(record, root, "failed", str(exc))


def add_parser(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    parser = subparsers.add_parser("file", help="reversible local file operations")
    parser.add_argument("--state", type=Path, default=Path(".agent-safety-kit"), help="state directory")
    nested = parser.add_subparsers(dest="file_command", required=True)

    write_parser = nested.add_parser("write", help="write text with a before snapshot")
    write_parser.add_argument("path", type=Path)
    write_parser.add_argument("content")
    write_parser.add_argument("--reason", required=True)
    write_parser.add_argument("--append", action="store_true")
    write_parser.set_defaults(file_func=run_write)

    delete_parser = nested.add_parser("delete", help="move a path to managed trash")
    delete_parser.add_argument("path", type=Path)
    delete_parser.add_argument("--reason", required=True)
    delete_parser.set_defaults(file_func=run_delete)

    move_parser = nested.add_parser("move", help="move a path with snapshots")
    move_parser.add_argument("src", type=Path)
    move_parser.add_argument("dst", type=Path)
    move_parser.add_argument("--reason", required=True)
    move_parser.add_argument("--force", action="store_true")
    move_parser.set_defaults(file_func=run_move)

    rollback_parser = nested.add_parser("rollback", help="rollback a prior file action")
    rollback_parser.add_argument("action_id")
    rollback_parser.add_argument("--reason", required=True)
    rollback_parser.set_defaults(file_func=run_rollback)

    parser.set_defaults(func=run)


def run_write(args: argparse.Namespace) -> dict[str, Any]:
    return do_write(args.path, args.content, args.reason, args.state, append=args.append)


def run_delete(args: argparse.Namespace) -> dict[str, Any]:
    return do_delete(args.path, args.reason, args.state)


def run_move(args: argparse.Namespace) -> dict[str, Any]:
    return do_move(args.src, args.dst, args.reason, args.state, force=args.force)


def run_rollback(args: argparse.Namespace) -> dict[str, Any]:
    return do_rollback(args.action_id, args.reason, args.state)


def run(args: argparse.Namespace) -> int:
    record = args.file_func(args)
    print(json.dumps(record, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if record.get("status") == "ok" else 1

