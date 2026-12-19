"""W164.4 scorer. REPORT ONLY. Reads the collected NHL ladders (collect.py), splits games by date at the MEDIAN tip (earlier half = selection: generic
parameters chosen there; later half = scoring), freezes, scores paired and game-clustered (90%). Engine columns on the scoring half only (the engine has
no tunable).  python3 score.py [--no-engine] [--engine-root DIR] [--out result_w164_4.json]
TWO TESTS per stat (goals = KXNHLGOAL, points = KXNHLPTS):
  LEVEL  the 1+ rung (anytime goal / anytime point), no ladder level supplied: mid | base (pooled base rate) | engine (game-anchored skater layer).
  SHAPE  every rung but the ladder's main rung, level supplied by the main rung: mid | poisson | nb (selected) | engine | engine_rung."""
import argparse, glob, json, os, sys, time
from collections import Counter, defaultdict
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, ".."))
import ppl, shape as SH  # noqa: E402
from _fence import safe_out  # noqa: E402
from prediction_market_bot.board_draws import legs as L, quotes as Q  # noqa: E402

STATS = {"KXNHLGOAL": "goals", "KXNHLPTS": "points"}


def load_records():
    recs = {}
    for p in glob.glob(os.path.join(HERE, "out", "nhl_props*.jsonl")):
        for line in open(p):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            recs[r["suffix"]] = r
    return recs


def ladders_of(rec, series):
    fam = rec["families"][series]
    qs = [Q.Quote(r["ticker"], r["bid"], r["ask"], r["ts"], None, "kalshi_candles") for r in fam["quotes"]]
    return ppl.ladders(qs, {r["ticker"]: r.get("result") for r in fam["quotes"]})


def build(recs, cut):
    level, shape, cov = [], [], defaultdict(Counter)
    for suf, rec in recs.items():
        split = "sel" if rec["tip"] < cut else "test"
        for s, stat in STATS.items():
            f = rec["families"].get(s)
            if not f or not f["markets"]:
                continue
            lad = ladders_of(rec, s)
            c = cov[stat]; c["games_with_event"] += 1; c["markets"] += f["markets"]; c["two_sided_at_tip-1h"] += f["two_sided"]
            c["games_with_a_scoreable_ladder"] += any(len(v) >= 2 for v in lad.values())
            for (side, player, st), rungs in lad.items():
                jers = {r["ticker"]: L.parse_ticker(r["ticker"]).jersey for r in rungs}
                base = dict(game=suf, season=rec["season"], tip=rec["tip"], stat=stat, side=side, player=player, split=split)
                for r in rungs:
                    if r["line"] == 1:
                        level.append(dict(base, jersey=jers[r["ticker"]], line=1, mid=r["mid"], y=r["y"]))
                if len(rungs) >= 2:
                    main = ppl.pick_main(rungs)
                    for r in rungs:
                        if r is not main:
                            shape.append(dict(base, jersey=jers[r["ticker"]], line=r["line"], main_line=main["line"], main_mid=main["mid"], mid=r["mid"], y=r["y"]))
    return level, shape, cov


def add_engine(rows_all, recs, root, n):
    import engine as EN
    eng = EN.Engine(root=root, n=n)
    by = defaultdict(list)
    for r in rows_all:
        by[r["game"]].append(r)
    status, t0 = Counter(), time.time()
    for i, (suf, rs) in enumerate(sorted(by.items())):
        d, res, info = eng.draws(recs[suf])
        if d is None:
            status[info] += 1; continue
        status["game_ok"] += 1; status[f"anchor_{info['anchor_status']}"] += 1; status["goalie_day_file_present" if info["snapshot_day_file"] else "goalie_no_day_file"] += 1
        status["goalie_snapshot_row_used" if info["snapshot_at_utc"] else "goalie_proxy_no_snapshot_row"] += 1
        for sd, src in (info["goalie_rate_source"] or {}).items():
            status[f"goalie_rate_{sd}:{src}"] += 1
        w = res.w if res.status == "ok" else None
        for r in rs:
            x, st = EN.Engine.player_x(d, info, r["side"], r["jersey"], r["stat"], r["player"])
            status[f"row_{st}"] += 1
            if x is None:
                continue
            x = np.asarray(x)
            r["engine"] = ppl.engine_p(x, r["line"], w)
            if "main_line" in r:
                r["engine_rung"] = ppl.engine_rung_p(x, r["main_line"], r["main_mid"], r["line"], w)
        if i % 20 == 0:
            print(f"engine {i}/{len(by)} {time.time()-t0:.0f}s", flush=True)
    return dict(status)


