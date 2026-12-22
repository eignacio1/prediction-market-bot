"""W168.4 NBA: fit the share rule on 2024-26 box games, then score the engine with vs without availability vs the mid.
usage: nba_score.py --raw <NBA_EVENTS/raw> --new <dir with 2027 parquets> --archive <PRICE_ARCHIVE> --settled <dir>"""
from __future__ import annotations

import argparse, glob, gzip, json, math, re, sys
from collections import defaultdict
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import nnls

HERE = Path(__file__).resolve().parent
EX, REPO = HERE.parent, HERE.parent.parent
sys.path[:0] = [str(REPO / "src"), str(EX / "nba_board"), str(EX)]
import study_a as SA  # noqa: E402
from _fence import safe_out  # noqa: E402
from prediction_market_bot import io_jsonl  # noqa: E402
from prediction_market_bot.board_draws import legs as L  # noqa: E402
from prediction_market_bot.c1_signal_ingestion import nba_current_season as CS, nba_ingest as NI  # noqa: E402
from prediction_market_bot.nba_engine import availability as AV, board_draws_nba as B, engine_v2 as V, engine_v4 as V4, engine_v4_pam as VP, joint as J  # noqa: E402
from prediction_market_bot.pregame_shadow import nba_engine_props_forecaster as F47  # noqa: E402
from prediction_market_bot.pregame_shadow.nba_player_points_forecaster import _initial, _norm_surname  # noqa: E402
from prediction_market_bot.quant.inference import cluster_bootstrap  # noqa: E402

SERIES = ("KXNBAPTS", "KXNBAREB", "KXNBAAST", "KXNBA3PT")
KEYS = ("min",) + J.STATS
K_PRIOR = 20.0


def code(n):
    return _initial(n) + _norm_surname(n)


def mins(v):
    try:
        a, b = str(v).split(":")
        return int(a) + int(b) / 60
    except ValueError:
        return 0.0


def rotation(prior):
    """prior: last 10 team games, each {player: stats}. -> [(mpg, name, means, appeared/len)]"""
    acc = defaultdict(list)
    for g in prior:
        for n, r in g.items():
            acc[n].append(r)
    out = [(float(np.mean([r["min"] for r in rs])), n, {s: float(np.mean([r[s] for r in rs])) for s in J.STATS}, len(rs) / len(prior))
           for n, rs in acc.items() if len(rs) >= F47.MIN_PRIOR_GAMES and np.mean([r["min"] for r in rs]) >= F47.MIN_MPG]
    out.sort(key=lambda x: (-x[0], x[1]))
    return out[:F47.ROTATION]


