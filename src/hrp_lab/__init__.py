"""Pure-Python Hierarchical Risk Parity (HRP) Portfolio Allocation Engine."""

from .engine import (
    HRPResult,
    compute_hrp_allocation,
    correlation_distance,
    demo_multi_asset_returns,
)
from .report import generate_html_report

__all__ = [
    "HRPResult",
    "correlation_distance",
    "compute_hrp_allocation",
    "demo_multi_asset_returns",
    "generate_html_report",
]
