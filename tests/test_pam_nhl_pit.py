"""W136.2: look-ahead, fit-cutoff, geometry, known-answer and store tests for the point-in-time NHL skater / goalie archetypes."""
import datetime as dt
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from prediction_market_bot.pam import nhl_pit_archetype as A
from prediction_market_bot.pam.store import PamStore

ROOT = Path(__file__).resolve().parents[1]
EV_COLS = ["game_id", "sort_order", "period", "period_type", "time_in_period_s", "type", "owner_team_id", "owner_is_home", "x", "y",
           "shooter_id", "goalie_id", "home_defending_side", "home_skaters", "away_skaters"]


def _ev(gid, n, typ, home, x, y, shooter, goalie, t=10, period=1):
    return dict(game_id=gid, sort_order=n, period=period, period_type="REG", time_in_period_s=t, type=typ,
                owner_team_id=1 if home else 2, owner_is_home=home, x=x, y=y, shooter_id=shooter, goalie_id=goalie,
                home_defending_side="right", home_skaters=5, away_skaters=5)


def _tables(n_games=12, late_poison=False):
    games, box, ev = [], [], []
    for k in range(n_games):
        gid = 2025020000 + k
        d = (dt.date(2025, 11, 1) + dt.timedelta(days=3 * k)).isoformat()
        games.append(dict(game_id=gid, season=2025, game_type=2, game_date_et=d, game_state="OFF"))
        for pid in range(1, 25):
            grp, pos = ("defense", "D") if pid > 16 else ("forwards", "C")
            box.append(dict(game_id=gid, season=2025, team_id=1 if pid % 2 else 2, is_home=bool(pid % 2), player_id=pid, group=grp,
                            position=pos, toi_s=1100, hits=pid % 3, pim=0, blocked=pid % 4, shifts=20, giveaways=1, takeaways=1,
                            shots_against=0, saves=0, goals_against=0))
        for gp, tid in ((101, 1), (102, 2)):
            box.append(dict(game_id=gid, season=2025, team_id=tid, is_home=tid == 1, player_id=gp, group="goalies", position="G", toi_s=3600,
                            hits=0, pim=0, blocked=0, shifts=0, giveaways=0, takeaways=0, shots_against=40, saves=37, goals_against=3))
        base = 1000 * k
        # home shooter 1 (attacks x=-89 since home defends right) from slot, home shooter 2 from the perimeter; goalie 102 faces them
        for i in range(30):
            ev.append(_ev(gid, base + 2 * i, "shot-on-goal", True, -80.0, 3.0, 1, 102, t=10 + 20 * i))
            ev.append(_ev(gid, base + 2 * i + 1, "stoppage", True, np.nan, np.nan, np.nan, np.nan, t=11 + 20 * i))
        for i in range(20):
            ev.append(_ev(gid, base + 100 + i, "shot-on-goal", True, -40.0, 5.0, 2, 102, t=700 + 20 * i))
    if late_poison:
        gid = 2025029999
        games.append(dict(game_id=gid, season=2025, game_type=2, game_date_et="2026-05-01", game_state="OFF"))
        for pid in (1, 2):
            box.append(dict(game_id=gid, season=2025, team_id=1, is_home=True, player_id=pid, group="forwards", position="C", toi_s=5000,
                            hits=99, pim=99, blocked=99, shifts=20, giveaways=0, takeaways=0, shots_against=0, saves=0, goals_against=0))
    ev = pd.DataFrame(ev, columns=EV_COLS)
    return {"games": pd.DataFrame(games), "events": ev, "box_players": pd.DataFrame(box)}


def test_shot_geometry_known_answer():
    ev = pd.DataFrame([_ev(1, 1, "shot-on-goal", True, -80.0, 3.0, 1, 9),    # home attacks left net (x=-89): 9 ft in, 3 off centre
                       _ev(1, 2, "shot-on-goal", False, 80.0, 0.0, 2, 8)], columns=EV_COLS)  # away attacks the right net
    s = A.shot_table(ev).set_index("shooter_id")
    assert abs(s.loc[1, "dist"] - np.hypot(9, 3)) < 1e-9 and s.loc[1, "danger"] == 1
    assert abs(s.loc[2, "dist"] - 9.0) < 1e-9


def test_rebound_flag_needs_no_stoppage():
    ev = pd.DataFrame([_ev(1, 1, "shot-on-goal", True, -80.0, 0, 1, 9, t=10), _ev(1, 2, "shot-on-goal", True, -80.0, 0, 1, 9, t=12),
                       _ev(1, 3, "stoppage", True, np.nan, np.nan, np.nan, np.nan, t=12),
                       _ev(1, 4, "shot-on-goal", True, -80.0, 0, 1, 9, t=13)], columns=EV_COLS)
    s = A.shot_table(ev).sort_values("sort_order")
    assert list(s["rebound_next"]) == [True, False, False]   # second shot is followed by a stoppage, not a rebound


