"""W166.4: the NBA props scorer (12_EXPLORATORY/props_collect/score_nba.py), the 2026-27 universe, and the two box keys. No network, no box inputs."""
import importlib
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "12_EXPLORATORY" / "props_collect"), str(ROOT / "scripts"), str(ROOT / "src")]
# flat module names are reused across exploratory dirs: import ours with the names cleared, then put back what was cached (see test_w164_3)
_FLAT = ("ppl", "engine", "shape", "score", "collect", "base_run", "shape_nba", "score_nba", "engine_nba")
_saved = {n: sys.modules.pop(n) for n in _FLAT if n in sys.modules}
try:
    C = importlib.import_module("collect")
    SC = importlib.import_module("score_nba")
finally:
    for _n in _FLAT:
        sys.modules.pop(_n, None)
    sys.modules.update(_saved)
BT = importlib.import_module("box_tasks")
import numpy as np
_sv = {n: sys.modules.pop(n) for n in _FLAT if n in sys.modules}
try:
    ST = importlib.import_module("stretch_joint_nba")
finally:
    for _n in _FLAT:
        sys.modules.pop(_n, None)
    sys.modules.update(_sv)


# ------------------------------------------------------------------------------------------------ the 2026-27 universe
def _sched(tmp_path, rows):
    d = tmp_path / "espn_schedule"
    d.mkdir()
    pd.DataFrame(rows, columns=["start_date", "season_type", "home_abbreviation", "away_abbreviation"]).to_parquet(d / "espn_schedule_2027.parquet")
    return str(tmp_path)


def test_universe_2026_27_maps_codes_skips_tbd_playoffs_and_duplicates(tmp_path):
    raw = _sched(tmp_path, [
        ("2026-12-02T00:30Z", 2, "BOS", "GS"),        # 2026-12-01 19:30 ET, Kalshi writes GSW
        ("2026-12-02T00:30Z", 2, "BOS", "GS"),        # duplicate row
        ("2026-12-02T01:00Z", 2, "TBD", "NY"),        # placeholder team
        ("2026-12-03T01:00Z", 3, "NY", "BOS"),        # postseason: not in this key
        ("2026-10-10T23:00Z", 2, "LAL", "BOS"),       # before the season window
        ("2099-01-01T00:00Z", 2, "LAL", "BOS"),       # not finished: ppl.admissible refuses it
    ])
    u = C.universe_nba_2026_27(raw)
    assert [g["suffix"] for g in u] == ["26DEC01GSWBOS"]
    assert u[0]["tip"] == "2026-12-02T00:30:00Z" and u[0]["season"] == "2026-27" and u[0]["tip_source"] == "espn_schedule"


def test_universe_2026_27_is_empty_not_a_guess_without_the_file(tmp_path, capsys):
    assert C.universe_nba_2026_27(str(tmp_path)) == []
    assert "absent" in capsys.readouterr().err


# ------------------------------------------------------------------------------------------------ selection never sees scoring games
def _rec(suffix, tip):
    return dict(sport="nba", suffix=suffix, tip=tip, families={s: dict(kind="props", markets=3, quotes=[]) for s in SC.ppl.SERIES["nba"]["props"]}, main=[], decision=tip)


def test_split_is_by_date_earlier_selects_later_scores(monkeypatch):
    tips = [f"2026-0{m}-1{d}T00:00:00Z" for m in (1, 2, 3, 4) for d in (0, 5)]          # 8 games, in date order
    recs = {f"G{i}": _rec(f"G{i}", t) for i, t in enumerate(tips)}
    lad = {("home", "P1", "points"): [dict(line=19.5, mid=0.6, y=1.0), dict(line=24.5, mid=0.3, y=0.0), dict(line=29.5, mid=0.1, y=0.0)]}
    monkeypatch.setattr(SC.BR, "ladders_of", lambda rec, s: lad if s == "KXNBAPTS" else {})
    rows, cov, cut = SC.build_rows(recs)
    sel = {r["tip"] for r in rows if r["split"] == "sel"}
    test = {r["tip"] for r in rows if r["split"] == "test"}
    assert sel and test and max(sel) < min(test) and min(test) == cut          # no scoring game is earlier than any selection game
    assert len({r["game"] for r in rows if r["split"] == "sel"}) == 4 and len({r["game"] for r in rows if r["split"] == "test"}) == 4
    assert all(r["line"] != r["main_line"] for r in rows)                      # the main rung anchors; only the other rungs are scored


def test_refuses_an_empty_cache(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(SC, "HERE", str(tmp_path))
    (tmp_path / "out").mkdir()
    monkeypatch.setattr(sys, "argv", ["score_nba.py", "--no-engine", "--out", str(tmp_path / "out" / "r.json")])
    assert SC.main() == 0 and "REFUSED: no collected NBA records" in capsys.readouterr().out      # nothing collected: refuse, never score nothing


# ------------------------------------------------------------------------------------------------ the keys
def test_keys_are_allowlisted_inside_the_box_timeout_and_read_only():
    s, b = BT.TASKS["props_score_nba"], BT.TASKS["props_build_inputs_nba"]
    assert "12_EXPLORATORY/props_collect/score_nba.py" in s and "--engine-deadline-s 600" in s and 600 + 120 < BT.TIMEOUT_S
    assert "MemoryMax=" in s and "MemoryMax=" in b and ">" not in s and ">" not in b
    assert "build_inputs_nba.py" in b and "--unit=props-build-inputs-nba" in b and "nice -n 10" in b
    assert not any("install" in k for k in ("props_score_nba", "props_build_inputs_nba"))
    assert "props_collect_nba_2025_26" in BT.TASKS


# ------------------------------------------------------------------------------------------------ the stretch
def test_ipf_keeps_dependence_and_hits_the_marginals():
    rng = np.random.default_rng(1); z = rng.normal(size=20000)
    a, b = z + rng.normal(size=20000), z + rng.normal(size=20000)       # positively dependent
    w = np.full(20000, 1 / 20000); ia, ib = (a >= 0).astype(int), (b >= 0).astype(int)
    j = ST.ipf_both(w, ia, ib, 0.3, 0.4)
    assert j > 0.3 * 0.4                                                  # dependence survives the re-levelling
    assert ST.ipf_both(w, np.ones(20000, int), ib, 0.3, 0.4) is None      # an empty cell: no price, not a guess
    ind = ST.ipf_both(w, rng.integers(0, 2, 20000), rng.integers(0, 2, 20000), 0.3, 0.4)
    assert abs(ind - 0.12) < 0.01                                         # independent draws give the product
