"""W185.5 (12_EXPLORATORY/learn_nightly_185/SPEC.md): today's worth of each arm = the frozen choices file plus the nights since.

NOT retraining (Hard Rule 4). No model, price, tree split, frozen test or test book changes; only the worth of an arm moves, from that
arm's own settled shadow rows, inside bounds written before the first replay. Demo fills are never read. Pure past its file readers:
the same choices and nights give the same answer. Off unless ``PM_FRESH_WORTH=on``. Shadow only, no order, no size."""
from __future__ import annotations

import json
import math
import os
from datetime import date, timedelta
from pathlib import Path
from typing import Iterable, Mapping, Optional

from prediction_market_bot.decision_trees import one_machine as OM
from prediction_market_bot.quant.money import fee_rate
from prediction_market_bot.quant.variance import partial_pool

SWITCH = "PM_FRESH_WORTH"
NIGHTS_DIR = Path(__file__).resolve().parents[4] / "exp_output" / "LESSONS"
PRIOR_GAMES_CAP = 180          # a season's prior weighs as this many games at most
HALF_LIFE_NIGHTS = 60
MAX_WEEK = 0.01                # dollars a contract, against the worth 7 calendar days earlier
UNIT_NOISE = 0.45              # per game, when the file has none of its own
EVIDENCE = 0.04                # log likelihood of -2c against +2c is -0.04 * x / s^2
H = 4.8                        # calibrate.py: a +2c arm at 7.4c a night stays on 170 nights in 90% of runs
ON_NIGHTS = 30
Z_ON = 1.645
ARM_OF = {"ride": "RIDE", "fade": "FADE", "momentum": "MOMENTUM", "model": "MODEL_FADE"}
_P = "night:"


def enabled() -> bool:
    return os.environ.get(SWITCH, "").strip().lower() == "on"


def label(when: Mapping) -> str:
    return ",".join(f"{q}={v[0]}-{v[1]}" if isinstance(v, list) else f"{q}={v}" for q, v in sorted(when.items()))


def walk(priors: Mapping, nights: Mapping, picked: Mapping = {}, h: float = H, pool: bool = True) -> dict:
    """``priors`` {key: (net, se, games)}; ``nights`` {date: {key: (x, games)}}; a key is (cell "MT|band", price label, arm).
    -> {key: {"net","se","on","nights","first","through","frozen","history": [(date, worth, on)]}} for keys with a night."""
    st: dict = {}
    for d in sorted(nights):
        for k, (x, games) in nights[d].items():
            net0, se0, g0 = priors.get(k) or (0.0, None, 0)
            s = st.get(k)
            if s is None:
                u = se0 * math.sqrt(g0) if se0 and g0 else UNIT_NOISE
                s = st[k] = {"frozen": net0, "g0": min(g0, PRIOR_GAMES_CAP), "u": u, "seen": [], "net": net0, "se": None, "on": True,
                             "w": 0.0, "v": 0.0, "off_for": 0, "history": [], "first": d, "nights": 0}
            s["seen"].append((x, games))
            s["nights"] += 1
            s["through"] = d
            step = EVIDENCE * x * games / s["u"] ** 2          # = 0.04 x / s^2 with s = u / sqrt(games)
            if s["on"]:
                s["w"] = max(0.0, s["w"] - step)
                if s["w"] >= h:
                    s.update(on=False, v=0.0, off_for=0)
            else:
                s["off_for"] += 1
                s["v"] = max(0.0, s["v"] + step)
                if s["off_for"] >= ON_NIGHTS and s["v"] >= 2 * h:
                    s.update(on=True, w=0.0)
        target, errs = {}, {}
        for k, s in st.items():
            n = len(s["seen"])
            w = [g * 0.5 ** ((n - 1 - i) / HALF_LIFE_NIGHTS) for i, (_, g) in enumerate(s["seen"])]
            total = s["g0"] + sum(w)
            target[k] = (s["g0"] * s["frozen"] + sum(a * x for a, (x, _) in zip(w, s["seen"]))) / total
            errs[k] = s["u"] / math.sqrt(total)
        if pool:  # neighbours: the surprise of the same band, price range and arm is shared across kinds; never a switch
            groups: dict = {}
            for k in st:
                groups.setdefault((k[0].split("_")[0], k[0].split("|")[-1], k[1], k[2]), []).append(k)
            for ks in groups.values():
                if len(ks) > 1:
                    out = partial_pool({k: (target[k] - st[k]["frozen"], errs[k]) for k in ks})
                    for c in out["cells"]:
                        target[c["cell"]] = st[c["cell"]]["frozen"] + c["shrunk"]
        week_ago = (date.fromisoformat(d) - timedelta(days=7)).isoformat()
        for k, s in st.items():
            ref = next((v for when, v, _ in reversed(s["history"]) if when <= week_ago), s["frozen"])
            s["net"], s["se"] = min(ref + MAX_WEEK, max(ref - MAX_WEEK, target[k])), errs[k]
            s["history"].append((d, s["net"], s["on"]))
    return st


