"""W168.4: NFL player props without availability, with w167_3 (pro rata) and with w168_4 (measured shares), against the market.
Descriptive, not a test. Player props only: the H-POOLED-1 population is game handicap lines, none of which is priced here.

    python3 12_EXPLORATORY/availability_pit/measure_w168_4.py --cache <week stats + games.parquet> --archive <PRICE_ARCHIVE> --settled <dir>

Price time = kickoff - 5 min; inactives stamped strictly before it; roster from weeks before the game's week; outcome = Kalshi's own
settlement (settlements.py). A market settled "scalar" (the player never took the field) has no yes/no outcome and is not scored.
Scored set: teammate markets whose price either version moved."""
import argparse
import json
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "12_EXPLORATORY"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _fence import safe_out  # noqa: E402
from measure import logloss, quotes  # noqa: E402
from prediction_market_bot.nfl_engine import board_v2 as B2, combo_price as CP, player_layer as PL  # noqa: E402
from prediction_market_bot.nfl_engine.draws_adapter import roster_asof  # noqa: E402
from prediction_market_bot.pregame_shadow.nfl_schedule_index import kalshi_to_nflverse as to_nfl  # noqa: E402
from prediction_market_bot.quant.inference import cluster_bootstrap  # noqa: E402

TIGHT = 0.10


def interval(x: pd.DataFrame, col) -> str:
    by = {g: list(v) for g, v in col.groupby(x.game_id)}
    mean, lo, hi = cluster_bootstrap(by)
    return f"{mean:+.4f} [{lo:+.4f}, {hi:+.4f}]"


def table(x: pd.DataFrame, name: str, arms=("base", "w167_3", "w168_4", "mid")) -> dict:
    if not len(x):
        return dict(name=name, n=0)
    ll = {a: pd.Series([logloss(p, y) for p, y in zip(x[a], x.y)], index=x.index) for a in arms}
    res = dict(name=name, n=len(x), games=int(x.game_id.nunique()), yes_rate=round(float(x.y.mean()), 3),
               log_loss={a: round(float(v.mean()), 4) for a, v in ll.items()}, mean_price={a: round(float(x[a].mean()), 3) for a in arms},
               vs_base={a: interval(x, ll[a] - ll["base"]) for a in arms if a != "base"},
               vs_market={a: interval(x, ll[a] - ll["mid"]) for a in arms if a != "mid"})
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", type=Path, required=True)
    ap.add_argument("--archive", type=Path, required=True)
    ap.add_argument("--settled", type=Path, required=True)
    a = ap.parse_args()
    snaps = ROOT / "qualitative_data/archive_vendor/snapshots/live/nfl"
    sched = pd.read_parquet(a.cache / "games.parquet")
    layer = PL.load_frozen(ROOT / "models")
    weeks = PL.load_week_stats(a.cache, range(2018, 2027), PL.RUNTIME_COLS)
    settled: dict = {}
    for f in sorted(a.settled.glob("KXNFL*.json")):
        settled.update(json.loads(f.read_text()))

    days = {p.name[len("inactives-"):-len(".jsonl")] for p in snaps.glob("inactives-*.jsonl")}
    games = []
    for r in sched[(sched.season == 2026) & sched.gameday.isin(days)].itertuples():
        kick = datetime.fromisoformat(f"{r.gameday}T{r.gametime}").replace(tzinfo=ZoneInfo("America/New_York")).astimezone(timezone.utc)
        price_time = kick - timedelta(minutes=5)
        inact, at = PL.inactives_as_of(snaps, price_time, r.home_team, r.away_team)
        if at is None:                      # no snapshot before the price time: the two arms are identical, nothing to score
            continue
        games.append(dict(game_id=r.game_id, week=int(r.week), home=r.home_team, away=r.away_team, line=float(r.spread_line),
                          total=float(r.total_line), date=datetime.fromisoformat(r.gameday).strftime("%y%b%d").upper(),
                          price_time=price_time, inactives=inact))
    mkt = quotes(a.archive, games)

    lib = B2.build_library(sched, before_season=2026)
    rows, counts = [], Counter()
    for g in games:
        base = roster_asof(layer, weeks, 2026, g["week"])
        rosters = {"base": base,
                   "w167_3": PL.apply_inactives(base, g["inactives"], PL.AVAILABILITY_VERSION)[0],
                   "w168_4": PL.apply_inactives(base, g["inactives"], PL.SHARE_VERSION)[0]}
        pricers = {k: PL.PlayerPricer(layer, v) for k, v in rosters.items()}
        board = B2.price_board(lib, g["line"], g["total"])
        for t, (bid, ask, _) in mkt[g["game_id"]].items():
            leg = CP.parse_leg(t, "yes")
            if leg.kind != "player":
                continue
            k_away, k_home = g["codes"]
            pt = PL.parse_player_tail(leg.player, (k_home, k_away))
            if pt is None:
                counts["unparseable"] += 1
                continue
            out = (to_nfl(pt[0]), pt[1]) in rosters["w167_3"].out
            result = settled.get(t, [""])[0]
            if out:
                counts[f"listed_out_settled_{result or 'open'}"] += 1
                continue
            vec = {k: p.leg_prob(leg, board, k_home, k_away, to_nfl) for k, p in pricers.items()}
            if vec["base"][0] is None:
                counts["unpriced_" + str(vec["base"][1])] += 1
                continue
            p = {k: float(board.p @ v[0]) for k, v in vec.items()}
            if max(abs(p["w167_3"] - p["base"]), abs(p["w168_4"] - p["base"])) <= 1e-9:
                counts["unmoved"] += 1
                continue
            if result not in ("yes", "no"):
                counts[f"moved_not_scored_{result or 'open'}"] += 1
                continue
            rows.append(dict(game_id=g["game_id"], week=g["week"], ticker=t, stat=leg.stat, **p, bid=bid, ask=ask,
                             mid=(bid + ask) / 2.0, y=int(result == "yes")))
    x = pd.DataFrame(rows)
    tight = x[(x.bid > 0) & (x.ask < 1) & (x.ask - x.bid <= TIGHT)]
    res = dict(games_with_a_pit_snapshot=len(games), games=[g["game_id"] for g in games], counts=dict(sorted(counts.items())),
               tables=[table(tight, "teammates, tight quote"), table(tight[tight.week < 15], "tight, the 27 W167.3 games"),
                       table(tight[tight.week >= 15], "tight, games since"), table(x, "teammates, any quote")]
               + [table(v, f"tight, {s}") for s, v in tight.groupby("stat")],
               mean_abs_move={k: round(float((x[k] - x.base).abs().mean()), 4) for k in ("w167_3", "w168_4")})
    safe_out("availability_pit/w168_4_nfl.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res["counts"]), res["games_with_a_pit_snapshot"], res["mean_abs_move"])
    for t in res["tables"]:
        print(json.dumps(t))


if __name__ == "__main__":
    main()
