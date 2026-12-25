"""W179.6 study: load nflverse, grade today's player model, fit the usage model on 2021-24, judge 2025 and 2026 (before 11-01), build the
weekly table. Run with -I (the inputs are downloaded files):

    python3.11 -I 12_EXPLORATORY/nfl_player_179/study.py <data_dir> [fit|grade|hashes|sheet:2026:17:BAL:CIN ...]
"""
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))

import numpy as np
import pandas as pd
from scipy.optimize import nnls

sys.path.insert(0, str(ROOT / "12_EXPLORATORY"))
from _fence import safe_out  # noqa: E402
from prediction_market_bot.nfl_engine import player_layer as PL
from prediction_market_bot.nfl_engine import player_usage as PU

DATA = Path(sys.argv[1]) if len(sys.argv) > 1 else Path()
YEARS = range(2021, 2027)
TRAIN = (2021, 2022, 2023, 2024)
CUT = "2026-11-01"                      # nothing on or after this date is used to fit, choose or judge
SHARES = ("tshare", "cshare", "xshare")
SUMS = ("tgt", "rec", "recyd", "air", "car", "rushyd", "att", "passyd")
MAIN = ("rec", "recyd", "rushyd", "passyd")
ALL_STATS = ("tgt", "rec", "recyd", "car", "rushyd", "att", "passyd", "td")
ADOT_EDGES = [5.0, 8.0, 11.0]


def read(name, **kw):
    return pd.read_csv(DATA / name, low_memory=False, **kw)


def yl_bin(y):
    return np.digitize(y, [2.5, 5.5, 10.5, 20.5, 40.5])


