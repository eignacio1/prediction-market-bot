"""W133.3: NFL point-in-time PAM archetypes: fit cutoff, point-in-time window, shipped records, flagged log field."""
import datetime as dt
import json
from pathlib import Path

import pandas as pd
import pytest

from prediction_market_bot.pam import nfl_pit_archetype as A
from prediction_market_bot.pam.store import PamStore, pam_as_of
from prediction_market_bot.pregame_shadow import passyds_model as PM

ROOT = Path(__file__).resolve().parents[1] / "qualitative_data" / "pam_pit"


def _prof(pos):
    f = {k: [0.0, 1.0] for k in A.FEATURES[pos]}
    f["volume"] = [400.0, 500.0]
    return pd.DataFrame(f, index=["a", "b"])


def test_fit_refuses_rows_after_cutoff():
    with pytest.raises(ValueError):
        A.fit({"QB": [(dt.date(2026, 7, 1), _prof("QB"))]})
    p = A.fit({"QB": [(dt.date(2026, 3, 1), _prof("QB"))]})
    assert p["fit_as_of_max"] <= A.FIT_CUTOFF.isoformat()


def test_shipped_fit_params_within_cutoff():
    p = json.loads((ROOT / "nfl" / "fit_params.json").read_text())
    assert p["fit_as_of_max"] <= "2026-06-30" and p["fit_cutoff"] == "2026-06-30"
    assert p["version"] == A.VERSION and set(p["pos"]) == set(A.POSITIONS)


def test_window_strictly_before_as_of_and_regular_season():
    pbp = pd.DataFrame({"season": [2026, 2026, 2026, 2025, 2024], "season_type": ["REG", "REG", "POST", "REG", "REG"],
                        "game_date": ["2026-11-01", "2026-11-08", "2026-11-02", "2025-12-01", "2024-12-01"]})
    w = A.window(pbp, dt.date(2026, 11, 8))
    assert sorted(w["game_date"]) == ["2025-12-01", "2026-11-01"]


def test_assign_weights_sum_to_one_and_cap():
    p = A.fit({pos: [(dt.date(2026, 3, 1), _prof(pos))] for pos in ("QB", "RB", "WR", "TE")})
    for pos in A.POSITIONS:
        a = A.assign(pos, _prof(pos), p)
        for w in a["weights"]:
            assert abs(sum(w.values()) - 1.0) < 1e-9 and 1 <= len(w) <= A.MAX_ARCH
            assert set(w) <= set(A.ARCHETYPES[pos])


def test_shipped_records_point_in_time_and_valid():
    recs = PamStore(ROOT).load("nfl")
    assert len(recs) > 1000
    for r in recs:
        assert r.tier == "mass" and r.effective_from == r.recorded_at and r.extra["position"] in A.POSITIONS
        assert r.effective_from >= dt.date(2026, 9, 1)            # no 2026 snapshot before the season
        assert abs(sum(a.weight for a in r.archetypes) - 1) < 1e-6
    r = recs[-1]
    assert pam_as_of("nfl", r.player_id, r.effective_from, root=ROOT).record_id == r.record_id


class _Rt:
    def __init__(self, qg): self.qg = qg
    def fields(self, m, now): return {"model_p": 0.5, "model_status": "ok"}


def _setup(monkeypatch, gid):
    qg = pd.DataFrame({"name_key": ["pat mahomes"], "player_id": [gid], "gameday": [pd.Timestamp("2026-11-01")]})
    monkeypatch.setattr(PM, "_RT", _Rt(qg))
    monkeypatch.setattr(PM, "norm_name", lambda s: "pat mahomes")
    m = {"no_sub_title": "Pat Mahomes: 250+", "event_ticker": "X"}
    return m, dt.datetime(2026, 11, 29, 12, tzinfo=dt.timezone.utc)


def test_flag_off_rows_identical(monkeypatch):
    monkeypatch.delenv("PM_PAM_NFL_LOG", raising=False)
    m, now = _setup(monkeypatch, "00-0033873")
    out = PM.model_fields(m, now)
    assert out == {"model_p": 0.5, "model_status": "ok"} and "pam_nfl" not in out


def test_flag_on_adds_field_without_touching_model(monkeypatch):
    monkeypatch.setenv("PM_PAM_NFL_LOG", "1")
    recs = [r for r in PamStore(ROOT).load("nfl") if r.extra["position"] == "QB"]
    gid = recs[-1].player_id
    m, now = _setup(monkeypatch, gid)
    out = PM.model_fields(m, now)
    assert out["model_p"] == 0.5 and out["model_status"] == "ok"
    assert out["pam_nfl"]["status"] == "ok" and out["pam_nfl"]["gsis_id"] == gid


def test_flag_on_unclassified_is_counted_not_raised(monkeypatch):
    monkeypatch.setenv("PM_PAM_NFL_LOG", "1")
    m, now = _setup(monkeypatch, "00-9999999")
    assert PM.model_fields(m, now)["pam_nfl"] == {"status": "unclassified", "reason": "no_record", "gsis_id": "00-9999999"}
