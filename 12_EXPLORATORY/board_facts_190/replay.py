"""One game a sport, moment by moment: every string priced without the news and with it, by the same stage (block 190.2). No order, no quote, no result scored.

Run from the repo root: ``PYTHONPATH=src /usr/bin/python3 12_EXPLORATORY/board_facts_190/replay.py`` (needs a parquet reader for the hockey rebuild).
Inputs under ``_raw/`` (not in git): the three feeds ``pull.py`` saved, and copies of the two saved games. Writes ``replay.json``.
PLANTED facts are made up, to show the wiring, and are marked so in every output. REAL facts are read from the feed."""
from __future__ import annotations

import json
import resource
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

from prediction_market_bot.board_draws import store
from prediction_market_bot.c1_signal_ingestion import kalshi_live as K
from prediction_market_bot.decision_trees.game_board import facts as F
from prediction_market_bot.decision_trees.game_path import inplay as IP
from prediction_market_bot.nfl_engine import game_rating as GR

HERE = Path(__file__).resolve().parent
RAW, DRAWS = HERE / "_raw", HERE / "_raw" / "draws"


def iso(epoch: float) -> str:
    return datetime.fromtimestamp(epoch, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def names(game, stat: str, side: str, top: int = 4) -> list:
    got = sorted(((float(np.mean(v)), k) for (s, k, st), v in game.players.items() if s == side and st == stat), reverse=True)
    return [(k, m) for m, k in got[:top]]


def price(row: dict, ctx: dict) -> dict:
    return F.update(row, {}, ctx)


def run(sport: str, moments: list, tickers: list, plain: dict, told: list, out: dict) -> None:
    """``told`` is [(news item, label)]. ``plain`` is the ctx without news; the same ctx with news is the other answer."""
    moved: dict = {}
    n = early = bad_early = flips = 0
    flipped, why = [], {}
    t0 = time.time()
    for label, base_row, extra in moments:
        news = [item for item, when in told if when(label)]
        for ticker, family in tickers:
            row = {**base_row, "market_ticker": ticker, "market_type": f"{sport}_{family}", "band": "T4-FLOW"}
            a, b = price(row, {**plain, **extra, "news": []}), price(row, {**plain, **extra, "news": [item for item, _ in told if item.get("known_at")
                                                                                                      or news and item in news]})
            n += 1
            pa, pb = a.get("our_p"), b.get("our_p")
            if not news:
                early += 1
                bad_early += pa != pb
                continue
            if pb is None:
                why[b.get("no_price") or "no saved price here"] = why.get(b.get("no_price") or "no saved price here", 0) + 1
                continue
            if pa is None:
                continue
            gap = abs(pb - pa)
            if gap > 0.0005:
                m = moved.setdefault(ticker, {"n": 0, "max": 0.0})
                m["n"] += 1
                if gap > m["max"]:
                    m.update(max=round(gap, 4), at=list(label), without=pa, with_=pb)
                if (pa - 0.5) * (pb - 0.5) < 0:
                    flips += 1
                    flipped.append([ticker, list(label), pa, pb])
    last = price({**moments[-1][1], "market_ticker": tickers[0][0], "band": "T4-FLOW"}, {**plain, **moments[-1][2], "news": [i for i, _ in told]})
    out[sport] = {"moments": len(moments), "strings": len(tickers), "answers": n, "before_any_fact": early, "changed_before_a_fact_was_known": bad_early,
                  "strings_moved": len(moved), "biggest": dict(sorted(moved.items(), key=lambda kv: -kv[1]["max"])[:12]), "side_of_50_turned": flips,
                  "turned_examples": flipped[:6], "not_priced_after_a_fact": why, "facts_on_the_last_string": last["facts"],
                  "told": [item for item, _ in told], "seconds": round(time.time() - t0, 1)}


def nba(out: dict) -> None:
    feed = json.loads((RAW / "NBA_26DEC28CLEBOS.json").read_text())
    key = "26DEC28CLEBOS"
    game = store.load(str(DRAWS), f"nba:{key}")
    events = sorted((e for p in feed["stats"]["pbp"]["periods"] for e in [{**x, "period": p["period_number"]} for x in p["events"]] if e.get("wall_clock")),
                    key=lambda e: e["wall_clock"])
    moments, seen = [], set()
    for e in events:
        m, _, s = str(e.get("clock") or "").partition(":")
        if not s or e["period"] > 4:
            continue
        left = (4 - e["period"]) * 720 + int(float(m)) * 60 + int(float(s))
        minute = (2880 - left) // 60
        if minute in seen:
            continue
        seen.add(minute)
        at = e["wall_clock"]
        state = F.feed_from_plays(feed["stats"], "BOS", "CLE", feed["home_id"], at, iso(at))
        row = {"ts_utc": iso(at), "state_fetched_at_utc": iso(at), "home": "BOS", "away": "CLE", "period": e["period"], "secs_left_reg": left,
               "score_h": state["score"][0], "score_a": state["score"][1]}
        moments.append([(minute, e["period"], left), row, {"feed": state}])
    # PLANTED: Tatum leaves at the middle of the second quarter. His counts stop there.
    hurt = next(m for m in moments if m[0][2] <= 1800)
    frozen = dict(hurt[2]["feed"]["banked"].get("JTATUM", {}))
    for m in moments:
        if m[0][0] >= hurt[0][0]:
            m[2] = {"feed": {**m[2]["feed"], "banked": {**m[2]["feed"]["banked"], "JTATUM": frozen}}}
    news = {"kind": "left", "team": "BOS", "player": "J.Tatum", "known_at": hurt[1]["ts_utc"], "source": "PLANTED"}
    base = "KXNBA{}-" + key + "-"
    tickers = [(base.format("GAME") + "BOS", "moneyline")]
    tickers += [(base.format("SPREAD") + f"BOS{i}", "spread") for i in range(1, 26, 2)]
    tickers += [(base.format("SPREAD") + f"CLE{i}", "spread") for i in (1, 5, 9)]
    tickers += [(base.format("TOTAL") + str(t), "game_total") for t in range(210, 251, 5)]
    tickers += [(base.format("TEAMTOTAL") + f"{c}{t}", "team_total") for c in ("BOS", "CLE") for t in (105, 111, 117, 123)]
    series = {"points": "PTS", "rebounds": "REB", "assists": "AST", "threes": "3PT"}
    for stat, code in series.items():
        for side, team in (("home", "BOS"), ("away", "CLE")):
            for k, mean in names(game, stat, side, 3 if side == "home" else 1):
                line = max(int(mean), 1)
                tickers.append((base.format(code) + f"{team}{k}0-{line}", f"player_{stat}"))
    run("nba", moments, tickers, {"draws_root": DRAWS, "now": moments[-1][1]["ts_utc"]}, [(news, lambda lab: lab[0] >= hurt[0][0])], out)


def nhl(out: dict) -> None:
    feed = json.loads((RAW / "NHL_26DEC28EDMWSH.json").read_text())
    key = "26DEC28EDMWSH"
    plays = K.parse_plays(feed["stats"], "NHL")
    tip = datetime(2026, 12, 29, 0, 0, tzinfo=timezone.utc)
    moments, pulled = [], False
    marks = sorted({(p.period, int(p.clock_s // 60)) for p in plays if p.period <= 3}, key=lambda x: (x[0], -x[1]))
    extra = [(p.period, p.clock_s) for p in plays if "pulled" in p.description or "back on ice" in p.description]
    at = sorted([(per, m * 60.0 + 30) for per, m in marks] + [(per, c - 0.5) for per, c in extra], key=lambda x: (x[0], -x[1]))
    for period, clock in at:
        upto = [p for p in plays if p.period < period or p.period == period and p.clock_s >= clock]
        if not upto:
            continue
        pulls = [p for p in upto if "pulled" in p.description or "back on ice" in p.description]
        pulled = bool(pulls) and "pulled" in pulls[-1].description          # EDM is the visitor: an empty AWAY net
        left = ((3 - period) * 1200 + clock) / 60.0
        when = tip + timedelta(minutes=(60 - left) * 2.4)                   # the feed carries no clock time: placed, not read
        row = {"ts_utc": iso(when.timestamp()), "state_fetched_at_utc": iso(when.timestamp()), "home": "WSH", "away": "EDM", "period": period,
               "minutes_left_reg": round(left, 2), "strength": "A_EN" if pulled else "EV", "score_h": upto[-1].home_score, "score_a": upto[-1].away_score}
        moments.append([(round(60 - left, 1), period, row["strength"]), row, {}])
    goalie = {"kind": "goalie", "team": "EDM", "player": "Tristan Jarry", "by": "Connor Ingram", "known_at": None, "source": "PLANTED"}
    skater = {"kind": "left", "team": "EDM", "player": "Leon Draisaitl", "known_at": None, "source": "PLANTED"}
    base = "KXNHL{}-" + key + "-"
    tickers = [(base.format("GAME") + "WSH", "moneyline"), (base.format("GAME") + "EDM", "moneyline")]
    tickers += [(base.format("SPREAD") + f"{c}{i}", "spread") for c in ("WSH", "EDM") for i in (1, 2, 3)]
    tickers += [(base.format("TOTAL") + str(t), "game_total") for t in range(4, 10)]
    run("nhl", moments, tickers, {"draws_root": DRAWS, "reconstruction": True, "now": iso((tip + timedelta(hours=3)).timestamp())},
        [(goalie, lambda lab: lab[0] >= 30), (skater, lambda lab: lab[0] >= 30)], out)


def nfl(out: dict) -> None:
    feed = json.loads((RAW / "NFL_26DEC27CARPIT.json").read_text())
    key = "26DEC27CARPIT"
    plays = sorted((p for p in K.parse_plays(feed["stats"], "NFL") if p.wall_clock and p.period <= 4), key=lambda p: p.wall_clock)
    kickoff = datetime(2026, 12, 27, 18, 0, tzinfo=timezone.utc)
    got = GR.rating_for("PIT", "CAR", kickoff - timedelta(hours=1))
    start = {"start": got["margin"], "p_home": IP.nfl_p_home(got["margin"]) if hasattr(IP, "nfl_p_home") else 0.5, "model_id": "nfl game rating",
             "as_of": got["built"], "n": 0}
    moments, seen = [], set()
    for p in plays:
        left = (4 - p.period) * 900 + int(p.clock_s)
        minute = (3600 - left) // 60
        if minute in seen:
            continue
        seen.add(minute)
        row = {"ts_utc": iso(p.wall_clock), "state_fetched_at_utc": iso(p.wall_clock), "home": "PIT", "away": "CAR", "period": p.period,
               "secs_left_reg": left, "score_h": p.home_score, "score_a": p.away_score, "possession": None, "down": None, "yards_to_endzone": None,
               "pregame_total": got["total"]}
        moments.append([(minute, p.period, left), row, {}])
    allar = next(p for p in plays if "D.Allar" in p.description)
    real = {"kind": "qb", "team": "PIT", "player": "Will Howard", "by": "Drew Allar", "known_at": iso(allar.wall_clock), "source": "play feed"}
    hurt = next(m for m in moments if m[0][2] <= 2250)
    planted = {"kind": "qb", "team": "CAR", "player": "Bryce Young", "by": "Andy Dalton", "known_at": hurt[1]["ts_utc"], "source": "PLANTED"}
    base = "KXNFL{}-" + key + "-"
    tickers = [(base.format("GAME") + "PIT", "moneyline"), (base.format("GAME") + "CAR", "moneyline")]
    tickers += [(base.format("SPREAD") + f"{c}{i}", "spread") for c in ("PIT", "CAR") for i in (1, 3, 7, 10)]
    tickers += [(base.format("TOTAL") + str(t), "game_total") for t in (33, 37, 41, 45, 49)]
    tickers += [(base.format("TEAMTOTAL") + f"{c}{t}", "team_total") for c in ("PIT", "CAR") for t in (17, 21, 24)]
    plain = {"draws_root": DRAWS, "start": start, "now": moments[-1][1]["ts_utc"]}
    run("nfl", moments, tickers, plain, [(planted, lambda lab: lab[0] >= hurt[0][0]), (real, lambda lab: moments and lab[2] <= (4 - allar.period) * 900
                                                                                       + int(allar.clock_s))], out)
    out["nfl"]["start_margin_home"] = round(got["margin"], 2)
    for name, item in (("planted", planted), ("real", real)):
        out["nfl"][f"{name}_shift_points_to_the_team"] = F.qb_shift(item, None)


if __name__ == "__main__":
    out: dict = {}
    for sport in (sys.argv[1:] or ["nba", "nhl", "nfl"]):
        {"nba": nba, "nhl": nhl, "nfl": nfl}[sport](out)
    out["peak_memory_mb"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1024 * 1024 if sys.platform == "darwin" else 1024))
    (HERE / "replay.json").write_text(json.dumps(out, indent=1, default=str) + "\n")
    for sport in ("nba", "nhl", "nfl"):
        if sport in out:
            v = out[sport]
            print(sport, {k: v[k] for k in ("moments", "strings", "answers", "changed_before_a_fact_was_known", "strings_moved", "side_of_50_turned",
                                           "not_priced_after_a_fact", "seconds")})
    print("peak MB", out["peak_memory_mb"])