# ---------------------------------------------------------------- data
def load():
    stats = pd.concat([read(f"stats_player_week_{y}.csv") for y in YEARS], ignore_index=True)
    stats = stats[stats.season_type == "REG"].copy()
    stats["code"] = stats.player_name.map(PL.norm_code)
    games = read("games.csv")
    games = games[games.season.isin(YEARS) & (games.game_type == "REG")].copy()
    snaps = pd.concat([read(f"snap_counts_{y}.csv") for y in YEARS], ignore_index=True)
    snaps = snaps[(snaps.game_type == "REG") & (snaps.offense_snaps >= 1)]
    ids = read("players.csv")[["gsis_id", "pfr_id", "display_name", "position", "position_group"]]
    snaps = snaps.merge(ids.dropna(subset=["pfr_id", "gsis_id"]).drop_duplicates("pfr_id"), left_on="pfr_player_id", right_on="pfr_id",
                        how="inner", suffixes=("_snap", ""))
    snaps["pos"] = np.where(snaps.position == "FB", "FB", snaps.position_group)
    snaps = snaps[snaps.pos.isin(PU.SKILL)]
    inj = pd.concat([read(f"injuries_{y}.csv") for y in YEARS], ignore_index=True)
    inj = inj[inj.game_type == "REG"]
    report = {}
    for r in inj.itertuples():
        report.setdefault((r.season, r.week, r.team), {})[r.gsis_id] = str(r.report_status)

    cols = ["game_id", "season_type", "posteam", "yardline_100", "air_yards", "rush_attempt", "pass_attempt", "sack", "touchdown",
            "receiver_player_id", "rusher_player_id", "two_point_attempt"]
    pbp = pd.concat([read(f"pbp_{y}.csv.gz", usecols=cols) for y in YEARS], ignore_index=True)
    pbp = pbp[(pbp.season_type == "REG") & (pbp.two_point_attempt != 1) & pbp.yardline_100.notna()]
    tg = pbp[(pbp.pass_attempt == 1) & (pbp.sack != 1) & pbp.receiver_player_id.notna()].copy()
    tg["pid"], tg["bin"] = tg.receiver_player_id, "t" + pd.Series(yl_bin(tg.yardline_100), index=tg.index).astype(str)
    tg["bin"] += np.where(tg.air_yards >= tg.yardline_100, "e", "")
    ru = pbp[(pbp.rush_attempt == 1) & pbp.rusher_player_id.notna()].copy()
    ru["pid"], ru["bin"] = ru.rusher_player_id, "r" + pd.Series(yl_bin(ru.yardline_100), index=ru.index).astype(str)
    ch = pd.concat([tg, ru])[["game_id", "posteam", "pid", "bin", "touchdown"]]
    ch["season"] = ch.game_id.str[:4].astype(int)
    rate = ch[ch.season.isin(TRAIN)].groupby("bin").touchdown.mean()
    ch["x"] = ch["bin"].map(rate).fillna(0.0)
    xtd = ch.groupby(["game_id", "pid"]).x.sum()

    g = snaps[["game_id", "season", "week", "team", "gsis_id", "display_name", "pos", "offense_pct"]].rename(
        columns={"gsis_id": "pid", "offense_pct": "snap", "display_name": "name"})
    st = stats[["season", "week", "player_id", "targets", "receptions", "receiving_yards", "receiving_air_yards", "carries",
                "rushing_yards", "attempts", "passing_yards", "rushing_tds", "receiving_tds"]].rename(columns={
                    "player_id": "pid", "targets": "tgt", "receptions": "rec", "receiving_yards": "recyd", "receiving_air_yards": "air",
                    "carries": "car", "rushing_yards": "rushyd", "attempts": "att", "passing_yards": "passyd"})
    g = g.merge(st, on=["season", "week", "pid"], how="left")
    for k in SUMS + ("rushing_tds", "receiving_tds"):
        g[k] = g[k].fillna(0.0)
    g["td"] = g.rushing_tds + g.receiving_tds
    g["xtd"] = [float(xtd.get((a, b), 0.0)) for a, b in zip(g.game_id, g.pid)]
    team = stats.groupby(["season", "week", "team"])[["targets", "receptions", "carries", "attempts", "rushing_tds", "receiving_tds"]].sum()
    team["td"] = team.rushing_tds + team.receiving_tds
    txtd = ch.groupby(["game_id", "posteam"]).x.sum()

    tg_rows = []
    for r in games.itertuples():
        for t, home in ((r.home_team, 1), (r.away_team, 0)):
            key = (r.season, r.week, t)
            margin = float(r.spread_line) * (1 if home else -1) if pd.notna(r.spread_line) else 0.0
            total = float(r.total_line) if pd.notna(r.total_line) else 44.0
            row = dict(season=r.season, week=r.week, team=t, game_id=r.game_id, date=r.gameday, margin=margin, total=total,
                       starter=r.home_qb_id if home else r.away_qb_id, done=key in team.index)
            if row["done"]:
                v = team.loc[key]
                row.update(targets=float(v.targets), receptions=float(v.receptions), carries=float(v.carries),
                           attempts=float(v.attempts), td=float(v.td), xtd=float(txtd.get((r.game_id, t), 0.0)))
            tg_rows.append(row)
    T = pd.DataFrame(tg_rows).sort_values(["season", "week", "team"]).reset_index(drop=True)
    # team recency volume, from games strictly before
    for k in ("targets", "receptions", "carries", "attempts", "td"):
        base, hist, col = float(T[T.season == 2021][k].mean()), {}, []
        for r in T.itertuples():
            h = hist.setdefault(r.team, [])
            w = [0.5 ** ((len(h) - 1 - i) / 6.0) for i in range(len(h))]
            col.append((sum(a * b for a, b in zip(w, h)) + 3 * base) / (sum(w) + 3))
            if r.done:
                h.append(getattr(r, k))
        T["pre_" + k] = col

    totals = {(r.season, r.week, r.team): (r.targets, r.carries, r.xtd) for r in T[T.done].itertuples()}
    g = g[[(a, b, c) in totals for a, b, c in zip(g.season, g.week, g.team)]].copy()
    den = np.array([totals[(a, b, c)] for a, b, c in zip(g.season, g.week, g.team)])
    g["tshare"] = g.tgt / np.maximum(den[:, 0], 1)
    g["cshare"] = g.car / np.maximum(den[:, 1], 1)
    g["xshare"] = g.xtd / np.maximum(den[:, 2], 0.5)
    g["idx"] = g.season * 18 + g.week
    return stats, T, g.sort_values(["pid", "idx"]).reset_index(drop=True), report


