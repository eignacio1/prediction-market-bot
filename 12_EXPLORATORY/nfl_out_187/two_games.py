"""W187.2 step 6: one game with a new passer and one with lopsided absences, every price before and after, choices re-run.
Before = the server's second-price bundle without the two new keys; after = with them. Centre = the closing spread and total (no saved
Kalshi ladders for those dates). A "choice" = which side of the closing-anchored price our second price is on (game lines), or over / under
50% at a line fixed to the before median (players). No network, no ledger. usage: two_games.py <pbp_dir>   -> TWO_GAMES.md"""
import os
import shutil
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tests"), str(HERE.parent)]

from _fence import safe_out  # noqa: E402

from prediction_market_bot.board_draws import box_sources as B          # noqa: E402
from prediction_market_bot.board_draws import own_centre as OC          # noqa: E402
from prediction_market_bot.board_draws import producers as P            # noqa: E402
from prediction_market_bot.nfl_engine import matchup_book_v3 as MB      # noqa: E402
from prediction_market_bot.nfl_engine import matchup_cross as MC        # noqa: E402
from test_w179_4_playoffs import CODE, _ladder                         # noqa: E402

COLS = ["season", "week", "game_id", "game_date", "posteam", "defteam", "play_type", "epa", "success", "sack", "qb_hit", "season_type"]
NEW = ("PM_NFL_WHO_IS_OUT", "PM_NFL_NAMED_PASSER")
# on in the server's .env since 12-26, then the bundle file
LIVE = {"PM_NFL_GAME_RATING": "1", "PM_NFL_PLAYER_USAGE": "1", "PM_NFL_SIM_V4": "1"}
GAMES = (("2026_15_MIA_GB", "A new passer: MIA at GB, 2026 week 15 (Willis named for McCord on 12-19)"),
         ("2026_16_LAC_MIA", "Lopsided absences: LAC at MIA, 2026 week 16"))


def fake_root() -> Path:
    """The source reads models and player weeks under ROOT; point it at this folder's own copies."""
    root = safe_out(HERE / "_raw" / "root" / "x").parent
    for link, target in ((root / "models", ROOT / "models"), (root / "exp_output" / "NFL" / "passyds_cache", HERE / "_raw" / "stats")):
        link.parent.mkdir(parents=True, exist_ok=True)
        if not link.is_symlink():
            link.symlink_to(target)
    return root


def bundle() -> dict:
    out = dict(LIVE)
    for line in (ROOT / "deploy" / "board_switches_184.env").read_text().splitlines():
        kv = line.split("#")[0].strip()
        if kv.startswith("PM_NFL_") or kv.startswith("PM_BOARD_LOW_MEM"):
            k, v = kv.split("=", 1)
            out[k] = v
    return out


def price(gid: str, on: bool, pbp: pd.DataFrame, sched: pd.DataFrame):
    env = bundle()
    for k in NEW:
        env.pop(k)
    if on:
        env.update({k: "on" for k in NEW})
    for k in [k for k in os.environ if k.startswith("PM_")]:
        del os.environ[k]
    os.environ.update(env)
    r = sched.loc[gid]
    ko = datetime.fromisoformat(f"{r.gameday}T{r.gametime}:00-05:00")
    as_of = ko - timedelta(hours=3)
    home, away = CODE.get(r.home_team, r.home_team), CODE.get(r.away_team, r.away_team)
    d = pd.Timestamp(r.gameday)
    event = f"{d:%y}{d.strftime('%b').upper()}{d:%d}{away}{home}"
    prov = MB.V3Providers()
    prov.forecaster = None
    past = pbp[~((pbp.season == r.season) & (pbp.week >= r.week))]
    tg = MC.build_team_games(past)
    prov.tg = tg.merge(past.groupby("game_id").game_date.max().reset_index(), on="game_id", how="left")
    prov.book, prov.book_id = MC.MatchupBook(prov.tg), "two_games"
    MB._V3 = prov
    scratch = safe_out(HERE / "_raw" / "two_games" / f"{'on' if on else 'off'}_{gid}")
    shutil.rmtree(scratch, ignore_errors=True)
    scratch.mkdir(parents=True)
    ts = (as_of - timedelta(minutes=5)).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with open(safe_out(scratch / f"prices_{ts[:10]}.jsonl"), "a") as f:
        _ladder(f, event, home, away, float(r.spread_line), float(r.total_line), ts)
    g = P.produce(P.Game("nfl", event, away, home, ko), as_of, source=B.NflBoxSource(str(scratch)), n_draws=8000)
    return g, float(r.spread_line), float(r.total_line)


