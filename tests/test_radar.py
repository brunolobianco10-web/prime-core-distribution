"""Exercise the offline CLI and its SQLite store with synthetic announcements."""

from contextlib import closing, redirect_stderr, redirect_stdout
import hashlib
import io
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest

from prime_core.__main__ import main
from prime_core.radar import ingest, overview, show


EXAMPLES = Path(__file__).resolve().parents[1] / "examples" / "radar"
BOARD, EXTENSION, MIRROR, DISPUTE, EXAM, FOLLOWUP = (
    EXAMPLES / f"{name}.xml"
    for name in ("board", "extension", "mirror", "dispute", "exam", "followup")
)
CONTEST = "SERRA-2027-04"


class RadarTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.db = self.root / "calendar.sqlite"

    def cli(self, command, *args, code=0):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            result = main(["radar", command, "--db", str(self.db), *map(str, args)])
        self.assertEqual(result, code, out.getvalue())
        self.assertEqual(err.getvalue(), "")
        return json.loads(out.getvalue())

    def test_description_changes_and_mirror_adds_evidence_without_new_alert(self):
        ingest(self.db, "board", [BOARD])
        result = self.cli("ingest", "--source", "board", EXTENSION, EXTENSION)
        self.assertEqual(result["skipped_files"], 1)
        self.assertEqual(result["alerts"], [{
            "contest": CONTEST, "kind": "registration", "revision": 3,
            "type": "changed", "previous_values": ["2027-03-10"], "values": ["2027-03-17"],
        }])
        self.assertEqual(ingest(self.db, "mirror", [MIRROR])["alerts"], [])
        report = self.cli("show", "--contest", CONTEST, "--current")
        self.assertNotIn("history", report)
        event = report["current"]["registration"]
        self.assertEqual(event["alternatives"][0]["evidence"], [
            {"source": source, "digest": hashlib.sha256(path.read_bytes()).hexdigest(),
             "position": 1}
            for source, path in (("board", EXTENSION), ("mirror", MIRROR))
        ])
        self.assertNotIn("utm_source", json.dumps(report))

    def test_exam_correction_cannot_resolve_conflicting_registration_dates(self):
        ingest(self.db, "board", [BOARD, EXTENSION])
        alert, = ingest(self.db, "other", [DISPUTE])["alerts"]
        self.assertEqual(alert["type"], "conflict")
        self.assertEqual(alert["values"], ["2027-03-16", "2027-03-17"])
        ingest(self.db, "board", [EXAM])
        pending, = self.cli("list", "--review-only")["contests"]
        self.assertEqual(pending["review"], ["registration"])
        self.assertIsNone(pending["current"]["registration"])
        self.assertEqual(pending["current"]["exam"], "2027-04-25")
        alerts = ingest(self.db, "board", [FOLLOWUP])["alerts"]
        self.assertIn(("registration", "resolved"), [(a["kind"], a["type"]) for a in alerts])
        self.assertEqual(self.cli("list", "--review-only")["contests"], [])
        self.assertEqual(self.cli("show", "--contest", CONTEST, "--as-of", "4")["review"],
                         ["registration"])
        current = show(self.db, CONTEST)["current"]
        self.assertEqual(current["registration"]["value"], "2027-03-17")
        self.assertEqual(current["homologation"]["value"], "2027-05-20")

    def test_reversed_imports_and_batch_replay_preserve_history(self):
        files = [BOARD, EXTENSION, MIRROR, DISPUTE, EXAM, FOLLOWUP]
        alerts = ingest(self.db, "calendar", files)["alerts"]
        self.assertEqual(len(alerts), 8)
        self.assertTrue(all(a["type"] == "first_seen" for a in alerts))
        other = self.root / "reverse.sqlite"
        for path in reversed(files):
            ingest(other, "calendar", [path])
        self.assertEqual(ingest(other, "calendar", files), {
            "inserted_files": 0, "skipped_files": 6, "claims_added": 0, "alerts": [],
        })
        self.assertEqual(show(other, CONTEST), show(self.db, CONTEST))

    def test_same_title_and_url_do_not_join_distinct_contests(self):
        files = []
        keys = [CONTEST, "SERRA-2028-04", "SERRA-2027-4"]
        for key in keys:
            path = self.root / f"{key}.xml"
            path.write_bytes(EXTENSION.read_bytes().replace(CONTEST.encode(), key.encode()))
            files.append(path)
        ingest(self.db, "board", files + [DISPUTE])
        self.assertEqual([c["contest"] for c in overview(self.db)["contests"]], sorted(keys))
        self.assertEqual([c["contest"] for c in overview(self.db, review_only=True)["contests"]],
                         [CONTEST])

    def test_equivalent_binding_and_empty_snapshots_do_not_change_history(self):
        ingest(self.db, "board", [EXTENSION])
        before = show(self.db, CONTEST)
        empty = self.root / "empty.xml"
        empty.write_bytes(b'<rss version="2.0"><channel/></rss>')
        report = ingest(self.db, "board", [EXTENSION, empty], contest=CONTEST, revision=3)
        self.assertEqual(report["skipped_files"], 1)
        self.assertEqual(report["alerts"], [])
        self.assertEqual(ingest(self.db, "board", [empty])["skipped_files"], 1)
        self.assertEqual(show(self.db, CONTEST), before)

    def test_rebinding_second_snapshot_rolls_back_entire_transaction(self):
        plain = self.root / "single.xml"
        plain.write_bytes(b'<rss version="2.0"><channel><item><title>Exam</title>'
                          b'<link>https://example.org/4</link><description>Prova em 10/04/2027'
                          b'</description></item></channel></rss>')
        ingest(self.db, "board", [plain], contest=CONTEST, revision=2)
        before = show(self.db, CONTEST)
        result = self.cli("ingest", "--source", "board", "--contest", CONTEST,
                          "--revision", "3", EXTENSION, plain, code=2)
        self.assertEqual(result, {"error_code": "binding_mismatch", "file_index": 2})
        self.assertEqual(show(self.db, CONTEST), before)
        self.assertEqual(ingest(self.db, "board", [EXTENSION])["inserted_files"], 1)

    def test_batch_validation_errors_do_not_expose_paths_or_open_database(self):
        broken = self.root / "private-input.xml"
        broken.write_bytes(b"<private-text>")
        result = self.cli("ingest", "--source", "board", BOARD, broken, code=2)
        self.assertEqual(result, {"error_code": "invalid_xml_or_encoding", "file_index": 2})
        self.assertFalse(self.db.exists())
        self.assertEqual(self.cli("list", code=3), {"error_code": "database_unavailable"})
        self.assertFalse(self.db.exists())

    def test_revision_arguments_require_canonical_positive_integers(self):
        commands = [
            ["show", "--contest", CONTEST, "--as-of"],
            ["ingest", "--source", "board", str(EXTENSION), "--contest", CONTEST, "--revision"],
        ]
        for command in commands:
            for bad in ("0", "03", "3_0", "+3", "３", "1000001"):
                with self.subTest(command=command[0], bad=bad), redirect_stderr(io.StringIO()):
                    with self.assertRaises(SystemExit) as error:
                        main(["radar", *command, bad, "--db", str(self.db)])
                    self.assertEqual(error.exception.code, 2)
        self.assertFalse(self.db.exists())

    def test_unrelated_database_is_untouched(self):
        with closing(sqlite3.connect(self.db)) as db:
            db.execute("CREATE TABLE unrelated (name TEXT)")
        before = self.db.read_bytes()
        self.assertEqual(self.cli("ingest", "--source", "board", BOARD, code=2),
                         {"error_code": "incompatible_database"})
        self.assertEqual(self.db.read_bytes(), before)
