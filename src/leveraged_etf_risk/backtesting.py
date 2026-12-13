"""Coverage tests for chronological VaR exception indicators."""

import numpy as np
from scipy.special import xlogy
from scipy.stats import binomtest, chi2


def _log_likelihood(events, total, probability=None):
    """Return the Bernoulli log likelihood, using the sample rate by default."""
    if total == 0:
        return 0.0
    if probability is None:
        probability = events / total
    return xlogy(events, probability) + xlogy(total - events, 1 - probability)


def coverage(hits, nominal):
    """Return coverage statistics for ordered Boolean hits and a nominal hit probability."""
    raw_hits = np.asarray(hits)
    if raw_hits.ndim != 1 or raw_hits.size == 0:
        raise ValueError("hits must be a non-empty one-dimensional sequence")
    if not np.isin(raw_hits, [0, 1, False, True]).all():
        raise ValueError("hits must contain only binary exception indicators")
    if not np.isscalar(nominal) or not np.isfinite(nominal) or not 0 < nominal < 1:
        raise ValueError("nominal exception probability must be between zero and one")
    hits = raw_hits.astype(int)
    n, k = len(hits), int(hits.sum())
    uc = 2 * (_log_likelihood(k, n) - _log_likelihood(k, n, nominal))
    n00, n01, n10, n11 = np.bincount(2 * hits[:-1] + hits[1:], minlength=4)
    ind = 2 * (
        _log_likelihood(n01, n00 + n01)
        + _log_likelihood(n11, n10 + n11)
        - _log_likelihood(n01 + n11, n - 1)
    )
    identifiable = bool((n00 + n01) and (n10 + n11))
    return {
        "n": n, "exceptions": k, "rate": k / n, "nominal": nominal,
        "expected": n * nominal, "lr_uc": uc, "p_uc": chi2.sf(uc, 1),
        "p_exact": binomtest(k, n, nominal).pvalue,
        "lr_ind": ind if identifiable else np.nan,
        "p_ind": chi2.sf(ind, 1) if identifiable else np.nan,
        "p_cc": chi2.sf(uc + ind, 2) if identifiable else np.nan,
        "n00": n00, "n01": n01, "n10": n10, "n11": n11,
    }
