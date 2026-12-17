"""W160.2-A item 3: the board's draws price vs the SERVING price, per family, log loss / Brier beside each other with n. REPORT ONLY, no verdict.

Run: PYTHONPATH=src:12_EXPLORATORY:12_EXPLORATORY/nba_board python3 12_EXPLORATORY/nba_board_draws/calibrate_w160_2a.py <NBA_EVENTS raw dir> [--limit N] [--out json]

Admissible rows only (GG-2075 rule): regular-season games tipping before ``ADMISSIBLE_BEFORE`` (2026-11-06T01:03Z, the earlier of the two NBA
forward starts known at W160.2-A). The scored window is every 2025-26 regular-season game from CUT (2026-02-11 ET, W151.5's cut) on. No 2026-27
row is read; no forward row of EXP-039 / EXP-047 / LEAF-MAP-FWD is read: both serving prices are REPLAYED from frozen code on 2025-26 history.

  draws    v4_pam means (engine_v4_pam; v4 where a team has no PAM mix, flagged) + joint player layer, all from ONE GameDraws per game
           (``board_draws_nba``). Every parameter (v4 recipe, PAM ridge shifts) is fitted on games that tipped before CUT only (W151.5's recipe).
  serving  game lines: EXP-038 (``models/nba_pregame_v1.json``: trained on seasons <= 2023, calibrated 2024; 2025-26 is out of sample for it).
           reb / ast / threes: EXP-047 (``NBAEngineProps``: engine_v2 fixed constants + props.py) replayed on the same roster.
           points: NOT replayable here (EXP-039 needs ``nba_player_features``' own store): draws only, listed.
  lines    market-free, point-in-time: game lines around EXP-038's own mean (offsets -6,-3,0,3,6); players around the trailing mean.
           Real Kalshi lines exist for the 397 priced moneylines only (market mid shown beside the ML row).
Outcomes: final scores and box scores of the same store. A player who did not play has no leg (DNP dropped, W113.3's survivorship caveat).
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import math
import resource
import sys
import time
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
EX = HERE.parent
REPO = EX.parent
ET = ZoneInfo("America/New_York")
sys.path[:0] = [str(REPO / "src"), str(EX / "nba_board"), str(EX)]
import study_a as SA  # noqa: E402
from _fence import safe_out  # noqa: E402
from prediction_market_bot.board_draws import legs as L, price as PR  # noqa: E402
from prediction_market_bot.c1_signal_ingestion import nba_ingest as NI  # noqa: E402
from prediction_market_bot.c1_signal_ingestion.nba_point_in_time import COMPLETION_BUFFER  # noqa: E402
from prediction_market_bot.decision_trees import pam_splits as ps  # noqa: E402
from prediction_market_bot.nba_engine import board_draws_nba as B, engine_v2 as V, engine_v4 as V4, engine_v4_pam as VP, joint as J  # noqa: E402
from prediction_market_bot.pregame_shadow import nba_engine_props_forecaster as F47  # noqa: E402
from prediction_market_bot.pregame_shadow.nba_model import NBAPregameModel, p_yes_for  # noqa: E402
from prediction_market_bot.c1_signal_ingestion.nba_pregame_features import NBAFeatureBuilder  # noqa: E402
from prediction_market_bot.pregame_shadow.nba_player_points_forecaster import _initial, _norm_surname  # noqa: E402
from prediction_market_bot.quant.inference import cluster_bootstrap  # noqa: E402

CUT = pd.Timestamp("2026-02-11", tz="America/New_York")
LEAD = timedelta(hours=1)
OFFS = (-6, -3, 0, 3, 6)
MON = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()
SER = {"points": "KXNBAPTS", "rebounds": "KXNBAREB", "assists": "KXNBAAST", "threes": "KXNBA3PT"}
TOP_PLAYERS = 3
ROWS_397 = EX / "nba_arch_w109" / "applied_path_out_rows.csv.gz"


def rss_mb() -> float:
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6      # bytes on macOS


def _load_w151():
    spec = importlib.util.spec_from_file_location("w151_run", EX / "pam_nba_engine" / "run.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def ev_suffix(tip_utc, away, home) -> str:
    d = tip_utc.astimezone(ET)
    return f"{d:%y}{MON[d.month - 1]}{d:%d}{away}{home}"


def et_midnight(tip_utc) -> datetime:
    d = tip_utc.astimezone(ET).date()
    return datetime(d.year, d.month, d.day, tzinfo=ET).astimezone(timezone.utc)


def ll(p, y):
    p = min(max(p, 1e-4), 1 - 1e-4)
    return -(y * math.log(p) + (1 - y) * math.log(1 - p))


def summarize(rows):
    """rows: dicts with gid, pd (draws p), ps (serving p or None), y, [pm market]. Per-game-clustered paired diff, descriptive only."""
    out = {}
    pairs = [r for r in rows if r["ps"] is not None]
    for tag, rs in (("draws", rows), ("both", pairs)):
        if not rs:
            continue
        out[f"{tag}_n_legs"], out[f"{tag}_n_games"] = len(rs), len({r["gid"] for r in rs})
        out[f"{tag}_draws_logloss"] = float(np.mean([ll(r["pd"], r["y"]) for r in rs]))
        out[f"{tag}_draws_brier"] = float(np.mean([(r["pd"] - r["y"]) ** 2 for r in rs]))
    if pairs:
        out["serving_logloss"] = float(np.mean([ll(r["ps"], r["y"]) for r in pairs]))
        out["serving_brier"] = float(np.mean([(r["ps"] - r["y"]) ** 2 for r in pairs]))
        out["mean_abs_dp"] = float(np.mean([abs(r["pd"] - r["ps"]) for r in pairs]))
        by = defaultdict(list)
        for r in pairs:
            by[r["gid"]].append((r["pd"] - r["y"]) ** 2 - (r["ps"] - r["y"]) ** 2)
        m, lo, hi = cluster_bootstrap({str(k): v for k, v in by.items()})
        pg = np.array([np.mean(v) for v in by.values()])
        out["brier_draws_minus_serving"] = dict(mean=float(m), lo90=float(lo), hi90=float(hi), per_game_sd=float(pg.std()), n_games=len(pg))
        by = defaultdict(list)
        for r in pairs:
            by[r["gid"]].append(ll(r["pd"], r["y"]) - ll(r["ps"], r["y"]))
        m, lo, hi = cluster_bootstrap({str(k): v for k, v in by.items()})
        out["logloss_draws_minus_serving"] = dict(mean=float(m), lo90=float(lo), hi90=float(hi))
    mk = [r for r in rows if r.get("pm") is not None]
    if mk:
        out["market_subset"] = dict(n=len(mk), draws_brier=float(np.mean([(r["pd"] - r["y"]) ** 2 for r in mk])),
                                    market_brier=float(np.mean([(r["pm"] - r["y"]) ** 2 for r in mk])),
                                    serving_brier=float(np.mean([(r["ps"] - r["y"]) ** 2 for r in mk if r["ps"] is not None]))
                                    if any(r["ps"] is not None for r in mk) else None,
                                    draws_logloss=float(np.mean([ll(r["pd"], r["y"]) for r in mk])),
                                    market_logloss=float(np.mean([ll(r["pm"], r["y"]) for r in mk])))
    return out


def main(raw, limit=None, out="nba_board_draws/result_w160_2a.json"):
    t_start = time.time()
    raw = Path(raw)
    rss = {"start": rss_mb()}
    tg = SA.load(raw)
    tg = tg[tg.season_type == "regular-season"]
    tg = tg[tg.season <= V4.TRAIN_MAX_SEASON]
    frame = V4.training_frame(tg)
    rss["after_frame"] = rss_mb()
    tip = pd.to_datetime(frame.tip_earliest, utc=True)
    train = frame[tip < CUT]
    test = frame[(tip >= CUT) & (tip < pd.Timestamp(B.ADMISSIBLE_BEFORE))]
    assert tip[test.index].max() < pd.Timestamp(B.ADMISSIBLE_BEFORE) and len(test)
    if limit:
        test = test.iloc[:: max(1, len(test) // limit)][:limit]
    base_p, base_c = VP.v4_params(train)
    w151 = _load_w151()
    tips = {int(g): pd.Timestamp(t).tz_convert("UTC").to_pydatetime() for g, t in zip(frame.index, tip)}
    by_team = w151.build_by_team(raw, tips)
    pam = ps.load_pit("NBA", str(REPO / "qualitative_data" / "pam_pit"))
    nm = json.loads((REPO / "qualitative_data" / "pam_pit" / "nba" / "name_map.json").read_text())
    rss["after_pam_inputs"] = rss_mb()

    def x_for(gid, r, lead):
        t = tips[int(gid)]
        row_ts = t - lead
        asof = pd.Timestamp(t).tz_convert("America/New_York").date()
        return VP.game_x(by_team, pam, nm, int(r.home_team), int(r.away_team), row_ts, asof), row_ts, asof

    cols = {f: np.full(len(train), np.nan) for f in VP.NAMES}
    rm, rt = np.zeros(len(train)), np.zeros(len(train))
    for i, (gid, r) in enumerate(train.iterrows()):
        m, t = VP.means(base_p, base_c, r)
        rm[i], rt[i] = (r.home_pts - r.away_pts) - m, (r.home_pts + r.away_pts) - t
        if pd.Timestamp(tips[int(gid)]) >= pd.Timestamp("2025-11-01", tz="UTC"):
            for f, v in x_for(gid, r, timedelta(hours=4) + LEAD)[0].items():
                cols[f][i] = v
    art = VP.fit_shifts(rm, rt, cols, VP.K_RIDGE)
    model = B.MeansModel(base_p, base_c, art)

    # ---- event store -> serving-price structures (identical history for both models)
    pb = pd.concat([pd.read_parquet(f) for f in sorted((raw / "player_box").glob("player_box_202[3-6].parquet"))], ignore_index=True)
    pb = pb[pb.season_type_id.astype(str) == "2"]
    pb["mins"] = pb.minutes.map(w151.minutes)
    pb = pb[pb.mins > 0]
    tb = pd.concat([pd.read_parquet(f, columns=["game_id", "team_id", "team_tricode", "side", "points"]) for f in sorted((raw / "team_box").glob("team_box_202[3-6].parquet"))])
    kc = {int(r.team_id): NI.kalshi_code(r.team_tricode) for r in tb.drop_duplicates("team_id").itertuples()}
    tb["gid"] = tb.game_id.astype(int)
    games, plrows = {}, defaultdict(list)
    gdate = {int(g): tips[int(g)].astimezone(ET).date().isoformat() for g in tips}
    for gid, g in tb.groupby("gid"):
        if gid not in tips:
            continue
        h, a = g[g.side == "home"].iloc[0], g[g.side == "away"].iloc[0]
        games[gid] = dict(date=gdate[gid], home=kc[int(h.team_id)], away=kc[int(a.team_id)],
                          pts={kc[int(h.team_id)]: float(h.points), kc[int(a.team_id)]: float(a.points)}, teams={})
    stat_of = {}
    for r in pb.itertuples():
        gid = int(r.game_id)
        if gid not in games:
            continue
        name = f"{r.first_name} {r.family_name}".strip()
        row = dict(name=name, min=float(r.mins), points=float(r.points), rebounds=float(r.rebounds_total), assists=float(r.assists),
                   threes=float(r.three_pointers_made))
        plrows[(kc[int(r.team_id)], name)].append((gdate[gid], row))
        stat_of[(gid, kc[int(r.team_id)], name)] = row
    tips_key = {(gdate[g], frozenset((games[g]["home"], games[g]["away"]))): tips[g] for g in games}
    eng47 = F47.NBAEngineProps(games, plrows, tips_key)
    # Roster rule for BOTH models (so a difference is the board, not the roster): the team's expected rotation = players with >= 4 appearances
    # in the team's last 10 previous games (ET dates before the game's), per-appearance means over those games, mean minutes >= 10, top 10 by minutes.
    # EXP-047's own roster() reads every prior season in the store, so traded / long-injured players stay in it (found at W160.2-A: Murray, Butler, Smart).
    team_games = defaultdict(list)
    appear = defaultdict(dict)
    for (tm, name), lst in plrows.items():
        for d, row in lst:
            appear[(tm, d)][name] = row
    for g, v in games.items():
        for tm in (v["home"], v["away"]):
            team_games[tm].append(v["date"])
    for tm in team_games:
        team_games[tm] = sorted(set(team_games[tm]))
    ros_cache = {}

    def roster_current(team, before):
        k = (team, before)
        if k not in ros_cache:
            prior = [d for d in team_games[team] if d < before][-10:]
            acc = defaultdict(list)
            for d in prior:
                for name, row in appear[(team, d)].items():
                    acc[name].append(row)
            out = [(float(np.mean([r["min"] for r in rs])), name, {s_: float(np.mean([r[s_] for r in rs])) for s_ in J.STATS})
                   for name, rs in acc.items() if len(rs) >= F47.MIN_PRIOR_GAMES and np.mean([r["min"] for r in rs]) >= F47.MIN_MPG]
            out.sort(key=lambda x: (-x[0], x[1]))
            ros_cache[k] = out[:F47.ROTATION]
        return ros_cache[k]
    eng47.roster = roster_current
    gl = [dict(game_id=str(g), season_type=2, start_time_utc=tips[g].isoformat(), home=v["home"], away=v["away"], completed=True,
               home_score=v["pts"][v["home"]], away_score=v["pts"][v["away"]]) for g, v in games.items()]
    fb = NBAFeatureBuilder(gl)
    m038 = NBAPregameModel.load(REPO / "models" / "nba_pregame_v1.json")
    rss["after_store"] = rss_mb()

    import pickle
    box_inputs = dict(tg_2025_26_mb=float(tg[tg.season >= 2025].memory_usage(deep=True).sum() / 1e6),
                      by_team_2026_pickle_mb=len(pickle.dumps({k: [x for x in v if x[0] >= pd.Timestamp("2025-08-01", tz="UTC").to_pydatetime()] for k, v in by_team.items()})) / 1e6,
                      pam_records_file_mb=(REPO / "qualitative_data" / "pam_pit" / "nba" / "records.jsonl").stat().st_size / 1e6,
                      note="sizes of the objects the per-game path reads (current + previous season only); pickle size is a lower bound of resident bytes")
    mkt = pd.read_csv(ROWS_397).set_index("game_id") if ROWS_397.exists() else None
    fam_rows = defaultdict(list)
    cov_rows = defaultdict(list)
    skipped = defaultdict(int)
    src_count = defaultdict(int)
    cache = B.BoardDrawsCache(model)
    t_build = 0.0
    for gid, r in test.iterrows():
        gid = int(gid)
        gm = games.get(gid)
        if gm is None:
            skipped["no_store_game"] += 1
            continue
        tp = tips[gid]
        as_of = tp - LEAD
        home, away = gm["home"], gm["away"]
        x, row_ts, asof_d = x_for(gid, r, LEAD)
        why = ""
        if not x:
            for tm in (int(r.home_team), int(r.away_team)):
                rot = VP.rotation_ids(by_team, tm, row_ts, nm)
                if rot is None:
                    why = f"rotation_unavailable:{kc[tm]}"
                    break
                if VP.team_mix(pam, rot, asof_d) is None:
                    why = f"classified_below_min:{kc[tm]}"
                    break
            why = why or "pam_factors_missing"
        cur = tg[(tg.season == 2026)]
        done = cur[(cur.team_id.isin([int(r.home_team), int(r.away_team)])) & (cur.tip_latest + COMPLETION_BUFFER <= r.tip_earliest)]
        through = (done.tip_latest + COMPLETION_BUFFER).max().to_pydatetime() if len(done) else as_of - timedelta(days=30)
        date = gdate[gid]
        ros = {}
        for side, tm in (("home", home), ("away", away)):
            lst = eng47.roster(tm, date)
            codes = [(_initial(n) + _norm_surname(n)) for _, n, _ in lst]
            dup = {c for c in codes if codes.count(c) > 1}
            lst = [e for e, c in zip(lst, codes) if c not in dup]
            if len(lst) < 5:
                ros[side] = None
                continue
            ros[side] = (tuple(n for _, n, _ in lst),
                         J.JointRoster(tuple(n for _, n, _ in lst), [m for m, _, _ in lst],
                                       {s: [mu[s] for _, _, mu in lst] for s in J.STATS}, 114.0))
        if ros["home"] is None or ros["away"] is None:
            skipped["roster_lt5"] += 1
            continue
        stamps = {"team_ratings": ("NBA_EVENTS team_box (v4 as-of ratings)", through),
                  "rotation": ("NBA_EVENTS player_box (PAM rotation + roster means, games before the ET date)", min(et_midnight(tp), row_ts - timedelta(hours=0))),
                  "pam": ("pam_pit/nba records (effective_from, recorded_at <= ET date; day resolution)", et_midnight(tp))}
        inp = B.GameInputs(f"nba:{ev_suffix(tp, away, home)}", tp, as_of, B.MeansInput({k: float(r[k]) for k in ("mu_poss", "ppp_h", "ppp_a") + V4.NAMES},
                           x, why), ros["home"][1], ros["away"][1], ros["home"][0], ros["away"][0], stamps)
        t0 = time.perf_counter()
        try:
            g = cache.get(inp)
        except B.LookaheadError as e:
            skipped["lookahead"] += 1
            print("LOOKAHEAD", e)
            continue
        t_build += time.perf_counter() - t0
        src_count["v4_pam" if g.inputs_stamp["means"] == "v4_pam" else "v4_fallback"] += 1
        suf = inp.game_id.split(":", 1)[1]
        y_h = float(r.home_pts > r.away_pts)

        def leg(tk, y, pserv, fam, **kw):
            lg = L.parse_ticker(tk)
            pr = PR.price_leg(g, lg)
            if pr["p"] is None:
                skipped[f"unpriced:{fam}:{pr['reason']}"] += 1
                return
            fam_rows[fam].append(dict(gid=gid, pd=float(min(max(pr["p"], 1e-4), 1 - 1e-4)), ps=pserv, y=float(y), **kw))

        # ---- game lines: serving = EXP-038 closed form (needs 10 prior games per team)
        frow = fb.row(home, away, tp, as_of)
        d038 = m038.distribution(frow["features"]) if frow else None
        pm = float(mkt.loc[gid, "mid"]) if (mkt is not None and gid in mkt.index) else None
        tot, mar = float(r.home_pts + r.away_pts), float(r.home_pts - r.away_pts)
        if d038:
            leg(f"KXNBAGAME-{suf}-{home}", y_h, p_yes_for(m038, frow["features"], "NBA_MONEYLINE", subject_is_home=True), "moneyline", pm=pm)
            k0 = int(round(d038["mu_total"]))
            for o in OFFS:
                n = k0 + o
                leg(f"KXNBATOTAL-{suf}-{n}", tot >= n, p_yes_for(m038, frow["features"], "NBA_GAME_TOTAL", strike=n - 0.5), "total")
            fav_home = d038["mu_margin"] >= 0
            fav = home if fav_home else away
            k0 = max(1, int(round(abs(d038["mu_margin"]))))
            for o in OFFS:
                n = max(1, k0 + o)
                yy = (mar >= n) if fav_home else (-mar >= n)
                ps_ = p_yes_for(m038, frow["features"], "NBA_SPREAD", subject_is_home=fav_home, strike=n - 0.5)
                leg(f"KXNBASPREAD-{suf}-{fav}{n}", yy, ps_, "spread")
            for tm, is_home in ((home, True), (away, False)):
                mean_t = (d038["mu_total"] + (1 if is_home else -1) * d038["mu_margin"]) / 2.0
                pts = float(r.home_pts if is_home else r.away_pts)
                for o in OFFS:
                    n = int(round(mean_t)) + o
                    leg(f"KXNBATEAMTOTAL-{suf}-{tm}{n}", pts >= n, p_yes_for(m038, frow["features"], "NBA_TEAM_TOTAL", subject_is_home=is_home, strike=n - 0.5), "team_total")
        else:
            skipped["no_exp038_row"] += 1
        # ---- players: top-3 by minutes per team, a line around the trailing mean
        for side, tm in (("home", home), ("away", away)):
            names, jr = ros[side]
            for i in np.argsort(-np.asarray(jr.mpg))[:TOP_PLAYERS]:
                nme = names[i]
                row = stat_of.get((gid, tm, nme))
                if row is None:
                    skipped["dnp"] += 1
                    continue
                code = _initial(nme) + _norm_surname(nme)
                for stat in J.STATS:
                    mu = jr.mu[stat][i]
                    offs = (-4, 0, 4) if stat == "points" else (-1, 0, 1)
                    for o in offs:
                        n = max(1, int(round(mu)) + o)
                        tk = f"{SER[stat]}-{suf}-{tm}{code}0-{n}"
                        ps_ = None
                        if stat != "points":
                            fc = eng47.forecast(f"{SER[stat]}-{suf}-{tm}{code}00-{n}", as_of)
                            ps_ = None if fc is None else float(fc.p_yes)
                        leg(tk, row[stat] >= n, ps_, f"player_{stat}")
        # ---- covariance structure (W110.4): realised vs draws, same player points x threes, top-3 players
        for side, tm in (("home", home), ("away", away)):
            names, jr = ros[side]
            for i in np.argsort(-np.asarray(jr.mpg))[:TOP_PLAYERS]:
                row = stat_of.get((gid, tm, names[i]))
                code = _initial(names[i]) + _norm_surname(names[i])
                if row is None:
                    continue
                dp, d3 = g.players[(side, code, "points")], g.players[(side, code, "threes")]
                if dp.std() > 0 and d3.std() > 0:
                    cov_rows["draws_corr_pts_3pm"].append(float(np.corrcoef(dp, d3)[0, 1]))
                cov_rows["realised"].append((row["points"], row["threes"]))
    # ---- covariance summary
    real = np.array(cov_rows["realised"])
    cov = dict(n_player_games=int(len(real)), realised_corr_pts_3pm=float(np.corrcoef(real[:, 0], real[:, 1])[0, 1]) if len(real) > 2 else None,
               draws_mean_corr_pts_3pm=float(np.mean(cov_rows["draws_corr_pts_3pm"])) if cov_rows["draws_corr_pts_3pm"] else None,
               serving_layer_note="serving layer (props.py) corr not recomputed in this script; tests/test_w160_2a pins board corr > old layer + 0.3 on fixtures")
    # ---- slate memory / runtime (12 games, fresh cache)
    slate = list(cache._d.values())[:12]
    res = dict(window=dict(cut=str(CUT), admissible_before=B.ADMISSIBLE_BEFORE.isoformat(), n_test_frame=int(len(test)), n_scored_games=len(slate) and len(cache._d)),
               means_source=dict(src_count), skipped=dict(skipped), families={f: summarize(rs) for f, rs in fam_rows.items()},
               covariance_w110_4=cov, build_seconds_per_game=t_build / max(1, cache.builds), n_draws=model.n_draws,
               pam_art=dict(n_train_games=art["n_train_games"], k_ridge=art["k_ridge"], shift_margin=art["shift_margin"]),
               memory=dict(box_shaped_inputs=box_inputs, rss_peak_mb=rss, rss_after_all_mb=rss_mb(), cache_nbytes_mb=cache.nbytes() / 1e6, games_in_cache=len(cache._d),
                           per_game_mb=cache.nbytes() / 1e6 / max(1, len(cache._d))),
               wall_seconds=time.time() - t_start)
    safe_out(EX / out).write_text(json.dumps(res, indent=1, default=str))
    print(json.dumps(res, indent=1, default=str))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("raw")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--out", default="nba_board_draws/result_w160_2a.json")
    a = ap.parse_args()
    main(a.raw, a.limit, a.out)
