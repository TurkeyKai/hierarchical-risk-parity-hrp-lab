"""Unit tests for hrp_lab."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from hrp_lab import compute_hrp_allocation, correlation_distance, demo_multi_asset_returns, generate_html_report


class TestHRPLab(unittest.TestCase):
    def test_correlation_distance_metric_properties(self) -> None:
        self.assertAlmostEqual(correlation_distance(1.0), 0.0, places=10)
        self.assertAlmostEqual(correlation_distance(-1.0), 1.0, places=10)
        self.assertAlmostEqual(correlation_distance(0.0), 0.5 ** 0.5, places=10)

    def test_hrp_weights_sum_to_one_and_positive(self) -> None:
        assets, returns = demo_multi_asset_returns(seed=42, n_days=300)
        res = compute_hrp_allocation(assets, returns)
        self.assertAlmostEqual(sum(res.hrp_weights.values()), 1.0, places=8)
        self.assertTrue(all(w > 0.0 for w in res.hrp_weights.values()))
        self.assertEqual(set(res.ordered_assets), set(assets))

    def test_hrp_achieves_lower_volatility_than_equal_weight(self) -> None:
        assets, returns = demo_multi_asset_returns(seed=42, n_days=300)
        res = compute_hrp_allocation(assets, returns)
        self.assertLess(res.hrp_vol, res.ew_vol)

    def test_hrp_groups_correlated_equities_together(self) -> None:
        assets, returns = demo_multi_asset_returns(seed=42, n_days=350)
        res = compute_hrp_allocation(assets, returns)
        eq_pos = sorted(res.ordered_assets.index(t) for t in ("SPY", "QQQ", "IWM"))
        # SPY, QQQ, IWM should form a contiguous cluster block
        self.assertEqual(eq_pos[-1] - eq_pos[0], 2)

    def test_invalid_inputs_raise_value_error(self) -> None:
        with self.assertRaises(ValueError):
            compute_hrp_allocation(["SPY"], [[0.01]] * 20)
        with self.assertRaises(ValueError):
            compute_hrp_allocation(["SPY", "TLT"], [[0.01, 0.0]] * 3)

    def test_warm_svg_html_report_generation(self) -> None:
        assets, returns = demo_multi_asset_returns(seed=7, n_days=200)
        res = compute_hrp_allocation(assets, returns)
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "hrp.html"
            doc = generate_html_report(res, output_path=out)
            self.assertTrue(out.exists())
            self.assertIn("<svg", doc)
            self.assertIn("Hierarchical Risk Parity", doc)


if __name__ == "__main__":
    unittest.main()