def subsets(rows):
    return {"all_scoring": lambda r: True, "season_2026_27_clean_fit": lambda r: r["season"] == 2026, "season_2025_26_fit_saw_game": lambda r: r["season"] == 2025}


def tables(level, shape):
    out = {}
    for stat in ("goals", "points"):
        for nm, f in subsets(None).items():
            lv = [r for r in level if r["stat"] == stat and r["split"] == "test" and f(r)]
            sh = [r for r in shape if r["stat"] == stat and r["split"] == "test" and f(r)]
            t = {}
            if lv:
                t["level_generic"] = ppl.table(lv, ["mid", "base"], [("base", "mid")])
                t["level_engine_rows"] = ppl.table(lv, ["mid", "base", "engine"], [("engine", "mid"), ("engine", "base"), ("base", "mid")])
            if sh:
                t["shape_generic"] = ppl.table(sh, ["mid", "poisson", "nb"], [("poisson", "mid"), ("nb", "mid"), ("nb", "poisson")])
                t["shape_engine_rows"] = ppl.table(sh, ["mid", "poisson", "nb", "engine", "engine_rung"],
                                                   [("engine", "mid"), ("engine", "nb"), ("engine_rung", "nb"), ("engine_rung", "poisson"), ("engine_rung", "mid"), ("nb", "mid")])
            if t:
                out[f"{stat}|{nm}"] = t
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--no-engine", action="store_true"); ap.add_argument("--engine-n", type=int, default=10000)
    ap.add_argument("--engine-root", default=os.environ.get("NHL_STORE")); ap.add_argument("--out", default=os.path.join(HERE, "result_w164_4.json")); a = ap.parse_args()
    recs = load_records()
    tips = sorted(r["tip"] for r in recs.values()); cut = tips[len(tips) // 2]
    level, shape, cov = build(recs, cut)
    out = dict(games=len(recs), tip_min=tips[0], tip_max=tips[-1], split_at_median_tip=cut, coverage={k: dict(v) for k, v in cov.items()},
               n=dict(level_sel=sum(r["split"] == "sel" for r in level), level_test=sum(r["split"] == "test" for r in level),
                      shape_sel=sum(r["split"] == "sel" for r in shape), shape_test=sum(r["split"] == "test" for r in shape),
                      games_sel=len({r["game"] for r in level + shape if r["split"] == "sel"}), games_test=len({r["game"] for r in level + shape if r["split"] == "test"})))
    chosen = {}
    for stat in ("goals", "points"):
        ls = [r for r in level if r["stat"] == stat and r["split"] == "sel"]
        rate = float(np.mean([r["y"] for r in ls])) if ls else None
        ss = [r for r in shape if r["stat"] == stat and r["split"] == "sel"]
        best, tab = SH.select(ss) if ss else (None, [])
        chosen[stat] = dict(base_rate=rate, level_selection_rows=len(ls), shape_selection_rows=len(ss), nb=best, top5=tab[:5],
                            poisson_selection_logloss=next((t["logloss"] for t in tab if t["params"] == dict(pi0=0.0, alpha=0.0)), None))
        for r in level:
            if r["stat"] == stat:
                r["base"] = rate
        for r in shape:
            if r["stat"] == stat:
                r["poisson"] = SH.p_nb(r["main_line"], r["main_mid"], r["line"], 0.0, 0.0)
                r["nb"] = SH.p_nb(r["main_line"], r["main_mid"], r["line"], **best["params"]) if best else None
    out["chosen"] = chosen
    if not a.no_engine:
        out["engine_status"] = add_engine([r for r in level + shape if r["split"] == "test"], recs, a.engine_root, a.engine_n)
    out["tables"] = tables(level, shape)
    json.dump(out, open(safe_out(a.out), "w"), indent=1, default=float)
    print(json.dumps({k: out[k] for k in ("games", "tip_min", "tip_max", "split_at_median_tip", "coverage", "n", "chosen")}, indent=1, default=float))
    for name, t in out["tables"].items():
        for k, v in t.items():
            print(f"\n[{name}] {k}", json.dumps({m: ([round(x, 4) for x in z] if isinstance(z, list) else (round(z, 4) if isinstance(z, float) else z)) for m, z in v.items() if "brier" not in m}))


if __name__ == "__main__":
    main()
