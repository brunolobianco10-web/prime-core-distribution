"""Reconcile one contest's dated claims, ordered by revision rather than arrival."""

from collections.abc import Iterable, Iterator
from itertools import groupby
from operator import itemgetter


# revision, kind, ISO date, source label, snapshot digest, one-based item position
Row = tuple[int, str, str, str, str, int]


def _unique_rows(rows: Iterable[Row]) -> Iterator[Row]:
    """The query orders all six columns, so identical evidence is adjacent."""
    last = None
    for record in rows:
        row = tuple(record)
        if last is not None and row < last:
            raise ValueError("unordered_claims")
        if row != last:
            last = row
            yield row


def _alternatives(rows: Iterable[Row]) -> list[dict]:
    choices = []
    for value, claims in groupby(rows, itemgetter(2)):
        evidence = [
            {"source": source, "digest": digest, "position": position}
            for _, _, _, source, digest, position in claims
        ]
        choices.append({"value": value, "evidence": evidence})
    return choices


def iter_history(rows: Iterable[Row]) -> Iterator[dict]:
    """Yield one event per revision and kind from a single sorted contest.

    A missing kind leaves its previous state intact. Multiple dates in the
    same revision block a decision regardless of how often each date appears.
    Only an unambiguous later revision of that kind can resolve a conflict.
    """
    last_value = {}
    for (revision, kind), claims in groupby(_unique_rows(rows), itemgetter(0, 1)):
        alternatives = _alternatives(claims)
        value = alternatives[0]["value"] if len(alternatives) == 1 else None
        previous = last_value.get(kind)
        if value is None:
            status = "conflict"
        elif kind not in last_value:
            status = "initial"
        elif previous is None:
            status = "resolved"
        elif previous == value:
            status = "confirmed"
        else:
            status = "changed"
        last_value[kind] = value
        yield {
            "revision": revision, "kind": kind, "status": status,
            "value": value, "previous": previous, "alternatives": alternatives,
        }


def summarize(rows: Iterable[Row], *, history: bool = True) -> dict:
    """Scan once. With history disabled, retain only the latest event per kind."""
    current = {}
    events = []
    for event in iter_history(rows):
        current[event["kind"]] = event
        if history:
            events.append(event)
    review = sorted(k for k, event in current.items() if event["status"] == "conflict")
    report = {"current": current, "review": review}
    if history:
        report["history"] = events
    return report
