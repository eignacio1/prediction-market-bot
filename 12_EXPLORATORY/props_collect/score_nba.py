"""W166.4 scorer (NBA props; copy of W165.4's nba_props_shape/score.py, reads THIS folder's out/ and scores what is collected). REPORT ONLY. Method = 163.2's: select each stat's generic family on the EARLIER half of the collected game dates,
freeze it, score on the LATER half with paired, game-clustered 90% intervals (log loss and Brier, probabilities clipped [0.005, 0.995],
delta = first - second, negative = first better).  Columns: mid | normal (Poisson / fixed-CV stand-in) | better (selected family at the main rung) |
engine | engine_rung | engine_corr_rung (w161_4_nba_a).

  python3 score.py [--no-engine] [--out result_w165_4_nba.json]
"""
import argparse, glob, json, os, sys, time
from collections import Counter, defaultdict
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ppl, base_run as BR, shape_nba as SH  # noqa: E402

STATS = ["points", "rebounds", "assists", "threes"]
SERIES_STAT = {"KXNBAPTS": "points", "KXNBAREB": "rebounds", "KXNBAAST": "assists", "KXNBA3PT": "threes"}


def load_records():
    recs = {}
    for p in glob.glob(os.path.join(HERE, "out", "nba_*of*.jsonl")):
        for line in open(p):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            recs[r["suffix"]] = r
    return recs


