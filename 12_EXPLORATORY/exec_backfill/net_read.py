#!/usr/bin/env python3
"""W164.5 item 3 (as amended by the operator's 12-18 15:01 PT addendum): BACKFILLED NET per arm / family / leaf on EVERY settled game, game-clustered.
READ-ONLY (never writes; scripts/exec_backfill_net_read.py supplies the one sealed-file write). LABEL: backfill, theoretical, never live execution evidence (GG-527); a verdict is the frozen tests' and this file issues none.

Population: every settled shadow row, before and after the 2026-11-06 floor. ONLY the frozen / collecting tests' own populations are held back
(``sealed.SEALS``, built from HYPOTHESIS_DOCTRINE and verified against the code; H-POOLED-1 MODEL_FADE x the three handicap families from 12-14, LEAF-MAP-FWD's
routed leaves from 2026-11-12T00:25Z). A sealed decision is computed BLIND: its tables go to exp_output/sealed/ (mode 0600, gitignored) and only the file's
sha256 is printed. Nothing else about them (no count, no sign) reaches stdout, the JSON line or git. The window opens each file at its test's look.

Replay: rows are deduped and given their move (retro_route.dedupe / add_moves), then ``shadow_route.route_row`` (router v1 + the frozen leaf map, today's code)
picks each row's arm and side in time order (its in-process previous-mid memory is the row's move, no ledger read). NO_BET / ERROR rows carry no position.

Backfill of each decision (``backfill.backfill``), 1 contract (the shadow row's own unit):
  TAKER column           cross at the far touch of the quote the row recorded at its decision time (that quote IS the book at ts; the archive would only add
                         an older copy). Size is proven by the quote for 1 contract. net = won - price - the exact taker fee.
  TAKER + SURE-RESTING   the order RESTS at the own-side touch for 60 s; it fills only when the tape shows a print STRICTLY through it (``sure``). The tape
                         (exp_output/TRADE_PRINTS) exists from 2026-11-10 for PRINT_SERIES inside a market's 3 h pre-start window; a decision without tape is
                         ``unknown_tape`` and adds nothing to this column (counted, never a "no"). Where the resting order is ``sure``, its net replaces the
                         taker's for that decision only if the taker column would not have filled; otherwise the taker net stands (the arm crosses first).
Cuts: per arm, per arm x market family (sport + market type), per arm x leaf, each also split pre / post the floor. Game = event ticker suffix
(retro_route.game_id); the interval is cluster_bootstrap over whole games, printed only at >= MIN_GAMES games, else the point only.
Stream sport by sport, then one UTC day of tape at a time. Python 3.9-safe.
"""
from __future__ import annotations

import argparse
import gc
import glob
import json
import os
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(HERE))

import backfill as bf  # noqa: E402
import data as dd  # noqa: E402
import sealed as sl  # noqa: E402

NKEYS = ("taker_net", "taker_state", "rest_net", "rest_state", "touch_net")   # W166.3: a record keeps these as a tuple (a dict per decision blew the box's 300 MB cap)
SCHEMA = "exec_backfill_net/1"
JSON_TAG = "EBN_JSON: "
FLOOR = datetime(2026, 11, 6, 1, 3, 0, tzinfo=timezone.utc)
MIN_GAMES = 15            # retro_route DRAFT_TEST_GAMES: under this the point is printed with no interval
MAX_OUT = 55_000
KEEP = ("market_ticker", "run_id", "ts_utc", "sport", "market_type", "band", "event_ticker", "start_time_utc", "mid", "yes_bid", "yes_ask",
        "p_yes", "y", "horizon_hours_to_start")


