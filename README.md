# PRIME CORE Open · Offline feed tools

[Português brasileiro](README.pt-BR.md) · [MIT](LICENSE) · [Changes](CHANGELOG.md)

A library published three events on Monday and three on Tuesday. Which events changed? These Python tools check which local RSS 2.0 and Atom files are readable and compare entries by URL. The examples are fictional. The tools use the standard library and run without a network connection.

## Radar Fiscal · Follow corrections across sources

The same notice now says **17 March** in its description. Its title and link have not changed. A mirror republishes it, then another bulletin says **16 March**. Which date should the calendar show?

[Run the offline case](docs/RADAR.md) using six synthetic RSS and Atom files. The new `radar` command groups observations by a supplied contest ID, revision and milestone. The calendar withholds disputed dates, retains the evidence and reconstructs earlier revisions. Export a [self-contained report in Portuguese](docs/RADAR.pt-BR.md) or inspect the JSON. Use a local SQLite file you control. Ordinary feeds still work with `scan`, `inspect` and `diff` below.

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

## Why a repeated link can mean different things

`scan` reports the fraction of local files it could parse as `availability`. It counts each valid URL once across the batch, regardless of its title. To see how this differs from `diff`, scan the same pair of examples.

```bash
python -m prime_core scan prime_feed/examples/before.xml prime_feed/examples/after.xml
```

- **Across files**, the six entries contain four distinct URLs and two repeats. The `diff` report counts one unchanged entry and one title change. Its positions point to item 1 in the first file and entry 3 in the second. Open those XML files to see the reading move from Saturday to Sunday.
- **Within one file**, two different titles for one URL can still produce a `healthy` scan with zero invalid rows. Run `inspect` to locate the conflict. Until it is resolved, `diff` returns `null` for both `changes` and `positions`.

## Check the reader under load

A failed export can look like an empty calendar. The reader now blocks comparisons when it finds stray text such as `Export failed` directly in the channel. The [comparison tests](prime_feed/tests/test_invariants.py) check 7,225 short RSS and Atom pairs against an independent set model.

The scanner reads one file at a time. To measure the memory and time trade-off on your machine, run `python tools/measure_scan.py`. See the [method and limits](docs/ARCHITECTURE.md#batch-measurement).

## Input and output

- Use only synthetic, trusted local files with a `.xml`, `.rss` or `.atom` extension. Each must be UTF-8, at most 1,000,000 bytes and contain at most 100 entries. Avoid personal, regulated or confidential data, credentials and private links.
- The scanner accepts 1–20 files. For a partial failure, run `python -m prime_core scan examples/feed_ok.xml examples/feed_bad.xml` (exit 2). Try `python -m prime_core scan examples/feed_bad.xml` for total failure (exit 3). A readable file may still contain invalid entries. Check `counts.invalid` even after exit 0.
- The commands print JSON with counts, positions or diagnostic codes. They omit titles, links and file paths. The reader implements a subset of RSS and Atom and never fetches a link.

See the [comparison guide](prime_feed/README.md), [architecture and limits](docs/ARCHITECTURE.md), [security policy](SECURITY.md) and [contribution guide](CONTRIBUTING.md).

## Development version

This is a breaking change from 2.0.0rc2. Only the feed tools remain in active development. See the [migration notes and source history](CHANGELOG.md) before updating a previous installation. Development included AI assistance. The [MIT license](LICENSE) covers the published software and documentation.
