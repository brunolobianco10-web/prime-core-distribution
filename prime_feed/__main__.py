"""Command-line entry point for PRIME Feed."""
import json
from pathlib import Path

from .changes import compare_snapshots, inspect_snapshot
from .cli import SnapshotParser, load_snapshot


def main(argv=None):
    parser = SnapshotParser(description="Check local RSS 2.0 or Atom snapshots.")
    commands = parser.add_subparsers(dest="command", required=True)
    inspect = commands.add_parser("inspect", help="Find invalid and repeated rows.")
    inspect.add_argument("snapshot", type=Path)
    diff = commands.add_parser("diff", help="Compare the same source at two points in time.")
    diff.add_argument("before", type=Path)
    diff.add_argument("after", type=Path)
    args = parser.parse_args(argv)

    if args.command == "inspect":
        report = inspect_snapshot(load_snapshot(args.snapshot))
        code = 0 if report["ok"] else 3
    else:
        report = compare_snapshots(load_snapshot(args.before), load_snapshot(args.after))
        code = {"healthy": 0, "partial_error": 2, "all_sources_failed": 3}[report["status"]]
    print(json.dumps(report, indent=2))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
