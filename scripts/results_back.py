#!/usr/bin/env python3
"""W183.4: the daily settle-split-lessons job. The work is in 12_EXPLORATORY/results_back_183/lessons_from_results.py."""
import runpy
from pathlib import Path

runpy.run_path(str(Path(__file__).resolve().parents[1] / "12_EXPLORATORY" / "results_back_183" / "lessons_from_results.py"), run_name="__main__")
