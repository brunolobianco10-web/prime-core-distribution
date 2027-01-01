# PRIME Feed

[Português brasileiro](README.pt-BR.md) · [MIT license](LICENSE)

Compare two local copies of a publication feed. A library posts three events on Monday and three on Tuesday. Did anything change? The [first file](examples/before.xml) and [second file](examples/after.xml) have equal counts, yet one event appeared, one dropped out and one title changed.

## Try it offline

Use Python 3.11+ from the directory containing `prime_feed/`. The tool and its tests use only the Python standard library. The folder runs independently of `prime_core/`. If you redistribute it, include the [MIT license](LICENSE) with its copyright and permission notices.

```bash
python -m prime_feed inspect prime_feed/examples/before.xml
python -m prime_feed diff prime_feed/examples/before.xml prime_feed/examples/after.xml
python -m unittest discover -s prime_feed/tests -v
```

The first command checks a file for invalid entries, duplicates and conflicting titles. The second compares the two files in the order supplied. Here is how to read the example's JSON report. Positions start at 1.

| Result | Where to look | What happened |
|---|---|---|
| `added` | After, entry 2 | Clube de poesia appeared. |
| `missing` | Before, entry 3 | Feira do livro left the feed. A shorter publication window can explain this. |
| `retitled` | Before 1 → after 3 | The reading changed from Saturday to Sunday in the title. Check the original notice to confirm the date. |
| `unchanged` | Count of 1 | Oficina de escrita kept its URL and title despite moving. |

## Check the result before acting

- **Did a date change?** If only the description moves an event from Saturday to Sunday, the comparison still reports it as `unchanged`. Check the event notice for details outside the title and URL.
- **Did every item disappear?** A valid empty feed can produce `healthy` with every distinct URL marked `missing`. Check the source and publication window. A zero-byte file fails parsing and suppresses the comparison.
- **Did the export fail?** Text such as `Export failed` directly inside `rss`, `channel` or Atom `feed` can look like an empty result. The reader rejects this text, escaped records at those levels and misplaced or miscapitalized `item` and `entry` elements, even in extensions. Look for `unexpected_record_structure` or `misplaced_rss_item`. Text inside metadata such as a feed title is allowed. A well-formed empty export can still be incomplete.
- **Where is the change?** Positions refer to the original rows, starting at 1. Identical duplicates keep their first position. Reverse the example files and entry 2 in `after.xml` becomes `missing`, while entry 3 in `before.xml` becomes `added`.

## Comparison rules

- Choose two snapshots of **the same source**, older first. The application does not fetch links, verify origin, infer dates or check whether an event was canceled.
- Each entry needs a single title with text and no nested elements, and one HTTPS link. Atom uses the alternate link, including an omitted `rel`. Multiple alternates are ambiguous. The URL check requires a dotted host with no empty labels, no credentials, at most 2,048 characters and either no port or port 443.
- Matching uses the exact URL after XML decoding and trimming. A changed query or path can appear as a missing item and an addition. Identical repeats count once. Two titles for one URL in the same file block comparison. Only the title and URL determine changes.
- Supply UTF-8 RSS 2.0 with one direct channel and direct items, or Atom with direct entries in the Atom namespace. Each file can contain up to 1,000,000 bytes and 100 entries. This reader checks a subset of the formats. A conservative text check rejects `<!DOCTYPE` and `<!ENTITY` markers even in XML comments. In that case the report shows `xml_declaration_forbidden`.
- The JSON contains counts, positions and diagnostic codes. It omits titles, links and paths. Use synthetic data only. Both commands expect regular local files with the extension `.xml`, `.rss` or `.atom`. Keep credentials, personal data and confidential content out of inputs.

## Exit codes

A usable report returns `0`. If one side fails, `diff` returns `2` (`partial_error`). If both fail, it returns `3` (`all_sources_failed`). In either case `changes` and `positions` are `null`. An unusable `inspect` input returns `3`. The CLI groups missing, unreadable and oversized files under `snapshot_unavailable`.

PRIME Feed adapts the public RSS/Atom reader from PRIME CORE Open. It runs independently, with its own comparison rules. Development included AI assistance. All examples are fictional.
