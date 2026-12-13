"""Run the rolling TQQQ VaR backtest and calculate Part 5 notional limits."""

import argparse
from dataclasses import replace
from pathlib import Path
import sys

import matplotlib
import numpy as np
import pandas as pd
import yaml


REPO_ROOT = Path(__file__).resolve().parents[2]
SIDES = ("Long", "Short")
FORECAST_COLUMNS = [
    "train_start", "origin", "start", "end", "horizon", "side", "confidence",
    "loss", "var", "exception",
]


def rolling_forecasts(frame, settings, window, primary, block):
    """Return VaR and realized losses per initial dollar from prior-window fits."""
    from part4_analysis import calibrate, daily_reset, garch_paths, position_loss, student_shocks
    from leveraged_etf_risk.risk import value_at_risk

    if primary != 1 or not 0 < window <= len(frame) - block or block <= primary:
        raise ValueError("Use a positive window, a daily horizon and at least one complete block.")

    simulations = {
        horizon: replace(settings, horizons=(horizon,)) for horizon in (primary, block)
    }
    actual = frame.tqqq_simple_return.to_numpy()
    rows = []
    for i in range(window, len(frame)):
        train = frame.iloc[i - window:i]
        fit = calibrate(train, settings)
        rng = np.random.default_rng(np.random.SeedSequence([settings.seed, i]))
        use_block = (i - window) % block == 0 and i + block <= len(frame)
        horizons = (primary, block) if use_block else (primary,)
        shocks = student_shocks(rng, simulations[horizons[-1]], fit.nu)
        paths = garch_paths(shocks, fit.forecast_vol_pct, fit)
        wealth = daily_reset(paths, settings.bull_beta, fit.tqqq_drag, settings.nav_floor)

        for horizon in horizons:
            realized_wealth = np.prod(1 + actual[i:i + horizon])
            for side in SIDES:
                loss = position_loss(realized_wealth, side)
                simulated = position_loss(wealth[:, horizon - 1], side)
                for confidence in settings.confidence:
                    var = value_at_risk(simulated, confidence)
                    rows.append((
                        train.index[0], train.index[-1], frame.index[i],
                        frame.index[i + horizon - 1], horizon, side, confidence,
                        loss, var, loss > var,
                    ))
    return pd.DataFrame(rows, columns=FORECAST_COLUMNS)


def notional_limits(source, as_of, horizon, confidence, stress_case, budget_usd):
    """Convert published Part 4 losses per dollar to whole-dollar notional limits."""
    from part4_analysis import MAIN_MODEL

    date = as_of.date().isoformat()
    filters = (
        "asset == 'TQQQ' and horizon_days == @horizon and confidence == @confidence "
        "and as_of == @date"
    )
    base = pd.read_csv(source / "part4_base_var_es.csv").query(
        filters + " and case == @MAIN_MODEL and initial_notional_usd == 1"
    )
    stress = pd.read_csv(source / "part4_volatility_scenarios.csv").query(
        filters + " and case == @stress_case and model == @MAIN_MODEL and initial_notional_usd == 1"
    )
    for table in (base, stress):
        if sorted(table.position) != sorted(SIDES):
            raise ValueError("Expected one matching Part 4 risk row per side in each table.")
    limits = base.set_index("position")[["as_of", "var_loss", "es_loss"]].join(
        stress.set_index("position").es_loss.rename("stress_es_loss")
    )
    losses = limits[["var_loss", "es_loss", "stress_es_loss"]].to_numpy()
    if not np.isfinite(losses).all() or (losses <= 0).any():
        raise ValueError("Part 4 VaR and sample ES must be finite positive losses for limit sizing.")
    if not np.isfinite(budget_usd) or budget_usd <= 0:
        raise ValueError("The limit budget must be finite and positive.")
    limits["budget_usd"] = budget_usd
    cap_columns = []
    for measure in ("var", "es", "stress_es"):
        cap_column = f"{measure}_cap_usd"
        limits[cap_column] = budget_usd / limits[f"{measure}_loss"]
        cap_columns.append(cap_column)
    limits["combined_cap_usd"] = np.floor(limits[cap_columns].min(axis=1))
    return limits


