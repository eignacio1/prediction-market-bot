#!/usr/bin/env python3
"""READ-ONLY (W154.4 / B-198(b) / PROOF P3): archive closing-line value for EVERY family x arm, on rows BEFORE the leaf-map freeze only.

The secondary measure beside PREREG_DRAFT_POOLED_1 (12_EXPLORATORY/pooled_forward_1/). scripts/closing_line_read.py keeps the earned leaf's
FORWARD rows; COMMON_RULES_W154 rule 3 forbids forward rows of LEAF-MAP-FWD and the other listed tests, so this reader inverts the
population: it keeps ONLY rows whose game starts before leaf_map_forward.FREEZE (2026-11-12T00:25Z), the v1 map's own corpus, and it
counts and drops every other row. Pooling is per family (sport x market type) x arm, never per leaf. Each scored row is labelled
in_sample (its game is in the earliest 70% of games, the window the v1 map was fit on) or held_out (the later 30%), and the two are
reported apart, never mixed.

Population rules, all printed:
  * NBA and NHL: COMMON_RULES_W154 rule 3 bars "NBA or NHL game row from the 2026-27 season" from any score this wave, and every NBA / NHL row in the
    ledger is 2026-27. They are NOT scored by default (--sports NFL,MLB). Their game START times are still read (never a price, an outcome
    or a CLV) so the 70/30 split is the v1 map's. Add NBA,NHL to --sports only after the window rules that rule 3 allows it.
  * Closing line = the side's last price-archive mid strictly after the row and strictly before kickoff (quant/closing_line.scan_closes);
    below 50% coverage no CLV is reported for that group. A group below MIN_GAMES games shows no mean.
  * Licence: H-MEAS-1 (12_EXPLORATORY/edge_location/meas_close/results.json) is read per family; CLV is a secondary early warning here and
    becomes primary only for a family that file LICENSES (MLB period F3 on 11-23; no shadow-ledger market type maps to it).
  * Paper rows at the taker touch, not fills (GG-527). Descriptive: never a verdict, an alarm or a sizing input. Places nothing, writes nothing.

Streams: rows become columns in typed arrays (~60 bytes a row, not a dict), the archive is read line by line (a .gz day as a stream, never
decompressed to disk), peak RSS is reported against a 60 MB bound. Python 3.9-safe (the box). stdout is one compact JSON object.
TO RUN on the box (window, outside 16Z-04Z): the archive pass reads every archive day in the span.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
from array import array
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "scripts"))
from prediction_market_bot import io_jsonl  # noqa: E402
from prediction_market_bot.quant import closing_line as cl  # noqa: E402
from prediction_market_bot.quant import leaf_map_forward as lmf  # noqa: E402
from prediction_market_bot.quant import retro_route as rr  # noqa: E402
import earned_leaf_read as elr  # noqa: E402

RSS_BOUND_MB = 60.0
MIN_GAMES = 10                 # no mean below this many games in a group (the v1 map's own reporting floor, SPEC.md)
Z_POWER = 2.485                # 1.645 + 0.842: one-sided 0.05, 80% power (STEPBACK_W150_1's convention, ~2.5)
DEFAULT_SPORTS = ("NFL", "MLB")
RULE3_SEASON_SPORTS = ("NBA", "NHL")
MEAS1 = REPO / "12_EXPLORATORY" / "edge_location" / "meas_close" / "results.json"
LEAF_MAP = REPO / "src" / "prediction_market_bot" / "decision_trees" / "leaf_map.json"
# shadow-ledger market-type suffix -> the H-MEAS-1 family cells it spans (sport|cell)
MEAS1_CELLS = {"MONEYLINE": ("moneyline",), "SPREAD": ("spread_main", "spread_alt"), "PUCK_LINE": ("spread_main", "spread_alt"),
               "RUN_LINE": ("spread_main", "spread_alt"), "GAME_TOTAL": ("total_main", "total_alt"), "TEAM_TOTAL": ("team_total",)}
HIST_WIDTH, HIST_BINS = 5, 289   # minutes-before-kickoff histogram: 5-minute bins to 24 h, the last bin open
NAN = float("nan")


class Store:
    """Pre-freeze rows as columns (typed arrays, ~50 bytes a row; a dict per row costs ~1.6 KB). Equivalent to retro_route.dedupe +
    add_moves on the same rows (a test pins it): one row per (ticker, run_id) from an uncrossed two-sided quote, first seen wins;
    MONEYLINE keeps the higher-mid ticker per (event, run_id); move = mid minus the ticker's previous row's mid in ts order, move_open =
    mid minus the ticker's first row's. Dedupe runs once, per ticker, in finish() (no global seen-set), so adds are append-only."""

    def __init__(self, scored_sports):
        self.scored = set(scored_sports)
        self.stats = {}
        self._tk, self._run, self._ev, self._ga, self._ty = {}, {}, {}, {}, {}
        self.tk_names, self.ga_names, self.ty_names, self._run_names, self._ev_names = [], [], [], [], []
        self.col_tk, self.col_ga, self.col_ty = array("i"), array("i"), array("h")
        self.col_run, self.col_ev, self.col_ml = array("i"), array("i"), array("b")
        self.mid, self.bid, self.ask, self.p, self.ts = array("d"), array("d"), array("d"), array("d"), array("d")
        self.ts_odd = {}                   # row index -> the ts_utc string, only when it is not the fixed %Y-%m-%dT%H:%M:%SZ form
        self.alive = bytearray()
        self.start_of = {}                 # ticker -> earliest start_time_utc string (scored sports)
        self.start_conflicts = 0
        self.first_start = {}              # game -> earliest start_time_utc string, EVERY sport (the split only; no price, outcome or CLV)
        self._finished = False

    def _count(self, k):
        self.stats[k] = self.stats.get(k, 0) + 1

    @staticmethod
    def _idx(d, names, key):
        i = d.get(key)
        if i is None:
            i = d[key] = len(names)
            names.append(key)
        return i

    @staticmethod
    def _epoch(ts):
        if len(ts) == 20 and ts[4] == "-" and ts[10] == "T" and ts[19] == "Z":
            return datetime(int(ts[0:4]), int(ts[5:7]), int(ts[8:10]), int(ts[11:13]), int(ts[14:16]), int(ts[17:19]), tzinfo=timezone.utc).timestamp(), None
        from prediction_market_bot.timeparse import parse_ts
        return parse_ts(ts).timestamp(), ts

    def ts_str(self, i):
        o = self.ts_odd.get(i)
        return o if o is not None else datetime.fromtimestamp(self.ts[i], timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    def add(self, r):
        self._count("lines")
        if not isinstance(r, dict) or not isinstance(r.get("sport"), str) or not isinstance(r.get("market_type"), str):
            return
        if any(r.get(k) is None for k in lmf.REQUIRED):
            self._count("missing_field")
            return
        if not cl.is_pre_freeze(r):
            self._count("excluded_start_at_or_after_freeze_or_unparseable")
            return
        try:
            bid, ask, mid = float(r["yes_bid"]), float(r["yes_ask"]), float(r["mid"])
        except (TypeError, ValueError):
            self._count("missing_field")
            return
        if not (0.0 < bid < ask < 1.0):                      # retro_route.dedupe: two-sided, uncrossed quote only
            return
        sport = r["sport"]
        g = rr.game_id(r)
        st = r["start_time_utc"]
        if g not in self.first_start or st < self.first_start[g]:
            self.first_start[g] = st
        if sport not in self.scored:
            self._count("not_scored_rows_" + sport)
            return
        t = str(r["market_ticker"])
        tk = self._idx(self._tk, self.tk_names, sys.intern(t))
        e, odd = self._epoch(str(r["ts_utc"]))
        if odd is not None:
            self.ts_odd[len(self.mid)] = odd
            self._count("ts_format_odd")
        self.col_tk.append(tk)
        self.col_run.append(self._idx(self._run, self._run_names, sys.intern(str(r["run_id"]))))
        self.col_ev.append(self._idx(self._ev, self._ev_names, sys.intern(str(r["event_ticker"]))))
        self.col_ga.append(self._idx(self._ga, self.ga_names, sys.intern(g)))
        self.col_ty.append(self._idx(self._ty, self.ty_names, (sport, sys.intern(r["market_type"]))))
        self.col_ml.append(1 if r["market_type"].endswith("MONEYLINE") else 0)
        self.mid.append(mid)
        self.bid.append(bid)
        self.ask.append(ask)
        p = r.get("p_yes")
        self.p.append(NAN if p is None else float(p))
        self.ts.append(e)
        self.alive.append(1)
        old = self.start_of.get(t)
        if old is None:
            self.start_of[t] = st
        elif old != st:
            self.start_conflicts += 1
            self.start_of[t] = min(old, st)

    def _slices(self):
        """Row indices grouped by ticker (original order kept inside a group) by counting sort: no per-row Python object."""
        k = len(self.tk_names)
        start = [0] * (k + 1)
        for t in self.col_tk:
            start[t + 1] += 1
        for t in range(k):
            start[t + 1] += start[t]
        pos = start[:-1]
        order = array("i", bytes(4 * len(self.col_tk)))
        for i, t in enumerate(self.col_tk):
            order[pos[t]] = i
            pos[t] += 1
        return order, start

    def finish(self):
        """Dedupe (first (ticker, run_id) wins; then the higher-mid MONEYLINE ticker per (event, run_id)); returns (order, start) slices."""
        order, start = self._slices()
        for t in range(len(self.tk_names)):
            seen = set()
            for j in range(start[t], start[t + 1]):
                i = order[j]
                r = self.col_run[i]
                if r in seen:
                    self.alive[i] = 0
                else:
                    seen.add(r)
        best = {}
        for i in range(len(self.mid)):                         # original (ledger) order, as retro_route.dedupe's seen.values()
            if self.col_ml[i] and self.alive[i]:
                k2 = (self.col_ev[i], self.col_run[i])
                j = best.get(k2)
                if j is None:
                    best[k2] = i
                elif self.mid[i] > self.mid[j]:
                    self.alive[j] = 0
                    best[k2] = i
                else:
                    self.alive[i] = 0
        self._finished = True
        return order, start

    def rows(self):
        """Alive rows as (index, dict) with move / move_open set, ticker by ticker in ts order. One dict exists at a time."""
        order, start = self.finish()
        for t in range(len(self.tk_names)):
            idx = [order[j] for j in range(start[t], start[t + 1]) if self.alive[order[j]]]
            if not idx:
                continue
            idx.sort(key=lambda i: self.ts[i])                # stable: ties keep ledger order, as retro_route.add_moves
            first = self.mid[idx[0]]
            prev = None
            for i in idx:
                m = self.mid[i]
                sport, mt = self.ty_names[self.col_ty[i]]
                p = self.p[i]
                yield i, {"sport": sport, "market_type": mt, "market_ticker": self.tk_names[t], "mid": m, "yes_bid": self.bid[i],
                          "yes_ask": self.ask[i], "p_yes": None if p != p else p, "ts_utc": self.ts_str(i),
                          "move": None if prev is None else m - prev, "move_open": None if prev is None else m - first,
                          "game": self.ga_names[self.col_ga[i]]}
                prev = m


def boot_sums(pairs, n=None, seed=None, alpha=None):
    """retro_route.boot_ci on per-game (sum, count) pairs instead of value lists (it only ever uses sum(v) and len(v)): the same draws in
    the same order, so the result is identical (a test pins it). Returns (mean, lo, hi)."""
    import random
    n = lmf.BOOT_N if n is None else n
    seed = lmf.BOOT_SEED if seed is None else seed
    alpha = lmf.ALPHA if alpha is None else alpha
    tot = sum(a for a, _ in pairs)
    cnt = sum(c for _, c in pairs)
    rng = random.Random(seed)
    k = len(pairs)
    ms = []
    for _ in range(n):
        s = c = 0
        for _ in range(k):
            a, b = pairs[rng.randrange(k)]
            s += a
            c += b
        ms.append(s / c)
    ms.sort()
    return tot / cnt, ms[int(n * alpha / 2)], ms[min(n - 1, int(n * (1 - alpha / 2)))]


def summarize(by_game):
    """by_game: {game: [n rows, sum clv_ask, sum clv_mid]}. Game-clustered 90% bootstrap (the look's seed) for ask and mid, with the power
    beside the number: games, sd of the game mean, and the smallest |CLV| per contract those games can detect at 80% power
    (2.485 x sd / sqrt(games))."""
    out = {"rows": sum(v[0] for v in by_game.values()), "games": len(by_game)}
    if out["games"] < MIN_GAMES:
        out["status"] = "below %d games: no mean shown" % MIN_GAMES
        return out
    gm = [v[1] / v[0] for v in by_game.values()]
    mean_g = sum(gm) / len(gm)
    sd = math.sqrt(sum((x - mean_g) ** 2 for x in gm) / (len(gm) - 1)) if len(gm) > 1 else 0.0
    out["sd_game_mean"] = round(sd, 4)
    out["mde_80pct"] = round(Z_POWER * sd / math.sqrt(len(gm)), 4)
    for name, j in (("ask", 1), ("mid", 2)):
        mean, lo, hi = boot_sums([(v[j], v[0]) for v in by_game.values()])
        out[name] = {"mean": round(mean, 4), "lo90": round(lo, 4), "hi90": round(hi, 4)}
    out["status"] = "reported"
    return out


def hist_median(h, width):
    """Median of a histogram of minutes (bin `width` minutes, last bin open): the bin's lower edge. None when empty."""
    tot = sum(h)
    if not tot:
        return None
    half, run = (tot - 1) / 2.0, 0
    for i, c in enumerate(h):
        run += c
        if run > half:
            return i * width
    return None


def meas1_status(sport, market_type, doc):
    """The H-MEAS-1 verdict(s) of the family cells a shadow market type spans: (verdicts by cell, CLV primary allowed)."""
    suffix = market_type.split("_", 1)[1] if "_" in market_type else market_type
    cells = MEAS1_CELLS.get(suffix)
    if doc is None:
        return {"file": "not found", "cells": None}, False
    if cells is None:
        return {"cells": None, "note": "no H-MEAS-1 cell maps to market type " + market_type}, False
    v = {c: (doc.get("families", {}).get("%s|%s" % (sport, c)) or {}).get("verdict", "no such cell") for c in cells}
    return {"cells": v}, all(x == "LICENSED" for x in v.values())


def run(settled: Path, archive: Path, now: datetime, sports=DEFAULT_SPORTS, meas1=MEAS1, leaf_map=LEAF_MAP) -> dict:
    store = Store(sports)
    for f in sorted({str(p) for p in io_jsonl.ledger_files(settled, "*.jsonl")} | set(io_jsonl.jsonl_files(settled, "*.jsonl"))):
        for r in io_jsonl.iter_ledger_rows(f):
            store.add(r)
    fit, held, fit_end = cl.label_games(store.first_start)
    try:
        expect = json.load(open(str(leaf_map)))  # ledger-read-ok: frozen leaf map committed to git
        want = (expect.get("fit_games"), expect.get("test_games"))
    except (OSError, ValueError):
        want = (None, None)
    split = {"basis": "retro_route.split_games on every sport's pre-freeze games (start times only): earliest 70% = fit",
             "fit_games": len(fit), "held_out_games": len(held), "last_fit_game_start_utc": fit_end,
             "leaf_map_fit_games": want[0], "leaf_map_test_games": want[1],
             "reconciles_with_leaf_map": (len(fit), len(held)) == want,
             "note": "labels are the v1 map's only if this reconciles; a different corpus on the box moves the cut, and it is printed"}
    starts = dict(store.start_of)
    out = {"as_of_utc": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "freeze_utc": lmf.FREEZE.strftime("%Y-%m-%dT%H:%M:%SZ"),
           "population": {"sports_scored": sorted(sports), "rows_pre_freeze_valid_quote_before_dedupe": len(store.mid), "tickers": len(starts),
                          "ticker_start_conflicts": store.start_conflicts, "stream": store.stats,
                          "rows_after_freeze": "never read into any score (counted as excluded_start_at_or_after_freeze_or_unparseable)"},
           "split": split}
    refused = [s for s in sports if s in RULE3_SEASON_SPORTS]
    out["rule3"] = {"nba_nhl_scored": refused, "note": ("NBA / NHL are 2026-27 season rows; scored only because --sports names them" if refused
                    else "NBA and NHL not scored (COMMON_RULES_W154 rule 3); their game start times set the 70/30 split only")}
    if not starts:
        out["status"] = "no scored rows"
        out["peak_rss_mb"] = elr.peak_rss_mb()
        out["peak_rss_bound_mb"], out["peak_rss_within_bound"] = RSS_BOUND_MB, out["peak_rss_mb"] <= RSS_BOUND_MB
        return out
    first_day = store.ts_str(min(range(len(store.ts)), key=lambda i: store.ts[i]))[:10]
    last_day = max(starts.values())[:10]
    paths, missing = cl.archive_days(archive, first_day, last_day)
    astats = {}
    closes = cl.scan_closes(paths, starts, astats)
    out["archive"] = {"dir": str(archive), "span": [first_day, last_day], "days_read": len(paths), "days_missing": missing,
                      "stream": astats, "tickers_with_any_pre_kickoff_mid": len(closes)}
    groups = {}          # (sport, market_type, arm, label) -> {"pos": n, "no_close": n, "no_later": n, "ask": {game: array}, "mid": {...}, "lag": [..]}
    n_scored = 0
    for _i, r in store.rows():
        n_scored += 1
        label = cl.IN_SAMPLE if r["game"] in fit else cl.HELD_OUT
        for arm in cl.FAMILY_ARMS:
            side = cl.arm_side(r, arm)
            if side is None:
                continue
            g = groups.setdefault((r["sport"], r["market_type"], arm, label),
                                  {"pos": 0, "no_close": 0, "no_later": 0, "games": {}, "hist": [0] * HIST_BINS})
            g["pos"] += 1
            c = closes.get(r["market_ticker"])
            if c is None:
                g["no_close"] += 1
                continue
            if c[0] <= r["ts_utc"]:
                g["no_later"] += 1
                continue
            a, m = cl.side_clv(r, side, c[1])
            acc = g["games"].get(r["game"])
            if acc is None:
                acc = g["games"][r["game"]] = [0, 0.0, 0.0]
            acc[0] += 1
            acc[1] += a
            acc[2] += m
            g["hist"][min(HIST_BINS - 1, max(0, int(cl._minutes(starts[r["market_ticker"]], c[0]) // HIST_WIDTH)))] += 1
    try:
        doc = json.load(open(str(meas1)))  # ledger-read-ok: committed H-MEAS-1 result file, ~100 KB
    except (OSError, ValueError):
        doc = None
    table = {}
    for (sport, mt, arm, label), g in sorted(groups.items()):
        n_ok = sum(v[0] for v in g["games"].values())
        cov = {"positions": g["pos"], "scored": n_ok, "share": round(n_ok / g["pos"], 3) if g["pos"] else None,
               "no_archive_close": g["no_close"], "no_archive_mid_after_row": g["no_later"],
               "min_before_kickoff_median_bin_floor": hist_median(g["hist"], HIST_WIDTH)}
        rec = {"coverage": cov}
        if cov["share"] is None or cov["share"] < cl.LOW_COVERAGE:
            rec["status"] = "LOW COVERAGE: below %.0f%% of positions have an archive close; CLV not reported" % (cl.LOW_COVERAGE * 100)
        else:
            rec.update(summarize(g["games"]))
        lic, allowed = meas1_status(sport, mt, doc)
        rec["h_meas_1"] = lic
        rec["clv_primary_allowed"] = allowed
        table.setdefault("%s|%s|%s" % (sport, mt, arm), {})[label] = rec
    out["population"]["rows_after_dedupe"] = n_scored
    out["clv"] = table
    out["limits"] = ["the close is the last archive poll before kickoff (cadence ~20 min), not kickoff itself",
                     "the archive holds only OPEN markets: a market closed to trading before kickoff has no later row",
                     "in_sample rows are the window the v1 map chose its arms on: read them as descriptive, never as evidence for a leaf",
                     "descriptive only: CLV is a secondary early warning, never a verdict (H-MEAS-1: 1 of 50 cells, none a shadow market type)",
                     "paper rows at the taker touch, not fills (GG-527)"]
    out["peak_rss_mb"] = elr.peak_rss_mb()
    out["peak_rss_bound_mb"] = RSS_BOUND_MB
    out["peak_rss_within_bound"] = out["peak_rss_mb"] <= RSS_BOUND_MB
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--shadow", default=os.environ.get("PM_SHADOW_DIR", str(REPO / "exp_output" / "PREGAME_SHADOW")))
    ap.add_argument("--archive", default=os.environ.get("PM_PRICE_ARCHIVE_DIR", str(REPO / "exp_output" / "PRICE_ARCHIVE")))
    ap.add_argument("--sports", default=",".join(DEFAULT_SPORTS), help="sports to SCORE (default NFL,MLB; NBA/NHL are rule-3 season rows)")
    a = ap.parse_args(argv)
    sports = tuple(s for s in a.sports.split(",") if s)
    out = run(Path(a.shadow) / "settled", Path(a.archive), datetime.now(timezone.utc), sports)
    print(json.dumps(out, separators=(",", ":"), sort_keys=True, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
