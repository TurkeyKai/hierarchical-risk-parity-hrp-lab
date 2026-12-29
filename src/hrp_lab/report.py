"""Warm editorial HTML + SVG report for Hierarchical Risk Parity (HRP) Lab."""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from .engine import HRPResult


def _weights_svg(res: HRPResult) -> str:
    w, h = 720, 44 + len(res.ordered_assets) * 42
    max_w = max(res.hrp_weights.values(), default=0.5) or 0.5
    bars = []
    for idx, a in enumerate(res.ordered_assets):
        y = 20 + idx * 42
        wt = res.hrp_weights[a]
        bw = (wt / max_w) * 420
        bars.append(
            f'<text x="16" y="{y + 18}" font-size="13" fill="#3d2b1f" font-weight="700">{a}</text>'
            f'<rect x="110" y="{y + 4}" width="{bw:.1f}" height="22" rx="6" fill="#c2410c"/>'
            f'<text x="{118 + bw:.1f}" y="{y + 19}" font-size="12" fill="#7c2d12" font-weight="700">{wt * 100:.1f}%</text>'
        )
    return f'<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg"><rect width="{w}" height="{h}" rx="12" fill="#fffcf8" stroke="#efd8c2"/>{"".join(bars)}</svg>'


def generate_html_report(res: HRPResult, output_path: Optional[Path] = None) -> str:
    rows = "".join(
        f"<tr><td><strong>{a}</strong></td><td><strong>{res.hrp_weights[a]*100:.2f}%</strong></td>"
        f"<td>{res.ivp_weights[a]*100:.2f}%</td><td>{res.ew_weights[a]*100:.2f}%</td></tr>"
        for a in res.ordered_assets
    )
    html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><title>Hierarchical Risk Parity (HRP) Report</title>
<style>
body{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;background:linear-gradient(135deg,#fdfaf5,#fff4e6,#fae8d0);color:#3d2b1f;margin:0;padding:32px;}}
.wrap{{max-width:960px;margin:0 auto;background:#fffcf8;border:1px solid #efd8c2;border-radius:18px;padding:32px;}}
h1{{color:#7c2d12;margin-top:0;}} h2{{color:#9a3412;border-bottom:1px solid #efd8c2;padding-bottom:6px;}}
.kpis{{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin:18px 0;}}
.kpi{{background:#fff7ed;border:1px solid #fed7aa;border-radius:12px;padding:14px;}}
.kpi .lbl{{font-size:12px;color:#7c2d12;text-transform:uppercase;}} .kpi .val{{font-size:21px;font-weight:700;color:#c2410c;margin-top:4px;}}
table{{width:100%;border-collapse:collapse;margin-top:12px;}} th,td{{padding:9px 12px;border-bottom:1px solid #f3e2cf;text-align:left;}} th{{background:#fff4e6;color:#7c2d12;}}
</style></head><body><div class="wrap">
<h1>Hierarchical Risk Parity (HRP) Allocation Report</h1>
<p>Quasi-Diagonal Cluster Order: <strong>{" &rarr; ".join(res.ordered_assets)}</strong></p>
<div class="kpis">
  <div class="kpi"><div class="lbl">HRP Annual Vol</div><div class="val">{res.hrp_vol * 100:.2f}%</div></div>
  <div class="kpi"><div class="lbl">Inverse-Vol (IVP)</div><div class="val">{res.ivp_vol * 100:.2f}%</div></div>
  <div class="kpi"><div class="lbl">Equal-Weight (1/N)</div><div class="val">{res.ew_vol * 100:.2f}%</div></div>
</div>
<h2>HRP Clustered Weights</h2>
{_weights_svg(res)}
<h2>HRP vs IVP vs Equal-Weight Comparison</h2>
<table><thead><tr><th>Asset (Cluster Order)</th><th>HRP Weight</th><th>Inverse-Vol</th><th>Equal-Weight</th></tr></thead>
<tbody>{rows}</tbody></table>
</div></body></html>"""
    if output_path is not None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(html, encoding="utf-8")
    return html
