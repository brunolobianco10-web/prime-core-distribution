"""Strict, synthetic calendar claims from annotated RSS and Atom entries."""
from dataclasses import dataclass
from datetime import date
from functools import partial
import re
from xml.etree.ElementTree import Element, ParseError

from prime_feed.snapshots import ATOM, entry_fields, project_entries, safe_reference


_NOTICE = "{urn:prime:radar:1}notice"
_CONTEST = re.compile(r"[A-Z][A-Z0-9_]{0,31}-[0-9]{4}-[0-9]{1,8}")
_LABELS = {
    "Autorização em": "authorization",
    "Edital em": "notice",
    "Inscrições até": "registration",
    "Pagamento até": "payment",
    "Prova em": "exam",
    "Recursos até": "appeal",
    "Resultado em": "result",
    "Homologação em": "homologation",
}
KINDS = tuple(_LABELS.values())


@dataclass(frozen=True, slots=True)
class Claim:
    contest: str
    revision: int
    kind: str
    value: str
    position: int


def valid_contest(value: str) -> bool:
    """Treat the issuer, year and local identifier as an opaque, stable key."""
    return isinstance(value, str) and _CONTEST.fullmatch(value) is not None


def valid_revision(value: int) -> bool:
    return type(value) is int and 1 <= value <= 1_000_000


def _identity(entry: Element, fallback: tuple[str, int] | None) -> tuple[str, int]:
    # A changed URL or title cannot establish that two records concern one contest.
    markers = [node for node in entry.iter() if node.tag.rsplit("}", 1)[-1].lower() == "notice"]
    if not markers and fallback is not None:
        return fallback
    if len(markers) != 1 or entry.find(_NOTICE) is not markers[0]:
        raise ValueError("invalid_notice_identity")
    marker = markers[0]
    contest, revision = marker.get("contest", ""), marker.get("revision", "")
    if (len(marker) or (marker.text or "").strip() or len(marker.attrib) != 2
            or not valid_contest(contest)
            or not re.fullmatch(r"[1-9][0-9]{0,6}", revision)
            or not valid_revision(int(revision))):
        raise ValueError("invalid_notice_identity")
    key = contest, int(revision)
    if fallback is not None and key != fallback:
        raise ValueError("notice_identity_mismatch")
    return key


def _event(text: str) -> tuple[str, str]:
    label, _, value = text.strip().rpartition(" ")
    kind = _LABELS.get(label)
    if kind is None:
        raise ValueError("invalid_notice_text")
    if not re.fullmatch(r"[0-9]{2}/[0-9]{2}/[0-9]{4}", value):
        raise ValueError("invalid_notice_date")
    day, month, year = map(int, value.split("/"))
    try:
        return kind, date(year, month, day).isoformat()
    except ValueError:
        raise ValueError("invalid_notice_date") from None


def _claims(entry: Element, atom: bool, position: int, *,
            fallback: tuple[str, int] | None) -> list[Claim]:
    title, url = entry_fields(entry, atom)
    if not title or not safe_reference(url):
        raise ValueError("invalid_notice_item")
    contest, revision = _identity(entry, fallback)
    fields = entry.findall(ATOM + "summary" if atom else "description")
    if (len(fields) != 1 or len(fields[0]) or fields[0].get("type", "text") != "text"
            or (entry.text or "").strip() or any((node.tail or "").strip() for node in entry)):
        raise ValueError("invalid_notice_text")
    events = {}
    for part in (fields[0].text or "").split(";", len(KINDS)):
        kind, value = _event(part)
        if kind in events:
            raise ValueError("duplicate_notice_event")
        events[kind] = value
    return [Claim(contest, revision, kind, value, position) for kind, value in events.items()]


def read_claims(raw: bytes, *, contest: str | None = None,
                revision: int | None = None) -> list[Claim]:
    """Read a complete snapshot or reject it. A supplied identity applies to every row."""
    fallback = None
    if contest is not None or revision is not None:
        if not valid_contest(contest) or not valid_revision(revision):
            raise ValueError("invalid_notice_identity")
        fallback = contest, revision
    try:
        rows = project_entries(raw, partial(_claims, fallback=fallback), record_only=(_NOTICE,))
    except (ParseError, UnicodeError):
        raise ValueError("invalid_xml_or_encoding") from None
    return [claim for row in rows for claim in row]
