"""W183.3 steps 3-5: choices for every prop, parlay and team-total cell without a tree. Read-only; SPEC.md is the declared version.

  PYTHONPATH=src python3 scripts/build_player_choices.py
Writes decision_trees/choices/{nba,nfl,nhl}_{players,parlay,teamtotal}.json, build_choices.json (held-out, star-out table, also-tried).
With --game-path: only choices/game_path/{nba,nfl,nhl}_*.json (W189.2, gap x price).
"""
import gzip
import json
import statistics
import sys
import tomllib
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "12_EXPLORATORY/player_choices_183"
sys.path.insert(0, str(ROOT / "src"))
from prediction_market_bot.decision_trees import one_machine as OM  # noqa: E402
from prediction_market_bot.quant.money import fee_rate  # noqa: E402
from prediction_market_bot.quant.variance import partial_pool  # noqa: E402

AS_OF = "2026-12-26T00:00:00Z"
ARMS = [a for a in OM.ARMS if a != "NO_BET"]
# YES mid; half-cent mids, so 15c is inside the first range and 85c inside the last
RANGES = {"p00-15": (0.0, 0.155), "p15-35": (0.155, 0.35), "p35-65": (0.35, 0.65), "p65-85": (0.65, 0.845), "p85-100": (0.845, 1.01)}
SERIES = {"points": "KXNBAPTS", "rebounds": "KXNBAREB", "assists": "KXNBAAST", "threes": "KXNBA3PT"}
TIMES = {"T2": "240", "T3": "30"}
EDGE = 0.02  # "games needed" = games for the 90% lower bound to clear zero at a true +2c


def quotes() -> pd.DataFrame:
    d = json.loads(gzip.open(ROOT / "12_EXPLORATORY/nba_props_tree_182/quotes.json.gz", "rt").read())   # ledger-read-ok: a small committed file, read once by hand
    return pd.DataFrame(d["rows"], columns=d["columns"])


def arm_rows(d: pd.DataFrame, band: str) -> pd.DataFrame:
    """One row per (quote, arm): net $/contract bought at the ask after the taker fee, held to settlement."""
    t = TIMES[band]
    d = d[d[f"bid{t}"].notna() & d[f"ask{t}"].notna() & d.settle.isin([0.0, 1.0])].copy()
    out = []
    for r in d.itertuples():
        bid, ask = getattr(r, f"bid{t}"), getattr(r, f"ask{t}")
        if not 0 < bid <= ask < 1:
            continue
        mid = (bid + ask) / 2
        rng = next(k for k, (lo, hi) in RANGES.items() if lo <= mid < hi)
        side = {"RIDE": None if mid == .5 else mid > .5, "FADE": None if mid == .5 else mid < .5,
                "MODEL_FADE": None if pd.isna(r.v2) or r.v2 == mid else r.v2 > mid,
                "POT_OF_GOLD": True if mid < .155 else False if mid >= .845 else None, "MOMENTUM": None}
        if band == "T3" and pd.notna(r.bid240) and pd.notna(r.ask240):
            move = mid - (r.bid240 + r.ask240) / 2
            side["MOMENTUM"] = None if abs(move) < .005 else move > 0
        for arm, yes in side.items():
            if yes is None:
                continue
            price = ask if yes else 1 - bid
            net = (r.settle if yes else 1 - r.settle) - price - fee_rate(SERIES[r.stat], price)
            out.append((r.game, r.date, r.stat, rng, arm, net, price, int(r.stars_out > 0) if pd.notna(r.stars_out) else None))
    return pd.DataFrame(out, columns=["game", "date", "stat", "range", "arm", "net", "price", "star_out"])


def clustered(x: pd.DataFrame):
    """(mean, game-clustered se, games) or None. SPEC amendment 1: the se is never below sqrt(p(1-p)/quotes) at the mean price paid,
    so a few games that all won cannot look certain."""
    g = x.groupby("game").net.agg(["sum", "size"])
    G, N = len(g), g["size"].sum()
    if G < 2:
        return None
    m = g["sum"].sum() / N
    se = float(np.sqrt(G / (G - 1) * ((g["sum"] - m * g["size"]) ** 2).sum()) / N)
    p = float(x.price.mean())
    se = max(se, float(np.sqrt(p * (1 - p) / N)))
    return (float(m), se, G) if se > 0 else None


