"""Report availability and duplicate links without printing paths or content."""
import json
from pathlib import Path

from prime_feed.cli import SnapshotParser, load_snapshot
from .core import MAX_SOURCES, collect_snapshots, exit_status


def main(argv=None):
    parser = SnapshotParser(description="PRIME CORE Open — offline RSS and Atom coverage")
    commands = parser.add_subparsers(dest="command", required=True)
    scan = commands.add_parser("scan", help="Count links across local feed files.")
    scan.add_argument("snapshots", nargs="+", type=Path)
    args = parser.parse_args(argv)
    if len(args.snapshots) > MAX_SOURCES:
        print(json.dumps({"status": "invalid_input"}))
        return 2
    snapshots = {
        f"source_{i}": load_snapshot(path)
        for i, path in enumerate(args.snapshots, start=1)
    }
    report, _ = collect_snapshots(snapshots)
    print(json.dumps(report, indent=2))
    return exit_status(report)


if __name__ == "__main__":
    raise SystemExit(main())