def build_rows(recs):
    dates = sorted(r["tip"] for r in recs.values())
    cut = dates[len(dates) // 2] if dates else ""                 # earlier half selects, later half scores
    rows, cov = [], defaultdict(Counter)
    for suf, rec in recs.items():
        for s in ppl.SERIES["nba"]["props"]:
            f = rec["families"].get(s)
            if not f or not f["markets"]:
                continue
            stat = SERIES_STAT[s]
            sc = {k: v for k, v in BR.ladders_of(rec, s).items() if len(v) >= 2}
            split = "sel" if rec["tip"] < cut else "test"
            c = cov[(split, stat)]
            c["games_with_event"] += 1; c["games_scoreable"] += bool(sc); c["ladders"] += len(sc); c["heldout_rungs"] += sum(len(v) - 1 for v in sc.values())
            for (side, player, st), rungs in sc.items():
                main = ppl.pick_main(rungs)
                for r in rungs:
                    if r is main:
                        continue
                    rows.append(dict(game=suf, tip=rec["tip"], stat=stat, side=side, player=player, line=r["line"], main_line=main["line"], main_mid=main["mid"],
                                     mid=r["mid"], y=r["y"], split=split))
    return rows, cov, cut


def add_generic(rows, chosen):
    for r in rows:
        r["normal"] = SH.normal_p(r["stat"], r["main_line"], r["main_mid"], r["line"])
        c = chosen.get(r["stat"])
        r["better"] = SH.price(c["family"], c["params"], r["main_line"], r["main_mid"], r["line"]) if c else None


ENGINE_CACHE = os.path.join(HERE, "out", "engine_cols_nba.jsonl")     # {"game": suffix, "cols": {row key: [engine, engine_rung, engine_corr_rung]}} per game; a rerun resumes


def _rk(r):
    return f"{r['side']}|{r['player']}|{r['stat']}|{r['line']}"


def add_engine(rows, recs, deadline_s=600.0):
    """Engine columns per game, cached (a key run is capped at 900 s: the box's timeout). Games beyond the deadline are left for the rerun; their rows carry no engine column."""
    import engine_nba as EN
    cache = {}
    if os.path.exists(ENGINE_CACHE):
        for line in open(ENGINE_CACHE):
            try:
                d = json.loads(line); cache[d["game"]] = d["cols"]
            except ValueError:
                continue
    by = defaultdict(list)
    for r in rows:
        by[r["game"]].append(r)
    status, t0 = Counter(), time.time()
    eng = None
    with open(BR.safe_out(ENGINE_CACHE), "a") as fh:
        for i, (suf, rs) in enumerate(sorted(by.items())):
            if suf not in cache:
                if time.time() - t0 > deadline_s:
                    status["deferred_to_rerun"] += 1; continue
                eng = eng or EN.Engine()
                cols = eng.columns(suf, BR._quotes(recs[suf]["main"]), recs[suf]["decision"])
                for col, (_, w, st) in cols.items():
                    status[f"{col}:{st}"] += 1
                c = {}
                for r in rs:
                    v = [None, None, None]
                    for j, col in ((0, "engine"), (2, "engine_corr")):
                        g, w, st = cols[col]
                        x = None if g is None or w is None else g.players.get((r["side"], r["player"], r["stat"]))
                        if x is None:
                            if g is not None and w is not None:
                                status[f"{col}:player_not_in_draws"] += 1
                            continue
                        x = np.asarray(x)
                        if col == "engine":
                            v[0] = ppl.engine_p(x, r["line"], w)
                            v[1] = ppl.engine_rung_p(x, r["main_line"], r["main_mid"], r["line"], w)
                        else:
                            v[2] = ppl.engine_rung_p(x, r["main_line"], r["main_mid"], r["line"], w)
                    c[_rk(r)] = v
                cache[suf] = c
                fh.write(json.dumps(dict(game=suf, cols=c)) + "\n"); fh.flush()
            else:
                status["cached"] += 1
            for r in rs:
                v = cache[suf].get(_rk(r))
                if v:
                    r["engine"], r["engine_rung"], r["engine_corr_rung"] = v
            if i % 25 == 0:
                print(f"engine {i}/{len(by)} {time.time()-t0:.0f}s", flush=True)
    return dict(status)


def tables(rows, with_engine):
    out = {}
    sets = [("all", lambda r: True)] + [(s, (lambda s: lambda r: r["stat"] == s)(s)) for s in STATS]
    for name, f in sets:
        sub = [r for r in rows if f(r) and r["split"] == "test" and r.get("better") is not None]
        if not sub:
            continue
        t = dict(base=ppl.table(sub, ["normal", "better", "mid"], [("normal", "mid"), ("better", "mid"), ("better", "normal")]))
        if with_engine:
            es = [r for r in sub if r.get("engine_rung") is not None and r.get("engine") is not None and r.get("engine_corr_rung") is not None]
            if es:
                t["engine_set"] = ppl.table(es, ["engine", "engine_rung", "engine_corr_rung", "better", "normal", "mid"],
                                            [("engine", "mid"), ("engine", "better"), ("engine_rung", "better"), ("engine_rung", "normal"), ("engine_rung", "mid"),
                                             ("engine_corr_rung", "engine_rung"), ("engine_corr_rung", "better"), ("better", "mid"), ("normal", "mid")])
        out[name] = t
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--no-engine", action="store_true"); ap.add_argument("--engine-deadline-s", type=float, default=600)
    ap.add_argument("--out", default=os.path.join(HERE, "out", "result_props_score_nba.json")); a = ap.parse_args()
    st_path = os.path.join(HERE, "out", "status_nba.json")
    st = json.load(open(st_path)) if os.path.exists(st_path) else {}
    recs = load_records()
    if not recs:
        print("REFUSED: no collected NBA records in out/nba_*of*.jsonl. Run props_collect_nba_2025_26 first."); return 0
    if not a.no_engine and not os.path.exists(os.path.join(HERE, "out", "inputs.pkl")):
        print("engine: SKIPPED (out/inputs.pkl absent; run props_build_inputs_nba); generic columns only"); a.no_engine = True
    rows, cov, cut = build_rows(recs)
    out = dict(collection_state=st.get("state", "unknown"), collection_not_collected=st.get("not_collected"), partial=st.get("state") != "done", records=len(recs), rows=len(rows), cut_tip=cut, coverage={f"{k[0]}|{k[1]}": dict(v) for k, v in sorted(cov.items())})
    sel = [r for r in rows if r["split"] == "sel"]; test = [r for r in rows if r["split"] == "test"]
    out["n"] = dict(selection_rows=len(sel), selection_games=len({r["game"] for r in sel}), test_rows=len(test), test_games=len({r["game"] for r in test}),
                    dates=[min(r["tip"] for r in recs.values()), max(r["tip"] for r in recs.values())] if recs else None)
    chosen, audit = {}, {}
    for st in STATS:
        rs = [r for r in sel if r["stat"] == st]
        best, tab = SH.select(rs, st) if rs else (None, [])
        chosen[st] = best
        audit[st] = dict(selection_rows=len(rs), selection_games=len({r["game"] for r in rs}), best=best, top5=tab[:5],
                         normal_selection_logloss=(float(np.mean([ppl.ll(SH.normal_p(st, r["main_line"], r["main_mid"], r["line"]), r["y"]) for r in rs])) if rs else None))
    out["chosen"] = audit
    add_generic(rows, chosen)
    if not a.no_engine:
        out["engine_status"] = add_engine([r for r in rows if r["split"] == "test"], recs, a.engine_deadline_s)
    out["tables"] = tables(rows, not a.no_engine)
    out["test_by_season_stat"] = {f"{k[0]}|{k[1]}": dict(games=len({r['game'] for r in test if r['stat'] == k[1] and r['tip'][:4] == k[0]}), rungs=sum(1 for r in test if r['stat'] == k[1] and r['tip'][:4] == k[0]))
                                  for k in sorted({(r['tip'][:4], r['stat']) for r in test})}
    out["engine_rows_by_stat"] = {st: dict(rungs=sum(1 for r in test if r['stat'] == st and r.get('engine_rung') is not None), games=len({r['game'] for r in test if r['stat'] == st and r.get('engine_rung') is not None})) for st in STATS}
    json.dump(out, open(BR.safe_out(a.out), "w"), indent=1, default=float)
    print(json.dumps(dict(n=out["n"], chosen={k: (v["best"] and (v["best"]["family"], v["best"]["params"], round(v["best"]["logloss"], 4), "normal", v["normal_selection_logloss"] and round(v["normal_selection_logloss"], 4))) for k, v in audit.items()}), indent=1))
    for name, t in out["tables"].items():
        for k, v in t.items():
            print(f"\n[{name}] {k}", json.dumps({m: ([round(x, 4) for x in z] if isinstance(z, list) else (round(z, 4) if isinstance(z, float) else z)) for m, z in v.items() if "brier" not in m}))


if __name__ == "__main__":
    main()