def need(se: float, games: int) -> int:
    return int(np.ceil((1.645 * se * np.sqrt(games) / EDGE) ** 2))


def pooled(fit: pd.DataFrame):
    """{(stat, range, arm): {net, se, games}} shrunk across stats, and {(range, arm): the borrowed estimate for a market with no data}."""
    own, borrow = {}, {}
    for (rng, arm), x in fit.groupby(["range", "arm"]):
        cells = {s: clustered(y) for s, y in x.groupby("stat")}
        cells = {s: v for s, v in cells.items() if v}
        allm = clustered(x)
        if len(cells) >= 2:
            pp = partial_pool({s: (v[0], v[1]) for s, v in cells.items()})
            for c in pp["cells"]:
                own[c["cell"], rng, arm] = {"net": round(c["shrunk"], 4), "se": round(c["post_se"], 4), "games": cells[c["cell"]][2]}
            borrow[rng, arm] = {"net": round(pp["mu"], 4), "se": round(float(np.hypot(pp["se_mu"], pp["tau"])), 4), "games": 0,
                                "from_games": allm[2], "need_games": need(allm[1], allm[2])}
        elif allm:
            borrow[rng, arm] = {"net": round(allm[0], 4), "se": round(allm[1], 4), "games": 0, "from_games": allm[2], "need_games": need(allm[1], allm[2])}
    return own, borrow


def armed(own: dict, held: pd.DataFrame, q: float = 0.10) -> dict:
    """SPEC rule over every own-data (stat, range, arm): pooled lower 90% > 0, Benjamini-Hochberg, held-out mean > 0."""
    nd = statistics.NormalDist()
    ps = sorted((1 - nd.cdf(v["net"] / v["se"]), k) for k, v in own.items())
    cut = max((i + 1 for i, (p, _) in enumerate(ps) if p <= q * (i + 1) / len(ps)), default=0)
    passed_bh = {k for _, k in ps[:cut]}
    out = {}
    hm = held.groupby(["stat", "range", "arm"]).net.mean().to_dict()
    for k, v in own.items():
        out[k] = bool(k in passed_bh and v["net"] - 1.645 * v["se"] > 0 and hm.get(k, -1) > 0)
    return out


def leaf(rng: str, arms: dict, pick: str = "NO_BET") -> dict:
    return {"when": {"price": list(RANGES[rng])}, "arms": {a: arms.get(a) for a in ARMS}, "pick": pick}


def cell(leaves: list, **extra) -> dict:
    return {"asks": ["price"], "leaves": leaves, **extra}


def write(name: str, cells: dict) -> None:
    d = {"schema": 1, "as_of": AS_OF, "price_is": "YES mid (parlay cells: the market-leg price of the combo)", "cells": cells}
    assert not OM.check_choices(d), OM.check_choices(d)
    OM.CHOICES.mkdir(exist_ok=True)
    (OM.CHOICES / f"{name}.json").write_text(json.dumps(d, indent=1) + "\n")


# W189.2: the same quotes split by the gap before the price. No past season of the shared game's player prices exists, so the old model's
# price (v2) stands in for ours: these say what a gap of that size has been worth, not what the shared game's gap is worth. Every pick NO_BET.
GAPS = {"under": (-1.01, -0.05), "level": (-0.05, 0.05), "over": (0.05, 1.01)}


def gap_leaves(borrow: dict, own: dict | None = None, stat: str | None = None) -> list:
    """One leaf per (gap, price range). ``borrow`` / ``own`` are {gap: pooled()'s output}."""
    out = []
    for gap, bounds in GAPS.items():
        for rng in RANGES:
            arms = {a: (own[gap].get((stat, rng, a)) if own else None) or borrow[gap].get((rng, a)) for a in ARMS}
            out.append({"when": {"gap": list(bounds), "price": list(RANGES[rng])}, "arms": arms, "pick": "NO_BET"})
    return out


