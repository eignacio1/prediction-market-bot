"""Part 3: make one saved game again, timed, twice. Reads a saved night (189.1's) and never saves a game.

    PYTHONPATH=src python3.11 -B make_time.py <draws dir> <goalie dir>
NBA and NHL use the late re-price path. Football has no late re-price: its figure is the push test's made-up game, and says so."""
import json
import os
import socket
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]


def _no_fetch(*_a, **_k):
    """No download: an injury report we do not hold is simply not there."""
    raise OSError("network is off for this measurement")


socket.socket.connect = _no_fetch      # belt and braces: nothing this script imports can reach a site


def nba(draws: Path):
    from prediction_market_bot.board_draws.box_sources import tonight_news
    from prediction_market_bot.c1_signal_ingestion.nba_injury_reports import InjurySnapshots
    from prediction_market_bot.nba_engine import board_draws_nba as B, who_plays as WP
    os.environ.update({"PM_MUSE_SNAPSHOT_VENDOR": "on", "PM_MUSE_SNAPSHOT_FAMILIES": "nba:lineups"})   # the saved lineups, as the box reads them
    prior, table = WP.load_prior(), WP.load_share_table()
    snaps = InjurySnapshots(ROOT / "data" / "raw" / "nba_injury", fetch=_no_fetch)
    for fp in sorted((draws / "nba").glob("*.inputs.json")):
        rec = json.loads(fp.read_text())  # ledger-read-ok: one game's inputs record
        def one():
            now = datetime.fromisoformat(rec["tip"].replace("Z", "+00:00")) - timedelta(minutes=1)    # as late as a pre-game price may be made
            inp, model, meta = WP.compose(rec, prior, tonight_news(rec, snaps, now), now, table)
            if inp is None:
                raise RuntimeError(meta["reason"])
            B.build_game_draws(inp, model)
        yield rec["game_key"], one


def nhl(draws: Path, goalies: Path):
    import run_nhl_late_reprice as R
    from prediction_market_bot.nhl_engine import frozen as F
    frozen = F.load_frozen(None)
    for fp in sorted((draws / "nhl").glob("*.inputs.json")):
        rec = json.loads(fp.read_text())  # ledger-read-ok: one game's inputs record
        f = goalies / f"goalies-{rec['snapshot_key'][-10:]}.jsonl"
        rows = [json.loads(x) for x in f.read_text().splitlines() if x.strip()] if f.is_file() else []
        as_of = datetime.fromisoformat(rec["as_of"].replace("Z", "+00:00"))
        os.environ.update(rec.get("switches") or {})                      # as the box priced it (player draws not on there)
        yield rec["game_key"], lambda rec=rec, rows=rows, as_of=as_of: R.rebuild(rec, rows, as_of, frozen)


def nfl(_):
    import push_test as P
    yield "nfl made-up game", lambda: P.BUILD["nfl"](False, 7)


def main(draws, goalies):
    out = {}
    for sport, games in (("nba", nba(Path(draws))), ("nhl", nhl(Path(draws), Path(goalies))), ("nfl", nfl(None))):
        got, why = [], []
        try:
            for key, one in games:
                try:
                    one()                       # first call pays imports and caches: not timed
                    pair = []
                    for _ in range(2):          # two passes; each is the middle of five runs, the Mac being shared
                        runs = []
                        for _ in range(5):
                            t = time.perf_counter()
                            one()
                            runs.append(time.perf_counter() - t)
                        pair.append(sorted(runs)[2])
                    got.append((key, pair))
                except Exception as e:  # noqa: BLE001
                    why.append(f"{key}: {type(e).__name__}: {e}"[:200])
        except Exception as e:  # noqa: BLE001
            why.append(f"{type(e).__name__}: {e}"[:200])
        a, b = (sorted(p[i] for _, p in got) for i in (0, 1))
        rank = lambda x, q: x[min(len(x) - 1, int(q * len(x)))] if x else None
        out[sport] = {"games": len(got), "p50_s": [rank(a, .5), rank(b, .5)], "p90_s": [rank(a, .9), rank(b, .9)], "failed": why[:4], "n_failed": len(why)}
        print(sport, json.dumps(out[sport]), flush=True)
    out["load_1m"], out["cpus"] = round(os.getloadavg()[0], 1), os.cpu_count()
    Path(__file__).with_name("make_time.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:3])
