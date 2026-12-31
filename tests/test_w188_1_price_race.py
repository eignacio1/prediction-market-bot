"""W188.1: the scorer pairs on one quote, counts what it cannot pair, keeps the seals and takes its two looks."""
import json
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "src")]

import price_race as PR  # noqa: E402
import results_back as RB  # noqa: E402

TS, LATE = "2026-12-28T23:00:00Z", "2026-12-28T23:30:00Z"
TIP = "2026-12-29T00:00:00Z"
GAME = "nba:26DEC28CLEBOS"
ML, SPREAD = "KXNBAGAME-26DEC28CLEBOS-BOS", "KXNBASPREAD-26DEC28CLEBOS-BOS3"
PROP = "KXNBAPTS-26DEC28CLEBOS-BOSJTATUM0-25"


def row(ticker, p, kind="ml", ts=TS, bid=0.5, ask=0.6, outcome=None, game=GAME, sport="nba"):
    r = {"ts": ts, "sport": sport, "ticker": ticker, "game_key": game, "leg": {"kind": kind}, "engine_p": p, "yes_bid": bid, "yes_ask": ask,
         "row_source": "board", "draws": {"as_of": "a", "inputs_stamp": {"tip_utc": TIP}}}
    if outcome is not None:
        r["outcome"] = outcome
    return r


def files(tmp_path, first, second, settled, own=()):
    exp = tmp_path / "exp_output"
    paths = PR.paths_beside(exp / "BOARD_CHALLENGER" / "BOARD_CHALLENGER.jsonl")
    for key, rows in (("ledger", first), ("second", second), ("settled", settled), ("own", own)):
        paths[key].parent.mkdir(parents=True, exist_ok=True)
        paths[key].write_text("".join(json.dumps(r) + "\n" for r in rows))
    box = tmp_path / "box.json"
    box.write_text(json.dumps({"1": {"date": "2026-12-28", "hdr": ["CLE:away:100", "BOS:home:110"], "box": {"players": [{
        "team": {"abbreviation": "BOS"}, "statistics": [{
            "keys": ["minutes", "points", "rebounds", "assists", "threePointFieldGoalsMade-threePointFieldGoalsAttempted"],
            "athletes": [{"athlete": {"displayName": "Jayson Tatum"}, "stats": ["36", "31", "8", "5", "4-9"]}]}]}]}}}))
    return paths, box


def score(tmp_path, paths, box, finals=None, out="out"):
    res = PR.run(**paths, box=box, finals={GAME: (10, 210)} if finals is None else finals, out=tmp_path / out)
    lines = [json.loads(x) for x in (tmp_path / out / "GAMES.jsonl").read_text().splitlines()]
    return res, lines


def test_pairs_one_quote_and_counts_the_rest(tmp_path):
    only_first, only_second = "KXNBATOTAL-26DEC28CLEBOS-220", "KXNBATEAMTOTAL-26DEC28CLEBOS-BOS110"
    first = [row(ML, 0.6), row(ML, 0.65, ts=LATE), row(only_first, 0.5, "total"), row(SPREAD, 0.4, "spread")]
    second = [row(ML, 0.8), row(only_second, 0.5, "team_total"), row(SPREAD, 0.4, "spread")]
    paths, box = files(tmp_path, first, second, [row(ML, 0.6, outcome=1.0), row(SPREAD, 0.4, "spread", outcome=1.0)])
    res, lines = score(tmp_path, paths, box)
    g = lines[0]
    assert (g["paired"], g["second_stale"]) == (1, 1)                       # the late first row has no second: the common one is scored
    assert (g["old"], g["new"], g["kalshi"]) == (16.0, 4.0, 20.25)
    assert g["unpaired"] == {"no_first_row": 1, "no_second_row": 1}
    assert "On the 1 markets Kalshi priced: old 16.00, new 4.00, Kalshi 20.25" in (tmp_path / "out" / "latest.md").read_text()
    assert res["spread_contracts_left_out"] == 1
    assert SPREAD not in (tmp_path / "out" / "ROWS_2026-12-28.jsonl").read_text()


