# Radar Fiscal · From authorization to final approval

[Português](RADAR.pt-BR.md) · [Fixtures](../examples/radar) · [Architecture](ARCHITECTURE.md)

Use Python 3.11+ with SQLite from the repository root. The example runs offline with synthetic data. Pick a trusted local directory and a fresh database name. Reuse this name to keep observations across commands. Pick a new name to repeat the entire walkthrough from an empty state.

## Track a deadline

```bash
python -m prime_core radar ingest --db radar.sqlite --source BANCA examples/radar/board.xml
python -m prime_core radar ingest --db radar.sqlite --source BANCA examples/radar/extension.xml
python -m prime_core radar ingest --db radar.sqlite --source BOLETIM examples/radar/mirror.xml
python -m prime_core radar ingest --db radar.sqlite --source DIARIO examples/radar/dispute.xml
python -m prime_core radar ingest --db radar.sqlite --source BANCA examples/radar/exam.xml
python -m prime_core radar list --db radar.sqlite --review-only
```

1. Registration closes on March 10. The next description changes that date to March 17 with the same title and link. Look for a `changed` alert on `registration`.
2. A second source repeats March 17 at another URL. The report retains both sources without another alert.
3. A third source says March 16 for the same revision. Registration becomes `null` and appears in `review`. Two copies of one date do not settle a disagreement.
4. The exam moves from April 20 to April 25. The `list --review-only` query still shows the open registration conflict. Omit that option to list all contests.

## Replay the evidence

```bash
python -m prime_core radar ingest --db radar.sqlite --source BANCA examples/radar/followup.xml
python -m prime_core radar show --db radar.sqlite --contest SERRA-2027-04 --current
python -m prime_core radar show --db radar.sqlite --contest SERRA-2027-04 --as-of 4
python -X utf8 -m prime_core radar show --db radar.sqlite --contest SERRA-2027-04 --html > radar.html
```

Revision 5 settles registration on March 17. Revision 6 announces results and appeals. Revision 7 records final approval. Open `radar.html` locally. Expand a row to see the source, one-based item position and SHA-256 digest of the original file bytes. Redirection with `>` replaces an existing file. Use a fresh path and a UTF-8 terminal.

`--current` omits history. `--as-of 4` replays revisions up to and including 4, even those imported late. This is a revision cutoff, independent of import time.

## Input contract

Use a title, HTTPS link and plain text for each RSS 2.0 `item` or Atom `entry`. Atom uses `summary` instead of `description` and the link's `href` attribute. Preserve the same contest identifier from authorization through final approval.

```xml
<pc:notice xmlns:pc="urn:prime:radar:1" contest="SERRA-2027-04" revision="2"/>
<description>Inscrições até 10/03/2027; Prova em 20/04/2027</description>
```

For unmarked files covering just one contest and revision, add `--contest SERRA-2027-04 --revision 2` to `ingest`. These options apply to the entire batch. Any embedded markers must agree.

- A contest ID begins with an uppercase ASCII letter. The first component allows up to 32 uppercase ASCII letters, underscores and digits. Append a hyphen, four year digits, another hyphen and a one-to-eight-digit local key. `04` and `4` are different. Assign different codes to different issuers.
- Assign revisions 1–1,000,000 without leading zeros. Sources must share the same revision numbering. For each field the greatest revision takes precedence. A revision can cover several fields. Omitted fields retain their previous states.
- Source labels are case-sensitive ASCII strings of up to 32 characters. Start with a letter and use only letters, digits, underscores or hyphens. These labels are operator-supplied.
- Use a valid `DD/MM/YYYY` after each exact Portuguese phrase below. Separate fields with a semicolon. Each field may appear once per record. Free text, HTML, date ranges and approximate dates are unsupported.

| Exact phrase | Output field |
| --- | --- |
| Autorização em | `authorization` |
| Edital em | `notice` |
| Inscrições até | `registration` |
| Pagamento até | `payment` |
| Prova em | `exam` |
| Recursos até | `appeal` |
| Resultado em | `result` |
| Homologação em | `homologation` |

## Read the alerts

The scanner compares candidate dates before and after the batch. It emits `first_seen` for the first uncontested value, `changed` for a different date, `conflict` for competing dates in the latest revision of a field and `resolved` for a later unambiguous revision of that field. Use `show` for intermediate history, including confirmations in later revisions. An empty snapshot never cancels a contest.

Identical bytes from the same source are skipped. Rebinding the same bytes from that source to another identity fails. For a new revision with identical text, include the marker inside the file. Retain originals to verify the evidence. Intermediate alerts depend on batch order. Reconstructed history for the same observations is independent of import order.

## Failure handling and verification

Import 1–20 trusted local files per source batch. Each file may contain up to 100 records and 1,000,000 bytes. Validation precedes a single write transaction. A failed batch adds no observations. Exit 0 means success, including unresolved conflicts. Exit 2 indicates bad input or query and 3 indicates a database access error. Where present, `file_index` is one-based.

```bash
python -m unittest discover -s tests -v
python -B tools/check_radar.py --smoke
python -B tools/check_radar.py
```

The smoke check uses 4,000 notices. The full check uses 100,000 notices in 1,000 files and verifies every date and proof across two temporary databases, with forward and reverse order plus a replay of the first import. The scale check exercises registration only. Unit and integration tests cover conflicts and the other fields.

Radar does not fetch public notices, interpret PDFs or establish legal authority. The operator supplies source identities and comparable revisions. Use synthetic inputs only. [Local data precautions](../SECURITY.md).
