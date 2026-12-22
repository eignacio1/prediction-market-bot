"""W167.3: price every NFL game the vendored inactives cover with and without them. Descriptive, not a test.

    python3 12_EXPLORATORY/availability_pit/measure.py --data <checkout holding exp_output/>

Price time = kickoff - 5 min. Inactives: snapshot_at_utc strictly before it (player_layer.inactives_as_of). Roster rates: player-weeks
before the game's week. Board: nflverse spread / total line, identical in both arms. Market: last PRICE_ARCHIVE row at or before the
price time. H-POOLED-1 population (games from 2026-12-14) is skipped before anything is priced or settled."""
import argparse
import gzip
import json
import math
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "12_EXPLORATORY"))
from _fence import safe_out  # noqa: E402
from prediction_market_bot import io_jsonl  # noqa: E402
from prediction_market_bot.nfl_engine import board_v2 as B2, combo_price as CP, player_layer as PL  # noqa: E402
from prediction_market_bot.nfl_engine.draws_adapter import roster_asof  # noqa: E402
from prediction_market_bot.pregame_shadow.nfl_schedule_index import kalshi_to_nflverse as to_nfl  # noqa: E402

SEALED_FROM = datetime(2026, 12, 14, tzinfo=timezone.utc)
TIGHT = 0.10          # widest quote used for log loss
CLIP = 1e-4