# ---------------------------------------------------------------- team-weeks: who could play, from games strictly before
def team_weeks(T, g, report):
    """One entry per team-game: candidates (last on-field game was for this team, within 8 weeks) with history, out set, actuals."""
    hist = {p: d.to_dict("records") for p, d in g.groupby("pid", sort=False)}
    played = {(r.season, r.week, r.team, r.pid) for r in g.itertuples()}
    weeks_of = {t: sorted(d.season * 18 + d.week) for t, d in T[T.done].groupby("team")}
    by_idx = {}
    for r in g.itertuples():
        by_idx.setdefault(r.idx, []).append((r.pid, r.team))
    last_team, out, at = {}, [], {}
    ptr = {p: 0 for p in hist}
    seen = sorted(by_idx)
    j = 0
    for r in T.itertuples():
        now = r.season * 18 + r.week
        while j < len(seen) and seen[j] < now:
            for pid, team in by_idx[seen[j]]:
                if pid in last_team:
                    at[last_team[pid]].discard(pid)
                last_team[pid] = team
                at.setdefault(team, set()).add(pid)
                ptr[pid] += 1
            j += 1
        rep = report.get((r.season, r.week, r.team))
        if rep is None:          # a week whose report is not out yet: the latest status on file, never "off the report, so gone"
            older = [w for w in range(r.week - 1, max(r.week - 3, 0), -1) if (r.season, w, r.team) in report]
            rep = report[(r.season, older[0], r.team)] if older and not r.done else {}
        prior = [w for w in weeks_of.get(r.team, []) if w < now]
        recent = prior[-8:]
        cand = []
        for pid in sorted(at.get(r.team, ())):
            h = hist[pid][:ptr[pid]]
            if not h or now - h[-1]["idx"] > 8:
                continue
            missed = sum(w > h[-1]["idx"] for w in prior)
            mine = {x["idx"] for x in h}
            wt = [0.5 ** ((len(recent) - 1 - i) / 3.0) for i in range(len(recent))]
            fresh = sum(a for a, w in zip(wt, recent) if w in mine) / sum(wt) if recent else 0.0
            # listed Out / Doubtful, or gone two games and no longer on the weekly report (reserve, cut): not available
            is_out = rep.get(pid) in ("Out", "Doubtful") or (missed >= 2 and pid not in rep)
            cand.append(dict(pid=pid, pos=h[-1]["pos"], name=h[-1]["name"], hist=h, fresh=fresh, out=is_out,
                             listed=rep.get(pid) in ("Out", "Doubtful"), played=(r.season, r.week, r.team, pid) in played))
        out.append(dict(season=r.season, week=r.week, team=r.team, game_id=r.game_id, date=r.date, row=r, cand=cand))
    return out


def actual_map(g):
    return {(r.season, r.week, r.team, r.pid): r for r in g.itertuples()}


# ---------------------------------------------------------------- volume
def design(T, key, script=True):
    pre = T["pre_" + key].to_numpy()
    one = np.ones(len(T))
    if not script:
        return np.column_stack([one, pre])
    return np.column_stack([one, T.margin, T.total, pre])


def fit_volume(T, seasons, script=True):
    m = T.done & T.season.isin(seasons)
    res = {}
    for k in ("targets", "receptions", "carries", "attempts", "td"):
        res[k] = np.linalg.lstsq(design(T[m], k, script), T[m][k].to_numpy(float), rcond=None)[0].tolist()
    return res


def volume(T, coefs, script=True):
    return {k: dict(zip(zip(T.season, T.week, T.team), np.maximum(design(T, k, script) @ np.array(c), 0.1))) for k, c in coefs.items()}


# ---------------------------------------------------------------- shares and efficiency
def summaries(TW, H, seasons):
    P = dict(h_share=H["h_share"], h_eff=H["h_eff"], beta_snap=H["beta_snap"])
    res = []
    for tw in TW:
        if tw["season"] not in seasons:
            continue
        players = [dict(pid=c["pid"], pos=c["pos"], fresh=c["fresh"], s=PU.summarise(c["hist"][-30:], P), out=c["out"]) for c in tw["cand"]]
        PU.rank_roles(players)
        res.append((tw, players))
    return res


def constants(S, A, seasons):
    """Priors and efficiency constants from the training seasons only."""
    rows = [(p, A[(tw["season"], tw["week"], tw["team"], p["pid"])]) for tw, ps in S if tw["season"] in seasons for p in ps
            if (tw["season"], tw["week"], tw["team"], p["pid"]) in A]
    d = pd.DataFrame([dict(pos=p["pos"], role=p["role"], **{k: getattr(a, k) for k in SHARES + SUMS},
                           adot=p["s"]["sums"]["air"] / max(p["s"]["sums"]["tgt"], 1e-9)) for p, a in rows])
    P = dict(adot_edges=ADOT_EDGES)
    P["role_prior"] = {r: {k: float(v[k].mean()) for k in SHARES} for r, v in d.groupby("role")}
    P["pos_adot"], P["depth_prior"], P["pos_ypc"] = {}, {}, {}
    d["bin"] = [PU.adot_bin(a, P) for a in d.adot]
    for pos in PU.SKILL:
        v = d[d.pos == pos]
        P["pos_adot"][pos] = float(v.air.sum() / max(v.tgt.sum(), 1))
        P["pos_ypc"][pos] = float(v.rushyd.sum() / max(v.car.sum(), 1))
        P["depth_prior"][pos] = []
        for b in range(len(ADOT_EDGES) + 1):
            x = v[v["bin"] == b]
            if x.rec.sum() < 100:
                x = v
            P["depth_prior"][pos].append(dict(catch=float(x.rec.sum() / max(x.tgt.sum(), 1)), ypr=float(x.recyd.sum() / max(x.rec.sum(), 1))))
    P["ypa"] = float(d.passyd.sum() / d.att.sum())
    P["catch_all"] = float(d.rec.sum() / d.tgt.sum())
    return P


