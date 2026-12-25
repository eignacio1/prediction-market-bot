"""W179.3 step 2: why the gain over a flat guess fell. ``python3 slide.py <store>`` writes SLIDE.md (SPEC.md, step 2)."""
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from common import BOOT, SEASONS, SEED, HERE, ci, fmt, losses, market, safe_out, yardstick
from yardstick import frame
from prediction_market_bot.nhl_engine import frozen as F, goals, model

GRID = (0.5, 1.0, 2.0, 4.0, 8.0)
FOLDS = 10
GROUPS = {"xG matchup": ["lx"], "goalie": ["gs_own", "gs_opp"], "rest": ["b2b_own", "b2b_opp"]}


def extras(tr, lh, la):
    """k, overtime home share and tie odds from training rows, as ``model.fit`` does them."""
    rh, ra = tr.reg_h.to_numpy(), tr.reg_a.to_numpy()
    hw = (tr.final_h > tr.final_a).to_numpy() if "final_h" in tr else (tr.home_score > tr.away_score).to_numpy()
    k = goals.fit_dispersion(rh, ra, lh, la)
    tie = rh == ra
    t0, t1 = float(goals.poisson_tie_prob(lh, la).mean()), float(tie.mean())
    return k, float(hw[tie].mean()), (t1 / (1 - t1)) / (t0 / (1 - t0))


def fit_feats(tr, te, feats):
    """The engine's GLM on a subset of its features: fit on ``tr``, rates and extras for ``te``."""
    x = model.side_rows(tr)
    y = np.concatenate([tr.reg_h, tr.reg_a]).astype(float)
    coef = model.poisson_irls(x[feats].to_numpy(), y, 1e-3)

    def rates(fr):
        z = model.side_rows(fr)
        lam = np.exp(np.column_stack([np.ones(len(z)), z[feats].to_numpy()]) @ coef)
        return lam[:len(fr)], lam[len(fr):]
    return rates(te), extras(tr, *rates(tr))


def team_fit(tr, teams, strength):
    """log goals = mu + home*h + attack[team] - defence[opponent], ridge on attack and defence."""
    ix = {t: i for i, t in enumerate(teams)}
    n, m = len(tr), len(teams)
    h = tr.home.map(ix).to_numpy()
    a = tr.away.map(ix).to_numpy()
    X = np.zeros((2 * n, 2 + 2 * m))
    X[:, 0] = 1.0
    X[:n, 1] = 1.0
    r = np.arange(n)
    X[r, 2 + h] = 1.0
    X[r, 2 + m + a] = -1.0
    X[n + r, 2 + a] = 1.0
    X[n + r, 2 + m + h] = -1.0
    y = np.concatenate([tr.reg_h, tr.reg_a]).astype(float)
    pen = np.diag([0.0, 0.0] + [strength] * (2 * m))
    b = np.zeros(X.shape[1])
    b[0] = np.log(y.mean())
    for _ in range(50):
        mu = np.exp(X @ b)
        step = np.linalg.solve(X.T @ (X * mu[:, None]) + pen + 1e-9 * np.eye(len(b)), X.T @ (y - mu) - pen @ b)
        b += step
        if np.abs(step).max() < 1e-8:
            break

    def rates(fr):
        fh, fa = fr.home.map(ix).to_numpy(), fr.away.map(ix).to_numpy()
        return (np.exp(b[0] + b[1] + b[2 + fh] - b[2 + m + fa]), np.exp(b[0] + b[2 + fa] - b[2 + m + fh]))
    return rates


def ceiling(se, strength, folded=True):
    teams = sorted(set(se.home) | set(se.away))
    dates = sorted(se.date.unique())
    fold = se.date.map({d: i % FOLDS for i, d in enumerate(dates)}).to_numpy()
    out = np.empty(len(se))
    for f in range(FOLDS if folded else 1):
        tr = se[fold != f] if folded else se
        te = se[fold == f] if folded else se
        rates = team_fit(tr, teams, strength)
        k, p_ot, tie = extras(tr, *rates(tr))
        out[fold == f if folded else slice(None)] = losses(te, *rates(te), k=k, p_ot=p_ot, tie=tie)[0]
    return out


def flat(hw):
    p = hw.mean()
    return -(p * np.log(p) + (1 - p) * np.log(1 - p))


