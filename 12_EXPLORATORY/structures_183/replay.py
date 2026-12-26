"""W183.5: W173.5's nights, today's bets against the chosen structures, and three real games. No outcome column is loaded.
NFL: the map's NFL picks are all withheld from ordering (per-leaf rule), so they are not among today's bets. Their nights and the NFL
game use those withheld picks, reported apart and labelled; they are not in the judged NBA + NHL numbers.
Run from the repo root: PYTHONPATH=src python 12_EXPLORATORY/structures_183/replay.py  -> nights.json, games.json, one_budget.jsonl"""
import json
import sys
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "slate_risk"))
import ladders  # noqa: E402
import run as w173  # noqa: E402  (imported for armed_bets and resize; its __main__ is not run)

from prediction_market_bot.c4_risk_engine import slate_exposure as sx  # noqa: E402
from prediction_market_bot.decision_trees import order_permit as op  # noqa: E402
from prediction_market_bot.decision_trees import structures as st  # noqa: E402
from prediction_market_bot.quant import tails  # noqa: E402

N = 20000
ORDER = {"30m": 0, "2h": 1, "6h": 2, "24h": 3}


def safe_out(path) -> Path:  # local copy of 12_EXPLORATORY/_fence.safe_out; writes only inside this folder
    p = Path(path).resolve()
    if not p.is_relative_to(HERE.resolve()):
        raise ValueError(f"write outside {HERE}: {p}")
    return p


def quotes_by_game(d):
    """game -> {ticker: (mid, spread)} at the latest horizon the ticker has: what was open closest to the start."""
    d = d.assign(o=d.horizon.map(ORDER)).sort_values("o").drop_duplicates("ticker")
    out = defaultdict(dict)
    for t, g, m, s in d[["ticker", "game", "mid", "spread"]].itertuples(index=False):
        if 0.0 < m < 1.0 and s == s:
            out[g.split("-", 1)[1]][t] = (float(m), float(s))
    return out


def game_of(bet):
    return bet["event"].split("-", 1)[1]


def express(q, picks, seed):
    return st.express(q, picks, seed=seed)


def choose_all(bets, quotes):
    """(one chosen leg list per game merged with its date, the View of each game)."""
    by_game = defaultdict(list)
    for b in bets:
        by_game[game_of(b)].append(b)
    chosen, views = [], {}
    games = sorted(by_game.items())
    jobs = [(quotes[g], [(b["ticker"], b["side"]) for b in legs], 10_000 + n) for n, (g, legs) in enumerate(games)]
    with Pool(6) as pool:  # each game has its own seed: the order of work changes nothing
        got = pool.starmap(express, jobs, chunksize=4)
    for (g, legs), v in zip(games, got):
        views[g] = v
        for c in v.chosen:
            chosen.append({**c, "price_yes": quotes[g][c["ticker"]][0], "date": legs[0]["date"], "game_id": g})
    return chosen, views


