#!/usr/bin/env python3
"""W189.2: football games from 12-27 / 12-28 built from files this Mac holds (read only), for the board run with the players part on.
usage: football.py OUT_DIR AS_OF EVENT[,EVENT]   (OUT_DIR under 12_EXPLORATORY, e.g. this folder's _raw/)
         writes OUT_DIR/draws and OUT_DIR/markets.json, then run the board runner on them."""
import json
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PM = Path("/Users/earlignacio/Documents/Claude/Projects/PM-worktrees")
QUOTES = PM / "20261230T164907Z-w187-1-nba-live/12_EXPLORATORY/nba_live_187/_raw/r1228/quotes"
STATS = PM / "20261230T230451Z-w188-3-nfl-playoffs/12_EXPLORATORY/nfl_weekly_188/_raw/stats"
for line in (ROOT / "deploy" / "board_switches_184.env").read_text().splitlines():
    kv = line.split("#")[0].strip()
    if kv.startswith(("PM_NFL_", "PM_BOARD_LOW_MEM", "PM_PROP_")):
        os.environ.setdefault(*kv.split("=", 1))
for k in ("PM_NFL_PLAYER_USAGE", "PM_NFL_SIM_V4", "PM_NFL_GAME_RATING"):
    os.environ.setdefault(k, "1")
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "src"), str(ROOT / "12_EXPLORATORY")]
from _fence import safe_out  # noqa: E402


def main() -> int:
    out, as_of, events = Path(sys.argv[1]), datetime.fromisoformat(sys.argv[2].replace("Z", "+00:00")), sys.argv[3].split(",")
    import pandas as pd

    from prediction_market_bot import io_jsonl
    from prediction_market_bot.board_draws import box_sources as B, producers as P, store

    fake = out / "root"
    for link, target in ((fake / "models", ROOT / "models"), (fake / "exp_output" / "NFL" / "passyds_cache", STATS)):
        link.parent.mkdir(parents=True, exist_ok=True)
        if not link.is_symlink():
            link.symlink_to(target)
    B.ROOT = fake
    sched = pd.read_parquet(STATS / "games.parquet").assign(home_team=lambda t: t.home_team.replace("JAX", "JAC"), away_team=lambda t: t.away_team.replace("JAX", "JAC"))
    latest: dict = {}
    for f in sorted(io_jsonl.jsonl_paths(QUOTES, "prices_*.jsonl")):
        for line in io_jsonl.iter_lines(f):
            if '"KXNFL' not in line[:140] or not any(e in line for e in events):
                continue
            r = json.loads(line)
            if datetime.fromisoformat(r["run_ts"].replace("Z", "+00:00")) <= as_of:
                latest[r["ticker"]] = r
    markets = [{"ticker": t, "event_ticker": r["event_ticker"], "yes_bid": float(r["yes_bid"]) if r.get("yes_bid") else None,
                "yes_ask": float(r["yes_ask"]) if r.get("yes_ask") else None} for t, r in sorted(latest.items())]
    out.mkdir(parents=True, exist_ok=True)
    safe_out(out / "markets.json").write_text(json.dumps(markets))
    for ev in events:
        day = datetime.strptime(ev[:7], "%y%b%d").strftime("%Y-%m-%d")
        g = sched[(sched.gameday.astype(str).str[:10] == day) & [ev.endswith(a + h) for a, h in zip(sched.away_team, sched.home_team)]]
        if len(g) != 1:
            print(ev, "not on the schedule file", len(g))
            continue
        r = g.iloc[0]
        kickoff = datetime.fromisoformat(f"{day}T{r.gametime}:00-05:00").astimezone(timezone.utc)
        try:
            d = P.produce(P.Game("nfl", ev, r.away_team, r.home_team, kickoff), as_of, source=B.NflBoxSource(str(QUOTES)), n_draws=8000)
            store.save(str(out / "draws"), d)
            print(ev, "built", d.n, "players", len(d.players), "tip", d.inputs_stamp.get("tip_utc"))
        except Exception as e:  # noqa: BLE001
            import traceback
            traceback.print_exc()
            print(ev, "not built", type(e).__name__, e)
    print("markets", len(markets))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