def fit_moves(S, A, P, H, seasons):
    """Non-negative least squares of (actual share - base share) on the share vacated at each position, by teammate role / position."""
    data = {(v, k): [] for v in ("role", "prop") for k in ("tshare", "cshare")}
    other = {k: [] for k in SHARES}
    for tw, ps in S:
        if tw["season"] not in seasons:
            continue
        base = {p["pid"]: PU.shares(p, dict(P, k_share=H["k_share"])) for p in ps}
        present = [p for p in ps if not p["out"]]
        acts = {p["pid"]: A.get((tw["season"], tw["week"], tw["team"], p["pid"])) for p in present}
        for k in SHARES:
            other[k].append(1.0 - sum(getattr(a, k) for p, a in zip(present, acts.values()) if a is not None and (p["pos"] != "QB" or k != "tshare")))
        for k in ("tshare", "cshare"):
            vac, group = {}, {}
            for p in ps:
                if p["out"]:
                    vac[p["pos"]] = vac.get(p["pos"], 0.0) + base[p["pid"]][k] * p["fresh"]
            for p in present:
                group[p["pos"]] = group.get(p["pos"], 0.0) + base[p["pid"]][k]
            for p in present:
                a = acts[p["pid"]]
                if a is None:
                    continue
                y = getattr(a, k) - base[p["pid"]][k]
                x = [vac.get(q, 0.0) for q in PU.SKILL]
                part = base[p["pid"]][k] / group[p["pos"]] if group[p["pos"]] > 0 else 0.0
                data[("role", k)].append((p["role"], x, y))
                data[("prop", k)].append((p["pos"], [part * v for v in x], y))
    lam = {v: {k: {a: {} for a in PU.SKILL} for k in ("tshare", "cshare")} for v in ("role", "prop")}
    for (variant, k), rows in data.items():
        for group in sorted({r[0] for r in rows}):
            X = np.array([r[1] for r in rows if r[0] == group])
            y = np.array([r[2] for r in rows if r[0] == group])
            X1 = np.column_stack([X, np.ones(len(X)), -np.ones(len(X))])     # the two signed columns are a free intercept (usual drift)
            coef = nnls(X1, y)[0]
            for i, a in enumerate(PU.SKILL):
                lam[variant][k][a][group] = float(min(coef[i], 1.0))
    return lam, {k: float(np.clip(np.mean(v), 0.0, 0.5)) for k, v in other.items()}


def predict(S, A, P, vol, seasons):
    """One row per graded player-game: expected and actual for every stat."""
    res = []
    for tw, ps in S:
        if tw["season"] not in seasons:
            continue
        key = (tw["season"], tw["week"], tw["team"])
        players = [dict(p) for p in ps]
        out_ids = {p["pid"] for p in players if p["out"]}
        for p in PU.team_estimate(players, out_ids, P, P["variant"]):
            a = A.get(key + (p["pid"],))
            if a is None:
                continue
            e, sh = p["eff"], p["sh"]
            tgt, car = sh["tshare"] * vol["targets"][key], sh["cshare"] * vol["carries"][key]
            att = vol["attempts"][key] * 0.97 if p["pid"] == tw["row"].starter else 0.0
            lam = sh["xshare"] * vol["td"][key]
            res.append((tw["season"], tw["week"], tw["team"], p["pid"], tw["game_id"],
                        tgt, tgt * e["catch"], tgt * e["catch"] * e["ypr"], car, car * e["ypc"], att, att * e["ypa"], lam))
    return pd.DataFrame(res, columns=["season", "week", "team", "pid", "game_id"] + ["new_" + s for s in ALL_STATS])


# ---------------------------------------------------------------- today's model
OLD_STAT = dict(rec="REC", recyd="RECYDS", car="RSHATT", rushyd="RSHYDS", att="PASSATT", passyd="PASSYDS", td="TD")


def old_table(stats, g, T, report):
    """The graded population (the old roster would price the player) with the old model's expectation before each game."""
    layer = PL.load_frozen(ROOT / "models")
    d = PL.add_usage(PL.add_rates(stats, layer.priors))
    hist = {}
    for r in d.sort_values(["player_id", "season", "week"]).itertuples():
        h = hist.setdefault(r.player_id, ([], []))
        h[0].append(r.season * 18 + r.week)
        h[1].append((r.team, {k: getattr(r, "post_" + v) for k, v in OLD_STAT.items()}, r.post_u_targets, r.n_prior + 1))
    info = {(r.season, r.week, r.team): r for r in T.itertuples()}
    carried = {}
    res = []
    for r in g.sort_values(["pid", "idx"]).itertuples():
        had_carry = carried.get(r.pid, 0.0)
        carried[r.pid] = had_carry + r.car
        if r.pid not in hist:
            continue
        i = int(np.searchsorted(hist[r.pid][0], r.idx)) - 1
        if i < 0:
            continue
        team, rates, utgt, n = hist[r.pid][1][i]
        t = info[(r.season, r.week, r.team)]
        status = report.get((r.season, r.week, r.team), {}).get(r.pid)
        if team != r.team or n < PL.MIN_PRIOR or r.idx - hist[r.pid][0][i] > PL.MAX_WEEKS_STALE or status in ("Out", "Doubtful"):
            continue
        if t.date >= CUT:
            continue
        res.append(dict(season=r.season, week=r.week, team=r.team, pid=r.pid, name=r.name, pos=r.pos, starter=r.pid == t.starter,
                        carried=had_carry > 0, old_tgt=utgt, **{"old_" + k: v for k, v in rates.items()},
                        **{"act_" + s: getattr(r, s) for s in ALL_STATS}))
    return pd.DataFrame(res)