def history(raw):
    pb = pd.concat([pd.read_parquet(f) for f in sorted((raw / "player_box").glob("player_box_202[56].parquet"))])
    pb = pb[pb.season_type_id.astype(str) == "2"].copy()
    pb["m"] = pb.minutes.map(mins)
    pb = pb[pb.m > 0]
    games = defaultdict(dict)                                   # (season, team) -> {game_id: {name: stats}}
    start = defaultdict(set)
    for r in pb.itertuples():
        gid = int(r.game_id)
        key = (gid // 100000, int(r.team_id))
        n = f"{r.first_name} {r.family_name}"
        games[key].setdefault(gid, {})[n] = dict(min=r.m, points=r.points, rebounds=r.rebounds_total, assists=r.assists, threes=r.three_pointers_made)
        if str(getattr(r, "position", "") or "").strip():
            start[(key, gid)].add(n)
    X, y = {k: [] for k in KEYS}, {k: [] for k in KEYS}
    played = total = 0
    for key, g in games.items():
        ids = sorted(g)
        for i, gid in enumerate(ids):
            if i:
                for n in start[(key, ids[i - 1])]:
                    total, played = total + 1, played + (n in g[gid])
            if i < 10:
                continue
            ros = rotation([g[x] for x in ids[i - 10:i]])
            here = [e for e in ros if e[1] in g[gid]]
            gone = [e for e in ros if e[1] not in g[gid]]
            if not gone or not here:
                continue
            for k in KEYS:
                val = lambda e: e[0] if k == "min" else e[2][k]
                vac, tot = sum(val(e) * e[3] for e in gone), sum(val(e) for e in here)
                for e in here:
                    X[k].append((val(e), vac * val(e) / tot if tot > 0 else 0.0))
                    y[k].append(g[gid][e[1]][k])
    lam, fit = {}, {}
    for k in KEYS:
        A, b = np.array(X[k]), np.array(y[k])
        c = nnls(A, b)[0]
        c0 = nnls(A[:, :1], b)[0]
        lam[k] = float(c[1])
        fit[k] = dict(n=len(b), own=float(c[0]), lam=float(c[1]), mse=float(np.mean((A @ c - b) ** 2)),
                      mse_no_transfer=float(np.mean((A[:, :1] @ c0 - b) ** 2)))
    return lam, fit, played / total, total


def means_table(raw, new):
    old = SA.load(raw)
    rd = lambda n: pd.read_parquet(new / n)
    cur, _, drops = CS.build(rd("nba_stats_schedules_nba_schedule_2027.parquet"), rd("espn_nba_team_boxscores_team_box_2027.parquet"),
                             rd("nba_stats_pbp_nba_play_by_play_2027.parquet"))
    old = old[(old.season_type == "regular-season") & (old.season <= V4.TRAIN_MAX_SEASON)]
    train = V4.training_frame(old)
    base_p, base_c = VP.v4_params(train)
    tg = V4.game_stats(pd.concat([old, cur], ignore_index=True))
    core = V4.R.game_inputs(V4.R.add_ratings(tg, k=V4.K))
    hat = V4.R.add_ratings(tg, k=V4.K, stats=V4.MATCH_STATS).set_index(["game_id", "side"])
    lg = {c: float(old.pipe(V4.game_stats).pipe(lambda d: d[d.season == 2026])[c].mean()) for c in V4.MATCH_STATS}
    out = {}
    for gid, r in core[core.season == 2027].iterrows():
        h = {c: hat.at[(gid, "home"), c + "_hat"] for c in V4.MATCH_STATS}
        a = {c: hat.at[(gid, "away"), c + "_hat"] for c in V4.MATCH_STATS}
        row = dict(mu_poss=r.mu_poss, ppp_h=r.ppp_h, ppp_a=r.ppp_a, **V4.matchup_x(h, a, lg))
        if all(np.isfinite(v) for v in row.values()):
            out[str(gid)] = VP.means(base_p, base_c, row)
    return base_p, out, drops


def parse_ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def quotes(archive, wanted):
    """wanted: {suffix: decision time}. Latest quote at or before it, at most 6 h old."""
    best = {}
    for f in io_jsonl.glob_files(str(archive / "prices_2026-11-*")):   # io_jsonl: plain or compressed days (test_w119_4_readers)
        if True:
            for line in io_jsonl.iter_lines(f):
                if "KXNBA" not in line:
                    continue
                d = json.loads(line)
                if d["series_ticker"] not in SERIES:
                    continue
                dt = wanted.get(d["ticker"].split("-")[1])
                if dt is None:
                    continue
                t = parse_ts(d["run_ts"])
                if t.tzinfo is None:
                    t = t.replace(tzinfo=timezone.utc)
                if dt - timedelta(hours=6) <= t <= dt and (d["ticker"] not in best or t > best[d["ticker"]][0]):
                    best[d["ticker"]] = (t, d.get("yes_bid"), d.get("yes_ask"))
    out = {}
    for tk, (_, b, a) in best.items():
        if b is None or a is None:
            continue
        b, a = float(b), float(a)
        if a > 1.0:
            b, a = b / 100, a / 100
        if 0 < b <= a < 1:
            out[tk] = (b, a)
    return out


def main():
    ap = argparse.ArgumentParser()
    for x in ("raw", "new", "archive", "settled"):
        ap.add_argument("--" + x, type=Path, required=True)
    a = ap.parse_args()
    lam, fit, proj_prior, proj_n = history(a.raw)
    print("fit", json.dumps(fit), "projected prior", proj_prior, proj_n)
    base_p, mt, drops = means_table(a.raw, a.new)

    box = pd.read_parquet(a.new / "espn_nba_player_boxscores_player_box_2027.parquet")
    known = lambda t: t if pd.isna(t) else CS.ESPN_TO_NBA_ABBR.get(t, t)
    box["abbr"] = box.team_abbreviation.map(known)
    box["day"] = pd.to_datetime(box.game_date.astype(str)).dt.strftime("%Y-%m-%d")
    games, played = defaultdict(dict), {}
    for r in box.itertuples():
        m = float(r.minutes) if pd.notna(r.minutes) else 0.0
        if m <= 0:
            continue
        try:
            r_abbr = NI.kalshi_code(r.abbr)
        except NI.UnknownTeam:
            continue
        n = r.athlete_display_name
        games[r_abbr].setdefault(r.day, {})[n] = dict(min=m, points=r.points, rebounds=r.rebounds, assists=r.assists, threes=r.three_point_field_goals_made)
        played[(r_abbr, r.day, code(n))] = True
    sch = pd.read_parquet(a.new / "nba_stats_schedules_nba_schedule_2027.parquet")
    gid_of = {}
    for r in sch.itertuples():
        day = pd.to_datetime(str(r.game_date)).strftime("%Y-%m-%d")
        try:
            gid_of[(NI.kalshi_code(str(r.away_team_abbreviation)), NI.kalshi_code(str(r.home_team_abbreviation)), day)] = str(r.game_id)
        except NI.UnknownTeam:
            pass                                                 # exhibition sides

    snaps = [json.loads(l) for f in sorted(glob.glob(str(REPO / "qualitative_data/archive_vendor/snapshots/live/nba/lineups-*.jsonl"))) for l in open(f)]
    snaps = [r for r in snaps if r.get("game_id") and r.get("snapshot_at_utc")]
    by_game = defaultdict(list)
    for r in snaps:
        by_game[r["game_id"]].append(r)

    board, skip = [], defaultdict(int)
    for gk, rows in sorted(by_game.items(), key=lambda kv: (kv[0][-10:], kv[0])):
        m = re.match(r"(\w+)@(\w+)-(\d{4}-\d\d-\d\d)$", gk)
        away, home, day = m.group(1), m.group(2), m.group(3)
        away, home = (NI.kalshi_code(CS.ESPN_TO_NBA_ABBR.get(t, t)) for t in (away, home))
        tip = parse_ts(rows[-1]["tipoff_utc"])
        dec = tip - timedelta(hours=1)
        snap = AV.latest_before(rows, gk, dec)
        gid = gid_of.get((away, home, day))
        if snap is None:
            skip["no_snapshot_before_decision"] += 1
        elif gid not in mt:
            skip["no_means"] += 1
        else:
            d = datetime.fromisoformat(day)
            board.append(dict(gk=gk, away=away, home=home, day=day, dec=dec, snap=snap, gid=gid,
                              suffix=f"{d:%y}{d:%b}".upper() + f"{d:%d}{away}{home}"))
    px = quotes(a.archive, {g["suffix"]: g["dec"] for g in board})
    res = {}
    for s in SERIES:
        res.update(json.loads((a.settled / f"{s}.json").read_text()))

    obs = defaultdict(list)                                    # status -> [(day, played)]
    rows, moved = [], 0
    for g in board:
        rates = {}
        for st, prior in (("projected", proj_prior), ("day_to_day", J.PLAY_RATE_BY_MISSED[0])):
            past = [p for d, p in obs[st] if d < g["day"]]
            rates[st] = (sum(past) + K_PRIOR * prior) / (len(past) + K_PRIOR)
        ros, adj, out_codes = {}, {}, set()
        for side in ("home", "away"):
            tm = g[side]
            prior = [games[tm][d] for d in sorted(games[tm]) if d < g["day"]][-10:]
            lst = rotation(prior) if prior else []
            codes = [code(e[1]) for e in lst]
            lst = [e for e, c in zip(lst, codes) if codes.count(c) == 1]
            st = {code(n): v for n, v in AV.statuses(g["snap"], side, g["dec"]).items()}
            for c, v in st.items():
                if v in ("projected", "day_to_day") and any(code(e[1]) == c for e in lst):
                    obs[v].append((g["day"], (tm, g["day"], c) in played))
            if len(lst) < 5:
                break
            jr = J.JointRoster(tuple(e[1] for e in lst), [e[0] for e in lst], {s: [e[2][s] for e in lst] for s in J.STATS}, 114.0)
            p = [AV.play_probability(st.get(code(e[1])), rates) for e in lst]
            out_codes |= {(side, code(e[1])) for e, x in zip(lst, p) if x == 0.0}
            ros[side] = jr
            adj[side] = AV.apply(jr, p, lam, AV.VERSION, [e[3] for e in lst])
        if len(ros) < 2:
            skip["roster_lt5"] += 1
            continue
        mine = []
        for tk, (bid, ask) in px.items():
            if tk.split("-")[1] != g["suffix"]:
                continue
            r = res.get(tk)
            if not r or r[0] not in ("yes", "no"):
                skip["mkt_not_yes_no"] += 1
                continue
            l = L.parse_ticker(tk)
            if l.kind != "player" or l.player not in {code(n) for n in ros[l.side].players}:
                skip["mkt_player_not_in_rotation"] += 1
                continue
            if (l.side, l.player) in out_codes:
                skip["listed_out_but_played_scored"] += 1         # a wrong "out" is the rule's miss: it stays in the score
            mine.append((tk, l, bid, ask, 1.0 if r[0] == "yes" else 0.0))
        if not mine:
            skip["no_quoted_markets"] += 1
            continue
        m, t = mt[g["gid"]]
        seed = int(g["gid"]) % 2_000_003
        h, aw = V.simulate(base_p, m, t, B.DEFAULT_DRAWS, seed=seed)
        h, aw = B._break_ties(h, aw, np.random.default_rng(seed + 2))
        strikes = {s: sorted({int(math.ceil(l.line)) for _, l, *_ in mine if l.stat == s}) for s in J.STATS}
        price = {}
        for arm, rr in (("without", ros), ("with", adj)):
            hr = replace(rr["home"], team_mean_pts=(t + m) / 2)
            ar = replace(rr["away"], team_mean_pts=(t - m) / 2)
            price[arm] = J.price_game(h, aw, hr, ar, strikes, seed=seed + 1)
        for tk, l, bid, ask, yv in mine:
            names = ros[l.side].players
            n = next(n for n in names if code(n) == l.player)
            k = int(math.ceil(l.line))
            row = dict(game=g["gk"], stat=l.stat, y=yv, mid=(bid + ask) / 2, tight=ask - bid <= 0.10,
                       without=price["without"][l.stat][n][k], **{"with": price["with"][l.stat][n][k]})
            moved += abs(row["with"] - row["without"]) > 0.01
            rows.append(row)

    def ll(p, yv):
        p = min(max(p, 0.005), 0.995)
        return -(yv * math.log(p) + (1 - yv) * math.log(1 - p))

    def table(sel):
        if not sel:
            return dict(n=0)
        o = dict(n=len(sel), games=len({r["game"] for r in sel}), yes_rate=float(np.mean([r["y"] for r in sel])))
        for arm in ("without", "with", "level", "mid"):
            o[arm] = float(np.mean([ll(r[arm], r["y"]) for r in sel]))
        o["mean_p"] = {arm: float(np.mean([r[arm] for r in sel])) for arm in ("without", "with", "level", "mid")}
        for x, z in (("with", "without"), ("with", "level"), ("with", "mid"), ("without", "mid")):
            by = defaultdict(list)
            for r in sel:
                by[r["game"]].append(ll(r[x], r["y"]) - ll(r[z], r["y"]))
            o[f"{x}_minus_{z}"] = list(cluster_bootstrap(by, b=2000, alpha=0.05))
        return o

    # control: lift "without" by one log-odds constant per stat to the mean of "with" -- same level, no information on who is out
    lg = lambda p: np.log(np.clip(p, 0.005, 0.995) / (1 - np.clip(p, 0.005, 0.995)))
    for st in J.STATS:
        sel = [r for r in rows if r["stat"] == st]
        x, want = lg(np.array([r["without"] for r in sel])), np.mean([r["with"] for r in sel])
        lo, hi = -3.0, 3.0
        for _ in range(60):
            c = (lo + hi) / 2
            lo, hi = (c, hi) if np.mean(1 / (1 + np.exp(-(x + c)))) < want else (lo, c)
        for r, v in zip(sel, 1 / (1 + np.exp(-(x + c)))):
            r["level"] = float(v)

    tight = [r for r in rows if r["tight"]]
    rates = {st: dict(n=len(v), observed=float(np.mean([p for _, p in v])) if v else None) for st, v in obs.items()}
    out = dict(lam=lam, fit=fit, projected_prior=dict(rate=proj_prior, n=proj_n), snapshot_rates=rates, team_drops=drops,
               games_with_snapshot=len(by_game), games_scored=len({r["game"] for r in rows}), skipped=dict(skip), moved_gt_1c=moved,
               tight=table(tight), any_quote=table(rows), by_stat={s: table([r for r in tight if r["stat"] == s]) for s in J.STATS},
               moved_only=table([r for r in tight if abs(r["with"] - r["without"]) > 0.01]))
    safe_out(HERE / "w168_4_nba.json").write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
