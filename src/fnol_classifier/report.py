"""Warm editorial HTML + SVG report for Local LM Studio FNOL Claims Classifier."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Optional, Sequence

from .engine import FNOLClassification


def _reserves_svg(items: Sequence[FNOLClassification]) -> str:
    by_line: Dict[str, float] = {}
    for c in items:
        by_line[c.reserving_line] = by_line.get(c.reserving_line, 0.0) + c.suggested_initial_reserve
    pairs = sorted(by_line.items(), key=lambda kv: kv[1], reverse=True)
    w, h = 720, 44 + len(pairs) * 42
    max_v = max((v for _, v in pairs), default=1.0) or 1.0
    bars = []
    for idx, (line, val) in enumerate(pairs):
        y = 20 + idx * 42
        bw = (val / max_v) * 400
        bars.append(
            f'<text x="16" y="{y + 18}" font-size="13" fill="#3d2b1f" font-weight="700">{line}</text>'
            f'<rect x="165" y="{y + 4}" width="{bw:.1f}" height="22" rx="6" fill="#c2410c"/>'
            f'<text x="{173 + bw:.1f}" y="{y + 19}" font-size="12" fill="#7c2d12" font-weight="700">${val:,.0f}</text>'
        )
    return f'<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg"><rect width="{w}" height="{h}" rx="12" fill="#fffcf8" stroke="#efd8c2"/>{"".join(bars)}</svg>'


def generate_html_report(items: Sequence[FNOLClassification], output_path: Optional[Path] = None) -> str:
    tot_res = sum(c.suggested_initial_reserve for c in items)
    rows = "".join(
        f"<tr><td><strong>{c.claim_id}</strong></td><td><code>{c.reserving_line}</code></td><td>{c.severity_band}</td>"
        f"<td><strong>${c.suggested_initial_reserve:,.0f}</strong></td><td>{c.mode}</td><td>{c.rationale}</td></tr>"
        for c in items
    )
    html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><title>Local LM Studio FNOL Claims Triage Report</title>
<style>
body{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;background:linear-gradient(135deg,#fdfaf5,#fff4e6,#fae8d0);color:#3d2b1f;margin:0;padding:32px;}}
.wrap{{max-width:980px;margin:0 auto;background:#fffcf8;border:1px solid #efd8c2;border-radius:18px;padding:32px;}}
h1{{color:#7c2d12;margin-top:0;}} h2{{color:#9a3412;border-bottom:1px solid #efd8c2;padding-bottom:6px;}}
table{{width:100%;border-collapse:collapse;margin-top:12px;}} th,td{{padding:9px 10px;border-bottom:1px solid #f3e2cf;text-align:left;font-size:14px;}} th{{background:#fff4e6;color:#7c2d12;}}
</style></head><body><div class="wrap">
<h1>Privacy-First FNOL Claims Classifier &amp; Initial Case Reserving</h1>
<p>Classified <strong>{len(items)} FNOL intake notes</strong> | Total Suggested Initial Case Reserves: <strong>${tot_res:,.0f}</strong></p>
<h2>Initial Case Reserves by Actuarial Reserving Line</h2>
{_reserves_svg(items)}
<h2>Claim-by-Claim Routing Schedule</h2>
<table><thead><tr><th>Claim</th><th>Reserving Line</th><th>Severity</th><th>Init Reserve</th><th>Mode</th><th>Rationale</th></tr></thead>
<tbody>{rows}</tbody></table>
</div></body></html>"""
    if output_path is not None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(html, encoding="utf-8")
    return html
