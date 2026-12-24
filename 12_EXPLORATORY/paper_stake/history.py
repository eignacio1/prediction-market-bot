#!/usr/bin/env python3
"""W177.4 step 4: paper stakes on the 1,305 priced NBA games, each month sized from earlier months only. EXPLORATORY.

    PYTHONPATH=src python3 12_EXPLORATORY/paper_stake/history.py  -> HISTORY.md, saved_slate.csv

Per month: leaves (family x time x favourite price bin x move) get the best of RIDE / FADE / FOLLOW on the older half of the
earlier games (net > 0, >= 20 rows), its Record on the newer half, and every routed contract of the month is sized by
``paper_stake.size``. One bet per (contract, side), at its latest time before tip. Every outcome used predates 2026-11-01.
"""
import csv
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[1] / "src")]
from _fence import safe_out  # noqa: E402

from prediction_market_bot.c4_risk_engine import paper_stake as ps  # noqa: E402
from prediction_market_bot.decision_trees import row_sizing as rs  # noqa: E402
from prediction_market_bot.quant.money import fee  # noqa: E402

ROWS = HERE.parent / "tree_refit_nba" / "rows_w173_1.csv.gz"
SERIES = {"winner": "KXNBAGAME", "spread": "KXNBASPREAD", "total": "KXNBATOTAL", "teamtotal": "KXNBATEAMTOTAL"}
BINS = (0.5, 0.65, 0.8, 0.85, 0.92, 0.98)
BAND_ORDER = {"T1": 0, "T2": 1, "H2": 2, "T3": 3}
ARMS = ("RIDE", "FADE", "FOLLOW")
MIN_LEAF = 20


def load() -> pd.DataFrame:
    d = pd.read_csv(ROWS)
    assert d.date.max() < "2026-11-01", "sealed outcomes"
    d["mid"] = (d.bid + d.ask) / 2
    fav = np.maximum(d.mid, 1 - d.mid)
    d["bin"] = np.searchsorted(BINS, fav, side="right")
    d = d[(d["bin"] >= 1) & (d["bin"] < len(BINS))].copy()
    d["mv"] = np.where(d.move >= 0.005, "up", np.where(d.move <= -0.005, "down", "flat"))
    d["leaf"] = d.family + "|" + d.band + "|" + d["bin"].astype(str) + "|" + d.mv
    fees = {}

    def cost(series, paid):
        k = (series, round(float(paid), 4))
        if k not in fees:
            fees[k] = fee(series, k[1], 100) / 100 if 0 < k[1] < 1 else np.nan
        return paid + fees[k]

    series = d.family.map(SERIES)
    cy = np.array([cost(s, p) for s, p in zip(series, d.ask)])
    cn = np.array([cost(s, p) for s, p in zip(series, 1 - d.bid)])
    fav_yes = d.mid > 0.5
    sides = {"RIDE": np.where(fav_yes, 1, -1), "FADE": np.where(fav_yes, -1, 1),
             "FOLLOW": np.where(d.move >= 0.005, 1, np.where(d.move <= -0.005, -1, 0))}
    for arm, s in sides.items():
        d[f"side_{arm}"] = s
        d[f"cost_{arm}"] = np.where(s > 0, cy, np.where(s < 0, cn, np.nan))
        d[f"net_{arm}"] = np.where(s > 0, d.y, 1 - d.y) - d[f"cost_{arm}"]
        d.loc[s == 0, f"net_{arm}"] = np.nan
    return d


