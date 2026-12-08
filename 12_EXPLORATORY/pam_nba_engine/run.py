"""W151.5: held-out score of NBA engine v4 vs v4 + PAM (engine_v4_pam) on the 397 priced 2025-26 KXNBAGAME moneylines.

Run: PYTHONPATH=src python3 12_EXPLORATORY/pam_nba_engine/run.py <NBA_EVENTS raw dir> [out json]
Time split: every engine parameter (v4 recipe refit, PAM shifts) is fitted on games that tipped before CUT (2026-02-11 ET, the first priced
game); the 397 games are scored as-of their own tip - 1h (T3 decision time, the same quote time as W109.1). 2026-27 rows are never read.
Order of the report: (a) pooled decisions, (b) per leaf per arm through quant.retro_route, (c) Brier / log loss last.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
EX = HERE.parent
sys.path.insert(0, str(EX / "nba_board"))
sys.path.insert(0, str(EX))
import study_a as SA  # noqa: E402
from _fence import safe_out  # noqa: E402
from prediction_market_bot.decision_trees import pam_splits as ps  # noqa: E402
from prediction_market_bot.nba_engine import engine_v4 as V4, engine_v4_pam as VP  # noqa: E402
from prediction_market_bot.quant import retro_route as rr  # noqa: E402
from prediction_market_bot.quant.inference import cluster_bootstrap, mde_paired  # noqa: E402

CUT = pd.Timestamp("2026-02-11", tz="America/New_York")
LEAD_S = 3600
ROWS = EX / "nba_arch_w109" / "applied_path_out_rows.csv.gz"
SERIES = "KXNBAGAME"


def minutes(v) -> float:
    try:
        a, b = str(v).split(":")
        return int(a) + int(b) / 60.0
    except Exception:  # noqa: BLE001
        return 0.0


def build_by_team(raw: Path, tips: dict) -> dict:
    """{team_id: [(start_utc, {person_id: (name, minutes)})]} in the shape nba_pam_inputs.rotation reads (tip_earliest as the start)."""
    by: dict = {}
    for f in sorted((raw / "player_box").glob("player_box_202[3-6].parquet")):
        pb = pd.read_parquet(f, columns=["team_id", "person_id", "first_name", "family_name", "minutes", "game_id"])
        pb["gid"] = pb.game_id.astype(int)
        pb["mins"] = pb.minutes.map(minutes)
        pb = pb[pb.mins > 0]
        for (gid, team), g in pb.groupby(["gid", "team_id"]):
            if gid not in tips:
                continue
            by.setdefault(int(team), []).append((tips[gid], {str(r.person_id): (f"{r.first_name} {r.family_name}", float(r.mins))
                                                           for r in g.itertuples()}))
    for v in by.values():
        v.sort(key=lambda t: t[0])
    return by


def main(raw, out="pam_nba_engine/result_w151_5.json", k=VP.K_RIDGE):
    raw = Path(raw)
    tg = SA.load(raw)
    tg = tg[tg.season_type == "regular-season"]
    tg = tg[tg.season <= V4.TRAIN_MAX_SEASON]
    frame = V4.training_frame(tg)
    tip = pd.to_datetime(frame.tip_earliest, utc=True)
    train, test_pool = frame[tip < CUT], frame[tip >= CUT]
    base_p, base_c = VP.v4_params(train)

    rows = pd.read_csv(ROWS)
    rows["gid"] = rows.game_id.astype(int)
    test = test_pool[test_pool.index.astype(int).isin(rows.gid)]
    assert len(test) == len(rows), (len(test), len(rows))

    tips = {int(g): pd.Timestamp(t).tz_convert("UTC").to_pydatetime() for g, t in zip(frame.index, tip)}
    by_team = build_by_team(raw, tips)
    pam = ps.load_pit("NBA", str(Path(__file__).resolve().parents[2] / "qualitative_data" / "pam_pit"))
    nm = json.loads((Path(__file__).resolve().parents[2] / "qualitative_data" / "pam_pit" / "nba" / "name_map.json").read_text())

    def x_for(gid, r, lead_s):
        t = tips[int(gid)]
        row_ts = t - pd.Timedelta(seconds=lead_s).to_pytimedelta()
        asof = pd.Timestamp(t).tz_convert("America/New_York").date()
        return VP.game_x(by_team, pam, nm, int(r.home_team), int(r.away_team), row_ts, asof)

    # ---- fit PAM shifts on training residuals (PAM-covered games only)
    cols = {f: np.full(len(train), np.nan) for f in VP.NAMES}
    rm, rt = np.zeros(len(train)), np.zeros(len(train))
    for i, (gid, r) in enumerate(train.iterrows()):
        m, t = VP.means(base_p, base_c, r)
        rm[i], rt[i] = (r.home_pts - r.away_pts) - m, (r.home_pts + r.away_pts) - t
        if pd.Timestamp(tips[int(gid)]) >= pd.Timestamp("2025-11-01", tz="UTC"):
            for f, v in x_for(gid, r, 4 * 3600 + LEAD_S).items():
                cols[f][i] = v
    art = VP.fit_shifts(rm, rt, cols, k)

    # ---- score the priced games
    rec, xs = [], []
    for gid, r in test.iterrows():
        x = x_for(gid, r, LEAD_S)
        xs.append(x)
        m0, t0 = VP.means(base_p, base_c, r)
        m1, t1 = VP.means(base_p, base_c, r, art, x)
        rec.append(dict(gid=int(gid), p_v4=VP.p_home(base_p, m0, t0), p_pam=VP.p_home(base_p, m1, t1), has_pam=bool(x),
                        pam_dm=m1 - m0))
    S = pd.DataFrame(rec).merge(rows, on="gid")
    res = dict(cut=str(CUT), n_train=int(len(train)), n_train_pam=art["n_train_games"], n_test=int(len(S)),
               n_test_with_pam=int(S.has_pam.sum()), k_ridge=k, shifts_margin=art["shift_margin"], shifts_total=art["shift_total"],
               pam_margin_shift_sd=float(S.pam_dm.std()))

    # ---- (a) pooled: MODEL_FADE entry decision per game, v4 vs v4+PAM
    def decide(p, r):
        ey, en = (rr.side_net({"market_ticker": SERIES, "y": p, "yes_ask": r.ask, "yes_bid": r.bid}, s) for s in ("YES", "NO"))
        return (None, 0.0) if max(ey, en) <= 0 else (("YES", ey) if ey >= en else ("NO", en))

    def realised(side, r):
        return 0.0 if side is None else rr.side_net({"market_ticker": SERIES, "y": r.y, "yes_ask": r.ask, "yes_bid": r.bid}, side)
    d = []
    for r in S.itertuples():
        s0, s1 = decide(r.p_v4, r)[0], decide(r.p_pam, r)[0]
        d.append(dict(gid=r.gid, s0=s0, s1=s1, n0=realised(s0, r), n1=realised(s1, r)))
    D = pd.DataFrame(d)
    D["diff"] = D.n1 - D.n0
    D["kind"] = np.where(D.s0 == D.s1, "same", np.where(D.s0.isna(), "no_bet->bet", np.where(D.s1.isna(), "bet->no_bet", "flip_side")))
    chg = D[D.kind != "same"]

    def ci(v):
        m, lo, hi = cluster_bootstrap({str(i): [x] for i, x in zip(v.index, v)})
        return dict(mean=float(m), lo=float(lo), hi=float(hi))
    sd_all = float(D["diff"].std())
    res["a_pooled"] = dict(
        decisions_v4=int(D.s0.notna().sum()), decisions_pam=int(D.s1.notna().sum()),
        changed=int(len(chg)), by_kind={k_: int(v) for k_, v in chg.kind.value_counts().items()},
        net_v4_per_game=ci(D.n0), net_pam_per_game=ci(D.n1), diff_all_games=ci(D["diff"]),
        net_on_changed_games_v4=float(chg.n0.sum()), net_on_changed_games_pam=float(chg.n1.sum()),
        diff_sum_changed=float(chg["diff"].sum()),
        sd_diff_per_game=sd_all, mde_measured=float(mde_paired(sd_all, len(D))), mde_sd030=float(mde_paired(0.30, len(D))))
    rng = np.random.default_rng(151)
    plc = []
    for _ in range(200):                                  # placebo: PAM shifts dealt to the wrong games
        perm = rng.permutation(len(S))
        pp = S.p_pam.to_numpy()[perm]
        n1 = [realised(decide(p, r)[0], r) for p, r in zip(pp, S.itertuples())]
        plc.append((float(np.mean(np.array(n1) - D.n0.to_numpy())), int(sum(decide(p, r)[0] != s for p, r, s in zip(pp, S.itertuples(), D.s0)))))
    res["a_placebo"] = dict(mean_diff_p05_p50_p95=[float(np.quantile([a for a, _ in plc], q)) for q in (.05, .5, .95)],
                            changed_p05_p50_p95=[float(np.quantile([b for _, b in plc], q)) for q in (.05, .5, .95)])

    # ---- (b) per leaf per arm, quant.retro_route (70/30 by game, the EXP-NBAMATCHUP-001 harness)
    def rr_rows(col):
        j = [dict(ticker=f"{SERIES}-{r.gid}", game_id=str(r.gid), start_time_utc=r.date, p_market=r.mid, spread=r.spread, y=r.y,
                  p_model=getattr(r, col)) for r in S.itertuples()]
        return rr.game_rows(j, "NBA", "MONEYLINE")
    b = {}
    for tag, col in (("v4", "p_v4"), ("v4_pam", "p_pam")):
        R = rr_rows(col)
        rt_ = rr.route(R)
        _, tg_ = rr.split_games(R)
        mf = {}
        for r in R:
            if rr.game_id(r) in tg_:
                x = rr.arm_nets(r)["MODEL_FADE"]
                if x is not None:
                    mf.setdefault(rr.leaf_key(r), {}).setdefault(rr.game_id(r), []).append(x)
        b[tag] = dict(fit_games=rt_["fit_games"], test_games=rt_["test_games"],
                      leaves={str(l["leaf"]): dict(arm=l["arm"], thin=l["thin"], fit_games=l["fit_games"], test_games=l["test_games"],
                                                   test_mean=l.get("test_mean"), test_lo=l.get("test_lo"), test_hi=l.get("test_hi"),
                                                   test_n_games=l.get("test_n_games")) for l in rt_["leaves"]},
                      model_fade_heldout={str(k_): dict(games=len(v), mean=float(np.mean([x for a in v.values() for x in a])))
                                          for k_, v in mf.items()})
    b["arm_changed_leaves"] = [k_ for k_ in b["v4"]["leaves"] if b["v4"]["leaves"][k_]["arm"] != b["v4_pam"]["leaves"][k_]["arm"]]
    res["b_leaves"] = b

    # ---- (c) calibration, last
    c = {}
    for col in ("p_v4", "p_pam", "mid"):
        p = S[col].clip(1e-4, 1 - 1e-4)
        c[col] = dict(brier=float(((p - S.y) ** 2).mean()), logloss=float(-(S.y * np.log(p) + (1 - S.y) * np.log(1 - p)).mean()))
    bd = ((S.p_pam - S.y) ** 2 - (S.p_v4 - S.y) ** 2)
    m, lo, hi = cluster_bootstrap({str(i): [x] for i, x in zip(S.gid, bd)})
    c["brier_pam_minus_v4"] = dict(mean=float(m), lo=float(lo), hi=float(hi))
    res["c_calibration"] = c
    safe_out(EX / out).write_text(json.dumps(res, indent=1, default=str))
    print(json.dumps(res, indent=1, default=str))


if __name__ == "__main__":
    main(sys.argv[1], *(sys.argv[2:3] or []))
