# Part 5. Backtesting and risk management

## Reproduce the results

From the repository root, set up the project environment and run the backtest.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/06_run_backtest.py
python -m unittest discover -s tests -p 'test_part5_backtesting.py' -v
```

The analysis uses NumPy, pandas, SciPy, arch, Matplotlib and PyYAML. The equivalent direct command is `python outputs/part5/part5_backtest.py`. Pass `--output-dir /path/to/results` to either command to generate a comparison run with its own `tables/` and `figures/` directories.

The program verifies the frozen [Part 1 returns](../../data/processed/clean_returns.csv) against the [checksum manifest](../../data/metadata/part1_checksums.csv), reuses [Part 4's calibration and simulation](../part4/part4_analysis.py), and reads Part 4's [baseline risk](../part4/tables/part4_base_var_es.csv) and [volatility scenarios](../part4/tables/part4_volatility_scenarios.csv) for the limits. All inputs are available in the checkout. See [project settings](../../config/project.yaml) for the estimation window, horizons, path count, seed, confidence levels and risk budget.

### Numerical reproducibility

The supplied tables were reproduced with Python 3.12, arch 8.0.0, NumPy 1.26.1, pandas 2.1.4 and SciPy 1.12.0. That run matched all numeric fields, with eight signed zeros serialized as `0.0`. The repository's supported dependency ranges are newer. A second run with arch 8.0.0, NumPy 2.2.6, pandas 2.2.3 and SciPy 1.15.3 reproduced the exception flags, counts and limits. Its individual VaR forecasts differed by up to 1.19 percentage points of initial exposure. At the largest difference, fitting the same training values gave Student-t degrees of freedom of 39.55 and 40.23. Passing the reference fit into the newer simulation recovered the reference VaR. Use `--output-dir` to compare runtime versions against the checked-in tables.

## Backtest design

- The sample contains 1,983 aligned daily returns from 2019-01-03 through 2026-11-20. At each origin, use only the previous 500 trading days through the origin close. Refit a GARCH(1,1) model with standardized Student-t innovations to demeaned QQQ log returns and re-estimate the mean daily gap between three times QQQ's simple return and TQQQ's simple return.
- Simulate 10,000 paths from the fitted next-day conditional volatility. Seed each origin's local generator with the project seed of 42 and its row index. Convert QQQ log returns to simple returns, apply daily 3× leverage and the estimated drag, and compound daily gross returns with a zero NAV floor.
- Evaluate 1,483 one-day forecasts from 2020-12-28 through 2026-11-20 and 148 non-overlapping ten-day forecasts from the same start. The last complete ten-day block ends on 2026-11-17. The final three trading days enter the daily backtest.
- Compound realized TQQQ adjusted-price returns over each holding period. Loss equals `1 - terminal wealth` for a long position and `terminal wealth - 1` for a fixed-share short. Each value is in USD per initial USD of exposure. Compute nearest-rank 95% and 99% VaR and flag an exception when realized loss strictly exceeds VaR.
- Report Kupiec unconditional coverage, exact two-sided binomial coverage, Christoffersen independence and joint conditional coverage. The transition counts record consecutive exceptions and non-exceptions within each chronological series.

## Findings

| Trading-day horizon | Position | 99% VaR exceptions | Expected | Kupiec p-value |
| --- | --- | ---: | ---: | ---: |
| 1 | Long | 24 / 1,483 | 14.83 | 0.0281 |
| 1 | Short | 6 / 1,483 | 14.83 | 0.0088 |
| 10 | Long | 3 / 148 | 1.48 | 0.2703 |
| 10 | Short | 0 / 148 | 1.48 | 0.0846 |

The daily 99% VaR exception rate was above the nominal 1% for longs (1.62%) and below it for shorts (0.40%). The daily 95% long exception rate was 6.68% versus 5% (Kupiec p = 0.0048). At the individual 5% level, the estimable independence tests did not reject. The ten-day 99% series have only 1.48 expected exceptions per side, which limits statistical power. With zero ten-day short exceptions, independence and joint coverage statistics are undefined. These tests evaluate VaR exceptions.

## Risk budget and limits

Use the Part 4 GARCH-t snapshot as of 2026-11-20 for ten trading days at 99% confidence. For each side, divide a classroom loss budget of USD 1,000 by each loss estimate per initial USD of exposure. Take the smallest cap and round down to whole dollars. The stress scenario starts with annualized QQQ volatility of 45%.

| Position | VaR cap (USD) | Baseline sample ES cap (USD) | Stressed sample ES cap (USD) | Final cap (USD) |
| --- | ---: | ---: | ---: | ---: |
| Long | 2,007.67 | 1,730.76 | 1,712.75 | **1,712** |
| Fixed-share short | 1,103.62 | 832.61 | 785.27 | **785** |

Stress sample ES binds on both sides. The classroom policy calls for monitoring current exposure and budget usage and reducing exposure when a binding cap is reached. Account margin, stock borrow availability and fund-level collateral arrangements are separate considerations.

Under the untruncated Student-t log-return model, exponentiation gives a right tail with an infinite mean and **theoretical short-position ES diverges**. The reported short ES values are finite Monte Carlo sample tail averages. The baseline ten-day 99% sample ES is 120.10% for the short and 57.78% for the long. The resulting caps are sensitive to tail draws and the model specification. The model uses fixed shares and an estimated daily drag. It omits explicit borrow fees, margin calls, liquidation and market impact.

## Outputs

| File | Contents |
| --- | --- |
| [`tables/part5_forecasts.csv`](tables/part5_forecasts.csv) | Training window, out-of-sample window, horizon, side, confidence, loss, VaR and exception flag. |
| [`tables/part5_backtest_results.csv`](tables/part5_backtest_results.csv) | Exception counts and rates, likelihood-ratio statistics, p-values and transition counts by group. |
| [`tables/part5_limits.csv`](tables/part5_limits.csv) | As-of date, Part 4 VaR and sample ES inputs, USD budget and caps. |
| [`figures/part5_exceptions.png`](figures/part5_exceptions.png) | Realized losses and 99% VaR with exceptions marked on each panel. |

The reviewed CSVs have same-directory Stata counterparts for the repository's Stata workflow.
