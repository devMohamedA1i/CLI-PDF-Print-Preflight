"""CLI for cli-pdf-print-preflight."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import inspect_pdf


def build_parser():
    p = argparse.ArgumentParser(
        prog="cli-pdf-print-preflight",
        description="Validate print-ready PDFs for pages, trim, bleed, fonts, and images.",
    )
    p.add_argument("pdf", type=Path)
    p.add_argument("--min-bleed-mm", type=float, default=3.0)
    p.add_argument("--format", choices=["text", "json"], default="text")
    p.add_argument("--fail-on-issues", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        report = inspect_pdf(args.pdf, min_bleed_mm=args.min_bleed_mm)
        if args.format == "json":
            print(json.dumps(report.to_dict(), indent=2))
        else:
            print(f"pages={report.page_count} ok={report.ok}")
            for page in report.pages:
                size = page["media_size"]
                print(
                    f"page {page['page']}: {size['width_mm']}x{size['height_mm']}mm "
                    f"bleed={page['bleed_mm']}"
                )
            for issue in report.issues:
                print(f"issue: {issue}")
        return 1 if args.fail_on_issues and not report.ok else 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
