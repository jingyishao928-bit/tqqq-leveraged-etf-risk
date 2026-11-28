# Part 1 Reproduction Guide

This folder contains the maintained Python analysis sources and the reviewed
figures and tables for Part 1. The scripts read frozen, cleaned inputs from
`data/processed/`; the input data are deliberately kept outside `outputs/` so
the repository has one source of truth.

## Run from the repository root

Install the dependencies listed in the root `requirements.txt`, then run:

```bash
python outputs/part1/analyze_part1.py
python outputs/part1/replicate_part1.py
```

The first command reads `data/processed/clean_returns.csv` and generates the
descriptive statistics, the daily OLS leverage check, and the daily scatter.
The second command reads `data/processed/part1_clean_prices.csv` and
`data/processed/part1_clean_returns.csv` and generates the cumulative wealth
path diagnostic.

Neither command downloads data or modifies the processed inputs. The legacy
command `python scripts/02_part1_replication.py` delegates to
`replicate_part1.py` and remains available for compatibility.

## Generated files

Figures are written to `figures/` and tables to `tables/`:

- `fig_part1_daily_leverage_check.png`: TQQQ daily adjusted-price returns
  against NDX daily simple returns, with the 3x reference and OLS line.
- `fig_part1_replication.png`: actual TQQQ adjusted-price wealth versus an
  idealized daily 3x NDX wealth path, including the relative gap panel.
- `table_part1_descriptive_statistics.csv` and `.dta`: daily return summary.
- `table_part1_daily_leverage_check.csv` and `.dta`: OLS and leverage metrics.
- `part1_replication_path.csv` and `.dta`: date-level wealth paths and gap.
- `table_part1_replication.csv` and `.dta`: replication summary metrics.

The reviewed main sample contains common prices from 2019-01-02 through
2026-11-20 and 1,983 daily returns from 2019-01-03 through 2026-11-20.
ETF series use Yahoo Finance `Adj Close`; NDX uses `Close`. The resulting
comparisons are market-price diagnostics, not official NAV tracking tests.

## Verification

Run the repository tests from the root:

```bash
python -m unittest discover -s tests -v
```

The tests check date and price quality, return calculations, retained review
observations, output labels and values, CSV/DTA consistency, and preservation
of the frozen input files.
