"""W183.2: learn the game-line cells together, judge once on held-out whole games, write the three choices files (SPEC.md).

``PYTHONPATH=../../src python3 learn.py`` after table.py -> judge.json and cache/choices/{nba,nfl,nhl}_lines.json; copy those into
``src/prediction_market_bot/decision_trees/choices/`` (the exploratory fence bars writing there)."""
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402
from prediction_market_bot.decision_trees import one_machine as OM
from prediction_market_bot.decision_trees import shadow_route as SR
from prediction_market_bot.quant import retro_route as R

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "cache" / "choices"   # the fence: copied by hand into decision_trees/choices/
ARMS = ("RIDE", "FADE", "MODEL_FADE", "MOMENTUM", "POT_OF_GOLD")
MARKETS = {"NBA": ("nba_moneyline", "nba_spread", "nba_game_total", "nba_team_total"),
           "NFL": ("nfl_moneyline", "nfl_spread", "nfl_game_total", "nfl_team_total"),
           "NHL": ("nhl_moneyline", "nhl_puck_line", "nhl_game_total")}
BANDS = ("T1", "T2", "T3")
GAP, AGREE, MIN_GAMES, HALVES = 0.03, 0.02, 20, 40
GAPS = {"under": [-1.01, -GAP], "near": [-GAP, GAP], "over": [GAP, 1.01]}

# the one declared leaf family, in first-match order
LEAVES = {f"{g}/{a}": ({"gap": GAPS[g], "ladder_gap": [-AGREE, AGREE] if a == "agree" else [-1.01, 1.01]}) for g in GAPS for a in ("agree", "disagree")}
LEAVES.update({f"{g}/lines_unknown": {"gap": GAPS[g]} for g in GAPS})
LEAVES["gap_unknown"] = {}


def leaf_of(gap, ladder_gap):
    for name, when in LEAVES.items():
        if OM._fits(when.get("gap", [-9, 9]), 0.0 if "gap" not in when else (None if pd.isna(gap) else gap)) and \
                ("ladder_gap" not in when or OM._fits(when["ladder_gap"], None if pd.isna(ladder_gap) else ladder_gap)):
            return name


def stats(long, keys):
    """mean excess, its game-clustered squared error, games, mean cost, per (keys)."""
    g = long.groupby(keys + ["sport_game"], sort=False).agg(s=("x", "sum"), n=("x", "size"), c=("cost", "sum"))
    t = g.groupby(level=list(range(len(keys))), sort=False).sum()
    t["mean"], t["cost"] = t.s / t.n, t.c / t.n
    r = g.join(t[["mean"]], on=keys)
    r["e2"] = (r.s - r["mean"] * r.n) ** 2
    t["games"] = g.groupby(level=list(range(len(keys))), sort=False).size()
    t["se2"] = r.e2.groupby(level=list(range(len(keys))), sort=False).sum() / t.n ** 2 * t.games / (t.games - 1).clip(lower=1)
    t.loc[t.games < 2, "se2"] = 0.25
    return t[["mean", "se2", "games", "cost"]]


def longform(d):
    out = []
    for a in ARMS:
        z = d[d[f"x_{a}"].notna()][["sport", "market", "band", "leaf", "why", "sport_game", f"x_{a}", f"n_{a}"]].copy()
        z.columns = ["sport", "market", "band", "leaf", "why", "sport_game", "x", "n"]
        z["arm"], z["cost"] = a, z.x - z.n
        out.append(z)
    return pd.concat(out, ignore_index=True)


def tau(t, parent):
    z = t[t.games >= MIN_GAMES]
    if not len(z):
        return 0.0
    p = np.array([parent.get(i, 0.0) for i in z.index])
    return float(max(0.0, np.mean((z["mean"].values - p) ** 2 - z.se2.values)))


