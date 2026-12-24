"""W176.2 comparison 2: the new model and the plain walk against Kalshi's price, 2025-26.

Run: python3 price.py build <kalshi cache>   (writes price_games.csv, the joined table)
     python3 price.py score                  (reads price_games.csv only)

Declared before the first score: the primary model is the one comparison 1 scored (no pre-game SDs). The engine-matching mode
(SD 13.5 / 19, what the board would pass) is reported beside it as secondary. Both, and the walk, get the SAME pre-game means,
read off Kalshi's last pre-tip mids with SD 13.5 / 19.
"""
import glob
import json
import math
import sys
from pathlib import Path
from statistics import NormalDist

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402
sys.path.insert(0, str(HERE))
from prediction_market_bot.nba_engine import rest_of_game as R  # noqa: E402
from prediction_market_bot.quant import inplay_nba as q  # noqa: E402
from prediction_market_bot.quant.inference import cluster_bootstrap  # noqa: E402
from prediction_market_bot.quant.money import fee  # noqa: E402
from pull import SD_MARGIN, SD_TOTAL  # noqa: E402

TABLE_CSV = HERE / "price_games.csv"
MODELS = ("new", "walk", "engine_mode")
CLIP, MAX_SPREAD = 0.001, 0.10


def quote(cache: Path, ticker: str, lo: float, hi: float, first: bool = False):
    """(bid, ask, minute) of the last (or first) two-sided candle whose minute ends in [lo, hi]; None if there is none."""
    f = cache / f"candles_{ticker}.json"
    if not f.exists():
        return None
    rows = []
    for c in json.loads(f.read_text()).get("candlesticks", []):
        bid, ask = (c.get("yes_bid") or {}).get("close"), (c.get("yes_ask") or {}).get("close")
        if lo <= c["end_period_ts"] <= hi and bid is not None and ask is not None and 0 < float(bid) <= float(ask) < 1:
            rows.append((float(bid), float(ask), c["end_period_ts"]))
    return (rows[0] if first else rows[-1]) if rows else None


def clock_marks(stats: dict) -> dict:
    """Wall clock and score at tip, half and end of Q3, and the final, from game_stats (events arrive newest first)."""
    periods = {p["period_number"]: p["events"] for p in stats["pbp"]["periods"]}
    out = {"tip": [e for e in periods[1] if e.get("event_type") == "startperiod"][-1]["wall_clock"]}
    for name, n in (("half", 2), ("q3", 3)):
        end = next(e for e in periods[n] if e.get("event_type") == "endperiod")
        out.update({name: end["wall_clock"], f"{name}_h": end["home_points"], f"{name}_a": end["away_points"]})
    last = periods[max(periods)][0]
    out.update(final_h=last["home_points"], final_a=last["away_points"])
    return out


