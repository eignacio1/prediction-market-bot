"""W187.4 SPEC "The replay": NBA and NHL from 2026-01-01, night by night, through ``fresh.apply`` (the live code).

Starting worths: ``line_choices_183/learn.py``'s own fit on games before 2026-01-01, its sharing test re-judged on those games
only. Each night's picks use only earlier nights. ``PYTHONPATH=src python3 12_EXPLORATORY/lines_learn_187/replay.py``"""
from __future__ import annotations

import json
import sys
from collections import Counter

import numpy as np
import pandas as pd

import common as C
from _fence import safe_out
from common import F, L

CUT = "2026-01-01"
SPORTS = ("NBA", "NHL")


def kept_on(long) -> dict:
    games = np.array(sorted(long.sport_game.unique()))
    miss, rng = Counter(), np.random.default_rng(183)
    for _ in range(L.HALVES):
        a = set(rng.choice(games, len(games) // 2, replace=False))
        fit_long = long[long.sport_game.isin(a)]
        miss += L.miss_table(L.Fit(fit_long), fit_long, long[~long.sport_game.isin(a)])
    return {s: bool(miss[s, "w"] and miss[s, "sharing"] < miss[s, "alone"] and miss[s, "sharing"] < miss[s, "zero"]) for s in L.MARKETS}


def start_doc(fit, kept, sport, seen) -> dict:
    cells = {}
    for m in L.MARKETS[sport]:
        if m in C.SEALED:
            continue
        for band in L.BANDS:
            leaves = [dict(id=n, when=w, pick=fit.pick(sport, m, band, n) if kept[sport] else "NO_BET", arms=fit.arms(sport, m, band, n))
                      for n, w in L.LEAVES.items()]
            cells[f"{m}|{band}"] = dict(asks=list(F.LINE_ASKS), games=seen.get((m, band), 0), leaves=leaves)
    return dict(schema=1, as_of=CUT, cells=cells)


def night_rows(d) -> dict:
    """{date: the lesson rows of that night}, one per cell, leaf and arm: the mean over games of each game's mean net."""
    out = {}
    for arm in L.ARMS:
        z = d[d[f"n_{arm}"].notna()]
        g = z.groupby(["date", "market", "band", "leaf", "sport_game"])[f"n_{arm}"].mean()
        for (day, m, band, leaf), v in g.groupby(level=[0, 1, 2, 3]):
            out.setdefault(day, []).append(dict(market=m, band=band, name=f"night:{arm}:{C.label(leaf)}", value=float(v.mean()),
                                                games=len(v), through=day))
    return out


def picks_of(doc) -> dict:
    return {(cell, n): (leaf["pick"] if leaf["when"] else "NO_BET")        # a leaf with no price never carries a bet
            for cell, c in doc["cells"].items() for n, leaf in zip(L.LEAVES, c["leaves"])}


def boot(diff, game, runs=2000):
    g = pd.Series(diff).groupby(np.asarray(game)).sum().to_numpy()
    rng = np.random.default_rng(187)
    sums = [g[rng.integers(0, len(g), len(g))].sum() for _ in range(runs)]
    return [round(float(np.quantile(sums, q)), 3) for q in (.05, .95)]


def run(d, base) -> pd.DataFrame:
    nights = night_rows(d)
    start = picks_of(base)
    seen, rows = [], []
    for day in sorted(nights):
        z = d[d.date == day]
        now = picks_of(F.apply(base, seen)) if seen else start
        for r in z.itertuples():
            k = (f"{r.market}|{r.band}", r.leaf)
            got = {}
            for tag, pick in (("start", start[k]), ("moving", now[k])):
                v = getattr(r, f"n_{pick}") if pick != "NO_BET" else np.nan
                got[tag], got[f"{tag}_net"] = (pick, float(v)) if pd.notna(v) else ("NO_BET", 0.0)
            rows.append(dict(date=day, market=r.market, band=r.band, leaf=r.leaf, ticker=r.ticker, game=r.sport_game, mid=r.mid, **got))
        seen.extend(nights[day])
    return pd.DataFrame(rows)


def summary(t) -> dict:
    ch = t[t.start != t.moving]
    out = dict(rows=len(t), games=int(t.game.nunique()), nights=int(t.date.nunique()),
               start_bets=int((t.start != "NO_BET").sum()), start_usd=round(float(t.start_net.sum()), 2),
               moving_bets=int((t.moving != "NO_BET").sum()), moving_usd=round(float(t.moving_net.sum()), 2),
               changed_bets=len(ch), changed_games=int(ch.game.nunique()),
               changed_answers=int(ch.groupby(["market", "band", "leaf"]).ngroups))
    for tag in ("start", "moving"):
        n = out[f"{tag}_bets"]
        out[f"{tag}_c_per_bet"] = round(100 * out[f"{tag}_usd"] / n, 2) if n else None
    added, dropped = ch[ch.moving != "NO_BET"], ch[ch.start != "NO_BET"]
    out["added_bets"], out["added_c_per_bet"] = len(added), round(100 * float(added.moving_net.mean()), 2) if len(added) else None
    out["dropped_bets"], out["dropped_c_per_bet"] = len(dropped), round(100 * float(dropped.start_net.mean()), 2) if len(dropped) else None
    diff = t.moving_net - t.start_net
    out["moving_minus_start_usd"], out["ci90"] = round(float(diff.sum()), 2), boot(diff, t.game) if len(ch) else [0.0, 0.0]
    out["verdict"] = "not tested" if len(ch) < 20 else ("no worse" if diff.sum() >= 0 else "worse")
    return out


def main(as_built: bool = False):
    """``as_built``: SPEC A1 undone (the file's pooled error read as game noise). Shown beside the judged run, never judged."""
    d = C.rows()
    before, after = d[d.date < CUT], d[(d.date >= CUT) & d.sport.isin(SPORTS) & ~d.market.isin(C.SEALED)]
    long = L.longform(before)
    fit, kept = L.Fit(long), kept_on(long)
    seen = {k: int(v) for k, v in before.groupby(["market", "band"]).sport_game.nunique().items()}
    out = {"cut": CUT, "kept_on_games_before_the_cut": kept, "rows_before": len(before), "sports": {}}
    tables = []
    for sport in SPORTS:
        base = start_doc(fit, kept, sport, seen)
        if as_built:       # apply() takes the file's se unless the cell reads as a line cell
            for c in base["cells"].values():
                c["asks"] = F.LINE_ASKS + ["as_built"]
        start = picks_of(base)
        z = after[after.sport == sport]
        t = run(z, base)
        s = summary(t)
        s["start_leaves_betting"] = sum(p != "NO_BET" for p in start.values())
        s["end_leaves_betting"] = sum(p != "NO_BET" for p in picks_of(F.apply(base, [r for v in night_rows(z).values() for r in v])).values())
        s["by_price"] = {name: summary(t[(t.mid >= lo) & (t.mid < hi)]) for lo, hi, name in
                         ((0, .155, "under_15c"), (.155, .845, "15c_to_84c"), (.845, 1.01, "84c_and_over")) if ((t.mid >= lo) & (t.mid < hi)).any()}
        out["sports"][sport] = s
        t["sport"] = sport
        tables.append(t)
        print(sport, json.dumps({k: v for k, v in s.items() if k != "by_price"}), flush=True)
    safe_out(C.HERE / ("replay_as_built.json" if as_built else "replay.json")).write_text(json.dumps(out, indent=1) + "\n")
    all_t = pd.concat(tables)
    all_t[all_t.start != all_t.moving].to_csv(safe_out(C.HERE / ("changed_as_built.csv.gz" if as_built else "changed.csv.gz")), index=False, float_format="%.4f")


if __name__ == "__main__":
    main("--as-built" in sys.argv)
