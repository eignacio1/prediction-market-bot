"""W186.1 step 6: one quarterback-change game and one playoff game, every price before and after, and the sides re-chosen.
Change game 2025_16_CIN_MIA: our margin today v the judged version (k for 2025 = 0.430, fitted on earlier seasons), same simulated games,
re-weighted to each margin as the second price does. Playoff game, Super Bowl LX: PM_NFL_PLAYOFF_INPUTS off v on.
A "choice" = which side of the closing-anchored price (change game) or of 50% (playoff game) our number is on. No saved Kalshi quotes.
usage: two_games.py <pbp_dir>   -> TWO_GAMES.md"""
import os
import shutil
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd

import replay_2025 as R
from _fence import safe_out  # on the path through replay_2025
from prediction_market_bot.board_draws import own_centre as OC

HERE = R.HERE
K_2025 = 0.430


def draws_for(src, scratch, season_week, home, away, event, ko, spread, total):
    as_of = ko - timedelta(hours=3)
    ts = (as_of - timedelta(minutes=5)).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with open(safe_out(scratch / f"prices_{ts[:10]}.jsonl"), "a") as f:
        R._ladder(f, event, home, away, spread, total, ts)
    return R.P.produce(R.P.Game("nfl", event, away, home, ko), as_of, source=src, n_draws=8000)


def source(switch, pbp, season):
    os.environ[R.playoffs.FLAG] = switch
    prov = R.MB.V3Providers()
    prov.forecaster = None
    tg = R.MC.build_team_games(pbp)
    prov.tg = tg.merge(pbp.groupby("game_id").game_date.max().reset_index(), on="game_id", how="left")
    prov.book, prov.book_id = R.MC.MatchupBook(prov.tg), "two_games"
    R.MB._V3 = prov
    scratch = safe_out(HERE / "_raw" / "two_games" / f"{switch}_{season}")
    shutil.rmtree(scratch, ignore_errors=True)
    scratch.mkdir(parents=True)
    return R.B.NflBoxSource(str(scratch)), scratch


def prices(g, w, line, total):
    m, t = g.home.astype(int) - g.away, g.home.astype(int) + g.away
    out = {"home wins": float(w[m > 0].sum() + 0.5 * w[m == 0].sum())}
    for d in (-7, -3, 0, 3, 7):
        out[f"home margin over {line + d:+.1f}"] = float(w[m > line + d].sum())
    for d in (-6, 0, 6):
        out[f"total over {total + d:.1f}"] = float(w[t > total + d].sum())
    for k, v in g.players.items():
        base = float(np.median(v))
        out[f"player {k} over {base:.1f}"] = float(w[v > base].sum())
    return out


def table(title, before, after, market, note, vs="side of the closing-anchored price"):
    keys = [k for k in before if after.get(k) is not None]
    moved = [k for k in keys if abs(after[k] - before[k]) >= 0.005]
    ref = (lambda k: 0.5) if market is None else (lambda k: market[k])
    flips = [k for k in moved if (before[k] > ref(k)) != (after[k] > ref(k))]
    lines = [f"## {title}", "", note, "",
             f"{len(keys)} prices; {len(moved)} moved by half a cent or more; {len(flips)} changed {vs}.", "",
             "| price | closing-anchored | before | after |" if market else "| price | before | after |", "|---|---|---|---|" if market else "|---|---|---|"]
    lines += [f"| {k} |" + (f" {100 * market[k]:.1f} |" if market else "") + f" {100 * before[k]:.1f} | {100 * after[k]:.1f} |" for k in keys]
    return lines + [""], (len(keys), len(moved), len(flips))


def main(pbp_dir):
    R.playoffs.FROM_SEASON = 2025
    pbp = pd.concat([pd.read_csv(Path(pbp_dir) / f"pbp_{y}.csv.gz", usecols=R.COLS, low_memory=False) for y in range(2022, 2026)])
    games = pd.read_csv(HERE / "_cache" / "games.csv").set_index("game_id")
    nfl = pd.read_csv(HERE / "_raw" / "nflverse" / "games.csv").set_index("game_id")
    lines, counts = ["# One change game and one playoff game (W186.1 step 6)", ""], []

    # 1. the change game: CIN at MIA, 2025 week 16, MIA benched its starter 3 days out
    r, x = nfl.loc["2025_16_CIN_MIA"], games.loc["2025_16_CIN_MIA"]
    ko = datetime.fromisoformat(f"{r.gameday}T{r.gametime}:00-05:00")
    home, away = R.CODE.get(r.home_team, r.home_team), R.CODE.get(r.away_team, r.away_team)
    d = pd.Timestamp(r.gameday)
    src, scratch = source("on", pbp[~((pbp.season == 2025) & (pbp.week >= 16))], "chg")
    g = draws_for(src, scratch, None, home, away, f"{d:%y}{d.strftime('%b').upper()}{d:%d}{away}{home}", ko, float(r.spread_line), float(r.total_line))
    judged = float(x.known - K_2025 * x.drop_known)
    line, total = float(r.spread_line), float(r.total_line)
    w = lambda margin: OC.reweight(g, margin, total)["w"]
    out, c = table("CIN at MIA, 2025 week 16", prices(g, w(float(x.today)), line, total), prices(g, w(judged), line, total),
                   prices(g, w(line), line, total),
                   f"Our margin (home) {x.today:+.2f} -> {judged:+.2f} (dated starter alone {x.known:+.2f}); close {line:+.1f}; result {x.y:+.0f}. "
                   "Picked as a large move, so it is not typical. These are second-price numbers: no order or choice on the server reads them.")
    lines += out
    counts.append(c)

    # 2. the playoff game: Super Bowl LX
    r = R._playoffs().sort_values("week").iloc[-1]
    ko = datetime.fromisoformat(r.kickoff_utc.replace("Z", "+00:00"))
    home, away = R.CODE.get(r.home, r.home), R.CODE.get(r.away, r.away)
    got = {}
    for switch in ("off", "on"):
        src, scratch = source(switch, pbp, "po")
        g = draws_for(src, scratch, None, home, away, R._suffix(r), ko, float(r.spread_line), float(r.total_line))
        flat = np.full(g.n, 1.0 / g.n)
        got[switch] = (g, prices(g, flat, float(r.spread_line), float(r.total_line)))
    # player prices are read at the same lines both ways (the switch-off medians)
    g0, a = got["off"]
    g1, b = got["on"]
    for k, v in g0.players.items():
        key = f"player {k} over {float(np.median(v)):.1f}"
        b[key] = float((g1.players[k] > float(np.median(v))).mean()) if k in g1.players else b.get(key)
    out, c = table(f"Super Bowl LX ({away} at {home}), playoff games off -> on", a, b, None,
                   "No market price for players here. A side = over or under 50% at a line fixed to the switch-off median, so most "
                   "start near 50 and cross easily.", "side of 50%")
    lines += out
    counts.append(c)
    safe_out(HERE / "TWO_GAMES.md").write_text("\n".join(lines) + "\n")
    print(counts)
    print("\n".join(lines))


if __name__ == "__main__":
    main(sys.argv[1])
