#!/usr/bin/env python3
"""W189.5: push each sport's game at the bottom and see which cells' decisions move (12_EXPLORATORY/push_189/SPEC.md).

    python3 scripts/push_test.py            # print every cell: moved, still, no answer or no part
    python3 scripts/push_test.py --write    # also commit that to PUSH_RESULT.json, which connection_map.py reads

One made-up game a sport (the engines' own test teams; no network, no data files) is built three times: as it is, pushed, and as it is with
another seed. Every cell a game_path part covers answers rows on all three. MOVED = its pick or lean differs between the game and the pushed
game by more than it differs between the two seeds. Nothing is graded on a result. No order of any kind."""
from __future__ import annotations

import json
import math
import os
import sys
import tempfile
import time
from contextlib import contextmanager
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT / "src", ROOT / "tests", ROOT):
    sys.path.insert(0, str(p))

from prediction_market_bot.decision_trees import game_path as GP  # noqa: E402

RESULT = ROOT / "12_EXPLORATORY/push_189/PUSH_RESULT.json"
SUFFIX = {"nba": "26DEC10BOSNYK", "nfl": "26DEC13ATLMIN", "nhl": "26DEC10COLTOR"}
TEAMS = {"nba": ("NYK", "BOS"), "nfl": ("MIN", "ATL"), "nhl": ("TOR", "COL")}          # (home, away)
VARIANTS = ("base", "pushed", "reseed")
BID, ASK = 0.48, 0.50
NOISE_FLOOR = 0.002                                                                   # dollars of edge
SWITCHES = ("PM_NBA_FOLLOW_PACE", "PM_NFL_TEAM_FOLLOW")


@contextmanager
def _env(**kw):
    old = {k: os.environ.get(k) for k in kw}
    os.environ.update(kw)
    try:
        yield
    finally:
        for k, v in old.items():
            os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)


# ------------------------------------------------------------------ the made-up games: each push goes in at the bottom
def _nba(pushed: bool, seed: int):
    import test_w160_2a_nba_board_draws as T
    from prediction_market_bot.nba_engine import follow_game as FG

    roster = T._roster()
    row, pace = dict(T.ROW, ppp_h=108.4, ppp_a=115.4), (99.0, 99.0, 99.0)
    if pushed:                                                                        # home shoots better, faster game, its first player plays more
        row.update(ppp_h=117.4, mu_poss=row["mu_poss"] * 1.06)
        pace = (99.0 * 1.06, 99.0, 99.0)
        roster = replace(roster, mpg=[roster.mpg[0] + 4.0] + list(roster.mpg[1:]))
    with _env(**{FG.PACE_SWITCH: "1"}):
        return T.B.build_game_draws(T._inp(row=row, seed=seed, usual_pts=(114, 114), pace=pace, home_roster=roster), T._model(n=20000))


def _nfl(pushed: bool, seed: int):
    import test_nfl_v3_players as T
    from prediction_market_bot.nfl_engine import draws_adapter as DA

    roster = T.roster()
    if pushed:                                                                        # home's first receiver and back are used more
        for entries in roster.by_key.values():                                        # roster() is new on every call
            for e in entries:
                if e["pid"] in ("p_wr1_h", "p_rb_h"):
                    e["rates"] = {k: v * (1.6 if k in ("REC", "RSHATT") else 1.0) for k, v in e["rates"].items()}
    margin, total = 2.0, 44.0
    with _env(**{DA.TEAM_FOLLOW_SWITCH: "1"}):
        g = DA.nfl_game_draws(T.cond(wind_mph=5, temp_f=60, precip_mm=0), margin, total, "MIN", "ATL", roster, "g", T.ASOF, n=10000, seed=seed,
                              stamps={"game_rating_margin": f"{margin + (5.0 if pushed else 0.0):g}"})
        return DA.team_follow(g, margin, total, (18.0, 21.0) if pushed else (23.0, 21.0))     # home scores above its usual by more


def _nhl(pushed: bool, seed: int):
    import test_w160_4a_nhl_player_layer as T

    row = T._row()
    if pushed:
        row["f5_h"] *= 1.1                                                            # home's even-strength goal rate
    d = T.B.emit_game_draws(T.FIT, row, game_id="TOR-COL-2026-12-10", as_of=T.AS_OF, features_as_of=T.FEAT, n=20000, seed=seed, snapshot_rows=T.SNAP)
    return T._lay(d, ev=(3, 1, 1, 0.0001) if pushed else (2, 1, 1, 0.0001))           # and its first skater plays more


