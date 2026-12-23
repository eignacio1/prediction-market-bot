"""W175.5 first look, DESCRIPTION ONLY: what each leaf value paid on rows.csv (read from leaves.csv), against the mid and against
a resting bid at bid+1c IF FILLED (maker fee). rows.csv has been cut many times; role and fav repeat W174.2's cuts."""
from statistics import NormalDist

import pandas as pd

import data as D
from _fence import safe_out
from prediction_market_bot.quant.inference import benjamini_hochberg
from prediction_market_bot.quant.money import fee_rate
from prediction_market_bot.quant.variance import clustered_mean, games_needed, icc, partial_pool

LEAVES = ("player_type", "role", "opp_defence", "fav", "usage_trend")  # mate_out has no scored rows (Muse starts 11-10)
REPEAT = {"role", "fav"}
MIN_ROWS, MIN_GAMES, CHEAP = 40, 20, 0.20


def prepare():
    r = pd.read_csv(D.REPO / "12_EXPLORATORY/props_context/leaves.csv")
    rest = [max(b, min(b + 0.01, a - 0.01)) for b, a in zip(r.bid, r.ask)]
    r["rest_net"] = [s - p - fee_rate(x, p, "maker", "prelive") for s, p, x in zip(r.settle, rest, r.series)]
    r["mid"] = (r.bid + r.ask) / 2
    r["mid_net"] = r.settle - r.mid
    r["gk"] = r.sport + r.game.astype(str)
    return r


def cells(r):
    """One dict per (sport, leaf, value) with enough rows: means, clustered se, and the difference from the sport's other
    known rows (linearised, clustered by game) with its two-sided p."""
    out = []
    for sport, s in r.groupby("sport"):
        for leaf in LEAVES:
            known = s[s[leaf] != "unknown"]
            for value, c in known.groupby(leaf):
                if len(c) < MIN_ROWS or c.gk.nunique() < MIN_GAMES or len(known) - len(c) < MIN_ROWS:
                    continue
                inside = known[leaf] == value
                p = inside.mean()
                m1, m0 = known.rest_net[inside].mean(), known.rest_net[~inside].mean()
                infl = [(y - m1) / p if i else -(y - m0) / (1 - p) for y, i in zip(known.rest_net, inside)]
                d = clustered_mean([m1 - m0 + v for v in infl], list(known.gk))
                a = clustered_mean(list(c.rest_net), list(c.gk))
                m = clustered_mean(list(c.mid_net), list(c.gk))
                out.append({"sport": sport, "leaf": leaf, "value": value, "n": len(c), "games": c.gk.nunique(),
                            "paid": c.settle.mean(), "mid": c.mid.mean(), "mid_net": m["mean"], "rest": a["mean"],
                            "se": a["se"], "diff": d["mean"], "p": 2 * (1 - NormalDist().cdf(abs(d["mean"] / d["se"]))),
                            "sd": float(c.rest_net.std()), "icc": icc(list(c.rest_net), list(c.gk)),
                            "per_game": len(c) / c.gk.nunique()})
        avg = s.rest_net.mean()
        for leaf in LEAVES:  # shrink each value toward the sport's own average; tau is the leaf's between-value spread
            here = [x for x in out if x["sport"] == sport and x["leaf"] == leaf]
            tau = partial_pool({x["value"]: (x["rest"], x["se"]) for x in here})["tau"] if len(here) > 1 else 0.0
            for x in here:
                w = tau ** 2 / (tau ** 2 + x["se"] ** 2)
                x["shrunk"] = avg + w * (x["rest"] - avg)
    return out


def table(out, title):
    keep = benjamini_hochberg([x["p"] for x in out], q=0.10)
    lines = [f"## {title}", "", "Cents a contract. `diff` = bid+1c net minus the sport's other rows. BH = kept at 10% false discovery.", "",
             "| sport | leaf | value | n | games | paid | mid | at mid | bid+1c | shrunk | se | diff | p | BH |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for x, k in zip(out, keep):
        lines.append(f"| {x['sport']} | {x['leaf']}{' (repeat)' if x['leaf'] in REPEAT else ''} | {x['value']} | {x['n']} | {x['games']} | "
                     f"{100 * x['paid']:.1f} | {100 * x['mid']:.1f} | {100 * x['mid_net']:+.2f} | {100 * x['rest']:+.2f} | "
                     f"{100 * x['shrunk']:+.2f} | {100 * x['se']:.2f} | {100 * x['diff']:+.2f} | {x['p']:.3f} | {'yes' if k else 'no'} |")
    return lines + [""]


def main():
    r = prepare()
    base = ["## Sport averages", "", "| sport | n | games | paid | mid | bid+1c |", "|---|---|---|---|---|---|"]
    for sport, s in r.groupby("sport"):
        base.append(f"| {sport} | {len(s)} | {s.gk.nunique()} | {100 * s.settle.mean():.1f} | {100 * s.mid.mean():.1f} | "
                    f"{100 * s.rest_net.mean():+.2f} |")
    every, cheap = cells(r), cells(r[r.mid <= CHEAP + 1e-9])
    need = ["## Sample a forward test needs (80% power, one-sided 5%, clustered by game)", "",
            "Games to see a 5c and a 10c bid+1c net above zero inside one cheap value, at that value's own spread.", "",
            "| sport | leaf | value | rows per game | games for 5c | games for 10c |", "|---|---|---|---|---|---|"]
    for x in sorted(cheap, key=lambda x: -x["diff"])[:6]:
        g5, g10 = (games_needed(x["sd"], x["per_game"], x["icc"], e) for e in (0.05, 0.10))
        need.append(f"| {x['sport']} | {x['leaf']} | {x['value']} | {x['per_game']:.1f} | {round(g5)} | {round(g10)} |")
    out = ["# W175.5 leaf table (description only, EXPLORATORY)", ""] + base + [""] + table(every, "All rows")
    out += table(cheap, f"Cheap rows (mid {int(CHEAP * 100)}c or less)") + need
    safe_out("props_context/leaf_table.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
