"""W163.2 scorer. REPORT ONLY. Reads the collected records (collect.py), picks each stat's better generic family on the SELECTION set
(2025 regular season, weeks 1-9, i.e. games before week 10), freezes it, and scores on the HELD-OUT set (2025 weeks 10+ and the 2026 pre-floor
games) with paired, game-clustered 90% intervals. Engine columns on the held-out set only.

  python3 score.py [--no-engine] [--engine-n 10000] [--out result.json]
"""
import argparse, glob, json, os, sys, time
from collections import Counter, defaultdict
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ppl, base_run as BR, collect as CO, shape as SH  # noqa: E402
from prediction_market_bot.board_draws import legs as L  # noqa: E402

STATS = ["PASSYDS", "RECYDS", "RSHYDS", "REC"]
SERIES_STAT = {"KXNFLPASSYDS": "PASSYDS", "KXNFLRECYDS": "RECYDS", "KXNFLRSHYDS": "RSHYDS", "KXNFLREC": "REC"}
SEL_WEEK_MAX = 14   # cache holds only 2025 weeks 13-17 (collection stopped by the operator): select on 13-14, score on 15-17


def weeks():
    import pandas as pd
    out = {}
    g = pd.read_parquet(CO.CACHE); g = g[(g.season == 2025) & (g.game_type == "REG")]
    for r in g.itertuples():
        a, h = CO.FIX.get(r.away_team, r.away_team), CO.FIX.get(r.home_team, r.home_team)
        dt = pd.Timestamp(r.gameday); out[f"{dt:%y}{CO.MON[dt.month-1]}{dt:%d}{a}{h}"] = (2025, int(r.week))
    d = json.load(open(os.path.join(BR.REPO, "data/schedules/nfl_2026.json")))
    for g in d["games"]:
        dt = pd.Timestamp(g["gameday"]); out[f"{dt:%y}{CO.MON[dt.month-1]}{dt:%d}{g['away']}{g['home']}"] = (2026, int(g["week"]))
    return out


def load_records():
    recs = {}
    for p in glob.glob(os.path.join(HERE, "out", "nfl_*of*.jsonl")):
        for line in open(p):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            recs[r["suffix"]] = r
    return recs


def build_rows(recs, wk):
    rows, cov = [], defaultdict(Counter)
    for suf, rec in recs.items():
        season, week = wk.get(suf, (None, None))
        for s in CO.ppl.SERIES["nfl"]["props"]:
            f = rec["families"].get(s)
            if not f or not f["markets"]:
                continue
            stat = SERIES_STAT[s]
            lad = BR.ladders_of(rec, s)
            sc = {k: v for k, v in lad.items() if len(v) >= 2}
            c = cov[(season, stat)]
            c["games_with_event"] += 1; c["games_scoreable"] += bool(sc); c["ladders"] += len(sc); c["heldout_rungs"] += sum(len(v) - 1 for v in sc.values())
            for (side, player, st), rungs in sc.items():
                main = ppl.pick_main(rungs)
                for r in rungs:
                    if r is main:
                        continue
                    rows.append(dict(game=suf, season=season, week=week, stat=stat, side=side, player=player, line=r["line"], main_line=main["line"],
                                     main_mid=main["mid"], mid=r["mid"], y=r["y"], split=("sel" if season == 2025 and week <= SEL_WEEK_MAX else "test")))
    return rows, cov


def add_generic(rows, chosen):
    for r in rows:
        r["normal"] = SH.normal_p(r["stat"], r["main_line"], r["main_mid"], r["line"])
        c = chosen.get(r["stat"])
        r["better"] = SH.price(c["family"], c["params"], r["main_line"], r["main_mid"], r["line"]) if c else None


