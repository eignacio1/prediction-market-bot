"""W186.2 steps 2 and 3: is the chance of dressing right, and what does the price keep without the injury page? ``python3 study.py <store>``
writes CHANCE.md and PRICE.md (SPEC.md). Box scores are inputs and outcomes of completed games; no market price is read."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
sys.path[:0] = [str(EXP / "nhl_price_179"), str(EXP), str(EXP / "nhl_who_plays"), str(EXP.parent / "src")]
from _fence import safe_out  # noqa: E402
from common import SEASONS, WHO, ci, fmt  # noqa: E402
from form import base_frame, form_features  # noqa: E402
from join import SKATER_CAP, fit, rates, total_residual  # noqa: E402
from yardstick import joint  # noqa: E402
import chance as C  # noqa: E402
from prediction_market_bot.nhl_engine import who_plays_nhl as W  # noqa: E402

FIT3, JUDGE = [2022, 2023, 2024], 2025


def season_games(store, s):
    g = pd.read_parquet(Path(store) / f"games_{s}.parquet", columns=["game_id", "game_type", "game_state", "start_time_utc", "home", "away"])
    g = g[(g.game_type == 2) & g.game_state.isin(["OFF", "FINAL"])].sort_values(["start_time_utc", "game_id"])
    bx = pd.read_parquet(Path(store) / f"box_players_{s}.parquet", columns=["game_id", "is_home", "player_id", "group", "toi_s"])
    bx = bx[bx.toi_s > 0]
    by = {k: dict(zip(d.player_id.astype(int), d.toi_s)) for k, d in bx[bx["group"] != "goalies"].groupby(["game_id", "is_home"])}
    games = [(r.game_id, code, by[(r.game_id, h)]) for r in g.itertuples() for h, code in ((True, r.home), (False, r.away)) if (r.game_id, h) in by]
    goalies = {k: set(d.player_id.astype(int)) for k, d in bx[bx["group"] == "goalies"].groupby(["game_id", "is_home"])}
    goalie_games = [(r.game_id, code, goalies.get((r.game_id, h), set())) for r in g.itertuples() for h, code in ((True, r.home), (False, r.away))]
    return games, goalie_games


def positions(store):
    out = {}
    for s in [2021] + SEASONS + [2026]:
        r = pd.read_parquet(Path(store) / f"rosters_{s}.parquet", columns=["player_id", "position"])
        out.update({int(a): ("D" if b == "D" else "F") for a, b in r.itertuples(index=False)})
    return out


def walks(store):
    """{season: (rows, men table)} for every season from 2022, each carrying the season before."""
    pos = positions(store)
    out, carry = {}, {}
    for s in [2021] + SEASONS + [2026]:
        games, gg = season_games(store, s)
        values = W.load_values(max(s, 2022))
        rows, teams, last = C.state_walk(games, values, SKATER_CAP, carry)
        carry = C.season_end(teams, last)
        if s == 2021:
            continue
        men = pd.DataFrame([(gid, team, p, st, o + d, on, pos.get(p, "F")) for (gid, team), r in rows.items() for p, st, o, d, on in r["men"]],
                           columns=["game_id", "team", "player", "state", "value", "dressed", "pos"])
        out[s] = (rows, men, goalie_states(gg))
    return out


def goalie_states(gg):
    """Goalies apart: chance a goalie appears on the sheet, by state, from the same rule."""
    seen, rows = {}, []
    for _, team, dressed in gg:
        g = seen.setdefault(team, [])
        for p in set().union(*g[-W.LOOKBACK:]) if g else ():
            state = "played" if p in g[-1] else "one" if len(g) > 1 and p in g[-2] else "two"
            rows.append((state, p in dressed))
        g.append(dressed)
    return pd.DataFrame(rows, columns=["state", "dressed"])


def chances(w, seasons):
    men = pd.concat([w[s][1] for s in seasons])
    return {k: float(v) for k, v in men.groupby("state").dressed.mean().items()}


def calibration(men, p, cut):
    m = men.assign(p=men.state.map(p), half=np.where(men.value > cut, "upper", "lower"))
    lines, ok = ["| group | n | stated | happened | gap | allowed | |", "|---|---|---|---|---|---|---|"], True
    for by in (["state"], ["state", "pos"], ["state", "half"]):
        for k, d in m.groupby(by):
            n, got, said = len(d), d.dressed.mean(), d.p.mean()
            allow = max(.03, 2 * np.sqrt(got * (1 - got) / n))
            good = abs(got - said) <= allow
            if n >= 200:
                ok &= good
            k = k if isinstance(k, tuple) else (k,)
            lines.append(f"| {' '.join(map(str, k))} | {n} | {said:.3f} | {got:.3f} | {got - said:+.3f} | {allow:.3f} | "
                         f"{'' if n < 200 else ('ok' if good else 'MISS')} |")
    return lines, ok


def shifts(y, w, p, ceiling=False):
    """Per game (goals shift home, away) at weight 1, as ``join.absences``."""
    x = {}
    for s in SEASONS:
        for key, r in w[s][0].items():
            if r["base"] is None:
                x[key] = (0.0, 0.0)
                continue
            gone = [(1.0 - on if ceiling else 1.0 - p[st], o, d) for _, st, o, d, on in r["men"]]
            x[key] = (sum(q * o for q, o, _ in gone) - r["base"][0], sum(q * d for q, _, d in gone) - r["base"][1])
    h = np.array([x[(r.game_id, r.home)] for r in y.itertuples()])
    a = np.array([x[(r.game_id, r.away)] for r in y.itertuples()])
    return -h[:, 0] + a[:, 1], -a[:, 0] + h[:, 1]


def families(y, lh, la):
    """Per game mean binary log loss by family."""
    n = np.arange(21)
    h, a = np.meshgrid(n, n, indexing="ij")
    out = {k: np.empty(len(y)) for k in ("winner", "spreads", "totals", "team totals")}
    for i, r in enumerate(y.itertuples()):
        q = joint(float(lh[i]), float(la[i]), float(r.k), float(r.tie_odds))
        fh = np.concatenate([np.where(h == a, h + 1, h).ravel(), h.ravel()])
        fa = np.concatenate([a.ravel(), np.where(h == a, a + 1, a).ravel()])
        tie = (h == a).ravel()
        fq = np.concatenate([np.where(tie, q.ravel() * r.p_ot, q.ravel()), np.where(tie, q.ravel() * (1 - r.p_ot), 0.0)])

        def ll(mask, hit):
            pr = min(max(float(fq[mask].sum()), 1e-9), 1 - 1e-9)
            return -np.log(pr if hit else 1 - pr)

        m, t, rm, rt = fh - fa, fh + fa, r.final_h - r.final_a, r.final_h + r.final_a
        out["winner"][i] = ll(m > 0, rm > 0)
        out["spreads"][i] = np.mean([ll(m > v, rm > v) for v in (1.5, 2.5)] + [ll(m < -v, rm < -v) for v in (1.5, 2.5)])
        out["totals"][i] = np.mean([ll(t > v, rt > v) for v in (4.5, 5.5, 6.5, 7.5)])
        out["team totals"][i] = np.mean([ll(fh > v, r.final_h > v) for v in (2.5, 3.5, 4.5)] + [ll(fa > v, r.final_a > v) for v in (2.5, 3.5, 4.5)])
    return out


def price_arms(y, res, res_t, forms, w):
    """{arm: (margin shift, total shift, picks)}; each season's chances and weights come from the other three."""
    arms = {a: (np.zeros(len(y)), np.zeros(len(y)), {}) for a in ("unknown", "last-game chance", "who really played")}
    for s in SEASONS:
        te = (y.season == s).to_numpy()
        p = chances(w, [t for t in SEASONS if t != s])
        for name, (dm, dt, picks) in arms.items():
            h, a = (np.zeros(len(y)), np.zeros(len(y))) if name == "unknown" else shifts(y, w, p, name == "who really played")
            m, t, pk = fit(y, res, res_t, forms, h - a, h + a, True, name != "unknown")
            dm[te], dt[te] = m[te], t[te]
            picks[s] = next(x for x in pk if x["season"] == s)
    return arms


