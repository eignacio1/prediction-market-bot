"""W182.4 steps 1-3: the spread of totals. Exact joint score tables (no sampling), every arm held to the shipped mean total and winner price per game.

    python totals.py table          # calibration by line and season; arms fitted on 2022-23..2024-25 and compared there only
    python totals.py judge          # 2025-26 once: the declared arm against shipped, pooled log loss, 90% by game
Env NHL_EVENTS_DIR."""
import json
import os
import sys
from math import erf, lgamma
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "nhl_181"), str(HERE.parent), str(HERE.parents[1] / "src")]
from _fence import safe_out  # noqa: E402
import shape as SH  # noqa: E402
from prediction_market_bot.quant.inference import cluster_bootstrap  # noqa: E402

NI = SH.NI
K = 20                                      # regulation goals per side 0..19
I, J = np.indices((K, K))
TOTAL = I + J + (I == J)                    # settled total: a tie gets one overtime goal
LINES = (3.5, 4.5, 5.5, 6.5, 7.5, 8.5)
TEAM_LINES = (1.5, 2.5, 3.5, 4.5)
LINK = SH.BD.SHAPE_LINK


def base_tables(lh, la, k, tie_odds):
    lf = np.array([lgamma(x + 1) for x in range(K)])
    lh, la = lh[:, None, None], la[:, None, None]
    if np.isfinite(k):
        lg = np.array([lgamma(k + x) for x in range(2 * K)])
        den = np.log(k + lh + la)
        logp = lg[I + J] - lgamma(k) - lf[I] - lf[J] + k * (np.log(k) - den) + I * (np.log(lh) - den) + J * (np.log(la) - den)
    else:
        logp = I * np.log(lh) - lh - lf[I] + J * np.log(la) - la - lf[J]
    t = np.exp(logp)
    t[:, I == J] *= tie_odds
    return t / t.sum(axis=(1, 2), keepdims=True)


def link_tables(t, link, iters=40):
    """The table form of goals.reshape_away: off-diagonal cells tilted, each side's goal counts, the ties and the regulation home wins held."""
    off = t * (I != J)
    r, c, u = off.sum(axis=2), off.sum(axis=1), off[:, I > J].sum(axis=1)
    mass = off.sum(axis=(1, 2))
    mh, ma = (r @ np.arange(K)) / mass, (c @ np.arange(K)) / mass
    q = r[:, :, None] * c[:, None, :] * np.exp(link * (I - mh[:, None, None]) * (J - ma[:, None, None]))
    q[:, I == J] = 0.0
    for _ in range(iters):
        q *= (r / np.maximum(q.sum(axis=2), 1e-300))[:, :, None]
        q *= (c / np.maximum(q.sum(axis=1), 1e-300))[:, None, :]
        up = q[:, I > J].sum(axis=1)
        q *= np.where(I > J, (u / up)[:, None, None], ((mass - u) / (q.sum(axis=(1, 2)) - up))[:, None, None])
    return q + t * (I == J)


def en_tables(t, q1, q2):
    """Leader by one adds an empty-net goal with probability q1, then leader by two (including those just promoted) with q2."""
    out = t.copy()
    for margin, q in ((1, q1), (2, q2)):
        nxt = out.copy()
        for sign in (1, -1):
            rows, cols = np.nonzero((I - J) == sign * margin)
            keep = (rows + (sign > 0) < K) & (cols + (sign < 0) < K)
            rows, cols = rows[keep], cols[keep]
            move = q * out[:, rows, cols]
            nxt[:, rows, cols] -= move
            nxt[:, rows + (sign > 0), cols + (sign < 0)] += move
        out = nxt
    return out


def widen(t, d):
    mu = (t * TOTAL).sum(axis=(1, 2))
    w = t * np.exp(d * (TOTAL - mu[:, None, None]) ** 2)
    return w / w.sum(axis=(1, 2), keepdims=True)


