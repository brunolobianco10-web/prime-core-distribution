"""Compare saved publications by exact URL. Do not include source text in reports."""
from dataclasses import dataclass
from xml.etree.ElementTree import ParseError

from .snapshots import read_entries, safe_reference


@dataclass(frozen=True)
class _Entry:
    title: str
    position: int


def _index(raw: bytes | None) -> tuple[dict[str, _Entry], dict]:
    try:
        rows = read_entries(raw)
    except (ParseError, ValueError) as exc:
        # Never echo the parser's exception: it can contain part of the input.
        reason = ("invalid_xml_or_encoding" if isinstance(exc, (ParseError, UnicodeError))
                  else str(exc))
        return {}, {"ok": False, "error_code": reason}

    by_url = {}
    duplicates, invalid, conflicts = [], [], []
    for position, (title, url) in enumerate(rows, 1):
        if not title or not safe_reference(url):
            invalid.append(position)
        elif url not in by_url:
            by_url[url] = _Entry(title, position)
        elif title == by_url[url].title:
            duplicates.append(position)
        else:
            conflicts.append(position)
    return by_url, {
        "ok": not (invalid or conflicts),
        "items": len(rows),
        "unique_urls": len(by_url),
        "duplicates": duplicates,
        "invalid": invalid,
        "conflicts": conflicts,
    }


def inspect_snapshot(raw: bytes | None) -> dict:
    """Return the one-based positions of items that need attention."""
    _, report = _index(raw)
    return report


def compare_snapshots(before: bytes | None, after: bytes | None) -> dict:
    """Require two usable snapshots. Missing means absent from this snapshot only."""
    old, first = _index(before)
    new, second = _index(after)
    available = int(first["ok"]) + int(second["ok"])
    report = {
        "status": ("all_sources_failed", "partial_error", "healthy")[available],
        "before": first,
        "after": second,
        "changes": None,
        "positions": None,
    }
    if available != 2:
        return report

    # List positions in input order, never the titles, URLs or their hashes.
    added = [item.position for url, item in new.items() if url not in old]
    missing = [item.position for url, item in old.items() if url not in new]
    retitled = [
        {"before": old[url].position, "after": item.position}
        for url, item in new.items() if url in old and old[url].title != item.title
    ]
    report["changes"] = {
        "added": len(added),
        "missing": len(missing),
        "retitled": len(retitled),
        "unchanged": len(new) - len(added) - len(retitled),
    }
    report["positions"] = {"added": added, "missing": missing, "retitled": retitled}
    return report