def decide(row: dict) -> Optional[dict]:
    """Route one prepared row with today's frozen router. {arm, side, leaf} or {why} (NO_BET / ERROR / no horizon)."""
    from prediction_market_bot.decision_trees import shadow_route as sr
    from prediction_market_bot.timeparse import parse_ts
    r = dict(row)
    if r.get("horizon_hours_to_start") is None:
        try:
            r["horizon_hours_to_start"] = max(0.0, (parse_ts(r["start_time_utc"]) - parse_ts(r["ts_utc"])).total_seconds() / 3600.0)
        except (KeyError, ValueError, TypeError):
            return {"why": "no_horizon"}
    series = str(r["market_ticker"]).split("-")[0]
    try:
        out = sr.route_row(r, series)
    except Exception as e:  # noqa: BLE001
        return {"why": "route_error:" + type(e).__name__}
    arm, side = out.get("arm") or out.get("branch"), (out.get("side") or "").lower()
    if arm in (None, "NO_BET", "ERROR") or side not in ("yes", "no"):
        return {"why": "no_bet" if arm in (None, "NO_BET") else "error"}
    return {"arm": arm, "side": side, "leaf": out.get("leaf_id") or "?"}


def backfill_row(row: dict, arm: str, side: str, tape: Optional[list] = None, covered: bool = False) -> dict:
    """Backfill one decision, 1 contract: the taker cross and the resting-at-the-touch order. Net per contract after the exact fee, or None."""
    from prediction_market_bot.timeparse import parse_ts
    ts = parse_ts(row["ts_utc"]).timestamp()
    yb, ya = float(row["yes_bid"]), float(row["yes_ask"])
    own_bid = yb if side == "yes" else 1.0 - ya
    d_take = bf.Decision(row["market_ticker"], side, None, arm, ts, bf.LIFE_S, 1)
    d_rest = bf.Decision(row["market_ticker"], side, round(own_bid, 4), arm, ts, bf.LIFE_S, 1)
    t = bf.backfill(d_take, [(ts, yb, ya)], [], [])
    r = bf.backfill(d_rest, [(ts, yb, ya)], [], tape or [], tape_covered=covered)
    y = float(row["y"])
    won = y if side == "yes" else 1.0 - y
    take = bf.net_per_contract(won, t["taker_price"], t["fee"], 1) if t["taker_fill"] == bf.YES else None
    rest = bf.net_per_contract(won, r["resting_price"], r["resting_fee"], 1) if r["resting"] == bf.SURE else None
    touch = bf.net_per_contract(won, r["resting_price"], r["resting_fee"], 1) if r["resting"] in (bf.SURE, bf.MAYBE) else None   # W169.5: the maybe reading
    return {"taker_net": take, "taker_state": t["taker_fill"], "rest_net": rest, "rest_state": r["resting"], "touch_net": touch, "ts": ts}


def _tape_for(day: str, tickers: set, tape: Path):
    return dd.load_prints(tape, tickers, dd.days_around(day, 0, 1))


def collect(rows: List[dict], tape: Path, tape_from: float = 0.0) -> tuple:
    """Prepared rows (deduped, moves added) -> records [(arm, family, leaf, game, period, seal, nets)] and skip counts. Tape is loaded one UTC day at a time."""
    from archive_dense_capture import PRINT_SERIES
    from prediction_market_bot.quant import retro_route as rr
    from prediction_market_bot.decision_trees import shadow_route as sr
    from prediction_market_bot.timeparse import parse_ts
    skips: Dict[str, int] = defaultdict(int)
    routed = []
    sr._SEEN.clear()
    for r in sorted(rows, key=lambda x: x["ts_utc"]):
        dec = decide(r)
        if not dec or "arm" not in dec:
            skips[(dec or {}).get("why", "none")] += 1
            continue
        routed.append((r, dec))
    by_day: Dict[str, list] = defaultdict(list)
    for r, dec in routed:
        by_day[r["ts_utc"][:10]].append((r, dec))
    out = []
    coverage = dd.load_coverage(tape)
    for day in sorted(by_day):
        items = by_day[day]
        want = {r["market_ticker"] for r, _ in items if r["market_ticker"] in coverage or
                (parse_ts(r["ts_utc"]).timestamp() >= tape_from and r["market_ticker"].split("-")[0] in PRINT_SERIES)}
        prints, alive = _tape_for(day, want, tape) if want else ({}, set())
        for r, dec in items:
            ts = parse_ts(r["ts_utc"]).timestamp()
            cov = dd.covered(r["market_ticker"], ts, bf.LIFE_S, alive, PRINT_SERIES, coverage, tape_from)
            n = backfill_row(r, dec["arm"], dec["side"], prints.get(r["market_ticker"]), cov)
            start = parse_ts(r["start_time_utc"])
            seal = sl.seal_of(dec["arm"], r["market_type"], start)
            period = "pre" if start < FLOOR else "post"
            out.append((sys.intern(dec["arm"]), sys.intern("%s %s" % (r["sport"], r["market_type"])), sys.intern(dec["leaf"]), sys.intern(rr.game_id(r)), period, seal,
                        tuple(n[k] for k in NKEYS)))
    return out, dict(skips)


