"""W178.4 step 6: the nightly score over ten saved nights of 2025-26 against ``nba_joined_run/engine_vs_kalshi.py``, then the "so what".

The engine means are the offline comparison's own (fold fitted before the season), so what is checked is the nightly job: which contract it
takes, the price it computes from the ticker, the settlement, the night's averages. The server's frozen coefficients are step 2's parity check.
Quotes: the T3 (an hour before tip) rows of ``reason_score/oof_scores.csv.gz``, written as a price archive with a stand-in tip time.
``l25`` is pilot.py's: team form over the last 25 residuals, coefficient fitted on late games of the three earlier seasons.
Nothing is written inside the repo.

Ticker numbering differs by season. 2025-26 ``-DET12`` paid at 13 or more (the archive's strike 12.5; 0 of 65 rows at exactly 12 settled yes);
2026-27 ``-DET12`` pays at 12 or more (GG-2084, settled markets). The nightly reads this season's rule, so the old tickers are rewritten to it.
A saved winner row can name one team in the ticker and carry the other's quotes (``yes``); the ticker is rewritten to ``yes``.

Usage (repo root): PYTHONPATH=src:scripts:. python3 12_EXPLORATORY/nba_season_shifts/replay_ten_nights.py <NBA_EVENTS root> <W177.1 cache>"""
import json
import sys
import tempfile
from collections import Counter
from dataclasses import replace
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
sys.path[:0] = [str(EXP / "nba_joined_run"), str(EXP)]
import engine_vs_kalshi as E  # noqa: E402
import engine_vs_kalshi_nightly as N  # noqa: E402
from _fence import safe_out  # noqa: E402
from prediction_market_bot.board_draws.challenger import registry_names  # noqa: E402
from prediction_market_bot.board_draws.legs import parse_ticker  # noqa: E402
from prediction_market_bot.decision_trees.leaf_map import LeafMap  # noqa: E402
from prediction_market_bot.nba_engine import joint as J  # noqa: E402

NIGHTS, SEED, MOVE = 10, 20261224, 0.02


def l25_shift() -> dict:
    """{(date, home, away): points of home margin} for 2025-26."""
    d = pd.read_csv(EXP / "nba_joined_run" / "season_table.csv.gz")
    d["res"] = d.margin - d.eng_margin
    feat = {}
    for _s, g in d.groupby("season"):
        hist, played = {}, {}
        for _day, x in g.sort_values("date").groupby("date"):
            for r in x.itertuples():
                f = lambda t: sum(hist.get(t, [])[-25:]) / (len(hist.get(t, [])[-25:]) + 25)
                feat[r.Index] = (f(r.home) - f(r.away), (played.get(r.home, 0) + played.get(r.away, 0)) / 2)
            for r in x.itertuples():
                for t, v in ((r.home, r.res), (r.away, -r.res)):
                    hist.setdefault(t, []).append(v)
                    played[t] = played.get(t, 0) + 1
    d["l25"], d["gp"] = [feat[i][0] for i in d.index], [feat[i][1] for i in d.index]
    tr = d[(d.season < 2026) & (d.gp >= 50)]
    b = float((tr.l25 * tr.res).sum() / (tr.l25 ** 2).sum())
    print(f"l25 coefficient {b:.3f} (late games of earlier seasons, n {len(tr)})")
    return {(str(r.date)[:10], r.home, r.away): b * r.l25 for r in d[d.season == 2026].itertuples()}


def this_season(q) -> str:
    """A 2025-26 spread or total ticker in the 2026-27 numbering: the number is the least value that pays."""
    if q.family == "winner":          # the archive's quotes belong to the ``yes`` team, which the saved ticker does not always name
        return q.ticker.rsplit("-", 1)[0] + "-" + q.yes
    head = q.ticker.rstrip("0123456789")
    return head + str(int(q.ticker[len(head):]) + 1)