def game_prices(g, w, line, total):
    m, t = g.home.astype(int) - g.away, g.home.astype(int) + g.away
    out = {"home wins": float(w[m > 0].sum() + 0.5 * w[m == 0].sum())}
    for d in (-7, -3, 0, 3, 7):
        out[f"home margin over {line + d:+.1f}"] = float(w[m > line + d].sum())
    for d in (-6, 0, 6):
        out[f"total over {total + d:.1f}"] = float(w[t > total + d].sum())
    return out


def one(gid, title, pbp, sched):
    got = {on: price(gid, on, pbp, sched) for on in (False, True)}
    g0, line, total = got[False]
    g1 = got[True][0]
    flat = lambda g: np.full(g.n, 1.0 / g.n)
    market = game_prices(g0, flat(g0), line, total)
    second, margins = {}, {}
    for on, (g, _, _) in got.items():
        margins[on] = OC.our_margin(g)
        w = flat(g) if margins[on] is None else OC.reweight(g, margins[on], total)["w"]
        second[on] = game_prices(g, w, line, total)
    rows = [(k, market[k], second[False][k], second[True][k], market[k]) for k in market]
    for k, v in g0.players.items():
        x = float(np.median(v))
        after = float((g1.players[k] > x).mean()) if k in g1.players else None
        rows.append((f"{k[0]} {k[1]} {k[2]} over {x:.1f}", None, float((v > x).mean()), after, 0.5))
    for k, v in g1.players.items():
        if k not in g0.players:
            x = float(np.median(v))
            rows.append((f"{k[0]} {k[1]} {k[2]} over {x:.1f}", None, None, float((v > x).mean()), 0.5))
    both = [r for r in rows if r[2] is not None and r[3] is not None]
    moved = [r for r in both if abs(r[3] - r[2]) >= 0.005]
    flips = [r for r in moved if (r[2] > r[4]) != (r[3] > r[4])]
    gone = [r for r in rows if r[3] is None]
    new = [r for r in rows if r[2] is None]
    f = lambda v: "no price" if v is None else f"{100 * v:.1f}"
    s1 = g1.inputs_stamp
    said = [f"- {k}: {s1[k]}" for k in ("who_is_out", "who_is_out_applied", "named_passer", "game_rating_out", "who_plays") if k in s1]
    lines = [f"## {title}", "",
             f"Our margin (home) {margins[False]} -> {margins[True]}; close {line:+.1f}, total {total}.", *said, "",
             f"{len(both)} prices priced both ways; {len(moved)} moved by half a cent or more; {len(flips)} choices changed; "
             f"{len(gone)} no longer priced; {len(new)} newly priced.", "",
             "| price | closing-anchored | before | after |", "|---|---|---|---|"]
    lines += [f"| {k} | {'' if m is None else f(m)} | {f(a)} | {f(b)} |" for k, m, a, b, _ in rows]
    passing = {on: sorted(f"{k[1]} {k[2]} mean {v.mean():.1f}" for k, v in got[on][0].players.items()
                          if k[2] in ("PASSATT", "PASSYDS") and (k[0] == ("away" if gid.split('_')[2] == "MIA" else "home"))) for on in got}
    return lines + [""], (gid, len(both), len(moved), len(flips), len(gone), len(new)), passing, said


def main(pbp_dir):
    pbp = pd.concat([pd.read_csv(Path(pbp_dir) / f"pbp_{y}.csv.gz", usecols=COLS, low_memory=False) for y in range(2022, 2027)])
    sched = pd.read_csv(HERE / "_raw" / "games.csv").set_index("game_id")
    B.ROOT = fake_root()
    lines = ["# One new-passer game and one lopsided game (W187.2 step 6)", "",
             "Before = the server's second-price switches without the two new ones; after = with them. Second price: no order or choice on the "
             "server reads it. Players: a choice = over or under 50% at a line fixed to the before median, so most start near 50 and cross easily.", ""]
    for gid, title in GAMES:
        out, counts, passing, said = one(gid, title, pbp, sched)
        lines += out
        print(counts, said, passing, sep="\n")
    safe_out(HERE / "TWO_GAMES.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main(sys.argv[1])
