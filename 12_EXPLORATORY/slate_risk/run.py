"""W173.5: rebuild each night's armed game-line bets from this season's prices, then simulate the night's loss. SPEC.md. `y` never loaded.
Run from the repo root: PYTHONPATH=src python3 12_EXPLORATORY/slate_risk/run.py   -> writes out.json"""
import json
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import ladders  # noqa: E402
from ladders import safe_out  # noqa: E402

from prediction_market_bot.c4_risk_engine import arm_sizing as asz  # noqa: E402
from prediction_market_bot.c4_risk_engine import slate_exposure as sx  # noqa: E402
from prediction_market_bot.c5_execution.market_type_registry import _SERIES_TICKER_BY_MARKET_TYPE  # noqa: E402
from prediction_market_bot.decision_trees import arm_orders as ao  # noqa: E402
from prediction_market_bot.decision_trees import row_sizing as rs  # noqa: E402
from prediction_market_bot.decision_trees.shadow_route import route_row  # noqa: E402
from prediction_market_bot.quant.money import fee_k007  # noqa: E402

N, SEASON_NIGHTS, SEASONS = 20000, 180, 4000
BANDS = [("24h", "T1", 24.0), ("6h", "T2", 6.0), ("30m", "T3", 0.5)]
PREV = {"24h": None, "6h": "24h", "30m": "2h"}


def armed_bets(d):
    mt_of = {v: k.name for k, v in _SERIES_TICKER_BY_MARKET_TYPE.items()}
    mids = {(t, h): (m, s) for t, h, m, s in d[["ticker", "horizon", "mid", "spread"]].itertuples(index=False)}
    meta = {t: (sr, sp, g) for t, sr, sp, g in d[["ticker", "series", "sport", "game"]].drop_duplicates("ticker").itertuples(index=False)}
    bets, seen, stats = [], {}, Counter()
    for horizon, band, hours in BANDS:
        for t, (series, sport, _game) in sorted(meta.items()):
            if (t, horizon) not in mids:
                continue
            mid, spread = mids[(t, horizon)]
            if not (0.0 < mid < 1.0) or not spread == spread:
                continue
            stats["rows_" + band] += 1
            prev = mids.get((t, PREV[horizon]), (None,))[0]
            row = {"sport": sport.upper(), "market_ticker": t, "event_ticker": t.rsplit("-", 1)[0], "mid": float(mid),
                   "yes_bid": max(mid - spread / 2, 0.0), "yes_ask": min(mid + spread / 2, 1.0), "half_spread": spread / 2,
                   "horizon_hours_to_start": hours, "band": band, "market_type": mt_of.get(series)}
            router = route_row(row, series, prev_mid=None if prev is None else float(prev), ledger_path="/nonexistent")
            arm = ao.arm_of(router)
            if arm is None:
                continue
            side = ao.side_for(arm, row, router)
            if side is None:
                stats["side_disagrees"] += 1
                continue
            if (t, side) in seen:
                stats["repeat_same_ticker_side"] += 1
                if ao.is_nfl_per_leaf(row, router):
                    stats["repeat_nfl_per_leaf"] += 1
                continue
            seen[(t, side)] = True
            q = mid if side == "yes" else 1.0 - mid
            paid = min(q + spread / 2, 0.99)
            p = sx.parse(t)
            bets.append({"ticker": t, "side": side, "price_yes": float(mid), "stake_usd": 1.0, "arm": arm, "band": band,
                         "sport": sport.upper(), "family": p[1], "game": p[2], "event": row["event_ticker"],
                         "market_type": row["market_type"], "paid": float(paid), "date": datetime.strptime(p[2][:7], "%y%b%d").strftime("%Y-%m-%d"),
                         "cost": float(min(paid + fee_k007(paid), 0.995)), "nfl_withheld": ao.is_nfl_per_leaf(row, router),
                         "leg": "over/under" if p[1] == "TOTAL" else p[1]})
    return bets, stats


def resize(bets):
    """Stakes with PM_SAME_GAME_DRAWS=on, through row_sizing.order_decision (the order path's sizer), demo caps lifted."""
    import os

    os.environ[sx.SWITCH_ENV] = "on"
    big = asz.DemoBookCaps("uncapped", 1e12, 1e12, 1e12)
    by_game, stake, why = defaultdict(list), [], Counter()
    now = datetime(2026, 12, 1, tzinfo=timezone.utc)
    for b in bets:  # already in band order T1, T2, T3
        row = {"market_ticker": b["ticker"], "event_ticker": b["event"], "mid": b["price_yes"], "market_type": b["market_type"], "band": b["band"]}
        d = rs.order_decision(row, {"branch": b["arm"], "arm": b["arm"], "side": b["side"]}, b["side"], 1.0, by_game[b["game"]], now, big)
        s = d.stake_usd
        stake.append(s)
        why["skipped_same_bet" if s <= 0 else "cut" if s < 1 - 1e-9 else "full"] += 1
        if s > 0:
            by_game[b["game"]].append({"ticker": b["ticker"], "event_ticker": b["event"], "side": b["side"], "price_yes": b["price_yes"],
                                       "market_type": b["market_type"], "stake_usd": s, "order_id": b["ticker"], "arm": b["arm"]})
    del os.environ[sx.SWITCH_ENV]
    return np.asarray(stake), why


