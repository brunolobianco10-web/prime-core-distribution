"""Calendar projections share the XML envelope with the original scanner."""
import unittest

from prime_core.notices import Claim, read_claims
from prime_feed.changes import compare_snapshots


CONTEST = "SERRA-2027-04"
MARKER = f'<pc:notice xmlns:pc="urn:prime:radar:1" contest="{CONTEST}" revision="1"/>'
DEADLINE = "Inscrições até 10/03/2027"
ITEM = (
    '<item><title>Calendário</title><link>https://example.org/4</link>'
    f'{MARKER}<description>{DEADLINE}</description></item>'
)
ENTRY = (
    '<entry><title>Calendário</title><link href="https://example.org/4?utm_source=copy"/>'
    f'{MARKER}<summary type="text">{DEADLINE}</summary></entry>'
)


def rss(items):
    return f'<rss version="2.0"><channel>{items}</channel></rss>'.encode()


def atom(entries):
    return f'<feed xmlns="http://www.w3.org/2005/Atom">{entries}</feed>'.encode()


class NoticeTests(unittest.TestCase):
    def test_description_change_hidden_from_title_and_url_diff(self):
        first = rss(ITEM)
        second = rss(ITEM.replace('revision="1"', 'revision="2"').replace("10/03", "17/03"))
        self.assertEqual(compare_snapshots(first, second)["changes"]["unchanged"], 1)
        self.assertEqual(read_claims(first), [Claim(CONTEST, 1, "registration", "2027-03-10", 1)])
        self.assertEqual(read_claims(second), [Claim(CONTEST, 2, "registration", "2027-03-17", 1)])
        self.assertEqual(read_claims(atom(ENTRY)), read_claims(first))

    def test_events_keep_kinds_and_source_positions(self):
        text = ("Autorização em 02/01/2028; Edital em 03/01/2028; Inscrições até 04/01/2028;"
                "Pagamento até 05/01/2028; Prova em 06/01/2028; Recursos até 07/01/2028; "
                "Resultado em 08/01/2028; Homologação em 29/02/2028")
        rows = read_claims(atom(ENTRY + ENTRY.replace(DEADLINE, text)))
        self.assertEqual([c.kind for c in rows[1:]], [
            "authorization", "notice", "registration", "payment",
            "exam", "appeal", "result", "homologation",
        ])
        self.assertEqual([c.position for c in rows], [1] + [2] * 8)
        self.assertEqual(rows[-1].value, "2028-02-29")

    def test_separate_rows_keep_conflicting_dates_in_the_same_revision(self):
        rows = read_claims(rss(ITEM + ITEM.replace("10/03", "17/03")))
        self.assertEqual(rows, [
            Claim(CONTEST, 1, "registration", "2027-03-10", 1),
            Claim(CONTEST, 1, "registration", "2027-03-17", 2),
        ])

    def test_fallback_applies_to_every_record_and_checks_existing_markers(self):
        options = dict(contest=CONTEST, revision=1)
        for document, row in ((atom, ENTRY), (rss, ITEM)):
            bare = row.replace(MARKER, "")
            self.assertEqual(read_claims(document(row + bare), **options),
                             read_claims(document(row + row)))
            with self.assertRaisesRegex(ValueError, "^invalid_notice_identity$"):
                read_claims(document(bare))
            for other in (row.replace(CONTEST, "LAGO-2027-04"),
                          row.replace('revision="1"', 'revision="2"')):
                with self.assertRaisesRegex(ValueError, "^notice_identity_mismatch$"):
                    read_claims(document(bare + other), **options)

    def test_no_partial_or_untyped_fallback_even_on_empty_feeds(self):
        for key, version in ((None, 1), (CONTEST, None), (CONTEST, True), (CONTEST, "1"),
                             ("serra-2027-04", 1), (CONTEST, 0), (CONTEST, 1_000_001)):
            with self.subTest(key=key, version=version), self.assertRaises(ValueError):
                read_claims(atom(""), contest=key, revision=version)
        self.assertEqual(read_claims(rss(""), contest=CONTEST, revision=1_000_000), [])

    def test_invalid_markers_cannot_be_replaced_by_a_default(self):
        for marker in (MARKER * 2, MARKER.replace("radar:1", "radar:0"),
                       MARKER.replace("/>", ">text</pc:notice>"),
                       MARKER.replace("/>", ' extra="yes"/>'),
                       f"<other>{MARKER}</other>", MARKER.replace(CONTEST, "SEG-２０２７-04"),
                       MARKER.replace('revision="1"', 'revision="01"'),
                       MARKER.replace('revision="1"', 'revision="1000001"')):
            with self.subTest(marker=marker), self.assertRaisesRegex(ValueError, "^invalid_notice_identity$"):
                read_claims(rss(ITEM.replace(MARKER, marker)), contest=CONTEST, revision=1)

    def test_marker_in_feed_metadata_is_not_silently_ignored(self):
        for document, row in ((atom, ENTRY), (rss, ITEM)):
            with self.assertRaisesRegex(ValueError, "^unexpected_record_structure$"):
                read_claims(document(MARKER + row.replace(MARKER, "")),
                            contest=CONTEST, revision=2)

    def test_reject_ambiguous_or_invalid_input_without_echoing_source(self):
        for text in ("", DEADLINE + ";", DEADLINE + "; " + DEADLINE, DEADLINE + " extra",
                     "Prova em 29/02/2027", "Prova em 1/2/2027", "Prova em 01/01/0000",
                     DEADLINE + "; Inscrições até 17/03/2027", "<b>" + DEADLINE + "</b>",
                     "Prova em 01/01/2027; Prova em 02/01/2027"):
            with self.subTest(text=text), self.assertRaisesRegex(ValueError, "^[a-z_]+$"):
                read_claims(rss(ITEM + ITEM.replace(DEADLINE, text)))
        for raw in (rss(ITEM.replace("Calendário", "")), atom(ENTRY.replace("https:", "http:")),
                    atom(ENTRY.replace('type="text"', 'type="html"')),
                    rss(ITEM.replace("</description>", "</description><description/>")),
                    rss(ITEM.replace("</item>", "extra</item>")), rss(ITEM)[:-1],
                    rss(ITEM * 101), b"\xff", b"<!DOCTYPE rss>" + rss(ITEM)):
            with self.subTest(size=len(raw)), self.assertRaisesRegex(ValueError, "^[a-z_]+$"):
                read_claims(raw)