def game_path_files() -> None:
    d = quotes()
    dates = sorted(d.groupby("game").date.first())
    cut = dates[int(len(dates) * .7)]
    own, borrow = {}, {}
    for band, t in TIMES.items():
        mid = (d[f"bid{t}"] + d[f"ask{t}"]) / 2
        gap = pd.DataFrame({"row": d.index, "gap": d.v2 - mid}).dropna()
        own[band], borrow[band] = {}, {}
        for name, (lo, hi) in GAPS.items():
            y = arm_rows(d.loc[gap[(gap.gap >= lo) & (gap.gap < hi)].row], band)
            own[band][name], borrow[band][name] = pooled(y[y.date < cut])

    def c(leaves: list, why: str | None = None) -> dict:
        extra = {"borrowed": True, "borrowed_from": why} if why else {}
        return {"asks": ["gap", "price"], "leaves": leaves, "stand_in": "v2", "fitted_before": cut, **extra}

    def save(name: str, cells: dict) -> None:
        doc = {"schema": 1, "as_of": AS_OF, "price_is": "YES mid; gap = our price - mid (fitted with the old v2 price standing in)", "cells": cells}
        assert not OM.check_choices(doc), OM.check_choices(doc)
        root = OM.CHOICES / "game_path"
        root.mkdir(exist_ok=True)
        (root / f"{name}.json").write_text(json.dumps(doc, separators=(",", ":")) + "\n")

    nba = {}
    for stat in SERIES:
        mt = f"NBA_PLAYER_{stat.upper()}"
        for band in TIMES:
            nba[f"{mt}|{band}"] = c(gap_leaves(borrow[band], own[band], stat))
        nba[f"{mt}|T1"] = c(gap_leaves(borrow["T2"], own["T2"], stat), "the same stat at T2 (no quotes 12-48h out)")
    nba["NBA_PLAYER_PRA|T1"] = c(gap_leaves(borrow["T2"]), "the four NBA stats pooled, T2")
    save("nba_players", nba)
    why = "NBA props pooled by gap and price, T2 (no football season of quotes)"
    save("nfl_players", {f"NFL_PLAYER_{s}|{b}": c(gap_leaves(borrow["T2"]), why) for s, bands in
                         (("ANYTIME_TD", ("T1", "T2")), ("PASS_YDS", ("T1",)), ("REC_YDS", ("T1", "T2")), ("RECEPTIONS", ("T1", "T2")),
                          ("RUSH_YDS", ("T1", "T2"))) for b in bands})
    save("nhl_teamtotal", {"NHL_TEAM_TOTAL|T1": c(gap_leaves(borrow["T2"]), "NBA props pooled by gap and price, T2")})
    for name, v in borrow["T2"].items():
        for a in ARMS:
            if ("p35-65", a) in v:
                print(name, a, v["p35-65", a]["net"], v["p35-65", a]["se"], v["p35-65", a]["from_games"])