def main(root: str, cache: str) -> None:
    p, games = E.engine(Path(root), Path(cache))
    oof = pd.read_csv(EXP / "reason_score" / "oof_scores.csv.gz")
    oof = oof[oof.game.isin(games)]
    t3 = oof[oof.band == "T3"]
    per_day = t3.groupby("date").game.nunique()
    days = sorted(np.random.default_rng(SEED).choice(sorted(per_day[per_day >= 3].index), NIGHTS, replace=False))
    t3 = t3[t3.date.isin(days)].copy()
    t3["mid"] = (t3.bid + t3.ask) / 2
    night_games = t3[["date", "game"]].drop_duplicates()
    print("nights", " ".join(days))

    # ---- the nightly job over these nights
    with tempfile.TemporaryDirectory(dir=safe_out("nba_season_shifts/_tmp/x").parent) as tmp:
        tmp = Path(tmp)
        sched, results, archive = {}, {}, {}
        for r in night_games.itertuples():
            g = games[r.game]
            tip = datetime.fromisoformat(r.date).replace(hour=23, tzinfo=timezone.utc)
            sched.setdefault(r.date, []).append((g["away"], g["home"], tip))
            results[(r.date, g["away"], g["home"])] = (g["hs"] - g["aws"], g["hs"] + g["aws"])
            seen = (tip - N.LEAD - timedelta(minutes=1)).strftime("%Y-%m-%dT%H:%M:%SZ")
            for q in t3[t3.game == r.game].itertuples():
                if q.family in N.SERIES:
                    archive.setdefault(r.date, []).append(json.dumps(dict(run_ts=seen, ticker=this_season(q), yes_bid=q.bid, yes_ask=q.ask)))
        for day, lines in archive.items():
            safe_out(tmp / f"prices_{day}.jsonl").write_text("\n".join(lines) + "\n")

        def variants(day, away, home, at):
            g = games[N.suffix(day, away, home)]
            return p, {"plain": g["today"], "who": g["who"], "ours": g["who"]}, {"pieces": {}, "who_plays": True}

        nights = []
        for day in days:
            nights += N.run(tmp / "out", sched, results, tmp, variants, date.fromisoformat(day) + timedelta(days=1), only=day)
        lines = N.load_lines(tmp / "out" / "games.jsonl")

    rows = t3.assign(new=[this_season(q) for q in t3.itertuples()]).set_index("new")
    worst, ymiss, checked = 0.0, 0, 0
    for g in lines:
        key = N.suffix(g["date"], g["away"], g["home"])
        for fam, m in g.get("markets", {}).items():
            q = rows.loc[m["ticker"]]
            for name, which in (("plain", "today"), ("who", "who")):
                worst = max(worst, abs(m["p"][name] - E.prob(p, games[key], which, fam, q.yes, q.strike)))
            ymiss += int(m["y"] != q.y)
            checked += 1
    brier_worst = 0.0
    for n in nights:
        for fam, rec in n["brier"].items():
            have = [(g, g["markets"][fam]["ticker"])
                    for g in lines if g["date"] == n["date"] and fam in g.get("markets", {})]
            for name, which in (("plain", "today"), ("who", "who")):
                off = np.mean([100 * (E.prob(p, games[N.suffix(g["date"], g["away"], g["home"])], which, fam, rows.loc[t].yes,
                                              rows.loc[t].strike) - rows.loc[t].y) ** 2 for g, t in have])
                brier_worst = max(brier_worst, abs(off - rec[name]) / 100)
            off = np.mean([100 * (rows.loc[t].mid - rows.loc[t].y) ** 2 for _g, t in have])
            brier_worst = max(brier_worst, abs(off - rec["kalshi"]) / 100)
    scored = sum("missing" not in g for g in lines)
    print(f"nightly games {len(lines)}, scored {scored}, contracts checked {checked}: worst price difference {worst:.6f}, "
          f"settlement mismatches {ymiss}, worst night Brier difference {brier_worst:.6f}")

    # ---- every line of those games: the closed form the nightly uses against the offline one, from the ticker alone
    every = 0.0
    for q in t3[t3.family.isin(N.SERIES)].itertuples():
        leg, g = parse_ticker(this_season(q)), games[q.game]
        n = 1 if q.family == "winner" else leg.line
        for which in ("today", "who"):
            every = max(every, abs(N.price(p, q.family, *g[which], leg.side, n) - E.prob(p, g, which, q.family, q.yes, q.strike)))
    print(f"all {int(t3.family.isin(N.SERIES).sum())} winner/spread/total lines: worst difference {every:.6f}")
    print("\n" + nights[0]["line"])

    # ---- so what
    shift = l25_shift()
    lm, shifts = LeafMap.load(), {}
    for r in night_games.itertuples():
        g = games[r.game]
        shifts[r.game] = shift[(r.date, g["home"], g["away"])]
    s = np.abs(list(shifts.values()))
    print(f"l25 shift over {len(s)} games: mean |{s.mean():.2f}| pts, p90 {np.quantile(s, .9):.2f}, max {s.max():.2f}")
    prev = oof[oof.band == "H2"].set_index("ticker")
    tally: dict = {}
    moves: list = []
    for q in t3.itertuples():
        g = games[q.game]
        both = dict(g, both=(g["who"][0] + shifts[q.game], g["who"][1]))
        pp = {k: E.prob(p, both, k, q.family, q.yes, q.strike) for k in ("today", "who", "both")}
        series = q.ticker.split("-")[0]
        before = float((prev.loc[q.ticker].bid + prev.loc[q.ticker].ask) / 2) if q.ticker in prev.index else None
        row = lm.row_for("NBA", registry_names(series)[1], "T3", q.mid, before, ticker=q.ticker, yes_bid=q.bid, yes_ask=q.ask)
        dec = {k: lm.decide(row, v) for k, v in pp.items()}
        t = tally.setdefault(q.family, dict(lines=0, moved_both=0, moved_l25=0, arm_both=0, arm_l25=0, model_leaf=0))
        t["lines"] += 1
        t["moved_both"] += abs(pp["both"] - pp["today"]) >= MOVE
        t["moved_l25"] += abs(pp["both"] - pp["who"]) >= MOVE
        t["arm_both"] += (dec["both"].arm, dec["both"].side) != (dec["today"].arm, dec["today"].side)
        t["arm_l25"] += (dec["both"].arm, dec["both"].side) != (dec["who"].arm, dec["who"].side)
        t["model_leaf"] += dec["both"].arm == "MODEL_FADE" or str(dec["both"].reason).startswith("model_fade")
        if (dec["both"].arm, dec["both"].side) != (dec["today"].arm, dec["today"].side):
            moves.append(f"{q.family}: {dec['today'].arm} {dec['today'].side} -> {dec['both'].arm} {dec['both'].side}")
    for k, v in tally.items():
        print(k, {a: int(b) for a, b in v.items()})
    total = {a: int(sum(v[a] for v in tally.values())) for a in next(iter(tally.values()))}
    print("all", total)
    print("arm changes, plain engine to who plays + l25:", dict(Counter(moves)))
    w = np.abs([games[g]["who"][0] - games[g]["today"][0] for g in shifts])
    wt = np.abs([games[g]["who"][1] - games[g]["today"][1] for g in shifts])
    print(f"who plays over the same games: margin moves mean {w.mean():.2f} pts, total mean {wt.mean():.2f}")

    # ---- player points: only the team's mean points reach a player, and l25 moves it by half the margin shift
    ros = J.JointRoster(tuple(f"p{i}" for i in range(9)), (35, 33, 31, 29, 27, 22, 19, 16, 14),
                        {"points": (27, 21, 17, 14, 10, 9, 7, 5, 4), "rebounds": (5,) * 9, "assists": (3,) * 9, "threes": (1.5,) * 9}, 114.0)
    top = float(s.max())
    out = {}
    for mean in (114.0, 114.0 + top / 2):
        rng = np.random.default_rng(SEED)
        pts = np.clip(np.rint(rng.normal(mean, 11.0, 200_000)), 60, None)
        d = J.simulate_team(pts, np.abs(rng.normal(0, 13.0, 200_000)), replace(ros, team_mean_pts=mean), rng, J.JointParams())
        out[mean] = d.stat["points"]
    a, b = out.values()
    worst_prop = max(abs((b[:, i] >= k).mean() - (a[:, i] >= k).mean()) for i in range(9) for k in (5, 10, 15, 20, 25, 30))
    print(f"player points, stand-in roster, the largest l25 shift of the ten nights ({top:.2f} pts): largest price move {100 * worst_prop:.2f}c")


if __name__ == "__main__":
    main(*sys.argv[1:3])
