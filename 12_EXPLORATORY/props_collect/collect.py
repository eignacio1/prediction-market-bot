"""W164.3 collector (copied from 163.2's collect.py, generalised; no import across folders). Public Kalshi candles only ($0, GET only).

Sports: nfl (universe_nfl.json: 2025 REG from the nflverse games table + 2026 pre-floor from data/schedules, true tips), nba (true tips from the box's
NBA_EVENTS inputs, 2025-26 regular season; box only), nhl (KXNHLGOAL settled listing, TIP IS A PROXY and flagged). No floor (operator addendum 12-18: NFL props are in no frozen test): every FINISHED game (ppl.admissible = tip + 8 h past,
asserted per game in base_run.collect_game). No outcome is read here beyond the market's own ``result`` stored for the scorer; coverage never reads it.

RESUMABLE: records append to out/<sport>_<i>of<n>.jsonl; a restart reads EVERY out/<sport>_*of*.jsonl and skips games already there. The event
listing is cached (out/events_<sport>.json). SHARDED: --shard i/n. RATE-LIMITED: --sleep per call, 429 backoff in props_candles.make_fetch.
CHUNKED: a chunk is <= --chunk-s seconds (default 3300); chunks repeat until done or --until-utc (default 16:00, the start of the 16Z-04Z blackout).
Newest first (the capped sample is the most relevant one). Writes only inside this folder (fence). One process per sport (flock).
"""
import argparse, fcntl, glob, json, os, sys, time
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ppl, base_run as BR  # noqa: E402
from _fence import safe_out  # noqa: E402
from prediction_market_bot.quant import props_candles as PC  # noqa: E402

ET = ZoneInfo("America/New_York"); MON = BR.MON
FIX = {"LA": "LAR", "JAX": "JAC"}          # Kalshi writes Jacksonville JAC and LA LAR; nflverse JAX / LA
OUT = os.path.join(HERE, "out")
NBA_SEASON_DAYS = ("2025-10-01", "2026-04-20")   # 2025-26 regular season (games with engine inputs); playoffs are not in this key
NBA_2627_FROM = "2026-10-20"                     # W166.4: 2026-27 regular season to date, from the ESPN schedule (no engine inputs after the 2026-11-06 floor)


# ------------------------------------------------------------------------------------------------------------ universes
def universe_nfl(path=os.path.join(HERE, "universe_nfl_2025.json"), schedule=None) -> list:
    """2025 regular season from the committed file (built once offline by ``build_universe_nfl_2025``; the box needs no parquet) plus the 2026 season
    from data/schedules/nfl_2026.json computed EVERY run, so new games enter as they finish. Finished games only; each carries season and week."""
    out = [g for g in json.load(open(path))]
    d = json.load(open(schedule or os.path.join(BR.REPO, "data/schedules/nfl_2026.json")))
    wk = {}
    for y in d["games"]:
        dt = datetime.strptime(y["gameday"], "%Y-%m-%d"); wk[f"{dt:%y}{MON[dt.month-1]}{dt:%d}{y['away']}{y['home']}"] = int(y["week"])
    out += [dict(x, week=wk[x["suffix"]]) for x in BR.universe("nfl", sched=schedule)]
    return [g for g in out if ppl.admissible(g["tip"])]


def build_universe_nfl_2025(games_parquet: str) -> list:
    import pandas as pd
    g = pd.read_parquet(games_parquet); g = g[(g.season == 2025) & (g.game_type == "REG")]
    out = []
    for r in g.itertuples():
        dt = datetime.strptime(r.gameday, "%Y-%m-%d"); hh, mm = map(int, r.gametime.split(":"))
        tip = datetime(dt.year, dt.month, dt.day, hh, mm, tzinfo=ET).astimezone(timezone.utc)
        a, h = FIX.get(r.away_team, r.away_team), FIX.get(r.home_team, r.home_team)
        out.append(dict(sport="nfl", suffix=f"{dt:%y}{MON[dt.month-1]}{dt:%d}{a}{h}", tip=tip.strftime("%Y-%m-%dT%H:%M:%SZ"), season="2025", week=int(r.week)))
    return sorted(out, key=lambda o: o["tip"])


def universe_nba() -> list:
    """True tips from the box's NBA inputs (``base_run.engine_universe``); [] and a reason when they do not load (never a guess)."""
    cands = [os.path.join(BR.REPO, "exp_output", "NBA_EVENTS", "raw"), os.path.join(BR.REPO, "exp_output", "NBA_EVENTS")]
    raw = next((c for c in cands if os.path.isdir(c)), "")
    if not raw:
        raise SystemExit(f"nba universe: none of {cands} exists (box only)")
    eng, games = BR.engine_universe(raw)
    if eng is None:
        raise SystemExit(f"nba universe: NBA inputs did not load: {games}")
    lo, hi = NBA_SEASON_DAYS
    out = [{k: v for k, v in g.items() if k != "_gm"} for g in games if lo <= g["tip"][:10] <= hi]
    have = {g["suffix"] for g in out}
    return out + [g for g in universe_nba_2026_27(raw) if g["suffix"] not in have]


