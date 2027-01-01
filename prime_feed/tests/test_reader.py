"""Cases in which a permissive reader could report a false change."""
import unittest

from prime_feed.changes import compare_snapshots, inspect_snapshot
from prime_feed.snapshots import MAX_INPUT, read_entries


def atom(entries):
    return ('<feed xmlns="http://www.w3.org/2005/Atom">' + entries + '</feed>').encode()


def rss(items):
    return ('<rss version="2.0"><channel>' + items + '</channel></rss>').encode()


ITEM = '<item><title>One</title><link>https://example.org/1</link></item>'
ENTRY = '<entry><title>One</title><link href="https://example.org/1"/></entry>'


class ReaderTests(unittest.TestCase):
    def test_corrupt_exports_do_not_produce_spurious_additions_or_removals(self):
        invalid = (
            atom('Export failed'),
            rss('<title>Calendar</title>Export failed'),
            b'<rss version="2.0">Export failed<channel/></rss>',
            b'<rss version="2.0"><channel/>Export failed</rss>',
            atom(ENTRY + ' &lt;entry/&gt;'),
            rss('<![CDATA[' + ITEM + ']]>'),
            atom(ENTRY.replace('entry', 'Entry')),
            rss(ITEM.replace('item', 'ITEM')),
            rss(ITEM + '<extension><ItEm/></extension>'),
        )
        good = rss(ITEM)
        for raw in invalid:
            with self.subTest(raw=raw):
                self.assertEqual(inspect_snapshot(raw), {
                    "ok": False, "error_code": "unexpected_record_structure",
                })
                for pair in ((good, raw), (raw, good)):
                    report = compare_snapshots(*pair)
                    self.assertEqual(report["status"], "partial_error")
                    self.assertIsNone(report["changes"])
                    self.assertIsNone(report["positions"])

    def test_formatted_empty_feeds_and_metadata_are_valid(self):
        metadata = '\n  <title>Library</title>\n<!-- Update -->\t'
        for raw in (rss(metadata + '<description>&lt;item/&gt;</description>'),
                    atom(metadata + '<subtitle><![CDATA[<entry/>]]></subtitle>')):
            with self.subTest(raw=raw):
                self.assertEqual(read_entries(raw), [])
                self.assertEqual(compare_snapshots(rss(ITEM), raw)["changes"]["missing"], 1)
        rich = ITEM.replace('</item>', '<description>See <b>map</b> here</description></item>')
        self.assertEqual(read_entries(rss(metadata + rich)), read_entries(atom(metadata + ENTRY)))

    def test_invalid_xml_takes_precedence_over_partial_records(self):
        for raw in (rss(ITEM)[:-1], atom(ENTRY * 101)[:-1], rss('Export failed')[:-1]):
            with self.subTest(length=len(raw)):
                self.assertEqual(inspect_snapshot(raw)["error_code"], "invalid_xml_or_encoding")

    def test_misplaced_records_do_not_look_like_an_empty_calendar(self):
        invalid = [
            atom('<entries>' + ENTRY + '</entries>'),
            atom(ENTRY.replace('<entry>', '<entry xmlns="">')),
            rss('<items>' + ITEM + '</items>'),
            rss(ITEM.replace('<item>', '<item xmlns="urn:other">')),
            rss(ENTRY),
        ]
        for raw in invalid:
            with self.subTest(raw=raw):
                self.assertIsNone(compare_snapshots(rss(ITEM), raw)['changes'])

    def test_ambiguous_links_or_titles_are_not_silently_truncated(self):
        for extra in ('<title>Two</title>', '<link href="https://example.org/2"/>'):
            for entry in (ENTRY.replace('One</title>', 'One</title>' + extra),
                          ENTRY.replace('<title>', extra + '<title>')):
                with self.subTest(entry=entry):
                    self.assertFalse(inspect_snapshot(atom(entry))['ok'])
        self.assertFalse(inspect_snapshot(rss(ITEM.replace('One', 'One<b>Two</b>')))['ok'])

    def test_self_link_is_not_the_item_url(self):
        entry = ENTRY.replace('<title>', '<link rel="self" href="https://example.org/2"/><title>')
        self.assertEqual(compare_snapshots(rss(ITEM), atom(entry))['changes']['unchanged'], 1)

    def test_position_numbers_are_one_based_and_ignore_repeats(self):
        second = ITEM.replace('/1', '/2')
        before = rss(ITEM + second)
        after = rss(second + second + ITEM.replace('One', 'Edited'))
        result = compare_snapshots(before, after)
        self.assertEqual(result['after']['duplicates'], [2])
        self.assertEqual(result['positions']['retitled'], [{'before': 1, 'after': 3}])

    def test_compare_full_title(self):
        title = 'a' * 500
        result = compare_snapshots(rss(ITEM.replace('One', title)), rss(ITEM.replace('One', title+'B')))
        self.assertEqual(result['changes']['retitled'], 1)

    def test_limits_and_declarations(self):
        self.assertEqual(len(read_entries(rss(ITEM * 100))), 100)
        for raw in (rss(ITEM * 101), b'x' * (MAX_INPUT+1), b'<!DOCTYPE rss>' + rss(''),
                    b'<?xml version="1.0" encoding="ISO-8859-1"?>' + rss(''),
                    b'<rss version="2.0"><channel/><channel/></rss>'):
            with self.subTest(length=len(raw)):
                self.assertFalse(inspect_snapshot(raw)['ok'])

    def test_only_one_utf8_bom_is_allowed(self):
        bom = bytes.fromhex("efbbbf")
        self.assertTrue(inspect_snapshot(bom + rss(ITEM))["ok"])
        wrong = b'<?xml version="1.0" encoding="ISO-8859-1"?>'
        for content in (rss(ITEM), wrong + rss(ITEM)):
            with self.subTest(content=content):
                self.assertFalse(inspect_snapshot(bom + bom + content)["ok"])

    def test_missing_host_labels_and_empty_ports_are_invalid(self):
        for link in ("https://./a", "https://example..org/a", "https://example.org:/a",
                     "https://.example.org/a", "https://example.org./a"):
            with self.subTest(link=link):
                raw = rss(ITEM.replace("https://example.org/1", link))
                self.assertEqual(inspect_snapshot(raw)["invalid"], [1])

    def test_invalid_links_are_reported_by_position(self):
        bad = ['https://user@example.org/a', 'https://example.org:8443/a',
               'https://example.org/a b', 'https://example.org/a\\b']
        raw = rss(''.join(ITEM.replace('https://example.org/1', u) for u in bad))
        self.assertEqual(inspect_snapshot(raw)['invalid'], [1, 2, 3, 4])
