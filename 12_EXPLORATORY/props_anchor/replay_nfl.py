"""W164.2 replay (REPORT ONLY): does ``anchor(..., player_rungs=True)`` reproduce W163.2's ``engine_rung`` column?

W163.2's engine_rung = the engine's player draws with the mass above / below the ladder's MAIN rung rescaled to (mid, 1 - mid) (``ppl.engine_rung_p``).
Here the same draws and the same main rung go through the new core: ONE quoted rung (bid = ask = the clipped mid, so the band is a point) -> the
anchor's weights -> ``price.price_leg`` at every other rung. The two must agree to 1e-6. Then, for the cost of the tilt: (b) the same with the
rung's REAL bid / ask band, and (c) every ladder of the game in ONE joint solve (the production shape), reporting status, ESS and fallbacks.

    python3 replay_nfl.py --w163 <dir of #819's 12_EXPLORATORY/nfl_props_shape, with out/ or --records DIR of its nfl_*of*.jsonl> [--n 10000]

Needs a checkout of PR #819's branch (it is not merged): its ``ppl.py`` / ``engine.py`` / ``score.py`` are imported, never copied or edited.
The anchor under test is THIS tree's (imported first, so #819's own sys.path insert cannot swap it). Population = the W163.2 held-out set (2025 weeks
15-17), games before the 2026-11-06T01:03Z floor only; no outcome is read here (settlement ``y`` is never touched).
"""
import argparse, dataclasses, glob, json, os, sys, time
from collections import Counter, defaultdict
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.abspath(os.path.join(HERE, "..", "..", "src"))
sys.path.insert(0, SRC)
sys.path.insert(0, os.path.join(HERE, ".."))
from _fence import safe_out  # noqa: E402
from prediction_market_bot.board_draws import anchor as A, legs as L, price as P, quotes as Q  # noqa: E402

assert A.__file__.startswith(SRC) and "player_rungs" in A.anchor.__code__.co_varnames, "the anchor under test must be this tree's"
STATS = {"KXNFLPASSYDS": "PASSYDS", "KXNFLRECYDS": "RECYDS", "KXNFLRSHYDS": "RSHYDS", "KXNFLREC": "REC"}
CLIP = 0.005


