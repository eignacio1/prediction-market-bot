"""W141.2 (B-152): build the LEAF-MAP-V2-FWD shadow challenger map. usage: build.py <scratch_dir> [--out DIR]
(scratch_dir = the W110.5 corpus layout run.py reads: settled/, nhl/, nhl_settled/). See PREREG.md.
Keys = router v2's 900 leaves. Arm = router v2's arm (never chosen from fit). Seen leaves keep results.json's fit / fit_rows /
fit_games / thin / test exactly as v1 exports them (held_out() carries test_n_games). Thin leaves additionally get per-arm FIT means
from the scratch corpus (fit window only), so a cell's stump root can decide; those means are tagged ``fit_src``.
Written to DIR/leaf_map_challenger_w141.json (default 12_EXPLORATORY/leaf_map_v2/, fenced); copy to decision_trees/leaf_maps/."""
import glob, json, os, sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
EXPL = os.path.dirname(HERE)
sys.path.insert(0, EXPL)
sys.path.insert(0, os.path.join(os.path.dirname(EXPL), "src"))
from _fence import safe_out
from prediction_market_bot.quant import retro_route as rr

ROOT = os.path.dirname(EXPL)
V2 = os.path.join(ROOT, "src/prediction_market_bot/decision_trees/leaf_maps/leaf_map_v2.json")
RESULTS = os.path.join(EXPL, "retro_route/results.json")


def jl(p):
    with open(p) as fh:
        for l in fh:
            if l.strip():
                yield json.loads(l)


def load_rows(S):
    rows = []
    for p in sorted(glob.glob(f"{S}/settled/*.jsonl")):
        rows += list(jl(p))
    for p in sorted(glob.glob(f"{S}/nhl/NHL_*.jsonl")):
        out = {}
        for q in glob.glob(f"{S}/nhl_settled/{os.path.basename(p)}"):
            for r in jl(q):
                out[(r["market_ticker"], r["run_id"])] = r.get("outcome")
        for r in jl(p):
            y = out.get((r["market_ticker"], r["run_id"]))
            if y is not None:
                r["y"] = float(y)
                rows.append(r)
    rows = rr.dedupe(rows)
    rr.add_moves(rows)
    return rows


def thin_fit(rows):
    """leaf key string -> {arm: [mean, n]} over FIT-window rows, every arm with >= 1 row. Fit fields only."""
    fit_g, _ = rr.split_games(rows)
    acc = defaultdict(lambda: defaultdict(list))
    for r in rows:
        if rr.game_id(r) not in fit_g:
            continue
        k = "|".join(str(x) for x in rr.leaf_key(r))
        for a, v in rr.arm_nets(r).items():
            if v is not None:
                acc[k][a].append(v)
    return {k: {a: [round(sum(v) / len(v), 5), len(v)] for a, v in arms.items()} for k, arms in acc.items()}


def held_out(l):  # same rule as retro_route/export_leaf_map.held_out
    t = {k2: l[k2] for k2 in ("test_mean", "test_lo", "test_hi", "test_n_games") if k2 in l}
    if not t and l.get("test_games", 0) > 0:
        t = {"test_n_games": l["test_games"]}
    return t or None


def build(results, v2, tfit):
    seen = {"|".join(str(x) for x in l["leaf"]): l for l in results["leaves"]}
    leaves = {}
    for k, v in v2["leaves"].items():
        l = seen.get(k)
        if l is None:
            leaves[k] = {"arm": v["arm"], "thin": True, "fit_rows": 0, "fit_games": 0, "fit": {}, "test": None, "bh": False}
            continue
        rec = {"arm": v["arm"], "thin": l["thin"], "fit_rows": l["fit_rows"], "fit_games": l["fit_games"],
               "fit": {a: [round(m, 5), n] for a, (m, n) in l["fit"].items()}, "test": held_out(l), "bh": False}
        if l["thin"] and k in tfit:
            rec["fit"] = tfit[k]
            rec["fit_src"] = "w141_scratch_corpus_thin_leaf_fit"
        leaves[k] = rec
    missing = sorted(set(seen) - set(v2["leaves"]))
    assert not missing, f"v1 leaves absent from router v2 keys: {missing[:3]}"
    return {"version": "challenger_w141", "source": "12_EXPLORATORY/leaf_map_v2/build.py (W141.2); keys + arms from leaf_maps/leaf_map_v2.json, "
            "fit/test from 12_EXPLORATORY/retro_route/results.json, thin-leaf fit from the scratch corpus",
            "key": "sport|market_type|band|favprice_bin|move_bin", "fit_games": results["fit_games"], "test_games": results["test_games"],
            "note": "shadow challenger: arm is router v2's (never chosen from fit); fit/test carried for D6 and stump_root; routes nothing",
            "leaves": leaves}


if __name__ == "__main__":
    args = sys.argv[1:]
    out_dir = HERE
    if "--out" in args:
        i = args.index("--out"); out_dir = args[i + 1]; del args[i:i + 2]
    with open(RESULTS) as fh:
        res = json.load(fh)["route"]
    with open(V2) as fh:
        v2 = json.load(fh)
    doc = build(res, v2, thin_fit(load_rows(args[0])))
    out = safe_out(os.path.join(out_dir, "leaf_map_challenger_w141.json"))
    with open(out, "w") as fh:
        json.dump(doc, fh, indent=0, sort_keys=True)
    arms = sorted({r["arm"] for r in doc["leaves"].values()})
    print(len(doc["leaves"]), "leaves, arms", arms, "->", out)
