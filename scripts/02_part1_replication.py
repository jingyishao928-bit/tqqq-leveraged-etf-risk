"""Compatibility entry point for the Part 1 replication analysis.

The maintained source now lives with the Part 1 outputs at
``outputs/part1/replicate_part1.py``. Keep this path for existing commands.
"""

from pathlib import Path
import runpy


SOURCE = Path(__file__).resolve().parents[1] / "outputs" / "part1" / "replicate_part1.py"

if __name__ == "__main__":
    runpy.run_path(str(SOURCE), run_name="__main__")
