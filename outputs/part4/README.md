# Part 4 | VaR, ES, and Risk Scenarios

Part 4 values long and fixed-share short positions from the Part 3 simulated
QQQ paths, applies the daily TQQQ reset rule, and reports positive-loss VaR
and sample ES. It compares holding periods and models, evaluates volatility
scenarios and historical regimes, and contrasts a TQQQ short with an ideal
daily inverse position and historical SQQQ.

## Reproduce

From the repository root, with `requirements.txt` installed:

```bash
python outputs/part4/part4_risk_results.py
python -m unittest discover -s outputs/part4 -p 'test_*.py' -v
```

The analysis reads the frozen canonical return data, project configuration,
and Part 3 tables. It writes nine CSV/DTA table pairs, four figures, and
`part4_summary.md`. Use `--output-dir PATH` to generate a trial run elsewhere.
The Part 4 tests cover path signs, strict reverse-stress thresholds, historical
window construction, shared-shock reproducibility, and agreement with Part 3
published simulations.

## Interpretation limits

VaR and ES are simulated sample estimates conditional on the chosen model,
sample, horizon and cost assumptions. The GARCH-t ES is finite-simulation
sample tail risk, not a proof of finite theoretical ES for the unbounded
Student-t model. Short results exclude borrow fees and margin-driven
liquidation. Read `part4_summary.md` for units, seed, tail counts, and the
quantile audit before quoting results.
