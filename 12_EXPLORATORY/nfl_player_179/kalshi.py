"""W179.6 the sharper ruler: distance from each model's expected number to the one Kalshi's 2025 ladders imply (30 games, weeks 15-17),
and the touchdown log loss on W175.1's 274 judge rows. No bet is tested.
    python3.11 -I 12_EXPLORATORY/nfl_player_179/kalshi.py <data_dir> <ladder shard dir>"""
import csv
import glob
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
sys.argv, ARGS = sys.argv[:2], sys.argv[1:]
sys.path[:0] = [str(HERE), str(EXP / "nfl_props_shape"), str(EXP.parent / "src")]

import numpy as np
import pandas as pd

sys.path.append(str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402
import base_run as BR
import study as S
from prediction_market_bot.board_draws import legs as L

SERIES = dict(KXNFLREC="rec", KXNFLRECYDS="recyd", KXNFLRSHYDS="rushyd", KXNFLPASSYDS="passyd")
MON = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()
FIX = {"LA": "LAR", "JAX": "JAC"}
N_GAMES = 30


def implied_mean(rungs):
    """Area under the ladder's survival curve: (0, 1), the rungs made non-increasing, then an exponential tail."""
    pts = sorted((float(r["line"]), float(r["mid"])) for r in rungs)
    x = np.array([0.0] + [a for a, _ in pts])
    p = np.minimum.accumulate(np.array([1.0] + [b for _, b in pts]))
    area = float(((p[1:] + p[:-1]) / 2 * np.diff(x)).sum())
    if p[-1] > 0.01 and p[-2] > p[-1]:
        area += float(p[-1] * (x[-1] - x[-2]) / np.log(p[-2] / p[-1]))
    elif p[-1] > 0.01:
        area += float(p[-1] * (x[-1] - x[-2]))
    return area


def main():
    stats, T, g, report = S.load()
    TW = S.team_weeks(T, g, report)
    A = S.actual_map(g)
    base = S.old_table(stats, g, T, report)
    P = json.loads((HERE / "params.json").read_text())["params"]
    summ = S.summaries(TW, P, (2025, 2026))
    new = S.predict(summ, A, P, S.volume(T, P["volume"]), (2025,))
    key = ["season", "week", "team", "pid"]
    d = new.merge(base, on=key, how="left")

    games = S.read("games.csv")
    games = games[(games.season == 2025) & (games.game_type == "REG") & games.week.between(15, 17)]
    by_suffix = {}
    for r in games.itertuples():
        dt = pd.Timestamp(r.gameday)
        by_suffix[f"{dt:%y}{MON[dt.month-1]}{dt:%d}{FIX.get(r.away_team, r.away_team)}{FIX.get(r.home_team, r.home_team)}"] = r
    recs = {}
    for f in glob.glob(ARGS[1] + "/nfl_*of*.jsonl"):
        for line in open(f):
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            if rec["suffix"] in by_suffix:
                recs[rec["suffix"]] = rec
    use = sorted(recs, key=lambda s: (by_suffix[s].gameday, s))[:N_GAMES]
    codes = {(r.week, r.team, r.code): r.player_id for r in stats[stats.season == 2025].itertuples()}
    latest = {(r.team, r.code): r.player_id for r in stats[stats.season == 2025].sort_values("week").itertuples()}
    rows, unmatched = [], 0
    for suf in use:
        gm = by_suffix[suf]
        teams = dict(home=gm.home_team, away=gm.away_team)
        for series, stat in SERIES.items():
            fam = recs[suf]["families"].get(series)
            if not fam or not fam["markets"]:
                continue
            for (side, player, _), rungs in BR.ladders_of(recs[suf], series).items():
                if len(rungs) < 3:
                    continue
                pid = codes.get((gm.week, teams[side], player)) or latest.get((teams[side], player))
                hit = d[(d.week == gm.week) & (d.team == teams[side]) & (d.pid == pid)]
                if hit.empty:
                    unmatched += 1
                    continue
                h = hit.iloc[0]
                rows.append(dict(game=suf, stat=stat, pid=pid, kalshi=implied_mean(rungs), old=h.get("old_" + stat), new=h["new_" + stat],
                                 actual=getattr(A[(2025, gm.week, teams[side], pid)], stat)))
    r = pd.DataFrame(rows)
    out = dict(games=len(use), unmatched_ladders=unmatched, distance={})
    for stat, v in list(r.groupby("stat")) :
        both = v.dropna(subset=["old"])
        diff = (both.new - both.kalshi).abs() - (both.old - both.kalshi).abs()
        est, lo, hi, _ = S.boot(diff.to_numpy(), both.game.to_numpy())
        only = v[v.old.isna()]
        out["distance"][stat] = dict(
            rows=len(both), games=int(both.game.nunique()), old=float((both.old - both.kalshi).abs().mean()),
            new=float((both.new - both.kalshi).abs().mean()), diff=est, lo=lo, hi=hi,
            lean_old=float((both.old - both.kalshi).mean()), lean_new=float((both.new - both.kalshi).mean()),
            sq_actual_old=float(((both.old - both.actual) ** 2).mean()), sq_actual_new=float(((both.new - both.actual) ** 2).mean()),
            sq_actual_kalshi=float(((both.kalshi - both.actual) ** 2).mean()),
            new_only_rows=len(only), new_only_distance=float((only.new - only.kalshi).abs().mean()) if len(only) else None)

    # touchdowns: W175.1's split, rebuilt from the old model's priced rows
    old = pd.read_csv(HERE / "td_priced.csv")
    order = {gid: i for i, gid in enumerate(dict.fromkeys(old.game))}
    judge = old[[order[x] % 2 == 1 for x in old.game]]
    judge = judge[judge.played == 1].copy()
    src = [x for x in csv.DictReader(open(EXP / "scorer_props" / "rows.csv")) if x["sport"] == "NFL" and x["season"] == "2025"]
    info = {x["ticker"]: x for x in src}
    lam = {(x.week, x.team, x.pid): x.new_td for x in new.itertuples()}

    def price(ticker):
        x = info[ticker]
        _, week, away, home = x["game"].split("_")
        lg = L.parse_ticker(ticker.replace("KXNFLANYTD", "KXNFLTD") + "-1")
        team = home if lg.side == "home" else away
        pid = codes.get((int(week), team, lg.player)) or latest.get((team, lg.player))
        v = lam.get((int(week), team, pid))
        return np.nan if v is None else 1 - np.exp(-v)

    def ll(p, y):
        p = np.clip(p, 1e-4, 1 - 1e-4)
        return -(y * np.log(p) + (1 - y) * np.log(1 - p))

    judge["new"] = [price(t) for t in judge.ticker]
    both = judge.dropna(subset=["new"])
    res = dict(judge_rows=len(judge), priced_by_new=len(both), logloss={k: float(ll(both[k], both.y).mean()) for k in ("mid", "raw", "new")},
               mean_p={k: float(both[k].mean()) for k in ("mid", "raw", "new")}, base_rate=float(both.y.mean()))
    for label, ref in (("new_minus_old", "raw"), ("new_minus_kalshi", "mid")):
        est, lo, hi, _ = S.boot((ll(both.new, both.y) - ll(both[ref], both.y)).to_numpy(), both.game.to_numpy())
        res[label] = dict(diff=est, lo=lo, hi=hi)
    # rows only the new model can price (2025, played, in the judge games)
    games_j = set(judge.game)
    have = set(old.ticker)
    extra = [(price(t), float(x["settle"]), float(x["bid"]) / 2 + float(x["ask"]) / 2) for t, x in info.items()
             if t not in have and x["game"] in games_j and x["played"] == "1"]
    extra = [e for e in extra if not np.isnan(e[0])]
    if extra:
        p, y, m = map(np.array, zip(*extra))
        res["new_only"] = dict(rows=len(extra), logloss_new=float(ll(p, y).mean()), logloss_kalshi=float(ll(m, y).mean()))
    out["touchdown"] = res
    safe_out(HERE / "kalshi.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