def in_scope(d, stat):
    """Rows a stat is graded on."""
    if stat in ("tgt", "rec", "recyd"):
        return d.pos.isin(("WR", "TE", "RB", "FB"))
    if stat in ("car", "rushyd"):
        return d.pos.isin(("RB", "FB", "QB")) | ((d.pos == "WR") & d.carried)
    if stat in ("att", "passyd"):
        return d.starter
    return d.pos != "QB"


def sq(d, col, stat):
    m = in_scope(d, stat)
    return float(((d[col + stat][m] - d["act_" + stat][m]) ** 2).mean())


# ---------------------------------------------------------------- the weekly table and the game sheet
def yard_dist(column, flag):
    """The distribution of one play's gain (training seasons): the reference the tap's shares are tilted against."""
    x = pd.concat([read(f"pbp_{y}.csv.gz", usecols=["season_type", column, flag, "two_point_attempt"]) for y in TRAIN])
    y = x[(x.season_type == "REG") & (x[flag] == 1) & (x.two_point_attempt != 1)][column].dropna().to_numpy(float)
    edges = [2.5, 5.5, 8.5, 12.5, 18.5, 28.5]
    b = np.searchsorted(edges, y)
    return dict(edges=edges, mids=[float(y[b == k].mean()) for k in range(len(edges) + 1)],
                probs=[float((b == k).mean()) for k in range(len(edges) + 1)])


def build_table(F, stats, season, week):
    """One row per candidate for the week to be played, from games strictly before it, with that week's injury report."""
    P = dict(json.loads((HERE / "params.json").read_text())["params"])
    P["catch_all"] = F.parts(P, TRAIN)["catch_all"]
    pbp_yards = dict(rec=("receiving_yards", "complete_pass"), rush=("rushing_yards", "rush_attempt"))
    P["yards"] = {k: yard_dist(*v) for k, v in pbp_yards.items()}
    layer = PL.load_frozen(ROOT / "models")
    before = stats[(stats.season * 18 + stats.week) < season * 18 + week]
    last = PL.add_rates(before, layer.priors).sort_values(["player_id", "season", "week"]).groupby("player_id").tail(1)
    base_rate = {r["player_id"]: {s: float(r["post_" + s]) for s in ("REC", "RSHATT")} for _, r in last.iterrows()}
    code = dict(zip(last.player_id, last.code))
    T = F.T
    teams, names = {}, {}
    for tw, ps in summaries(F.TW, P, (season,)):
        if tw["week"] != week:
            continue
        cand = {c["pid"]: c for c in tw["cand"]}
        players = [dict(p) for p in ps]
        out_ids = {p["pid"] for p in players if p["out"]}
        PU.team_estimate(players, out_ids, P, "none", scale=False)       # fills role, base
        rows = []
        for p in players:
            e = PU.efficiency(p, P)
            rows.append(dict(pid=p["pid"], code=code.get(p["pid"], PL.norm_code(cand[p["pid"]]["name"])), out=p["pid"] in out_ids,
                             pos=p["pos"], role=p["role"], fresh=round(p["fresh"], 4), base={k: round(v, 5) for k, v in p["base"].items()},
                             base_rate={k: round(v, 4) for k, v in base_rate.get(p["pid"], {"REC": 0.0, "RSHATT": 0.0}).items()},
                             catch=round(e["catch"], 4), ypr=round(e["ypr"], 3), ypc=round(e["ypc"], 3), starter=p["pid"] == tw["row"].starter))
            names[p["pid"]] = dict(name=cand[p["pid"]]["name"], snap_last=p["s"]["snap_last"], snap=p["s"]["snap"], adot=e["adot"],
                                   games=len(cand[p["pid"]]["hist"]))
        teams[tw["team"]] = rows
    if not any(r["starter"] for rows in teams.values() for r in rows):
        print("note: games.csv names no starting QB for this week; the old highest-attempts rule picks the passer")
    table = dict(season=season, week=week, params={k: P[k] for k in ("variant", "scale", "lam", "other", "catch_all", "yards")}, teams=teams)
    safe_out(PU.TABLE_DIR / f"usage_{season}.json").write_text(json.dumps(table, separators=(",", ":")))
    print("table", season, week, len(teams), "teams", (PU.TABLE_DIR / f"usage_{season}.json").stat().st_size, "bytes")
    return names


