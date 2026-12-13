import unittest

import numpy as np

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "outputs" / "part5"))
from part5_backtest import coverage, log_likelihood


class BacktestCoverageTests(unittest.TestCase):
    def test_bernoulli_log_likelihood_handles_zero_count_boundaries(self):
        self.assertEqual(log_likelihood(0, 5, 0.01), 5 * np.log(0.99))
        self.assertEqual(log_likelihood(5, 5, 1.0), 0.0)

    def test_coverage_reports_exception_and_transition_counts(self):
        result = coverage([0, 0, 1, 0, 1, 1], 0.05)
        self.assertEqual((result["n"], result["exceptions"]), (6, 3))
        self.assertEqual((result["n00"], result["n01"], result["n10"], result["n11"]),
                         (1, 2, 1, 1))
        self.assertAlmostEqual(result["rate"], 0.5)
        self.assertTrue(0 <= result["p_exact"] <= 1)

    def test_one_observation_has_no_identifiable_independence_test(self):
        result = coverage([False], 0.01)
        self.assertFalse(np.isfinite(result["lr_ind"]))
        self.assertFalse(np.isfinite(result["p_ind"]))
        self.assertFalse(np.isfinite(result["p_cc"]))

    def test_empty_or_multidimensional_hits_are_rejected(self):
        for hits in ([], [[0, 1]]):
            with self.subTest(hits=hits), self.assertRaises(ValueError):
                coverage(hits, 0.05)

    def test_nonbinary_hits_and_invalid_nominal_rate_are_rejected(self):
        for hits, nominal in (([0, 2], 0.05), ([0, 1], 0.0), ([0, 1], 1.0)):
            with self.subTest(hits=hits, nominal=nominal), self.assertRaises(ValueError):
                coverage(hits, nominal)


if __name__ == "__main__":
    unittest.main()