def test_a_sealed_prop_is_scored_on_the_box_score_only(tmp_path):
    # the settled copy says NO and carries a quote; neither is read: Tatum scored 31, the line is 25 or more
    first, second = [row(PROP, 0.6, "player", bid=0.11, ask=0.13)], [row(PROP, 0.7, "player", bid=0.11, ask=0.13)]
    paths, box = files(tmp_path, first, second, [row(PROP, 0.6, "player", outcome=0.0, bid=0.11, ask=0.13)])
    _, lines = score(tmp_path, paths, box)
    assert (lines[0]["old"], lines[0]["new"], lines[0]["kalshi"], lines[0]["kalshi_markets"]) == (16.0, 9.0, None, 0)
    assert json.loads((tmp_path / "out" / "ROWS_2026-12-28.jsonl").read_text())["mid"] is None


def test_football_races_its_own_centre_not_the_market(tmp_path):
    t, key = "KXNFLGAME-27JAN10KCBUF-BUF", "nfl:27JAN10KCBUF"
    kw = dict(game=key, sport="nfl")
    own = [{"ticker": t, "ts": TS, "own_p": 0.9, "our_margin": 6.0}]
    paths, box = files(tmp_path, [row(t, 0.6, **kw)], [row(t, 0.6, **kw)], [row(t, 0.6, outcome=1.0, **kw)], own)
    _, lines = score(tmp_path, paths, box, finals={key: (7, 45)})
    assert (lines[0]["old"], lines[0]["new"]) == (16.0, 1.0)


def test_no_second_price_says_so_and_a_game_with_no_final_is_listed(tmp_path):
    paths, box = files(tmp_path, [row(ML, 0.6)], [], [])
    res, lines = score(tmp_path, paths, box, finals={})
    assert lines == []
    assert any("No second price" in n for n in res["notes"]) and any(GAME in n for n in res["notes"])
    assert "no second price to score" in (tmp_path / "out" / "latest.md").read_text()


def test_same_inputs_same_bytes_twice(tmp_path):
    paths, box = files(tmp_path, [row(ML, 0.6)], [row(ML, 0.8)], [row(ML, 0.6, outcome=1.0)])
    score(tmp_path, paths, box)
    before = {p.name: p.read_bytes() for p in (tmp_path / "out").iterdir()}
    score(tmp_path, paths, box)
    score(tmp_path, paths, box, out="fresh")
    assert before == {p.name: p.read_bytes() for p in (tmp_path / "out").iterdir()}
    assert before == {p.name: p.read_bytes() for p in (tmp_path / "fresh").iterdir()}


def fake(n, diff, number=None, per_day=8):
    return [{"game": f"nba:{i:03d}", "sport": "nba", "day": f"2027-01-{1 + i // per_day:02d}", "paired": 1,
             "diff": diff + (0.01 if i % 2 else -0.01), "number_diff": number} for i in range(n)]


def test_the_two_looks():
    looks: dict = {}
    assert PR.apply_looks("nba", fake(74, -1.0), looks)["word"] == "too early"
    assert PR.apply_looks("nba", fake(80, -1.0), {})["word"] == "closer"
    assert PR.apply_looks("nba", fake(80, -1.0, per_day=20), {})["word"] == "too early"        # 4 game days, not 10
    assert PR.apply_looks("nba", fake(80, -1.0, number=0.5), {})["word"] == "further"          # the game number is clearly worse
    flat = PR.apply_looks("nba", fake(80, 0.0), looks)
    assert flat["word"] == "too early" and len(looks["nba"]) == 1
    assert PR.apply_looks("nba", fake(90, -5.0), looks)["looks"] == flat["looks"]              # stored: nothing moves between looks
    assert PR.apply_looks("nba", fake(152, 0.0), looks)["word"] == "no difference shown"


def test_the_morning_job_says_nothing_until_a_second_price_exists(tmp_path, monkeypatch, capsys):
    monkeypatch.delenv("PM_BOARD_SECOND_PRICE", raising=False)
    ledger = tmp_path / "exp_output" / "BOARD_CHALLENGER" / "BOARD_CHALLENGER.jsonl"
    a = SimpleNamespace(box=str(tmp_path / "box.json"), nhl=str(tmp_path / "nhl"), out=str(tmp_path / "exp_output" / "LESSONS"), no_settle=True)
    RB.race_prices(a, ledger)
    assert capsys.readouterr().out == "" and not list(tmp_path.iterdir())
    monkeypatch.setenv("PM_BOARD_SECOND_PRICE", "on")
    RB.race_prices(a, ledger)
    out = capsys.readouterr().out
    assert "RACE_PAGE" in out and "ALARM" not in out
    assert "No second price" in (tmp_path / "exp_output" / "PRICE_RACE" / "latest.md").read_text()
