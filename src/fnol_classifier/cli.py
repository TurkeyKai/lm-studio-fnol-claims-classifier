"""CLI for Local LM Studio FNOL Claims Classifier."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Optional, Sequence

from .engine import classify_fnol_batch, demo_fnol_batch
from .report import generate_html_report


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Privacy-First Local LM Studio FNOL Claims Classifier")
    parser.add_argument("--lm-studio", action="store_true")
    parser.add_argument("--lm-studio-url", default="http://localhost:1234/v1")
    parser.add_argument("--model", default="local-model")
    parser.add_argument("--report", type=Path, default=None)
    args = parser.parse_args(argv)

    items = classify_fnol_batch(demo_fnol_batch(), use_lm_studio=args.lm_studio, base_url=args.lm_studio_url, model=args.model)
    print(f"=== FNOL Claims Classifier ({len(items)} notes) ===")
    for c in items:
        print(f"  {c.claim_id} | {c.reserving_line:10s} | {c.severity_band:12s} | Res=${c.suggested_initial_reserve:8,.0f} | [{c.mode}]")
    if args.report is not None:
        generate_html_report(items, output_path=args.report)
        print(f"Saved HTML report to {args.report}")
    return 0
