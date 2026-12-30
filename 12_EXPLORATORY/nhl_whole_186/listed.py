"""W186.2: the variants SPEC lists and never judges, and two checks made after the score (marked so). ``python3 listed.py <store>`` writes LISTED.md."""
import sys

import numpy as np
import pandas as pd

import study as S
import chance as C
from common import SEASONS, ci, fmt
from form import base_frame, form_features
from join import absences, fit, rates, total_residual
from prediction_market_bot.nhl_engine import who_plays_nhl as W

FINE = ((2, 4, "two-four"), (5, 9, "five-nine"), (10, 99, "ten-plus"))


def relabel(w):
    """Split ``two`` by games missed in a row."""
    out = {}
    for s, (rows, _, gg) in w.items():
        run, new, men = {}, {}, []
        for (gid, team), r in rows.items():          # rows are in play order
            lst = []
            for p, st, o, d, on in r["men"]:
                k = run.get((team, p), 2)
                lab = st
                if st == "two":
                    lab = next(n for lo, hi, n in FINE if lo <= max(k, 2) <= hi)
                lst.append((p, lab, o, d, on))
                run[(team, p)] = 0 if on else (1 if st == "played" else max(k, 1) + 1 if st != "new" else k)
                men.append((gid, team, p, lab, o + d, on))
            new[(gid, team)] = dict(men=lst, base=r["base"])
        out[s] = (new, pd.DataFrame(men, columns=["game_id", "team", "player", "state", "value", "dressed"]), gg)
    return out


def main(store):
    w = S.walks(store)
    y, res, luck = base_frame(store)
    forms, res_t = form_features(y, res, luck), total_residual(y)

    def run(shift_of, use_abs=True):
        dm, dt = np.zeros(len(y)), np.zeros(len(y))
        for s in SEASONS:
            te = (y.season == s).to_numpy()
            h, a = shift_of(s)
            m, t, _ = fit(y, res, res_t, forms, h - a, h + a, True, use_abs)
            dm[te], dt[te] = m[te], t[te]
        lo = S.families(y, *rates(y, dm, dt))
        return sum(lo.values())

    others = lambda s: [t for t in SEASONS if t != s]
    zero = (np.zeros(len(y)), np.zeros(len(y)))
    unknown = run(lambda s: zero, False)
    fine = relabel(w)
    clean = absences(store, y)

    def without_new(s, ceiling=False):
        """After the score: men not yet dressed this season are left out of the expectation AND of the base."""
        p = S.chances(w, others(s))
        trimmed = {}
        for t in SEASONS:
            rows, last_base = w[t][0], {}
            new_rows = {}
            for (gid, team), r in rows.items():
                st = last_base.setdefault(team, W.TeamState())
                men = [m for m in r["men"] if m[1] != "new"]
                new_rows[(gid, team)] = dict(men=men, base=st.base())
                st.fold({}, {}, team, (sum(m[2] for m in men if not m[4]), sum(m[3] for m in men if not m[4])))
            trimmed[t] = (new_rows,)
        return S.shifts(y, trimmed, p, ceiling)

    arms = {
        "last-game chance (judged)": lambda s: S.shifts(y, w, S.chances(w, others(s))),
        "ceiling (judged bar)": lambda s: S.shifts(y, w, S.chances(w, others(s)), True),
        "listed: finer miss buckets": lambda s: S.shifts(y, fine, S.chances(fine, others(s))),
        "listed: who really played, W179.3 set": lambda s: clean,
        "after the score: chance, no not-yet-dressed men": without_new,
        "after the score: ceiling, no not-yet-dressed men": lambda s: without_new(s, True),
    }
    out = ["# W186.2: listed variants and after-the-score checks (none judged)", "",
           "All families summed, change in log loss against unknown (negative is better), 95% by date.", "", "| arm | change |", "|---|---|"]
    for name, f in arms.items():
        out.append(f"| {name} | {fmt(ci(y.date, run(f) - unknown))} |")
    cut = float(pd.concat([fine[s][1] for s in S.FIT3]).value.median())
    lines, ok = S.calibration(fine[S.JUDGE][1].assign(pos="x"), S.chances(fine, S.FIT3), cut)
    out += ["", f"## Finer buckets, 2025-26 calibration: {'inside' if ok else 'a group of 200+ misses'}", ""] + [l for l in lines if "x |" not in l[:14]]
    # is x centred? mean expected-minus-base and actual-minus-base by team game number
    out += ["", "## Is the number centred? mean (value missing minus the team's usual), goals, offence + defence", "",
            "| team games played | chance | who really played |", "|---|---|---|"]
    p = S.chances(w, SEASONS)
    rec = []
    for s in SEASONS:
        n = {}
        for (gid, team), r in w[s][0].items():
            n[team] = n.get(team, -1) + 1
            if r["base"] is None:
                continue
            b = sum(r["base"])
            rec.append((n[team], sum((1 - p[m[1]]) * (m[2] + m[3]) for m in r["men"]) - b, sum((m[2] + m[3]) * (not m[4]) for m in r["men"]) - b))
    d = pd.DataFrame(rec, columns=["n", "c", "t"])
    for lo, hi in ((1, 10), (10, 40), (40, 60), (60, 90)):
        q = d[(d.n >= lo) & (d.n < hi)]
        out.append(f"| {lo}-{hi - 1} | {q.c.mean():+.4f} | {q.t.mean():+.4f} |")
    S.safe_out(S.HERE / "LISTED.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main(sys.argv[1])
