"""W135.4: the NBA shadow runners must not import pandas/sklearn/etc. (box has 961 MB).

Package __init__ files export their heavy clients lazily (PEP 562) so the public names
still resolve; the NBA runner import graph stays free of the heavy libraries.
"""
import os
import subprocess
import sys
from pathlib import Path

import pytest

HEAVY = ("pandas", "sklearn", "scipy", "pyarrow", "nba_api")


def _heavy_after(stmt: str) -> list[str]:
    code = (
        "import sys\n" + stmt + "\n"
        f"print(','.join(m for m in {HEAVY!r} if m in sys.modules))"
    )
    env = dict(os.environ, PYTHONPATH=str(Path(__file__).resolve().parents[1] / "src"))
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True, env=env)
    return [m for m in out.stdout.strip().split(",") if m]


@pytest.mark.parametrize("stmt", [
    "import prediction_market_bot.c1_signal_ingestion",
    "import prediction_market_bot.archive_intake",
    "import prediction_market_bot.pregame_shadow.nba_model",
    "import prediction_market_bot.pregame_shadow.nfl_model",
    "import prediction_market_bot.decision_trees.filters.nba_depth",
])
def test_import_is_light(stmt):
    assert _heavy_after(stmt) == []


def test_c1_lazy_names_resolve():
    import prediction_market_bot.c1_signal_ingestion as c1
    for name in c1.__all__:
        assert getattr(c1, name) is not None
    with pytest.raises(AttributeError):
        c1.does_not_exist


def test_archive_intake_lazy_names_resolve():
    import prediction_market_bot.archive_intake as ai
    from prediction_market_bot.archive_intake.archive import Archive, ArchiveError
    assert ai.Archive is Archive and ai.ArchiveError is ArchiveError
    assert callable(ai.ensure_clone)
    with pytest.raises(AttributeError):
        ai.does_not_exist