BUILD = {"nba": _nba, "nfl": _nfl, "nhl": _nhl}
SEED = {"nba": 3, "nfl": 7, "nhl": 7}


def _renamed(g) -> dict:
    """Player keys as a listing spells them (side, "HAAA"), the same in every variant."""
    names: dict = {}
    for side, who in sorted({(k[0], k[1]) for k in g.players}):
        names[(side, who)] = f"{side[0].upper()}AA{chr(65 + sum(1 for s, _w in names if s == side))}"
    return {(s, names[(s, w)], st): v for (s, w, st), v in g.players.items()}


@lru_cache(maxsize=None)
def _made(sport: str) -> dict:
    """{variant: draws}, built once a run."""
    out = {}
    for v in VARIANTS:
        g = BUILD[sport](v == "pushed", SEED[sport] + (1000 if v == "reseed" else 0))
        out[v] = replace(g, game_id=f"{sport}:{SUFFIX[sport]}", sport=sport, players=_renamed(g), as_of=datetime(2026, 12, 10, 20, tzinfo=timezone.utc))
    return out


def games(sport: str, root: Path) -> dict:
    """Save the three variants under ``root``. {variant: draws}."""
    from prediction_market_bot.board_draws import store

    out = _made(sport)
    for v, g in out.items():
        store.save(str(root / v), g)
    return out


# ------------------------------------------------------------------ the rows a writer would hand the socket
def cells() -> list:
    from prediction_market_bot.c5_execution.market_type_registry import MARKET_TYPE_REGISTRY

    return sorted({(m.value, b.value) for (m, b), x in MARKET_TYPE_REGISTRY.items() if x.status.value in ("shadow", "active")})


def _series(market_type: str) -> str:
    from prediction_market_bot.c5_execution import market_type_registry as R

    return next((s for m, s in R._SERIES_TICKER_BY_MARKET_TYPE.items() if m.value == market_type), "")


def _tickers(sport: str, market_type: str, series: str, base) -> list:
    """(ticker, line, side) for one cell: enough strikes either side of the made-up game that a real price is in play."""
    from prediction_market_bot.board_draws import legs as L

    home, away = TEAMS[sport]
    ev = f"{series}-{SUFFIX[sport]}"
    kind = market_type[len(sport) + 1:]
    total = base.home + base.away
    if kind == "moneyline":
        return [(f"{ev}-{t}", 0.0, s) for t, s in ((home, "home"), (away, "away"))]
    if kind in ("spread", "puck_line", "run_line"):
        ns = (2,) if sport == "nhl" else (1, 4, 8)
        return [(f"{ev}-{t}{n}", float(n), s) for t, s in ((home, "home"), (away, "away")) for n in ns]
    if kind == "game_total":
        m = int(round(float(total.mean())))
        return [(f"{ev}-{m + d}", float(m + d), "home") for d in ((0, 1) if sport == "nhl" else (-6, 0, 6))]
    if kind == "team_total":
        out = []
        for t, s in ((home, "home"), (away, "away")):
            m = int(round(float(getattr(base, s).mean())))
            out += [(f"{ev}-{t}{n}", float(n), s) for n in ((max(m, 1), m + 1) if sport == "nhl" else (m - 3, m + 3))]
        return out
    out = []
    listed = {"nba": {"player_points": "points", "player_rebounds": "rebounds", "player_assists": "assists", "player_threes": "threes",
                      "player_pra": "points"},
              "nfl": {"player_anytime_td": "TD", "player_pass_yds": "PASSYDS", "player_rec_yds": "RECYDS", "player_receptions": "REC",
                      "player_rush_yds": "RSHYDS"},
              "nhl": {"player_points": "points", "player_goals": "goals", "player_assists": "assists", "goalie_saves": "saves"}}
    stat = listed[sport].get(kind)
    for (side, who, st), v in sorted(base.players.items()):
        if st != stat or not v.any():
            continue
        t = home if side == "home" else away
        x = sum(base.players[(side, who, s)] for s in ("points", "rebounds", "assists")) if kind == "player_pra" else v
        med = int(round(float(x.mean())))
        ns = (1,) if stat == "TD" else sorted({max(med, 1), max(med, 1) + 1})
        out += [(f"{ev}-{t}{who}1-{n}", float(n), side) for n in ns]
    assert all(L.parse_ticker(tk, "yes").reason is None for tk, _n, _s in out)
    return out