def stamp(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def quotes(archive: Path, games: list) -> dict:
    """{game_id: {ticker: (yes_bid, yes_ask, run_ts)}}: the last quote at or before the game's price time."""
    by_day = {}
    for g in games:
        for d in (g["price_time"] - timedelta(days=1), g["price_time"]):
            by_day.setdefault(d.date().isoformat(), None)
    out = {g["game_id"]: {} for g in games}
    index = {(g["date"], g["away"], g["home"]): g for g in games}
    for day in sorted(by_day):
        p = archive / f"prices_{day}.jsonl"
        if not (p.exists() or p.with_name(p.name + ".gz").exists()):
            print("MISSING price archive", day)
            continue
        if True:   # io_jsonl reads plain or compressed days (test_w119_4_readers)
            for line in io_jsonl.iter_lines(p):
                if '"KXNFL' not in line:
                    continue
                r = json.loads(line)
                parts = r["ticker"].split("-")
                if len(parts) < 3:
                    continue
                date, teams = parts[1][:7], parts[1][7:]
                g = next((index[k] for i in (2, 3) if (k := (date, to_nfl(teams[:i]), to_nfl(teams[i:]))) in index), None)
                if g is None or r.get("status") != "active":
                    continue
                at = stamp(r["run_ts"])
                old = out[g["game_id"]].get(r["ticker"])
                if at <= g["price_time"] and (old is None or at >= old[2]):
                    out[g["game_id"]][r["ticker"]] = (float(r.get("yes_bid") or 0), float(r.get("yes_ask") or 1), at)
                    g["codes"] = next((teams[:i], teams[i:]) for i in (2, 3) if (date, to_nfl(teams[:i]), to_nfl(teams[i:])) in index)
        print("read", day, flush=True)
    return out


def logloss(p, y):
    p = min(max(p, CLIP), 1 - CLIP)
    return -math.log(p if y else 1 - p)


def report(per_game, rows, sealed):
    d = pd.DataFrame(rows)
    d["delta"] = d.avail - d.base
    d["mid"] = (d.bid + d.ask) / 2.0
    d["tight"] = (d.bid > 0) & (d.ask < 1) & (d.ask - d.bid <= TIGHT)
    moved = d[d.delta.abs() > 1e-9]
    print("games", len(per_game), "with a snapshot read", sum(bool(g["teams_listed"]) for g in per_game),
          "with a prop input changed", sum(g["props_changed"] > 0 for g in per_game), "sealed games skipped", sealed)
    print("players matched", sum(len(g["matched"]) for g in per_game), "nothing_to_vacate", sum(g["nothing_to_vacate"] for g in per_game),
          "unmatched", sum(g["unmatched"] for g in per_game))
    print("game-line max |delta|", max((v for g in per_game for v in g["game_line_abs_delta_max"].values()), default=None),
          "markets", sum(g["game_line_markets"] for g in per_game))
    print("prop quotes priced", len(d), "moved", len(moved), "unpriced", dict(sum((Counter(g["unpriced_prop_quotes"]) for g in per_game), Counter())))
    q = lambda x: f"n={len(x)} mean|d|={x.abs().mean():.4f} median={x.abs().median():.4f} p90={x.abs().quantile(.9):.4f} max={x.abs().max():.4f} mean signed={x.mean():+.4f}" if len(x) else "n=0"
    print("moved, teammates", q(moved[~moved.out].delta))
    print("moved, listed out", q(moved[moved.out].delta))
    for st, x in moved[~moved.out].groupby("stat"):
        print("  ", st, q(x.delta))
    for name, x in (("teammates, tight quote", moved[~moved.out & moved.tight]), ("teammates, any quote", moved[~moved.out]),
                    ("listed out, tight quote", moved[moved.out & moved.tight])):
        if not len(x):
            print(name, "n=0")
            continue
        ll = {k: np.mean([logloss(p, y) for p, y in zip(x[k], x.y)]) for k in ("base", "avail", "mid")}
        print(f"LOG LOSS {name}: n={len(x)} markets, {x.game_id.nunique()} games, without={ll['base']:.4f} with={ll['avail']:.4f} market={ll['mid']:.4f} yes_rate={x.y.mean():.3f}")
    print("listed-out players who have a stat row (list contradicted):", d[d.out & d.played].ticker.nunique())
    safe_out("availability_pit/per_game.json").write_text(json.dumps(per_game, indent=1) + "\n")
    moved.round(5).to_csv(safe_out("availability_pit/moved_props.csv"), index=False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", type=Path, required=True)
    a = ap.parse_args()
    cache = a.data / "exp_output/NFL/passyds_cache"
    snaps = ROOT / "qualitative_data/archive_vendor/snapshots/live/nfl"
    sched = pd.read_parquet(cache / "games.parquet")
    layer = PL.load_frozen(ROOT / "models")
    weeks = PL.load_week_stats(cache, range(2018, 2027))
    full = PL.load_week_stats(cache, range(2026, 2027))

    days = {p.name[len("inactives-"):-len(".jsonl")] for p in snaps.glob("inactives-*.jsonl")}    # only dates the vendored files cover
    games, sealed = [], 0
    for r in sched[(sched.season == 2026) & sched.gameday.isin(days)].itertuples():
        kick = datetime.fromisoformat(f"{r.gameday}T{r.gametime}").replace(tzinfo=ZoneInfo("America/New_York")).astimezone(timezone.utc)
        if kick >= SEALED_FROM:
            sealed += 1
            continue
        day = datetime.fromisoformat(r.gameday)
        games.append(dict(game_id=r.game_id, week=int(r.week), home=r.home_team, away=r.away_team, line=float(r.spread_line),
                          total=float(r.total_line), date=day.strftime("%y%b%d").upper(), price_time=kick - timedelta(minutes=5)))
    mkt = quotes(a.data / "exp_output/PRICE_ARCHIVE", games)

    lib = B2.build_library(sched, before_season=2026)
    rows, per_game = [], []
    for g in games:
        inact, at = PL.inactives_as_of(snaps, g["price_time"], g["home"], g["away"])
        info = dict(game_id=g["game_id"], teams_listed=sorted(inact), snapshot_at_utc=str(at), n_quotes=len(mkt[g["game_id"]]))
        per_game.append(info)
        base = roster_asof(layer, weeks, 2026, g["week"])
        avail, rep = PL.apply_inactives(base, inact)
        info.update(matched=rep["matched"], nothing_to_vacate=len(rep["nothing_to_vacate"]), unmatched=len(rep["unmatched"]))
        board = B2.price_board(lib, g["line"], g["total"])
        pb, pa = PL.PlayerPricer(layer, base), PL.PlayerPricer(layer, avail)
        changed, reasons, gl = 0, Counter(), []
        for t, (bid, ask, qat) in mkt[g["game_id"]].items():
            leg = CP.parse_leg(t, "yes")
            if leg.kind is None:
                continue
            k_away, k_home = g["codes"]
            if leg.kind == "player":
                pt = PL.parse_player_tail(leg.player, (k_home, k_away))
                v0, why = pb.leg_prob(leg, board, k_home, k_away, to_nfl)
                v1 = pa.leg_prob(leg, board, k_home, k_away, to_nfl)[0]
                if pt is None or v0 is None or v1 is None:
                    reasons[why or "player_unparseable"] += 1
                    continue
                p0, p1 = float(board.p @ v0), float(board.p @ v1)
                team, code = to_nfl(pt[0]), pt[1]
                stat_row = full[(full.week == g["week"]) & (full.team == team) & (full.code == code)]
                y = int(stat_row[list(PL.STATS[leg.stat]["cols"])].fillna(0).to_numpy().sum() >= leg.lo)
                rows.append(dict(game_id=g["game_id"], ticker=t, stat=leg.stat, out=(team, code) in avail.out, played=bool(len(stat_row)),
                                 base=p0, avail=p1, bid=bid, ask=ask, y=y))
                changed += abs(p1 - p0) > 1e-9
            else:
                q0 = CP.price_combo(board, k_home, k_away, [(t, "yes")], players=pb, to_nfl=to_nfl)["p_all"]
                q1 = CP.price_combo(board, k_home, k_away, [(t, "yes")], players=pa, to_nfl=to_nfl)["p_all"]
                if q0 is not None:
                    gl.append(dict(kind=leg.kind, delta=q1 - q0))
        info.update(unpriced_prop_quotes=dict(reasons), game_line_abs_delta_max={k: max(abs(x["delta"]) for x in gl if x["kind"] == k)
                                                                             for k in {x["kind"] for x in gl}},
                    game_line_markets=len(gl))
        info.update(props_changed=changed, game_line_markets=len(gl))
    report(per_game, rows, sealed)


if __name__ == "__main__":
    main()
