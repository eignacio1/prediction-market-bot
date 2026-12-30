"""W186.4 steps 2-4 (SPEC.md): 184.3's rule, unchanged. Baseball: ten tests under one Holm. Football: two one-sided tests on this
September and October only, their own Holm. ``orders`` is 185.3's, copied.
    python3 score.py exists                 (before any score: what is quoted)
    python3 score.py judge [--old <185.3 raw>]   (judged once)"""
from __future__ import annotations

import argparse
import hashlib
import gzip
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / "src"), str(HERE.parent), str(HERE.parent / "resting_184"), str(HERE.parent / "nba_props_tree_182")]

import pull as P  # noqa: E402  (first: analyze puts other folders' pull.py on the path)
import analyze  # noqa: E402
import resting as R  # noqa: E402  (184.3: quote, limit_price, first_fill, describe, judge)
from _fence import safe_out  # noqa: E402
from prediction_market_bot.decision_trees.arm_costs.choice_cost import price_range  # noqa: E402
from prediction_market_bot.quant.money import fee_rate  # noqa: E402

PLACE, CANCEL, OFFER = 240, 30, "inside1"
FEE_CHANGE = "2026-08-07"
KINDS = {"KXMLBHIT": ("MLB", "MLB_PLAYER_PROP_HITS"), "KXMLBHR": ("MLB", "MLB_PLAYER_HOME_RUNS"),
         "KXMLBTB": ("MLB", "MLB_PLAYER_TOTAL_BASES"), "KXMLBKS": ("MLB", "MLB_PLAYER_STRIKEOUTS"),
         "KXMLBHRR": ("MLB", "MLB_PLAYER_HITS_RUNS_RBIS"), "KXNFLREC": ("NFL", "NFL_PLAYER_RECEPTIONS"),
         "KXNFLPASSYDS": ("NFL", "NFL_PLAYER_PASS_YDS")}
JUDGED_NFL = {("KXNFLREC", "under"), ("KXNFLPASSYDS", "over")}


def orders(candles, start, day, settle, series):
    """The two orders of one market (none when there is no two-sided quote at the placing time)."""
    ts = [c[0] for c in candles]
    t, end = start - 60 * PLACE, start - 60 * CANCEL
    q = R.quote(candles, ts, t)
    if q is None:
        return
    q_end = R.quote(candles, ts, end)
    at = f"{day}T12:00:00+00:00"
    mid = (q[0] + q[1]) / 2
    for side in ("over", "under"):
        over = side == "over"
        pay = settle if over else 1 - settle

        def take(b, a):
            p = a if over else 1 - b
            return pay - p - fee_rate(series, round(p, 4), "taker", at=at)

        price = R.limit_price(OFFER, side, *q)
        if price is None:
            continue
        worst, best = R.first_fill(candles, ts, t, end, side, price)
        net = pay - price - fee_rate(series, price, "maker", at=at)
        row = dict(side=side, price=price, range=price_range(mid), net=net, worst=worst is not None, best=best is not None,
                   take_now=take(*q), take_late=take(*q_end) if q_end else 0.0, spread=q[1] - q[0], mid=mid, pay_yes=settle)
        row["contracts"] = 0.0 if worst is None else sum(c[5] for c in candles[R.bisect_right(ts, worst - 1):R.bisect_right(ts, end)])
        for k, f in (("worst", worst), ("best", best)):
            m = R.quote(candles, ts, f + 300) if f is not None else None
            row[f"move_{k}"] = None if m is None else ((m[0] + m[1]) / 2 if over else 1 - (m[0] + m[1]) / 2) - price
        yield row


def files(raw: Path, sport: str) -> list:
    return sorted((raw / sport).glob("*.json.gz"))


def played() -> set:
    """(gid, player id) of every batter with a plate appearance and every starting pitcher."""
    out = set()
    for g in P.schedule():
        for r in P.load(P.RAW / "mlb_box" / f"{g['gid']}.json.gz"):
            if r.get("pa"):
                out.add((g["gid"], r["pid"], "bat"))
            if r.get("gs") == 1:
                out.add((g["gid"], r["pid"], "start"))
    return out


