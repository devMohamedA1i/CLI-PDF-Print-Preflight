# cli-pdf-print-preflight

Validate print-ready PDFs for page count, trim dimensions, bleed margins, embedded fonts, and image resolution signals.

Built in Python for developer CLI workflows and media automation—fast, scriptable, and offline-testable.

## Problem

A PDF that looks fine on screen can fail at the printer: no bleed, unembedded fonts, mixed trim sizes, or undersized images. This preflight reports those risks before handoff.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Check a PDF:

```bash
cli-pdf-print-preflight book.pdf --min-bleed-mm 3 --fail-on-issues
```

3. Emit JSON:

```bash
cli-pdf-print-preflight book.pdf --format json > preflight.json
```

## Architecture

pypdf page boxes provide media and trim sizes; bleed is the total media-minus-crop difference. Fonts are inspected for descriptors, and images report pixel dimensions with a low-resolution heuristic. Inconsistent page sizes are flagged.

## Usage

```python
from cli_pdf_print_preflight import inspect_pdf

report = inspect_pdf("book.pdf", min_bleed_mm=3)
print(report.ok, report.issues)
```

CLI flags: positional `pdf`, `--min-bleed-mm`, `--format {text,json}`, and `--fail-on-issues`.

## License

Apache-2.0. See [LICENSE](LICENSE).
