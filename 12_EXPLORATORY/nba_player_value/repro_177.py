"""Step 2: run 177.1's ``reproduce.py`` unchanged, writing its cache and json here instead of over its committed result.

Usage: PYTHONPATH=src python3 repro_177.py <NBA_EVENTS root holding raw/>
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "nba_who_plays"))
import reproduce as R  # noqa: E402

(HERE / "_cache").mkdir(exist_ok=True)
R.HERE = HERE / "_cache"
R.main(Path(sys.argv[1]).resolve(), HERE / "_cache")