def test_profile_excludes_as_of_day_and_later():
    t = _tables()
    day = dt.date(2025, 11, 1) + dt.timedelta(days=15)           # a game day
    w = A.window(t, day)
    assert pd.to_datetime(w["games"]["game_date_et"]).dt.date.max() < day
    assert len(w["games"]) == 5


def test_future_game_cannot_change_past_profile():
    a = A.profiles_as_of(_tables(), dt.date(2026, 1, 1))
    b = A.profiles_as_of(_tables(late_poison=True), dt.date(2026, 1, 1))
    for g in A.GROUPS:
        pd.testing.assert_frame_equal(a[g].drop(columns="data_through"), b[g].drop(columns="data_through"))


def test_known_answer_skater_and_goalie_rates():
    t = _tables()
    p = A.profiles_as_of(t, dt.date(2026, 1, 1))
    f1, f2 = p["F"].loc[1], p["F"].loc[2]
    assert f1["danger_share"] == 1.0 and f2["danger_share"] == 0.0 and f2["perim_share"] == 0.0 or f2["perim_share"] in (0.0, 1.0)
    assert f1["pp_att_share"] == 0.0
    assert abs(f1["att60"] - 3600 * 30 * 12 / (1100 * 12)) < 1e-9     # 30 unblocked attempts a game over 1100 s
    g = p["G"].loc[102]
    assert abs(g["sv_high"] - 1.0) < 1e-9 and 0.0 <= g["reb_rate"] <= 1.0


def test_fit_refuses_any_row_after_cutoff():
    t = _tables()
    prof = A.profiles_as_of(t, dt.date(2026, 1, 1))
    ok = A.fit({g: [(dt.date(2026, 6, 30), prof[g])] for g in A.GROUPS})
    assert ok["fit_cutoff"] == "2026-06-30"
    with pytest.raises(ValueError):
        A.fit({g: [(dt.date(2026, 7, 1), prof[g])] for g in A.GROUPS})


def test_build_script_trains_only_on_dates_up_to_cutoff():
    import importlib.util
    spec = importlib.util.spec_from_file_location("pam_nhl_pit_build", ROOT / "scripts" / "pam_nhl_pit_build.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    assert max(m.TRAIN_DATES) <= A.FIT_CUTOFF


def test_mixture_valid_and_only_built_archetypes():
    t = _tables()
    prof = A.profiles_as_of(t, dt.date(2026, 1, 1))
    params = A.fit({g: [(dt.date(2026, 1, 1), prof[g])] for g in A.GROUPS})
    for g in A.GROUPS:
        a = A.assign(g, prof[g], params)
        assert len(a) == len(prof[g]) and (a["weights"].map(len) <= A.MAX_ARCH).all()
        assert all(abs(sum(w.values()) - 1) < 1e-9 for w in a["weights"])
        assert all(k in A.ARCHETYPES[g] for w in a["weights"] for k in w)
        assert a["confidence"].between(0, 1).all()


SHIPPED = ROOT / "qualitative_data" / "pam_pit" / "nhl" / "records.jsonl"


@pytest.mark.skipif(not SHIPPED.exists(), reason="records not built")
def test_shipped_records_validate_and_have_no_look_ahead():
    recs = PamStore(ROOT / "qualitative_data" / "pam_pit").load("nhl")
    assert recs and all(r.sport == "nhl" and abs(sum(a.weight for a in r.archetypes) - 1) < 1e-6 for r in recs)
    assert all(r.recorded_at <= r.effective_from for r in recs)
    assert all(r.effective_from > A.FIT_CUTOFF for r in recs)            # evaluation snapshots are all 2026-27 dates
    fp = json.loads((ROOT / "qualitative_data" / "pam_pit" / "nhl" / "fit_params.json").read_text())
    assert dt.date.fromisoformat(fp["fit_as_of_max"]) <= A.FIT_CUTOFF


@pytest.mark.skipif(not SHIPPED.exists(), reason="records not built")
def test_shipped_records_load_through_the_w135_2_adapter():
    from prediction_market_bot.decision_trees import pam_splits as P
    pit = P.load_pit("nhl")
    recs = PamStore(ROOT / "qualitative_data" / "pam_pit").load("nhl")
    g = next(r for r in recs if r.extra["g"] == "G")
    day = g.effective_from + dt.timedelta(days=1)
    got = pit.record_as_of(g.player_id, day)
    assert got is not None and got.player_id == g.player_id and got.effective_from <= day
    assert pit.record_as_of(g.player_id, g.effective_from - dt.timedelta(days=400)) is None   # nothing before the first snapshot
