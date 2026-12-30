"""Zero-dependency local LM Studio HRP Portfolio Allocation & Risk-Budgeting Memo generator."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass

from .engine import HRPResult


@dataclass(frozen=True)
class HRPAllocationMemo:
    """Structured HRP portfolio allocation brief from local LM Studio or offline fallback."""

    source: str
    model: str
    memo: str


def _offline_fallback(res: HRPResult) -> str:
    top_asset, top_w = max(res.hrp_weights.items(), key=lambda kv: kv[1])
    vol_red_bps = (res.ew_vol - res.hrp_vol) * 10_000.0
    order_str = " -> ".join(res.ordered_assets)
    return (
        f"Hierarchical Risk Parity (HRP) Allocation Memo (Deterministic Offline Fallback)\n"
        f"- Cluster Topology: Quasi-diagonalized leaf ordering [{order_str}] isolates correlated sleeves without matrix inversion.\n"
        f"- Volatility Control: HRP Ann Vol={res.hrp_vol*100:.2f}% vs Equal-Weight={res.ew_vol*100:.2f}% "
        f"({vol_red_bps:+.0f} bps vol reduction) and IVP={res.ivp_vol*100:.2f}%.\n"
        f"- Top Allocation: {top_asset} receives {top_w*100:.2f}% weight as lowest-variance cluster anchor.\n"
        f"- Rebalancing Note: Re-estimate correlation distances quarterly with shrinkage before rebalancing risk budgets."
    )


def generate_hrp_allocation_memo(
    res: HRPResult,
    base_url: str = "http://localhost:1234/v1",
    model: str = "local-model",
    timeout: float = 15.0,
) -> HRPAllocationMemo:
    """Query local LM Studio OpenAI-compatible API for an HRP IC brief, with offline fallback."""
    url = base_url.rstrip("/") + "/chat/completions"
    weights_str = ", ".join(f"{a}={res.hrp_weights[a]*100:.1f}%" for a in res.ordered_assets)
    prompt = (
        "You are a Multi-Asset Quantitative Portfolio Manager reviewing a Hierarchical Risk Parity (HRP) allocation. "
        "Provide a concise 4-bullet Investment Committee brief.\n"
        f"Cluster Order: {' -> '.join(res.ordered_assets)}\n"
        f"HRP Weights: {weights_str}\n"
        f"Annualized Vol: HRP={res.hrp_vol*100:.2f}%, IVP={res.ivp_vol*100:.2f}%, Equal-Weight={res.ew_vol*100:.2f}%"
    )
    payload = json.dumps(
        {
            "model": model,
            "messages": [
                {"role": "system", "content": "You are a senior Quantitative Portfolio Manager specializing in HRP & Risk Parity."},
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.2,
            "max_tokens": 350,
        }
    ).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        content = data["choices"][0]["message"]["content"].strip()
        return HRPAllocationMemo(source="lm_studio", model=data.get("model", model), memo=content)
    except (urllib.error.URLError, TimeoutError, KeyError, IndexError, ValueError, OSError):
        return HRPAllocationMemo(source="offline_fallback", model="deterministic-hrp-pm", memo=_offline_fallback(res))
