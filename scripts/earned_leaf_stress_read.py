#!/usr/bin/env python3
"""READ-ONLY, DESCRIPTIVE (W148.4 / PROOF P3): what the earned leaf's +0.0750 rests on. Not a test, not a second look.

Leaf L|NFL|NFL_SPREAD|T3|4|down, arm RIDE, frozen look 2026-12-05T08:50Z: +0.0750 [+0.0448, +0.1041], 39 games, 116 rows. The archive
closing line (W147.3) shows no drift toward the position, so the return is settlement. This script says how concentrated it is.
It never re-scores the look, never edits a PREREG, LOOKS.json or the frozen map, and prints no p-value: every interval is a
game-clustered 90% bootstrap (retro_route.boot_ci, the look's own seed 111) read as a description.

  A  the look's own rows (start < earned_leaf.LOOK_CUT; no decay-watch row), re-derived and reconciled to the recorded look, then cut:
     leave-one-week-out, leave-one-team-out, favourite price bin, backed team home / away, size of the move, the top 5 games' share,
     and the win rate against the price paid.
  B  placebos with the same rule (favoured side >= 80c, YES mid fell >= 0.5c) on rows the look did not use. Forward rows only from
     games that started before PLACEBO_END (LEAF-MAP-V2-FWD's forward start); never a row of a LEAF-MAP-FWD leaf that has no recorded
     look (that first look is still to come, reading it would be a peek); the earned leaf's own rows never; plus the look-back corpus
     (games before the LEAF-MAP-FWD freeze).
  C  counts only: the favoured side of the leaf's rows from the freeze to the look.

Streams exp_output/PREGAME_SHADOW/settled/<SPORT>*.jsonl twice per sport (pass 1 keeps the tickers that ever quote a favoured side
>= 80c; pass 2 keeps only their rows), holds compact tuples, caps stored rows and says so when the cap trips. Reports its own peak RSS.
Python 3.9-safe (the box). Run it outside 16Z-04Z. `--render <result.json>` turns a saved result into STRESS_W148_4.md.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import resource
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
from prediction_market_bot import io_jsonl  # noqa: E402
from prediction_market_bot.quant import earned_leaf as el  # noqa: E402
from prediction_market_bot.quant import leaf_map_forward as lmf  # noqa: E402
from prediction_market_bot.quant import retro_route as rr  # noqa: E402
from prediction_market_bot.timeparse import parse_ts  # noqa: E402

MAP = REPO / "src" / "prediction_market_bot" / "decision_trees" / "leaf_map.json"
LOOKS = REPO / "12_EXPLORATORY" / "retro_route" / "LEAF_MAP_FORWARD_LOOKS.json"
RSS_BOUND_MB = 60.0
MAX_STORED_ROWS = 150000            # ~45 MB of compact tuples; a family that trips it is reported "not read", never partial
PLACEBO_END = datetime(2026, 12, 4, 15, 5, 40, tzinfo=timezone.utc)   # LEAF-MAP-V2-FWD's forward start
MIN_GAMES_FOR_INTERVAL = 5
FAV_BIN_EDGES = ((0.80, 0.85, "80-85c"), (0.85, 0.90, "85-90c"), (0.90, 1.01, "90c+"))
MOVE_BIN_EDGES = ((0.005, 0.01, "0.5-1c"), (0.01, 0.02, "1-2c"), (0.02, 9.0, "2c+"))   # |YES mid move|, declared here before any read
# (sport, market_type, band): the placebo cells, in the block's order. The band is the horizon bucket of the row.
PLACEBO_CELLS = (("NFL", "NFL_SPREAD", "T2"), ("NFL", "NFL_SPREAD", "T4"), ("NFL", "NFL_GAME_TOTAL", "T3"),
                 ("NFL", "NFL_TEAM_TOTAL", "T3"), ("NBA", "NBA_SPREAD", "T3"), ("NHL", "NHL_PUCK_LINE", "T3"))
SAME_CELL_LOOKBACK = ("NFL", "NFL_SPREAD", "T3")   # the leaf's own cell on games before the freeze (the map was fit on part of it)

KALSHI_NFL = {"ARI", "ATL", "BAL", "BUF", "CAR", "CHI", "CIN", "CLE", "DAL", "DEN", "DET", "GB", "HOU", "IND", "JAC", "KC", "LAR", "LAC",
              "LV", "MIA", "MIN", "NE", "NO", "NYG", "NYJ", "PHI", "PIT", "SEA", "SF", "TB", "TEN", "WAS"}
_EVENT = re.compile(r"^KXNFL[A-Z]+-(\d{2})([A-Z]{3})(\d{2})([A-Z]+)$")
_SUFFIX = re.compile(r"^([A-Z]+?)?(\d+)$")


# ------------------------------------------------------------------ pure pieces (fixtures test these)
def parse_nfl_ticker(ticker: str):
    """'KXNFLSPREAD-26OCT04DENSF-SF8' -> {away, home, strike_team} (repo convention: the event code is AWAY + HOME), or None.
    Same rule as pregame_shadow.nfl_forecaster.parse_market_ticker without its pandas import (a test pins the two equal)."""
    if "-" not in ticker:
        return None
    event, suffix = ticker.rsplit("-", 1)
    m = _EVENT.match(event)
    if not m:
        return None
    teams = m.group(4)
    away = home = None
    for i in (2, 3):
        if teams[:i] in KALSHI_NFL and teams[i:] in KALSHI_NFL:
            away, home = teams[:i], teams[i:]
            break
    if away is None:
        return None
    s = _SUFFIX.match(suffix)
    if not s or not s.group(1) or s.group(1) not in KALSHI_NFL:
        return None
    return {"away": away, "home": home, "strike_team": s.group(1)}


def backed_team(r: dict):
    """(team the RIDE side backs, its home/away) for an NFL spread row. YES on 'S wins by over k' backs S; NO backs the other team."""
    p = parse_nfl_ticker(r["market_ticker"])
    if p is None:
        return None, "unparsed"
    other = p["home"] if p["strike_team"] == p["away"] else p["away"] if p["strike_team"] == p["home"] else None
    if other is None:
        return None, "unparsed"
    team = p["strike_team"] if el.ride_side(r) == "YES" else other
    return team, "home" if team == p["home"] else "away"


def game_teams(r: dict):
    p = parse_nfl_ticker(r["market_ticker"])
    return None if p is None else (p["away"], p["home"])


def by_game(rows):
    out = defaultdict(list)
    for r in rows:
        out[rr.game_id(r)].append(el.ride_net(r))
    return out


def summarize(rows, ci: bool = True) -> dict:
    """Descriptive summary of RIDE net per contract: games, rows, row-pooled mean, game-clustered 90% bootstrap (look's seed), win rate,
    mean price paid. No p-value. The interval is withheld below MIN_GAMES_FOR_INTERVAL games (a 90% interval on 3 games says nothing)."""
    g = by_game(rows)
    if not g:
        return {"games": 0, "rows": 0}
    nets = [x for v in g.values() for x in v]
    out = {"games": len(g), "rows": len(nets), "mean": round(sum(nets) / len(nets), 4),
           "win_rate": round(sum(1 for x in nets if x > 0) / len(nets), 3),
           "mean_price_paid": round(sum(el.entry_price(r) for r in rows) / len(rows), 4)}
    if ci and len(g) >= MIN_GAMES_FOR_INTERVAL:
        _m, lo, hi, _p = rr.boot_ci(g, n=lmf.BOOT_N, seed=lmf.BOOT_SEED, alpha=lmf.ALPHA)
        out["lo90"], out["hi90"] = round(lo, 4), round(hi, 4)
    elif ci:
        out["interval"] = "withheld: fewer than %d games" % MIN_GAMES_FOR_INTERVAL
    return out


def _bin_label(v: float, edges) -> str:
    for lo, hi, lab in edges:
        if lo <= v < hi:
            return lab
    return "other"


def leave_one_out(rows, key) -> dict:
    """Mean after dropping every game that carries group `key(row)` (a row may belong to several groups: key returns a list).
    -> {min: {group, mean, games, rows}, all: [...]} sorted ascending by mean. Each entry carries its remaining game count."""
    groups = defaultdict(set)
    for r in rows:
        for k in key(r):
            groups[k].add(rr.game_id(r))
    out = []
    for k, games in groups.items():
        rest = [r for r in rows if rr.game_id(r) not in games]
        if not rest:
            out.append({"group": str(k), "dropped_games": len(games), "games": 0, "rows": 0, "mean": None})
            continue
        s = summarize(rest, ci=False)
        out.append({"group": str(k), "dropped_games": len(games), "games": s["games"], "rows": s["rows"], "mean": s["mean"]})
    out.sort(key=lambda d: (d["mean"] is None, d["mean"] if d["mean"] is not None else 0.0, d["group"]))
    scored = [d for d in out if d["mean"] is not None]
    return {"groups": len(out), "min": scored[0] if scored else None, "max": scored[-1] if scored else None, "all": out}


def cut_table(rows, label_of) -> dict:
    groups = defaultdict(list)
    for r in rows:
        groups[label_of(r)].append(r)
    return {k: summarize(v) for k, v in sorted(groups.items())}


def concentration(rows, top: int = 5) -> dict:
    """The top `top` games' share of the total net, and the mean without them. Share = their summed net over the whole summed net."""
    g = by_game(rows)
    if not g:
        return {}
    tot = sum(sum(v) for v in g.values())
    ranked = sorted(g, key=lambda k: -sum(g[k]))
    topg = ranked[:top]
    rest = [r for r in rows if rr.game_id(r) not in set(topg)]
    nets = [x for v in g.values() for x in v]
    losers = [x for x in nets if x <= 0]
    return {"total_net": round(tot, 4), "top_games": [{"game": k, "rows": len(g[k]), "net": round(sum(g[k]), 4)} for k in topg],
            "top_share_of_total": None if tot == 0 else round(sum(sum(g[k]) for k in topg) / tot, 3),
            "top_share_of_games": round(len(topg) / len(g), 3), "without_top": summarize(rest) if rest else {"games": 0, "rows": 0},
            "winning_rows": len(nets) - len(losers), "losing_rows": len(losers),
            "losing_games": sum(1 for v in g.values() if any(x <= 0 for x in v)),
            "avg_win": round(sum(x for x in nets if x > 0) / max(len(nets) - len(losers), 1), 4),
            "avg_loss": round(sum(losers) / len(losers), 4) if losers else None,
            "sum_losses": round(sum(losers), 4)}


def stress(rows) -> dict:
    """Section A on the look's own rows."""
    weeks = lambda r: [el.week_index(el.start(r))]                       # noqa: E731
    teams = lambda r: list(game_teams(r) or ["unparsed"])                # noqa: E731
    return {
        "all": summarize(rows),
        "distinct_tickers": len({r["market_ticker"] for r in rows}),
        "leave_one_week_out": leave_one_out(rows, weeks),
        "leave_one_team_out": leave_one_out(rows, teams),
        "by_favourite_price": cut_table(rows, lambda r: _bin_label(rr.fav_price(r), FAV_BIN_EDGES)),
        "by_backed_team_home_away": cut_table(rows, lambda r: backed_team(r)[1]),
        "by_side": cut_table(rows, el.ride_side),
        "by_size_of_move": cut_table(rows, lambda r: _bin_label(abs(float(r["move"])), MOVE_BIN_EDGES)),
        "by_week": cut_table(rows, lambda r: "wk%d" % el.week_index(el.start(r))),
        "concentration": concentration(rows),
        "win_rate_vs_price": {"win_rate": summarize(rows, ci=False).get("win_rate"), "mean_price_paid": summarize(rows, ci=False).get("mean_price_paid"),
                              "reading": "RIDE buys at the taker touch and holds to settlement: it wins when the win rate beats the price paid by more than the fee"},
    }


def side_tally(rows) -> dict:
    """Counts only: the favoured side of each row (NO / YES) and the favourite-price bin."""
    return {"rows": len(rows), "games": len({rr.game_id(r) for r in rows}),
            "by_side": {s: sum(1 for r in rows if el.ride_side(r) == s) for s in ("NO", "YES")},
            "by_favourite_price": {k: sum(1 for r in rows if _bin_label(rr.fav_price(r), FAV_BIN_EDGES) == k) for _, _, k in FAV_BIN_EDGES},
            "by_week": {"wk%d" % w: n for w, n in sorted(_count(el.week_index(el.start(r)) for r in rows).items())}}


def _count(it) -> dict:
    d: dict = defaultdict(int)
    for x in it:
        d[x] += 1
    return d


# ------------------------------------------------------------------ streaming
FIELDS = lmf.REQUIRED
I_TK, I_RUN, I_EV, I_MID, I_BID, I_ASK, I_Y, I_TS, I_ST, I_BAND = range(10)


def _files(directory: Path, sport: str):
    for pat in (sport + "*.jsonl", "*.jsonl"):
        names = {str(p) for p in io_jsonl.ledger_files(directory, pat)} | set(io_jsonl.jsonl_files(directory, pat))
        if names:
            return sorted(names)
    return []


def stream(settled: Path, sport: str, mts, stats: dict):
    intern = sys.intern
    for f in _files(settled, sport):
        for r in io_jsonl.iter_ledger_rows(f):
            stats["lines"] = stats.get("lines", 0) + 1
            if not isinstance(r, dict) or r.get("sport") != sport or r.get("market_type") not in mts:
                continue
            if any(r.get(k) is None for k in FIELDS):
                stats["missing_field"] = stats.get("missing_field", 0) + 1
                continue
            yield (intern(str(r["market_ticker"])), intern(str(r["run_id"])), intern(str(r["event_ticker"])), float(r["mid"]),
                   float(r["yes_bid"]), float(r["yes_ask"]), float(r["y"]), intern(str(r["ts_utc"])), intern(str(r["start_time_utc"])),
                   intern(str(r["band"])), intern(str(r["market_type"])))


class _Starts:
    """start_time_utc string -> datetime (parsed once per distinct string)."""

    def __init__(self):
        self.c: dict = {}

    def get(self, s: str):
        v = self.c.get(s)
        if v is None:
            v = self.c[s] = parse_ts(s)
        return v


def collect(make_stream, cutoff: datetime, stats: dict, max_rows: int = MAX_STORED_ROWS) -> dict:
    """Candidate leaf-rule rows (favoured side >= 80c, YES mid down >= 0.5c) of every band, per market type: {mt: [row dicts]}.
    `make_stream()` is called twice (a generator factory). Rows are retro_route.dedupe's: a two-sided uncrossed quote, one per
    (ticker, run_id), first seen wins; move = mid minus the ticker's previous row (any band) in ts order. Only games that started
    before `cutoff` are read. Lossless prefilter: a candidate's ticker has a row with fav >= 0.8, so other tickers are never stored.
    Over the row cap the result is {'truncated': True} (never partial)."""
    starts = _Starts()
    hi: set = set()
    for t in make_stream():
        st = starts.get(t[I_ST])
        if st is None or st >= cutoff or not (0.0 < t[I_BID] < t[I_ASK] < 1.0):
            continue
        if t[I_MID] >= 0.8 or t[I_MID] <= 0.2:
            hi.add(t[I_TK])
    by_ticker: dict = {}
    stored = 0
    for t in make_stream():
        if t[I_TK] not in hi or not (0.0 < t[I_BID] < t[I_ASK] < 1.0):
            continue
        st = starts.get(t[I_ST])
        if st is None or st >= cutoff:
            continue
        d = by_ticker.setdefault(t[I_TK], {})
        if t[I_RUN] not in d:
            d[t[I_RUN]] = t
            stored += 1
            if stored > max_rows:
                stats["truncated_at_rows"] = max_rows
                return {"truncated": True}
    out: dict = defaultdict(list)
    for tk in list(by_ticker):
        rows = sorted(by_ticker.pop(tk).values(), key=lambda t: t[I_TS])
        prev = None
        for t in rows:
            move = None if prev is None else t[I_MID] - prev
            prev = t[I_MID]
            if move is None:
                continue
            r = {"sport": None, "market_type": t[10], "band": t[I_BAND], "market_ticker": t[I_TK], "run_id": t[I_RUN], "event_ticker": t[I_EV],
                 "mid": t[I_MID], "yes_bid": t[I_BID], "yes_ask": t[I_ASK], "y": t[I_Y], "ts_utc": t[I_TS], "start_time_utc": t[I_ST], "move": move}
            key = ("X", r["market_type"], r["band"], rr._bin(rr.fav_price(r)), rr.move_bin(r))
            if key[3] == 4 and key[4] == "down":
                out[t[10]].append(r)
    return dict(out)


def placebo_rows(cands, sport: str, mt: str, band: str, protected: set, own_leaf: str, freeze: datetime, end: datetime):
    """-> (forward unused rows, look-back rows, excluded counts) for one cell. `protected` = leaf ids of LEAF-MAP-FWD tests with no
    recorded look. A row in a protected leaf, or in the earned leaf itself, is never read (that is the peek the block forbids)."""
    fwd, back, ex_prot, ex_own = [], [], 0, 0
    for r in cands.get(mt, []):
        if r["band"] != band:
            continue
        r = dict(r, sport=sport)
        st = el.start(r)
        if st < freeze:
            back.append(r)
            continue
        if st >= end:
            continue
        lid = lmf.leaf_id(r)
        if lid == own_leaf:
            ex_own += 1
        elif lid in protected:
            ex_prot += 1
        else:
            fwd.append(r)
    return fwd, back, {"rows_in_protected_leaves": ex_prot, "rows_in_the_earned_leaf": ex_own}


def protected_leaves(doc: dict, looks: dict) -> set:
    """LEAF-MAP-FWD leaves that are tests (routed, not thin) and have no recorded look: their first look is still to come."""
    return {lid for lid in lmf.routed_leaves(doc) if ("L|" + lid) not in looks}


# ------------------------------------------------------------------ the run
def peak_rss_mb() -> float:
    try:
        with open("/proc/self/status", "r", encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("VmHWM:"):
                    return round(int(line.split()[1]) / 1024.0, 1)
    except (OSError, ValueError, IndexError):
        pass
    v = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return round(v / (1024.0 * 1024.0 if sys.platform == "darwin" else 1024.0), 1)


def run(settled: Path, looks_path: Path, map_path: Path, now: datetime, max_rows: int = MAX_STORED_ROWS) -> dict:
    sha = lmf.verify_map(str(map_path))
    with open(looks_path, "r", encoding="utf-8") as fh:
        looks = json.load(fh)["looks"]  # ledger-read-ok: the looks file, at most 116 small entries
    with open(map_path, "r", encoding="utf-8") as fh:
        doc = json.load(fh)  # ledger-read-ok: the frozen leaf map (~100 KB JSON), not a ledger
    look = looks[el.TEST_ID]
    protected = protected_leaves(doc, looks)
    stats: dict = {}
    families: dict = defaultdict(set)
    for sport, mt, _band in PLACEBO_CELLS + (SAME_CELL_LOOKBACK,) + (("NFL", el.MARKET_TYPE, "T3"),):
        families[sport].add(mt)
    cands: dict = {}
    for sport in sorted(families):
        mts = families[sport]
        st: dict = {}
        res = collect(lambda: stream(settled, sport, mts, st), el.LOOK_CUT if sport == "NFL" else PLACEBO_END, st, max_rows)
        stats[sport] = st
        cands[sport] = res
    out = {"as_of_utc": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "label": "DESCRIPTIVE - not a test", "leaf": el.TEST_ID, "arm": el.ARM,
           "map_sha256": sha[:12] + " (matches frozen)", "look": {k: look.get(k) for k in ("mean", "lo90", "hi90", "games_with_position", "rows", "scored_at")},
           "stream": stats, "protected_leaves_without_a_look": len(protected)}
    nfl = cands.get("NFL", {})
    if nfl.get("truncated"):
        out["A"] = {"not_read": "row cap tripped on NFL"}
    else:
        leaf_all = []
        for r in nfl.get(el.MARKET_TYPE, []):
            r = dict(r, sport="NFL")
            if lmf.leaf_id(r) == el.LEAF:
                leaf_all.append(r)
        base = [r for r in leaf_all if el.start(r) >= lmf.FREEZE and el.start(r) < el.LOOK_CUT]
        out["A"] = {"population": "NFL_SPREAD, band T3, favoured side >= 80c, YES mid down >= 0.5c, games from the freeze to the look's read time",
                    "baseline_check": el.baseline_check(base, look), "stress": stress(base), "side_tally_freeze_to_look": side_tally(base)}
    out["B"] = {"rule": "same rule as the leaf: favoured side >= 80c (mid), YES mid fell >= 0.5c since the ticker's previous row; RIDE at the taker touch to settlement",
                "forward_window": "games from %s to %s" % (lmf.FREEZE.strftime("%Y-%m-%dT%H:%MZ"), PLACEBO_END.strftime("%Y-%m-%dT%H:%MZ")),
                "cells": []}
    for sport, mt, band in PLACEBO_CELLS + (SAME_CELL_LOOKBACK,):
        c = cands.get(sport, {})
        entry = {"cell": "%s|%s|%s" % (sport, mt, band)}
        if c.get("truncated"):
            entry["not_read"] = "row cap tripped (%d stored rows): the family is reported unread, never partial" % max_rows
        else:
            fwd, back, ex = placebo_rows(c, sport, mt, band, protected, el.LEAF, lmf.FREEZE, PLACEBO_END)
            entry["excluded"] = ex
            if (sport, mt, band) != SAME_CELL_LOOKBACK:
                entry["forward_unused"] = summarize(fwd)
            else:
                entry["note"] = "the leaf's own cell: forward rows are the look's, so only the look-back is read; the map was fit on part of the look-back"
            entry["lookback"] = summarize(back)
        out["B"]["cells"].append(entry)
    out["peak_rss_mb"] = peak_rss_mb()
    out["peak_rss_within_bound"] = out["peak_rss_mb"] <= RSS_BOUND_MB
    out["peak_rss_bound_mb"] = RSS_BOUND_MB
    return out


# ------------------------------------------------------------------ the document
def _fmt(s: dict) -> str:
    if not s or not s.get("games"):
        return "0 games"
    iv = " [%+.4f, %+.4f]" % (s["lo90"], s["hi90"]) if "lo90" in s else " (interval withheld, < %d games)" % MIN_GAMES_FOR_INTERVAL
    return "%+.4f%s | %d games, %d rows | win %.1f%%, paid %.3f" % (s["mean"], iv, s["games"], s["rows"], 100 * s["win_rate"], s["mean_price_paid"])


def render_md(res: dict) -> str:
    L = ["DESCRIPTIVE - not a test", "",
         "# What the earned leaf's +0.0750 rests on (W148.4)", "",
         "Leaf `%s`, arm RIDE. Frozen look (read %s): %+.4f [%+.4f, %+.4f], %s games, %s rows. This file re-derives the look's rows, cuts them, and "
         "compares them with the same rule on rows the look did not use. It is not a second look: nothing here is a verdict, no p-value is read, "
         "no PREREG, `LOOKS.json` or frozen file is edited. Intervals are game-clustered 90%% bootstraps (seed %d), a description of spread."
         % (res["leaf"], res["look"]["scored_at"], res["look"]["mean"], res["look"]["lo90"], res["look"]["hi90"], res["look"]["games_with_position"],
            res["look"]["rows"], lmf.BOOT_SEED), "",
         "Source: box task `earned_leaf_stress_read`, %s, map %s, peak RSS %s MB of %s." % (res["as_of_utc"], res["map_sha256"], res["peak_rss_mb"], res["peak_rss_bound_mb"]), ""]
    A = res.get("A", {})
    if "stress" not in A:
        return "\n".join(L + ["**Section A not read:** %s" % A.get("not_read", "no data")])
    bc, st = A["baseline_check"], A["stress"]
    L += ["## A. The look's own rows", "",
          "Reconciles with the recorded look: **%s** (recomputed %s games, %s rows, mean %s; recorded %s / %s / %s). All: %s. Distinct tickers: %d."
          % ("yes" if bc["reconciles"] else "NO - read every number below as a different population", bc["recomputed"]["games"], bc["recomputed"]["rows"],
             bc["recomputed"]["mean"], bc["recorded"]["games"], bc["recorded"]["rows"], bc["recorded"]["mean"], _fmt(st["all"]), st["distinct_tickers"]), ""]
    for title, key in (("Favourite price (mid)", "by_favourite_price"), ("Backed team home / away", "by_backed_team_home_away"), ("Side", "by_side"),
                       ("Size of the YES-mid move", "by_size_of_move"), ("Slate week", "by_week")):
        L += ["**%s**" % title, "", "| Group | Net per contract |", "|---|---|"] + ["| %s | %s |" % (k, _fmt(v)) for k, v in st[key].items()] + [""]
    for title, key in (("Leave one slate week out", "leave_one_week_out"), ("Leave one team out (every game the team plays)", "leave_one_team_out")):
        lo = st[key]
        mn, mx = lo["min"], lo["max"]
        if mn is None:
            L += ["**%s** - not scored: every group is the whole population." % title, ""]
            continue
        L += ["**%s** - %d groups. Lowest mean after the drop: **%s %+.4f** (%d games, %d rows remain). Highest: %s %+.4f." %
              (title, lo["groups"], mn["group"], mn["mean"], mn["games"], mn["rows"], mx["group"], mx["mean"]), ""]
    c = st["concentration"]
    L += ["**Concentration.** The top 5 games hold **%s** of the total net (%d of %d games = %.0f%% of games). Without them: %s. "
          "%d winning rows (avg %+.4f), %d losing rows (avg %s) in %d games; losses sum to %+.4f against a total of %+.4f." %
          ("n/a" if c["top_share_of_total"] is None else "%.0f%%" % (100 * c["top_share_of_total"]), len(c["top_games"]), st["all"]["games"],
           100 * c["top_share_of_games"], _fmt(c["without_top"]), c["winning_rows"], c["avg_win"], c["losing_rows"],
           "n/a" if c["avg_loss"] is None else "%+.4f" % c["avg_loss"], c["losing_games"], c["sum_losses"], c["total_net"]), "",
          "**Win rate against price.** %.1f%% win rate on rows bought at a mean %.3f. %s" %
          (100 * st["win_rate_vs_price"]["win_rate"], st["win_rate_vs_price"]["mean_price_paid"], st["win_rate_vs_price"]["reading"]), ""]
    t = A["side_tally_freeze_to_look"]
    L += ["## C. Favoured-side tally, freeze to the look (counts only)", "",
          "%d rows in %d games: NO %d, YES %d. By favourite price: %s. By slate week: %s." %
          (t["rows"], t["games"], t["by_side"]["NO"], t["by_side"]["YES"], ", ".join("%s %d" % kv for kv in t["by_favourite_price"].items()),
           ", ".join("%s %d" % kv for kv in t["by_week"].items())), ""]
    B = res["B"]
    L += ["## B. Placebos, same rule, rows the look did not use", "", "Rule: %s. Forward window: %s, never a row of a LEAF-MAP-FWD leaf without a recorded look "
          "(%d such leaves), never the earned leaf's own rows. A placebo near +0.075 says the mechanism is broad; near 0 says it is this leaf. Descriptive." %
          (B["rule"], B["forward_window"], res["protected_leaves_without_a_look"]), "",
          "| Cell | Forward, unused | Look-back (before the freeze) | Rows kept out (protected / own leaf) |", "|---|---|---|---|"]
    for e in B["cells"]:
        if "not_read" in e:
            L.append("| %s | not read | not read | %s |" % (e["cell"], e["not_read"]))
        else:
            L.append("| %s | %s | %s | %d / %d |" % (e["cell"], _fmt(e["forward_unused"]) if "forward_unused" in e else "(the look's own rows)", _fmt(e["lookback"]),
                                                  e["excluded"]["rows_in_protected_leaves"], e["excluded"]["rows_in_the_earned_leaf"]))
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--shadow", default=os.environ.get("PM_SHADOW_DIR", str(REPO / "exp_output" / "PREGAME_SHADOW")))
    ap.add_argument("--looks", default=str(LOOKS))
    ap.add_argument("--map", default=str(MAP))
    ap.add_argument("--render", help="a saved result.json: print STRESS_W148_4.md from it and read nothing else")
    a = ap.parse_args(argv)
    if a.render:
        with open(a.render, "r", encoding="utf-8") as fh:
            sys.stdout.write(render_md(json.load(fh)))  # ledger-read-ok: one saved result object
        return 0
    out = run(Path(a.shadow) / "settled", Path(a.looks), Path(a.map), datetime.now(timezone.utc))
    print(json.dumps(out, separators=(",", ":"), sort_keys=True, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
