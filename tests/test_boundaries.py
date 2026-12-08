"""Original synthetic boundary cases for offline health and input semantics."""
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from prime_core.core import (collect_snapshots, exit_status, parse_snapshot,
                             read_json, MAX_INPUT, MAX_ITEMS)
from prime_core.__main__ import main

def rss(urls):
    return ('<rss version="2.0"><channel>' + ''.join(
        '<item><title>Example</title><link>' + url + '</link></item>'
        for url in urls) + '</channel></rss>').encode('utf-8')

class SnapshotBoundaryTests(unittest.TestCase):
    def test_exact_record_limit(self):
        raw = rss(['https://example.org/' + str(i) for i in range(MAX_ITEMS)])
        report, _ = collect_snapshots({'limit': raw})
        self.assertEqual(report['counts'], dict(received=100, new=100, duplicate=0, invalid=0))
        self.assertEqual(exit_status(report), 0)

    def test_atom_above_record_limit(self):
        raw = (b'<feed xmlns="http://www.w3.org/2005/Atom">' +
               b'<entry/>' * (MAX_ITEMS + 1) + b'</feed>')
        with self.assertRaisesRegex(ValueError, 'too_many_items'):
            parse_snapshot(raw)

    def test_cross_source_duplicate_and_query_case(self):
        a = rss(['https://example.org/A?q=X', 'https://example.org/A?q=x'])
        b = rss(['https://example.org/A?q=X', 'https://example.org/a?q=X'])
        report, seen = collect_snapshots({'a': a, 'b': b})
        self.assertEqual(report['counts'], dict(received=4, new=3, duplicate=1, invalid=0))
        self.assertEqual(len(seen), 3)

    def test_empty_invalid_records_and_failed_source(self):
        report, _ = collect_snapshots({'empty': rss([]),
            'invalid_records': rss(['http://example.org/a']), 'unavailable': None})
        self.assertEqual((report['status'], report['sources_ok'], exit_status(report)),
                         ('partial_error', 2, 2))
        self.assertAlmostEqual(report['availability'], 2/3)
        self.assertEqual(report['counts'], dict(received=1, new=0, duplicate=0, invalid=1))

    def test_exact_snapshot_count(self):
        report, _ = collect_snapshots({str(i): rss([]) for i in range(20)})
        self.assertEqual((report['sources_ok'], exit_status(report)), (20, 0))

    def test_snapshot_count_over_limit(self):
        with self.assertRaisesRegex(ValueError, 'invalid_snapshot_count'):
            collect_snapshots({str(i): rss([]) for i in range(21)})

    def test_exact_byte_limit(self):
        raw = rss([])
        self.assertEqual(parse_snapshot(raw + b' ' * (MAX_INPUT-len(raw))), [])

    def test_oversized_cli_source_and_valid_empty_source(self):
        with tempfile.TemporaryDirectory() as d:
            good = Path(d)/'good.xml'
            bad = Path(d)/'bad.xml'
            good.write_bytes(rss([]))
            bad.write_bytes(b'x' * (MAX_INPUT+1))
            out = io.StringIO()
            with redirect_stdout(out):
                code = main(['scan', str(good), str(bad)])
            report = json.loads(out.getvalue())
            self.assertEqual((code, report['status'], report['sources_ok']), (2, 'partial_error', 1))
            self.assertNotIn(str(bad), out.getvalue())
            self.assertNotIn('xxxxx', out.getvalue())

class JsonNumberBoundaryTests(unittest.TestCase):
    def test_exponent_overflow_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/'number.json'
            for token in ('1e999', '-1e999'):
                with self.subTest(token=token):
                    path.write_text('{"x":'+token+'}', encoding='utf-8')
                    with self.assertRaisesRegex(ValueError, 'nonfinite_json_number'):
                        read_json(path)

    def test_finite_exponent_accepted(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/'number.json'
            path.write_text('{"x":1e100}', encoding='utf-8')
            self.assertEqual(read_json(path)['x'], 1e100)
