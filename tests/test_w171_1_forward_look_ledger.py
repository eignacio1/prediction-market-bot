"""W171.1: forward look ledger. Fixtures only; every state, and no outcome field can change the output."""
import json
import shutil
import sys
from datetime import date, datetime, time, timedelta
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
import forward_look_ledger as fl      # noqa: E402
import proof_scoreboard as ps         # noqa: E402

TODAY = date(2026, 12, 22)
NOW = datetime.combine(TODAY, time(12), fl.ET)
CRON = "\n".join("/opt/prediction-market-bot " + t for t in (
    "run_pregame_shadow.py", "run_nba_pregame_shadow.py", "run_nhl_shadow_staked.py", "run_nfl_inplay_shadow.py",
    "nba_engine.live_v2", "nba_engine.live_v3"))


def _starts(repo, sport, now):
    if sport == "MLB":
        return None
    return [datetime.combine(TODAY - timedelta(days=d), time(20), fl.ET) for d in range(1, 30)]


def _row(sport, day, i=0, **extra):
    ts = datetime.combine(TODAY - timedelta(days=day), time(18), fl.ET).isoformat()
    return {"ts_utc": ts, "sport": sport, "market_type": "%s_MONEYLINE" % sport,
            "event_ticker": "KX%sGAME-26D%02dG%d" % (sport, day, i), **extra}


