"""Bounded UTF-8 feed reader. No URL is fetched."""
from pathlib import Path
import re
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET

MAX_INPUT = 1_000_000
MAX_ITEMS = 100
ATOM = "{http://www.w3.org/2005/Atom}"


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


def _fields(entry, atom):
    if not atom:
        return _plain_text(entry.findall("title")), _plain_text(entry.findall("link"))
    title = _plain_text(entry.findall(ATOM + "title"))
    links = [link.get("href", "").strip() for link in entry.findall(ATOM + "link")
             if link.get("rel", "alternate") == "alternate"]
    # Choosing the first of several links would make the result order-dependent.
    return title, links[0] if len(links) == 1 else ""


def _records(root):
    atom = root.tag == ATOM + "feed"
    if atom:
        entries = root.findall(ATOM + "entry")
    elif root.tag == "rss":
        if root.get("version") != "2.0":
            raise ValueError("unsupported_rss_version")
        if root.findall("item"):
            raise ValueError("misplaced_rss_item")
        channels = root.findall("channel")
        if len(channels) != 1:
            raise ValueError("invalid_rss_channel_count")
        entries = channels[0].findall("item")
    else:
        raise ValueError("unsupported_feed")
    if len(entries) > MAX_ITEMS:
        raise ValueError("too_many_items")
    # A wrong namespace or wrapper can otherwise look like a valid empty feed.
    records = {node for node in root.iter()
               if node.tag.rsplit("}", 1)[-1] in ("entry", "item")}
    if records != set(entries):
        raise ValueError("unexpected_record_structure")
    return [_fields(entry, atom) for entry in entries]


def read_entries(raw: bytes) -> list[tuple[str, str]]:
    """Return (title, URL) pairs. Keep the full title for change detection."""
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
    return _records(ET.fromstring(decoded))