def evidence(past: pd.DataFrame) -> dict:
    """{leaf: (arm, Record on the newer half, or None)} from earlier months only."""
    games = past[["date", "game"]].drop_duplicates().sort_values(["date", "game"]).game.tolist()
    older = past.game.isin(set(games[: len(games) // 2]))
    fit, unseen = past[older], past[~older]
    chosen = {}
    for arm in ARMS:
        g = fit.dropna(subset=[f"net_{arm}"]).groupby(["leaf", "game"])[f"net_{arm}"].agg(["mean", "size"])
        t = g.groupby("leaf").agg(net=("mean", "mean"), rows=("size", "sum"))
        for leaf, r in t[(t.rows >= MIN_LEAF) & (t.net > 0)].iterrows():
            if leaf not in chosen or r.net > chosen[leaf][1]:
                chosen[leaf] = (arm, r.net)
    out = {}
    for leaf, (arm, _) in chosen.items():
        v = unseen[unseen.leaf == leaf].dropna(subset=[f"net_{arm}"]).groupby("game")[f"net_{arm}"].mean()
        rec = None
        if len(v) >= 2:
            rec = ps.Record(float(v.mean()), int(len(v)), float(v.std(ddof=1) / np.sqrt(len(v))))
        out[leaf] = (arm, rec)
    return out


def book(month: pd.DataFrame, ev: dict) -> list:
    """One bet per (contract, side) of the month's routed leaves, sized before limits."""
    rows = []
    for leaf, (arm, rec) in ev.items():
        for r in month[(month.leaf == leaf) & (month[f"side_{arm}"] != 0)].to_dict("records"):
            side = "yes" if r[f"side_{arm}"] > 0 else "no"
            rows.append((BAND_ORDER[r["band"]], r, side, leaf, arm, rec, r[f"cost_{arm}"], r[f"net_{arm}"]))
    last = {}
    for _, r, side, leaf, arm, rec, cost, net in sorted(rows, key=lambda x: x[0]):
        p = ps.size(True, rec, float(cost))
        last[(r["date"], r["ticker"], side)] = {
            "date": r["date"], "ticker": r["ticker"], "side": side, "price_yes": float(r["mid"]), "leaf": leaf, "arm": arm,
            "stake_usd": p.usd, "step": p.step, "why": p.why, "cost": float(cost), "net": float(net)}
    return list(last.values())


def pnl(bets: list, key: str = "stake_usd") -> float:
    """Dollars: stake buys stake / cost contracts."""
    return float(sum(b[key] / b["cost"] * b["net"] for b in bets))


def saved_slate(d: pd.DataFrame) -> None:
    """One night through the wired row sizing with the switch on: a size and a reason on every contract."""
    import os
    march = d[d.date.str.startswith("2026-03")]
    day = march.groupby("date").game.nunique().idxmax()
    ev = evidence(d[d.date < "2026-03-01"])
    night = d[d.date == day].sort_values("band", key=lambda s: s.map(BAND_ORDER)).drop_duplicates("ticker", keep="last")
    os.environ[ps.SWITCH_ENV] = "on"
    out = []
    for r in night.to_dict("records"):
        arm = ev.get(r["leaf"], (None, None))[0]
        side = None
        if arm and r[f"side_{arm}"]:
            side = "yes" if r[f"side_{arm}"] > 0 else "no"
        row = {"market_ticker": r["ticker"], "market_type": "x", "band": "T1", "mid": r["mid"], "yes_bid": r["bid"], "yes_ask": r["ask"]}
        branch = "NO_BET" if side is None else ("MOMENTUM" if arm == "FOLLOW" else arm)
        got = rs.row_decision(row, {"branch": branch, "arm": branch, "side": side, "leaf_id": "history|" + r["leaf"]})
        assert got and "paper_stake_why" in got, r["ticker"]
        out.append({"date": day, "ticker": r["ticker"], "side": side or "", "price_yes": round(r["mid"], 3),
                    "step": got["paper_evidence_step"], "stake_usd": got["paper_stake_usd"], "why": got["paper_stake_why"]})
    after = {b["ticker"]: b for b in ps.apply_limits([b for b in out if b["side"]])}
    for b in out:
        a = after.get(b["ticker"], b)
        b["after_limits_usd"], b["cut_by"] = a["stake_usd"], "+".join(a.get("limits", []))
    with open(safe_out(HERE / "saved_slate.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)


def main() -> None:
    d = load()
    months = sorted(d.date.str[:7].unique())
    lines = ["# W177.4 real history: NBA 2025-26, each month sized from earlier months only", "",
             "| month | games | leaves routed | contracts | measuring / unseen | flat $ | paper before limits $ | paper $ | "
             "flat P&L $ | paper P&L $ |", "|---|---|---|---|---|---|---|---|---|---|"]
    tot = Counter()
    for m in months:
        past, now = d[d.date.str[:7] < m], d[d.date.str[:7] == m]
        ev = evidence(past) if len(past) else {}
        bets = book(now, ev)
        cut = []
        for day in sorted({b["date"] for b in bets}):
            cut.extend(ps.apply_limits([b for b in bets if b["date"] == day]))
        steps = Counter(b["step"] for b in bets)
        row = {"contracts": len(bets), "measuring": steps[ps.MEASURING], "unseen": steps[ps.UNSEEN], "flat": float(len(bets)),
               "before": sum(b["stake_usd"] for b in bets), "paper": sum(b["stake_usd"] for b in cut),
               "flat_pnl": float(sum(b["net"] / b["cost"] for b in bets)), "paper_pnl": pnl(cut)}
        tot.update(row)
        lines.append(f"| {m} | {now.game.nunique()} | {len(ev)} | {row['contracts']:,} | {row['measuring']:,} / {row['unseen']:,} | "
                     f"{row['flat']:,.0f} | {row['before']:,.0f} | {row['paper']:,.0f} | {row['flat_pnl']:+.1f} | {row['paper_pnl']:+.1f} |")
    lines.append(f"| all | {d.game.nunique()} |  | {tot['contracts']:,} | {tot['measuring']:,} / {tot['unseen']:,} | {tot['flat']:,.0f} | "
                 f"{tot['before']:,.0f} | {tot['paper']:,.0f} | {tot['flat_pnl']:+.1f} | {tot['paper_pnl']:+.1f} |")
    safe_out(HERE / "HISTORY.md").write_text("\n".join(lines) + "\n")
    saved_slate(d)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