def _cell(items: list) -> dict:
    from prediction_market_bot.quant.inference import cluster_bootstrap

    def col(vals_by_game: Dict[str, List[float]]) -> dict:
        n = sum(len(v) for v in vals_by_game.values())
        c = {"fills": n, "games": len(vals_by_game)}
        if n:
            if len(vals_by_game) >= MIN_GAMES:
                m, lo, hi = cluster_bootstrap(vals_by_game)
                c.update(net=round(m, 4), lo=round(lo, 4), hi=round(hi, 4))
            else:
                c.update(net=round(sum(sum(v) for v in vals_by_game.values()) / n, 4), lo=None, hi=None)
        return c

    take: Dict[str, List[float]] = defaultdict(list)
    rest: Dict[str, List[float]] = defaultdict(list)
    pooled: Dict[str, List[float]] = defaultdict(list)
    ts_, rs_ = defaultdict(int), defaultdict(int)
    for it in items:
        n = it[6] if isinstance(it[6], dict) else dict(zip(NKEYS, it[6]))
        ts_[n["taker_state"]] += 1
        rs_[n["rest_state"]] += 1
        if n["taker_net"] is not None:
            take[it[3]].append(n["taker_net"])
            pooled[it[3]].append(n["taker_net"])
        if n["rest_net"] is not None:
            rest[it[3]].append(n["rest_net"])
            pooled[it[3]].append(n["rest_net"])
    return {"decisions": len(items), "taker": col(take), "sure_rest": col(rest), "taker_plus_sure_rest": col(pooled),
            "taker_states": dict(ts_), "rest_states": dict(rs_)}


def _placement(items: list) -> dict:
    """W169.5: net per PLACEMENT, resting at the touch against taking, on the same decisions (those whose resting state the tape decides and whose taker
    cross is priced). An unfilled resting order is 0. ``sure`` counts only prints through the limit; ``maybe`` counts a print at it as filled."""
    states: Dict[str, int] = defaultdict(int)
    by: Dict[str, list] = defaultdict(list)
    unknown = 0
    for it in items:
        n = it[6] if isinstance(it[6], dict) else dict(zip(NKEYS, it[6]))
        st = n["rest_state"]
        if st not in (bf.SURE, bf.MAYBE, bf.NO_FILL) or n["taker_net"] is None:
            unknown += 1
            continue
        states[st] += 1
        by[it[3]].append((n["taker_net"], n["rest_net"] if st == bf.SURE else 0.0, (n.get("touch_net") if n.get("touch_net") is not None else n["rest_net"]) if st != bf.NO_FILL else 0.0))
    size = sum(len(v) for v in by.values())
    out = {"decided": size, "unknown": unknown, "games": len(by), "states": dict(states)}
    if not size:
        return out

    def stat(f) -> list:
        vals = {g: [f(x) for x in v] for g, v in by.items()}
        if len(vals) >= MIN_GAMES:
            from prediction_market_bot.quant.inference import cluster_bootstrap
            return [round(x, 4) for x in cluster_bootstrap(vals)]
        return [round(sum(sum(v) for v in vals.values()) / size, 4), None, None]

    out.update(taker=stat(lambda x: x[0]), rest_sure=stat(lambda x: x[1]), rest_maybe=stat(lambda x: x[2]),
               diff_sure=stat(lambda x: x[1] - x[0]), diff_maybe=stat(lambda x: x[2] - x[0]))
    return out


