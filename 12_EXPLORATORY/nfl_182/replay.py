"""W182.3 step 6: one full slate (2026 week 16) priced both ways, through the real NFL producer and the real challenger runner.

  PYTHONPATH=src python 12_EXPLORATORY/nfl_182/replay.py <data_dir> <passyds_cache>

Each mode runs the challenger in its own spawned process, so its peak memory is its own.

Stand-ins, said here: line and total are the schedule file's, not the box's ladder at a timestamp; no weather or matchup book; no injury
news. No score or settled result is read: for games already played only the ticker is kept. Writes under ``_cache/`` only
(the own-centre rows too), plus a committed summary ``own_centre_wk16.csv``."""
from __future__ import annotations

import csv
import json
import os
import shutil
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from contextlib import redirect_stdout
from datetime import datetime, timezone
from io import StringIO
from multiprocessing import get_context
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts"), str(HERE.parent)]
DATA, STATS = Path(sys.argv[1]), Path(sys.argv[2])
CACHE, SEASON, WEEK = HERE / "_cache", 2026, 16
os.environ.update(PM_NFL_SIM_V4="on", PM_NFL_PLAYER_USAGE="on", PM_NFL_GAME_RATING="1")
KALSHI_CODE = {"LA": "LAR", "JAX": "JAC"}

import pandas as pd  # noqa: E402
from _fence import safe_out  # noqa: E402

pd.options.future.infer_string = False  # empty names stay None, as on pandas 2; norm_code handles None
from prediction_market_bot.board_draws import legs as L  # noqa: E402
from prediction_market_bot.board_draws import producers as PR  # noqa: E402
from prediction_market_bot.board_draws import store  # noqa: E402
from prediction_market_bot.nfl_engine import board_v3 as B3  # noqa: E402
from prediction_market_bot.nfl_engine import draws_adapter as DA  # noqa: E402
from prediction_market_bot.nfl_engine import game_rating  # noqa: E402
from prediction_market_bot.nfl_engine import player_layer as PL  # noqa: E402
from prediction_market_bot.nfl_engine.weather_factor import WeatherContext  # noqa: E402
from run_board_engines import board_series  # noqa: E402


class Source:
    def __init__(self, games: dict, roster, as_of: datetime) -> None:
        self.games, self.roster, self.as_of = games, roster, as_of

    def nfl(self, game, as_of):
        g = self.games[game.event]
        home, away = g["home_team"], g["away_team"]   # nflverse codes, as the server's NflBoxSource passes them (nfl_schedule_index)
        return {"cond": B3.GameConditions(WeatherContext(source="none")), "line": float(g["spread_line"]), "total": float(g["total_line"]),
                "home": home, "away": away, "roster": self.roster, "stamps": game_rating.stamp(home, away, as_of), "playoff": False}


def get(q: dict) -> dict:
    """One public Kalshi page, paced; waits and tries again when the venue says too many requests."""
    req = urllib.request.Request("https://api.elections.kalshi.com/trade-api/v2/markets?" + urllib.parse.urlencode(q),
                                 headers={"User-Agent": "research-client"})
    for attempt in range(6):
        time.sleep(0.4)
        try:
            return json.load(urllib.request.urlopen(req, timeout=60))
        except urllib.error.HTTPError as e:
            if e.code != 429 or attempt == 5:
                raise
            time.sleep(5 * (attempt + 1))


def markets(events: dict) -> list:
    """Open markets only: every game priced here has not kicked off, and no result is read."""
    out = []
    for series in board_series("nfl"):
        cur = ""
        for _ in range(40):
            d = get({"status": "open", "series_ticker": series, "limit": 1000, **({"cursor": cur} if cur else {})})
            for m in d.get("markets", []):
                if L.parse_ticker(m["ticker"]).game_key.partition(":")[2] not in events:
                    continue
                row = {"ticker": m["ticker"], "event_ticker": m.get("event_ticker")}
                for k in ("yes_bid", "yes_ask"):
                    v = m.get(k + "_dollars")
                    row[k] = float(v) if v not in (None, "") else None
                out.append(row)
            cur = d.get("cursor") or ""
            if not cur:
                break
    return list({r["ticker"]: r for r in out}.values())


def challenger(argv: list, own_centre_on: str, own_path: str) -> dict:
    """One challenger run in a fresh process; its own-centre rows go to ``own_path`` inside the fence."""
    os.environ.update(PM_BOARD_CHALLENGER="on", PM_NFL_OWN_CENTRE=own_centre_on)
    import run_board_challenger as RC
    from prediction_market_bot.board_draws import own_centre as OC
    OC.LEDGER = own_path
    said = StringIO()
    with redirect_stdout(said):
        assert RC.main(argv) == 0
    return json.loads(said.getvalue().strip().splitlines()[-1])