def simulate(bets, sized=None):
    """{scenario: (nights x N) profit in units}, per-night staked units."""
    nights = defaultdict(list)
    for i, b in enumerate(bets):
        nights[b["date"]].append(i)
    flat = np.ones(len(bets))
    cases = {"independent": (False, 0.0, flat), "same_game": (True, 0.0, flat), "same_game_night": (True, sx.NIGHT_CORR, flat),
             "stress": (True, 0.15, flat)}
    if sized is not None:
        cases["fixed_same_game"] = (True, 0.0, sized)
        cases["fixed_same_game_night"] = (True, sx.NIGHT_CORR, sized)
    pnl = {k: np.empty((len(nights), N)) for k in cases}
    staked = {k: np.empty(len(nights)) for k in cases}
    for n, (date, idx) in enumerate(sorted(nights.items())):
        night = [bets[i] for i in idx]
        cost = [b["cost"] for b in night]
        w = {}
        for k, (same, corr, st) in cases.items():
            if (same, corr) not in w:
                w[(same, corr)] = sx.pnl_per_dollar(night, sx.win_matrix(night, N, corr, same, seed=n + 1), cost).astype(np.float32)
            pnl[k][n] = st[idx].astype(np.float32) @ w[(same, corr)]
            staked[k][n] = st[idx].sum()
    return pnl, staked, sorted(nights)


def season(p):
    rng = np.random.default_rng(1735)
    night = rng.integers(0, p.shape[0], (SEASONS, SEASON_NIGHTS))
    draw = rng.integers(0, p.shape[1], (SEASONS, SEASON_NIGHTS))
    path = np.cumsum(p[night, draw], axis=1)
    peak = np.maximum.accumulate(np.maximum(path, 0.0), axis=1)
    return float(np.quantile((peak - path).max(axis=1), 0.95)), float(path[:, -1].mean())


def summarise(pnl, staked):
    out = {}
    for k, p in pnl.items():
        dd, total = season(p)
        l95, l99 = -np.quantile(p, 0.05, axis=1), -np.quantile(p, 0.01, axis=1)
        out[k] = {"loss20_mean_night": float(l95.mean()), "loss100_mean_night": float(l99.mean()),
                  "loss20_pooled": float(-np.quantile(p, 0.05)), "loss100_pooled": float(-np.quantile(p, 0.01)),
                  "loss100_worst_night": float(l99.max()), "loss100_per_unit_staked": float((l99 / staked[k]).mean()),
                  "sd_mean_night": float(p.std(axis=1).mean()), "expected_per_night": float(p.mean()), "staked_per_night": float(staked[k].mean()),
                  "season_drawdown_p95": dd, "season_mean": total}
    ind, dep = pnl["independent"].var(axis=1), pnl["same_game"].var(axis=1)
    dep2 = pnl["same_game_night"].var(axis=1)
    n = staked["independent"]
    out["effective_bets"] = {"same_game_mean_night": float((n * ind / dep).mean()), "same_game_night_mean_night": float((n * ind / dep2).mean()),
                             "bets_mean_night": float(n.mean())}
    return out


def shape(bets):
    nights, games, events = Counter(b["date"] for b in bets), Counter(b["game"] for b in bets), Counter(b["event"] for b in bets)
    v = np.asarray(sorted(nights.values()))
    phi, pairs, hi, anti = [], 0, 0, 0
    by_game = defaultdict(list)
    for b in bets:
        by_game[b["game"]].append(b)
    for legs in by_game.values():
        if len(legs) < 2:
            continue
        x = np.asarray([sx.draws(leg, 2000) for leg in legs], float)
        ok = x.std(axis=1) > 0
        c = np.corrcoef(x[ok])
        u = c[np.triu_indices(len(c), 1)] if ok.sum() > 1 else np.asarray([])
        phi.extend(u.tolist())
    phi = np.asarray(phi)
    top = max(nights, key=nights.get)
    return {"bets": len(bets), "nights": len(nights), "bets_per_night": {"mean": float(v.mean()), "median": float(np.median(v)), "max": int(v.max()), "max_date": top},
            "games_with_bets": len(games), "bets_per_game_mean": float(len(bets) / len(games)), "bets_per_game_max": max(games.values()),
            "events_over_5_bets": sum(c > 5 for c in events.values()), "events": len(events),
            "by_sport": dict(Counter(b["sport"] for b in bets)), "by_arm": dict(Counter(b["arm"] for b in bets)),
            "by_side": dict(Counter(b["side"] for b in bets)), "by_family": dict(Counter(b["family"] for b in bets)),
            "by_family_side": {f"{k[0]}:{k[1]}": c for k, c in sorted(Counter((b["family"], b["side"]) for b in bets).items())},
            "same_game_pairs": int(phi.size), "phi_mean": float(phi.mean()), "phi_abs_mean": float(np.abs(phi).mean()),
            "phi_share_ge_090": float((phi >= asz.MERGE_PHI).mean()), "phi_share_ge_050": float((phi >= 0.5).mean()),
            "phi_share_le_neg050": float((phi <= -0.5).mean())}


if __name__ == "__main__":
    d = ladders.load()
    bets, stats = armed_bets(d)
    out = {"router_rows": dict(stats)}
    for label, sel in (("ordered_today", [b for b in bets if not b["nfl_withheld"]]), ("with_nfl_per_leaf", bets)):
        stake, why = resize(sel)
        pnl, staked, _ = simulate(sel, stake)
        out[label] = {"shape": shape(sel), "fix_counts": dict(why), "sim": summarise(pnl, staked)}
        for sport in sorted({b["sport"] for b in sel}):
            one = [b for b in sel if b["sport"] == sport]
            p, s, _ = simulate(one)
            out[label].setdefault("by_sport_sim", {})[sport] = summarise(p, s)
    safe_out(Path(__file__).parent / "out.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
