"""W111.3 Part A: export the W110.5 per-leaf arm map to 12_EXPLORATORY/retro_route/leaf_map.json (copied verbatim into decision_trees/ for the router).
usage: export_leaf_map.py [results.json] [--out DIR]. With --out (W140.3) the map is written to DIR/leaf_map.json (DIR inside
12_EXPLORATORY/, fenced) and retro_route/leaf_map.json is NOT touched; without it the frozen-path default below applies, which
tests/test_leaf_map_router.py checks against the frozen copy, so never use the default to explore. Fit-window fields only decide the arm; held-out fields are carried for the
log (status), never used to choose. Pure file transform, no network."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _fence import safe_out

HERE = os.path.dirname(os.path.abspath(__file__))


def parse_args(argv):
    """-> (results path, out file). Pure, so a test can check the default never moves."""
    argv = list(argv)
    out_dir = None
    if "--out" in argv:
        i = argv.index("--out")
        out_dir = argv[i + 1]
        del argv[i:i + 2]
    src = argv[0] if argv else f"{HERE}/results.json"
    return src, (os.path.join(out_dir, "leaf_map.json") if out_dir else f"{HERE}/leaf_map.json")


SRC, OUT = parse_args(sys.argv[1:] if sys.argv[0].endswith("export_leaf_map.py") else [])  # fenced; copy to src/prediction_market_bot/decision_trees/leaf_map.json (a test asserts they match)


def held_out(l):
    """Held-out status for a leaf. Scored leaves carry their test_* fields exactly as before. W139.2 (GG-2022): a leaf with
    held-out games but no scored fields (NO_BET / thin / unscored arm) used to export test=None, dropping the game count
    results.json has; it now carries {"test_n_games": test_games}. Never read by the arm choice (fit fields only)."""
    t = {k2: l[k2] for k2 in ("test_mean", "test_lo", "test_hi", "test_n_games") if k2 in l}
    if not t and l.get("test_games", 0) > 0:
        t = {"test_n_games": l["test_games"]}
    return t or None


def build(d):
    leaves = {}
    for l in d["leaves"]:
        k = "|".join(str(x) for x in l["leaf"])
        leaves[k] = {"arm": l["arm"], "thin": l["thin"], "fit_rows": l["fit_rows"], "fit_games": l["fit_games"],
                     "fit": {a: [round(m, 5), n] for a, (m, n) in l["fit"].items()},
                     "test": held_out(l), "bh": l["bh"]}
    return {"source": "12_EXPLORATORY/retro_route/results.json (W110.5)", "key": "sport|market_type|band|favprice_bin|move_bin",
            "fit_games": d["fit_games"], "test_games": d["test_games"],
            "note": "arm chosen on the fit window only; test fields are the held-out status carried for the log",
            "leaves": leaves}


if __name__ == "__main__":
    doc = build(json.load(open(SRC))["route"])
    json.dump(doc, open(safe_out(os.path.normpath(OUT)), "w"), indent=0, sort_keys=True)
    print(len(doc["leaves"]), "leaves ->", os.path.normpath(OUT))
