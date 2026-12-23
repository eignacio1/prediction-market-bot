"""W172.7 (GG-1773 / GG-2030): a run with no game due reads no history; status.json is still written, coverage still recorded."""
import json
from datetime import datetime, timezone

import pandas as pd
import pytest

from prediction_market_bot.nba_engine import live as L, live_v2 as L2, live_v3 as L3

NOW = datetime(2026, 12, 22, 2, 0, tzinfo=timezone.utc)
ESPN = pd.DataFrame(columns=["date", "home_abbreviation", "away_abbreviation"])


def _boom(*a, **k):
    raise AssertionError("history loaded on a run with no game due")


@pytest.fixture
def no_history(monkeypatch):
    for mod, names in ((L, ("load_history", "calibrate", "abbr_id_map")), (L2, ("frozen_params", "window_history"))):
        for n in names:
            monkeypatch.setattr(mod, n, _boom)


@pytest.mark.parametrize("arm", [L, L2, L3])
def test_nothing_due_loads_no_history_and_still_writes_status(arm, no_history, tmp_path):
    out = tmp_path / "out"
    out.mkdir()
    (out / "status.json").write_text(json.dumps({"params_hash": "abc", "rho": 0.1, "hca": 2.0}))
    kw = dict(state_path=tmp_path / "none.json") if arm is L3 else {}
    st = arm.run("unused", ESPN, pd.DataFrame(), now=NOW, out_dir=out, archive_dir=tmp_path / "archive", **kw)
    on_disk = json.loads((out / "status.json").read_text())
    assert on_disk == st and st["as_of"] == NOW.isoformat() and st["rows_logged_this_run"] == 0
    if arm is not L3:   # v3's hash comes from the frozen artifact, so it is always exact
        assert st["params_hash"] == "abc" and st["params_carried"] is True


@pytest.mark.parametrize("module", ["nhl_shadow_eval", "run_pregame_shadow"])
def test_store_is_read_only_for_an_in_band_market(module):
    import importlib
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
    ev = importlib.import_module(module)

    built = []

    class Real:
        last_abstain = "why"

        def forecast(self, ticker, as_of):
            built.append(ticker)
            return None

    lazy = ev.LazyForecaster(lambda: (built.append("build"), Real())[1])
    assert built == []
    lazy.forecast("A", NOW)
    lazy.forecast("B", NOW)
    assert built == ["build", "A", "B"]
    if module == "nhl_shadow_eval":   # only the NHL forecaster reports why it abstained
        assert lazy.last_abstain == "why"


def test_every_waiting_flock_line_logs_when_it_gives_up():
    """GG-1774: `flock -w` exits 1 with no output on timeout, so each such cron line must write its own SKIP_LOCKED line."""
    from pathlib import Path
    deploy = Path(__file__).resolve().parents[1] / "deploy"
    lines = [l for f in sorted(deploy.glob("cron*")) for l in f.read_text().splitlines()
             if "flock -w" in l and not l.lstrip().startswith("#")]
    assert lines
    for l in lines:
        assert '"event":"SKIP_LOCKED"' in l and "t3_skips.jsonl" in l, l[:120]