def mean_and_win(t, p_ot):
    return (t * TOTAL).sum(axis=(1, 2)), t[:, I > J].sum(axis=1) + p_ot * t[:, I == J].sum(axis=1)


def held(lh, la, m, transform, target, iters=7):
    """Rates re-solved per game so the arm's mean settled total and winner price are the shipped ones."""
    x = np.column_stack([np.log(lh + la), np.log(lh / la)])

    def run(x):
        tot, share = np.exp(x[:, 0]), 1 / (1 + np.exp(-x[:, 1]))
        t = transform(base_tables(tot * share, tot * (1 - share), m.k, m.tie_odds))
        mu, win = mean_and_win(t, m.p_home_ot)
        return t, np.column_stack([mu, win])

    for _ in range(iters):
        t, y = run(x)
        e = 1e-4
        jac = np.stack([(run(x + e * np.eye(2)[i])[1] - y) / e for i in range(2)], axis=2)
        x = x - np.linalg.solve(jac, (y - target)[:, :, None])[:, :, 0]
    t, y = run(x)
    assert np.abs(y - target).max() < 2e-4, np.abs(y - target).max()
    return t


def probs(t, p_ot):
    """Per game: P(total over each line), P(home goals over each), P(away goals over each)."""
    tot = np.stack([t[:, TOTAL > x].sum(axis=1) for x in LINES], axis=1)
    diag = np.einsum("gii->gi", t)
    off_h, off_a = t.sum(axis=2) - diag, t.sum(axis=1) - diag
    h, a = off_h + diag * (1 - p_ot), off_a + diag * p_ot
    h[:, 1:] += diag[:, :-1] * p_ot
    a[:, 1:] += diag[:, :-1] * (1 - p_ot)
    team = lambda v: np.stack([v[:, int(x) + 1:].sum(axis=1) for x in TEAM_LINES], axis=1)
    return tot, team(h), team(a)


def loss(p, y):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def empty_net_rates(ev, gids):
    """q1, q2 from games ``gids``: empty-net goals the leader scored at a margin of one or two, over games whose margin reached that without them."""
    goals = ev[(ev["type"] == "goal") & (ev["period"] <= 3) & ev.game_id.isin(gids)].sort_values(["game_id", "sort_order"])
    h_en = goals.owner_is_home.astype(bool) & (goals.away_goalie == 0)
    a_en = ~goals.owner_is_home.astype(bool) & (goals.home_goalie == 0)
    before = (goals.home_score - goals.away_score) - np.where(goals.owner_is_home.astype(bool), 1, -1)
    lead = np.where(goals.owner_is_home.astype(bool), before, -before)
    en = (h_en | a_en).to_numpy() & (lead > 0)
    at1, at2 = int((en & (lead == 1)).sum()), int((en & (lead == 2)).sum())
    signed = np.where(goals.owner_is_home.astype(bool), 1, -1)
    final = goals.assign(s=signed, e=np.where(en & (lead <= 2), signed, 0)).groupby("game_id")[["s", "e"]].sum()
    stripped = (final.s - final.e).abs().reindex(gids, fill_value=0)
    n1 = int((stripped == 1).sum())
    q1 = at1 / n1
    n2 = int((stripped == 2).sum()) + at1
    return float(q1), float(at2 / n2), dict(at1=at1, at2=at2, n1=n1, n2=n2)


def load():
    m, shares, games = SH.data()
    fr, _, ev, _ = NI.build_frame(os.environ["NHL_EVENTS_DIR"])
    score = fr.set_index("game_id")[["home_score", "away_score"]]
    for g in games:
        g["fh"], g["fa"] = (int(x) for x in score.loc[g["gid"]])
    assert max(g["season"] for g in games) == NI.TEST
    return m, shares, games, ev