def sheet(F, stats, season, week, away, home):
    """One game through the real draws path, switch off then on: every player, old number, new number, why."""
    import os
    from datetime import datetime, timezone
    from prediction_market_bot.nfl_engine import board_v3 as B3
    from prediction_market_bot.nfl_engine import draws_adapter as DA
    from prediction_market_bot.nfl_engine.weather_factor import WeatherContext
    names = build_table(F, stats, season, week)
    table = PU.load_table(season)
    layer = PL.load_frozen(ROOT / "models")
    weeks = stats.rename(columns={})
    roster = DA.roster_asof(layer, weeks, season, week)
    g = read("games.csv")
    g = g[(g.season == season) & (g.week == week) & (g.away_team == away) & (g.home_team == home)].iloc[0]
    cond = B3.GameConditions(WeatherContext(source="none"))
    out = {}
    for on in ("0", "1"):
        os.environ[PU.SWITCH] = on
        out[on] = DA.nfl_game_draws(cond, float(g.spread_line), float(g.total_line), home, away, roster, "sheet",
                                    datetime(2026, 12, 25, tzinfo=timezone.utc), n=20000, contract_cls=dict)
    os.environ.pop(PU.SWITCH)
    rows = {r["pid"]: (t, r) for t in (away, home) for r in table["teams"][t]}
    side = {away: "away", home: "home"}
    lines = [f"# {away} at {home}, {season} week {week} ({g.gameday}). Home line {g.spread_line:+g}, total {g.total_line:g}.", "",
             f"Old = today's draws. New = `{PU.SWITCH}=1` ({out['1']['model_id']}). Expected values from 20,000 draws of the same game.",
             "Injury status: that week's report, or the latest one on file when the week's is not out yet (timing unproven).", ""]
    stat_names = (("PASSYDS", "pass yds"), ("REC", "catches"), ("RECYDS", "rec yds"), ("RSHATT", "carries"), ("RSHYDS", "rush yds"),
                  ("TD", "TD chance"))
    for team in (away, home):
        lines += [f"## {team}", "", "| player | role | " + " | ".join(n for _, n in stat_names) + " | why |",
                  "|---|---|" + "---|" * len(stat_names) + "---|"]
        listed = sorted(table["teams"][team], key=lambda r: -(r["base"]["tshare"] + r["base"]["cshare"] + (r["pos"] == "QB")))
        for r in listed:
            pid, cells = r["pid"], []
            for stat, _ in stat_names:
                vals = []
                for on in ("0", "1"):
                    a = out[on]["players"].get((side[team], pid, stat))
                    vals.append("-" if a is None else f"{(a > 0).mean():.0%}" if stat == "TD" else f"{a.mean():.1f}")
                cells.append("-" if vals == ["-", "-"] else f"{vals[0]} → {vals[1]}")
            if all(c == "-" for c in cells):
                continue
            unpriced = all(c == "-" or c.endswith("→ -") for c in cells)
            info = names[pid]
            why = []
            if r["out"]:
                why.append("ruled out: share goes to teammates")
            elif unpriced:
                why.append("not one of the 8 players priced on the new shares")
            elif info["games"] < 3:
                why.append("fewer than 3 games: not priced by either")
            else:
                why.append(f"{info['snap_last']:.0%} of snaps last game ({info['snap']:.0%} recent)")
                if r["base"]["tshare"] >= 0.05:
                    why.append(f"{r['base']['tshare']:.0%} of targets, {round(info['adot']) + 0} yds downfield, catches {r['catch']:.0%} for {r['ypr']:.1f}")
                if r["base"]["cshare"] >= 0.05:
                    why.append(f"{r['base']['cshare']:.0%} of carries at {r['ypc']:.1f}")
                gone = [names[q['pid']]['name'] for q in table['teams'][team] if q['out'] and q['pos'] == r['pos'] and
                        q['base']['tshare'] + q['base']['cshare'] > 0.08]
                if gone and r["pos"] != "QB":
                    why.append("gains from " + ", ".join(gone) + " out")
            lines.append(f"| {info['name']} | {r['role']} | " + " | ".join(cells) + " | " + "; ".join(why) + " |")
        lines.append("")
    safe_out(HERE / "GAME_SHEET.md").write_text("\n".join(lines))
    print("\n".join(lines))


