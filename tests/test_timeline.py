"""A timeline is reconstructed from revisions, never from import order."""

from itertools import permutations, product
import unittest

from prime_core.timeline import iter_history, summarize


A = "2027-03-10"
B = "2027-03-17"


def claim(revision, value, kind="registration", source="bulletin", digest="a", position=1):
    return revision, kind, value, source, digest * 64, position


class TimelineTests(unittest.TestCase):
    def test_empty_history(self):
        self.assertEqual(summarize(iter(())), {"current": {}, "review": [], "history": []})

    def test_republication_keeps_distinct_evidence_in_one_event(self):
        first = claim(1, A)
        rows = [first, first, claim(1, A, position=3), claim(1, A, digest="b"),
                claim(1, A, source="gazette")]
        self.assertEqual(list(iter_history(rows)), [{
            "revision": 1, "kind": "registration", "status": "initial",
            "value": A, "previous": None, "alternatives": [{
                "value": A,
                "evidence": [
                    {"source": "bulletin", "digest": "a" * 64, "position": 1},
                    {"source": "bulletin", "digest": "a" * 64, "position": 3},
                    {"source": "bulletin", "digest": "b" * 64, "position": 1},
                    {"source": "gazette", "digest": "a" * 64, "position": 1},
                ],
            }],
        }])

    def test_no_majority_vote_and_no_resolution_by_unrelated_update(self):
        rows = [claim(1, A), claim(2, A), claim(2, A, source="copy"),
                claim(2, B, source="gazette"), claim(3, B, kind="exam")]
        report = summarize(iter(rows), history=False)
        self.assertNotIn("history", report)
        self.assertEqual(report["review"], ["registration"])
        registration = report["current"]["registration"]
        self.assertIsNone(registration["value"])
        self.assertEqual(registration["previous"], A)
        self.assertEqual(registration["status"], "conflict")
        self.assertEqual([alt["value"] for alt in registration["alternatives"]], [A, B])
        self.assertEqual(report["current"]["exam"]["status"], "initial")

    def test_sorted_replay_is_identical_for_late_evidence_and_duplicates(self):
        rows = [claim(1, B), claim(1, A, source="other"), claim(3, A), claim(4, B)]
        expected = summarize(sorted(rows))
        self.assertEqual(expected["review"], [])
        self.assertEqual([e["status"] for e in expected["history"]],
                         ["conflict", "resolved", "changed"])
        for incoming in permutations(rows):
            self.assertEqual(summarize(sorted(incoming * 2)), expected)

    def test_review_orders_only_current_unresolved_kinds(self):
        rows = [claim(1, A), claim(1, B, position=2),
                claim(2, A, kind="exam"), claim(2, B, kind="exam", position=2)]
        self.assertEqual(summarize(rows)["review"], ["exam", "registration"])
        report = summarize(rows + [claim(5, A, kind="exam")])
        self.assertEqual(report["review"], ["registration"])
        self.assertEqual(report["current"]["exam"]["status"], "resolved")
        self.assertIsNone(report["current"]["exam"]["previous"])

    def test_all_four_revision_sequences_with_gaps_and_contradictions(self):
        for sequence in product(((), (A,), (B,), (A, B)), repeat=4):
            rows = [claim(i, date, position=pos) for i, dates in enumerate(sequence, 1)
                    for pos, date in enumerate(dates, 1)]
            with self.subTest(sequence=sequence):
                full = summarize(iter(rows))
                events = full.pop("history")
                self.assertEqual(summarize(iter(rows), history=False), full)
                observed = [(i, dates) for i, dates in enumerate(sequence, 1) if dates]
                self.assertEqual(len(events), len(observed))
                for j, (revision, dates) in enumerate(observed):
                    event = events[j]
                    prior = observed[j - 1][1] if j else ()
                    self.assertEqual(event["revision"], revision)
                    self.assertEqual(event["previous"], prior[0] if len(prior) == 1 else None)
                    self.assertEqual(event["value"], dates[0] if len(dates) == 1 else None)
                    if len(dates) > 1:
                        self.assertEqual(event["status"], "conflict")
                    elif not prior:
                        self.assertEqual(event["status"], "initial")
                    elif len(prior) > 1:
                        self.assertEqual(event["status"], "resolved")
                    else:
                        expected = "confirmed" if dates == prior else "changed"
                        self.assertEqual(event["status"], expected)

    def test_rejects_unsorted_rows_instead_of_overwriting_current(self):
        for rows in ([claim(3, B), claim(1, A)], [claim(2, B), claim(2, A)]):
            with self.assertRaisesRegex(ValueError, "^unordered_claims$"):
                summarize(rows)

    def test_iterator_only_needs_one_row_of_lookahead(self):
        def rows():
            yield claim(1, A)
            yield claim(2, B)
            self.fail("Reader consumed later events before emitting the first one")

        self.assertEqual(next(iter_history(rows()))["value"], A)
