"""W180.3 step 2: where does the missing 3 go? Real games against the simulator, split at five minutes left (SPEC.md).
  PYTHONPATH=src python3 12_EXPLORATORY/nfl_sim_180/diag.py <pbp.pkl> <games.csv>"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402

from prediction_market_bot.nfl_engine import board_v3 as B3  # noqa: E402

KEYS = (3, 6, 7, 10, 14)


def sim_states(n: int, seed: int, **kw):
    """Regulation draws plus the offence's lead at five minutes left (first play inside 5:00 of the second half)."""
    P = B3.params()
    sides = (B3._Side(P, (0, 0, 0), B3.SideCross()), B3._Side(P, (0, 0, 0), B3.SideCross()))
    rng = np.random.default_rng(seed)
    hs, as_, lead = [], [], []
    done = 0
    while done < n:
        k = min(B3.CHUNK, n - done)
        st = np.full(k, 999)

        def probe(half, clock, score, poss, st=st, **_):
            if half != 1:
                return
            m = (st == 999) & (clock <= 300) & (clock > 0)
            d = np.where(poss == 0, score[0] - score[1], score[1] - score[0])
            st[m] = d[m]

        sc = B3._simulate_chunk(P, sides, k, rng, None, probe=probe, **kw)
        hs.append(sc[0]); as_.append(sc[1]); lead.append(st)
        done += k
    return np.concatenate(hs), np.concatenate(as_), np.concatenate(lead)


def real_states(p: pd.DataFrame) -> pd.DataFrame:
    x = p[(p.qtr == 4) & (p.game_seconds_remaining <= 300) & p.posteam.notna() & p.down.notna()]
    x = x.sort_values(["game_id", "play_id"]).groupby("game_id").first()
    q4 = p[p.qtr == 4].sort_values(["game_id", "play_id"]).groupby("game_id").tail(1).set_index("game_id")
    reg = q4.total_home_score - q4.total_away_score
    ot = p[p.qtr >= 5].groupby("game_id").size()
    return pd.DataFrame({"lead": x.score_differential, "reg": reg.reindex(x.index), "final": x.result, "ot": x.index.isin(ot.index)})


def bucket(d):
    return np.clip(d, -17, 17).astype(int)


def main(pbp: str, gpath: str) -> None:
    p, g = pd.read_pickle(pbp), C.games(gpath)
    h, a, lead = sim_states(C.DRAWS, C.SEED)
    hf, af = B3._overtime(h.copy(), a.copy(), C.SEED)
    w = C.draw_weights(hf, af, g)
    r = real_states(p)
    r = r[r.index.isin(g.game_id)]
    sm, sf = np.abs(h.astype(int) - a), np.abs(hf.astype(int) - af)
    print(f"games {len(r)}; OT share real {r.ot.mean():.4f} sim {w[h == a].sum():.4f}")
    print("margin  real_final sim_final  real_reg sim_reg")
    for k in KEYS + (0,):
        print(f"{k:5d}  {np.mean(r.final.abs() == k):.4f}   {w[sf == k].sum():.4f}    {np.mean(r.reg.abs() == k):.4f}  {w[sm == k].sum():.4f}")
    sb, rb = bucket(lead), bucket(r.lead.values)
    print("\nGap (real - sim) split at 5:00: ARRIVAL = different lead states; ENDING = same state, different finish")
    for k in KEYS:
        arr = end = 0.0
        for s in range(-17, 18):
            ms, mr = sb == s, rb == s
            ps, pr = w[ms].sum(), mr.mean()
            cs = (w[ms] * (sf[ms] == k)).sum() / ps if ps else 0.0
            cr = np.mean(r.final.abs().values[mr] == k) if mr.any() else 0.0
            arr += (pr - ps) * cs
            end += pr * (cr - cs)
        print(f"margin {k:2d}: arrival {arr:+.4f}  ending {end:+.4f}")
    print("\nby |lead| at 5:00:  share real/sim, then P(3 final) real/sim, P(6), P(10)")
    for lo, hi in [(0, 0), (1, 2), (3, 3), (4, 6), (7, 7), (8, 10), (11, 16), (17, 99)]:
        ms, mr = (np.abs(lead) >= lo) & (np.abs(lead) <= hi), (r.lead.abs().values >= lo) & (r.lead.abs().values <= hi)
        ps = w[ms].sum()
        out = [f"{lo:2d}-{hi:<2d} share {mr.mean():.3f}/{ps:.3f}"]
        for k in (3, 6, 10):
            out.append(f"P{k} {np.mean(r.final.abs().values[mr] == k):.3f}/{(w[ms] * (sf[ms] == k)).sum() / ps:.3f}")
        print("  ".join(out))
    ot = r[r.ot]
    print("\nreal OT margins:", ot.final.abs().value_counts(normalize=True).round(3).to_dict())


if __name__ == "__main__":
    main(*sys.argv[1:3])
