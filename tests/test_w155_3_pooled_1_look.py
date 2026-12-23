"""W155.3: fixtures for scripts/pooled_1_look.py (the H-POOLED-1 look scorer). No ledger, no forward row: every row is synthetic.
Covers: the refusal, the boundaries (pinned to the PREREG), the per-game statistic, the dedupe, the F cut, the once-guard, the counts mode."""
from __future__ import annotations

import json
import math
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "src"))
import pooled_1_look as pl  # noqa: E402
from prediction_market_bot.quant import retro_route as rr  # noqa: E402

PREREG = ROOT / "12_EXPLORATORY" / "pooled_forward_1" / "PREREG_POOLED_1.md"
F = pl.F


def utc(s):
    return datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def row(game, start, run="r1", ticker=None, sport="NBA", bid=0.40, ask=0.44, p=0.60, y=1.0, mt=None, **kw):
    mt = mt or pl.FAMILIES[sport]
    series = {"NBA": "KXNBASPREAD", "NFL": "KXNFLSPREAD", "NHL": "KXNHLSPREAD"}[sport]
    ticker = ticker or "%s-%s-T1" % (series, game)
    r = {"sport": sport, "market_type": mt, "band": "T3", "market_ticker": ticker, "run_id": run, "event_ticker": "%s-%s" % (series, game),
         "mid": (bid + ask) / 2, "yes_bid": bid, "yes_ask": ask, "y": y, "p_yes": p, "ts_utc": (utc(start) - timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%SZ"), "start_time_utc": start}
    r.update(kw)
    return r


def write(tmp_path, rows):
    d = tmp_path / "shadow" / "settled"
    d.mkdir(parents=True, exist_ok=True)
    with open(str(d / "x.jsonl"), "w") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")
    return str(tmp_path / "shadow")


def games(n, first="2026-12-14T20:00:00Z", step_hours=6, **kw):
    t0 = utc(first)
    return [row("G%03d" % i, (t0 + timedelta(hours=step_hours * i)).strftime("%Y-%m-%dT%H:%M:%SZ"), **kw) for i in range(n)]


PLAN = (3, 5, 8)   # small plan for fixtures; the real plan is pinned to the PREREG below
BOUNDS = (4.23, 2.89, 1.96)


# ----------------------------------------------------------------------------------------------------------- the frozen text
def test_parameters_are_pinned_to_the_prereg():
    assert PREREG.exists(), "PREREG_POOLED_1.md must be committed with the scorer"
    txt = PREREG.read_text()
    block = re.search(r"```json\s*(\{[^`]*?\"H-POOLED-1\"[^`]*?\})\s*```", txt, re.S)
    assert block, "the PREREG must carry a machine-readable parameter block"
    p = json.loads(block.group(1))
    assert p["F_utc"] == F.strftime("%Y-%m-%dT%H:%M:%SZ")
    assert tuple(p["n_looks"]) == pl.N_LOOKS
    assert tuple(p["boundaries_z"]) == pl.BOUNDARIES
    assert p["families"] == pl.FAMILIES
    assert (p["look_weekday"], p["look_hour_utc"]) == ("Tuesday", pl.LOOK_HOUR_UTC)
    assert p["bootstrap"] == {"n": pl.BOOT_N, "seed": pl.BOOT_SEED, "level": 0.90}


def test_boundaries_shape_and_plan():
    assert len(pl.BOUNDARIES) == len(pl.N_LOOKS) == 5
    assert list(pl.BOUNDARIES) == sorted(pl.BOUNDARIES, reverse=True)       # O'Brien-Fleming-type: strictly harder early
    assert pl.N_LOOKS[-1] == 587 and pl.N_LOOKS[0] == 118
    assert pl.BOUNDARIES[-1] > 1.645                                          # the last boundary is above the fixed-sample one-sided 0.05
    pw = json.loads((ROOT / "12_EXPLORATORY" / "pooled_forward_1" / "power_table.json").read_text())
    assert pw is not None


def test_f_is_a_monday_and_looks_are_tuesdays():
    assert F.weekday() == 0
    m = pl.look_moment(utc("2026-12-22T01:00:00Z"))          # a Tuesday game day: same day, 10:00Z
    assert (m.weekday(), m.hour) == (1, 10) and m.day == 22
    m = pl.look_moment(utc("2026-12-23T01:00:00Z"))          # Wednesday: next Tuesday
    assert m == utc("2026-12-29T10:00:00Z")
    assert pl.look_moment(utc("2026-12-28T23:59:59Z")) == utc("2026-12-29T10:00:00Z")


# ----------------------------------------------------------------------------------------------------------- the statistic
def test_position_rule_equals_retro_route_model_fade():
    cases = [dict(bid=0.40, ask=0.44, p=0.60, y=1.0), dict(bid=0.40, ask=0.44, p=0.20, y=0.0), dict(bid=0.40, ask=0.44, p=0.425, y=1.0),
             dict(bid=0.60, ask=0.62, p=0.30, y=0.5), dict(bid=0.05, ask=0.09, p=0.2, y=1.0), dict(bid=0.5, ask=0.52, p=None, y=1.0)]
    for c in cases:
        r = row("GX", "2026-12-14T20:00:00Z", **c)
        want = rr.arm_nets(r)["MODEL_FADE"]
        has, got = pl.position_net(r, True)
        assert has == (want is not None)
        if want is not None:
            assert got == want                                # the exact fee and the taker touch, byte for byte
        has2, zero = pl.position_net(r, False)
        assert has2 == has and zero == 0.0                    # counts mode: the position yes/no, never an outcome number


def test_per_game_statistic_is_equal_weight_over_games():
    # game A: two positions (+0.5 and -0.1 -> 0.2), game B: one position (+0.4); a game with no position is counted and carries no weight
    a1 = row("GA", "2026-12-14T20:00:00Z", ticker="KXNBASPREAD-GA-T1", p=0.9, y=1.0)
    a2 = row("GA", "2026-12-14T20:00:00Z", ticker="KXNBASPREAD-GA-T2", p=0.9, y=0.0)
    b1 = row("GB", "2026-12-15T20:00:00Z", p=0.9, y=1.0)
    n0 = row("GC", "2026-12-16T20:00:00Z", p=0.425, y=1.0)    # model right at the market: no position
    pool = pl.Pool(True)
    for r in (a1, a2, b1, n0):
        pool.add(r)
    pos = pool.positioned()
    assert [p[1] for p in pos] == ["NBA:GA", "NBA:GB"]
    na1, na2, nb1 = (rr.arm_nets(x)["MODEL_FADE"] for x in (a1, a2, b1))
    assert pos[0][4] == pytest.approx((na1 + na2) / 2) and pos[1][4] == pytest.approx(nb1)
    st = pl.statistic([p[4] for p in pos])
    assert st["mean_net_per_contract"] == pytest.approx(((na1 + na2) / 2 + nb1) / 2)   # not the row-weighted (na1+na2+nb1)/3
    c = pool.counts()
    assert c["games_settled"] == 3 and c["games_with_position"] == 2 and c["games_without_position"] == 1
    assert c["per_family"]["NBA"]["positions"] == 3
    sd = st["sd_per_game"]
    m = st["mean_net_per_contract"]
    x = [(na1 + na2) / 2, nb1]
    assert sd == pytest.approx(math.sqrt(sum((v - m) ** 2 for v in x) / 1)) and st["z"] == pytest.approx(m / (sd / math.sqrt(2)))


def test_dedupe_is_retro_routes():
    r1 = row("GA", "2026-12-14T20:00:00Z", run="r1", p=0.9, y=1.0)
    dup = row("GA", "2026-12-14T20:00:00Z", run="r1", p=0.9, y=0.0)                      # same (ticker, run_id): first seen wins
    r2 = row("GA", "2026-12-14T20:00:00Z", run="r2", p=0.9, y=1.0)                       # another run of the same ticker: counted
    unsettled = row("GA", "2026-12-14T20:00:00Z", run="r3", p=0.9, y=None)               # no y: dropped, never blocks a later settled twin
    twin = row("GA", "2026-12-14T20:00:00Z", run="r3", p=0.9, y=1.0)
    crossed = row("GA", "2026-12-14T20:00:00Z", run="r4", bid=0.5, ask=0.4)
    rows = [r1, dup, r2, unsettled, twin, crossed]
    pool = pl.Pool(True)
    for r in rows:
        pool.add(r)
    want = [x for x in rr.dedupe(rows)]
    assert pool.games["NBA:GA"][4] == len(want) == 3
    assert pool.games["NBA:GA"][3] == pytest.approx(sum(rr.arm_nets(x)["MODEL_FADE"] for x in want))
    assert pool.stats["duplicate_ticker_run"] == 1 and pool.stats["crossed_or_one_sided"] == 1


def test_f_cut_drops_before_reading_anything_else():
    garbage = {"start_time_utc": "2026-12-13T23:59:59Z", "sport": "NBA", "market_type": "NBA_SPREAD", "mid": "not-a-number", "yes_bid": "x", "y": "boom"}
    early = row("GE", "2026-12-13T23:59:59Z", p=0.9, y=1.0)
    exact = row("GF", "2026-12-14T00:00:00Z", p=0.9, y=1.0)
    other = row("GO", "2026-12-15T00:00:00Z", sport="NBA", mt="NBA_MONEYLINE")
    pool = pl.Pool(True)
    for r in (garbage, early, exact, other, "not a dict", {"sport": "NBA"}):
        pool.add(r)
    assert list(pool.games) == ["NBA:GF"]                      # F itself counts (>= F); the second before F is dropped
    assert pool.stats["before_F_dropped_unread"] == 2 and pool.stats["other_family"] == 1
    assert pool.stats["not_a_row"] == 1 and pool.stats["start_unparseable"] == 1


# ----------------------------------------------------------------------------------------------------------- the refusal and the once-guard
def test_refuses_before_the_date_and_before_n(tmp_path):
    sh = write(tmp_path, games(2))                                           # n = 2 < 3
    looks = tmp_path / "looks"
    with pytest.raises(pl.Refusal) as e:
        pl.do_look(sh, str(looks), None, utc("2027-03-01T10:00:00Z"), PLAN, BOUNDS)
    assert "needs n >= 3" in str(e.value) and "2 so far" in str(e.value)
    assert not looks.exists() or not list(looks.iterdir())
    sh = write(tmp_path, games(3))                                           # n = 3; game 3 starts 12-15 08:00Z (Tuesday = 12-15)? see below
    third = utc("2026-12-14T20:00:00Z") + timedelta(hours=12)               # 12-15 08:00Z, a Tuesday
    assert third.weekday() == 1
    with pytest.raises(pl.Refusal) as e:
        pl.do_look(sh, str(looks), None, utc("2026-12-15T09:59:59Z"), PLAN, BOUNDS)
    assert "opens 2026-12-15T10:00Z" in str(e.value)
    assert not looks.exists() or not list(looks.iterdir())
    doc = pl.do_look(sh, str(looks), None, utc("2026-12-15T10:00:00Z"), PLAN, BOUNDS)
    assert doc["look"] == 1 and doc["n"] == 3 and (looks / "LOOK_1.json").exists()


def test_looks_are_read_in_order(tmp_path):
    sh = write(tmp_path, games(8))
    with pytest.raises(pl.Refusal) as e:
        pl.do_look(sh, str(tmp_path / "looks"), 2, utc("2027-02-01T10:00:00Z"), PLAN, BOUNDS)
    assert "needs look 1 read first" in str(e.value)


def test_a_look_is_written_once_and_never_adds_games(tmp_path):
    rows = games(8)
    sh = write(tmp_path, rows)
    looks = str(tmp_path / "looks")
    doc = pl.do_look(sh, looks, None, utc("2027-02-01T10:00:00Z"), PLAN, BOUNDS)
    assert doc["n"] == 3 and doc["counts"]["games_in_cut"] == 3 and doc["counts"]["games_settled_beyond_cut_not_scored"] == 5   # overshoot is not scored
    first = (Path(looks) / "LOOK_1.json").read_text()
    with pytest.raises(pl.AlreadyRead):
        pl.do_look(sh, looks, 1, utc("2027-02-02T10:00:00Z"), PLAN, BOUNDS)
    assert (Path(looks) / "LOOK_1.json").read_text() == first
    doc2 = pl.do_look(sh, looks, None, utc("2027-02-01T10:00:00Z"), PLAN, BOUNDS)                                                # next = look 2
    assert doc2["look"] == 2 and doc2["n"] == 5
    with pytest.raises(OSError):                                                                                                  # exclusive create
        open(str(Path(looks) / "LOOK_1.json"), "x")


def test_cli_exit_codes_and_no_statistic_in_a_refusal(tmp_path, capsys):
    sh = write(tmp_path, games(2))
    looks = str(tmp_path / "looks")
    rc = pl.main(["--shadow", sh, "--looks-dir", looks, "--look", "--now", "2027-01-01T10:00:00Z"])
    out = capsys.readouterr().out
    assert rc == 2 and json.loads(out).keys() == {"refused"} and "mean" not in out and "z" not in json.loads(out)


def test_cli_second_run_exits_nonzero(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(pl, "N_LOOKS", PLAN)
    monkeypatch.setattr(pl, "BOUNDARIES", BOUNDS)
    monkeypatch.setattr(pl.do_look, "__defaults__", (PLAN, BOUNDS))
    sh = write(tmp_path, games(8))
    looks = str(tmp_path / "looks")
    assert pl.main(["--shadow", sh, "--looks-dir", looks, "--look", "1", "--now", "2027-02-01T10:00:00Z"]) == 0
    capsys.readouterr()
    rc = pl.main(["--shadow", sh, "--looks-dir", looks, "--look", "1", "--now", "2027-02-02T10:00:00Z"])
    assert rc == 3 and "already_read" in capsys.readouterr().out


def test_boundary_comparison_uses_the_look_boundary(tmp_path):
    rows = games(8, p=0.9, y=1.0)                                            # every game wins: sd 0 -> z undefined, never a crossing
    sh = write(tmp_path, rows)
    doc = pl.do_look(sh, str(tmp_path / "looks"), None, utc("2027-02-01T10:00:00Z"), PLAN, BOUNDS)
    assert doc["boundary_crossed"] is False and doc["boundary_z"] == 4.23
    rows = [row("G%03d" % i, (utc("2026-12-14T20:00:00Z") + timedelta(hours=6 * i)).strftime("%Y-%m-%dT%H:%M:%SZ"), p=0.9, y=1.0 if i % 4 else 0.0, bid=0.40 + 0.001 * i, ask=0.44 + 0.001 * i) for i in range(12)]
    sh = write(tmp_path / "b", rows)
    doc = pl.do_look(sh, str(tmp_path / "b" / "looks"), None, utc("2027-02-01T10:00:00Z"), PLAN, BOUNDS)
    assert doc["z"] == pytest.approx(doc["mean_net_per_contract"] / (doc["sd_per_game"] / math.sqrt(3)))
    assert doc["boundary_crossed"] == (doc["z"] >= 4.23)


# ----------------------------------------------------------------------------------------------------------- counts mode
def test_counts_mode_has_no_outcome_number(tmp_path):
    rows = games(4, sport="NHL") + games(3, sport="NFL", first="2026-12-20T18:00:00Z")
    rows.append(row("GZ", "2026-12-01T20:00:00Z"))                           # before F
    sh = write(tmp_path, rows)
    out = pl.do_counts(sh, utc("2026-12-30T10:00:00Z"), str(tmp_path / "looks"), PLAN)
    assert out["mode"] == "counts_only" and out["games_with_position"] == 7
    assert out["per_family"]["NHL"]["games_with_position"] == 4 and out["per_family"]["NFL"]["positions"] == 3
    assert out["schedule"][0]["reached"] and out["schedule"][1]["reached"] and not out["schedule"][2]["reached"]
    assert out["schedule"][2]["games_short"] == 1
    s = json.dumps(out)
    assert not any(k in s for k in ("mean", "z\"", "sd_", "interval", "net"))      # no statistic key anywhere
    assert out["rows"]["before_F_dropped_unread"] == 1


def test_counts_mode_never_computes_a_net(tmp_path, monkeypatch):
    called = []
    monkeypatch.setattr(pl.rr, "side_net", lambda r, side, _o=pl.rr.side_net: (called.append(r["y"]), _o(r, side))[1])
    sh = write(tmp_path, games(3))
    pl.do_counts(sh, utc("2026-12-30T10:00:00Z"), str(tmp_path / "looks"), PLAN)
    assert all(abs(float(y) - 0.60) < 1e-12 for y in called)                 # only the model-expectation calls (y := p_yes); never the settled y=1.0


def test_only_pre_game_rows_and_unsettled_games_wait_48h():
    inplay = row("GI", "2026-12-14T20:00:00Z", ts_utc="2026-12-14T20:00:00Z")           # ts == start: not pre-game
    late = row("GL", "2026-12-14T20:00:00Z", ts_utc="2026-12-14T21:00:00Z")
    ok = row("GK", "2026-12-14T20:00:00Z", ts_utc="2026-12-14T19:00:00Z")
    pend_a = row("GP", "2026-12-14T20:00:00Z", ts_utc="2026-12-14T19:00:00Z", ticker="KXNBASPREAD-GP-T1")
    pend_b = row("GP", "2026-12-14T20:00:00Z", ts_utc="2026-12-14T19:00:00Z", ticker="KXNBASPREAD-GP-T2", y=None)
    for now, expect in ((utc("2026-12-16T19:59:00Z"), ["NBA:GK"]), (utc("2026-12-16T20:00:00Z"), ["NBA:GK", "NBA:GP"])):
        pool = pl.Pool(True, now=now)
        for r in (inplay, late, ok, pend_a, pend_b):
            pool.add(r)
        assert [p[1] for p in pool.positioned()] == expect
        assert pool.stats["not_pre_game_or_ts_unparseable"] == 2


# ----------------------------------------------------------------------------------------------------------- Amendment 1: hockey (GG-2169)
def _nhl(tmp_path, rows, outcomes):
    d = tmp_path / "nhl"
    (d / "settled").mkdir(parents=True)
    quotes = [{k: v for k, v in r.items() if k != "y"} for r in rows]
    (d / "NHL_PUCK_LINE_T3.jsonl").write_text("".join(json.dumps(r) + "\n" for r in quotes))
    settled = [{"run_id": r["run_id"], "market_ticker": r["market_ticker"], "market_type": r["market_type"], "outcome": o,
                "start_time_utc": r["start_time_utc"]} for r, o in zip(rows, outcomes) if o is not None]
    (d / "settled" / "NHL_PUCK_LINE_T3.jsonl").write_text("".join(json.dumps(r) + "\n" for r in settled))
    return str(d)


def test_hockey_rows_enter_with_their_joined_result(tmp_path):
    start = "2026-12-15T00:00:00Z"
    rows = [row("H1", start, sport="NHL", ticker="KXNHLSPREAD-H1-A"), row("H2", start, sport="NHL", ticker="KXNHLSPREAD-H2-A")]
    nhl = _nhl(tmp_path, rows, [1, 0])
    base = write(tmp_path, [row("B1", start, y=1.0)])
    got = {g: net for _, g, _, _, net in pl.stream(base, pl.Pool(True, now=utc("2026-12-20T00:00:00Z")), nhl).positioned()}
    assert len(got) == 3
    want = {rr.game_id(r): rr.side_net({**r, "y": y}, "YES") for r, y in zip(rows, (1, 0))}
    assert all(got[g] == pytest.approx(v) for g, v in want.items())
    assert pl.do_counts(base, utc("2026-12-20T00:00:00Z"), nhl_dir=nhl)["per_family"]["NHL"]["games_with_position"] == 2


def test_a_hockey_game_with_no_result_waits_like_any_other(tmp_path):
    rows = [row("H1", "2026-12-15T00:00:00Z", sport="NHL", ticker="KXNHLSPREAD-H1-A"),
            row("H1", "2026-12-15T00:00:00Z", sport="NHL", ticker="KXNHLSPREAD-H1-B")]
    nhl, base = _nhl(tmp_path, rows, [1, None]), write(tmp_path, [])
    assert len(pl.stream(base, pl.Pool(True, now=utc("2026-12-16T00:00:00Z")), nhl).positioned()) == 0
    assert len(pl.stream(base, pl.Pool(True, now=utc("2026-12-18T00:00:00Z")), nhl).positioned()) == 1


def test_hockey_before_f_is_never_joined_or_scored(tmp_path):
    rows = [row("H0", "2026-12-13T23:59:00Z", sport="NHL", ticker="KXNHLSPREAD-H0-A")]
    pool = pl.stream(write(tmp_path, []), pl.Pool(True, now=utc("2026-12-20T00:00:00Z")), _nhl(tmp_path, rows, [1]))
    assert pool.positioned() == [] and pool.stats["before_F_dropped_unread"] == 1
