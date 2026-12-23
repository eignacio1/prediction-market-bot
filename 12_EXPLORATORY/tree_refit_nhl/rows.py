"""W173.2 rows: one row per market x time point from cached candles, plus point-in-time factors. No outcome is read here."""
import gzip
import json
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

from pull import ALIAS, CACHE

HOURS = (24, 6, 2, 0)
PREV = {6: 24, 2: 6, 0: 2}
FAMILY = {"KXNHLTOTAL": "total", "KXNHLSPREAD": "spread", "KXNHLGAME": "winner", "KXNHLGOAL": "goal"}
BINS = ((0.50, "50-60"), (0.60, "60-75"), (0.75, "75-85"), (0.85, "85-92"), (0.92, "92-98"))
SPLIT = "2026-02-01"


def quote(candles, target):
    """Last candle ending at or before target, at most 6 h old, two-sided and at most 15c wide."""
    c = None
    for x in candles:
        if x["end_period_ts"] <= target:
            c = x
    if c is None or target - c["end_period_ts"] > 6 * 3600:
        return None
    try:
        bid, ask = float(c["yes_bid"]["close"]), float(c["yes_ask"]["close"])
    except (TypeError, ValueError, KeyError):
        return None
    if not (bid >= 0.01 - 1e-9 and ask <= 0.99 + 1e-9 and -1e-9 <= ask - bid <= 0.15 + 1e-9):
        return None
    return {"bid": bid, "ask": ask, "mid": round((bid + ask) / 2, 5), "vol": float(c.get("volume") or 0),
            "age": target - c["end_period_ts"]}


def price_bin(p):
    if p > 0.98 + 1e-9:
        return None
    return [n for lo, n in BINS if p >= lo - 1e-9][-1]


def load(extra=False):
    """Price rows from the drawn games; extra=True adds the judge games pulled for the OVERS test only (SPEC amendment 1)."""
    rows, counts = [], Counter()
    files = sorted((CACHE / "candles").glob("*.json.gz"))
    if extra:
        files += sorted((CACHE / "candles_extra").glob("*.json.gz"))
    for f in files:
        d = json.load(gzip.open(f, "rt"))
        counts["games_pulled"] += 1
        for r in d["rungs"]:
            m = r["market"]
            series = m["ticker"].split("-")[0]
            counts["markets"] += 1
            q = {h: quote(r["candles"], d["start"] - h * 3600) for h in HOURS}
            counts["markets_no_last_quote"] += q[0] is None
            for h in HOURS:
                x = q[h]
                if x is None:
                    continue
                fav_yes = x["mid"] >= 0.5
                p = x["mid"] if fav_yes else 1 - x["mid"]
                pb = price_bin(p)
                prev = q.get(PREV.get(h))
                delta = None if prev is None else x["mid"] - prev["mid"]
                fd = None if delta is None else (delta if fav_yes else -delta)
                mv = "na" if fd is None else "up" if fd >= 0.02 - 1e-9 else "down" if fd <= -0.02 + 1e-9 else "flat"
                rows.append({"game_id": d["game_id"], "ticker": m["ticker"], "series": series, "family": FAMILY[series], "h": h,
                             **x, "spread": round(x["ask"] - x["bid"], 4), "fav_yes": fav_yes, "bin": pb, "move": mv,
                             "prev_mid": None if prev is None else prev["mid"]})
    return pd.DataFrame(rows), dict(counts)


def outcomes():
    """YES settlement value by ticker, from the market lists. Read only after the price table is built."""
    out = {}
    for f in CACHE.glob("list_*.json.gz"):
        for m in json.load(gzip.open(f, "rt")):
            v = m.get("settlement_value_dollars")
            if v in (None, ""):
                v = {"yes": 1.0, "no": 0.0}.get(m.get("result"))
            if v is not None:
                out[m["ticker"]] = float(v)
    return out


def shot_features(e):
    dx, y = 89 - e.x.abs(), e.y.astype(float)
    X = pd.DataFrame({"dist": np.hypot(dx, y), "angle": np.degrees(np.arctan2(y.abs(), dx.clip(lower=0.1)))})
    for t in ("wrist", "snap", "slap", "backhand", "tip-in", "deflected", "wrap-around"):
        X[t] = (e.shot_type == t).astype(int)
    return X


def shots(path):
    e = pd.read_parquet(path)
    return e[e.type.isin(("goal", "shot-on-goal", "missed-shot"))].dropna(subset=["x", "y", "owner_team_id"])


def factors(store):
    """game_id -> {b2b, backup, teams, xg_total, xg_share{kalshi code}}: each from games before this one only."""
    store = Path(store)
    g = pd.read_parquet(store / "games_2025.parquet")
    g = g[g.game_type.isin((2, 3))].sort_values(["start_time_utc", "game_id"])
    fit = shots(store / "events_2024.parquet")
    model = LogisticRegression(max_iter=2000).fit(shot_features(fit), (fit.type == "goal").astype(int))
    cur = shots(store / "events_2025.parquet")
    cur = cur.assign(xg=model.predict_proba(shot_features(cur))[:, 1])
    xg = cur.groupby(["game_id", "owner_team_id"]).xg.sum().to_dict()
    box = pd.read_parquet(store / "box_players_2025.parquet")
    starter = {(r.game_id, int(r.team_id)): r.player_id for r in box[box.starter == True].itertuples()}  # noqa: E712
    played, starts, hist, out = defaultdict(set), defaultdict(Counter), defaultdict(list), {}
    for r in g.itertuples():
        day = datetime.strptime(str(r.game_date_et)[:10], "%Y-%m-%d")
        sides = ((int(r.home_team_id), ALIAS.get(r.home, r.home)), (int(r.away_team_id), ALIAS.get(r.away, r.away)))
        b2b = any(day - timedelta(days=1) in played[t] for t, _ in sides)
        backup = None
        for t, _ in sides:
            s = starter.get((r.game_id, t))
            if s is not None and starts[t]:
                backup = bool(backup) or s != starts[t].most_common(1)[0][0]
        share, level = {}, []
        for t, code in sides:
            last = hist[t][-10:]
            if len(last) >= 5:
                f, a = sum(x for x, _ in last), sum(x for _, x in last)
                share[code] = f / (f + a)
                level.append((f + a) / len(last))
        out[int(r.game_id)] = {"b2b": b2b, "backup": backup, "teams": [c for _, c in sides], "share": share,
                               "xg_total": float(np.mean(level)) if len(level) == 2 else None,
                               "date": str(r.game_date_et)[:10], "fit": str(r.game_date_et)[:10] < SPLIT}
        h, a = sides[0][0], sides[1][0]
        xh, xa = float(xg.get((r.game_id, h), 0)), float(xg.get((r.game_id, a), 0))
        hist[h].append((xh, xa))
        hist[a].append((xa, xh))
        for t, _ in sides:
            played[t].add(day)
            s = starter.get((r.game_id, t))
            if s is not None:
                starts[t][s] += 1
    return out
