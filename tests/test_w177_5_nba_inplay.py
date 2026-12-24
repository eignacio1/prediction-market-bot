"""W177.5: the floor in the in-game price and in the recorder, no network."""
from __future__ import annotations

import importlib.util
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

from prediction_market_bot.nba_engine import floor_live as L
from prediction_market_bot.nba_engine import floor_path as F
from prediction_market_bot.nba_engine import rest_of_game as R

ROOT = Path(__file__).resolve().parents[1]


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


T = _load("w176_fake", ROOT / "tests" / "test_w176_1_nba_recorder.py")
r = T.r

USUAL = {f"p{i}": s for i, s in enumerate([.75, .7, .7, .65, .6, .4, .35, .35, .3, .2])}


def side(now=(0.0, 0.0), rest=(0.0, 0.0), kind="live", period=3):
    return {"now": now, "rest": rest, "kind": kind, "period": period}


def test_zero_difference_leaves_the_draw_byte_identical():
    table, lineups = R.load_table(), F.load_lineups()
    args = (table, 4.5, 225.0, 60, 55, 1020.0)
    plain = R.draw_rest(*args, seed=7, n=4000)
    path = F.FloorPath(lineups, 1.1, 225.0, 1020.0, 5, side(), side())
    same = R.draw_rest(*args, seed=7, n=4000, path=path)
    assert np.array_equal(plain.home, same.home) and np.array_equal(plain.away, same.away)


def test_current_five_fades_but_a_missing_player_lasts():
    lineups = F.load_lineups()
    now = F.FloorPath(lineups, 1.1, 225.0, 1440.0, 0, side(now=(0.05, 0.0)), side())
    rest = F.FloorPath(lineups, 1.1, 225.0, 1440.0, 0, side(rest=(0.05, 0.0)), side())
    whole = rest.add(1440.0, 0.0)[0]
    assert whole > 0 and 0 < now.add(1440.0, 0.0)[0] < 0.5 * whole            # five now is never applied to all the time left
    first = now.add(1440.0, 1380.0)[0]
    last = now.add(60.0, 0.0)[0]
    assert first > 2 * abs(last)                                             # starters come back late, partly


def test_fouls_and_outs():
    lineups = F.load_lineups()
    assert F.factors(lineups, USUAL, {"p0": 6}, {}, 3)["p0"] == 0.0
    assert F.factors(lineups, USUAL, {"p0": 5}, {}, 4)["p0"] == lineups["foul5_factor"]
    rot = F.rotation(USUAL, {"p0": 0.0})
    assert rot["p0"] == 0.0 and abs(sum(rot.values()) - 5.0) < 1e-9 and max(rot.values()) <= F.CAP + 1e-9
    values = {p: (0.0, 0.0) for p in USUAL}
    values["p0"] = (0.05, 0.0)
    _, gone = F.side_delta(values, USUAL, None, set(), {"p0": 0.0})             # fouled out tonight: the price did not know
    assert gone[0] < 0
    assert F.side_delta(values, USUAL, None, {"p0"}, {})[1][0] == 0.0           # out before the start: the pre-game line holds it


def test_a_stale_five_is_not_shown():
    hist = [(0.0 + 300, 1, frozenset("abcde"))]
    assert L.five_now(hist, 1000.0, 2, "live", list("abcde")) == (None, "five_stale")
    assert L.five_now([], 100.0, 1, "live", list("abcde"))[1] == "opening_list"
    assert L.five_now(hist, 320.0, 1, "live", [])[1] == "feed"
    events = {"periods": [{"period_number": 1, "events": [
        {"event_type": "shootingfoul", "description": "Paul Reed shooting foul (Tyler Burton draws the foul)"},
        {"event_type": "personalfoul", "description": "P.Reed personal foul"},
        {"event_type": "technicalfoul", "description": "Paul Reed technical foul"}]}]}
    assert L.fouls(events, {"paul reed", "tyler burton"}) == ({"paul reed": 2}, 0)


class Floor(T.Fake):
    """The feed with full names, a half ladder, and teams whose usual rotation is already learned."""

    def series(self, series):
        if series == "KXNBA2H":
            return [T.mk("KXNBA2H", "ORL", .50, .52), T.mk("KXNBA2H", "TIE", .03, .04)]
        return super().series(series)