# ---------------------------------------------------------------- fit: leave one training season out
GRID = dict(h_share=[1.5, 2.5, 4.0, 6.0], beta_snap=[0.0, 0.25, 0.5], k_share=[0.25, 1.0, 3.0], variant=["role", "prop", "none"],
            scale=[False, True], h_eff=[8.0, 20.0, None], k_catch=[15.0, 40.0, 100.0], k_ypr=[10.0, 30.0, 80.0], k_ypc=[40.0, 120.0, 300.0],
            k_ypa=[150.0, 500.0], k_adot=[10.0, 30.0])
START = dict(h_share=4.0, beta_snap=0.0, k_share=1.0, variant="none", scale=False, h_eff=20.0, k_catch=40.0, k_ypr=30.0, k_ypc=120.0,
             k_ypa=300.0, k_adot=15.0)
TARGETS_OF = dict(h_share=("tgt", "car"), beta_snap=("tgt", "car"), k_share=("tgt", "car"), variant=("tgt", "car"), scale=("tgt", "car"),
                  h_eff=("recyd", "rushyd"), k_catch=("rec",), k_ypr=("recyd",), k_ypc=("rushyd",), k_ypa=("passyd",), k_adot=("recyd",))


class Fit:
    def __init__(self, stats, T, g, report, TW, A, base):
        self.T, self.TW, self.A, self.base = T, TW, A, base
        self.cache = {}

    def parts(self, H, seasons):
        key = (H["h_share"], H["beta_snap"], H["h_eff"], H["k_share"], seasons)
        if key not in self.cache:
            S = self.summ(H)
            P = constants(S, self.A, seasons)
            P["lam"], P["other"] = fit_moves(S, self.A, P, H, seasons)
            self.cache[key] = P
        return self.cache[key]

    def summ(self, H):
        key = ("S", H["h_share"], H["beta_snap"], H["h_eff"])
        if key not in self.cache:
            self.cache[key] = summaries(self.TW, H, TRAIN)
        return self.cache[key]

    def loso(self, H, script=True):
        res = []
        for held in TRAIN:
            rest = tuple(s for s in TRAIN if s != held)
            P = dict(self.parts(H, rest), **H)
            vol = volume(self.T, fit_volume(self.T, rest, script), script)
            res.append(predict(self.summ(H), self.A, P, vol, (held,)))
        return self.base.merge(pd.concat(res), on=["season", "week", "team", "pid"], how="inner")


def fit(F):
    H, tried = dict(START), []
    ref = {s: sq(F.loso(H), "old_", s) for s in ALL_STATS if s != "td"}

    def loss(H, stats):
        d = F.loso(H)
        return sum(sq(d, "new_", s) / ref[s] for s in stats) / len(stats)

    for sweep in (1, 2):
        for name, values in GRID.items():
            scores = {v: loss(dict(H, **{name: v}), TARGETS_OF[name]) for v in values}
            H[name] = min(scores, key=scores.get)
            tried.append(dict(sweep=sweep, name=name, scores={str(k): round(v, 5) for k, v in scores.items()}, chosen=H[name]))
            print(sweep, name, H[name], tried[-1]["scores"], flush=True)
    # the layers, one at a time, held out
    off = dict(H, variant="none", scale=False)
    layers = {}
    for label, h, script in (("a_role_now", off, False), ("b_who_is_out_prop", dict(off, variant="prop", scale=H["scale"]), False),
                             ("b_who_is_out_role", dict(off, variant="role", scale=H["scale"]), False),
                             ("c_game_script", H, True), ("chosen_without_script", H, False)):
        d = F.loso(h, script)
        layers[label] = {s: round(sq(d, "new_", s), 4) for s in ALL_STATS}
    layers["today"] = {s: round(sq(d, "old_", s), 4) for s in ALL_STATS}
    for k, v in layers.items():
        print(k, v)
    P = dict(F.parts(H, TRAIN), **H)
    P["volume"] = fit_volume(F.T, TRAIN)
    safe_out(HERE / "params.json").write_text(json.dumps(dict(params=P, tried=tried, layers=layers, grid={k: [str(x) for x in v] for k, v in GRID.items()}), indent=1))


# ---------------------------------------------------------------- grade
def boot(diff, games, n=4000):
    by = pd.DataFrame(dict(d=diff, g=games)).groupby("g").d.agg(["sum", "count"]).to_numpy()
    rng = np.random.default_rng(20261224)
    i = rng.integers(0, len(by), (n, len(by)))
    b = by[i, 0].sum(1) / by[i, 1].sum(1)
    p = min(1.0, 2 * min((b >= 0).mean(), (b <= 0).mean()) + 1 / n)
    return float(by[:, 0].sum() / by[:, 1].sum()), float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5)), p


