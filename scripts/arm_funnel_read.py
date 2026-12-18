#!/usr/bin/env python3
"""READ-ONLY (W138.1 / B-147): the evidence-rate funnel, slate -> settled fill, per sport x family x arm, per week since the epoch.

Why: the trees see about 8 arm-order games a week per family (power_ledger H-EXEC-2) while the slates hold far more. Every step
between the two is a number here, with its source. Steps (a game is counted once per step, by the date in its ticker):

  S0 slate games        PRICE_ARCHIVE prices_<day>.jsonl: distinct game keys per sport x family whose game date is on or after
                        the epoch day (the archiver's own series list: a series it does not archive is not on this slate)
  S1 router saw         logs/arm_orders/orders.jsonl: every shadow row that reached arm_orders.act logs exactly one event
                        (arm_order / arm_would_order / arm_skip), so rows and games with >= 1 event
  S2 routed to an arm   the event's arm is one of RIDE / FADE / MOMENTUM / MODEL_FADE / POT_OF_GOLD (not NO_BET / UNROUTED /
                        ERROR). An NFL per-leaf row withheld by the 11-17 rule counts as routed to its arm_pre_nfl_rule arm
  S3 order sent         event arm_order and ok (refused = arm_order, not ok). Every other S2 row is a skip with a reason
  S4 filled             fill join (placement/fill_join.run: one paged fills pull, read-only demo GETs), order filled
  S5 settled            filled and the market resolved

Skip reasons are classified (a) routing by design, (b) cap or filter on the demo path, (c) bug, (d) market. The class is a
property of the reason string (REASON_CLASS below, with the code that emits it); the counts are what the box log holds.
The caps profile is read from the rows (`book_caps`, written by arm_orders.act on every row since W116.2) and from the deployed
env file; the profile the numbers come from is printed first. Writes nothing: stdout only. Python 3.9-safe (the box).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "scripts"))

from prediction_market_bot import io_jsonl  # noqa: E402
from prediction_market_bot.timeparse import parse_ts  # noqa: E402
from prediction_market_bot.c5_execution.placement.fill_model import family_of  # noqa: E402
from prediction_market_bot.c5_execution.placement.join import TAKER  # noqa: E402  W152.4 (GG-2064)

LOG = REPO / "logs" / "arm_orders" / "orders.jsonl"
ARCHIVE = REPO / "exp_output" / "PRICE_ARCHIVE"
ENV_FILE = REPO / "deploy" / "demo_fill.env"
EPOCH = datetime(2026, 11, 6, 1, 3, 42, tzinfo=timezone.utc)  # GG-1771 / GG-1784
ARMS = ("RIDE", "FADE", "MOMENTUM", "POT_OF_GOLD", "MODEL_FADE")
NOT_ARM = ("NO_BET", "UNROUTED", "ERROR")
_MONTHS = {m: i + 1 for i, m in enumerate("JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split())}
_GAME_DATE = re.compile(r"^(\d{2})([A-Z]{3})(\d{2})")

# reason prefix -> (class, where it is emitted). (a) design, (b) cap/filter on the demo path, (c) bug, (d) market.
# "?" = decided from the numbers in FUNNEL.md, not from the string.
REASON_CLASS = {
    "no_bet": ("a", "arm_orders.act: router branch NO_BET"),
    "hypothesis closed (EXP-W110.5 NFL per-leaf": ("a", "arm_orders.NFL_PER_LEAF_REASON, operator 11-17 17:45 PT"),
    "unrouted": ("c", "arm_orders.act: router missing or ERROR with a non-ERROR arm"),
    "production_host_refused": ("a", "arm_orders.act: demo_host_ok() false"),
    "kill_switch_halted": ("a", "arm_orders.act: ksw.halt_reason (NFR-03)"),
    "side_unavailable_or_disagrees": ("?", "arm_orders.side_for: mid == 0.5, or RIDE/FADE side differs from the router's"),
    "row_missing_fields": ("c", "arm_orders.act: no ticker or mid on a routed row"),
    "not_listed_on_demo": ("d", "demo_fill_policy.listing_skip_reason: the demo venue does not list the ticker"),
    "demo_listing_unknown": ("c", "demo_fill_policy.listing_skip_reason: listing read failed (fail closed)"),
    "size_zero:cap binds, stake 0: event": ("b", "arm_sizing.size_for cut('event'): event cap"),
    "size_zero:cap binds, stake 0: day": ("b", "arm_sizing.size_for cut('day'): day cap"),
    "size_zero:cap binds, stake 0: arm_budget": ("b", "arm_sizing.size_for cut('arm_budget'): per-arm budget"),
    "size_zero:cap binds, stake 0: same_game_cluster": ("b", "arm_sizing.size_for cut('same_game_cluster'): correlated legs sized as one"),
    "size_zero": ("?", "arm_orders.act: stake <= 0 (other)"),
    "demo_book_event_cap": ("b", "arm_orders.cap_reason: backstop event cap"),
    "demo_book_day_cap": ("b", "arm_orders.cap_reason: backstop day cap"),
    "insufficient_demo_cash": ("b", "demo_fill_policy.cash_skip_reason: demo balance below the stake"),
    "book_read_failed": ("c", "demo_fill_policy.decide: get_market_book failed"),
    "one_sided_or_crossed_book": ("d", "demo_fill_policy.decide: no two-sided book"),
    "mid_gap_above_threshold": ("a", "demo_fill_policy.decide: ADR-0072 registered DEMO_FILL_MAX_MID_GAP 0.05 (frozen test parameter)"),
    "placement_no_place": ("a", "arm_orders.act: placement policy says no_place"),
    "placement_branch_skip": ("a", "arm_orders.act: placement branch SKIP (flag on only)"),
    "demo_book_empty": ("d", "demo_fill_policy.decide (DEMO_BOOK_PRICING=demo_book): demo book one-sided or zero size, no production fallback"),
    "demo_book_read_failed": ("c", "demo_fill_policy.decide (DEMO_BOOK_PRICING=demo_book): signed demo book read failed (fail closed)"),
}


def reason_class(reason: Optional[str]) -> Tuple[str, str, str]:
    """(class, code, matched key) for a skip reason; the longest matching prefix wins. Unknown reasons are class 'x'."""
    r = str(reason or "")
    best = None
    for k in REASON_CLASS:
        if r.startswith(k) and (best is None or len(k) > len(best)):
            best = k
    if best is None:
        return "x", "not in REASON_CLASS", r[:60]
    return REASON_CLASS[best][0], REASON_CLASS[best][1], best


def game_key(ticker_or_event: Optional[str]) -> str:
    """KXNBASPREAD-26NOV12LALBOS-LAL5 and KXNBAGAME-26NOV12LALBOS are the same game: the second dash-part."""
    parts = str(ticker_or_event or "").split("-")
    return parts[1] if len(parts) > 1 else ""


def game_date(key: str) -> Optional[datetime]:
    m = _GAME_DATE.match(key or "")
    if not m or m.group(2) not in _MONTHS:
        return None
    try:
        return datetime(2000 + int(m.group(1)), _MONTHS[m.group(2)], int(m.group(3)), tzinfo=timezone.utc)
    except ValueError:
        return None


def week_of(key: str, ts: Optional[datetime], epoch: datetime = EPOCH) -> Optional[int]:
    """7-day block since the epoch, by the game's date when the ticker carries one, else by the row time."""
    d = game_date(key) or ts
    if d is None:
        return None
    return int((d - epoch.replace(hour=0, minute=0, second=0)).days // 7)


def sport_of(row_sport: Any, ticker: str) -> str:
    s = str(row_sport or "").upper()
    if s:
        return s
    t = str(ticker or "").upper()
    for sp in ("NBA", "NFL", "NHL", "MLB"):
        if t.startswith("KX" + sp):
            return sp
    return "?"


def _blank() -> dict:
    return {"rows": 0, "tickers": set(), "games": set(), "routed_rows": 0, "routed_games": set(), "sent": 0, "refused": 0, "would": 0,
            "sent_games": set(), "sent_games_week": defaultdict(set), "routed_games_week": defaultdict(set),
            "seen_games_week": defaultdict(set), "skip": Counter(), "skip_games": defaultdict(set), "profiles": Counter()}


def funnel_from_log(rows: Iterable[dict], epoch: datetime = EPOCH) -> dict:
    """S1-S3 per (sport, family, arm) from the arm-order log rows. ``arm`` is the router's arm; rows with no arm keep their
    UNROUTED / NO_BET / ERROR label so the loss is a row of the table, not a missing one."""
    cells: Dict[Tuple[str, str, str], dict] = defaultdict(_blank)
    games: Dict[Tuple[str, str, str], dict] = defaultdict(lambda: {"sent": False, "routed": False, "bad": False, "reasons": Counter()})
    skip_week: Counter = Counter()      # (reason, week of the row's own time) -> rows: WHEN each loss happened
    skip_profile: Counter = Counter()   # (reason, caps profile on the row) -> rows
    other_events = n_rows = 0
    for r in rows:
        n_rows += 1
        ev = r.get("event")
        if ev not in ("arm_order", "arm_would_order", "arm_skip"):
            other_events += 1
            continue
        ts = parse_ts(r.get("ts"))
        if ts is None or ts < epoch:
            continue
        tk = str(r.get("ticker") or "")
        sp = sport_of(r.get("sport"), tk)
        fam = family_of(tk.split("-")[0])
        arm = str(r.get("arm_pre_nfl_rule") or r.get("arm") or "UNROUTED")
        c = cells[(sp, fam, arm)]
        gk = game_key(r.get("event_ticker") or tk)
        wk = week_of(gk, ts, epoch)
        c["rows"] += 1
        c["tickers"].add(tk)
        c["games"].add(gk)
        c["seen_games_week"][wk].add(gk)
        prof = str(r.get("book_caps") or "none")
        c["profiles"][prof] += 1
        g = games[(sp, fam, gk)]
        if arm in ARMS:
            g["routed"] = True
        elif arm in ("ERROR", "UNROUTED"):
            g["bad"] = True
        if arm in ARMS:
            c["routed_rows"] += 1
            c["routed_games"].add(gk)
            c["routed_games_week"][wk].add(gk)
        if ev == "arm_order":
            if r.get("ok"):
                g["sent"] = True
                c["sent"] += 1
                c["sent_games"].add(gk)
                c["sent_games_week"][wk].add(gk)
            else:
                c["refused"] += 1
        elif ev == "arm_would_order":
            c["would"] += 1
        else:
            reason = str(r.get("reason") or "(none)")
            c["skip"][reason] += 1
            c["skip_games"][reason].add(gk)
            skip_week[(reason[:60], week_of("", ts, epoch))] += 1
            skip_profile[(reason[:60], prof)] += 1
            if arm in ARMS:
                g["reasons"][reason[:60]] += 1
    return {"cells": cells, "other_events": other_events, "rows_read": n_rows, "games": games, "skip_week": skip_week,
            "skip_profile": skip_profile}


def game_partition(games: Dict[Tuple[str, str, str], dict], slate: Optional[dict] = None,
                   fills: Optional[Dict[Tuple[str, str, str], dict]] = None) -> Dict[str, dict]:
    """Every game the router saw, once, by the furthest it got in ANY arm: sent > routed (an arm, no order) > unrouted (ERROR /
    UNROUTED rows only) > no_bet only. A routed game with no order carries the reason that cost it most rows (its dominant skip).
    The slate count is added so the games the router never saw are a row, not a gap."""
    out: Dict[str, dict] = {}
    for (sp, fam, _gk), g in games.items():
        o = out.setdefault("%s/%s" % (sp, fam), {"seen": 0, "sent": 0, "routed_not_sent": 0, "unrouted_only": 0, "no_bet_only": 0,
                                                 "routed_not_sent_by_reason": Counter()})
        o["seen"] += 1
        if g["sent"]:
            o["sent"] += 1
        elif g["routed"]:
            o["routed_not_sent"] += 1
            if g["reasons"]:
                o["routed_not_sent_by_reason"][g["reasons"].most_common(1)[0][0]] += 1
        elif g["bad"]:
            o["unrouted_only"] += 1
        else:
            o["no_bet_only"] += 1
    for k, o in out.items():
        sp, fam = k.split("/", 1)
        o["slate"] = len((slate or {}).get("games", {}).get((sp, fam), ()))
        o["routed_not_sent_by_reason"] = dict(o["routed_not_sent_by_reason"].most_common(8))
    return out


def stream_rows(path: Path) -> Iterable[dict]:
    """One parsed row at a time (W131.2 / GG-2014: the log is ~200 MB; never the whole file in memory). Plain or .gz."""
    try:
        with io_jsonl.open_jsonl(path) as fh:
            for line in fh:
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                if isinstance(r, dict):
                    yield r
    except OSError:
        return


def slate_from_archive(archive: Path, epoch: datetime = EPOCH, today: Optional[datetime] = None) -> dict:
    """S0: distinct games per (sport, family) in prices_<day>.jsonl (+ .gz) for days on or after the epoch day, by game date week."""
    today = today or datetime.now(timezone.utc)
    games: Dict[Tuple[str, str], set] = defaultdict(set)
    games_week: Dict[Tuple[str, str, int], set] = defaultdict(set)
    undated = Counter()
    days = 0
    d = epoch.replace(hour=0, minute=0, second=0)
    while d.date() <= today.date():
        f = archive / ("prices_%s.jsonl" % d.strftime("%Y-%m-%d"))
        try:
            fh = io_jsonl.open_jsonl(f)
        except OSError:
            d += timedelta(days=1)
            continue
        days += 1
        with fh:
            for line in fh:
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                tk = str(r.get("ticker") or "")
                series = str(r.get("series_ticker") or tk.split("-")[0])
                gk = game_key(r.get("event_ticker") or tk)
                sp = sport_of(None, series)
                fam = family_of(series)
                gd = game_date(gk)
                if gd is None:
                    undated[(sp, fam)] += 1
                    continue
                if gd < epoch.replace(hour=0, minute=0, second=0) or gd.date() > today.date():
                    continue
                games[(sp, fam)].add(gk)
                games_week[(sp, fam, week_of(gk, None, epoch))].add(gk)
        d += timedelta(days=1)
    return {"games": games, "games_week": games_week, "undated_rows": dict((("%s/%s" % k), v) for k, v in undated.items()),
            "days_read": days}


def fills_by_cell(recs: Iterable[dict]) -> Dict[Tuple[str, str, str], dict]:
    """S4 / S5 per (sport, family, arm) from fill_join records: placed, resolvable, filled, settled, and the games each reached."""
    out: Dict[Tuple[str, str, str], dict] = defaultdict(lambda: {"placed": 0, "unresolved": 0, "filled": 0, "settled": 0,
                                                              "filled_games": set(), "settled_games": set()})
    for r in recs:
        tk = str(r.get("ticker") or "")
        # W152.4 (GG-2064): an earned-leaf taker order is its own cell ("RIDE [earned_leaf_taker]"), never inside its arm's resting cell
        c = out[(sport_of(r.get("sport"), tk), family_of(tk.split("-")[0]),
                 str(r.get("arm")) + (" [%s]" % TAKER if r.get("placement") == TAKER else ""))]
        c["placed"] += 1
        if r.get("unresolved"):
            c["unresolved"] += 1
            continue
        if r.get("filled"):
            gk = game_key(tk)
            c["filled"] += 1
            c["filled_games"].add(gk)
            if r.get("won") is not None:
                c["settled"] += 1
                c["settled_games"].add(gk)
    return out


def fill_games(recs: Iterable[dict]) -> Dict[str, dict]:
    """Per sport/family: distinct games with >= 1 placed order, >= 1 fill, >= 1 settled fill (any arm), from the fill join."""
    out: Dict[str, dict] = defaultdict(lambda: {"placed": set(), "filled": set(), "settled": set()})
    for r in recs:
        if r.get("unresolved") or r.get("placement") == TAKER:  # W152.4: the taker's games are read in its own cell (fills_by_cell), not here
            continue
        tk = str(r.get("ticker") or "")
        o = out["%s/%s" % (sport_of(r.get("sport"), tk), family_of(tk.split("-")[0]))]
        gk = game_key(tk)
        o["placed"].add(gk)
        if r.get("filled"):
            o["filled"].add(gk)
            if r.get("won") is not None:
                o["settled"].add(gk)
    return {k: {n: len(v) for n, v in o.items()} for k, o in out.items()}


def caps_from_env(path: Path = ENV_FILE) -> Optional[str]:
    """The ARM_BOOK_CAPS line of the deployed env file (the file the service reads), or None when absent (= base)."""
    try:
        for line in path.read_text().splitlines():
            s = line.strip()
            if s.startswith("ARM_BOOK_CAPS="):
                return s.split("=", 1)[1].strip()
    except OSError:
        return None
    return None


def render(rep: dict) -> str:
    L = ["arm funnel %s  epoch %s" % (rep["read_utc"], rep["epoch"]),
         "CAPS PROFILE: deployed env ARM_BOOK_CAPS=%s; profile written on rows: %s  (base 5/50/25, raised 25/2500/1500 per event/day/arm, demo USD)"
         % (rep["env_arm_book_caps"], rep["profile_on_rows"]),
         "log rows read %d (non-arm events skipped %d); archive days read %d; undated archive rows %s"
         % (rep["rows_read"], rep["other_events"], rep["slate"]["days_read"], rep["slate"]["undated_rows"]), ""]
    L.append("SLATE (S0, games with a date on/after the epoch; archive series only)")
    for k, v in rep["slate"]["by_sport_family"].items():
        L.append("  %-22s %5d games" % (k, v))
    L += ["", "FUNNEL per sport/family/arm  (rows / games):  seen -> routed -> sent -> filled -> settled",
          "  games columns are distinct games; rows are shadow rows the router saw"]
    for c in rep["cells"]:
        f = c.get("fills") or {}
        L.append("  %-26s rows %6d g%4d | routed %6d g%4d | sent %5d g%4d (refused %d, would %d) | filled %4s g%4s | settled %4s g%4s"
                 % (c["cell"], c["rows"], c["games"], c["routed_rows"], c["routed_games"], c["sent"], c["sent_games"], c["refused"],
                    c["would"], f.get("filled", "-"), f.get("filled_games", "-"), f.get("settled", "-"), f.get("settled_games", "-")))
    for t in rep.get("earned_leaf_taker_cells", []):  # W152.4: its own row, never inside the resting cell above
        L.append("  %-26s (own row, not in the cell above) placed %d | filled %d g%d | settled %d g%d"
                 % (t["cell"], t["placed"], t["filled"], t["filled_games"], t["settled"], t["settled_games"]))
    L += ["", "SKIP REASONS by class (rows, games): a design, b cap/filter on the demo path, c bug, d market, ? decide from numbers, x unknown"]
    for cl, d in rep["skips_by_class"].items():
        L.append("  class %s: %d rows" % (cl, d["rows"]))
        for rs, (n, g) in list(d["reasons"].items())[:14]:
            L.append("      %6d rows %4d games  %s" % (n, g, rs[:90]))
    L += ["", "GAMES, each counted once by the furthest it got in any arm (S0 slate -> seen -> sent; the rest say where it stopped)"]
    for k, o in sorted(rep["game_partition"].items()):
        fg = rep["fill_games"].get(k, {})
        L.append("  %-16s slate %4d | seen %4d | sent %4d (filled %s, settled %s) | routed-not-sent %4d | unrouted-only %4d | no_bet-only %4d"
                 % (k, o["slate"], o["seen"], o["sent"], fg.get("filled", "-"), fg.get("settled", "-"), o["routed_not_sent"],
                    o["unrouted_only"], o["no_bet_only"]))
        if o["routed_not_sent_by_reason"]:
            L.append("      routed-not-sent, dominant skip: " + "; ".join("%s=%d" % (r[:48], n) for r, n in o["routed_not_sent_by_reason"].items()))
    L += ["", "WHEN (rows by 7-day block of the row's own time; w0 = epoch week) and UNDER WHICH CAPS PROFILE"]
    for r, d in rep["skip_by_week"].items():
        L.append("  %-52s %s" % (r[:52], " ".join("w%s:%d" % (k, n) for k, n in d.items())))
    L.append("  -- by caps profile on the row (none = row never reached sizing, or pre-W116.2 rows that did not log it)")
    for r, d in rep["skip_by_profile"].items():
        L.append("  %-52s %s" % (r[:52], " ".join("%s:%d" % (k, n) for k, n in d.items())))
    L += ["", "SENT GAMES PER WEEK (games with >= 1 order sent, 7-day blocks since the epoch; week index 0 = epoch week)"]
    for k, wk in rep["sent_games_per_week"].items():
        L.append("  %-26s %s" % (k, " ".join("w%s:%d" % (w, n) for w, n in sorted(wk.items()))))
    return "\n".join(L)


def _matrix(c: Counter) -> Dict[str, dict]:
    """{reason: {column: rows}} for the reasons with the most rows (the table must fit the 60 KB bridge cap)."""
    tot: Counter = Counter()
    for (r, _k), n in c.items():
        tot[r] += n
    return {r: {str(k): n for (rr, k), n in sorted(c.items(), key=lambda kv: str(kv[0][1])) if rr == r} for r, _ in tot.most_common(14)}


def build(rows: Iterable[dict], recs: Optional[List[dict]], slate: dict, now: datetime, env_caps: Optional[str]) -> dict:
    fl = funnel_from_log(rows)
    fb = fills_by_cell(recs) if recs is not None else {}
    cells = []
    skips: Dict[str, dict] = defaultdict(lambda: {"rows": 0, "reasons": {}})
    sent_week: Dict[str, dict] = {}
    prof: Counter = Counter()
    for (sp, fam, arm), c in sorted(fl["cells"].items(), key=lambda kv: (-kv[1]["rows"], kv[0])):
        name = "%s/%s/%s" % (sp, fam, arm)
        f = fb.get((sp, fam, arm))
        cells.append({"cell": name, "rows": c["rows"], "tickers": len(c["tickers"]), "games": len(c["games"]),
                      "routed_rows": c["routed_rows"], "routed_games": len(c["routed_games"]), "sent": c["sent"],
                      "sent_games": len(c["sent_games"]), "refused": c["refused"], "would": c["would"],
                      "fills": None if f is None else {"placed": f["placed"], "unresolved": f["unresolved"], "filled": f["filled"],
                                                       "filled_games": len(f["filled_games"]), "settled": f["settled"],
                                                       "settled_games": len(f["settled_games"])}})
        prof.update(c["profiles"])
        if c["sent_games_week"]:
            sent_week[name] = {w: len(g) for w, g in c["sent_games_week"].items() if w is not None}
        for reason, n in c["skip"].items():
            cl, _code, _key = reason_class(reason)
            s = skips[cl]
            s["rows"] += n
            old = s["reasons"].get(reason, (0, 0))
            s["reasons"][reason] = (old[0] + n, old[1] + len(c["skip_games"][reason]))
    for s in skips.values():
        s["reasons"] = dict(sorted(s["reasons"].items(), key=lambda kv: -kv[1][0]))
    # W152.4 (GG-2064): the earned-leaf taker's own cells (present only when such an order exists)
    taker_cells = [{"cell": "%s/%s/%s" % k, "placed": f["placed"], "unresolved": f["unresolved"], "filled": f["filled"],
                    "filled_games": len(f["filled_games"]), "settled": f["settled"], "settled_games": len(f["settled_games"])}
                   for k, f in sorted(fb.items()) if k[2].endswith("[%s]" % TAKER)]
    return {"read_utc": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "epoch": EPOCH.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "env_arm_book_caps": env_caps or "(absent = base)", "profile_on_rows": dict(prof), "rows_read": fl["rows_read"],
            "other_events": fl["other_events"],
            "slate": {"days_read": slate["days_read"], "undated_rows": slate["undated_rows"],
                      "by_sport_family": {"%s/%s" % k: len(v) for k, v in sorted(slate["games"].items())}},
            "game_partition": game_partition(fl["games"], slate, fb), "fill_games": fill_games(recs) if recs is not None else {},
            "skip_by_week": _matrix(fl["skip_week"]), "skip_by_profile": _matrix(fl["skip_profile"]),
            "cells": cells, "skips_by_class": {k: skips[k] for k in sorted(skips)}, "sent_games_per_week": sent_week,
            "reason_class_table": {k: list(v) for k, v in REASON_CLASS.items()},
            **({"earned_leaf_taker_cells": taker_cells} if taker_cells else {})}


def main(argv: Optional[list] = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--log", default=str(LOG))
    ap.add_argument("--archive", default=str(ARCHIVE))
    ap.add_argument("--no-fills", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    now = datetime.now(timezone.utc)
    rows = stream_rows(Path(a.log))
    recs = None
    note = "fills skipped: --no-fills"
    if not a.no_fills:
        import arm_orders_read as aor
        from prediction_market_bot.c5_execution.placement import fill_join as fj
        client, why = aor.demo_client()
        if client is None:
            note = why
        else:
            orders, _meta = fj.load_placed(Path(a.log))
            recs = fj.run(orders, client._get)["records"]
            note = "ok"
    rep = build(rows, recs, slate_from_archive(Path(a.archive), EPOCH, now), now, caps_from_env())
    rep["fills_note"] = note
    print(json.dumps(rep, default=str)[:58000] if a.json else render(rep) + "\n\nfills: " + note)
    return 0


if __name__ == "__main__":
    sys.exit(main())
