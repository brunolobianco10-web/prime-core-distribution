"""Offline comparison of synthetic feed snapshots."""

import json
import unittest
from xml.sax.saxutils import escape

from prime_feed.changes import compare_snapshots


def rss(*entries):
    items = "".join(
        f"<item><title>{escape(title)}</title><link>{escape(url)}</link></item>"
        for title, url in entries
    )
    return f'<rss version="2.0"><channel>{items}</channel></rss>'.encode()


URL = "https://example.org/a"
ENTRY = ("First title", URL)


class SnapshotChangeTests(unittest.TestCase):
    def test_rss_to_atom_tracks_all_four_outcomes_by_url(self):
        before = rss(ENTRY, ("Stable", URL + "2"), ("Absent", URL + "3"))
        after = b"""<feed xmlns="http://www.w3.org/2005/Atom">
            <entry><title>Stable</title><link href="https://example.org/a2"/></entry>
            <entry><title>Revised</title><link href="https://example.org/a"/></entry>
            <entry><title>New</title><link href="https://example.org/a4"/></entry>
        </feed>"""
        report = compare_snapshots(before, after)
        self.assertEqual(report["status"], "healthy")
        self.assertEqual(report["changes"], dict(added=1, missing=1, retitled=1, unchanged=1))

    def test_duplicate_entries_count_once_on_each_side(self):
        report = compare_snapshots(rss(ENTRY, ENTRY), rss(ENTRY, ENTRY, ENTRY))
        self.assertEqual(report["changes"], dict(added=0, missing=0, retitled=0, unchanged=1))

    def test_path_and_query_case_are_significant(self):
        for other in ("https://example.org/A?q=X", URL + "?q=x"):
            with self.subTest(other=other):
                report = compare_snapshots(rss(("Same", URL + "?q=X")), rss(("Same", other)))
                self.assertEqual(report["changes"], dict(added=1, missing=1, retitled=0, unchanged=0))

    def test_empty_snapshot_means_missing_not_deleted(self):
        report = compare_snapshots(rss(ENTRY), rss())
        self.assertEqual(report["status"], "healthy")
        self.assertEqual(report["changes"], dict(added=0, missing=1, retitled=0, unchanged=0))

    def test_unavailable_or_malformed_snapshot_suppresses_changes(self):
        good = rss(ENTRY)
        for bad in (None, b"<rss>", b'<rss version="2.0"/>', b"\xff"):
            for before, after in ((bad, good), (good, bad)):
                with self.subTest(before=before, after=after):
                    report = compare_snapshots(before, after)
                    self.assertEqual(report["status"], "partial_error")
                    self.assertIsNone(report["changes"])

    def test_both_sources_failed(self):
        report = compare_snapshots(None, b"<broken>")
        self.assertEqual(report["status"], "all_sources_failed")
        self.assertIsNone(report["changes"])

    def test_ambiguous_or_invalid_items_on_either_side_suppress_changes(self):
        good = rss(ENTRY)
        for extra in (("Conflict", URL), ("", URL + "2"), ("Insecure", "http://example.org")):
            bad = rss(ENTRY, extra)
            for before, after in ((bad, good), (good, bad)):
                with self.subTest(extra=extra, bad_first=before == bad):
                    self.assertIsNone(compare_snapshots(before, after)["changes"])

    def test_report_never_echoes_item_or_error_payloads(self):
        private = ("Private headline", URL + "/private.xml?key=private-token")
        for after in (rss(private), rss(private, ("Conflict", private[1])), b"<private.xml>"):
            with self.subTest(after=after):
                output = json.dumps(compare_snapshots(rss(private), after))
                for marker in ("Private headline", "example.org", "private.xml", "private-token"):
                    self.assertNotIn(marker, output)
