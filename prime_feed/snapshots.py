"""Bounded UTF-8 feed reader. No URL is fetched."""
from collections.abc import Callable
from pathlib import Path
import re
from typing import TypeVar
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET

MAX_INPUT = 1_000_000
MAX_ITEMS = 100
ATOM = "{http://www.w3.org/2005/Atom}"
T = TypeVar("T")


def read_bounded(path: Path, limit: int = MAX_INPUT) -> bytes:
    with path.open("rb") as stream:
        data = stream.read(limit + 1)
    if len(data) > limit:
        raise ValueError("input_too_large")
    return data


def safe_reference(value):
    """Check syntax only. A matching URL may still be unreachable or unsafe."""
    if (not isinstance(value, str) or len(value) > 2048 or "\\" in value
            or any(c.isspace() or ord(c) < 32 or ord(c) == 127 for c in value)):
        return False
    try:
        p = urlsplit(value)
        return (p.scheme == "https" and bool(p.hostname) and "." in p.hostname
                and all(p.hostname.split(".")) and not p.netloc.endswith(":")
                and p.username is None and p.password is None and p.port in (None, 443))
    except ValueError:
        return False


def _plain_text(nodes) -> str:
    # An empty field is flagged with its row number by the indexer.
    if len(nodes) != 1 or len(nodes[0]) != 0:
        return ""
    return (nodes[0].text or "").strip()


def entry_fields(entry: ET.Element, atom: bool) -> tuple[str, str]:
    """Extract the title and primary URL using the same rules for all readers."""
    if not atom:
        return _plain_text(entry.findall("title")), _plain_text(entry.findall("link"))
    title = _plain_text(entry.findall(ATOM + "title"))
    links = [link.get("href", "").strip() for link in entry.findall(ATOM + "link")
             if link.get("rel", "alternate") == "alternate"]
    # Choosing the first of several links would make the result order-dependent.
    return title, links[0] if len(links) == 1 else ""


class _FeedReader:
    """XMLParser target that builds one record at a time, skipping feed metadata."""

    def __init__(self, project, record_only):
        self.project = project
        self.record_only = record_only
        self.path = []
        self.rows = []
        self.record = None
        self.root_error = None
        self.channels = 0
        self.count = 0
        self.bad_structure = False

    def start(self, tag, attrs):
        if not self.path:
            self.atom = tag == ATOM + "feed"
            self.container = [tag] if self.atom else ["rss", "channel"]
            self.record_tag = ATOM + "entry" if self.atom else "item"
            if tag == "rss" and attrs.get("version") != "2.0":
                self.root_error = "unsupported_rss_version"
            elif tag != "rss" and not self.atom:
                self.root_error = "unsupported_feed"
        elif self.path == ["rss"] and tag == "channel":
            self.channels += 1
        elif self.path == ["rss"] and tag == "item":
            self.root_error = self.root_error or "misplaced_rss_item"
        elif self.path == self.container and tag == self.record_tag:
            self.count += 1
            if self.count <= MAX_ITEMS:
                self.record = ET.TreeBuilder()
        elif tag.rsplit("}", 1)[-1].lower() in ("item", "entry"):
            # Reject disguised or misplaced records even inside skipped metadata.
            self.bad_structure = True
        elif self.record is None and tag in self.record_only:
            # A projection may reserve extension tags for individual records.
            self.bad_structure = True
        self.path.append(tag)
        if self.record is not None:
            self.record.start(tag, attrs)

    def data(self, text):
        if self.record is not None:
            self.record.data(text)
        elif self.path == self.container or self.path == ["rss"]:
            # Escaped records and export errors can resemble an empty feed.
            if text.strip(" \t\r\n"):
                self.bad_structure = True

    def end(self, tag):
        self.path.pop()
        if self.record is not None:
            self.record.end(tag)
            if self.path == self.container:
                self.rows.append(self.project(self.record.close(), self.atom, self.count))
                self.record = None

    def close(self):
        # Wait for well-formed XML before reporting structural errors or rows.
        if self.root_error:
            raise ValueError(self.root_error)
        if not self.atom and self.channels != 1:
            raise ValueError("invalid_rss_channel_count")
        if self.count > MAX_ITEMS:
            raise ValueError("too_many_items")
        if self.bad_structure:
            raise ValueError("unexpected_record_structure")
        return self.rows


def read_entries(raw: bytes) -> list[tuple[str, str]]:
    """Return (title, URL) pairs. Keep the full title for change detection."""
    return project_entries(raw, lambda entry, atom, position: entry_fields(entry, atom))


def project_entries(raw: bytes, project: Callable[[ET.Element, bool, int], T], *,
                    record_only: tuple[str, ...] = ()) -> list[T]:
    """Apply a pure projection to each record, passing its Atom flag and 1-based position.

    Projections run before the last byte is validated. Return data without side
    effects so an invalid document cannot commit partial results.
    """
    if not isinstance(raw, bytes):
        raise ValueError("snapshot_unavailable")
    if len(raw) > MAX_INPUT:
        raise ValueError("input_too_large")
    decoded = raw.decode("utf-8-sig")
    if decoded.startswith("\ufeff"):
        raise ValueError("repeated_byte_order_mark")
    if "\x00" in decoded or re.search(r"<!\s*(?:DOCTYPE|ENTITY)\b", decoded, re.I):
        raise ValueError("xml_declaration_forbidden")
    declaration = re.match(r"<\?xml\s+([^?]*)\?>", decoded)
    if declaration:
        encoding = re.search(r"""\bencoding\s*=\s*(['"])([^'"]+)\1""", declaration.group(1))
        if encoding and encoding.group(2).lower() != "utf-8":
            raise ValueError("unsupported_xml_encoding")
    parser = ET.XMLParser(target=_FeedReader(project, record_only))
    parser.feed(decoded)
    return parser.close()