def add_engine(rows, recs, wk, n):
    import engine as EN
    eng = EN.Engine(n=n)
    by = defaultdict(list)
    for r in rows:
        by[r["game"]].append(r)
    status = Counter(); t0 = time.time()
    for i, (suf, rs) in enumerate(sorted(by.items())):
        season, week = wk[suf]
        g, info = eng.draws(recs[suf], season, week)
        if g is None:
            status[info] += 1
            continue
        status["ok"] += 1
        for r in rs:
            x = EN.Engine.player_x(g, info, r["side"], r["player"], r["stat"])
            if x is None:
                status["player_not_in_draws"] += 0
                continue
            x = np.asarray(x)
            r["engine"] = ppl.engine_p(x, r["line"])
            r["engine_rung"] = ppl.engine_rung_p(x, r["main_line"], r["main_mid"], r["line"])
        if i % 10 == 0:
            print(f"engine {i}/{len(by)} {time.time()-t0:.0f}s", flush=True)
    return dict(status)


def tables(rows, with_engine):
    out = {}
    sets = [("all", lambda r: True)] + [(s, (lambda s: lambda r: r["stat"] == s)(s)) for s in STATS] + [("yards", lambda r: r["stat"] in SH.YARDS)]
    for name, f in sets:
        sub = [r for r in rows if f(r) and r["split"] == "test"]
        if not sub:
            continue
        t = dict(base=ppl.table(sub, ["normal", "better", "mid"], [("normal", "mid"), ("better", "mid"), ("better", "normal")]),
                 base_mid_0p10_0p90=ppl.table([r for r in sub if 0.10 <= r["mid"] <= 0.90], ["normal", "better", "mid"], [("normal", "mid"), ("better", "mid"), ("better", "normal")]))
        if with_engine:
            t["engine_set"] = ppl.table(sub, ["engine", "engine_rung", "better", "normal", "mid"],
                                        [("engine", "mid"), ("engine", "better"), ("engine", "normal"), ("engine_rung", "better"), ("engine_rung", "normal"), ("engine_rung", "mid"), ("better", "mid"), ("normal", "mid")])
        out[name] = t
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--no-engine", action="store_true"); ap.add_argument("--engine-n", type=int, default=10000)
    ap.add_argument("--out", default=os.path.join(HERE, "result_w163_2.json")); a = ap.parse_args()
    wk, recs = weeks(), load_records()
    rows, cov = build_rows(recs, wk)
    out = dict(records=len(recs), rows=len(rows), coverage={f"{k[0]}|{k[1]}": dict(v) for k, v in sorted(cov.items(), key=str)})
    sel = [r for r in rows if r["split"] == "sel"]; test = [r for r in rows if r["split"] == "test"]
    out["n"] = dict(selection_rows=len(sel), selection_games=len({r["game"] for r in sel}), test_rows=len(test), test_games=len({r["game"] for r in test}))
    chosen, audit = {}, {}
    for st in STATS:
        rs = [r for r in sel if r["stat"] == st]
        best, tab = SH.select(rs, st) if rs else (None, [])
        chosen[st] = best; audit[st] = dict(selection_rows=len(rs), selection_games=len({r["game"] for r in rs}), best=best, top5=tab[:5],
                                           normal_selection_logloss=(float(np.mean([ppl.ll(SH.normal_p(st, r["main_line"], r["main_mid"], r["line"]), r["y"]) for r in rs])) if rs else None))
    out["chosen"] = audit
    add_generic(rows, chosen)
    if not a.no_engine:
        out["engine_status"] = add_engine([r for r in rows if r["split"] == "test"], recs, wk, a.engine_n)
    out["tables"] = tables(rows, not a.no_engine)
    json.dump(out, open(BR.safe_out(a.out), "w"), indent=1, default=float)
    print(json.dumps(dict(n=out["n"], chosen={k: (v["best"] and (v["best"]["family"], v["best"]["params"], round(v["best"]["logloss"], 4), "normal", round(v["normal_selection_logloss"], 4))) for k, v in audit.items()}), indent=1))
    for name, t in out["tables"].items():
        for k, v in t.items():
            print(f"\n[{name}] {k}", json.dumps({m: ([round(x, 4) for x in z] if isinstance(z, list) else (round(z, 4) if isinstance(z, float) else z)) for m, z in v.items() if "brier" not in m}))


if __name__ == "__main__":
    main()