def main(store):
    w = walks(store)
    # step 2: fit 2022-23..2024-25, judge 2025-26
    p3 = chances(w, FIT3)
    cut = float(pd.concat([w[s][1] for s in FIT3]).value.median())
    out = ["# W186.2 step 2: the chance of dressing", "", f"Known skaters with positive value. Fitted on 2022-23..2024-25: " +
           ", ".join(f"{k} {p3[k]:.3f}" for k in C.STATES) + f". Value cut for halves {cut:.4f} goals.", ""]
    oks = {}
    for s, name in ((JUDGE, "2025-26, the judge season"), (2026, "2026-27 to 11-01, shown only")):
        lines, ok = calibration(w[s][1], p3, cut)
        oks[s] = ok
        out += [f"## {name}: {'every group of 200+ inside' if ok else 'a group of 200+ MISSES'}", ""] + lines + [""]
    live = chances(w, SEASONS)
    out += ["## Chances for the live switch (all four seasons)", "", ", ".join(f"{k} {live[k]:.4f}" for k in C.STATES), "",
            "## Missed games already visible the game before (2025-26)", ""]
    m = w[JUDGE][1]
    absent = m[~m.dressed]
    out.append(f"{(absent.state != 'played').mean():.1%} of {len(absent)} missed games were by a man already out the game before.")
    g = pd.concat([w[s][2] for s in SEASONS]).groupby("state").dressed.agg(["size", "mean"])
    out += ["", "## Goalies apart (on the sheet as starter or with ice time; four seasons; not used in the price)", ""]
    out += [f"- {k}: {r['mean']:.3f} of {int(r['size'])}" for k, r in g.iterrows()]
    safe_out(HERE / "CHANCE.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))

    # step 3
    y, res, luck = base_frame(store)
    forms = form_features(y, res, luck)
    res_t = total_residual(y)
    arms = price_arms(y, res, res_t, forms, w)
    loss = {name: families(y, *rates(y, dm, dt)) for name, (dm, dt, _) in arms.items()}
    base = families(y, y.lam_h.to_numpy(), y.lam_a.to_numpy())
    fam = list(base)
    allf = {k: sum(v[f] for f in fam) for k, v in dict(loss, engine=base).items()}
    out = ["# W186.2 step 3: the price with no absences, with the chance, and with who really played", "",
           f"Games {len(y)}. Log loss, change against **unknown** (negative is better), 95% by date. Old injury file: its four days (12-26..29) "
           "have no game in the store (it ends 11-01): n/a.", "",
           "| family | unknown (level) | last-game chance | who really played |", "|---|---|---|---|"]
    for f in fam:
        out.append(f"| {f} | {loss['unknown'][f].mean():.5f} | {fmt(ci(y.date, loss['last-game chance'][f] - loss['unknown'][f]))} | "
                   f"{fmt(ci(y.date, loss['who really played'][f] - loss['unknown'][f]))} |")
    got = allf["unknown"] - allf["last-game chance"]
    top = allf["unknown"] - allf["who really played"]
    rng = np.random.default_rng(20261224)
    dates = pd.factorize(y.date)[0]
    n = dates.max() + 1
    sg, st, sn = (np.bincount(dates, weights=v, minlength=n) for v in (got, top, np.ones(len(y))))
    draw = rng.integers(0, n, size=(4000, n))
    share = sg[draw].sum(1) / st[draw].sum(1)
    out += ["", f"All families summed: the chance gains {fmt(ci(y.date, got))}, who really played gains {fmt(ci(y.date, top))}.",
            f"**Kept {got.mean() / top.mean():.0%}** of the ceiling's gain (middle 95% of resamples {np.percentile(share, 2.5):.0%} to "
            f"{np.percentile(share, 97.5):.0%}; the ceiling gain was zero or below in {(st[draw].sum(1) <= 0).mean():.1%} of them).", "",
            "Unknown (form alone) against today's engine with nothing: " + fmt(ci(y.date, allf["unknown"] - allf["engine"])) + ".", "",
            "## Summed change against unknown, by season", "", "| season | chance | ceiling |", "|---|---|---|"]
    for s in SEASONS:
        te = (y.season == s).to_numpy()
        out.append(f"| {s} | {fmt(ci(y.date[te], -got[te]))} | {fmt(ci(y.date[te], -top[te]))} |")
    out += ["", "## Weights per judged season (absences: margin, total)", "", "| season | chance | ceiling |", "|---|---|---|"]
    for s in SEASONS:
        c, t = arms["last-game chance"][2][s], arms["who really played"][2][s]
        out.append(f"| {s} | {c['beta_absence']:+.2f}, {c['gamma_absence']:+.2f} | {t['beta_absence']:+.2f}, {t['gamma_absence']:+.2f} |")
    # the live weights: the same fit on all four seasons with the all-season chances
    h, a = shifts(y, w, live)
    am, at = h - a, h + a
    wg = arms["last-game chance"][2][2025]["w"]
    X = np.column_stack([forms[wg][:, 0], am])
    b = np.linalg.lstsq(X, res, rcond=None)[0]
    out += ["", f"Live weights (all four): w {wg:g}, form {b[0]:.3f}, abs_margin {b[1]:.3f}, abs_total {float(at @ res_t / (at @ at)):.3f}."]
    dm = arms["last-game chance"][0] - arms["unknown"][0]
    dt = arms["last-game chance"][1] - arms["unknown"][1]
    out += [f"Size of the move against unknown, per game: margin rms {np.sqrt(np.mean(dm ** 2)):.3f} goals, total rms {np.sqrt(np.mean(dt ** 2)):.3f}."]
    safe_out(HERE / "PRICE.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main(sys.argv[1])
