"""W183.6 build: taking cost, resting cost and fill chance by kind of bet, as execution lessons.
Run from the repo root: python3 scripts/fills_back_build.py   (needs pandas + pyarrow; no network, seeded inputs).
No outcome column is loaded: every read names its columns."""
import gzip
import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))

from prediction_market_bot.decision_trees.arm_costs.choice_cost import price_range
from prediction_market_bot.decision_trees.one_machine import check_lesson
from prediction_market_bot.quant.money import fee_rate
from prediction_market_bot.quant.variance import clustered_mean, partial_pool

EXP = REPO / "12_EXPLORATORY"
HERE = EXP / "fills_back_183"
OUT = HERE.parents[1] / "src/prediction_market_bot/decision_trees/lessons/execution.jsonl"
MAX_SPREAD, MIN_GAMES, SE_FLOOR = 0.20, 20, 1e-4
FAMILY = {"spread": "SPREAD", "total": "GAME_TOTAL", "teamtotal": "TEAM_TOTAL", "winner": "MONEYLINE"}
KIND = {"GAME": "MONEYLINE", "TOTAL": "GAME_TOTAL", "TEAMTOTAL": "TEAM_TOTAL", "PTS": "PLAYER_POINTS"}
INPUTS = ["tree_refit_nba/rows_w173_1.csv.gz", "tree_refit_nfl/nfl_rows.csv.gz", "nba_props_tree_182/quotes.json.gz",
          "posted_price/posts.parquet", "entry_policy/intents_scored.csv"]


def spread_market(sport):
    return {"NHL": "NHL_PUCK_LINE", "MLB": "MLB_RUN_LINE"}.get(sport, f"{sport}_SPREAD")


def ticker_day(code):
    m = re.search(r"(\d\d[A-Z]{3}\d\d)", code)
    return datetime.strptime(m.group(1), "%y%b%d").date().isoformat()


def half_life_band(lead_h):
    return "T2" if lead_h >= 4 else "T3"


DEMO = REPO / "04_EXECUTION/BOX_TASKS/results/20261209T053826Z_fill_cause_read.md"


def quote_rows():
    """(sport, market, band, game, day, series, bid, ask, source). Last season first; this season's quotes only for
    kinds last season's files lack."""
    out = []
    d = pd.read_csv(EXP / INPUTS[0], usecols=["game", "date", "family", "ticker", "band", "bid", "ask"])  # ledger-read-ok: committed study input of fixed size, run by hand on a Mac, never on the box
    for r in d.itertuples():
        out.append(("NBA", f"NBA_{FAMILY[r.family]}", "T3" if r.band == "H2" else r.band, r.game, str(r.date),
                    r.ticker, r.bid, r.ask, "nba_rows_2025_26"))
    d = pd.read_csv(EXP / INPUTS[1], usecols=["game_id", "gameday", "market_type", "band", "market_ticker", "yes_bid", "yes_ask"])  # ledger-read-ok: committed study input of fixed size, run by hand on a Mac, never on the box
    for r in d.itertuples():
        out.append(("NFL", r.market_type, r.band, r.game_id, str(r.gameday), r.market_ticker, r.yes_bid, r.yes_ask, "nfl_rows_2025"))
    q = json.load(gzip.open(EXP / INPUTS[2]))  # ledger-read-ok: committed study input of fixed size, run by hand on a Mac, never on the box
    d = pd.DataFrame(q["rows"], columns=q["columns"])
    for r in d.itertuples():
        for lead, band in ((240, "T2"), (60, "T3"), (30, "T3")):
            out.append(("NBA", f"NBA_PLAYER_{r.stat.upper()}", band, r.game, str(r.date), r.ticker,
                        getattr(r, f"bid{lead}"), getattr(r, f"ask{lead}"), "nba_props_quotes_2025_26"))
    have = {(x[0], x[1]) for x in out}
    d = pd.read_parquet(EXP / INPUTS[3], columns=["ticker", "game", "sport", "kind", "side", "policy", "spread", "price", "lead_h"])  # ledger-read-ok: committed study input of fixed size, run by hand on a Mac, never on the box
    for r in d[(d.policy == "join") & (d.side == "yes")].itertuples():
        market = f"{r.sport}_{KIND[r.kind]}"
        if (r.sport, market) not in have:
            out.append((r.sport, market, half_life_band(r.lead_h), r.game, ticker_day(r.game), r.ticker, r.price,
                        r.price + r.spread, "posts_2026_27_quotes"))
    have = {(x[0], x[1]) for x in out}
    d = pd.read_csv(EXP / INPUTS[4], usecols=["ticker", "sport", "family", "game", "mid6", "half6"])  # ledger-read-ok: committed study input of fixed size, run by hand on a Mac, never on the box
    for r in d[d.family == "SPREAD"].itertuples():
        if (r.sport, spread_market(r.sport)) not in have:
            out.append((r.sport, spread_market(r.sport), "T2", r.game, ticker_day(r.ticker), r.ticker, r.mid6 - r.half6,
                        r.mid6 + r.half6, "intents_2026_27_quotes"))
    return out


