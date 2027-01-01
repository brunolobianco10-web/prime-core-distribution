"""Report availability and duplicate links without printing paths or content."""
import json
from pathlib import Path

from prime_feed.cli import SnapshotParser, load_snapshot
from .core import MAX_SOURCES, _collect_sources, exit_status


def _revision(text):
    if (not text.isascii() or not text.isdecimal() or text.startswith("0")
            or len(text) > 7 or int(text) > 1_000_000):
        raise ValueError("invalid_revision")
    return int(text)


def main(argv=None):
    parser = SnapshotParser(description="PRIME CORE Open — offline RSS and Atom tools")
    commands = parser.add_subparsers(dest="command", required=True)
    scan = commands.add_parser("scan", help="Count links across local feed files.")
    scan.add_argument("snapshots", nargs="+", type=Path)
    radar = commands.add_parser("radar", help="Track synthetic contest deadlines offline.")
    tasks = radar.add_subparsers(dest="task", required=True)
    ingest = tasks.add_parser("ingest", help="Atomically import 1–20 RSS or Atom files.")
    ingest.add_argument("--source", required=True, help="Neutral source label, e.g. BOARD.")
    ingest.add_argument("--contest", help="Bind all records to one contest. Requires --revision.")
    ingest.add_argument("--revision", type=_revision, help="Positive version number for --contest.")
    ingest.add_argument("snapshots", type=Path, nargs="+")
    show = tasks.add_parser("show", help="Replay one contest with evidence.")
    show.add_argument("--contest", required=True, help="Stable ID, e.g. SERRA-2027-04.")
    show.add_argument("--as-of", type=_revision, help="Include revisions up to this number.")
    show.add_argument("--html", action="store_true", help="Render a standalone report in Portuguese.")
    show.add_argument("--current", action="store_true", help="Omit earlier events from the report.")
    overview = tasks.add_parser("list", help="List current dates and unresolved conflicts.")
    overview.add_argument("--review-only", action="store_true", help="Only show conflicts.")
    for task in (ingest, show, overview):
        task.add_argument("--db", required=True, type=Path, help="Trusted local .sqlite path.")
    args = parser.parse_args(argv)
    if args.command == "radar":
        return _radar(args)
    if len(args.snapshots) > MAX_SOURCES:
        print(json.dumps({"status": "invalid_input"}))
        return 2
    paths = {
        f"source_{i}": path
        for i, path in enumerate(args.snapshots, start=1)
    }
    report, _ = _collect_sources(paths, load_snapshot)
    print(json.dumps(report, indent=2))
    return exit_status(report)


def _radar(args):
    import sqlite3
    from . import radar

    try:
        if args.task == "ingest":
            report = radar.ingest(args.db, args.source, args.snapshots,
                                  contest=args.contest, revision=args.revision)
        elif args.task == "show":
            report = radar.show(args.db, args.contest, history=not args.current, as_of=args.as_of)
        else:
            report = radar.overview(args.db, review_only=args.review_only)
    except radar.RadarError as exc:
        error = {"error_code": exc.code}
        if exc.file_index is not None:
            error["file_index"] = exc.file_index
        print(json.dumps(error))
        return 2
    except (OSError, sqlite3.Error):
        print(json.dumps({"error_code": "database_unavailable"}))
        return 3
    if args.task == "show" and args.html:
        from .report import render
        print(render(report, as_of=args.as_of))
    else:
        print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