def decomposition(y, cols):
    """S, A, B, I and the chance interval: dates resampled within each season, every series together."""
    agg = {}
    for s in SEASONS:
        d = y[y.season == s].groupby("date")[["hw"] + cols].sum()
        d["n"] = y[y.season == s].groupby("date").size()
        agg[s] = d

    def parts(tot):
        g = {}
        for s in (2022, 2025):
            t = tot[s]
            n = t["n"]
            p = t["hw"] / n
            fl = -(p * np.log(p) + (1 - p) * np.log(1 - p))
            g[s] = dict(flat=fl, Y=fl - t["Y"] / n, g=fl - t["O"] / n, C=fl - t["C"] / n, B=(t["Y"] - t["O"]) / n,
                        drop={c[5:]: (t[c] - t["O"]) / n for c in cols if c.startswith("drop_")})
        a, z = g[2022], g[2025]
        out = dict(S=a["Y"] - z["Y"], A=a["C"] - z["C"], B=z["B"] - a["B"], I=(z["C"] - z["g"]) - (a["C"] - a["g"]),
                   flat=a["flat"] - z["flat"])
        out.update({"fall in " + k: a["drop"][k] - z["drop"][k] for k in a["drop"]})
        return out

    point = parts({s: agg[s].sum() for s in SEASONS})
    rng = np.random.default_rng(SEED)
    boot = {}
    for s in (2022, 2025):
        v = agg[s].to_numpy()
        idx = rng.integers(0, len(v), (BOOT, len(v)))
        boot[s] = pd.DataFrame(v[idx].sum(axis=1), columns=agg[s].columns)
    draws = parts(boot)
    return {k: (float(v), float(np.quantile(draws[k], .025)), float(np.quantile(draws[k], .975))) for k, v in point.items()}