def take_table():
    rows, dropped = [], {}
    for sport, market, band, game, day, series, bid, ask, src in quote_rows():
        key = (sport, market)
        seen = dropped.setdefault(key, [0, 0])
        seen[0] += 1
        if not (pd.notna(bid) and pd.notna(ask) and 0 < bid < ask < 1 and ask - bid <= MAX_SPREAD + 1e-9):
            seen[1] += 1
            continue
        fees = (fee_rate(series, float(ask), "taker") + fee_rate(series, float(1 - bid), "taker")) / 2
        rows.append((sport, market, price_range((bid + ask) / 2), band, game, day, (ask - bid) / 2 + fees, src))
    return pd.DataFrame(rows, columns=["sport", "market", "price", "band", "game", "day", "v", "source"]), dropped


def posted():
    """join posts, worst and best queue bound. `net` and `take_net` are never loaded."""
    cols = ["ticker", "game", "sport", "kind", "policy", "spread", "price", "lead_h", "fill_best", "move5_best",
            "fill_worst", "move5_worst"]
    d = pd.read_parquet(EXP / INPUTS[3], columns=cols)  # ledger-read-ok: committed study input of fixed size, run by hand on a Mac, never on the box
    d = d[d.policy == "join"].copy()
    d["market"] = d.sport + "_" + d.kind.map(KIND)
    d["band"] = d.lead_h.map(half_life_band)
    d["day"] = d.game.map(ticker_day)
    d["price_bin"] = [price_range(p + s / 2) for p, s in zip(d.price, d.spread)]
    d["source"] = "posts_2026_27_join_worst"
    return d.drop(columns="price").rename(columns={"price_bin": "price"}).assign(limit=d.price)


def fill_frame(d, bound="worst"):
    return d.assign(v=d[f"fill_{bound}"].astype(float))


def cost_frame(d, bound="worst"):
    f = d[d[f"fill_{bound}"] & d[f"move5_{bound}"].notna()]
    fees = [fee_rate(t, float(p), "maker") for t, p in zip(f.ticker, f.limit)]
    return f.assign(v=[a - b for a, b in zip(fees, f[f"move5_{bound}"])])


def stat(g):
    s = clustered_mean(g.v.tolist(), g.game.tolist())
    se = s["se"] if s["se"] == s["se"] else 0.5
    return {"mean": s["mean"], "se": max(se, SE_FLOOR), "games": s["n_clusters"], "rows": s["n_rows"],
            "through": g.day.max(), "source": ",".join(sorted(set(g.source)))}


def pooled_tree(frame, levels=("sport", "market", "price", "band")):
    """{scope tuple: stat} with each child shrunk toward its parent's siblings (empirical Bayes); a child under
    MIN_GAMES takes the parent with the between-child spread added to its error."""
    out = {(): stat(frame)}
    for sport, g in frame.groupby("sport"):
        out[(sport,)] = stat(g)

    def down(parent, g, depth):
        if depth >= len(levels):
            return
        kids = {k: x for k, x in g.groupby(levels[depth])}
        stats = {k: stat(x) for k, x in kids.items()}
        thick = {k: (s["mean"], s["se"]) for k, s in stats.items() if s["games"] >= MIN_GAMES}
        pool = partial_pool(thick) if len(thick) >= 2 else None
        tau = pool["tau"] if pool else 0.0
        cells = {c["cell"]: c for c in pool["cells"]} if pool else {}
        for k, s in stats.items():
            key = parent + (k,)
            if s["games"] < MIN_GAMES:
                up = out[parent]
                s = {**s, "mean": up["mean"], "se": (up["se"] ** 2 + tau ** 2) ** 0.5,
                     "source": f"borrowed:{'/'.join(parent) or 'all'};{s['source']}"}
            elif pool:
                c = cells[k]
                s = {**s, "mean": c["shrunk"], "se": max(c["post_se"], SE_FLOOR)}
            out[key] = s
            down(key, kids[k], depth + 1)

    for sport, g in frame.groupby("sport"):
        down((sport,), g, 1)
    return out


def scope(tree, key):
    """The stat at this scope, else the nearest parent, saying it was borrowed."""
    for n in range(len(key), -1, -1):
        if key[:n] in tree:
            s = tree[key[:n]]
            if n < len(key) and not s["source"].startswith("borrowed"):
                s = {**s, "source": f"borrowed:{'/'.join(key[:n]) or 'all'};{s['source']}"}
            return s
    raise KeyError(key)


