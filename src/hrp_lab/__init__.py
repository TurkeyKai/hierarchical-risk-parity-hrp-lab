"""Pure-Python Hierarchical Risk Parity (HRP) Portfolio Allocation Engine."""

from .engine import (
    HRPResult,
    compute_hrp_allocation,
    correlation_distance,
    demo_multi_asset_returns,
)
from .lm_studio import HRPAllocationMemo, generate_hrp_allocation_memo
from .report import generate_html_report

__all__ = [
    "HRPResult",
    "correlation_distance",
    "compute_hrp_allocation",
    "demo_multi_asset_returns",
    "HRPAllocationMemo",
    "generate_hrp_allocation_memo",
    "generate_html_report",
]
