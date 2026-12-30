"""W165.5 reproduction: does ``board_draws.prop_shapes.price_prop_ladder`` give W163.2's columns from W163.2's cached ladders?

Two columns, on the held-out set 163.2 scored (2025 weeks 15-17, 30 games, 10,000 draws, rung != the ladder's main rung):
  RSHYDS hurdle      163.2's ``better`` (zero-inflated lognormal, pi0 0, sigma 1.1)  vs  the selector's RSHYDS row (no engine, no network).
  RECYDS engine_rung 163.2's ``engine_rung`` (``ppl.engine_rung_p`` on its draws)    vs  the selector's RECYDS row (``anchor(player_rungs=True)``).
Both are priced from the SAME collected records (``nfl_*of*.jsonl``) and the same draws; no outcome is read except to report the mean log loss next to
163.2's json. 163.2's own modules (``ppl``, ``score``, ``engine``, ``shape``) are imported, never copied.

    python3 reproduce_163_2.py --records <dir with nfl_*of*.jsonl> [--n 10000] [--games N] [--no-engine] [--out result_w165_5_reproduce.json]

The records are not checked in (163.2's .gitignore); they are ~1 MB in the main folder's 12_EXPLORATORY/nfl_props_shape/out/ on the operator's Mac (moved there 12-30). The weekly stats cache
``engine.py`` reads is the repo's ``exp_output/NFL/passyds_cache`` (absolute path in ``engine.CACHE``).
"""
import argparse, dataclasses, glob, json, os, sys, time
from collections import Counter
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.abspath(os.path.join(HERE, "..", "..", "src"))
W163 = os.path.abspath(os.path.join(HERE, "..", "nfl_props_shape"))
sys.path.insert(0, SRC)
sys.path.insert(1, W163)
sys.path.insert(2, os.path.join(HERE, ".."))
from _fence import safe_out  # noqa: E402
from prediction_market_bot.board_draws import legs as L, prop_shapes as PS, quotes as Q  # noqa: E402
assert PS.__file__.startswith(SRC), "the selector under test must be this tree's"
import ppl, base_run as BR, score as SC, shape as SH  # noqa: E402  (163.2's, unedited)

STAT_OF = {"RECYDS": "KXNFLRECYDS", "RSHYDS": "KXNFLRSHYDS"}


def load_records(records_dir):
    recs = {}
    for p in glob.glob(os.path.join(records_dir, "nfl_*of*.jsonl")):
        for line in open(p):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            recs[r["suffix"]] = r
    return recs


def heldout_games(recs, wk):
    return sorted(s for s in recs if wk.get(s, (None, None))[0] == 2025 and wk[s][1] > SC.SEL_WEEK_MAX)


def ladder_quotes(rungs, decision):
    """The ladder's two-sided rungs as Quotes, the shape the live challenger hands the selector."""
    return [Q.Quote(r["ticker"], r["bid"], r["ask"], decision, None, "w163_2_cache") for r in rungs]


def compare_rshyds(recs, wk, games=None):
    """Per-rung: (selector p, 163.2's ``better`` p, y, game). Held-out rungs only."""
    sel = SH.price  # 163.2's pricer
    chosen = dict(family="hurdle_ln", params=dict(pi0=0.0, sigma=1.1))     # 163.2's selected RSHYDS row (result_w163_2.json "chosen")
    out = []
    for suf in games or heldout_games(recs, wk):
        rec = recs[suf]
        for (side, code, st), rungs in BR.ladders_of(rec, STAT_OF["RSHYDS"]).items():
            if len(rungs) < 2:
                continue
            main = ppl.pick_main(rungs)
            qs = ladder_quotes(rungs, rec["decision"])
            res = PS.price_prop_ladder(None, "nfl", "RSHYDS", [r["ticker"] for r in rungs if r is not main], qs, decision_ts=rec["decision"])
            for r in rungs:
                if r is main:
                    continue
                out.append(dict(game=suf, ticker=r["ticker"], p=res["prices"][r["ticker"]], ref=sel(chosen["family"], chosen["params"], main["line"], main["mid"], r["line"]),
                                y=r["y"], status=res["status"], shape=res["shape"], main=res["main"] == main["ticker"]))
    return out


