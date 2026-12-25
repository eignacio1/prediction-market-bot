"""W179.3 steps 5 and 6: the judged price against Kalshi, what is still left, and one build from it.
``python3 kalshi.py <store>`` writes KALSHI.md (SPEC.md, amendment 3). Reads joined_shift.npz from join.py."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from common import SEASONS, HERE, WHO, ci, clustered_ols, fmt, kalshi_margin, losses, market, safe_out
from form import SHRINK, base_frame, judge
from join import absences, rates
from yardstick import N, joint
from prediction_market_bot.nhl_engine import frozen as F, inputs as I
from prediction_market_bot.quant.variance import mde_clustered


def starters(store, g, sx):
    """Per (game, is_home): tonight's starter's rating minus the previous starter's, both read before puck drop."""
    bx = pd.concat([pd.read_parquet(Path(store) / f"box_players_{s}.parquet",  # ledger-read-ok: one season's goalie rows, six columns
                                    columns=["game_id", "team_id", "player_id", "group", "starter", "goals_against", "shots_against"])
                    for s in [2021] + SEASONS])
    gl = bx[(bx["group"] == "goalies") & (bx["starter"] == True)].drop_duplicates(["game_id", "team_id"]).copy()  # noqa: E712
    gl["game_id"] = gl["game_id"].astype("int64")
    faced = sx.assign(is_home=~sx["owner_is_home"].astype(bool)).groupby(["game_id", "is_home"])["xg"].sum().reset_index()
    gm = g.copy()
    gm["start"] = pd.to_datetime(gm["start_time_utc"], utc=True)
    long = pd.concat([gm.assign(team_id=gm["home_team_id"], is_home=True), gm.assign(team_id=gm["away_team_id"], is_home=False)])
    long = long[["game_id", "start", "team_id", "is_home"]].merge(faced, on=["game_id", "is_home"], how="left") \
        .merge(gl[["game_id", "team_id", "player_id", "goals_against", "shots_against"]], on=["game_id", "team_id"], how="left") \
        .sort_values(["start", "game_id"]).reset_index(drop=True)
    decay, sn, sd, prev, out = 0.5 ** (1 / 40), {}, {}, {}, {}
    rate = lambda p: sn.get(p, 0.0) / (sd.get(p, 0.0) + 400.0)  # noqa: E731  (inputs.previous_starter_gsax's numbers)
    for r in long.itertuples():
        p, q = r.player_id, prev.get(r.team_id)
        out[(r.game_id, r.is_home)] = rate(p) - rate(q) if pd.notna(p) and q is not None else 0.0
        if pd.notna(p):
            saved = 0.0 if pd.isna(r.xg - r.goals_against) else r.xg - r.goals_against
            sn[p] = sn.get(p, 0.0) * decay + saved
            sd[p] = sd.get(p, 0.0) * decay + (0.0 if pd.isna(r.shots_against) else r.shots_against)
            prev[r.team_id] = p
    return out


def features(store, y):
    """The buildable candidates, home minus away, for all four seasons."""
    g, ev, _ = F.read_tables(store, [2021] + SEASONS)
    g = F.finished(g)
    sx = I.xg_by_season(I.shots(ev), F.XG_FIRST)
    st = starters(store, g[g.season >= 2022], sx)
    goalie = np.array([st.get((i, True), 0.0) - st.get((i, False), 0.0) for i in y.game_id])
    # rest days (capped at 4) and last season's goal margin per game
    g = g.assign(start=pd.to_datetime(g["start_time_utc"], utc=True), margin=g["home_score"] - g["away_score"])
    long = pd.concat([g.assign(team=g["home"], m=g["margin"], is_home=True), g.assign(team=g["away"], m=-g["margin"], is_home=False)])
    long = long.sort_values(["start", "game_id"])
    long["rest"] = (long.groupby(["season", "team"])["start"].diff().dt.total_seconds() / 86400).fillna(4).clip(upper=4)
    rest = long.set_index(["game_id", "is_home"])["rest"].to_dict()
    reg = long[long.game_type == 2]
    last = reg.groupby(["season", "team"])["m"].mean().to_dict()
    code = lambda s, t: last.get((s - 1, "ARI" if (t == "UTA" and s == 2024) else t), 0.0)  # noqa: E731
    return {
        "starter tonight minus previous starter": goalie,
        "days of rest": np.array([rest.get((i, True), 4) - rest.get((i, False), 4) for i in y.game_id], float),
        "last season's goal margin": np.array([code(r.season, r.home) - code(r.season, r.away) for r in y.itertuples()]),
        "this season's goal margin so far": season_margin(y),
    }