def load(raw: Path, sport: str, before: str, seen: set | None = None):
    digest, rows, table = hashlib.sha256(), [], {}
    for f in files(raw, sport):
        blob = f.read_bytes()
        digest.update(f.name.encode() + hashlib.sha256(blob).digest())
        g = json.loads(gzip.decompress(blob))
        game, day, start = f"{sport}:{g['game']['gid']}", g["game"]["date"], g["game"]["start"]
        if day >= before:
            raise SystemExit(f"a game outside the test: {f}")
        for m in g["rows"]:
            c = m["candles"]
            t = table.setdefault(m["series"], {"markets": 0, "with_candles": 0, "quoted_at_240": 0, "quoted_2c": 0, "settled": 0,
                                              "spreads": [], "trades": [], "games": set(), "quoted_games": set(), "first": "9", "last": "0"})
            t["markets"] += 1
            t["with_candles"] += bool(c)
            t["settled"] += m["settle"] is not None
            t["games"].add(game)
            t["first"], t["last"] = min(t["first"], day), max(t["last"], day)
            q = R.quote(c, [x[0] for x in c], start - 60 * PLACE)
            if q:
                t["quoted_at_240"] += 1
                t["spreads"].append(q[1] - q[0])
                if round(q[1] - q[0], 4) >= .02:
                    t["quoted_2c"] += 1
                    t["quoted_games"].add(game)
            t["trades"].append(sum(x[5] for x in c if start - 60 * PLACE < x[0] <= start - 60 * CANCEL))
            if m["settle"] is None:
                continue
            for r in orders(c, start, day, float(m["settle"]), m["series"]):
                r.update(game=game, date=day, stat=m["series"], ticker=m["ticker"], week=g["game"].get("week"),
                         played=None if seen is None else (g["game"]["gid"], m["pid"], "start" if m["series"] == "KXMLBKS" else "bat") in seen)
                rows.append(r)
    for t in table.values():
        t["games"], t["quoted_games"] = len(t["games"]), len(t["quoted_games"])
        v = t.pop("spreads")
        t["median_spread"] = round(float(np.median(v)), 4) if v else None
        t["median_contracts_240_to_30"] = round(float(np.median(t.pop("trades"))), 1)
    d = pd.DataFrame(rows)
    d["w_worst"] = np.where(d.worst, d.net, 0.0)
    d["w_best"] = np.where(d.best, d.net, 0.0)
    d["post_take"] = np.where(d.worst, d.net, d.take_late)
    d["block"] = 0
    for s in d.stat.unique():
        i = d.stat == s
        games = d.loc[i, ["game", "date"]].drop_duplicates()
        d.loc[i, "block"] = d.loc[i, "date"].map(dict(zip(games.date, analyze.blocks(games))))
    return d, table, digest.hexdigest()


def verdict(r: dict) -> str:
    return "pass" if r["pass"] else "fail" if r["games_needed_for_2c"] <= r["games"] else "short"


def judge(d: pd.DataFrame) -> dict:
    kinds = R.judge(d)
    for k, r in kinds.items():
        s, side = k.split(":")
        t = d[(d.stat == s) & (d.side == side)]
        r["verdict"], r["se"], r["through"] = verdict(r), round(R.se_clustered(t, "w_worst"), 5), str(t.date.max())[:10]
    return kinds


def part(t: pd.DataFrame) -> dict:
    return {"orders": len(t), "games": int(t.game.nunique()), "worth": R.ci(t, "w_worst"), "take_now": R.ci(t, "take_now")}


def beside(d: pd.DataFrame) -> dict:
    """What is reported next to the verdict, never judged."""
    out = {"ranges": {f"{s}:{side}:{rg}": R.describe(t) for (s, side, rg), t in d.groupby(["stat", "side", "range"])}, "hit": {}}
    for s, t in d[d.side == "over"].groupby("stat"):
        out["hit"][s] = {"markets": len(t), "games": int(t.game.nunique()), "mid": round(float(t.mid.mean()), 4),
                         "hit": round(float(t.pay_yes.mean()), 4), "hit_minus_mid": R.ci(t.assign(gap=t.pay_yes - t.mid), "gap")}
    return out


