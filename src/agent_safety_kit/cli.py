from __future__ import annotations

import argparse

from . import __version__
from . import file_guardian, session_watchdog, skill_intake


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="askit", description="Agent Safety Kit")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    subparsers = parser.add_subparsers(dest="command", required=True)
    file_guardian.add_parser(subparsers)
    skill_intake.add_parser(subparsers)
    session_watchdog.add_parser(subparsers)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())

