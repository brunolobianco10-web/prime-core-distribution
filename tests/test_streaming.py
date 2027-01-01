"""Check scan's working set and compatibility without timing assumptions."""

import gc
import io
import json
import unittest
import weakref
from contextlib import redirect_stdout
from unittest.mock import patch

from prime_core import __main__ as cli, core


class ScanStreamingTests(unittest.TestCase):
    def scan(self, names):
        output = io.StringIO()
        with redirect_stdout(output):
            status = cli.main(["scan", *names])
        return status, json.loads(output.getvalue())

    def test_reads_and_parses_in_order_even_after_file_errors(self):
        rss = (b'<rss version="2.0"><channel><item><title>A</title>'
               b'<link>https://example.org/a</link></item></channel></rss>')
        files = {"one.rss": rss, "bad.xml": b"<rss>", "missing.xml": None}
        names = ["one.rss", "bad.xml", "missing.xml", "one.rss"]
        expected, _ = core.collect_snapshots({
            f"source_{i}": files[name] for i, name in enumerate(names, 1)
        })
        events = []
        read_entries = core.read_entries

        def load(path):
            events.append(("read", path.name))
            return files[path.name]

        def parse(raw):
            events.append(("parse", raw))
            return read_entries(raw)

        with patch.object(cli, "load_snapshot", load), patch.object(core, "read_entries", parse):
            self.assertEqual(self.scan(names), (2, expected))
        self.assertEqual(events, [
            event for name in names for event in [("read", name), ("parse", files[name])]
        ])

    def test_releases_input_and_titles_before_next_read(self):
        class Payload:
            pass

        live = weakref.WeakSet()

        def load(path):
            gc.collect()
            self.assertEqual(len(live), 0)
            raw = Payload()
            live.add(raw)
            return raw

        def parse(raw):
            title = Payload()
            live.add(title)
            return [(title, "https://example.org/a")]

        with patch.object(cli, "load_snapshot", load), patch.object(core, "read_entries", parse):
            code, report = self.scan(["repeat.rss"] * core.MAX_SOURCES)
        self.assertEqual(code, 0)
        self.assertEqual(report["counts"], dict(
            received=core.MAX_SOURCES, new=1, duplicate=core.MAX_SOURCES - 1, invalid=0,
        ))