def build(cache: Path) -> None:
    keys = json.loads((cache / "sample.json").read_text())["keys"]
    markets = {}
    for f in glob.glob(str(cache / "list_*.json")):
        markets.update({m["ticker"]: m for m in json.loads(Path(f).read_text())["markets"]})
    rows, dropped = [], {}

    def drop(why):
        dropped[why] = dropped.get(why, 0) + 1

    for key in sorted(keys):
        home = key[-3:]
        sf = cache / f"stats_{key}.json"
        try:
            row = dict(key=key, **clock_marks(json.loads(sf.read_text())))
        except (FileNotFoundError, KeyError, IndexError, StopIteration):
            drop("no game clock")
            continue
        tip, half, q3 = row["tip"], row["half"], row["q3"]
        win = f"KXNBAGAME-{key}-{home}"
        pre = quote(cache, win, tip - 3600, tip)
        tot_file = glob.glob(str(cache / f"candles_KXNBATOTAL-{key}-*.json"))
        tot = Path(tot_file[0]).stem.replace("candles_", "") if tot_file else None
        pre_t = quote(cache, tot, tip - 3600, tip) if tot else None
        if pre is None or pre_t is None:
            drop("no pre-tip winner or total quote")
            continue
        row["m"] = SD_MARGIN * NormalDist().inv_cdf(min(max((pre[0] + pre[1]) / 2, 0.02), 0.98))
        row["t"] = markets[tot]["floor_strike"] + SD_TOTAL * NormalDist().inv_cdf(min(max((pre_t[0] + pre_t[1]) / 2, 0.02), 0.98))
        # half-time: the minute containing the horn, a DIFFERENT quote two or more minutes later, the end of Q3
        minute = 60 * math.ceil(half / 60)
        at_half = quote(cache, win, minute - 600, minute)
        later = quote(cache, win, minute + 120, q3, first=True)
        end_q3 = quote(cache, win, minute + 120, 60 * math.ceil(q3 / 60))
        for name, v in (("half", at_half), ("later", later), ("q3end", end_q3)):
            row[f"win_{name}_bid"], row[f"win_{name}_ask"] = (v[0], v[1]) if v else (np.nan, np.nan)
        for kind, series in (("spread", "KXNBA1HSPREAD"), ("total", "KXNBA1HTOTAL")):
            found = glob.glob(str(cache / f"candles_{series}-{key}-*.json"))
            row.update({f"{kind}_ticker": "", f"{kind}_line": np.nan, f"{kind}_home_side": np.nan, f"{kind}_bid": np.nan,
                        f"{kind}_ask": np.nan, f"{kind}_y": np.nan, f"{kind}_result": ""})
            if not found:
                continue
            tk = Path(found[0]).stem.replace("candles_", "")
            mk = markets[tk]
            is_home = tk.split("-")[2].rstrip("0123456789") == home
            margin, total = row["half_h"] - row["half_a"], row["half_h"] + row["half_a"]
            y = (total if kind == "total" else (margin if is_home else -margin)) > mk["floor_strike"]
            v = quote(cache, tk, tip - 3600, tip)
            row.update({f"{kind}_ticker": tk, f"{kind}_line": mk["floor_strike"], f"{kind}_home_side": float(is_home),
                        f"{kind}_y": float(y), f"{kind}_result": mk.get("result") or ""})
            if v:
                row[f"{kind}_bid"], row[f"{kind}_ask"] = v[0], v[1]
        rows.append(row)
    d = pd.DataFrame(rows)
    d.to_csv(safe_out(TABLE_CSV), index=False)
    print(f"sample {len(keys)}, joined {len(d)}, dropped {dropped}")
    for kind in ("spread", "total"):
        ok = d[f"{kind}_result"].isin(["yes", "no"])
        wrong = int(((d[f"{kind}_result"] == "yes") != (d[f"{kind}_y"] == 1))[ok].sum())
        print(f"1H {kind}: results disagreeing with the game clock score {wrong} of {int(ok.sum())}")


def probs(table: dict, r, model: str, seed: int) -> dict:
    """{'1h_spread', '1h_total', 'half_win'} for one game."""
    out = {}
    margin, total = r.half_h - r.half_a, r.half_h + r.half_a
    side = 1.0 if r.spread_home_side == 1 else -1.0
    if model == "walk":
        w = table["walk"]
        for kind, mean, var, line in (("spread", side * r.m, w["sigma2_margin"], r.spread_line),
                                      ("total", r.t, w["sigma2_total"], r.total_line)):
            out[f"1h_{kind}"] = 1 - NormalDist(mean / 2, math.sqrt(var * 24)).cdf(line) if line == line else np.nan
        out["half_win"] = q.p_home_win(margin, 24.0, r.m, w["sigma2_margin"])
        return out
    sd = dict(sd_margin=SD_MARGIN, sd_total=SD_TOTAL) if model == "engine_mode" else {}
    g = R.draw_rest(table, r.m, r.t, 0, 0, 2880, n=40000, seed=seed, **sd)
    h, a = g.periods["1H"]
    out["1h_spread"] = float(np.mean(side * (h - a) > r.spread_line)) if r.spread_line == r.spread_line else np.nan
    out["1h_total"] = float(np.mean(h + a > r.total_line)) if r.total_line == r.total_line else np.nan
    g = R.draw_rest(table, r.m, r.t, r.half_h, r.half_a, 1440, n=40000, seed=seed + 1, **sd)
    out["half_win"] = float(np.mean(g.home > g.away))
    return out


def ll(p: float, y: float) -> float:
    p = min(max(p, CLIP), 1 - CLIP)
    return -math.log(p if y else 1 - p)


def ci(values: pd.Series) -> dict:
    """Game-clustered mean with a 90% interval. ``values`` is indexed by game."""
    values = values.dropna()
    mean, lo, hi = cluster_bootstrap({k: list(v) for k, v in values.groupby(level=0)}, alpha=0.10)
    return dict(n=int(values.index.nunique()), mean=mean, lo=lo, hi=hi)