def yardstick(d):
    """Today's model by position, role (depth of expected usage) and whether a teammate who had been playing was out."""
    rows = []
    for stat in ALL_STATS:
        x = d[in_scope(d, stat)]
        err = x["old_" + stat] - x["act_" + stat]
        x = x.assign(err=err)
        for by, col in (("all", None), ("season", "season"), ("position", "pos"), ("role", "role"), ("teammate_out", "mate_out")):
            for name, v in ([("all", x)] if col is None else x.groupby(col)):
                rows.append((stat, by, name, len(v), v["act_" + stat].mean(), v["old_" + stat].mean(), v.err.mean(),
                             v.err.abs().mean(), float(np.sqrt((v.err ** 2).mean()))))
    return pd.DataFrame(rows, columns=["stat", "cut", "group", "rows", "actual_mean", "expected_mean", "lean", "abs_error", "rmse"])


def grade(F, stats, T, g, report, TW, A, base):
    saved = json.loads((HERE / "params.json").read_text())
    P = saved["params"]
    S = summaries(TW, P, YEARS)
    new = predict(S, A, P, volume(T, P["volume"]), YEARS)
    mate = {}
    role = {}
    for tw, ps in S:
        key = (tw["season"], tw["week"], tw["team"])
        mate[key] = any(c["listed"] and c["fresh"] >= 0.5 for c in tw["cand"])
        for p in ps:
            role[key + (p["pid"],)] = p["role"]
    keys = list(zip(base.season, base.week, base.team))
    base = base.assign(mate_out=[mate.get(k, False) for k in keys], role=[role.get(k + (p,), "?") for k, p in zip(keys, base.pid)])
    d = base.merge(new, on=["season", "week", "team", "pid"], how="left")
    print("rows priced by today's model", len(d), "also by the new one", int(d.new_tgt.notna().sum()))
    y = yardstick(d[d.season >= 2022])
    y.round(3).to_csv(safe_out(HERE / "yardstick_summary.csv"), index=False)
    cols = ["season", "week", "team", "pid", "name", "pos", "role", "mate_out"] + [a + s for s in ALL_STATS for a in ("act_", "old_", "new_")
                                                                                     if a + s in d.columns]
    d[d.season >= 2022][cols].round(2).to_csv(safe_out(HERE / "yardstick_rows.csv.gz"), index=False)
    d = d.dropna(subset=["new_tgt"])
    out = {}
    for label, seasons in (("2025", (2025,)), ("2026", (2026,)), ("pooled", (2025, 2026))):
        x = d[d.season.isin(seasons)]
        out[label] = {}
        for stat in ALL_STATS:
            v = x[in_scope(x, stat)]
            o, n, a = v["old_" + stat], v["new_" + stat], v["act_" + stat]
            est, lo, hi, p = boot(((n - a) ** 2 - (o - a) ** 2).to_numpy(), v.game_id.to_numpy())
            out[label][stat] = dict(rows=len(v), games=int(v.game_id.nunique()), sq_old=float(((o - a) ** 2).mean()),
                                    sq_new=float(((n - a) ** 2).mean()), diff=est, lo=lo, hi=hi, p=p,
                                    abs_old=float((o - a).abs().mean()), abs_new=float((n - a).abs().mean()),
                                    lean_old=float((o - a).mean()), lean_new=float((n - a).mean()))
    ps = sorted((out["pooled"][s]["p"], s) for s in MAIN)
    passed, alive = [], True
    for i, (p, s) in enumerate(ps):                                   # Holm
        alive = alive and p <= 0.05 / (len(ps) - i)
        if alive and out["pooled"][s]["diff"] < 0:
            passed.append(s)
    out["holm_pass"] = passed
    out["PASS"] = len(passed) >= 3
    safe_out(HERE / "grade.json").write_text(json.dumps(out, indent=1))
    for label in ("2025", "2026", "pooled"):
        for s, v in out[label].items():
            print(label, s, {k: round(a, 3) if isinstance(a, float) else a for k, a in v.items()})
    print("holm pass", passed)


def main():
    stats, T, g, report = load()
    TW = team_weeks(T, g, report)
    A = actual_map(g)
    base = old_table(stats, g, T, report)
    F = Fit(stats, T, g, report, TW, A, base)
    for cmd in sys.argv[2:]:
        if cmd.startswith("sheet:"):
            season, week, away, home = cmd.split(":")[1:]
            sheet(F, stats, int(season), int(week), away, home)
        elif cmd.startswith("table:"):          # the weekly build, off the box
            season, week = cmd.split(":")[1:]
            build_table(F, stats, int(season), int(week))
        elif cmd == "fit":
            fit(F)
        elif cmd == "grade":
            grade(F, stats, T, g, report, TW, A, base)
        elif cmd == "hashes":
            for p in sorted(DATA.iterdir()):
                if p.is_file():
                    print(hashlib.sha256(p.read_bytes()).hexdigest(), p.name)


if __name__ == "__main__":
    main()