def summarise(recs: list) -> dict:
    def group(keyf) -> dict:
        g: Dict[str, list] = defaultdict(list)
        for it in recs:
            g[keyf(it)].append(it)
        return {k: _cell(v) for k, v in sorted(g.items())}
    return {"by_arm": group(lambda i: i[0]), "by_arm_period": group(lambda i: "%s|%s" % (i[0], i[4])),
            "by_family_arm": group(lambda i: "%s|%s" % (i[1], i[0])), "by_leaf_arm": group(lambda i: "%s|%s" % (i[2], i[0])),
            "placement_by_arm": {a: _placement([i for i in recs if i[0] == a]) for a in sorted({i[0] for i in recs})}}


def survives(cell: dict) -> str:
    """Routing words from the taker column only: 'survives' needs an interval above 0, 'loses' an interval below 0, else 'not told'."""
    t = cell["taker"]
    if not t.get("fills"):
        return "no fills"
    if t.get("lo") is None:
        return "not told (under %d games)" % MIN_GAMES
    return "survives costs as a taker" if t["lo"] > 0 else "loses to costs as a taker" if t["hi"] < 0 else "not told (interval spans 0)"


def _peak_mb() -> float:
    import resource
    v = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return v / (1024.0 * 1024.0) if sys.platform == "darwin" else v / 1024.0


def run(shadow: Path, nhl: Path, tape: Path, write_sealed=None) -> dict:
    """``write_sealed(recs) -> {"path", "sha256"} | None`` is supplied by scripts/exec_backfill_net_read.py: this module (12_EXPLORATORY, fenced) never writes."""
    from prediction_market_bot.decision_trees.evidence import weekly as W
    from prediction_market_bot.quant import retro_route as rr
    # the caller (scripts/exec_backfill_net_read.py) points the router's previous-mid ledger directory at an empty folder, so the replay's own memory serves
    groups: Dict[str, list] = defaultdict(list)
    for p in sorted(glob.glob(os.path.join(str(shadow), "settled", "*.jsonl"))):
        groups[os.path.basename(p).split("_")[0]].append(("shadow", p))
    for p in sorted(glob.glob(os.path.join(str(nhl), "NHL_*.jsonl"))):
        groups["NHL"].append(("nhl", p))
    recs: list = []
    skips: Dict[str, int] = defaultdict(int)
    read = 0
    tape_from = datetime(2026, 11, 10, tzinfo=timezone.utc).timestamp()   # archive_dense_capture's prints start here
    for sport in sorted(groups):
        rows: List[dict] = []
        for kind, p in groups[sport]:
            if kind == "shadow":
                it = W._jl(p)
            else:
                out = {}
                for q in glob.glob(os.path.join(str(nhl), "settled", os.path.basename(p))):
                    for r in W._jl(q):
                        out[(r.get("market_ticker"), r.get("run_id"))] = r.get("outcome")
                it = []
                for r in W._jl(p):
                    y = out.get((r.get("market_ticker"), r.get("run_id")))
                    if y is not None:
                        r["y"] = float(y)
                        it.append(r)
                del out
            for r in it:
                read += 1
                rows.append({k: r[k] for k in KEEP if k in r})
        rows = rr.dedupe(rows)
        rr.add_moves(rows)
        got, sk = collect(rows, tape, tape_from)
        recs.extend(got)
        for k, v in sk.items():
            skips[k] += v
        del rows, got
        gc.collect()
        sys.stderr.write("[net_read] %s done, peak RSS %.0f MB, records %d\n" % (sport, _peak_mb(), len(recs)))
    handle = write_sealed(recs) if write_sealed else None
    open_recs = [r for r in recs if not r[5]]
    res = summarise(open_recs)
    res.update({"schema": SCHEMA, "label": "BACKFILLED NET, every settled game, frozen populations sealed, theoretical, not execution evidence (GG-527)",
                "floor": FLOOR.strftime("%Y-%m-%dT%H:%M:%SZ"), "rows_read": read, "skipped": dict(skips),
                "min_games_for_interval": MIN_GAMES, "peak_rss_mb": round(_peak_mb()), "sealed_file": handle,
                "sealed_rules": [(n, a, m, s.strftime("%Y-%m-%dT%H:%M:%SZ")) for n, a, m, s in sl.SEALS]})
    res["routing_words_by_arm"] = {k: survives(v) for k, v in res["by_arm"].items()}
    res["routing_words_by_family_arm"] = {k: survives(v) for k, v in res["by_family_arm"].items()}
    return res


