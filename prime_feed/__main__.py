"""Command-line entry point for PRIME Feed."""
import argparse
import json
from pathlib import Path

from .changes import compare_snapshots, inspect_snapshot
from .snapshots import read_bounded


def _load(path: Path) -> bytes | None:
    try:
        return read_bounded(path)
    except (OSError, ValueError):
        # A missing, unreadable or oversized file is not an empty feed.
        return None


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check local RSS 2.0 or Atom snapshots.")
    commands = parser.add_subparsers(dest="command", required=True)
    inspect = commands.add_parser("inspect", help="Find invalid and repeated rows.")
    inspect.add_argument("snapshot", type=Path)
    diff = commands.add_parser("diff", help="Compare the same source at two points in time.")
    diff.add_argument("before", type=Path)
    diff.add_argument("after", type=Path)
    args = parser.parse_args(argv)

    if args.command == "inspect":
        report = inspect_snapshot(_load(args.snapshot))
        code = 0 if report["ok"] else 3
    else:
        report = compare_snapshots(_load(args.before), _load(args.after))
        code = {"healthy": 0, "partial_error": 2, "all_sources_failed": 3}[report["status"]]
    print(json.dumps(report, indent=2))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
