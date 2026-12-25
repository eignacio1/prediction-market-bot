"""W179.3 step 4: form and who is out in one fit, judged once. ``python3 join.py <store>`` writes JOIN.md (SPEC.md, step 4)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from common import SEASONS, HERE, WHO, ci, fmt, kalshi_margin, losses, market, ruler, safe_out
from form import base_frame, form_features, judge
from prediction_market_bot.nhl_engine import who_plays_nhl as W
from prediction_market_bot.quant.variance import mde_clustered

SKATER_CAP = 0.19 / 1.8     # goals: one skater is worth no more than the goalie's 95th-percentile move at W178.5's weight
FLOOR = 0.3


def absences(store, y, cap_skater=SKATER_CAP):
    """Per game, at weight 1: (goals shift home, goals shift away) from skaters who are out."""
    rows = {}
    for s in SEASONS:
        bx = pd.read_parquet(Path(store) / f"box_players_{s}.parquet", columns=["game_id", "is_home", "player_id", "group", "toi_s"])  # ledger-read-ok: one season's box, five columns
        bx = bx[(bx["group"] != "goalies") & (bx["toi_s"] > 0)]
        by = {k: dict(zip(d["player_id"].astype(int), d["toi_s"])) for k, d in bx.groupby(["game_id", "is_home"])}
        games = [(r.game_id, code, by[(r.game_id, h)]) for r in y[y.season == s].sort_values(["date", "game_id"]).itertuples()
                 for h, code in ((True, r.home), (False, r.away))]
        rows.update(W.walk(games, W.load_values(s, WHO / "values.csv.gz"), cap_skater)[0])
    h = [rows[(r.game_id, r.home)] for r in y.itertuples()]
    a = [rows[(r.game_id, r.away)] for r in y.itertuples()]
    xoh, xdh = np.array([r["x_off"] for r in h]), np.array([r["x_def"] for r in h])
    xoa, xda = np.array([r["x_off"] for r in a]), np.array([r["x_def"] for r in a])
    return -xoh + xda, -xoa + xdh


def rates(y, dm, dt):
    lh, la = y.lam_h.to_numpy(), y.lam_a.to_numpy()
    return (np.maximum(lh + (dm + dt) / 2, np.minimum(lh, FLOOR)), np.maximum(la + (dt - dm) / 2, np.minimum(la, FLOOR)))


def parts(am, at, beta_a, gamma_a):
    """The absences' share of the margin and total shifts, each side capped at W.CAP."""
    h = np.clip((beta_a * am + gamma_a * at) / 2, -W.CAP, W.CAP)
    a = np.clip((gamma_a * at - beta_a * am) / 2, -W.CAP, W.CAP)
    return h - a, h + a


def fit(y, res, res_t, forms, am, at, use_form=True, use_abs=True):
    """Leave one season out. Returns (margin shift, total shift, picks)."""
    dm, dt, picks = np.zeros(len(y)), np.zeros(len(y)), []
    for s in SEASONS:
        tr, te = (y.season != s).to_numpy(), (y.season == s).to_numpy()
        w = None
        if use_form:                                   # w as step 3 v2 chooses it: form alone, training seasons
            sse = {g: np.sum((res[tr] - X[tr, 0] * (X[tr, 0] @ res[tr]) / (X[tr, 0] @ X[tr, 0])) ** 2) for g, X in forms.items()}
            w = min(sse, key=sse.get)
        cols = ([forms[w][:, 0]] if use_form else []) + ([am] if use_abs else [])
        X = np.column_stack(cols)
        b = np.linalg.lstsq(X[tr], res[tr], rcond=None)[0]
        bf = b[0] if use_form else 0.0
        ba = b[-1] if use_abs else 0.0
        ga = float(at[tr] @ res_t[tr] / (at[tr] @ at[tr])) if use_abs else 0.0
        m, t = parts(am[te], at[te], ba, ga)
        dm[te] = m + (bf * forms[w][te, 0] if use_form else 0.0)
        dt[te] = t
        picks.append(dict(season=s, w=w, beta_form=float(bf), beta_absence=float(ba), gamma_absence=ga))
    return dm, dt, picks


def total_residual(y):
    """Actual minus expected final total at today's rates."""
    from common import price
    exp = np.array([float((np.arange(len(t)) * t).sum()) for t in
                    (price(r.lam_h, r.lam_a, r.k, r.p_ot, r.tie_odds)[1] for r in y.itertuples())])
    return (y.final_h + y.final_a).to_numpy() - exp


