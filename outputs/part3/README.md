# Part 3 | Models and Simulation

Part 3 fits GBM and GARCH(1,1)-t models to QQQ daily log returns, checks model
diagnostics, and simulates 10,000 twenty-one-trading-day paths using seed 42.
The daily leverage engine converts simulated log returns to simple returns
before applying the 3x rule. Its sample-average TQQQ-versus-3x-QQQ return gap
is an in-sample composite adjustment; it is not a causal estimate of fees or
financing costs.

## Reproduce

Run from the repository root after installing `requirements.txt`:

```bash
python -m nbconvert --to notebook --execute \
  --output-dir tmp/part3 outputs/part3/part3.ipynb
python scripts/export_part1_stata.py
```

The notebook writes its figures and CSV tables under `outputs/part3/` and
stores an executed notebook copy under ignored `tmp/part3/`. The Stata export
step updates the same-folder `.dta` mirrors of all tracked CSV tables and
checks every export by reading it back. The notebook uses frozen repository
data and does not download market observations.

## Outputs

- `figures/`: QQQ distribution and volatility, GARCH diagnostics, historical
  engine comparison, and simulated leveraged paths.
- `tables/`: fitted parameters, residual diagnostics, model fit, scenarios,
  21-day summary, and daily simulated log-return paths for each method.
- `part3.ipynb`: complete analysis narrative, formulas, code, and current
  execution results.

The notebook is the maintained Part 3 analysis source. Its tables are
inputs to the Part 4 risk analysis. Re-running the notebook replaces the
reviewed figures and CSV tables, so verify updated outputs and report numbers
before committing refreshed results.
