"""Check the RSS-to-Atom comparison against a small, independent set model."""
from itertools import product
import unittest

from prime_feed.changes import compare_snapshots


# A link with two title variants, another link sharing a title, and a missing title.
ROWS = (("a", "First"), ("a", "Revised"), ("b", "First"), ("c", ""))


def encode(rows, atom):
    entries = []
    for key, title in rows:
        url = f"https://example.org/{key}"
        if atom:
            entries.append(f'<entry><title>{title}</title><link href="{url}"/></entry>')
        else:
            entries.append(f"<item><title>{title}</title><link>{url}</link></item>")
    body = "".join(entries)
    if atom:
        return f'<feed xmlns="http://www.w3.org/2005/Atom">{body}</feed>'.encode()
    return f'<rss version="2.0"><channel>{body}</channel></rss>'.encode()


def model(rows):
    # With these fixtures, each valid link must determine exactly one nonempty title.
    keys = {key for key, _ in rows}
    if len(keys) != len(set(rows)) or any(not title for _, title in rows):
        return None
    return {key: rows.index((key, title)) + 1 for key, title in rows}


class ComparisonInvariants(unittest.TestCase):
    def test_all_short_batches_across_formats(self):
        batches = [rows for size in range(4) for rows in product(ROWS, repeat=size)]
        inputs = [(rows, model(rows), encode(rows, False), encode(rows, True))
                  for rows in batches]
        for (left, old, rss, _), (right, new, _, atom) in product(inputs, repeat=2):
            with self.subTest(before=left, after=right):
                report = compare_snapshots(rss, atom)
                if old is None or new is None:
                    status = "all_sources_failed" if old is new is None else "partial_error"
                    self.assertEqual(report["status"], status)
                    self.assertIsNone(report["changes"])
                    self.assertIsNone(report["positions"])
                    continue

                unchanged = set(left) & set(right)
                changed = (old.keys() & new.keys()) - {key for key, _ in unchanged}
                added = sorted(new[k] for k in new.keys() - old.keys())
                missing = sorted(old[k] for k in old.keys() - new.keys())
                retitled = [{"before": old[k], "after": new[k]}
                            for k in sorted(changed, key=new.get)]
                self.assertEqual(report["status"], "healthy")
                self.assertEqual(report["changes"], dict(
                    added=len(added), missing=len(missing),
                    retitled=len(changed), unchanged=len(unchanged),
                ))
                self.assertEqual(report["positions"], dict(
                    added=added, missing=missing, retitled=retitled,
                ))