def test_recorder_writes_floor_and_period_rows_once_usual_is_known(tmp_path):
    book = r.FS.load_book(r.BOOK)
    by_team = {}
    for p in book["players"].values():
        by_team.setdefault(p["team"], []).append(p)
    inv = {pid: n for n, ids in book["names"].items() for pid in ids if len(ids) == 1}
    names = {t: [inv[pid] for pid, p in book["players"].items() if p["team"] == t and pid in inv][:10] for t in ("ORL", "CHA")}
    games = [{"gid": str(i), "shares": {n: .5 for n in names["ORL"]}} for i in range(3)]
    cha = [{"gid": str(i), "shares": {n: .5 for n in names["CHA"]}} for i in range(3)]
    (tmp_path / r.STATE_FILE).write_text(json.dumps({"usual": {"ORL": games, "CHA": cha}}))
    r.run_pass(tmp_path, Floor(T.TIP - timedelta(minutes=10), status="pre"))
    io = Floor(T.TIP + timedelta(hours=1))
    io.stats = lambda mid: {"periods": [{"period_number": 3, "rotations": [
        {"clock": "6:00", "home": names["ORL"][:5], "away": names["CHA"][:5]}]}]}
    s = r.run_pass(tmp_path, io)
    rows = T.rows(tmp_path)
    full = next(x for x in rows if x["segment"] == "full" and x["team"] == "ORL" and x["market_type"] == "moneyline")
    assert s["recency"] == "OK" and full["p_floor"] is not None and full["floor_margin_pts"] != 0 and not full["five_stale"]
    assert full["five_how_home"] == "feed" and len(full["floor_home"]) == 5
    assert full["p_yes"] == (full["p_floor"] if r.FLOOR_IN_PRICE else full["p_base"])
    half = {x["team"]: x for x in rows if x["segment"] == "2H"}
    assert half["ORL"]["p_note"] == "period_in_progress_or_over" and half["ORL"]["p_yes"] is None


def test_installer_dry_run_on_a_fake_crontab(tmp_path):
    """Install, the lineup variant and uninstall against an in-memory crontab: one line, nothing else touched."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
    import nba_inplay_install as ins
    tab = {"t": "1 * * * * other-job\n"}
    kw = dict(read=lambda: tab["t"], write=lambda s: tab.update(t=s), backup=lambda s: tmp_path / "bak")
    run = lambda **more: ins.install(live_fn=lambda: {"budget": "GREEN"}, **kw, **more)
    lines = lambda: [l for l in tab["t"].splitlines() if "run_nba_inplay_shadow.py" in l and not l.startswith("#")]
    assert run() == 0 and len(lines()) == 1 and "PM_MUSE_SNAPSHOT_VENDOR" not in lines()[0]
    assert run() == 0 and len(lines()) == 1
    assert run(lineups=True) == 0 and len(lines()) == 1 and "PM_MUSE_SNAPSHOT_FAMILIES=nba:lineups" in lines()[0]
    assert ins.uninstall(**kw) == 0 and tab["t"] == "1 * * * * other-job\n"
    assert ins.install(live_fn=lambda: {"budget": "RED", "reasons": ["disk full"]}, **kw) == 0 and not lines()


def test_lineup_rows_in_full_team_names_are_read(tmp_path, monkeypatch):
    """The vendored file names teams in full (GG-2176)."""
    from prediction_market_bot.archive_intake import snapshots as S
    base = {"snapshot_at_utc": "2026-12-23T23:26:00Z", "home_team": "Atlanta Hawks", "away_team": "Detroit Pistons"}
    rows = [{**base, "team": "Detroit Pistons", "player": "Daniss Jenkins", "status": "projected"},
            {**base, "team": "Atlanta Hawks", "player": "A Player", "status": "out"}]
    (tmp_path / "lineups-2026-12-23.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    monkeypatch.setattr(S, "vendored_dir", lambda *a, **k: tmp_path)
    (g,) = _load("nba_inplay_rec", ROOT / "scripts" / "run_nba_inplay_shadow.py").read_lineups("2026-12-23")
    assert g["away_starters"] == ["Daniss Jenkins"] and g["out_list"]["home"] == ["A Player"]