def arrays(games):
    get = lambda k: np.array([g[k] for g in games])
    lh, la, fh, fa = get("lh"), get("la"), get("fh"), get("fa")
    y = (np.stack([fh + fa > x for x in LINES], axis=1).astype(float), np.stack([fh > x for x in TEAM_LINES], axis=1).astype(float),
         np.stack([fa > x for x in TEAM_LINES], axis=1).astype(float))
    return lh, la, y, get("season")


def arms(m, q1, q2, d2):
    return {"S0 shipped": lambda t: t,
            "S1 181.3 shape": lambda t: link_tables(t, LINK),
            "S2 widen": lambda t: widen(link_tables(t, LINK), d2),
            "S3 empty net": lambda t: en_tables(link_tables(t, LINK), q1, q2)}


def run(m, lh, la, transforms):
    t0 = base_tables(lh, la, m.k, m.tie_odds)
    target = np.column_stack(mean_and_win(t0, m.p_home_ot))
    return {n: probs(t0 if n == "S0 shipped" else held(lh, la, m, f, target), m.p_home_ot) for n, f in transforms.items()}


def table():
    m, _, games, ev = load()
    fit_games = [g for g in games if g["season"] < NI.TEST]
    q1, q2, counts = empty_net_rates(ev, [g["gid"] for g in fit_games])
    print(f"games {len(games)} fit {len(fit_games)} k {m.k:.1f} tie_odds {m.tie_odds:.3f}  empty net q1 {q1:.3f} q2 {q2:.3f} {counts}", flush=True)
    lh, la, y, _ = arrays(fit_games)
    t0 = base_tables(lh, la, m.k, m.tie_odds)
    target = np.column_stack(mean_and_win(t0, m.p_home_ot))
    fit_loss = {}
    for d in np.arange(-0.010, 0.0101, 0.002):
        p = probs(held(lh, la, m, lambda t: widen(link_tables(t, LINK), d), target), m.p_home_ot)
        fit_loss[round(float(d), 4)] = float(loss(p[0], y[0]).mean())
    d2 = min(fit_loss, key=fit_loss.get)
    print("widen d by fit-season total log loss", {k: round(v, 6) for k, v in fit_loss.items()}, "-> d", d2, flush=True)

    lh, la, y, season = arrays(games)
    p = run(m, lh, la, arms(m, q1, q2, d2))
    out = dict(q1=q1, q2=q2, counts=counts, d=d2, k=m.k, tie_odds=m.tie_odds, calibration={}, fit_log_loss={})
    for kind, idx, lines in (("total", 0, LINES), ("team", None, TEAM_LINES)):
        for s in sorted(set(season)):
            mask = season == s
            get = (lambda v: v[0][mask]) if kind == "total" else (lambda v: np.vstack([v[1][mask], v[2][mask]]))
            rows = {"real": get(y).mean(axis=0)} | {n: get(v).mean(axis=0) for n, v in p.items()}
            out["calibration"][f"{kind} {s}"] = {n: dict(zip(map(str, lines), np.round(v, 4).tolist())) for n, v in rows.items()}
            print(f"\n{kind} goals, season {s} (n={int(mask.sum())})  P(over)   " + "  ".join(f"{x:>5}" for x in lines))
            for n, v in rows.items():
                print(f"  {n:<16}" + "  ".join(f"{100 * a:5.1f}" for a in v))
    mask = season < NI.TEST
    print("\nfit-season log loss (the arm is declared on the total column)")
    for n, v in p.items():
        out["fit_log_loss"][n] = dict(total=float(loss(v[0][mask], y[0][mask]).mean()),
                                      team=float((loss(v[1][mask], y[1][mask]).mean() + loss(v[2][mask], y[2][mask]).mean()) / 2))
        print(f"  {n:<16}" + " ".join(f"{k} {x:.6f}" for k, x in out["fit_log_loss"][n].items()))
    out["declared"] = min(list(p)[1:], key=lambda n: out["fit_log_loss"][n]["total"])
    print("declared", out["declared"])
    safe_out(HERE / "totals_fit.json").write_text(json.dumps(out, indent=1, default=float))