class Fit:
    """arm -> leaf, (sport, leaf), (market, leaf), (market, band, leaf): value, variance, cost, own games."""

    def __init__(self, long):
        self.node = {}
        for arm, z in long.groupby("arm"):
            top = stats(z.assign(k="all"), ["k", "leaf"]).droplevel(0)
            t2 = max(0.0, float(np.mean(top["mean"][top.games >= MIN_GAMES] ** 2 - top.se2[top.games >= MIN_GAMES]))) if (top.games >= MIN_GAMES).any() else 0.0
            for leaf, r in top.iterrows():
                b = t2 / (t2 + r.se2) if t2 + r.se2 > 0 else 0.0
                self.node[arm, ("*", None, leaf)] = dict(v=b * r["mean"], var=b * r.se2, cost=r.cost, games=int(r.games), own=r["mean"], b=b, tau2=t2)
            sp = stats(z, ["sport", "leaf"])
            mk = stats(z, ["market", "leaf"])
            cell = stats(z, ["market", "band", "leaf"])
            sport_of = {m: s for s, ms in MARKETS.items() for m in ms}
            self._level(arm, sp, lambda k: ("*", None, k[1]), lambda k: (k[0], None, k[1]), False)
            self._level(arm, mk, lambda k: (sport_of[k[0]], None, k[1]), lambda k: (k[0], None, k[1]), False)
            self._level(arm, cell, lambda k: (k[0], None, k[2]), lambda k: (k[0], k[1], k[2]), True)

    def _level(self, arm, t, parent_key, key, is_cell):
        parent = {i: self.node.get((arm, parent_key(i)), {}).get("v", 0.0) for i in t.index}
        t2 = tau(t, parent)
        for i, r in t.iterrows():
            p = self.node.get((arm, parent_key(i))) or dict(v=0.0, var=t2, cost=r.cost, tau2=t2)
            enough = not is_cell or r.games >= MIN_GAMES
            b = t2 / (t2 + r.se2) if enough and t2 + r.se2 > 0 else 0.0
            v = p["v"] + b * (r["mean"] - p["v"])
            var = b * r.se2 + (1 - b) ** 2 * p["var"] if enough else p["var"] + t2
            self.node[arm, key(i)] = dict(v=v, var=var, cost=r.cost if enough else p["cost"], games=int(r.games), own=r["mean"], b=b, tau2=t2)

    def get(self, arm, sport, market, band, leaf):
        """The node that speaks for this cell and leaf: its own, else the narrowest ancestor, widened (borrowed)."""
        own = self.node.get((arm, (market, band, leaf)))
        if own:
            return own, own["games"]
        for k in ((market, None, leaf), (sport, None, leaf), ("*", None, leaf)):
            p = self.node.get((arm, k))
            if p:
                return {**p, "var": p["var"] + p["tau2"]}, 0
        return None, 0

    def arms(self, sport, market, band, leaf):
        out = {}
        for a in ARMS:
            n, games = self.get(a, sport, market, band, leaf)
            if a == "MODEL_FADE" and leaf == "gap_unknown":
                n = None
            out[a] = None if n is None else dict(net=round(float(n["v"] - n["cost"]), 5), se=round(float(np.sqrt(n["var"])), 5), games=games)
        return out

    def pick(self, sport, market, band, leaf):
        got = {a: v for a, v in self.arms(sport, market, band, leaf).items() if v}
        best = max(got, key=lambda a: got[a]["net"], default=None)
        return best if best and got[best]["net"] > got[best]["se"] else "NO_BET"