def lessons(trees, band_trees, markets):
    rows = []
    for name, tree in trees.items():
        for sport, market in markets:
            for price in (None, "p00-15", "p15-35", "p35-50"):
                for band in (None, "T1", "T2", "T3"):
                    if price is None:
                        s = scope(band_trees[name], (sport, market) + ((band,) if band else ()))
                    else:
                        s = scope(tree, (sport, market, price) + ((band,) if band else ()))
                    rows.append({"layer": "execution", "name": name + (f":{price}" if price else ""), "sport": sport,
                                 "market": market, "band": band or "*", "value": round(s["mean"], 5),
                                 "se": round(s["se"], 5), "games": int(s["games"]), "through": s["through"],
                                 "source": s["source"]})
    return rows


def demo_lessons():
    """Demo fill rates by sport from fill_cause_read. Kept under their own name: no choice reads them."""
    text = DEMO.read_text()  # ledger-read-ok: committed study input of fixed size, run by hand on a Mac, never on the box
    rows = []
    for sport, n, k in re.findall(r"^(NBA|NHL|NFL) +placed +(\d+) filled +(\d+)", text, re.M):
        p = int(k) / int(n)
        rows.append({"layer": "execution", "name": "demo_rest_fill", "sport": sport, "market": "*", "band": "*",
                     "value": round(p, 5), "se": round((p * (1 - p) / int(n)) ** 0.5, 5), "games": 0,
                     "through": "2026-12-09",
                     "source": f"DEMO exchange, {n} orders (games not reported, se ignores clustering): {DEMO.name}"})
    assert len(rows) == 3, rows
    return rows


def old_markets():
    d = json.loads((HERE.parents[1] / "src/prediction_market_bot/decision_trees/leaf_map.json").read_text())  # ledger-read-ok: committed study input of fixed size, run by hand on a Mac, never on the box
    return {(k.split("|")[0], k.split("|")[1]) for k in d["leaves"]}


def build():
    take, dropped = take_table()
    d = posted()
    frames = {"take_cost": take, "rest_fill": fill_frame(d), "rest_cost": cost_frame(d)}
    trees = {n: pooled_tree(f) for n, f in frames.items()}
    band_trees = {n: pooled_tree(f, ("sport", "market", "band")) for n, f in frames.items()}
    markets = sorted(old_markets() | set(zip(take.sport, take.market)) | set(zip(d.sport, d.market)))
    return frames, trees, dropped, lessons(trees, band_trees, markets) + demo_lessons()


def main():
    frames, trees, dropped, rows = build()
    bad = [(r, check_lesson(r)) for r in rows if check_lesson(r)]
    assert not bad, bad[:3]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))
    d = posted()
    best = {"rest_fill": pooled_tree(fill_frame(d, "best"), ("sport", "market")),
            "rest_cost": pooled_tree(cost_frame(d, "best"), ("sport", "market"))}
    table = {}
    for r in rows:
        if r["band"] == "*" and ":" not in r["name"] and r["market"] != "*":
            e = table.setdefault(r["market"], {})
            e[r["name"]] = [round(r["value"] * 100, 2), round(r["se"] * 100, 2), r["games"],
                            r["source"].startswith("borrowed")]
    for market, e in table.items():
        for n, tree in best.items():
            s = tree.get((market.split("_")[0], market))
            e[n + "_best"] = None if s is None else round(s["mean"] * 100, 2)
    res = {"inputs_sha256": {p: hashlib.sha256((EXP / p).read_bytes()).hexdigest()[:16] for p in INPUTS},  # ledger-read-ok: committed study input of fixed size, run by hand on a Mac, never on the box
           "dropped_one_sided_or_wide": {m: [n, x] for (_, m), (n, x) in sorted(dropped.items())},
           "units": "cents per contract, rest_fill in percent; [value, se, games, borrowed]",
           "by_market": dict(sorted(table.items())), "lessons": len(rows),
           "demo_rest_fill_pct": {r["sport"]: round(r["value"] * 100, 2) for r in rows if r["name"] == "demo_rest_fill"},
           "take_cost_by_price_and_band": {f"{r['market']}|{r['name'].split(':')[1]}|{r['band']}": [round(r["value"] * 100, 2), round(r["se"] * 100, 2), r["games"]]
                                           for r in rows if r["name"].startswith("take_cost:") and r["band"] != "*"
                                           and not r["source"].startswith("borrowed")},
           "lessons_borrowed": sum(r["source"].startswith("borrowed") for r in rows),
           "lessons_shared": sum("shared_with_siblings" in r["source"] for r in rows)}
    (HERE / "results.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
