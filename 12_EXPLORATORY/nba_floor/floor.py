"""W176.3 floor table: ridge offence/defence player effects + role counts, fit on games before each date; lambda chosen on
season 2025 only, held out on 2026. Usage: floor.py  (writes books, predictions and floor_eval.json)"""
import gzip, json, pickle, sys, time
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402
sys.path.insert(0, str(HERE.parents[1] / "src"))
from prediction_market_bot.c1_signal_ingestion.nba_injury_reports import norm_name  # noqa: E402
from prediction_market_bot.nba_engine.floor_state import ROLES  # noqa: E402
from prediction_market_bot.quant.variance import clustered_mean  # noqa: E402

DATA = HERE / "raw"   # untracked cache, inside the exploratory fence
RAW = DATA / "events/raw"
SEASONS = (2023, 2024, 2025, 2026)      # end years; the 2027 files are never opened (seal)
LAMBDAS = (1000, 2000, 4000, 8000)
DECAY, MIN_ROLE_POSS, BASE_K, NFIX = 0.5, 300, 200.0, 8
OFF = [f"off_player_{i}" for i in range(1, 6)]
DEF = [f"def_player_{i}" for i in range(1, 6)]


def read(source, season, cols=None):
    return pd.read_parquet(RAW / source / f"{source}_{season}.parquet", columns=cols)


def load():
    poss, box = [], []
    for s in SEASONS:
        sch = read("schedule", s)
        sch = sch[sch.season_type.isin(["regular-season", "playoffs", "play-in", "nba-cup"])]
        sch = sch[["game_id", "game_date", "home_team_id", "home_team_abbreviation", "away_team_abbreviation"]]
        p = read("possessions", s)
        p = p[p.count_as_possession].merge(sch, on="game_id")
        p["season"] = s
        poss.append(p)
        b = read("player_box", s).merge(sch[["game_id", "game_date"]], on="game_id")
        b["season"] = s
        box.append(b)
    p = pd.concat(poss, ignore_index=True)
    p["game_date"] = p.game_date.astype(str).str[:10]
    p["home_off"] = (p.offense_team_id == p.home_team_id).astype(float)
    b = pd.concat(box, ignore_index=True)
    b["game_date"] = b.game_date.astype(str).str[:10]
    return p.sort_values(["game_date", "game_id", "possession_number"], kind="stable").reset_index(drop=True), b


def roles_from(c, ids_n):
    """c: (n_players, 7) decayed cumulative [off poss, def poss, ast, blk, fg3a, fg3m, fga] -> (n, 3) role flags."""
    off, dfn, ast, blk, a3, m3, fga = c.T
    ok = off + dfn >= 2 * MIN_ROLE_POSS
    out = np.zeros((ids_n, 3))
    if ok.sum() < 20:
        return out
    ar, br = ast / np.maximum(off, 1), blk / np.maximum(dfn, 1)
    share, pct = a3 / np.maximum(fga, 1), m3 / np.maximum(a3, 1)
    league = m3[ok].sum() / max(a3[ok].sum(), 1)
    out[:, 0] = ok & (ar >= np.quantile(ar[ok], 0.8))
    out[:, 1] = ok & (share >= np.median(share[ok])) & ((m3 + 200 * league) / (a3 + 200) >= league)
    out[:, 2] = ok & (br >= np.quantile(br[ok], 0.8))
    return out


def solve(A, b, lam):
    pen = np.full(len(b), float(lam))
    pen[:NFIX] = 1e-6
    return np.linalg.solve(A + np.diag(pen), b)


def design_rows(idx_off, idx_def, home, roles, n):
    """Dense design for one date's rows."""
    m = len(home)
    X = np.zeros((m, NFIX + 2 * n))
    r = np.arange(m)[:, None]
    X[:, 0], X[:, 1] = 1.0, home
    X[:, 2:5] = roles[idx_off].sum(axis=1)
    X[:, 5:8] = roles[idx_def].sum(axis=1)
    X[r, NFIX + idx_off] = 1.0
    X[r, NFIX + n + idx_def] = 1.0
    return X