def miss_table(fit, a_long, b_long, extra=()):
    """held-out squared miss of the excess estimate per sport: sharing, alone, zero (rows-weighted, cells with 8+ games)."""
    keys = ["sport", "market", "band", "leaf", "arm"]
    held = b_long.groupby(keys).agg(m=("x", "mean"), n=("x", "size"), g=("sport_game", "nunique"))
    held = held[held.g >= 8]
    alone = a_long.groupby(["market", "band", "leaf", "arm"]).x.mean().to_dict()
    acc = Counter()
    for (s, m, band, leaf, arm), r in held.iterrows():
        n, _ = fit.get(arm, s, m, band, leaf)
        est = dict(sharing=n["v"] if n else 0.0, alone=alone.get((m, band, leaf, arm), 0.0), zero=0.0)
        for k, v in est.items():
            acc[s, k] += r.n * (v - r.m) ** 2
        acc[s, "w"] += r.n
    return acc


def old_choice(rows):
    """The serving router's side per row (market state only: no filters, no model p)."""
    out = []
    for x in rows.itertuples():
        SR._SEEN.clear()
        mid = float(x.mid)
        r = SR.route_row(dict(sport=x.sport, market_type=x.market.upper(), band=x.band, market_ticker=x.ticker,
                              event_ticker=x.ticker.rsplit("-", 1)[0], yes_bid=float(x.bid), yes_ask=float(x.ask),
                              half_spread=(x.ask - x.bid) / 2, p_yes=None, horizon_hours_to_start=float(x.hours)),
                         x.ticker.split("-")[0], prev_mid=None if pd.isna(x.move) else mid - float(x.move),
                         ledger_path="/nonexistent")
        out.append(str(r.get("side") or "").upper())
    return out


def net_of_side(x, side):
    if side not in ("YES", "NO"):
        return np.nan
    return R.side_net(dict(y=x.y, market_ticker=x.ticker, yes_bid=x.bid, yes_ask=x.ask), side)


