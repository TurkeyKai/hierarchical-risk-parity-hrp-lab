"""CLI for Hierarchical Risk Parity (HRP) Lab."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Optional, Sequence

from .engine import compute_hrp_allocation, demo_multi_asset_returns
from .lm_studio import generate_hrp_allocation_memo
from .report import generate_html_report


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Hierarchical Risk Parity (HRP) Portfolio Allocation Lab")
    parser.add_argument("--days", type=int, default=300)
    parser.add_argument("--report", type=Path, default=None)
    parser.add_argument("--lm-studio", action="store_true", help="Generate HRP IC memo via local LM Studio")
    parser.add_argument("--lm-studio-url", default="http://localhost:1234/v1")
    parser.add_argument("--model", default="local-model")
    args = parser.parse_args(argv)

    assets, returns = demo_multi_asset_returns(n_days=args.days)
    res = compute_hrp_allocation(assets, returns)
    print(f"=== Hierarchical Risk Parity (HRP) | Cluster Order: {' -> '.join(res.ordered_assets)} ===")
    print(f"  Annual Vol: HRP={res.hrp_vol*100:.2f}% | IVP={res.ivp_vol*100:.2f}% | Equal-Weight={res.ew_vol*100:.2f}%")
    for a in res.ordered_assets:
        print(f"  {a:4s} | HRP={res.hrp_weights[a]*100:5.2f}% | IVP={res.ivp_weights[a]*100:5.2f}% | EW={res.ew_weights[a]*100:5.2f}%")
    if args.lm_studio:
        memo = generate_hrp_allocation_memo(res, base_url=args.lm_studio_url, model=args.model)
        print(f"\n[{memo.source} | {memo.model}]\n{memo.memo}")
    if args.report is not None:
        generate_html_report(res, output_path=args.report)
        print(f"Saved HTML report to {args.report}")
    return 0
