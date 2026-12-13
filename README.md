# RMSC 5003 Topic 10 Leveraged ETF Risk

This course repository studies how a daily leveraged ETF converts underlying returns into multi-day performance and tail risk. The initial product set is QQQ, TQQQ, and SQQQ. Product facts, sample dates, and empirical conclusions must be verified before presentation or submission.

## Research questions

1. How do daily leverage and rebalancing create path-dependent multi-day returns?
2. How well do GBM and GARCH-t models represent the underlying return process?
3. What are the long and short VaR and ES of the selected leveraged ETF?
4. How do risk and performance change across volatility regimes and relative to a 1x benchmark?
5. Do out-of-sample VaR forecasts pass coverage and independence tests?

## Repository workflow

```text
raw data -> processed returns -> fitted model -> simulated paths
         -> VaR/ES and scenarios -> backtesting -> figures/tables
```

Read `AGENTS.md`, `CONTRIBUTING.md`, and `docs/data_dictionary.md` before changing code. Never push directly to `main`; work on a feature branch and open a pull request.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Tests

The repository includes tests for the financial conventions, data snapshot,
analysis pipelines, and risk backtesting. See
[tests/README.md](tests/README.md) for the detailed data period, sources,
transformations, quality checks, change record, and test coverage.

```bash
python -m unittest discover -s tests -v
python -m unittest discover -s outputs/part4 -p 'test_*.py' -v
```

Part 4 has six focused risk tests in its own folder. Five Part 5 backtesting
tests are included in the root test command.

## Part-specific reproduction

```bash
python scripts/01_download_part1_data.py --clean-existing-raw
python outputs/part1/analyze_part1.py
python outputs/part1/replicate_part1.py
python outputs/part2/analyze_part2.py
python outputs/part2/part2_research.py --output-dir outputs/part2
python -m nbconvert --to notebook --execute --output-dir tmp/part3 outputs/part3/part3.ipynb
python outputs/part4/part4_risk_results.py
python scripts/06_run_backtest.py
python scripts/export_part1_stata.py
```

Part-specific guides document inputs, generated outputs, and limitations:
[`Part 1`](outputs/part1/README.md), [`Part 2`](outputs/part2/README.md),
[`Part 3`](outputs/part3/README.md), [`Part 4`](outputs/part4/README.md), and
[`Part 5`](outputs/part5/README.md). The Part 3 notebook saves regenerated
tables and figures under `outputs/part3/`; the `tmp/part3/` path is only the
executed notebook copy. The Stata export command refreshes all tracked CSV/DTA
pairs and verifies each round trip.

## Reviewed data status

The reviewed TQQQ, SQQQ, QQQ and Nasdaq-100 source extracts are available in
both CSV and Stata formats. The lower-case canonical analysis file is
`data/processed/clean_returns.csv`. The `part1_clean_*` compatibility files
retain the established wide-column format used by the Part 1 TQQQ mechanism
check.

```bash
python scripts/01_download_part1_data.py
python outputs/part1/replicate_part1.py
python outputs/part1/analyze_part1.py
```

The older `python scripts/02_part1_replication.py` command remains available
as a compatibility wrapper.

To rerun only the cleaning step from the frozen raw CSV files, or to use the
equivalent Stata workflow, run:

```bash
python scripts/01_download_part1_data.py --clean-existing-raw
```

```stata
do "stata/run_part1_pipeline.do" "`c(pwd)'"
```

Start with [`docs/data_guide.md`](docs/data_guide.md) for the complete source,
date-range, file-selection, variable, formula, cleaning, quality-control and
usage guide. See `docs/part1_data_notes.md` for the shorter methodological
narrative and `docs/part1_deliverables.md` for the five-slide product, data and daily-compounding plan.

## Run the Part 1 analysis

After setup, run this single command from the repository root:

```bash
python outputs/part1/analyze_part1.py
```

The full Python source is stored alongside its results in
[`outputs/part1/analyze_part1.py`](outputs/part1/analyze_part1.py). The
original `python scripts/analyze_part1.py` command remains a compatibility
entry point. Both commands run the same analysis code.

This runnable script reads the frozen canonical CSV and generates:

- [Descriptive statistics](outputs/part1/tables/table_part1_descriptive_statistics.csv)
  for TQQQ, QQQ, NDX and SQQQ: count, daily mean, sample SD, minimum and
  maximum, with returns expressed in percent.
- [Daily OLS results](outputs/part1/tables/table_part1_daily_leverage_check.csv)
  for `TQQQ = intercept + slope * NDX + residual`: coefficients, R-squared,
  correlation and fixed-target gap summaries, with explicit units.
- [Daily-leverage scatter](outputs/part1/figures/fig_part1_daily_leverage_check.png)
  with the observations, the ideal daily `y = 3x` target, fitted OLS line
  and retained review-date labels (300-dpi PNG).

Both CSV tables have same-folder DTA copies, verified immediately after
export. Both tables and the plot use the same configured sample. No live
download occurs and input data are unchanged. Settings come from
`config/project.yaml`: `data.processed_file` and the Part 1 dates, leverage
and output root. An optional `--output-dir /path/to/results` sends a trial
run to another location.

中文：安装依赖后，一条命令即可重建三类分析产出；脚本不需要手动复制粘贴代码。
均值和标准差是日度口径，回归系数用小数收益计算。散点图是市场收益的描述性检查，
不能直接当成官方 NAV 跟踪检验或样本外回测。

## Run the Part 2 analysis

Run `python outputs/part2/analyze_part2.py` after installing the requirements.
The analysis uses the same frozen CSV and writes historical paths, attribution
and comparisons, the report section and the four-slide script. See the
[Part 2 guide](outputs/part2/README.md) for table definitions and verification.

## Project status

The repository contains reproducible data and analysis for all five project
parts. Part 3 is implemented as an executable Jupyter notebook; Parts 4 and 5
use maintained Python entry points. These are research and course-project
results, not investment advice or proof that any model is adequate in every
market regime.

## Team ownership

Generated results are grouped by presentation part under `outputs/part1/`
through `outputs/part5/`. Existing Part 1 figures and CSV/DTA tables are in
`outputs/part1/figures/` and `outputs/part1/tables/`. Part 2 historical
results live under `outputs/part2/`. See [output layout](outputs/README.md) for the convention.
Shared raw/processed data and audit metadata remain under `data/`.

| Workstream | Main responsibility | Primary locations |
|---|---|---|
| A | Product research, integration, slides and report | `docs/product_profile.md`, `slides/`, `report/` |
| B | Data, return definitions and daily-reset wealth mechanics | `data/`, `scripts/01_download_part1_data.py`, `outputs/part1/` |
| C | GBM/GARCH-t estimation and simulation | `outputs/part3/part3.ipynb`, `src/leveraged_etf_risk/` |
| D | VaR/ES, scenarios and 1x benchmark | `outputs/part4/`, `src/leveraged_etf_risk/risk.py` |
| E | Backtesting, coverage tests and limits | `outputs/part5/part5_backtest.py`, `tests/test_part5_backtesting.py` |

Ownership means primary review responsibility, not exclusive permission to edit a file.


## Run the Part 5 analysis

python scripts/06_run_backtest.py

See [Part 5 README](outputs/part5/README.md)
for methodology, results, risk limits,
and numerical reproducibility.
