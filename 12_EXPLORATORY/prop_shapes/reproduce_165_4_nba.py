"""W166.1 reproduction: does ``board_draws.prop_shapes.price_prop_ladder`` give W165.4's NBA columns from W165.4's cached ladders?
Rebounds (routed to engine_rung) against 165.4's ``engine_rung``; points / assists / threes (generic rows) against 165.4's ``better``.

W165.4 scored ``engine_rung`` as: the game's draws weighted by the game-lines anchor (ML / main spread / main total at tip - 1 h), then the player's main rung
tilted to its mid (``ppl.engine_rung_p(x, main_line, main_mid, line, w)``). The selector gets the same two inputs: the draws and ``base_w`` = that anchor's
weights. Compared rung by rung on the scoring half (the later 46 games), every stat, with rebounds (the one NBA row routed to engine_rung) the headline.

    python3 reproduce_165_4_nba.py --cache <dir with nba_*of*.jsonl and inputs.pkl> [--games N] [--out result_w166_1_nba_reproduce.json]

165.4's cache is not checked in (its .gitignore): ~8 MB under that worktree's ``out/``. 165.4's own modules (``ppl``, ``score``, ``engine``, ``base_run``) are imported
from ``../nba_props_shape``, never copied.
"""
import argparse, glob, json, os, sys, time
from collections import Counter
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.abspath(os.path.join(HERE, "..", "..", "src"))
W165 = os.path.abspath(os.path.join(HERE, "..", "nba_props_shape"))
sys.path.insert(0, SRC)
sys.path.insert(1, W165)
sys.path.insert(2, os.path.join(HERE, ".."))
from _fence import safe_out  # noqa: E402
from prediction_market_bot.board_draws import prop_shapes as PS, quotes as Q  # noqa: E402
assert PS.__file__.startswith(SRC), "the selector under test must be this tree's"
import ppl, base_run as BR, score as SC, shape as SH  # noqa: E402  (165.4's, unedited)

SERIES = {"points": "KXNBAPTS", "rebounds": "KXNBAREB", "assists": "KXNBAAST", "threes": "KXNBA3PT"}


def load_records(cache):
    recs = {}
    for p in glob.glob(os.path.join(cache, "nba_*of*.jsonl")):
        for line in open(p):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            recs[r["suffix"]] = r
    return recs


def compare(cache, stats=("rebounds",), games=None):
    """Per-rung: (selector p, 165.4's engine_rung p, y, game, stat) on the scoring half's rungs that 165.4 priced (player in the draws, level tiltable)."""
    import engine as EN
    recs = load_records(cache)
    rows, cut = SC.build_rows(recs)[0], SC.build_rows(recs)[2]
    test_games = sorted({r["game"] for r in rows if r["split"] == "test"})[: games]
    eng = EN.Engine(os.path.join(cache, "inputs.pkl"))
    chosen = {k: v["best"] for k, v in json.load(open(os.path.join(W165, "result_w165_4_nba.json")))["chosen"].items()}   # 165.4's selection-half picks
    out, cnt = [], Counter()
    for suf in test_games:
        rec = recs[suf]
        g, w, st = eng.columns(suf, BR._quotes(rec["main"]), rec["decision"])["engine"]
        cnt[f"engine:{st}"] += 1
        if g is None or w is None:
            continue
        for stat in stats:
            f = rec["families"].get(SERIES[stat])
            if not f or not f["markets"]:
                continue
            for (side, player, st_), rungs in BR.ladders_of(rec, SERIES[stat]).items():
                if len(rungs) < 2:
                    continue
                x = g.players.get((side, player, stat))
                if x is None:
                    cnt["player_not_in_draws"] += 1
                    continue
                main = ppl.pick_main(rungs)
                qs = [Q.Quote(r["ticker"], r["bid"], r["ask"], rec["decision"], None, "w165_4_cache") for r in rungs]
                res = PS.price_prop_ladder(g, "nba", stat, [r["ticker"] for r in rungs if r is not main], qs, decision_ts=rec["decision"], base_w=w)
                for r in rungs:
                    if r is main:
                        continue
                    if PS.route_for("nba", stat)["shape"] == "engine_rung":          # the column 165.4 scored for this route: engine_rung ...
                        ref = ppl.engine_rung_p(np.asarray(x), main["line"], main["mid"], r["line"], w)
                    else:                                                           # ... or its ``better`` (the selection half's generic family at the main rung)
                        ref = SH.price(chosen[stat]["family"], chosen[stat]["params"], main["line"], main["mid"], r["line"])
                    if ref is None:
                        cnt["ref_none"] += 1
                        continue
                    cnt[f"{stat}:{res['shape']}:{res['status']}"] += 1
                    out.append(dict(game=suf, stat=stat, ticker=r["ticker"], p=res["prices"][r["ticker"]], ref=ref, y=r["y"], shape=res["shape"], status=res["status"],
                                    route=res["route_shape"]))
    return out, dict(cnt), cut


def summarize(rows):
    pr = [r for r in rows if r["p"] is not None]
    d = np.array([abs(r["p"] - r["ref"]) for r in pr])
    return dict(rows=len(rows), priced=len(pr), games=len({r["game"] for r in rows}), max_abs_diff=float(d.max()) if len(d) else None,
                mean_abs_diff=float(d.mean()) if len(d) else None, n_over_1e_5=int((d > 1e-5).sum()),
                logloss_selector=float(np.mean([ppl.ll(r["p"], r["y"]) for r in pr])) if pr else None,
                logloss_165_4=float(np.mean([ppl.ll(r["ref"], r["y"]) for r in pr])) if pr else None,
                shapes=dict(Counter(r["shape"] for r in rows)), statuses=dict(Counter(r["status"] for r in rows)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True)
    ap.add_argument("--games", type=int, default=None, help="first N scoring games only (smoke)")
    ap.add_argument("--out", default=os.path.join(HERE, "result_w166_1_nba_reproduce.json"))
    a = ap.parse_args()
    t0 = time.time()
    rows, cnt, cut = compare(a.cache, tuple(SERIES), a.games)
    out = dict(table_digest=PS.table_digest(), cut_tip=cut, counts=cnt, seconds=round(time.time() - t0, 1))
    out["rebounds_engine_rung"] = summarize([r for r in rows if r["stat"] == "rebounds"])
    ref = json.load(open(os.path.join(W165, "result_w165_4_nba.json")))["tables"]["rebounds"]["engine_set"]
    out["rebounds_engine_rung"]["json_165_4"] = dict(rows=ref["rows"], games=ref["games"], logloss_engine_rung=ref["logloss_engine_rung"])
    out["by_stat_selector_vs_165_4_route_column"] = {s: summarize([r for r in rows if r["stat"] == s]) for s in SERIES}
    json.dump(out, open(safe_out(a.out), "w"), indent=1, default=float)
    print(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