def plot_exceptions(forecasts, horizons, confidence, destination):
    """Write a four-panel PNG of losses, VaR and exceptions by horizon and side."""
    matplotlib.use("Agg")
    from matplotlib import pyplot as plt

    fig, axes = plt.subplots(2, 2, figsize=(13, 5.6), sharex=True, layout="constrained")
    for horizon, row in zip(horizons, axes, strict=True):
        for side, ax in zip(SIDES, row, strict=True):
            group = forecasts.query(
                "horizon == @horizon and side == @side and confidence == @confidence"
            )
            hits = group[group.exception]
            ax.plot(group.end, 100 * group.loss, color="#9aabba", linewidth=.6,
                    label="Realized loss")
            ax.plot(group.end, 100 * group["var"], color="#127773", linewidth=1.1,
                    label=f"{confidence:.0%} VaR")
            ax.scatter(hits.end, 100 * hits.loss, color="#c94832", s=19, zorder=3,
                       label="Exception")
            ax.set_title(f"{horizon}D {side}   ·   {len(hits)}/{len(group)} exceptions",
                         loc="left", fontsize=11)
            ax.set_ylabel("Loss (%)")
            ax.grid(alpha=.2)
    axes[0, 0].legend(loc="lower left", ncols=3, fontsize=8)
    fig.savefig(destination, dpi=180)
    plt.close(fig)


def main(root, destination=None):
    """Read the repository's frozen inputs and write the Part 5 CSVs and PNG."""
    sys.path[:0] = [str(root / "src"), str(root / "outputs/part4")]
    from part4_analysis import Settings, read_returns, verify_frozen_input
    from leveraged_etf_risk.backtesting import coverage

    settings = Settings.from_repo(root)
    config = yaml.safe_load((root / "config/project.yaml").read_text(encoding="utf-8"))["backtest"]
    destination = destination or root / config["output_dir"]
    primary, block = config["horizon_days"], config["block_horizon_days"]
    confidence = config["limit_confidence"]
    if confidence not in settings.confidence:
        raise ValueError("The limit confidence must be one of the backtested confidence levels.")

    print("SHA256", verify_frozen_input(settings, root), flush=True)
    frame = read_returns(settings)
    limits = notional_limits(
        root / "outputs/part4/tables", settings.end, block, confidence,
        config["limit_stress_case"], config["limit_budget_usd"],
    )
    forecasts = rolling_forecasts(frame, settings, config["estimation_window"], primary, block)
    summary = pd.DataFrame([
        dict(horizon=horizon, side=side, confidence=level,
             **coverage(group.exception, round(1 - level, 10)))
        for (horizon, side, level), group in forecasts.groupby(["horizon", "side", "confidence"])
    ])

    tables = destination / "tables"
    figures = destination / "figures"
    tables.mkdir(parents=True, exist_ok=True)
    figures.mkdir(parents=True, exist_ok=True)
    forecasts.to_csv(tables / "part5_forecasts.csv", index=False)
    summary.to_csv(tables / "part5_backtest_results.csv", index=False)
    limits.to_csv(tables / "part5_limits.csv")
    plot_exceptions(forecasts, (primary, block), confidence, figures / "part5_exceptions.png")
    print(summary.round(5).to_string(index=False))
    print(limits.to_string())
    print(forecasts.groupby("horizon")[["origin", "start", "end"]].agg(["min", "max"]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repository", nargs="?", type=Path, default=REPO_ROOT)
    parser.add_argument("output", nargs="?", type=Path, help="legacy positional output directory")
    parser.add_argument("--output-dir", type=Path, help="override the configured output directory")
    args = parser.parse_args()
    if args.output and args.output_dir:
        parser.error("Pass only one output directory.")
    main(args.repository.resolve(), args.output_dir or args.output)