def render(res: dict) -> str:
    sf = res["sealed_file"]
    lines = ["exec_backfill_net_read - " + res["label"],
             "rows read %d  skipped %s  floor %s" % (res["rows_read"], res["skipped"], res["floor"]),
             "HELD BACK (rules, not rows): %s" % [(n, a or "any arm", m or "any family", s) for n, a, m, s in res["sealed_rules"]],
             "SEALED FILE: %s" % (("%s  sha256 %s" % (sf["path"], sf["sha256"])) if sf else "none written"),
             "net per contract after the exact fee; interval = game-clustered 95%% (>= %d games). taker = every decision crosses; sure_rest = every decision rests at "
             "the touch, only prints strictly through count; taker_plus_sure_rest pools those fills. Pre-11-10 decisions have no tape (sure_rest 0 there)." % res["min_games_for_interval"]]
    for title, key, words in (("BY ARM", "by_arm", "routing_words_by_arm"), ("BY FAMILY | ARM", "by_family_arm", "routing_words_by_family_arm")):
        lines.append(title)
        for k, v in res[key].items():
            t, r, p = v["taker"], v["sure_rest"], v["taker_plus_sure_rest"]
            lines.append("  %-34s dec %-6d TAKER fills %-5d g %-4d net %s [%s,%s] | REST fills %-4d net %s | POOLED fills %-5d net %s -> %s" % (
                k, v["decisions"], t["fills"], t["games"], t.get("net"), t.get("lo"), t.get("hi"), r["fills"], r.get("net"), p["fills"], p.get("net"), res[words][k]))
    lines.append("NET PER PLACEMENT on the same decided decisions, $ per contract (unfilled = 0); [point, lo, hi]; diff = resting minus taker")
    for k, v in res.get("placement_by_arm", {}).items():
        lines.append("  %-12s decided %-6d unknown %-6d g %-4d %s | taker %s | rest sure %s maybe %s | diff sure %s maybe %s" % (
            k, v["decided"], v["unknown"], v["games"], v["states"], v.get("taker"), v.get("rest_sure"), v.get("rest_maybe"), v.get("diff_sure"), v.get("diff_maybe")))
    lines.append("PRE / POST floor by arm and LEAVES: in the JSON lines (reported, never judged).")
    core = {k: v for k, v in res.items() if k not in ("by_leaf_arm",)}
    out = "\n".join(lines) + "\n" + JSON_TAG + json.dumps(core, sort_keys=True, default=str)
    out += "\nEBN_LEAVES_JSON: " + json.dumps(res["by_leaf_arm"], sort_keys=True, default=str)
    return out if len(out) <= MAX_OUT else out[:MAX_OUT - 40] + "\n...[cut at %d]" % MAX_OUT
