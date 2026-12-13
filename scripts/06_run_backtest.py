"""Run the Part 5 backtest stored alongside its reviewed results."""

from pathlib import Path
import runpy


if __name__ == "__main__":
    script = Path(__file__).resolve().parents[1] / "outputs/part5/part5_backtest.py"
    runpy.run_path(str(script), run_name="__main__")