def pick_of(frozen_pick: str, arms: Mapping) -> str:
    """``arms`` {name: walk state} for one leaf. The file's arm stays while on and worth more than zero; if it goes, NO_BET.
    A leaf the file does not bet takes an arm only after ON_NIGHTS nights and a worth Z_ON errors above zero."""
    if frozen_pick != "NO_BET":
        s = arms.get(frozen_pick)
        return frozen_pick if s is None or (s["on"] and s["net"] > 0) else "NO_BET"
    good = {a: s["net"] for a, s in arms.items() if s["on"] and s["nights"] >= ON_NIGHTS and s["net"] - Z_ON * s["se"] > 0}
    return max(good, key=good.get) if good else "NO_BET"


def apply(doc: Optional[Mapping], rows: Iterable[Mapping], since: Mapping = {}) -> Optional[dict]:
    """``doc`` (load_choices) plus night rows -> today's choices. A night on or before its file's ``since`` date is already in the
    prior and is not counted again. Leaves with no night are the file's own objects, unchanged."""
    if not doc:
        return doc
    priors, picked, nights = {}, {}, {}
    for cell, c in doc["cells"].items():
        line = c.get("asks") == LINE_ASKS      # W187.4 A1: a line file's se is pooled, not the games' noise: UNIT_NOISE
        for leaf in c["leaves"]:
            for arm, a in leaf["arms"].items():
                if a:
                    priors[(cell, label(leaf["when"]), arm)] = (a["net"], None if line else a.get("se"), a.get("games") or 0)
    for r in rows:
        cell = f"{r['market']}|{r['band']}"
        if not r["name"].startswith(_P) or cell not in doc["cells"] or r["through"] <= str(since.get(cell, ""))[:10]:
            continue
        arm, when = r["name"][len(_P):].split(":", 1)
        nights.setdefault(r["through"], {})[(cell, when, arm)] = (r["value"], r["games"])
    if not nights:
        return doc
    st = walk(priors, nights)
    cells = dict(doc["cells"])
    for cell in {k[0] for k in st}:
        leaves = []
        for leaf in cells[cell]["leaves"]:
            mine = {k[2]: s for k, s in st.items() if k[0] == cell and k[1] == label(leaf["when"])}
            if not mine:
                leaves.append(leaf)
                continue
            arms = dict(leaf["arms"])
            for arm, s in mine.items():
                arms[arm] = {**(arms.get(arm) or {}), "net": round(s["net"], 5), "se": round(s["se"], 5),
                             "games": (arms.get(arm) or {}).get("games", 0),
                             "fresh": {"frozen": round(s["frozen"], 5), "nights": s["nights"], "first": s["first"], "through": s["through"], "on": s["on"]}}
            leaves.append({**leaf, "arms": arms, "pick": pick_of(leaf["pick"], mine)})
        cells[cell] = {**cells[cell], "leaves": leaves}
    return {**doc, "cells": cells}