def judge():
    """2025-26, once. The declared arm against shipped, the mean over the total lines per game; S1 and the team lines are reported beside it."""
    f = json.loads((HERE / "totals_fit.json").read_text())
    m, shares, games, _ = load()
    games = [g for g in games if g["season"] == NI.TEST]
    lh, la, y, _ = arrays(games)
    t0 = base_tables(lh, la, m.k, m.tie_odds)
    target = np.column_stack(mean_and_win(t0, m.p_home_ot))
    all_arms = arms(m, f["q1"], f["q2"], f["d"])
    tabs = {"S0 shipped": t0} | {n: held(lh, la, m, all_arms[n], target) for n in ("S1 181.3 shape", f["declared"])}
    per_game = {}
    for n, t in tabs.items():
        tot, h, a = probs(t, m.p_home_ot)
        per_game[n] = dict(total=loss(tot, y[0]), team=(loss(h, y[1]) + loss(a, y[2])) / 2, tot=tot)
    res = dict(n_games=len(games), declared=f["declared"], contrasts={}, lines={})
    for n in list(per_game)[1:]:
        for kind in ("total", "team"):
            diff = (per_game[n][kind] - per_game["S0 shipped"][kind]).mean(axis=1)
            mean, lo, hi = cluster_bootstrap({g["gid"]: [float(x)] for g, x in zip(games, diff)}, alpha=0.10)
            se = float(diff.std(ddof=1) / np.sqrt(len(diff)))
            res["contrasts"][f"{n} {kind}"] = dict(diff=mean, lo90=lo, hi90=hi, p_one=0.5 * (1 + erf(mean / se / 2 ** 0.5)))
        move = per_game[n]["tot"] - per_game["S0 shipped"]["tot"]
        res["lines"][n] = {str(x): dict(move_c=float(100 * move[:, i].mean()), abs_move_c=float(100 * np.abs(move[:, i]).mean()),
                                        loss_diff=float((per_game[n]["total"] - per_game["S0 shipped"]["total"])[:, i].mean()))
                           for i, x in enumerate(LINES)}
    # step 3: period links with the declared spread and the 181.3 period tilt, against the realised 90% range
    res["links"] = {}
    for n in ("S0 shipped", f["declared"]):
        units = []
        for i, g in enumerate(games):
            seed = g["gid"] % 1_000_000
            rng = np.random.default_rng(seed)
            cell = rng.choice(K * K, size=4000, p=tabs[n][i].ravel() / tabs[n][i].sum())
            h, a = np.divmod(cell, K)
            rl = lambda x: max(1, int(round(float(x.mean()))))
            out = [SH.A.make_unit("home_away", g["gid"], h, a, g["rh"], g["ra"], h >= rl(h), a >= rl(a), rng)]
            for side, reg, real in (("h", h, g["ph"]), ("a", a, g["pa"])):
                v = (rng.multinomial(reg, shares) if n == "S0 shipped"
                     else SH.goals.split_periods_linked(reg, shares, SH.BD.SHAPE_PERIOD_TILT, seed + (side == "a") + 11))
                for name, j, k_ in (("p12", 0, 1), ("p13", 0, 2), ("p23", 1, 2)):
                    out.append(SH.A.make_unit(name, g["gid"], v[:, j], v[:, k_], real[j], real[k_], v[:, j] >= 1, v[:, k_] >= 1, rng, key=side))
            units += [u for u in out if u]
        res["links"][n] = {k: {x: v[x] for x in ("rho_real", "rho_real_lo90", "rho_real_hi90", "rho_draws")}
                           for k, v in SH.A.summarize(units, 1000).items()}
    print(json.dumps(res, indent=1, default=float))
    safe_out(HERE / "totals_judge.json").write_text(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    {"table": table, "judge": judge}[sys.argv[1]]()
