"""Exercise the command interface without reading any external data."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from prime_feed.__main__ import main
from prime_feed.snapshots import MAX_INPUT

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class CommandTests(unittest.TestCase):
    def invoke(self, *args):
        out = StringIO()
        with redirect_stdout(out):
            code = main([str(arg) for arg in args])
        return code, json.loads(out.getvalue())

    def test_inspect_example(self):
        code, report = self.invoke("inspect", EXAMPLES / "before.xml")
        self.assertEqual(code, 0)
        self.assertEqual(report, dict(ok=True, items=3, unique_urls=3,
                                      duplicates=[], invalid=[], conflicts=[]))

    def test_reports_one_based_example_positions(self):
        code, report = self.invoke("diff", EXAMPLES / "before.xml", EXAMPLES / "after.xml")
        self.assertEqual(code, 0)
        self.assertEqual(report["positions"],
                         dict(added=[2], missing=[3], retitled=[dict(before=1, after=3)]))

    def test_oversize_and_unreadable_inputs(self):
        with TemporaryDirectory() as tmp:
            large = Path(tmp) / "large.xml"
            large.write_bytes(b'<rss version="2.0"><channel/></rss>'.ljust(MAX_INPUT + 1))
            code, report = self.invoke("inspect", large)
            self.assertEqual(code, 3)
            self.assertEqual(report, dict(ok=False, error_code="snapshot_unavailable"))
            code, report = self.invoke("diff", large, Path(tmp) / "missing")
            self.assertEqual(code, 3)
            self.assertEqual(report["status"], "all_sources_failed")
            self.assertIsNone(report["positions"])
            self.assertIsNone(report["changes"])