def to_book(asof, raw, ids, names_all, quantiles=None):
    """The dict floor_state reads, from one date's fit."""
    players = {}
    for j, pid in enumerate(ids):
        players[pid] = dict(off=float(raw["off"][j]), poss=int(raw["poss"][j]), team=raw["team"].get(pid),
                            roles=[r for k, r in enumerate(ROLES) if raw["roles"][j, k]])
        players[pid]["def"] = float(raw["dfn"][j])
    by_name = defaultdict(list)
    for pid, name in names_all.items():
        by_name[norm_name(name)].append(pid)
    return dict(asof=asof, intercept=raw["intercept"], home=raw["home"], role_off=dict(zip(ROLES, raw["role_off"])),
                role_def=dict(zip(ROLES, raw["role_def"])), players=players, names=dict(by_name),
                fives={k: int(v) for k, v in raw["fives"].items()}, net_quantiles=quantiles or [0.0] * 101)


def main(asof=None):
    """No argument: the held-out test and the committed book. ``asof`` (YYYY-MM-DD): write only the book of that date,
    from games before it, to exp_output (floor_state.value_on reads it)."""
    t0 = time.time()
    p, box = load()
    total = len(p)
    p = p.dropna(subset=OFF + DEF).reset_index(drop=True)
    print(f"dropped for a missing player id: {total - len(p)} of {total}", flush=True)
    p[OFF + DEF] = p[OFF + DEF].astype(np.int64)     # some seasons store the ids as floats
    ids = np.unique(p[OFF + DEF].to_numpy())
    n = len(ids)
    io = np.searchsorted(ids, p[OFF].to_numpy())
    idf = np.searchsorted(ids, p[DEF].to_numpy())
    y = p.points.to_numpy(float)
    home = p.home_off.to_numpy()
    season = p.season.to_numpy()
    print(f"possessions {len(p)} players {n} games {p.game_id.nunique()}", flush=True)

    # names, teams and box counts per date
    names, team_of = {}, {}
    box = box[box.person_id.isin(ids)]
    box_day = {d: g for d, g in box.groupby("game_date")}
    # season starters: started most of the team's earlier games this season (a "start" = position listed in the box)
    box["start"] = box.position.fillna("").astype(str).str.strip() != ""
    off_team, off_ab = p.offense_team_id.to_numpy(), None
    A = np.zeros((NFIX + 2 * n, NFIX + 2 * n))
    b = np.zeros(NFIX + 2 * n)
    counts = np.zeros((n, 7))
    fives = defaultdict(int)
    days = p.game_date.to_numpy()
    starts_of = np.flatnonzero(np.r_[True, days[1:] != days[:-1]])
    ends = np.r_[starts_of[1:], len(p)]

    sse = {lam: 0.0 for lam in LAMBDAS}
    lam = None
    preds, books = [], {}
    team_off, team_def, league = defaultdict(lambda: [0.0, 0]), defaultdict(lambda: [0.0, 0]), [0.0, 0]
    home_pts = [[0.0, 0], [0.0, 0]]
    started, team_games = defaultdict(int), defaultdict(int)
    seen_net = []
    cur_season = None
    for i0, i1 in zip(starts_of, ends):
        day, s = days[i0], int(season[i0])
        sl = slice(i0, i1)
        if asof and str(day)[:10] >= asof:
            p, io, idf, home = p.iloc[:i0], io[:i0], idf[:i0], home[:i0]
            break
        if s != cur_season:
            if cur_season is not None:
                A *= DECAY; b *= DECAY; counts *= DECAY
            cur_season = s
            team_off.clear(); team_def.clear(); started.clear(); team_games.clear()
            prior_league = league[0] / league[1] if league[1] else 1.12
            league = [prior_league * 2000, 2000]
        roles = roles_from(counts, n)
        Xd = design_rows(io[sl], idf[sl], home[sl], roles, n)
        if s == 2025:
            for k in LAMBDAS:
                sse[k] += float(((y[sl] - Xd @ solve(A, b, k)) ** 2).sum())
        if s == 2026:
            if lam is None:
                lam = min(sse, key=sse.get)
                print("lambda", lam, {k: round(v, 1) for k, v in sse.items()}, flush=True)
            beta = solve(A, b, lam)
            pm = Xd @ beta
            lg = league[0] / league[1]
            hadv = (home_pts[1][0] / home_pts[1][1] - home_pts[0][0] / home_pts[0][1]) if home_pts[0][1] else 0.0
            o_t, d_t = off_team[sl], np.where(home[sl] == 1, -1, 0)
            dteam = [None] * (i1 - i0)
            sub = p.iloc[sl]
            opp = np.where(sub.offense_team_id == sub.home_team_id,
                           sub.away_team_abbreviation, sub.home_team_abbreviation)
            own = np.where(sub.offense_team_id == sub.home_team_id,
                           sub.home_team_abbreviation, sub.away_team_abbreviation)
            shr = lambda v: (v[0] + BASE_K * lg) / (v[1] + BASE_K)
            base = np.array([shr(team_off[o]) + shr(team_def[d]) - lg + hadv * (h - 0.5)
                             for o, d, h in zip(own, opp, home[sl])])
            is_starter = lambda pid, t: team_games[t] > 0 and started[(pid, t)] * 2 > team_games[t]
            nst = [sum(is_starter(ids[j], o) for j in ro) + sum(is_starter(ids[j], d) for j in rd)
                   for o, d, ro, rd in zip(own, opp, io[sl], idf[sl])]
            margin = sub.margin_at_change.to_numpy()
            preds.append(pd.DataFrame(dict(
                game_id=sub.game_id.to_numpy(), date=day, period=sub.period.to_numpy(),
                secs=sub.start_seconds_remaining.to_numpy(), margin=margin, y=y[sl], model=pm, base=base, starters=nst)))
            books[day] = dict(intercept=float(beta[0]), home=float(beta[1]), role_off=beta[2:5].tolist(),
                              role_def=beta[5:8].tolist(), off=beta[NFIX:NFIX + n].astype("float32"),
                              dfn=beta[NFIX + n:].astype("float32"), roles=roles.astype("int8"),
                              poss=((counts[:, 0] + counts[:, 1])).astype("float32"), team=dict(team_of),
                              names=dict(names), fives={k: v for k, v in fives.items() if v >= 100})
        # ---- absorb the day
        A += Xd.T @ Xd
        b += Xd.T @ y[sl]
        np.add.at(counts[:, 0], io[sl].ravel(), 1)
        np.add.at(counts[:, 1], idf[sl].ravel(), 1)
        sub = p.iloc[sl]
        for o, d, ro in zip(np.where(sub.offense_team_id == sub.home_team_id, sub.home_team_abbreviation, sub.away_team_abbreviation),
                            np.where(sub.offense_team_id == sub.home_team_id, sub.away_team_abbreviation, sub.home_team_abbreviation),
                            range(len(sub))):
            v = y[i0 + ro]
            team_off[o][0] += v; team_off[o][1] += 1; team_def[d][0] += v; team_def[d][1] += 1
            league[0] += v; league[1] += 1
            h = int(home[i0 + ro]); home_pts[h][0] += v; home_pts[h][1] += 1
        for row in io[sl]:
            fives["-".join(str(v) for v in sorted(ids[row]))] += 1
        g = box_day.get(day)
        if g is not None:
            for r in g.itertuples():
                j = int(np.searchsorted(ids, r.person_id))
                counts[j, 2:] += np.nan_to_num([r.assists, r.blocks, r.three_pointers_attempted,
                                                r.three_pointers_made, r.field_goals_attempted])
                names[str(r.person_id)] = f"{r.first_name} {r.family_name}"
                team_of[str(r.person_id)] = r.team_tricode
                if isinstance(r.minutes, str) and r.minutes:
                    if str(r.position or "").strip():
                        started[(r.person_id, r.team_tricode)] += 1
            for _, t in g[["game_id", "team_tricode"]].drop_duplicates().itertuples(index=False):
                team_games[t] += 1

    # the committed book: everything through 2025-26, with the spread of floors seen before it for the rank
    roles = roles_from(counts, n)
    lam = lam or (min(sse, key=sse.get) if any(sse.values()) else 2000)
    beta = solve(A, b, lam)
    final = dict(intercept=float(beta[0]), home=float(beta[1]), role_off=beta[2:5].tolist(), role_def=beta[5:8].tolist(),
                 off=beta[NFIX:NFIX + n], dfn=beta[NFIX + n:], roles=roles, poss=counts[:, 0] + counts[:, 1],
                 team=team_of, fives={k: v for k, v in fives.items() if v >= 100})
    ro, rd = np.array(final["role_off"]), np.array(final["role_def"])
    ov = beta[NFIX:NFIX + n] + roles @ ro
    dv = beta[NFIX + n:] + roles @ rd
    h = np.where(home[:, None] == 1, io, idf)               # home five and away five of every possession seen
    a = np.where(home[:, None] == 1, idf, io)
    net = 100 * (beta[1] + ov[h].sum(1) + dv[a].sum(1) - ov[a].sum(1) - dv[h].sum(1))
    book = to_book(asof or "2026-07-01", final, [str(i) for i in ids], names, [round(float(v), 3) for v in np.quantile(net, np.linspace(0, 1, 101))])
    (HERE / "data").mkdir(exist_ok=True)
    with gzip.open(safe_out(DATA / f"book_{asof}.json.gz" if asof else HERE / "data/book_2026-07-01.json.gz"), "wt") as f:
        json.dump(book, f, separators=(",", ":"))
    if asof:
        return
    pred = pd.concat(preds, ignore_index=True)
    pred.to_parquet(safe_out(DATA / "pred_2026.parquet"))
    with open(safe_out(DATA / "books_2026.pkl"), "wb") as f:
        pickle.dump(dict(ids=[str(i) for i in ids], lam=lam, books=books), f)

    last4 = (pred.period >= 4) & (pred.secs <= 300) & (pred.margin.abs() <= 5)
    cuts = {"all": pred.period > 0, "Q4": pred.period == 4, "last 5 min within 5": last4,
            "6 or fewer season starters of ten": pred.starters <= 6, "7 or more": pred.starters >= 7}
    out = {"lambda": lam, "sse_2025": sse, "cuts": {}}
    for name, m in cuts.items():
        d = pred[m]
        diff = (d.y - d.base) ** 2 - (d.y - d.model) ** 2
        c = clustered_mean(diff.to_numpy(), d.game_id.to_numpy(), level=0.90)
        # calibration slope: of the points the floor says and the team average does not, how many arrive
        x = (d.model - d.base).to_numpy()
        slope = float(np.sum((x - x.mean()) * (d.y - d.base)) / np.sum((x - x.mean()) ** 2))
        out["cuts"][name] = dict(rows=int(len(d)), games=int(c["n_clusters"]), mse_gain=c["mean"], lo=c["lo"], hi=c["hi"],
                                 gain_pct=100 * c["mean"] / float(((d.y - d.base) ** 2).mean()), slope=slope,
                                 sd_of_disagreement_pts100=float(100 * x.std()))
    json.dump(out, open(safe_out(HERE / "floor_eval.json"), "w"), indent=1)
    print(json.dumps(out["cuts"], indent=1), f"\nminutes {(time.time() - t0) / 60:.1f}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