def nights(bets, cut, chosen, night_corr):
    """Per night, every book on the SAME draws: today flat, today cut by PM_SAME_GAME_DRAWS, chosen."""
    by = defaultdict(lambda: ([], []))
    for i, b in enumerate(bets):
        by[b["date"]][0].append(i)
    for i, b in enumerate(chosen):
        by[b["date"]][1].append(i)
    rows, pooled = [], defaultdict(list)
    for n, (date, (a, c)) in enumerate(sorted(by.items())):
        union = [bets[i] for i in a] + [chosen[i] for i in c]
        w = sx.pnl_per_dollar(union, sx.win_matrix(union, N, night_corr, True, seed=n + 1), [b["cost"] for b in union]).astype(np.float32)
        books = {"today": np.ones(len(a), np.float32), "cut": cut[a].astype(np.float32)}
        pnl = {k: s @ w[:len(a)] for k, s in books.items()}
        staked = {k: float(s.sum()) for k, s in books.items()}
        pnl["chosen"], staked["chosen"] = w[len(a):].sum(axis=0), float(len(c))
        row = {"date": date}
        for k, p in pnl.items():
            if staked[k] <= 0:
                continue
            q = float(-np.quantile(p, 0.01))
            row[k] = {"staked": staked[k], "loss100": q, "es100": float(-np.sort(p)[:N // 100].mean()), "expected": float(p.mean())}
            pooled[k].append(-p / staked[k])
        rows.append(row)
    return rows, pooled


def summary(rows, pooled):
    out = {}
    for k in ("today", "cut", "chosen"):
        r = [x[k] for x in rows if k in x]
        m = lambda f: float(np.mean([f(a) for a in r]))  # noqa: E731
        out[k] = {"nights": len(r), "staked_per_night": m(lambda a: a["staked"]), "loss100": m(lambda a: a["loss100"]),
                  "loss100_per_unit": m(lambda a: a["loss100"] / a["staked"]), "es100_per_unit": m(lambda a: a["es100"] / a["staked"]),
                  "loss100_worst_night": max(a["loss100"] for a in r), "venue_cost_per_unit": -m(lambda a: a["expected"] / a["staked"])}
        losses = np.concatenate(pooled[k])[::7]  # every night's per-unit losses together; thinned, the fit needs the tail only
        fit = tails.choose_threshold(losses)["fit"]
        es = tails.expected_shortfall(fit, 0.99) if fit["status"] == "OK" else None
        out[k]["pooled_tail_fit_es100_per_unit"] = None if es is None else float(es)
    return out


def one_budget_game(legs, limit=5.00):
    """What one budget would have allowed of a game's orders, in the order they were armed; a refused order is not held open."""
    held, log = [], []
    for b in legs:
        order = {"ticker": b["ticker"], "side": b["side"], "price_yes": b["price_yes"], "stake_usd": 1.0}
        got = op.one_budget(order, held, limit)
        log.append({"stream": "replay_map_arm", **order, **got})
        if got["allow"]:
            held.append(order)
    return log


def one_game(sport, d, bets_all, quotes, game):
    legs = [b for b in bets_all if game_of(b) == game]
    v = st.express(quotes[game], [(b["ticker"], b["side"]) for b in legs], seed=77)
    today = [{**b, "stake_usd": 1.0} for b in legs]
    chosen = [{**c, "price_yes": quotes[game][c["ticker"]][0]} for c in v.chosen]
    union = today + chosen
    w = sx.pnl_per_dollar(union, sx.win_matrix(union, N, 0.0, True, seed=5), [b["cost"] for b in union])
    book = {}
    for name, rows in (("today", w[:len(today)]), ("chosen", w[len(today):])):
        p = rows.sum(axis=0) if len(rows) else np.zeros(N)
        book[name] = {"bets": len(rows), "worst_1pct_mean_loss": float(-np.sort(p)[:N // 100].mean()),
                      "per_unit": float(-np.sort(p)[:N // 100].mean() / max(len(rows), 1))}
    return {"sport": sport, "game": game, "today": [f"{b['ticker']} {b['side']}" for b in legs],
            "chosen": [f"{c['ticker']} {c['side']} ({c['kind']}, cost {c['cost']:.2f})" for c in v.chosen],
            "kept": round(v.kept, 3), "best_kept": round(v.best_kept, 3), "why_nothing": v.why_nothing,
            "structures": dict(Counter(s.kind for s in v.structures)), "refusals": dict(v.refusals), "book": book}


if __name__ == "__main__":
    full = pd.read_parquet(ladders.ROWS, columns=ladders.COLS)
    lines = ladders.load()
    bets = [b for b in w173.armed_bets(lines)[0] if not b["nfl_withheld"]]
    cut, _ = w173.resize(bets)
    quotes = quotes_by_game(lines)
    chosen, views = choose_all(bets, quotes)
    def block(bets, cut):
        chosen, views = choose_all(bets, quotes)
        out = {"bets": len(bets), "games": len(views), "chosen": len(chosen), "bets_per_game_before": len(bets) / len(views),
               "bets_per_game_after": len(chosen) / len(views),
               "structures_per_view": float(np.mean([len(v.structures) for v in views.values()])),
               "structure_kinds": dict(sum((Counter(s.kind for s in v.structures) for v in views.values()), Counter())),
               "nothing": dict(Counter(v.why_nothing for v in views.values() if v.why_nothing)),
               "refusals": dict(sum((v.refusals for v in views.values()), Counter()).most_common()),
               "chosen_kinds": dict(Counter(c["kind"] for c in chosen)),
               "kept_mean": float(np.mean([v.kept for v in views.values() if v.chosen]))}
        for corr in (sx.NIGHT_CORR, 0.15):
            rows, pooled = nights(bets, cut, chosen, corr)
            out[f"night_corr_{corr}"] = summary(rows, pooled)
            if corr == sx.NIGHT_CORR:
                out["per_night"] = rows
        return out

    out = block(bets, cut)
    nfl = [b for b in w173.armed_bets(lines)[0] if b["sport"] == "NFL"]
    if nfl:
        out["nfl_withheld_apart"] = block(nfl, w173.resize(nfl)[0])
    safe_out(HERE / "nights.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k != "per_night"}, indent=1)[:6000])

    whole = full[full.sport.str.upper().isin(["NBA", "NHL", "NFL"]) & (full.family != "PERIOD")]
    allq = quotes_by_game(whole)
    allbets = [b for b in w173.armed_bets(whole)[0] if b["sport"] == "NFL" or not b["nfl_withheld"]]
    games, budget = [], []
    for sport in ("NBA", "NFL", "NHL"):  # declared pick: the sport's game with the most of today's bets, then the game id
        have = Counter(game_of(b) for b in allbets if b["sport"] == sport)
        if have:
            game = sorted(have, key=lambda g: (-have[g], g))[0]
            legs = [b for b in allbets if game_of(b) == game]
            log = one_budget_game(legs)
            budget += [{"sport": sport, **r} for r in log]
            games.append({**one_game(sport, whole, allbets, allq, game), "today_withheld_from_ordering": sum(b["nfl_withheld"] for b in legs),
                          "one_budget": dict(Counter(r["reason"] for r in log))})
        else:
            games.append({"sport": sport, "why_nothing": "no armed bet in rows"})
    safe_out(HERE / "one_budget.jsonl").write_text("".join(json.dumps(r) + "\n" for r in budget))
    safe_out(HERE / "games.json").write_text(json.dumps(games, indent=1))
    print(json.dumps([{k: v for k, v in g.items() if k not in ("today", "refusals")} for g in games], indent=1))
