"""Zero-dependency Marcos Lopez de Prado Hierarchical Risk Parity (HRP) Engine."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import Dict, List, Sequence, Tuple


@dataclass(frozen=True)
class HRPResult:
    assets: List[str]
    ordered_assets: List[str]
    hrp_weights: Dict[str, float]
    ivp_weights: Dict[str, float]
    ew_weights: Dict[str, float]
    hrp_vol: float
    ivp_vol: float
    ew_vol: float


def correlation_distance(rho: float) -> float:
    """Lopez de Prado (2016) metric distance d(i, j) = sqrt(0.5 * (1 - rho))."""
    clamped = max(-1.0, min(1.0, rho))
    return math.sqrt(0.5 * (1.0 - clamped))


def _cov_and_corr(returns: Sequence[Sequence[float]]) -> Tuple[List[List[float]], List[List[float]]]:
    t = len(returns)
    n = len(returns[0])
    means = [sum(returns[r][j] for r in range(t)) / t for j in range(n)]
    cov = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i, n):
            c = sum((returns[r][i] - means[i]) * (returns[r][j] - means[j]) for r in range(t)) / max(1, t - 1)
            cov[i][j] = cov[j][i] = c * 252.0
    stds = [math.sqrt(max(cov[i][i], 1e-12)) for i in range(n)]
    corr = [[cov[i][j] / (stds[i] * stds[j]) for j in range(n)] for i in range(n)]
    return cov, corr


def _single_linkage_order(dist: List[List[float]]) -> List[int]:
    """Agglomerative single-linkage clustering returning quasi-diagonal leaf ordering."""
    n = len(dist)
    clusters: List[List[int]] = [[i] for i in range(n)]
    while len(clusters) > 1:
        best_pair = (0, 1)
        best_d = float("inf")
        for a in range(len(clusters)):
            for b in range(a + 1, len(clusters)):
                d_ab = min(dist[i][j] for i in clusters[a] for j in clusters[b])
                if d_ab < best_d:
                    best_d = d_ab
                    best_pair = (a, b)
        a, b = best_pair
        merged = clusters[a] + clusters[b]
        clusters = [c for idx, c in enumerate(clusters) if idx not in (a, b)] + [merged]
    return clusters[0]


def _cluster_variance(cov: List[List[float]], items: Sequence[int]) -> float:
    inv_diag = [1.0 / max(cov[i][i], 1e-12) for i in items]
    s = sum(inv_diag)
    w = [v / s for v in inv_diag]
    var = 0.0
    for idx_i, i in enumerate(items):
        for idx_j, j in enumerate(items):
            var += w[idx_i] * cov[i][j] * w[idx_j]
    return max(var, 1e-12)


def _portfolio_vol(cov: List[List[float]], weights: Sequence[float]) -> float:
    n = len(weights)
    var = sum(weights[i] * cov[i][j] * weights[j] for i in range(n) for j in range(n))
    return math.sqrt(max(0.0, var))


def compute_hrp_allocation(assets: Sequence[str], returns: Sequence[Sequence[float]]) -> HRPResult:
    """Execute full 3-stage HRP: Tree Clustering -> Quasi-Diagonalization -> Recursive Bisection."""
    n = len(assets)
    if n < 2 or len(returns) < 10:
        raise ValueError("Need at least 2 assets and 10 return periods")
    for row in returns:
        if len(row) != n:
            raise ValueError("Return row length must match number of assets")

    cov, corr = _cov_and_corr(returns)
    dist = [[correlation_distance(corr[i][j]) for j in range(n)] for i in range(n)]
    order = _single_linkage_order(dist)

    # Recursive bisection
    weights = {i: 1.0 for i in order}
    queue: List[List[int]] = [order]
    while queue:
        cluster = queue.pop(0)
        if len(cluster) <= 1:
            continue
        mid = len(cluster) // 2
        left, right = cluster[:mid], cluster[mid:]
        v_left = _cluster_variance(cov, left)
        v_right = _cluster_variance(cov, right)
        alpha = 1.0 - v_left / (v_left + v_right)
        for i in left:
            weights[i] *= alpha
        for j in right:
            weights[j] *= 1.0 - alpha
        queue.append(left)
        queue.append(right)

    hrp_vec = [weights[i] for i in range(n)]
    inv_vars = [1.0 / max(cov[i][i], 1e-12) for i in range(n)]
    ivp_sum = sum(inv_vars)
    ivp_vec = [v / ivp_sum for v in inv_vars]
    ew_vec = [1.0 / n] * n

    return HRPResult(
        assets=list(assets),
        ordered_assets=[assets[i] for i in order],
        hrp_weights={assets[i]: hrp_vec[i] for i in range(n)},
        ivp_weights={assets[i]: ivp_vec[i] for i in range(n)},
        ew_weights={assets[i]: ew_vec[i] for i in range(n)},
        hrp_vol=_portfolio_vol(cov, hrp_vec),
        ivp_vol=_portfolio_vol(cov, ivp_vec),
        ew_vol=_portfolio_vol(cov, ew_vec),
    )


def demo_multi_asset_returns(seed: int = 42, n_days: int = 300) -> Tuple[List[str], List[List[float]]]:
    """Synthetic 6-asset universe with 3 correlated clusters (US Tech/Equity, Bonds, Gold/Commodities)."""
    rng = random.Random(seed)
    assets = ["SPY", "QQQ", "IWM", "TLT", "IEF", "GLD"]
    rows: List[List[float]] = []
    for _ in range(n_days):
        f_eq = rng.gauss(0.0003, 0.011)
        f_rt = rng.gauss(0.0001, 0.006)
        f_gd = rng.gauss(0.0002, 0.009)
        rows.append([
            f_eq + rng.gauss(0.0, 0.003),
            1.25 * f_eq + rng.gauss(0.0, 0.004),
            1.15 * f_eq + rng.gauss(0.0, 0.005),
            -0.25 * f_eq + 1.3 * f_rt + rng.gauss(0.0, 0.002),
            -0.15 * f_eq + 0.7 * f_rt + rng.gauss(0.0, 0.0015),
            0.10 * f_rt + f_gd + rng.gauss(0.0, 0.003),
        ])
    return assets, rows
