"""Check the local report against the same timeline returned by the JSON API."""
from contextlib import redirect_stdout
import io
from pathlib import Path
import tempfile
import unittest

from prime_core.__main__ import main
from prime_core.radar import ingest, show
from prime_core.report import render

ROOT = Path(__file__).resolve().parents[1] / "examples" / "radar"
KEY = "SERRA-2027-04"


class ReportTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.db = Path(tmp.name) / "local.sqlite"
        ingest(self.db, "BOARD", [ROOT / name for name in
                                  ("board.xml", "extension.xml", "exam.xml", "followup.xml")])
        ingest(self.db, "OTHER", [ROOT / "dispute.xml"])

    def report(self, *options):
        out = io.StringIO()
        with redirect_stdout(out):
            code = main(["radar", "show", "--contest", KEY, "--db", str(self.db),
                         "--html", *options])
        self.assertEqual(code, 0)
        return out.getvalue()

    def test_conflicts_do_not_disappear_from_the_record_after_resolution(self):
        pending = self.report("--as-of", "4")
        self.assertIn("Conferir as fontes de Inscrições", pending)
        self.assertIn("16/03/2027 ou 17/03/2027", pending)
        self.assertIn("20/04/2027 → 25/04/2027", pending)
        self.assertNotIn("20/05/2027", pending)
        full = self.report()
        self.assertIn("Sem divergências em aberto", full)
        self.assertIn("Esclarecimento", full)
        self.assertIn("16/03/2027 ou 17/03/2027", full)
        self.assertNotIn("16/03/2027", self.report("--current"))
        self.assertNotIn("example.org", full)
        self.assertNotIn(str(self.db), full)

    def test_report_escapes_labels_even_if_storage_is_modified(self):
        data = show(self.db, KEY)
        data["contest"] = "<unsafe>"
        data["history"][0]["alternatives"][0]["evidence"][0]["source"] = "<script>"
        output = render(data)
        self.assertIn("&lt;unsafe&gt;", output)
        self.assertIn("&lt;script&gt;", output)
        self.assertNotIn("<script", output)
        self.assertIn("default-src 'none'", output)
