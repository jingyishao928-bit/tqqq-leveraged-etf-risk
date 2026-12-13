"""Check causal forecast windows, loss signs, and sparse coverage statistics."""

from dataclasses import replace
from pathlib import Path
import sys
import unittest

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / path) for path in ("src", "outputs/part4", "outputs/part5")]

from leveraged_etf_risk.backtesting import coverage
from part4_analysis import Settings, read_returns
from part5_backtest import rolling_forecasts


class Part5BacktestingTests(unittest.TestCase):
    def test_rolling_forecasts_use_only_prior_returns_and_complete_blocks(self):
        settings = replace(Settings.from_repo(ROOT), paths=100, confidence=(0.99,))
        window, block = 500, 3
        frame = read_returns(settings).iloc[:window + 2 * block + 1]
        forecasts = rolling_forecasts(frame, settings, window, 1, block)
        self.assertTrue((forecasts.origin < forecasts.start).all())
        daily = forecasts.query("horizon == 1 and side == 'Long'")
        np.testing.assert_array_equal(daily.train_start, frame.index[:7])
        np.testing.assert_array_equal(daily.origin, frame.index[499:506])
        blocks = forecasts.query("horizon == @block and side == 'Long'")
        np.testing.assert_array_equal(blocks.start, frame.index[[500, 503]])
        np.testing.assert_array_equal(blocks.end, frame.index[[502, 505]])

        revised = frame.copy()
        revised.loc[frame.index[window], "tqqq_simple_return"] = 0.10
        revised.loc[frame.index[window], "qqq_simple_return"] = 0.04
        revised.loc[frame.index[window], "qqq_log_return"] = np.log1p(0.04)
        updated = rolling_forecasts(revised, settings, window, 1, block)
        first = forecasts.start == frame.index[window]
        pd.testing.assert_series_equal(forecasts.loc[first, "var"], updated.loc[first, "var"])
        self.assertFalse(forecasts.loc[first, "loss"].equals(updated.loc[first, "loss"]))
        np.testing.assert_allclose(updated.loc[first & updated.horizon.eq(1), "loss"], [-.1, .1])
        self.assertTrue(updated.exception.eq(updated.loss > updated["var"]).all())
        pd.testing.assert_frame_equal(forecasts, rolling_forecasts(frame, settings, window, 1, block))

    def test_coverage_handles_zero_transitions_from_an_exception(self):
        result = coverage([False] * 148, 0.01)
        self.assertEqual(result["exceptions"], 0)
        self.assertEqual(result["n00"], 147)
        self.assertAlmostEqual(result["expected"], 1.48)
        self.assertTrue(np.isfinite(result["p_uc"]))
        self.assertTrue(np.isfinite(result["p_exact"]))
        self.assertTrue(np.isnan(result["p_ind"]))
        self.assertTrue(np.isnan(result["p_cc"]))

    def test_coverage_counts_ordered_transitions(self):
        result = coverage([False, True, True, False, False], 0.05)
        self.assertEqual(result["exceptions"], 2)
        self.assertEqual([result[key] for key in ("n00", "n01", "n10", "n11")], [1, 1, 1, 1])
        self.assertTrue(np.isfinite(result["p_cc"]))

    def test_coverage_rejects_empty_or_multidimensional_hits(self):
        for hits in ([], [[False, True]]):
            with self.subTest(hits=hits), self.assertRaises(ValueError):
                coverage(hits, 0.05)

    def test_coverage_rejects_nonbinary_hits_and_invalid_nominal_rates(self):
        cases = (([0, 2], 0.05), ([0, 1], 0.0), ([0, 1], 1.0), ([0, 1], np.nan))
        for hits, nominal in cases:
            with self.subTest(hits=hits, nominal=nominal), self.assertRaises(ValueError):
                coverage(hits, nominal)


if __name__ == "__main__":
    unittest.main()