def main() -> None:
    CACHE.mkdir(exist_ok=True)
    now = datetime.now(timezone.utc)
    with open(DATA / "games.csv") as fh:
        rows = [r for r in csv.DictReader(fh) if r["season"] == str(SEASON) and r["week"] == str(WEEK) and r["spread_line"]]
    games = {}
    for r in rows:
        r["ka"], r["kh"] = (KALSHI_CODE.get(r[k], r[k]) for k in ("away_team", "home_team"))
        day = datetime.strptime(r["gameday"], "%Y-%m-%d").strftime("%y%b%d").upper()
        r["tip"] = datetime.strptime(f"{r['gameday']} {r['gametime']}", "%Y-%m-%d %H:%M").replace(tzinfo=ZoneInfo("America/New_York")).astimezone(timezone.utc)
        if r["tip"] > now:                  # a game already kicked off is left out: nothing here reads a result
            games[f"{day}{r['ka']}{r['kh']}"] = r
    print(f"week {WEEK}: {len(rows)} games, {len(games)} not yet kicked off")
    layer = PL.load_frozen(ROOT / "models")
    wk = PL.load_week_stats(STATS, range(2018, SEASON + 1), columns=PL.RUNTIME_COLS)
    roster = DA.roster_asof(layer, wk, SEASON, WEEK)
    draws_dir = safe_out(CACHE / "draws")
    shutil.rmtree(draws_dir, ignore_errors=True)   # an earlier run's games, some since kicked off
    draws_root = str(draws_dir)
    src = Source(games, roster, now)
    drawn, players = 0, {}
    for event, g in games.items():
        d = PR.produce(PR.Game("nfl", event, g["ka"], g["kh"], tip_utc=g["tip"]), now, source=src)
        store.save(draws_root, d)
        drawn += 1
        players[event] = {s: len({k[1] for k in d.players if k[0] == s}) for s in ("home", "away")}
    saved = safe_out(CACHE / "markets.json")
    mk = json.loads(saved.read_text()) if "reuse" in sys.argv[3:] and saved.exists() else markets(games)
    saved.write_text(json.dumps(mk))
    own_path = safe_out(CACHE / "own_centre.jsonl")
    peak, ledgers = {}, {}
    for mode in ("off", "on", "slate"):   # off and on under the job's own row cap (memory, same rows); slate: every game
        out = safe_out(CACHE / f"challenger_{mode}.jsonl")
        out.unlink(missing_ok=True)
        own_path.unlink(missing_ok=True)
        argv = ["--board", "--sport", "nfl", "--draws-root", draws_root, "--markets", str(saved), "--out", str(out), "--no-anchor",
                "--now", now.strftime("%Y-%m-%dT%H:%M:%SZ"), *(["--max-rows", "20000"] if mode == "slate" else [])]
        with get_context("spawn").Pool(1) as pool:
            summary = pool.apply(challenger, (argv, "" if mode == "off" else "1", str(own_path)))
        peak[mode] = summary["peak_rss_mb"]
        ledgers[mode] = out.read_bytes()
        assert own_path.exists() == (mode != "off")
    own = [json.loads(x) for x in own_path.read_text().splitlines()]
    status = own[-1]
    own = own[:-1]
    keep = ("ticker", "game_key", "games_p", "own_p", "yes_bid", "yes_ask", "our_margin", "market_total", "ess", "status")
    with open(safe_out(HERE / "own_centre_wk16.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, keep, extrasaction="ignore")
        w.writeheader()
        w.writerows(own)
    by_game: dict = {}
    for r in own:
        by_game.setdefault(r["game_key"], []).append(r)
    print(json.dumps({"as_of": now.isoformat(), "games_drawn": drawn, "players": players, "markets": len(mk), "status_row": status,
                      "rows": len(own), "statuses": dict(Counter(r["status"] for r in own)), "challenger_ledger_identical": ledgers["off"] == ledgers["on"], "slate_challenger_rows": len(ledgers["slate"].splitlines()),
                      "peak_rss_mb": peak, "rss_delta_mb": round(peak["on"] - peak["off"], 1),
                      "games": {k: (v[0]["our_margin"], games[k.partition(":")[2]]["spread_line"], v[0]["market_total"], v[0]["ess"], len(v),
                                    round(max(abs(r["own_p"] - r["games_p"]) for r in v), 3)) for k, v in by_game.items()}}, indent=1))


if __name__ == "__main__":
    main()
