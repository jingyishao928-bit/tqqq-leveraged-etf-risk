# Part 5 | Backtesting and Position Limits

Part 5 evaluates daily and non-overlapping ten-day TQQQ VaR forecasts using
rolling GARCH-t estimates. Each forecast uses only returns observed before its
forecast origin. It reports exception frequency, Kupiec unconditional
coverage, Christoffersen independence, and combined conditional coverage
statistics. It also translates the Part 4 ten-day VaR, ES, and high-volatility
ES into example position caps under a stated USD 1,000 loss budget.

## Reproduce

Run from the repository root after installing `requirements.txt`:

```bash
python outputs/part5/part5_backtest.py . outputs/part5
python scripts/export_part1_stata.py
python -m unittest discover -s tests -p 'test_part5_backtest.py' -v
```

The script reads the canonical returns, project configuration, Part 3
calibration inputs, and Part 4 risk tables. It generates forecast and summary
CSV files, a position-cap CSV, and an exceptions plot; the Stata export step
refreshes their DTA mirrors. The forecasting run is computationally intensive
because it refits GARCH for each daily origin. The CSV/DTA files in this
folder are the reviewed snapshot.

## Read the results carefully

Ten-day forecasts are spaced by ten trading days to avoid overlapping test
returns, so they have far fewer observations than the daily backtest. A
non-rejection is not proof of forecast accuracy. The example position caps
depend on the USD 1,000 budget and Part 4 risk estimates; they exclude short
borrow fees, margin calls, and forced liquidation. VaR backtests evaluate VaR
exceptions; they do not validate ES forecasts.
