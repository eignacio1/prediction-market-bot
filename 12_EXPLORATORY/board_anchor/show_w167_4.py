"""W167.4: print one row per sport x family from a result file: ``python3 show_w167_4.py result.json [...]``."""
import json, sys
for p in sys.argv[1:]:
    d = json.load(open(p))
    print(p, "games", d["n_games"], "skipped", d["games_skipped"], d["skip_reasons"], "anchor", d["anchor_status"])
    for k, t in sorted(d["tables"].items()):
        if k.startswith("all/"):
            continue
        f = lambda n: "%+.4f [%+.4f,%+.4f]" % tuple(t[n]) if n in t else "-"
        print(f"{k:16} g={t['games']:4} n={t['legs']:6} ll e={t['logloss_anchored']:.4f} g={t.get('logloss_anchored_standin', float('nan')):.4f} m={t['logloss_mid']:.4f} | e-g {f('logloss_diff_anchored_minus_anchored_standin')} e-m {f('logloss_diff_anchored_minus_mid')} g-m {f('logloss_diff_anchored_standin_minus_mid')}")
        print(f"{'':16} brier e={t['brier_anchored']:.4f} g={t.get('brier_anchored_standin', float('nan')):.4f} m={t['brier_mid']:.4f} | e-g {f('brier_diff_anchored_minus_anchored_standin')} e-m {f('brier_diff_anchored_minus_mid')}")