def season_margin(y):
    out, v = np.zeros(len(y)), (y.final_h - y.final_a).to_numpy(float)
    for s in SEASONS:
        hist = {}
        for _, day in y[y.season == s].groupby("date", sort=True):
            for i, h, a in zip(day.index, day.home, day.away):
                out[i] = sum(hist.get(h, [])) / (len(hist.get(h, [])) + SHRINK) - sum(hist.get(a, [])) / (len(hist.get(a, [])) + SHRINK)
            for i, h, a in zip(day.index, day.home, day.away):
                hist.setdefault(h, []).append(v[i])
                hist.setdefault(a, []).append(-v[i])
    return out


def played(y):
    """Share of the season played: each team's games so far, averaged, over 82."""
    out = np.zeros(len(y))
    for s in SEASONS:
        n = {}
        for i, h, a in zip(y.index[y.season == s], y.home[y.season == s], y.away[y.season == s]):
            out[i] = (n.get(h, 0) + n.get(a, 0)) / 164
            n[h], n[a] = n.get(h, 0) + 1, n.get(a, 0) + 1
    return out


def recent_gap(k, gap):
    """Each team's mean gap over its last 5 priced games, home minus away (diagnosis only)."""
    out, hist = np.zeros(len(k)), {}
    for _, day in k.groupby("date", sort=True):
        for i, h, a in zip(day.index, day.home, day.away):
            out[i] = np.mean(hist[h][-5:]) if h in hist else 0.0
            out[i] -= np.mean(hist[a][-5:]) if a in hist else 0.0
        for i, h, a in zip(day.index, day.home, day.away):
            hist.setdefault(h, []).append(gap[i])
            hist.setdefault(a, []).append(-gap[i])
    return out


def board(k, lh, la):
    """Per game at the given rates: P(home wins), P(over the close total | no push), P(home covers the close spread)."""
    h, a = np.arange(N)[:, None], np.arange(N)[None, :]
    total, margin = h + a + (h == a), h - a
    out = np.empty((len(k), 3))
    for i, r in enumerate(k.itertuples()):
        p = joint(float(lh[i]), float(la[i]), r.k, r.tie_odds)
        tie = np.where(h == a, p, 0.0)
        reg = p - tie
        t = tie.sum()
        over = p[total > r.close_total].sum()
        under = p[total < r.close_total].sum()
        cover = reg[margin + r.close_spread_home > 0].sum() + t * (r.p_ot * (1 + r.close_spread_home > 0) + (1 - r.p_ot) * (-1 + r.close_spread_home > 0))
        out[i] = (reg[h > a].sum() + r.p_ot * t, over / (over + under), cover)
    return out


def ll(p, won):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return -np.where(won, np.log(p), np.log(1 - p))


