"""Validate ordered, replayed and reversed imports of synthetic local notices."""

import argparse
from datetime import date, timedelta
import hashlib
import json
from pathlib import Path
import sys
import tempfile
from time import perf_counter

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from prime_core.radar import ingest, show


SOURCE = "BOARD"
ROWS = 100
BATCH = 20


def deadline(number, revision):
    return date(2027, 1, 1) + timedelta(days=number % 27 + 2 * revision)


def fixtures(folder, contests, revisions):
    """Vary deadlines without changing a contest's title or link."""
    paths, digests = [], {}
    for revision in range(1, revisions + 1):
        for first in range(1, contests + 1, ROWS):
            path = folder / f"batch-{first}-{revision}.rss"
            with path.open("w", encoding="utf-8", newline="\n") as stream:
                stream.write('<rss version="2.0"><channel>\n')
                for number in range(first, first + ROWS):
                    due = deadline(number, revision)
                    stream.write(
                        f"<item><title>Edital {number}</title>"
                        f"<link>https://example.org/{number}</link>"
                        f'<pc:notice xmlns:pc="urn:prime:radar:1" '
                        f'contest="SERRA-2027-{number}" revision="{revision}"/>'
                        f"<description>Inscrições até {due:%d/%m/%Y}</description></item>\n"
                    )
                stream.write("</channel></rss>")
            paths.append(path)
            digests[first, revision] = hashlib.sha256(path.read_bytes()).hexdigest()
    return paths, digests


def load(db, paths, replay=False):
    start = perf_counter()
    for offset in range(0, len(paths), BATCH):
        batch = paths[offset:offset + BATCH]
        report = ingest(db, SOURCE, batch)
        expected = 0 if replay else len(batch)
        if (report["inserted_files"] != expected
                or report["skipped_files"] != len(batch) - expected
                or report["claims_added"] != ROWS * expected
                or (replay and report["alerts"] != [])):
            raise RuntimeError(f"Unexpected import result at offset {offset}, replay={replay}")
    return round(perf_counter() - start, 3)


def verify(forward, reverse, contests, revisions, digests):
    for number in range(1, contests + 1):
        contest = f"SERRA-2027-{number}"
        result = show(forward, contest)
        other = show(reverse, contest)
        events = result["history"]
        if (len(events) != revisions or events != other["history"]
                or result["current"] != other["current"]
                or result["current"] != {"registration": events[-1]}
                or result["review"] or other["review"]):
            raise RuntimeError(f"Timeline mismatch for {contest}")
        first = number - (number - 1) % ROWS
        for revision, event in enumerate(events, 1):
            value = deadline(number, revision).isoformat()
            evidence = dict(source=SOURCE, digest=digests[first, revision],
                            position=number - first + 1)
            if (event["kind"] != "registration" or event["revision"] != revision
                    or event["value"] != value
                    or event["status"] != ("initial" if revision == 1 else "changed")
                    or event["alternatives"] != [dict(value=value, evidence=[evidence])]):
                raise RuntimeError(f"Invalid event for {contest} at revision {revision}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true", help="Use 4,000 instead of 100,000 notices")
    args = parser.parse_args()
    contests, revisions = (100, 40) if args.smoke else (1000, 100)
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        paths, digests = fixtures(folder, contests, revisions)
        forward, reverse = folder / "forward.sqlite", folder / "reverse.sqlite"
        timings = {
            "forward": load(forward, paths),
            "replay": load(forward, paths, replay=True),
            "reverse": load(reverse, paths[::-1]),
        }
        verify(forward, reverse, contests, revisions, digests)
    print(json.dumps(dict(files=len(paths), notices=contests * revisions, contests=contests,
                          revisions_per_contest=revisions, replay_alerts=0,
                          verified=True, import_seconds=timings), indent=2))


if __name__ == "__main__":
    main()
