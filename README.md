# PRIME CORE Open · Offline feed tools

[Português brasileiro](README.pt-BR.md) · [MIT](LICENSE) · [Changes](CHANGELOG.md)

A library published three events on Monday and three on Tuesday. Which events changed? These Python tools read local RSS 2.0 and Atom files, measure source availability and compare entries by URL. The examples are fictional. The tools use the standard library and run without a network connection.

## Try the examples

Use Python 3.11 or later from the repository root. No packages, account or credentials are needed.

```bash
python -m prime_core scan examples/feed_ok.xml
python -m prime_feed inspect prime_feed/examples/before.xml
python -m prime_feed diff prime_feed/examples/before.xml prime_feed/examples/after.xml
python -m unittest discover -s tests -v
```

| Command | Question | What the example shows |
| --- | --- | --- |
| `scan` | Which files could be read? | Three entries, two distinct valid links and one repeated link. |
| `inspect` | Is a file suitable for comparison? | Three distinct links, with no invalid rows or conflicting titles. |
| `diff` | Which entries changed between two copies of the same feed? | One appeared, one went missing, one changed title and one stayed the same. |

An item may have fallen outside the current publication window. Check the original notice before concluding that an event was canceled. An unreadable file always suppresses the comparison.

## Input and output

- Use only synthetic, trusted local files with a `.xml`, `.rss` or `.atom` extension. Each must be UTF-8, at most 1,000,000 bytes and contain at most 100 entries. Avoid personal, regulated or confidential data, credentials and private links.
- The scanner accepts 1–20 files. For a partial failure, run `python -m prime_core scan examples/feed_ok.xml examples/feed_bad.xml` (exit 2). Try `python -m prime_core scan examples/feed_bad.xml` for total failure (exit 3). A readable file may still contain invalid entries. Check `counts.invalid` even after exit 0.
- The commands print JSON with counts, positions or diagnostic codes. They omit titles, links and file paths. The reader implements a subset of RSS and Atom and never fetches a link.

See the [comparison guide](prime_feed/README.md), [architecture and limits](docs/ARCHITECTURE.md), [security policy](SECURITY.md) and [contribution guide](CONTRIBUTING.md).

## Development version

This is a breaking change from 2.0.0rc2. Only the feed tools remain in active development. See the [migration notes and source history](CHANGELOG.md) before updating a previous installation. Development included AI assistance. The [MIT license](LICENSE) covers the published software and documentation.