def main():
    d = pd.read_csv(HERE / "rows.csv.gz", dtype={"game": str})
    d["sport_game"] = d.sport + ":" + d.game
    d["leaf"] = [leaf_of(g, lg) for g, lg in zip(d.gap, d.ladder_gap)]
    d["old_side"] = old_choice(d)
    d["old_net"] = [net_of_side(x, x.old_side) for x in d.itertuples()]
    long = longform(d)
    games = np.array(sorted(d.sport_game.unique()))
    miss, taken, why_miss = Counter(), Counter(), Counter()
    rng = np.random.default_rng(183)
    for half in range(HALVES):
        a = set(rng.choice(games, len(games) // 2, replace=False))
        fit_long, held_long = long[long.sport_game.isin(a)], long[~long.sport_game.isin(a)]
        fit = Fit(fit_long)
        miss += miss_table(fit, fit_long, held_long)
        held = d[~d.sport_game.isin(a)]
        for (s, m, band, leaf), z in held.groupby(["sport", "market", "band", "leaf"]):
            pick = fit.pick(s, m, band, leaf)
            old = z.old_net.dropna()
            taken[s, "old", "rows"] += len(z)
            taken[s, "old", "bets"] += len(old)
            taken[s, "old", "net"] += old.sum()
            if pick != "NO_BET":
                got = z[f"n_{pick}"].dropna()
                taken[s, pick, "bets"] += len(got)
                taken[s, pick, "net"] += got.sum()
                for k in ("new",):
                    taken[s, k, "bets"] += len(got)
                    taken[s, k, "net"] += got.sum()
        # the reason: does cutting a cell's leaf by why it is there predict held-out rows better?
        fz = fit_long[fit_long.why.notna()]
        hz = held_long[held_long.why.notna()]
        k = ["sport", "market", "band", "leaf", "arm"]
        t = stats(fz, ["market", "band", "leaf", "arm", "why"])
        parent = {}
        for (m, band, leaf, arm, why), r in t.iterrows():
            n, _ = fit.get(arm, m[:3].upper(), m, band, leaf)
            parent[m, band, leaf, arm, why] = n["v"]
        t2 = tau(t, parent)
        held_why = hz.groupby(k + ["why"]).agg(m=("x", "mean"), n=("x", "size"), g=("sport_game", "nunique"))
        for (s, m, band, leaf, arm, why), r in held_why[held_why.g >= 8].iterrows():
            n, _ = fit.get(arm, s, m, band, leaf)
            without = n["v"] if n else 0.0
            cut = without
            if (m, band, leaf, arm, why) in t.index:
                o = t.loc[(m, band, leaf, arm, why)]
                if o.games >= MIN_GAMES and t2 + o.se2 > 0:
                    cut = without + t2 / (t2 + o.se2) * (o["mean"] - without)
            why_miss[s, "without"] += r.n * (without - r.m) ** 2
            why_miss[s, "with"] += r.n * (cut - r.m) ** 2
            why_miss[s, "w"] += r.n
    judge = dict(miss_c={}, kept={}, why_miss_c={}, chosen={})
    for s in MARKETS:
        w = miss[s, "w"]
        got = {k: round(100 * float(np.sqrt(miss[s, k] / w)), 3) for k in ("sharing", "alone", "zero")}
        judge["miss_c"][s] = got
        judge["kept"][s] = bool(got["sharing"] < got["alone"] and got["sharing"] < got["zero"])
        if why_miss[s, "w"]:
            judge["why_miss_c"][s] = {k: round(100 * float(np.sqrt(why_miss[s, k] / why_miss[s, "w"])), 3) for k in ("with", "without")}
        judge["chosen"][s] = {k: dict(bets_per_half=round(taken[s, k, "bets"] / HALVES, 1),
                                      net_c_per_bet=None if not taken[s, k, "bets"] else round(100 * float(taken[s, k, "net"] / taken[s, k, "bets"]), 2),
                                      net_usd_per_half=round(float(taken[s, k, "net"] / HALVES), 2))
                              for k in ("new", "old") + ARMS}
        judge["chosen"][s]["held_rows_per_half"] = round(taken[s, "old", "rows"] / HALVES, 1)

    fit = Fit(long)
    as_of = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    seen = {k: int(v) for k, v in d.groupby(["market", "band"]).sport_game.nunique().items() for k in [k]}
    judge["cells"], judge["picks"] = {}, Counter()
    for s, markets in MARKETS.items():
        cells = {}
        for m in markets:
            for band in BANDS:
                n_games = seen.get((m, band), 0)
                leaves = []
                for name, when in LEAVES.items():
                    pick = fit.pick(s, m, band, name) if judge["kept"][s] else "NO_BET"
                    judge["picks"][pick] += 1
                    leaves.append(dict(id=name, when=when, pick=pick, arms=fit.arms(s, m, band, name)))
                note = []
                if not n_games:
                    note.append("borrowed: no past rows for this market; every number is the sport's shared estimate")
                elif n_games < 100:
                    note.append(f"thin: {n_games} games of its own")
                if not judge["kept"][s]:
                    note.append("sharing did not beat alone and zero on held-out games in this sport: every leaf starts from no bet")
                cells[f"{m}|{band}"] = dict(asks=["gap", "ladder_gap"], games=n_games, borrowed=not n_games, note="; ".join(note), leaves=leaves)
                judge["cells"][f"{m}|{band}"] = n_games
        doc = dict(schema=1, as_of=as_of, source="12_EXPLORATORY/line_choices_183 (SPEC.md)", cells=cells)
        bad = OM.check_choices(doc)
        assert not bad, bad[:5]
        safe_out(OUT / f"{s.lower()}_lines.json").write_text(json.dumps(doc, indent=1) + "\n", encoding="utf-8")
    judge["tau2"] = {a: {"top": next((v["tau2"] for (arm, k), v in fit.node.items() if arm == a and k[0] == "*"), None),
                         "cell_b_median": round(float(np.median([v["b"] for (arm, k), v in fit.node.items() if arm == a and k[1] is not None])), 3)} for a in ARMS}
    safe_out(HERE / "judge.json").write_text(json.dumps(judge, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(judge, indent=1))


if __name__ == "__main__":
    main()