def main(store):
    y, res, luck = base_frame(store)
    forms = form_features(y, res, luck)
    res_t = total_residual(y)
    h, a = absences(store, y)
    am, at = h - a, h + a
    hu, au = absences(store, y, None)
    base_w, base_t = losses(y)[:2]
    k = market(y)
    k["km"] = kalshi_margin(k)
    where = pd.Series(np.arange(len(y)), index=y.game_id).loc[k.game_id].to_numpy()

    out = ["# W179.3 step 4: form and who is out in one price (SPEC.md)", "",
           f"Games {len(y)}. Changes are with the version minus today's engine (negative is better). Leave one season out; 95% by date.", ""]
    say = out.append
    say("| version | margin sq. error | seasons below 0 | total log loss | seasons below 0 | winner log loss | rule |")
    say("|---|---|---|---|---|---|---|")
    versions = [("JUDGED: form + absences, skater capped", True, True, am, at),
                ("listed: form alone", True, False, am, at),
                ("listed: absences alone, skater capped", False, True, am, at),
                ("listed: form + absences, skater uncapped", True, True, hu - au, hu + au)]
    gaps, per_season, picks_j, goals_like = [], [], None, []
    for name, uf, ua, m_, t_ in versions:
        dm, dt, picks = fit(y, res, res_t, forms, m_, t_, uf, ua)
        lh, la = rates(y, dm, dt)
        w, t = losses(y, lh, la)[:2]
        d = (res - dm) ** 2 - res ** 2
        pm, permm, okm = judge(y, d)
        pt, pert, okt = judge(y, t - base_t)
        pw = ci(y.date, w - base_w)
        rule = ("PASS" if okm and okt else "FAIL") if name.startswith("JUDGED") else "n/a"
        say(f"| {name} | {fmt(pm, 4)} | {sum(c[0] < 0 for _, c in permm)}/4 | {fmt(pt)} | {sum(c[0] < 0 for _, c in pert)}/4 | {fmt(pw)} | {rule} |")
        # goals likelihood: Poisson negative log-likelihood of regulation goals, both sides
        nll = lambda x, z: x - y.reg_h.to_numpy() * np.log(x) + z - y.reg_a.to_numpy() * np.log(z)  # noqa: E731
        goals_like.append((name, ci(y.date, nll(lh, la) - nll(y.lam_h.to_numpy(), y.lam_a.to_numpy()))))
        gaps.append((name, ruler(k, k.mar.to_numpy(), dm[where])))
        if name.startswith("JUDGED"):
            picks_j = picks
            per_season = [(s, c, cc, ci(y.date[y.season == s], (w - base_w)[(y.season == s).to_numpy()])) for (s, c), (_, cc) in zip(permm, pert)]
            say_mde = (mde_clustered(float(np.std(d)), len(y), 1, 0.0), mde_clustered(float(np.std(t - base_t)), len(y), 1, 0.0),
                       mde_clustered(float(np.std(w - base_w)), len(y), 1, 0.0))
            np.savez(safe_out(HERE / "joined_shift.npz"), game_id=y.game_id.to_numpy(), dm=dm, dt=dt)
    say("")
    say(f"Smallest gain these games could show (80% power, one-sided 5%): margin sq. error {say_mde[0]:.4f}, total log loss {say_mde[1]:.5f}, winner log loss {say_mde[2]:.5f}.")
    say("\n## Judged version by season")
    say("| season | margin sq. error | total log loss | winner log loss | w | form weight | absence weight, margin | absence weight, total |")
    say("|---|---|---|---|---|---|---|---|")
    for (s, c, cc, cw), p in zip(per_season, picks_j):
        say(f"| {s} | {fmt(c, 4)} | {fmt(cc)} | {fmt(cw)} | {p['w']:g} | {p['beta_form']:+.2f} | {p['beta_absence']:+.2f} | {p['gamma_absence']:+.2f} |")
    say("\n## Goals likelihood (regulation goals, both sides; change per game)")
    for name, c in goals_like:
        say(f"- {name}: {fmt(c)}")
    say("\n## The second ruler: distance to Kalshi, 2025-26, goals of margin")
    say("| version | games | rms gap before | after | slope of gap on the margin shift | t (by date) |")
    say("|---|---|---|---|---|---|")
    for name, r in gaps:
        say(f"| {name} | {r['games']} | {r['rms_before']:.4f} | {r['rms_after']:.4f} | {r['slope']:+.2f} | {r['t']:+.1f} |")
    safe_out(HERE / "JOIN.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main(sys.argv[1])