def q_ess(a):
    a = np.asarray(a, float)
    return {} if not len(a) else {f"p{k}": round(float(np.percentile(a, k)), 4) for k in (0, 5, 25, 50, 75, 95, 100)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--w163", required=True, help="#819's 12_EXPLORATORY/nfl_props_shape directory")
    ap.add_argument("--records", default=None, help="dir with its nfl_*of*.jsonl (default <w163>/out)")
    ap.add_argument("--n", type=int, default=10000)
    ap.add_argument("--out", default=os.path.join(HERE, "result_w164_2_replay.json"))
    a = ap.parse_args()
    sys.path.insert(1, os.path.abspath(a.w163))
    import ppl, base_run as BR, score as SC, engine as EN  # noqa: E402  (#819's, unedited)
    wk = SC.weeks()
    recs = {}
    for p in glob.glob(os.path.join(a.records or os.path.join(a.w163, "out"), "nfl_*of*.jsonl")):
        for line in open(p):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            recs[r["suffix"]] = r
    eng = EN.Engine(n=a.n)
    t0 = time.time()
    per = defaultdict(list)                         # stat -> abs diffs (point band vs engine_rung)
    per_band = defaultdict(list)                    # stat -> abs diffs (real band vs engine_rung)
    ess_pt, ess_band, joint = [], [], []
    cnt, none_ref = Counter(), Counter()
    worst = None
    for gi, (suf, rec) in enumerate(sorted(recs.items())):
        season, week = wk.get(suf, (None, None))
        if not (season == 2025 and week > SC.SEL_WEEK_MAX):          # the held-out set W163.2 scored
            continue
        g, info = eng.draws(rec, season, week)
        if g is None:
            cnt[f"game:{info}"] += 1
            continue
        cnt["games"] += 1
        pl = {}
        for (side, code), pid in info["pid_of"].items():
            for st in STATS.values():
                x = g.players.get((side, pid, st))
                if x is not None:
                    pl[(side, code, st)] = x
        g2 = dataclasses.replace(g, players=pl)
        dec = rec["decision"]
        game_quotes, game_rungs = [], []
        for series, stat in STATS.items():
            f = rec["families"].get(series)
            if not f or not f["markets"]:
                continue
            for (side, code, st), rungs in BR.ladders_of(rec, series).items():
                if len(rungs) < 2 or (side, code, st) not in pl:
                    continue
                main = ppl.pick_main(rungs)
                x = np.asarray(pl[(side, code, st)])
                pc = min(max(main["mid"], CLIP), 1 - CLIP)
                pt = Q.Quote(main["ticker"], pc, pc, dec, None, "replay")
                rl = Q.Quote(main["ticker"], main["bid"], main["ask"], dec, None, "replay")
                game_quotes.append(rl)
                for tag, q, store, ess_store in (("point", pt, per, ess_pt), ("band", rl, per_band, ess_band)):
                    ar = A.anchor(g2, [q], decision_ts=dec, ess_floor=1.0, max_age_s=5400, player_rungs=True)
                    cnt[f"{tag}:{ar.status}"] += 1
                    if ar.status == "ok":
                        ess_store.append(ar.ess / g2.n)
                    for r in rungs:
                        if r is main:
                            continue
                        ref = ppl.engine_rung_p(x, main["line"], main["mid"], r["line"])
                        if ref is None:
                            none_ref[(stat, tag)] += 1
                            continue
                        if ar.status != "ok":
                            cnt[f"{tag}:ref_exists_but_status_{ar.status}"] += 1
                            continue
                        pr = P.price_leg(g2, L.parse_ticker(r["ticker"]), ar.w)["p"]
                        d = abs(pr - ref)
                        store[stat].append(d)
                        if tag == "point" and (worst is None or d > worst[0]):
                            worst = (d, r["ticker"], main["ticker"], pr, ref)
        if game_quotes:                                              # production shape: every ladder of the game, real bands, one weight vector
            ar = A.anchor(g2, game_quotes, decision_ts=dec, ess_floor=A.default_ess_floor(g2.n), max_age_s=5400, player_rungs=True)
            skips = sum(1 for k in ar.residuals if k.startswith("skip_player:"))
            ar0 = A.anchor(g2, game_quotes, decision_ts=dec, ess_floor=1.0, max_age_s=5400, player_rungs=True)
            joint.append(dict(game=suf, ladders=len(game_quotes), status=ar.status, ess_share=round(ar.ess / g2.n, 4), attempt_ess_share=round(
                (ar.residuals.get("info:attempt_ess", ar0.ess)) / g2.n, 4), anchored_tickers=len(ar.anchored_on), skipped=skips,
                max_resid=max([abs(v) for k, v in ar.residuals.items() if not k.split(":")[0] in ("info", "proj", "try", "skip_player")] or [0.0])))
        print(f"game {gi} {suf} {time.time()-t0:.0f}s", flush=True)
    summ = lambda d: {s: dict(n=len(v), max=float(np.max(v)), mean=float(np.mean(v)), n_over_1e6=int(np.sum(np.array(v) > 1e-6))) for s, v in sorted(d.items())}
    out = dict(n_draws=a.n, counts=dict(cnt), ref_none={f"{k[0]}|{k[1]}": v for k, v in none_ref.items()},
               point_band_vs_engine_rung=summ(per), real_band_vs_engine_rung=summ(per_band),
               worst_point=worst, ess_share_single_point=q_ess(ess_pt), ess_share_single_real_band=q_ess(ess_band),
               joint_games=joint, joint_status=dict(Counter(j["status"] for j in joint)),
               joint_ess_share=q_ess([j["ess_share"] for j in joint if j["status"] == "ok"]),
               joint_attempt_ess_share=q_ess([j["attempt_ess_share"] for j in joint]),
               seconds=round(time.time() - t0, 1))
    json.dump(out, open(safe_out(a.out), "w"), indent=1, default=float)
    print(json.dumps({k: v for k, v in out.items() if k != "joint_games"}, indent=1, default=float))


if __name__ == "__main__":
    main()