def rows_for(sport: str, market_type: str, band: str, base) -> list:
    """(row, line, side). Every field any writer adds: a row missing one would read as a cell standing still."""
    ts = (base.as_of + timedelta(hours=1)).isoformat()
    in_game = band.startswith(("T4", "T5"))
    common = {"sport": sport, "market_type": market_type, "band": band, "series_ticker": _series(market_type), "yes_bid": BID, "yes_ask": ASK,
              "mid": (BID + ASK) / 2, "ts_utc": ts, "ts": ts, "quote_fetched_at_utc": ts, "state_fetched_at_utc": ts, "play_wallclock_utc": None,
              "minutes_left_reg": 40, "strength": "EV", "score_h": 1, "score_a": 1, "horizon_hours_to_start": -1.0 if in_game else 3.0}
    if market_type.endswith("same_game_combo"):
        home, _ = TEAMS[sport]
        total = int(round(float((base.home + base.away).mean())))
        star = next(who for (side, who, st), v in sorted(base.players.items()) if side == "home" and st == "points")
        legs = {"ml": {"ticker": f"KXNBAGAME-{SUFFIX[sport]}-{home}", "side": "yes"},
                "over": {"ticker": f"KXNBATOTAL-{SUFFIX[sport]}-{total}", "side": "yes"},
                "star": {"ticker": f"KXNBAPTS-{SUFFIX[sport]}-{home}{star}1-20", "side": "yes"}}
        return [({**common, "market_ticker": f"COMBO-{a}-{b}", "legs": [legs[a], legs[b]]}, 0.0, "home")
                for a, b in (("ml", "over"), ("ml", "star"), ("over", "star"))]
    return [({**common, "market_ticker": tk}, line, side) for tk, line, side in _tickers(sport, market_type, common["series_ticker"], base)]


def _ctx(row, line: float, side: str, g, draws_root: Path) -> dict:
    """What a writer holds beside the row. ``reprice`` is the football live writer's: our win chance from the game's starting margin."""
    sign = 1.0 if side == "home" else -1.0
    return {"draws_root": draws_root, "prev_mid": row["mid"], "ledger_path": None, "now": row["ts_utc"], "score_before": (row["score_h"], row["score_a"]),
            "reprice": lambda start_margin: 0.5 * (1 + math.erf((sign * float(start_margin) - line) / (13.0 * math.sqrt(2))))}


# ------------------------------------------------------------------ the push
def answer(row, line, side, g, root: Path) -> dict:
    from prediction_market_bot.decision_trees import line_answers as LA

    old, LA.DRAWS = LA.DRAWS, root                    # a part that finds its own saved game finds this one
    try:
        return GP.decide(dict(row), _ctx(row, line, side, g, root), env={GP.SWITCH: "on"}).get(GP.KEY) or {}
    finally:
        LA.DRAWS = old


def _edge(d: dict) -> float:
    """The lean as one signed number of dollars: + toward YES. A change of pick, side or price is caught apart."""
    return float(d["lean"]["edge"] or 0.0)


def judge(answers: list) -> tuple:
    """(status, why) from [(base, pushed, reseed)] over a cell's rows."""
    priced = [(a, b, c) for a, b, c in answers if a.get("our_p") is not None]
    if not priced:
        why = next((a.get("no_price") for a, _b, _c in answers if a), None)
        return "no answer", why or "the part returned nothing for every row"
    moves = [(abs(_edge(b) - _edge(a)), abs(_edge(c) - _edge(a)), (a["pick"], a["lean"]["side"]) != (b.get("pick"), (b.get("lean") or {}).get("side")))
             for a, b, c in priced if b.get("our_p") is not None]
    if not moves:
        return "no answer", "priced on the game but not on the pushed game"
    noise = max(NOISE_FLOOR, max(n for _m, n, _f in moves))
    if max(m for m, _n, _f in moves) > noise:
        return "moved", ""
    return "still", f"largest change {max(m for m, _n, _f in moves):.4f}, two seeds of the same game differ by {noise:.4f}"