def slope(x: pd.Series, y: pd.Series) -> dict:
    x, y = x.to_numpy(), y.to_numpy()
    rng = np.random.default_rng(20261002)
    boot = [np.polyfit(x[i], y[i], 1)[0] for i in (rng.integers(0, len(x), len(x)) for _ in range(2000))]
    return dict(slope=float(np.polyfit(x, y, 1)[0]), lo=float(np.quantile(boot, 0.05)), hi=float(np.quantile(boot, 0.95)))


def score() -> None:
    table = R.load_table()
    d = pd.read_csv(TABLE_CSV).set_index("key", drop=False)
    p = {m: pd.DataFrame([probs(table, r, m, 100 + 10 * i) for i, r in enumerate(d.itertuples())], index=d.index) for m in MODELS}
    out = {"games": int(len(d))}

    # (a) first-half rungs at the last quote before tip
    a, per_game = {}, {m: [] for m in MODELS}
    for kind in ("spread", "total"):
        use = d[(d[f"{kind}_ask"] - d[f"{kind}_bid"]) <= MAX_SPREAD + 1e-9]
        mid = (use[f"{kind}_bid"] + use[f"{kind}_ask"]) / 2
        row = {"listed": int((d[f"{kind}_ticker"].fillna("") != "").sum()), "usable": int(len(use)),
               "rate_yes": float(use[f"{kind}_y"].mean()), "mean_mid": float(mid.mean())}
        mid_ll = pd.Series([ll(v, y) for v, y in zip(mid, use[f"{kind}_y"])], index=use.index)
        for m in MODELS:
            ours = p[m].loc[use.index, f"1h_{kind}"]
            diff = pd.Series([ll(v, y) for v, y in zip(ours, use[f"{kind}_y"])], index=use.index) - mid_ll
            per_game[m].append(diff)
            row[m] = dict(mean_p=float(ours.mean()), ll_minus_mid=ci(diff))
        row["new_minus_walk"] = ci(per_game["new"][-1] - per_game["walk"][-1])
        row["engine_mode_minus_walk"] = ci(per_game["engine_mode"][-1] - per_game["walk"][-1])
        a[kind] = row
    pooled = {m: pd.concat(per_game[m]).groupby(level=0).mean() for m in MODELS}
    a["both"] = {m: ci(pooled[m]) for m in MODELS}
    a["both"]["new_minus_walk"] = ci(pooled["new"] - pooled["walk"])
    a["both"]["engine_mode_minus_walk"] = ci(pooled["engine_mode"] - pooled["walk"])
    out["a_first_half"] = a

    # (b) at half time: does the winner mid move toward our price by the end of Q3
    cols = [f"win_{n}_{s}" for n in ("half", "later", "q3end") for s in ("bid", "ask")]
    use = d.dropna(subset=cols)
    mid = {n: (use[f"win_{n}_bid"] + use[f"win_{n}_ask"]) / 2 for n in ("half", "later", "q3end")}
    move = mid["q3end"] - mid["later"]
    b = {"usable": int(len(use)), "mean_abs_move": float(move.abs().mean()), "sd_move": float(move.std())}
    toward, pnl = {}, {}
    y = (use.final_h > use.final_a).to_numpy()
    for m in MODELS:
        gap = p[m].loc[use.index, "half_win"] - mid["half"]
        toward[m] = np.sign(gap) * move
        buy_yes = gap > 0
        price = np.where(buy_yes, use.win_half_ask, 1 - use.win_half_bid)
        won = np.where(buy_yes, y, ~y)
        pnl[m] = pd.Series([float(w) - px - fee("KXNBAGAME", round(float(px), 4), 100, phase="live", at=int(t)) / 100
                            for w, px, t in zip(won, price, use.half)], index=use.index)
        b[m] = dict(mean_abs_gap=float(gap.abs().mean()), toward=ci(toward[m]), slope=slope(gap, move),
                    ll_minus_mid=ci(pd.Series([ll(v, w) - ll(x, w) for v, x, w in
                                               zip(p[m].loc[use.index, "half_win"], mid["half"], y)], index=use.index)),
                    bet_at_ask_net=ci(pnl[m]))
    for m in ("new", "engine_mode"):
        b[f"{m}_minus_walk"] = dict(toward=ci(toward[m] - toward["walk"]), bet_at_ask_net=ci(pnl[m] - pnl["walk"]))
    out["b_half_time"] = b
    safe_out(HERE / "score_price.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    build(Path(sys.argv[2])) if sys.argv[1] == "build" else score()