def _repo(tmp_path, rows, manifests=(), read=()):
    doc = tmp_path / ps.DOCTRINE.relative_to(ps.REPO)
    doc.parent.mkdir(parents=True)
    shutil.copy(ps.DOCTRINE, doc)
    d = tmp_path / "exp_output" / "PREGAME_SHADOW"
    d.mkdir(parents=True)
    (d / "X_T1.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    m = tmp_path / "exp_output" / "CALIBRATION" / "release_manifests"
    m.mkdir(parents=True)
    for name in manifests:
        (m / (name + ".json")).write_text("{}")
    (tmp_path / "04_EXECUTION").mkdir()
    (tmp_path / "04_EXECUTION" / "LOOKS_READ.json").write_text(json.dumps({"looks": list(read)}))
    return tmp_path


def _run(repo, monkeypatch):
    monkeypatch.setattr(fl, "game_starts", _starts)
    return {r["id"]: r for r in fl.build(repo, NOW, CRON)}


def test_each_state(tmp_path, monkeypatch):
    rows = [_row("NBA", d, i) for d in range(1, 8) for i in range(3)]           # NBA logs, NFL has games and no row
    out = _run(_repo(tmp_path, rows, manifests=["NBA_NBA_SPREAD_T1.look400"]), monkeypatch)
    assert out["EXP-038 (+W111.1 addendum)"]["state"] == "RED-UNREAD"
    assert "NBA_NBA_SPREAD_T1.look400" in out["EXP-038 (+W111.1 addendum)"]["why"]
    assert out["EXP-041"]["state"] == "RED-SILENT"                             # NFL games, no NFL row
    assert out["EXP-NBAMATCHUP-001"]["state"] == "NO-RECORDER"
    assert out["H-DEPTH-PAM-7"]["state"] == "UNREACHABLE" and "< needed 1073" in out["H-DEPTH-PAM-7"]["why"]
    assert out["H-DEPTH-NBA-S6"]["state"] == "OK"
    assert set(r["state"] for r in out.values()) >= {"RED-UNREAD", "RED-SILENT", "NO-RECORDER", "UNREACHABLE", "OK"}
    order = [r["state"] for r in out.values()]
    assert order == sorted(order, key=fl.STATES.index)                          # reds first
    assert set(out) >= {r["id"] for r in ps.live_rows(ps.parse(ps.DOCTRINE.read_text()))}


def test_past_look_short_of_n_is_red(tmp_path, monkeypatch):
    d = tmp_path / "data" / "shadow" / "nfl_inplay"
    repo = _repo(tmp_path, [])
    d.mkdir(parents=True)
    (d / "rows.jsonl").write_text(json.dumps(_row("NFL", 1)) + "\n")
    out = _run(repo, monkeypatch)
    assert out["H-INPLAY-NFL-1"]["state"] == "RED-PAST" and out["H-INPLAY-NFL-1"]["n"] == 1


def test_read_look_is_not_unread(tmp_path, monkeypatch):
    repo = _repo(tmp_path, [], manifests=["NBA_NBA_SPREAD_T1.look150", "NBA_NBA_SPREAD_T1.look400"],
                 read=[{"cell": "NBA_NBA_SPREAD_T1", "look": 400}])
    assert fl.unread_looks(repo) == []
    (repo / "exp_output" / "CALIBRATION" / "release_manifests" / "NBA_NBA_SPREAD_T1.look1000.json").write_text("{}")
    assert fl.unread_looks(repo) == ["NBA_NBA_SPREAD_T1.look1000"]


def test_outcome_fields_cannot_change_the_output(tmp_path, monkeypatch):
    base = [_row("NBA", d, i) for d in range(1, 8) for i in range(3)]
    loud = [dict(r, y=1, outcome="yes", model_p=0.97, yes_ask=3, result="win", brier=0.001, pnl=999.0) for r in base]
    texts = []
    for name, rows in (("a", base), ("b", loud)):
        repo = _repo(tmp_path / name, rows)
        texts.append(fl.render(list(_run(repo, monkeypatch).values()), TODAY))
    assert texts[0] == texts[1]


def test_seeded_looks_are_the_25_released_cells():
    looks = fl.read_looks(REPO / "04_EXECUTION" / "LOOKS_READ.json")
    assert len({(x["cell"], x["look"]) for x in looks}) == 25
    assert all((REPO / "04_EXECUTION" / "BOX_TASKS" / "results" / (x["result"] + ".md")).exists() for x in looks)


def test_every_recorder_id_is_a_live_hypothesis():
    live = {r["id"] for r in ps.live_rows(ps.parse(ps.DOCTRINE.read_text()))}
    assert live == set(fl.RECORDERS)


def test_the_box_key_is_capped_read_only_and_runs_the_ledger():
    import box_tasks as bt
    cmd = bt.TASKS["forward_look_ledger_read"]
    assert "MemoryMax=200M" in cmd and "MemorySwapMax=0" in cmd and cmd.endswith("scripts/forward_look_ledger.py")
    assert "forward_look_ledger_read" not in bt.MEM_WAIT_EXEMPT and ">" not in cmd and "crontab" not in cmd


def test_every_released_ruled_out_cell_carries_a_closed_hypothesis_and_no_arm_closes():
    import re
    from prediction_market_bot.c5_execution.market_type_registry import MARKET_TYPE_REGISTRY, CellStatus
    text = (Path(__file__).resolve().parents[1] / "04_EXECUTION/BOX_TASKS/results/20261222T215033Z_first_look_verdicts_read.md").read_text()
    released = re.findall(r"^(?:NBA|NFL)_((?:NBA|NFL)_[A-Z_]+)_(T\d) \|.*\| RULED_OUT", text, re.M)
    assert len(released) == 21
    for family, band in released:
        cell = next(c for (mt, bd), c in MARKET_TYPE_REGISTRY.items() if mt.name == family and bd.name.startswith(band + "_"))
        assert cell.status is CellStatus.SHADOW and cell.closed_arms == ()
        exp = "EXP-037" if family.startswith("NFL") else "EXP-038"
        assert [(h.exp_id, h.frozen_label) for h in cell.closed_hypotheses] == [(exp, "RULED_OUT")], (family, band)


def test_a_per_leaf_need_is_never_ok_from_total_games(tmp_path, monkeypatch):
    """All games is a ceiling on one leaf's games: enough of them overall does not show the leaf reaches its need."""
    rows = [_row("NBA", d, i) for d in range(1, 30) for i in range(12)]
    row = _run(_repo(tmp_path, rows), monkeypatch)["H-DEPTH-NBA-S1..S5"]
    assert row["state"] == "PER-LEAF" and "in one" in row["why"], row
    assert fl.PER_LEAF <= set(fl.RECORDERS)


def test_the_ride_board_log_is_found_under_both_names(tmp_path):
    """W171.3 moves the log to one file per UTC day; the ledger must see old, daily and compressed files."""
    import gzip
    d = tmp_path / "logs" / "ride_board"
    d.mkdir(parents=True)
    line = json.dumps({"ts": "2026-12-22T01:00:00+00:00", "ticker": "KXNBAGAME-26DEC21AAABBB-AAA"}) + "\n"
    (d / "decisions.jsonl").write_text(line)
    (d / "decisions_2026-12-22.jsonl").write_text(line)
    with gzip.open(d / "decisions_2026-12-18.jsonl.gz", "wt") as fh:
        fh.write(line)
    names = {Path(p).name for p in fl.ledger_paths(tmp_path, fl.FWD)}
    assert {"decisions.jsonl", "decisions_2026-12-22.jsonl"} <= names
    assert any(n.startswith("decisions_2026-12-18.jsonl") for n in names), names


def test_nhl_minutes_and_engine_props_rows_are_seen_where_they_are_written(tmp_path, monkeypatch):
    """GG-2169: NHL logs to data/shadow/nhl, the minutes model to PREGAME_SHADOW_EXP040, and engine props label rows NBAENG."""
    repo = _repo(tmp_path, [_row("NBA", 1)])
    for d, name, rows in (("data/shadow/nhl", "NHL_MONEYLINE_T3.jsonl", [_row("NHL", 1)]),
                          ("exp_output/PREGAME_SHADOW_EXP040", "NBAMIN_NBA_PLAYER_POINTS_T3.jsonl", [dict(_row("NBA", 1), sport="NBAMIN")]),
                          ("exp_output/PREGAME_SHADOW_EXP047", "NBAENG_NBA_PLAYER_POINTS_T3.jsonl", [dict(_row("NBA", 1), sport="NBAENG")])):
        (repo / d).mkdir(parents=True)
        (repo / d / name).write_text("".join(json.dumps(r) + "\n" for r in rows))
    out = _run(repo, monkeypatch)
    for hid in ("H-DEPTH-NHL-1", "EXP-040", "EXP-047"):
        assert out[hid]["n"] == 1 and out[hid]["state"] != "RED-SILENT", (hid, out[hid])