def main() -> None:
    a = argparse.ArgumentParser()
    a.add_argument("step", choices=("exists", "judge"))
    a.add_argument("--old", type=Path)
    o = a.parse_args()
    seen = played()
    mlb, mlb_table, h1 = load(P.RAW, "MLB", P.END, seen)
    nfl, nfl_table, h2 = load(P.RAW, "NFL", P.END)
    exists = {**mlb_table, **nfl_table}
    if o.step == "exists":                         # prints no settlement, fill or worth
        for s, t in exists.items():
            print(s, t)
        safe_out(HERE / "EXISTS.json").write_text(json.dumps(exists, indent=1) + "\n")
        return
    res = {"inputs_sha256": [h1, h2], "rule": [OFFER, PLACE, CANCEL], "exists": exists}
    judged = nfl[[(s, x) in JUDGED_NFL for s, x in zip(nfl.stat, nfl.side)]]
    res["baseball"] = {"tried": 0, "kinds": judge(mlb), **beside(mlb)}
    res["baseball"]["tried"] = len(res["baseball"]["kinds"])
    res["baseball"]["fee_periods"] = {f"{s}:{x}": {"before_2026-08-07": part(t[t.date < FEE_CHANGE]), "from_2026-08-07": part(t[t.date >= FEE_CHANGE])}
                                     for (s, x), t in mlb.groupby(["stat", "side"])}
    res["baseball"]["did_not_play"] = {
        f"{s}:{x}": {"orders": len(t), "no_play": int((~t.played.astype(bool)).sum()),
                     "no_play_filled": int((~t.played.astype(bool) & t.worst).sum()),
                     "no_play_paid_yes": int((t.pay_yes[~t.played.astype(bool)] == 1).sum()),
                     "no_play_paid_part": int((~t.pay_yes[~t.played.astype(bool)].isin([0.0, 1.0])).sum()),
                     "no_play_worth_sum": round(float(t.w_worst[~t.played.astype(bool)].sum()), 4),
                     "worth_played_only": R.ci(t[t.played.astype(bool)], "w_worst")}
        for (s, x), t in mlb.groupby(["stat", "side"])}
    res["football"] = {"kinds": judge(judged), "not_judged_sides": {
        f"{s}:{x}": part(t) for (s, x), t in nfl.groupby(["stat", "side"]) if (s, x) not in JUDGED_NFL}, **beside(nfl)}
    res["football"]["weeks"] = {f"{s}:{x}": {"weeks_1_3": part(t[t.week <= 3]), "weeks_4_on": part(t[t.week >= 4])}
                               for (s, x), t in judged.groupby(["stat", "side"])}
    if o.old:
        old = load(o.old, "NFL", "2026-08-01")[0]
        both = pd.concat([old, nfl])
        res["football"]["pooled_with_2025_26_shown_only"] = {
            f"{s}:{x}": part(both[(both.stat == s) & (both.side == x)]) for s, x in sorted(JUDGED_NFL)}
    safe_out(HERE / "RESULT.json").write_text(json.dumps(res, indent=1) + "\n")
    for sport in ("baseball", "football"):
        for k, r in sorted(res[sport]["kinds"].items()):
            w = r["worth_worst"]
            print(f"{k:24s} g={r['games']:4d} n={r['orders']:5d} fill {r['fill_worst']:.3f}/{r['fill_best']:.3f} worth {100*w['mean']:+.2f}c "
                  f"se {100*r['se']:.2f} lo {100*w['lo']:+.2f} best {100*r['worth_best']['mean']:+.2f} take {100*r['take_now']['mean']:+.2f} "
                  f"p_holm {r['p_holm']} halves {r['halves']} need {r['games_needed_for_2c']} {r['verdict']}")


if __name__ == "__main__":
    main()
