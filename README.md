# PRIME CORE Open — 2.0.0rc2

**Release candidate (RC2) — experimental, not production-ready.** [Português brasileiro](README.pt-BR.md)

PRIME CORE Open is a small, auditable Python toolkit for experimenting with evidence-based AI evaluation and supervised information pipelines. Its design separates deterministic checks from human judgment. The public edition uses synthetic examples and does not include the original project's private configuration, history or operational data.

## Compare saved feeds with [PRIME Feed](prime_feed/README.md)

Use `python -m prime_feed diff prime_feed/examples/before.xml prime_feed/examples/after.xml` to find new, missing and retitled publications. PRIME Feed runs from its own folder with Python's standard library. The original `prime_core scan` command still checks source coverage, and `prime_core evaluate` still checks quotations.

## What works in this candidate

- Checks whether a quoted passage exists verbatim in a supplied source, and identifies missing references or mismatches.
- Reads local RSS 2.0/Atom snapshots, counts duplicates and invalid records, and distinguishes healthy, degraded and unavailable source coverage. RC2 rejects unsupported XML encoding declarations, RSS versions other than 2.0, missing/multiple direct channels and misplaced root-level items. Empty but structurally supported snapshots remain valid; this is a limited parser, not full RSS/Atom schema certification.
- Provides a bilingual review rubric and explicit human-review gates.
- Runs offline without credentials, model APIs, external dependencies or network access in the application.

Literal matches do **not** prove entailment, factual correctness or overall answer quality. Claims and sources are supplied by the reviewer. The toolkit does not automatically extract every claim, validate external URLs, browse, contact third parties, or run autonomous LLM agents.

## Quick start

From the repository root, using Python 3.11 or later:

```bash
python -m unittest discover -s tests -v
python -m prime_core evaluate examples/case_en.json
python -m prime_core scan examples/feed_ok.xml
python -m prime_core scan examples/feed_ok.xml examples/feed_bad.xml
```

The last example intentionally exits with code 2 and reports degraded source health. A successful evaluation command means the checks ran; it is not approval of the answer. See [architecture](docs/ARCHITECTURE.md), [evaluation rubric](docs/RUBRIC.md), [security](SECURITY.md) and [contributing](CONTRIBUTING.md).

## Roadmap (not implemented)

Optional model-provider adapters, independent source verification, expanded PT-BR evaluation datasets with consent and licenses, calibration studies, and metrics for human agreement. Any future network/model integration requires explicit approval, privacy controls and cost limits.

## Licensing

The software and accompanying documentation in this sanitized repository are licensed under the [MIT License](LICENSE).

Copyright (c) 2026 Bruno da Silva Lo Bianco.

Developed as an independent project under the maintainer's direction with AI assistance. The maintainer has confirmed the rights or permissions necessary to license the selected components. The license does not extend to the separate private core, its operational data, confidential materials or other excluded components.

The MIT license governs copies of the covered software. Repository visibility, release status and acceptance of contributions are separate decisions. Contributions are subject to [maintainer review and repository controls](CONTRIBUTING.md).
