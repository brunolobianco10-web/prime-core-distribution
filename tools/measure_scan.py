"""Measure scan on synthetic local RSS batches. Run from a checkout with Python 3.11+."""

from contextlib import redirect_stdout
import gc
import io
import json
from pathlib import Path
import statistics
import sys
import tempfile
import time
import tracemalloc

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from prime_core.__main__ import main as scan


def write_batch(folder, distinct):
    paths = []
    for i in range(20):
        offset = i * 100 if distinct else 0
        items = "".join(
            f"<item><title>{j}</title><link>https://example.org/{j}</link></item>"
            for j in range(offset, offset + 100)
        )
        rss = f'<rss version="2.0"><channel>{items}</channel></rss>'.encode()
        path = folder / f"{i}.rss"
        path.write_bytes(rss.ljust(1_000_000))
        paths.append(str(path))
    return paths


def measure(paths, distinct):
    output = io.StringIO()
    gc.collect()
    tracemalloc.start()
    try:
        start = time.perf_counter()
        with redirect_stdout(output):
            code = scan(["scan", *paths])
        elapsed = time.perf_counter() - start
        peak = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()

    report = json.loads(output.getvalue())
    total = 100 * len(paths)
    unique = total if distinct else 100
    expected = dict(received=total, new=unique, duplicate=total - unique, invalid=0)
    if (code != 0 or report["counts"] != expected
            or [s["items"] for s in report["sources"]] != [100] * len(paths)):
        raise RuntimeError("Scan output does not match the generated batch")
    return peak, elapsed


def main():
    print(sys.version)
    print("links      files  peak_MiB  time_ms  (medians of 5 runs)")
    with tempfile.TemporaryDirectory() as tmp:
        for distinct in (False, True):
            paths = write_batch(Path(tmp), distinct)
            measure(paths[:1], distinct)  # Warm up the parser and CLI.
            label = "distinct" if distinct else "repeated"
            for size in (1, 5, 10, 20):
                samples = [measure(paths[:size], distinct) for _ in range(5)]
                peaks, times = zip(*samples)
                mib = statistics.median(peaks) / 2**20
                ms = statistics.median(times) * 1000
                print(f"{label:10} {size:5} {mib:9.3f} {ms:8.1f}")


if __name__ == "__main__":
    main()