def main() -> None:
    d = quotes()
    dates = sorted(d.groupby("game").date.first())
    cut = dates[int(len(dates) * .7)]
    nba, report, borrowed = {}, {"split_date": cut, "held_out": {}, "armed": [], "star_out": {}, "pooled": {}}, {}
    for band in TIMES:
        x = arm_rows(d, band)
        fit, held = x[x.date < cut], x[x.date >= cut]
        own, borrow = pooled(fit)
        borrowed[band] = borrow
        ok = armed(own, held)
        hm = held.groupby(["stat", "range", "arm"]).net.mean().to_dict()
        for stat, series in SERIES.items():
            mt = f"NBA_PLAYER_{stat.upper()}"
            leaves = []
            for rng in RANGES:
                arms = {a: own.get((stat, rng, a)) or borrow.get((rng, a)) for a in ARMS}
                wins = [a for a in ARMS if ok.get((stat, rng, a))]
                pick = max(wins, key=lambda a: own[stat, rng, a]["net"]) if wins else "NO_BET"
                if wins:
                    report["armed"].append(f"{mt}|{band}|{rng}|{pick}")
                for a in ARMS:
                    if (stat, rng, a) in hm:
                        report["held_out"][f"{mt}|{band}|{rng}|{a}"] = round(float(hm[stat, rng, a]), 4)
                leaves.append(leaf(rng, arms, pick))
            nba[f"{mt}|{band}"] = cell(leaves, quoted_games=int(x[x.stat == stat].game.nunique()))
        report["pooled"][band] = {f"{r}|{a}": v for (r, a), v in sorted(borrow.items())}
        for flag, y in x.groupby("star_out"):
            for a, z in y.groupby("arm"):
                c = clustered(z)
                report["star_out"][f"{band}|{'star_out' if flag else 'no_star_out'}|{a}"] = {"net": round(c[0], 4), "se": round(c[1], 4), "games": c[2]}

    def from_pool(band: str, why: str, leaves_from: dict) -> dict:
        ls = [leaf(rng, {a: leaves_from.get((rng, a)) for a in ARMS}) for rng in RANGES]
        needs = [v["need_games"] for (r, a), v in leaves_from.items() if r == "p35-65" and a in ("RIDE", "FADE")]
        return cell(ls, borrowed=True, borrowed_from=why, quoted_games=0, need_games=max(needs) if needs else None)

    for k in [k for k in nba if k.endswith("|T2")]:  # no quotes 12-48 hours out: T1 starts from T2, never armed
        nba[k.replace("|T2", "|T1")] = {**nba[k], "leaves": [{**l, "pick": "NO_BET"} for l in nba[k]["leaves"]], "borrowed": True,
                                        "borrowed_from": "the same stat at T2 (no quotes 12-48h out)", "quoted_games": 0}
    nba["NBA_PLAYER_PRA|T1"] = from_pool("T1", "the four NBA stats pooled, T2", borrowed["T2"])
    write("nba_players", nba)

    nfl = {}
    for stat, bands in (("ANYTIME_TD", ("T1", "T2")), ("PASS_YDS", ("T1",)), ("REC_YDS", ("T1", "T2")), ("RECEPTIONS", ("T1", "T2")), ("RUSH_YDS", ("T1", "T2"))):
        for band in bands:
            nfl[f"NFL_PLAYER_{stat}|{band}"] = from_pool(band, "NBA props pooled by price range, T2 (no football season of quotes)", borrowed["T2"])
    write("nfl_players", nfl)

    write("nba_parlay", {"NBA_SAME_GAME_COMBO|T3": from_pool("T3", "NBA props pooled by price range, T3 (parlay results on file are post-2026-11-01: not fitted)", borrowed["T3"])})

    # hockey team total: borrowed mid ranges; the longshot range from the W122 table's own rows where it has them
    tt = tomllib.loads((ROOT / "src/prediction_market_bot/decision_trees/longshot_cells_w122.toml").read_text())["cell"]   # ledger-read-ok: a small committed file, read once by hand
    nhl = from_pool("T1", "NBA props pooled by price range, T2; 10-15c from longshot_cells_w122 KXNHLTEAMTOTAL", borrowed["T2"])
    arms = nhl["leaves"][0]["arms"]
    for c in tt:
        if c["family"] == "KXNHLTEAMTOTAL" and c["bucket"] == "10-15c":
            v = {"net": c["net_mean"], "se": round((c["net_mean"] - c["net_lo"]) / 1.645, 4), "games": c["n"], "source": "longshot_cells_w122"}
            if c["route"] == "BUY_LONGSHOT":
                arms["POT_OF_GOLD"] = arms["FADE"] = v
            elif c["route"] == "FADE_LONGSHOT":
                arms["RIDE"] = v
    write("nhl_teamtotal", {"NHL_TEAM_TOTAL|T1": nhl})
    (HERE / "build_choices.json").write_text(json.dumps(report, indent=1, sort_keys=True) + "\n")
    n = sum(len(json.loads(p.read_text())["cells"]) for p in OM.CHOICES.glob("*.json") if p.stem.split("_")[-1] in ("players", "parlay", "teamtotal"))   # ledger-read-ok: a small committed file, read once by hand
    print("cells", n, "armed", len(report["armed"]), report["armed"], "split", cut)
    for band in TIMES:
        for k, v in report["pooled"][band].items():
            print(band, k, v["net"], v["se"], v["from_games"], v["need_games"])
    for k, v in report["star_out"].items():
        print(k, v)


if __name__ == "__main__":
    game_path_files() if "--game-path" in sys.argv else main()