def push(todo: list | None = None, build=None) -> dict:
    """{"market_type|band": {"status", "why", "part"}} for every logging cell (or ``todo``)."""
    covered = GP.covered()
    out, built, rows, answers = {}, {}, {}, {}
    with tempfile.TemporaryDirectory() as tmp:
        for market_type, band in (todo if todo is not None else cells()):
            key, sport = f"{market_type}|{band}", market_type.split("_", 1)[0]
            if key not in covered:
                out[key] = {"status": "no part", "why": "no part of the game path covers this cell", "part": None}
                continue
            out[key] = {"status": "no answer", "why": "", "part": covered[key]}
            try:
                if sport not in built:
                    built[sport] = (build or games)(sport, Path(tmp) / sport)
                rows[key] = (sport, rows_for(sport, market_type, band, built[sport]["base"]))
            except Exception as e:  # noqa: BLE001 - one broken cell is named, the rest are still pushed
                out[key]["why"] = f"{type(e).__name__}: {e}"[:160]
        # one saved game at a time: line_answers holds one, so a sport's cells are all asked of one variant before the next is opened
        for sport in built:
            for v in VARIANTS:
                for key, (s, rs) in rows.items():
                    if s == sport:
                        answers.setdefault(key, []).append([answer(row, line, side, built[s][v], Path(tmp) / s / v) for row, line, side in rs])
        for key, got in answers.items():
            status, why = judge(list(zip(*got))) if got[0] else ("no answer", "no row could be made for this cell: push_test.py does not know its ticker")
            out[key].update(status=status, why=why)
    return {k: out[k] for k in sorted(out)}


def committed() -> dict:
    return json.loads(RESULT.read_text(encoding="utf-8")) if RESULT.exists() else {}  # ledger-read-ok: committed result


def server_read(root: Path = ROOT, hours: float = 48.0) -> dict:
    """{cell: [rows with game_decision, of those with a price of ours, latest ts]} from ledger lines written in the last ``hours``. Read-only,
    one line at a time. Prints no price and no outcome."""
    since = time.time() - hours * 3600
    out: dict = {}
    for top in ("exp_output", "data", "05_RESEARCH_EXPERIMENTS", "12_EXPLORATORY"):
        for path in sorted((root / top).rglob("*.jsonl")):
            if path.stat().st_mtime < since:
                continue
            with open(path, encoding="utf-8", errors="ignore") as f:  # ledger-read-ok: counts rows only
                for line in f:
                    if f'"{GP.KEY}"' not in line:
                        continue
                    try:
                        row = json.loads(line)
                        d, ts = row[GP.KEY], str(row.get("ts_utc") or row.get("ts") or "")
                        cell = f"nba_same_game_combo|{row.get('band')}" if d.get("part") == "combos" else GP.cell_of(row)
                    except (ValueError, KeyError, TypeError, AttributeError):
                        continue
                    if ts and ts < datetime.fromtimestamp(since, timezone.utc).isoformat()[:19]:
                        continue
                    got = out.setdefault(cell, [0, 0, ""])
                    got[0] += 1
                    got[1] += d.get("our_p") is not None
                    got[2] = max(got[2], ts)
    return out


def main(argv: list) -> int:
    if "--server-read" in argv:
        got = server_read()
        for cell, (rows, priced, latest) in sorted(got.items()):
            print(f"RUNNING|{cell}|{rows}|{priced}|{latest}")
        print(f"RUNNING_TOTAL|cells={len(got)}|rows={sum(v[0] for v in got.values())}")
        return 0
    t = time.time()
    got = push()
    for k, v in got.items():
        print(f"{v['status']:9} {k:42} {v['part'] or ''} {v['why']}")
    n = {s: sum(v["status"] == s for v in got.values()) for s in ("moved", "still", "no answer", "no part")}
    print(n, f"{time.time() - t:.1f} s")
    if "--write" in argv:
        RESULT.write_text(json.dumps(got, indent=1, sort_keys=True) + "\n", encoding="utf-8")  # ledger-read-ok: committed result
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