def universe_nba_2026_27(raw: str) -> list:
    """W166.4: 2026-27 regular-season games from the box's ESPN schedule (``espn_schedule_2027.parquet``: scheduled tip, UTC). The engine inputs stop at
    the 2026-11-06 floor, so these games carry NO engine column (generic + mid only); ``tip_source`` says where the tip came from. A rescheduled game's tip
    could be stale (the quote at tip - 1 h is then off); ``ppl.admissible`` still keeps unfinished games out. [] with a reason on stderr if the file is absent."""
    import pandas as pd
    from prediction_market_bot.c1_signal_ingestion import nba_ingest as NI
    p = os.path.join(raw, "espn_schedule", "espn_schedule_2027.parquet")
    if not os.path.exists(p):
        print(f"nba universe 2026-27: {p} absent; 2025-26 only", file=sys.stderr); return []
    d = pd.read_parquet(p, columns=["start_date", "season_type", "home_abbreviation", "away_abbreviation"])
    d = d[(d.season_type == 2) & (d.start_date >= NBA_2627_FROM)]
    out, seen = [], set()
    for r in d.itertuples():
        tip = r.start_date.replace("Z", ":00Z") if len(r.start_date) == 17 else r.start_date
        if not ppl.admissible(tip) or "TBD" in (r.home_abbreviation, r.away_abbreviation):
            continue
        t = datetime.strptime(tip, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        suf = f"{t.astimezone(ET):%y}{MON[t.astimezone(ET).month - 1]}{t.astimezone(ET):%d}{NI.kalshi_code(r.away_abbreviation)}{NI.kalshi_code(r.home_abbreviation)}"
        if suf in seen:
            continue
        seen.add(suf)
        out.append(dict(sport="nba", suffix=suf, tip=tip, season="2026-27", split="forward", tip_source="espn_schedule"))
    return out


def universe(sport: str, fetch=None) -> list:
    if sport == "nfl":
        return universe_nfl()
    if sport == "nba":
        return universe_nba()
    if sport == "nhl":
        return BR.nhl_universe(fetch)
    raise SystemExit(f"unknown sport {sport}")


# ------------------------------------------------------------------------------------------------------------ state
def with_event(fetch, sport: str, games: list, cache: str, refresh: bool = False) -> list:
    """Games whose props event exists (live or historical listing). The listing is paged and costly, so it is cached; a game with no event is counted, not fetched."""
    p = os.path.join(cache, f"events_{sport}.json")
    if os.path.exists(p) and not refresh:
        evs = set(json.load(open(p))["events"])
    else:
        evs = set()
        for s_ in ppl.SERIES[sport]["props"]:
            for path, ex in (("/historical/markets", {}), ("/markets", {})):
                for m in PC.paged(fetch, path, dict(series_ticker=s_, limit=1000, **ex), max_pages=80):
                    evs.add(m["event_ticker"].split("-", 1)[1])
        json.dump(dict(listed_utc=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), events=sorted(evs)), open(safe_out(p), "w"))
    return [g for g in games if g["suffix"] in evs]


def load_have(cache: str, sport: str) -> dict:
    have = {}
    for p in glob.glob(os.path.join(cache, f"{sport}_*of*.jsonl")):
        for line in open(p):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            have[r["suffix"]] = r
    return have


def deadline_utc(now: datetime, until: str) -> datetime:
    """Next occurrence of HH:MM UTC strictly after ``now`` (the blackout starts there)."""
    hh, mm = map(int, until.split(":"))
    d = now.replace(hour=hh, minute=mm, second=0, microsecond=0)
    return d if d > now else d + timedelta(days=1)


def in_blackout(now: datetime) -> bool:
    return not (7 <= now.hour < 16)           # 16Z-04Z is the rule; 04Z-07Z is also kept clear: the box's evening memory gate (>= 280 MB free each hour 00Z-07Z, W163.4) must not see this job


