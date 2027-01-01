"""Check the feed scanner's public output and failure modes."""

import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path
from unittest.mock import patch

from prime_core.__main__ import main
from prime_feed.__main__ import main as feed_main

ROOT = Path(__file__).resolve().parents[1]
GOOD = str(ROOT / "examples" / "feed_ok.xml")
BAD = str(ROOT / "examples" / "feed_bad.xml")


class CliTests(unittest.TestCase):
    def invoke(self, args, command=main):
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            code = command(args)
        return code, json.loads(stdout.getvalue())

    def test_healthy_read_omits_payload_and_paths(self):
        code, report = self.invoke(["scan", GOOD])
        self.assertEqual((code, report["sources_ok"]), (0, 1))
        self.assertEqual(report["counts"], dict(received=3, new=2, duplicate=1, invalid=0))
        self.assertEqual(set(report), {"status", "sources_ok", "sources_total",
                                      "availability", "counts", "sources"})
        for marker in ("example.org", "Example record", GOOD):
            self.assertNotIn(marker, json.dumps(report))

    def test_partial(self):
        code, report = self.invoke(["scan", GOOD, BAD])
        self.assertEqual((code, report["status"]), (2, "partial_error"))

    def test_failure(self):
        code, report = self.invoke(["scan", BAD])
        self.assertEqual((code, report["status"]), (3, "all_sources_failed"))

    def test_too_many_files_rejected_before_reading(self):
        with patch.object(Path, "open", side_effect=AssertionError("unexpected read")):
            self.assertEqual(self.invoke(["scan"] + [GOOD] * 21), (2, {"status": "invalid_input"}))

    def test_malformed_command_keeps_arguments_out_of_diagnostics(self):
        for run in (main, feed_main):
            stderr = io.StringIO()
            with redirect_stderr(stderr), self.assertRaises(SystemExit) as error:
                run(["unrecognized-private-name"])
            self.assertEqual(error.exception.code, 2)
            self.assertNotIn("unrecognized-private-name", stderr.getvalue())

    def test_sensitive_or_unrelated_files_are_not_opened(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name in (".env", ".env.backup.xml", "auth.key", "notes.txt", "log.json"):
                path = Path(tmp) / name
                path.write_bytes(Path(GOOD).read_bytes())
                with self.subTest(name=name), patch.object(Path, "open", side_effect=AssertionError):
                    code, report = self.invoke(["scan", str(path)])
                    self.assertEqual(code, 3)
                    self.assertEqual(report["sources"][0]["error_code"], "snapshot_unavailable")
                    out = io.StringIO()
                    with redirect_stdout(out):
                        self.assertEqual(feed_main(["inspect", str(path)]), 3)
                    self.assertNotIn(name, out.getvalue())

    def test_mixed_feed_formats(self):
        files = [str(ROOT / "prime_feed/examples" / name) for name in ("before.xml", "after.xml")]
        code, report = self.invoke(["scan", *files])
        self.assertEqual(code, 0)
        self.assertEqual(report["counts"], dict(received=6, new=4, duplicate=2, invalid=0))
        code, comparison = self.invoke(["diff", *files], feed_main)
        self.assertEqual(code, 0)
        self.assertEqual(comparison["changes"]["retitled"], 1)
        self.assertEqual(comparison["changes"]["unchanged"], 1)

    def test_readable_file_with_conflicting_titles_blocks_comparison(self):
        with tempfile.TemporaryDirectory() as tmp:
            original = Path(tmp) / "original.rss"
            path = Path(tmp) / "conflict.rss"
            start = b'<rss version="2.0"><channel>'
            event = b'<item><title>Saturday</title><link>https://example.org/a</link></item>'
            end = b'</channel></rss>'
            original.write_bytes(start + event + end)
            path.write_bytes(start + event + event.replace(b"Saturday", b"Sunday") + end)
            code, scan = self.invoke(["scan", str(path)])
            self.assertEqual((code, scan["status"], scan["availability"]), (0, "healthy", 1.0))
            self.assertEqual(scan["counts"], dict(received=2, new=1, duplicate=1, invalid=0))

            code, inspection = self.invoke(["inspect", str(path)], feed_main)
            self.assertEqual((code, inspection["conflicts"]), (3, [2]))
            code, comparison = self.invoke(["diff", str(original), str(path)], feed_main)
            self.assertEqual((code, comparison["status"]), (2, "partial_error"))
            self.assertEqual(comparison["after"], inspection)
            self.assertIsNone(comparison["changes"])
            self.assertIsNone(comparison["positions"])

    def test_symlink_and_directory_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            link = Path(tmp) / "demo.xml"
            try:
                link.symlink_to(GOOD)
            except (OSError, NotImplementedError):
                self.skipTest("symlinks unavailable")
            folder = Path(tmp) / "folder.rss"
            folder.mkdir()
            self.assertEqual(self.invoke(["scan", str(link), str(folder)])[0], 3)

    def test_snapshot_extensions(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("stored.XML", "stored.atom", "stored.rss"):
                path = Path(tmp) / name
                path.write_bytes(Path(GOOD).read_bytes())
                self.assertEqual(self.invoke(["scan", str(path)])[0], 0)
