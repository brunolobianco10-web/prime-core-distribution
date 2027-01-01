"""Aggregate file availability and distinct links across local feed snapshots."""

import hashlib
import re
from xml.etree.ElementTree import ParseError

from prime_feed.snapshots import (
    MAX_INPUT, MAX_ITEMS, read_bounded, read_entries, safe_reference,
)

MAX_SOURCES = 20
ID = re.compile(r"[a-zA-Z0-9_-]{1,64}")
__all__ = [
    "MAX_INPUT", "MAX_ITEMS", "MAX_SOURCES", "read_bounded", "safe_reference",
    "collect_snapshots", "parse_snapshot", "exit_status",
]


def parse_snapshot(raw):
    """Keep the scanner's row format while using the shared parser."""
    return [{"title": title, "url": url} for title, url in read_entries(raw)]


def collect_snapshots(snapshots, seen=()):
    """Count a link once across files. Keep the optional deduplication set in memory."""
    return _collect_sources(snapshots, lambda raw: raw, seen)


def _scan_source(name, raw, counts, memory):
    """Keep the input and parsed rows scoped to one source."""
    try:
        rows = read_entries(raw)
    except (ParseError, UnicodeError):
        return {"source_id": name, "ok": False, "error_code": "invalid_xml_or_encoding"}
    except ValueError as error:
        # read_entries uses constant codes for structure, size and availability.
        return {"source_id": name, "ok": False, "error_code": str(error)}

    for title, url in rows:
        counts["received"] += 1
        if not title or not safe_reference(url):
            counts["invalid"] += 1
            continue
        uid = hashlib.sha256(url.encode("utf-8")).hexdigest()
        if uid in memory:
            counts["duplicate"] += 1
        else:
            memory.add(uid)
            counts["new"] += 1
    return {"source_id": name, "ok": True, "items": len(rows)}


def _collect_sources(snapshots, load, seen=()):
    """Resolve each value only when needed, so the CLI can pass paths."""
    if not isinstance(snapshots, dict) or not 1 <= len(snapshots) <= MAX_SOURCES:
        raise ValueError("invalid_snapshot_count")
    memory = set(seen)
    sources = []
    counts = {"received": 0, "new": 0, "duplicate": 0, "invalid": 0}
    for name, source in snapshots.items():
        if not isinstance(name, str) or not ID.fullmatch(name):
            raise ValueError("invalid_id")
        sources.append(_scan_source(name, load(source), counts, memory))

    good = sum(source["ok"] for source in sources)
    total = len(sources)
    status = "healthy" if good == total else "partial_error" if good else "all_sources_failed"
    return {
        "status": status,
        "sources_ok": good,
        "sources_total": total,
        "availability": good / total,
        "counts": counts,
        "sources": sources,
    }, memory


def exit_status(report):
    """Exit codes describe file availability, independently of item validity."""
    return {"healthy": 0, "partial_error": 2, "all_sources_failed": 3}[report["status"]]