def main(store):
    cache = Path(os.environ.get("W179_CACHE", "")) / "frame.pkl"
    if os.environ.get("W179_CACHE") and cache.exists():
        fr = pd.read_pickle(cache)  # ledger-read-ok: this script's own scratch copy of the training frame
    else:
        fr = frame(store)
        if os.environ.get("W179_CACHE"):
            fr.to_pickle(cache)
    fr["date"] = fr.game_date_et.astype(str).str[:10]
    y = yardstick()
    fr = fr.set_index("game_id").loc[y.game_id].reset_index()          # one row order everywhere
    assert (fr.reg_h.to_numpy() == y.reg_h.to_numpy()).all()
    y["hw"] = (y.final_h > y.final_a).astype(float)
    y["Y"] = losses(y)[0]
    for c in ["O", "C", "C_in", "early"] + ["drop_" + g for g in GROUPS]:
        y[c] = np.nan
    ceil_rows, coef_rows = [], []
    for s in SEASONS:
        m = (y.season == s).to_numpy()
        se, ys = fr[m], y[m]
        o = model.fit(se, se.reg_h.to_numpy(), se.reg_a.to_numpy(), (se.home_score > se.away_score).to_numpy())
        y.loc[m, "O"] = losses(ys, *o.rates(se), k=o.k, p_ot=o.p_home_ot, tie=o.tie_odds)[0]
        coef_rows.append((s, o.coef, o.k, o.p_home_ot, o.tie_odds))
        for name, drop in GROUPS.items():
            (lh, la), (k, p_ot, tie) = fit_feats(se, se, [f for f in model.FEATS if f not in drop])
            y.loc[m, "drop_" + name] = losses(ys, lh, la, k=k, p_ot=p_ot, tie=tie)[0]
        per = {g: ceiling(ys, g) for g in GRID}
        best = min(GRID, key=lambda g: per[g].mean())
        y.loc[m, "C"] = per[best]
        y.loc[m, "C_in"] = ceiling(ys, best, folded=False)
        ceil_rows.append((s, best, {g: flat(ys.hw) - per[g].mean() for g in GRID}))
        if s >= 2024:
            tr = fr[y.season.isin([s - 2, s - 1]).to_numpy()]
            e = model.fit(tr, tr.reg_h.to_numpy(), tr.reg_a.to_numpy(), (tr.home_score > tr.away_score).to_numpy())
            y.loc[m, "early"] = losses(ys, *e.rates(se), k=e.k, p_ot=e.p_home_ot, tie=e.tie_odds)[0]

    out = ["# W179.3 step 2: why the winner gain over a flat guess fell (SPEC.md)", ""]
    say = out.append
    say("| season | games | flat loss | gain today (coef. from other seasons) | gain own-season fit | ceiling, unseen dates | ceiling, in sample | gain, coef. from two earlier seasons |")
    say("|---|---|---|---|---|---|---|---|")
    for s in SEASONS:
        d = y[y.season == s]
        fl = flat(d.hw)
        early = f"{fl - d.early.mean():+.4f}" if s >= 2024 else "n/a"
        say(f"| {s}-{(s + 1) % 100} | {len(d)} | {fl:.4f} | {fl - d.Y.mean():+.4f} | {fl - d.O.mean():+.4f} | {fl - d.C.mean():+.4f} | {fl - d.C_in.mean():+.4f} | {early} |")

    say("")
    say("Ceiling gain by ridge strength (the best per season is used): " + "; ".join(
        f"{s}: " + ", ".join(f"{g:g}={v:+.4f}" for g, v in vals.items()) + f" -> {best:g}" for s, best, vals in ceil_rows))
    cols = ["Y", "O", "C"] + ["drop_" + g for g in GROUPS]
    d = decomposition(y, cols)
    s_ = d["S"][0]
    names = {"S": "S: the slide, 2022-23 minus 2025-26", "A": "A: league more even (ceiling fell)", "B": "B: frozen coefficients do not fit the season",
             "I": "I: our inputs capture less of what is there", "flat": "arithmetic: flat yardstick change"}
    names.update({"fall in " + g: f"inside I: {g} contributes less" for g in GROUPS})
    say("")
    say("## The split (95% by resampling dates within season)")
    say("| part | log loss | share of S | 95% interval |")
    say("|---|---|---|---|")
    for k, v in d.items():
        say(f"| {names[k]} | {v[0]:+.4f} | {v[0] / s_:+.0%} | {v[1]:+.4f} to {v[2]:+.4f} |")
    say(f"\nCheck: A + B + I = {d['A'][0] + d['B'][0] + d['I'][0]:+.5f}, S = {s_:+.5f}.")

    say("\n## Every season beside 2022-23 and 2025-26: does the gain slide because of the ends chosen?")
    say("| season | gain today | gain own-season fit | ceiling |")
    say("|---|---|---|---|")
    for s in SEASONS:
        v = y[y.season == s]
        fl = flat(v.hw)
        say(f"| {s} | {ci(v.date, fl - v.Y)[0]:+.4f} {fmt(ci(v.date, fl - v.Y), 4)} | {fmt(ci(v.date, fl - v.O), 4)} | {fmt(ci(v.date, fl - v.C), 4)} |")

    say("\n## (c) Inputs by season")
    say("| season | sd of expected goals (log, lx) | mean lx | sd previous-goalie score | share previous goalie = 0 | previous starter also starts | share back-to-back sides | goals / xG | share past regulation | home win rate | sd of expected margin (today) |")
    say("|---|---|---|---|---|---|---|---|---|---|---|")
    g, ev, bx = F.read_tables(store, [2021] + SEASONS)
    st = bx[(bx["group"] == "goalies") & (bx["starter"] == True)][["game_id", "team_id", "player_id"]].drop_duplicates(["game_id", "team_id"])  # noqa: E712
    fin = F.finished(g)
    long = pd.concat([fin.assign(team_id=fin.home_team_id), fin.assign(team_id=fin.away_team_id)])[["game_id", "season", "game_type", "start_time_utc", "team_id"]]
    long = long.merge(st, on=["game_id", "team_id"], how="left").sort_values(["start_time_utc", "game_id"])
    long["same"] = (long.player_id == long.groupby(["team_id", "season"]).player_id.shift(1))
    long = long[long.groupby(["team_id", "season"]).cumcount() > 0]
    mar = losses(y)[3]
    for s in SEASONS:
        m = (y.season == s).to_numpy()
        se = fr[m]
        x = model.side_rows(se)
        same = long[(long.season == s) & (long.game_type == 2)].same.mean()
        xg = np.r_[[model.expected_xg(r, "h") for r in se.to_dict("records")], [model.expected_xg(r, "a") for r in se.to_dict("records")]]
        say(f"| {s} | {x.lx.std():.4f} | {x.lx.mean():.4f} | {x.gs_own.std():.5f} | {(x.gs_own == 0).mean():.1%} | {same:.1%} | {x.b2b_own.mean():.1%} | "
            f"{(se.reg_h + se.reg_a).sum() / xg.sum():.3f} | {(se.reg_h == se.reg_a).mean():.1%} | {y.hw[m].mean():.3f} | {mar[m].std():.3f} |")

    say("\nTeam id by code (a changed id restarts a team's rating from the league mean): " + _ids(fin))
    say("\nOwn-season coefficients [intercept, " + ", ".join(model.FEATS) + "], k, overtime home share, tie odds:")
    art = F.load_frozen().fit
    say(f"- frozen (live artifact): {np.round(art.coef, 3).tolist()}, {art.k:.1f}, {art.p_home_ot:.3f}, {art.tie_odds:.2f}")
    for s, coef, k, p_ot, tie in coef_rows:
        say(f"- {s}: {np.round(coef, 3).tolist()}, {k:.1f}, {p_ot:.3f}, {tie:.2f}")

    say("\n## (d) Kalshi and the sportsbook close, 2025-26 (same games)")
    k = market(y)
    say("| price | games | winner log loss | gain over flat [95% by date] | sd of home probability |")
    say("|---|---|---|---|---|")
    fl = flat(k.hw)
    ph = losses(k)[2]
    for name, p in (("our engine", ph), ("Kalshi mid at start", k.p_kalshi.to_numpy()), ("sportsbook close", k.p_book.to_numpy())):
        ll = -np.log(np.where(k.hw == 1, p, 1 - p))
        say(f"| {name} | {len(k)} | {ll.mean():.4f} | {fmt(ci(k.date, fl - ll), 4)} | {p.std():.4f} |")
    safe_out(HERE / "SLIDE.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))


def _ids(fin):
    t = pd.concat([fin[["season", "home", "home_team_id"]].set_axis(["season", "code", "id"], axis=1)])
    by = t.groupby("code")["id"].unique()
    moved = {c: {int(s): sorted(int(i) for i in d["id"].unique()) for s, d in t[t.code == c].groupby("season")}
             for c, ids in by.items() if len(ids) > 1}
    firsts = {c: int(d.season.min()) for c, d in t.groupby("code") if d.season.min() > 2021}
    return f"codes with more than one id: {moved or 'none'}; codes first seen after 2021: {firsts or 'none'}."


if __name__ == "__main__":
    main(sys.argv[1])