def compare_recyds(recs, wk, games=None, n=10000):
    """Per-rung: (selector p, 163.2's ``engine_rung`` p, y, game) on the rungs 163.2 scored (the player is in the draws and the reference exists)."""
    import engine as EN
    eng = EN.Engine(n=n)
    out, cnt = [], Counter()
    for suf in games or heldout_games(recs, wk):
        rec = recs[suf]
        season, week = wk[suf]
        g, info = eng.draws(rec, season, week)
        if g is None:
            cnt[f"game:{info}"] += 1
            continue
        pl = {}
        for (side, code), pid in info["pid_of"].items():                    # re-key nflverse id -> Kalshi code (164.2's wiring gap, same as its replay)
            for st in ("RECYDS",):
                x = g.players.get((side, pid, st))
                if x is not None:
                    pl[(side, code, st)] = x
        g2 = dataclasses.replace(g, players=pl)
        for (side, code, st), rungs in BR.ladders_of(rec, STAT_OF["RECYDS"]).items():
            if len(rungs) < 2 or (side, code, st) not in pl:
                continue
            main = ppl.pick_main(rungs)
            x = np.asarray(pl[(side, code, st)])
            qs = ladder_quotes(rungs, rec["decision"])
            res = PS.price_prop_ladder(g2, "nfl", "RECYDS", [r["ticker"] for r in rungs if r is not main], qs, decision_ts=rec["decision"])
            for r in rungs:
                if r is main:
                    continue
                ref = ppl.engine_rung_p(x, main["line"], main["mid"], r["line"])
                if ref is None:
                    cnt["ref_none"] += 1
                    continue
                cnt[res["status"]] += 1
                out.append(dict(game=suf, ticker=r["ticker"], p=res["prices"][r["ticker"]], ref=ref, y=r["y"], status=res["status"], shape=res["shape"]))
    return out, dict(cnt)


def summarize(rows):
    d = np.array([abs(r["p"] - r["ref"]) for r in rows if r["p"] is not None])
    return dict(rows=len(rows), priced=int(len(d)), max_abs_diff=float(d.max()) if len(d) else None, mean_abs_diff=float(d.mean()) if len(d) else None,
                n_over_1e_5=int((d > 1e-5).sum()),
                logloss_selector=float(np.mean([ppl.ll(r["p"], r["y"]) for r in rows if r["p"] is not None])) if len(d) else None,
                logloss_163_2=float(np.mean([ppl.ll(r["ref"], r["y"]) for r in rows if r["p"] is not None])) if len(d) else None,
                games=len({r["game"] for r in rows}), shapes=dict(Counter(r["shape"] for r in rows)), statuses=dict(Counter(r["status"] for r in rows)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--records", required=True)
    ap.add_argument("--n", type=int, default=10000)
    ap.add_argument("--games", type=int, default=None, help="first N held-out games only (smoke)")
    ap.add_argument("--no-engine", action="store_true")
    ap.add_argument("--out", default=os.path.join(HERE, "result_w165_5_reproduce.json"))
    a = ap.parse_args()
    wk, recs = SC.weeks(), load_records(a.records)
    games = heldout_games(recs, wk)[: a.games]
    t0 = time.time()
    out = dict(records=len(recs), heldout_games=len(games), n_draws=a.n, table_digest=PS.table_digest())
    out["RSHYDS_hurdle"] = summarize(compare_rshyds(recs, wk, games))
    ref = json.load(open(os.path.join(W163, "result_w163_2.json")))["tables"]["RSHYDS"]["base"]
    out["RSHYDS_hurdle"]["json_163_2"] = dict(rows=ref["rows"], games=ref["games"], logloss_better=ref["logloss_better"])
    if not a.no_engine:
        rows, cnt = compare_recyds(recs, wk, games, a.n)
        out["RECYDS_engine_rung"] = summarize(rows)
        out["RECYDS_engine_rung"]["counts"] = cnt
        e = json.load(open(os.path.join(W163, "result_w163_2.json")))["tables"]["RECYDS"]["engine_set"]
        out["RECYDS_engine_rung"]["json_163_2"] = dict(rows=e["rows"], games=e["games"], logloss_engine_rung=e["logloss_engine_rung"])
    out["seconds"] = round(time.time() - t0, 1)
    json.dump(out, open(safe_out(a.out), "w"), indent=1, default=float)
    print(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