def write_status(cache: str, sport_key: str, **kw):
    json.dump(dict(kw, updated_utc=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")), open(safe_out(os.path.join(cache, f"status_{sport_key}.json")), "w"), indent=1)


OLD_FLOOR = "2026-11-06T01:03:00Z"      # 162.2's population rule, kept ONLY to recount its coverage like for like (counts, no outcome)


def prefloor_recount(recs: list, all_games: list, with_event: int) -> dict:
    """Counts only: of 162.2's population (every game with tip before the old floor), how many have a prop event, a quoted prop market at tip - 1 h, and a
    scoreable ladder (>= 2 two-sided rungs) in at least one prop family, now that empty batch answers fall back to /historical. Never reads ``y`` / result."""
    pre = {g["suffix"] for g in all_games if g["tip"] < OLD_FLOOR}
    rs = [r for r in recs if r["suffix"] in pre]
    quoted = scoreable = 0
    for r in rs:
        props = [s_ for s_ in r["families"] if r["families"][s_]["kind"] == "props"]
        quoted += any(r["families"][s_]["quoted"] for s_ in props)
        scoreable += any(len(v) >= 2 for s_ in props for v in BR.ladders_of(r, s_).values())
    return dict(universe_prefloor=len(pre), collected_prefloor=len(rs), with_quoted_prop_market=quoted, with_scoreable_ladder=scoreable,
                scoreable_share_of_universe=round(scoreable / len(pre), 3) if pre else None)


def run(a, fetch=None, now=lambda: datetime.now(timezone.utc)) -> dict:
    cache = a.cache
    lock = open(safe_out(os.path.join(cache, f".lock_{a.sport}")), "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        print("LOCKED: another collector for", a.sport, "is running"); return dict(locked=True)
    if in_blackout(now()) and not a.ignore_blackout:
        print("BLACKOUT: 16Z-04Z, not collecting"); return dict(blackout=True)
    fetch = fetch or PC.make_fetch(sleep=a.sleep)
    cutoff = PC.historical_cutoff(fetch)
    all_games = universe(a.sport, fetch)
    games = with_event(fetch, a.sport, all_games, cache)
    si, sn = map(int, a.shard.split("/"))
    games = [g for i, g in enumerate(sorted(games, key=lambda g: g["tip"], reverse=True)) if i % sn == si]      # newest first
    path = os.path.join(cache, f"{a.sport}_{si}of{sn}.jsonl")
    end_at = deadline_utc(now(), a.until_utc)
    chunks = 0; done_now = 0; t_start = time.time()
    while True:
        have = load_have(cache, a.sport)
        todo = [g for g in games if g["suffix"] not in have]
        if a.max_games:
            todo = todo[: max(0, a.max_games - len([g for g in games if g["suffix"] in have]))]
        if not todo or now() >= end_at:
            break
        chunks += 1; t0 = time.time()
        with open(safe_out(path), "a") as fh:
            for g in todo:
                if time.time() - t0 > a.chunk_s or now() >= end_at:
                    break
                r = BR.collect_game(fetch, g, cutoff_ts=cutoff)
                fh.write(json.dumps(r) + "\n"); fh.flush(); done_now += 1
                if done_now % 5 == 0:
                    write_status(cache, a.sport, state="running", universe=len(all_games), with_prop_event=len(games), collected=len(have) + done_now, chunks=chunks)
    have = load_have(cache, a.sport)
    wanted = {g["suffix"] for g in games}
    left = len(wanted - set(have))
    recs = [r for s, r in have.items() if s in wanted]
    cov = BR.coverage(recs) if recs else {}
    st = dict(state="done" if left == 0 else "partial", sport=a.sport, universe=len(all_games), with_prop_event=len(games), collected=len(recs), not_collected=left,
              collected_now=done_now, chunks=chunks, cutoff_ts=cutoff, seconds=round(time.time() - t_start),
              by_season={s: [sum(g.get("season") == s for g in games), len(all_games) and sum(g.get("season") == s for g in all_games)] for s in sorted({g.get("season") for g in all_games}, key=str)},
              fallback_tried=sum(r.get("fallback", {}).get("fallback_tried", 0) for r in recs), fallback_found=sum(r.get("fallback", {}).get("fallback_found", 0) for r in recs),
              games_with_failed_fetch=sum(bool(r.get("failed")) for r in recs),
              recount_162_2_population=prefloor_recount(recs, all_games, len(games)))
    write_status(cache, a.sport, **st)
    print(json.dumps(st)); print(BR.fmt_cov(cov) if cov else "no records")
    return st


def parser():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sport", default="nfl", choices=["nfl", "nba", "nhl"]); ap.add_argument("--cache", default=OUT)
    ap.add_argument("--chunk-s", type=float, default=3300); ap.add_argument("--until-utc", default="16:00"); ap.add_argument("--sleep", type=float, default=0.12)
    ap.add_argument("--shard", default="0/1"); ap.add_argument("--max-games", type=int, default=0); ap.add_argument("--ignore-blackout", action="store_true")
    return ap


if __name__ == "__main__":
    run(parser().parse_args())