def why(rows: Iterable[Mapping], market: str, band: str, when: str, arm: str) -> list:
    """One step from an answer to its orders: that arm's nights, each with the tickers it was made of."""
    return sorted((r for r in rows if r["name"] == f"{_P}{arm}:{when}" and r["market"] == market and r["band"] == band),
                  key=lambda r: r["through"])


def since_of(sport: str, root: Path = OM.CHOICES) -> dict:
    """{cell: the date its choices file was written}."""
    out = {}
    for p in sorted(Path(root).glob(f"{sport.lower()}_*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))  # ledger-read-ok: a small committed file
        out.update({cell: d.get("as_of", "") for cell in d["cells"]})
    return out


def today(doc: Optional[Mapping], sport: str, nights_dir: Path = NIGHTS_DIR) -> Optional[dict]:
    rows = [r for r in (OM.load_lessons(nights_dir) if Path(nights_dir).is_dir() else []) if r["name"].startswith(_P)]
    return apply(doc, rows, since_of(sport)) if rows else doc


LINE_ASKS = ["gap", "ladder_gap"]
PRICES = ((0.155, "under_15c"), (0.845, "15c_to_84c"), (2.0, "84c_and_over"))


def _cell_of(r: Mapping, cells: Mapping) -> tuple:
    """(cell key, is a game line). Player cells are written in the enum's case, line cells in lower case."""
    mt, band = str(r.get("market_type")), r.get("band")
    cell = f"{mt}|{band}"
    if (cells.get(cell) or {}).get("asks") == ["price"]:
        return cell, False
    cell = f"{mt.lower()}|{band}"
    if (cells.get(cell) or {}).get("asks") == LINE_ASKS and not mt.upper().endswith(("SPREAD", "PUCK_LINE")):
        return cell, True
    return None, False


def _ours(side_of: Mapping, series: str, p: float, bid: float, ask: float) -> Mapping:
    """MODEL_FADE as the line choices define it: the side OUR price likes, only when it pays after costs."""
    ey, en = p - ask - fee_rate(series, round(ask, 4), "taker"), (1 - p) - (1 - bid) - fee_rate(series, round(1 - bid, 4), "taker")
    out = {k: v for k, v in side_of.items() if k != "MODEL_FADE"}
    if max(ey, en) > 0:
        out["MODEL_FADE"] = ("YES", ask) if ey >= en else ("NO", 1 - bid)
    return out


def evidence(rows: Iterable[Mapping], doc: Mapping, sealed, tip_of, day_of, lines=None, skipped: Optional[dict] = None) -> list:
    """Settled board-ledger rows -> one night row per cell, leaf and arm. ``doc``: the choices whose leaves ask only price
    (the rows ``challenger.cell_choice`` answers) or, with ``lines``, the game-line cells. ``lines(needed)`` answers each line row
    as of its own time: {(ticker, cell): (our p or None, ladder gap or None, why no p)}; without it line cells teach nothing.
    ``skipped`` collects line rows with no answer, by reason. First pre-start row per ticker and band; sealed, combo and
    unsettled rows never."""
    cells = doc.get("cells") or {}
    first: dict = {}
    no_tip: dict = {}
    for r in rows:
        cell, line = _cell_of(r, cells)
        if cell is None or (line and lines is None) or r.get("row_source") == "combo" or sealed(r):
            continue
        tip, ts = tip_of(r), str(r.get("ts") or "")
        try:
            y, bid, ask = float(r["outcome"]), float(r["yes_bid"]), float(r["yes_ask"])
        except (KeyError, TypeError, ValueError):
            continue
        if tip is None and line:
            no_tip[(r.get("ticker"), cell)] = str(r.get("sport")).upper()
        if tip is None or not 0 < bid <= ask < 1 or ts[:19] >= tip.strftime("%Y-%m-%dT%H:%M:%S"):
            continue
        key = (r["ticker"], cell)
        if key not in first or ts < first[key][0]:
            d = r.get("draws") or {}
            seen = (r.get("engine_p"), d.get("model_id"), str(d.get("as_of")), "market_anchor" in (d.get("inputs_stamp") or {})) if line else None
            first[key] = (ts, day_of(tip), str(r.get("sport")).upper(), y, bid, ask, r.get("candidate_arms") or {},
                          r.get("game_key") or r["ticker"], seen)
    for key, sport in no_tip.items():
        if key not in first and skipped is not None:
            skipped[f"{sport}: no game start on the row"] = skipped.get(f"{sport}: no game start on the row", 0) + 1
    needed = [{"ticker": t, "cell": c, "band": c.split("|")[1], "game_key": v[7], "sport": v[2], "ts": v[0], "mid": (v[4] + v[5]) / 2,
               "engine_p": v[8][0], "model_id": v[8][1], "as_of": v[8][2], "anchored": v[8][3]}
              for (t, c), v in first.items() if v[8] is not None]
    answers = lines(needed) if needed else {}
    got: dict = {}
    for (ticker, cell), (_, day, sport, y, bid, ask, cands, game, seen) in first.items():
        mid = (bid + ask) / 2
        series = ticker.split("-")[0]
        asked = {"price": mid}
        p = None
        if seen is not None:
            p, lg, why_none = answers.get((ticker, cell)) or (None, None, "no answer")
            if p is None:
                if skipped is not None:
                    skipped[f"{sport}: {why_none}"] = skipped.get(f"{sport}: {why_none}", 0) + 1
                continue
            asked = {"gap": p - mid, "ladder_gap": lg}
        leaf = OM.choose(doc, *cell.split("|"), asked)
        if leaf is None:
            continue
        when = label(cells[cell]["leaves"][leaf["leaf"]]["when"])
        bets = {ARM_OF[a]: (c.get("side"), c.get("price")) for a, c in cands.items() if a in ARM_OF and c}
        if mid < .155 or mid >= .845:       # POT_OF_GOLD as the choices builder defines it
            bets["POT_OF_GOLD"] = ("YES", ask) if mid < .155 else ("NO", 1 - bid)
        if seen is not None:
            bets = _ours(bets, series, p, bid, ask)
        band_of_price = next(n for top, n in PRICES if mid < top)
        for arm, (side, price) in bets.items():
            if side not in ("YES", "NO") or price is None or not 0 < price < 1:
                continue
            net = (y if side == "YES" else 1 - y) - price - fee_rate(series, round(price, 4), "taker")
            got.setdefault((day, sport, cell, arm, when), {}).setdefault(game, []).append((net, ticker, band_of_price, seen is not None))
    out = []
    for (day, sport, cell, arm, when), games in sorted(got.items()):
        means = [sum(x[0] for x in v) / len(v) for v in games.values()]
        m = sum(means) / len(means)
        se = math.sqrt(sum((a - m) ** 2 for a in means) / (len(means) - 1) / len(means)) if len(means) > 1 else UNIT_NOISE
        market, band = cell.split("|")
        row = {"layer": "execution", "name": f"{_P}{arm}:{when}", "sport": sport, "market": market, "band": band, "value": round(m, 5),
               "se": round(se, 5), "games": len(means), "through": day, "source": "exp_output/BOARD_CHALLENGER settled rows",
               "tickers": sorted(x[1] for v in games.values() for x in v)}
        flat = [x for v in games.values() for x in v]
        if flat[0][3]:                      # a game line: which price range made the night
            row["by_price"] = {n: [round(sum(a[0] for a in flat if a[2] == n) / k, 5), k]
                               for _, n in PRICES for k in [sum(1 for a in flat if a[2] == n)] if k}
        out.append(row)
    return out