def main(store):
    y, res, _ = base_frame(store)
    z = np.load(HERE / "joined_shift.npz")
    assert (z["game_id"] == y.game_id.to_numpy()).all()
    dm, dt = z["dm"], z["dt"]
    k = market(y)
    k["km"] = kalshi_margin(k)
    at = pd.Series(np.arange(len(y)), index=y.game_id).loc[k.game_id].to_numpy()
    lh, la = rates(y, dm, dt)
    before, after = board(k, k.lam_h.to_numpy(), k.lam_a.to_numpy()), board(k, lh[at], la[at])
    mar1 = losses(k, lh[at], la[at])[3]

    out = ["# W179.3 steps 5 and 6: the judged price against the market, 2025-26 (SPEC.md, amendment 3)", ""]
    say = out.append
    say("## Families (log loss per game; gap = ours minus the market's, negative means we are better; 95% by date)")
    say("| family | priced by | games | market | ours today | ours judged | gap today | gap judged |")
    say("|---|---|---|---|---|---|---|---|")
    total = k.home_score + k.away_score
    margin = k.home_score - k.away_score
    fams = [("winner", "Kalshi mid", k.p_kalshi, k.home_score > k.away_score, 0, np.ones(len(k), bool)),
            ("winner", "sportsbook close (stand-in)", k.p_book, k.home_score > k.away_score, 0, np.ones(len(k), bool)),
            ("total", "sportsbook close (stand-in)", k.close_over_prob, total > k.close_total, 1, (total != k.close_total).to_numpy()),
            ("puck line", "sportsbook close (stand-in)", k.close_home_cover_prob, margin + k.close_spread_home > 0, 2, np.ones(len(k), bool))]
    for fam, who, pm, won, col, keep in fams:
        keep = keep & pm.notna().to_numpy()
        won, pm = won.to_numpy()[keep], pm.to_numpy()[keep]
        m, b, a = ll(pm, won), ll(before[keep, col], won), ll(after[keep, col], won)
        d = k.date.to_numpy()[keep]
        say(f"| {fam} | {who} | {keep.sum()} | {m.mean():.4f} | {b.mean():.4f} | {a.mean():.4f} | {fmt(ci(d, b - m), 4)} | {fmt(ci(d, a - m), 4)} |")

    say("\n## By month")
    say("| month | games | Kalshi winner log loss | ours today | ours judged | margin rms gap to Kalshi, today | judged |")
    say("|---|---|---|---|---|---|---|")
    won = (k.home_score > k.away_score).to_numpy()
    mk, b, a = ll(k.p_kalshi.to_numpy(), won), ll(before[:, 0], won), ll(after[:, 0], won)
    g0, g1 = (k.km - k.mar).to_numpy(), k.km.to_numpy() - mar1
    for mon in sorted({d[:7] for d in k.date}):
        s = k.date.str.startswith(mon).to_numpy()
        say(f"| {mon} | {s.sum()} | {mk[s].mean():.4f} | {b[s].mean():.4f} | {a[s].mean():.4f} | {np.sqrt(np.mean(g0[s] ** 2)):.3f} | {np.sqrt(np.mean(g1[s] ** 2)):.3f} |")
    say(f"\nWhole season: margin rms gap {np.sqrt(np.mean(g0 ** 2)):.4f} today, {np.sqrt(np.mean(g1 ** 2)):.4f} judged; mean gap "
        f"{g0.mean():+.4f} to {g1.mean():+.4f} (home minus away). Sd of home win probability: ours today {before[:, 0].std():.3f}, judged "
        f"{after[:, 0].std():.3f}, Kalshi {k.p_kalshi.std():.3f}.")

    feats = features(store, y)
    h, aw = absences(store, y)
    mar_all = y.mar.to_numpy() + dm
    cands = dict(feats)
    cands["who is out (our absence margin, left over)"] = h - aw
    cands["size of our favourite (our expected margin)"] = mar_all
    cands["our margin late in the season (margin x share played)"] = mar_all * played(y)
    cands = {n: v[at] for n, v in cands.items()}
    cands["same team missed again (its last 5 gaps; diagnosis only)"] = recent_gap(k, g1)
    rank = []
    for name, x in cands.items():
        c, t = clustered_ols(x[:, None], g1, k.date)
        size = float(c[0] * np.std(x))
        rank.append((abs(size), name, size, float(np.corrcoef(x, g1)[0, 1] ** 2), float(t[0])))
    rank.sort(reverse=True)
    say("\n## What is still between our price and Kalshi's (after the judged version)")
    say("| rank | candidate (home minus away) | goals of margin per 1 sd | share of the gap's variance | t (by date) |")
    say("|---|---|---|---|---|")
    for i, (_, name, size, r2, t) in enumerate(rank, 1):
        say(f"| {i} | {name} | {size:+.3f} | {r2:.3f} | {t:+.1f} |")

    build = next(name for _, name, *_ in rank if "diagnosis" not in name)
    allx = {**feats, "who is out (our absence margin, left over)": h - aw, "size of our favourite (our expected margin)": mar_all,
            "our margin late in the season (margin x share played)": mar_all * played(y)}[build]
    res1 = res - dm
    shift, weights = np.zeros(len(y)), []
    for s in SEASONS:
        tr, te = (y.season != s).to_numpy(), (y.season == s).to_numpy()
        c = float(allx[tr] @ res1[tr] / (allx[tr] @ allx[tr]))
        shift[te] = c * allx[te]
        weights.append(c)
    d = (res1 - shift) ** 2 - res1 ** 2
    pooled, per, ok = judge(y, d)
    mar2 = losses(k, *rates(y.iloc[at], (dm + shift)[at], dt[at]))[3]
    lh2, la2 = rates(y, dm + shift, dt)
    w2 = ll(board(k, lh2[at], la2[at])[:, 0], won)
    say(f"\n## The one build: {build}")
    say(f"- Margin squared error against the judged version: {fmt(pooled, 4)}; by season " + ", ".join(f"{s} {c[0]:+.4f}" for s, c in per)
        + f"; **{'PASS' if ok else 'FAIL'}**. Weights by held-out season: " + ", ".join(f"{c:+.2f}" for c in weights)
        + f". Smallest change the rule could see: {mde_clustered(float(np.std(d)), len(y), 1, 0.0):.4f}.")
    say(f"- Kalshi: margin rms gap {np.sqrt(np.mean(g1 ** 2)):.4f} to {np.sqrt(np.mean((k.km.to_numpy() - mar2) ** 2)):.4f}; winner log loss "
        f"{a.mean():.4f} to {w2.mean():.4f} (Kalshi {mk.mean():.4f}).")
    safe_out(HERE / "KALSHI.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main(sys.argv[1])
