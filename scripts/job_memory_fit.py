#!/usr/bin/env python3
"""W175.3: does a job fit in the hours it runs?  fits = lowest free memory seen in that UTC hour over the last 7 days - its size >= 200 MB.

Reads only the sampler results already in the repo (04_EXECUTION/BOX_TASKS/results/*mem_sample_read*.md); no box access.
Two kinds of piece. A new process needs its whole peak. A switch inside a job that already runs is already in the recorded low
as far as the job goes, so it needs only what the switch adds; where that was never measured the answer is the room left, not a yes.

Usage: python3 scripts/job_memory_fit.py                      # table of every memory / switch gated piece
       python3 scripts/job_memory_fit.py --peak 150 --hours 7,11,14
       python3 scripts/job_memory_fit.py --replay             # lowest free MB per hour, before and after the W175.3 sizes (estimate)
       python3 scripts/job_memory_fit.py --pairs              # hours under 280 MB since 12-15 and the job pairs in them
"""
from __future__ import annotations

import argparse
import collections
import re
import sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "04_EXECUTION" / "BOX_TASKS" / "results"
SPARE_MB = 200
GATE_MB = 280
DAYS = 7
ALL = tuple(range(24))
BOARD = (7, 14)  # installed 2026-12-23: 07:05Z and 14:30Z
NBA_LIVE = (0, 1, 2, 3, 4, 16, 17, 18, 19, 20, 21, 22, 23)
NHL_LIVE = (0, 1, 2, 3, 4, 5, 6, 17, 18, 19, 20, 21, 22, 23)

LINE = re.compile(r"\s+(\d\d)-(\d\d) (\d\d): (\d+) MB at \d\d:\d\d  (.*?)(?:\s+<floor)?\s*$")

# The replay: what one process of this name is expected to be after W175.3. Estimates from Mac fixtures applied to box sizes.
AFTER = {
    "run_evidence_weekly.py": lambda rss: min(rss, 150.0),          # Mac 719 -> 149
    "demo_fill_forward_report.py": lambda rss: rss * 155 / 235,     # Mac 235 -> 155
    "run_pregame_shadow.py": lambda rss: max(rss - 31.0, 0.0),      # Mac: the order list it no longer holds, 90k rows
}

# (inventory id, kind, MB, where the MB comes from, UTC hours it runs in).  kind: "new" process | "inside" a running job |
# "off" = not sized (the reason is in the MB-source column).  W171.3 order first, then holds, then the memory-gated switches.
ITEMS = [
    ("install:cron|* 0-7,17-23 * * *|scripts/run_nba_inplay_shadow.py", "new", 131, "Mac, one-game replay (W177.5); every minute",
     tuple(range(0, 8)) + tuple(range(17, 24))),
    ("install:cron|manual (default OFF, never scheduled)|scripts/board_draws_produce.py", "new", 168, "box, NHL dry run", BOARD),
    ("install:cron|manual (default OFF, never scheduled)|scripts/run_board_challenger.py", "new", 84, "Mac", BOARD),
    ("install:cron|6,21,36,51 15-23 * * *|scripts/run_nhl_late_reprice.py", "new", 151, "Mac replay of 12-19 / 12-28 (W187.3); only when a goalie moved",
     tuple(range(15, 24))),
    ("install:cron|6,21,36,51 0-3 * * *|scripts/run_nhl_late_reprice.py", "new", 151, "Mac replay of 12-19 / 12-28 (W187.3); only when a goalie moved",
     (0, 1, 2, 3)),
    ("switch:PM_BOARD_CHALLENGER", "new", 84, "Mac, the challenge step", BOARD),
    ("switch:PM_PROPS_SHAPE_FAMILIES", "inside", None, "props_shape_orders, hourly", ALL),
    ("switch:PM_BOARD_PROP_SHAPES", "inside", None, "board challenger", BOARD),
    ("install:cron|9,29,49 * * * *|scripts/run_engine_arm_orders.py", "new", 149, "box proxy: run_props_arm_orders", ALL),
    ("switch:PM_ENGINE_ORDER_FAMILIES", "new", 149, "box proxy: run_props_arm_orders", ALL),
    ("switch:PM_NHL_INPLAY_FLOW", "inside", None, "nhl_inplay_shadow (box 187)", NHL_LIVE),
    ("switch:PM_MULTIGAME_COMBO", "inside", 21, "Mac", ALL),
    ("switch:PM_FILTER_LEAVES", "inside", None, "pregame runners", ALL),
    ("install:workflow|mlb_features_sync.yml", "new", None, "GitHub runner, not the box; off for the off-season", (10,)),
    ("install:workflow|mlb_games_cache_sync.yml", "new", None, "GitHub runner, not the box; off for the off-season", (0, 12)),
    ("install:workflow|nfl_ratings_weekly.yml", "new", None, "GitHub runner, not the box; ran 91 s by hand 12-31", (15, 23)),
    ("switch:PM_ARCHIVE_SPLITS", "inside", None, "pregame runners", ALL),
    ("switch:PM_PAM_SPLITS", "inside", None, "pregame runners", ALL),
    ("switch:PM_NFL_V3_SPLITS", "inside", None, "run_pregame_shadow", ALL),
    ("switch:PM_NBA_V4", "inside", None, "nba_engine.live_v3 (box 169)", NBA_LIVE),
    ("switch:PM_NBA_V4_PAM", "inside", None, "nba_engine.live_v3 (box 169)", NBA_LIVE),
    ("install:cron|manual (default OFF, never scheduled)|scripts/run_board_challenger.py --board", "new", 84, "Mac", (21,)),
    ("install:cron|manual (default OFF, never scheduled)|scripts/run_pot_of_gold.py", "new", None, "never measured", (21,)),
    ("install:cron|41 0,17,20 * * 0,1,2,5,6|scripts/nfl_multigame_combo_shadow.py", "new", None, "never measured", (0, 17, 20)),
    ("install:cron|7 */6 * * *|scripts/run_mlb_pregame_shadow.py --bands T1 --refresh", "new", None, "never measured; MLB idle", (0, 6, 12, 18)),
    ("switch:PM_NHL_PLAYER_DRAWS", "inside", None, "board engines (W174.5, after W171.3)", BOARD),
    ("switch:PM_NBA_AVAILABILITY", "inside", None, "board engines", BOARD),
    ("switch:PM_NFL_AVAILABILITY", "inside", None, "board engines", BOARD),
    ("switch:PM_BOARD_PLAYER_RUNGS", "inside", None, "board challenger", BOARD),
    ("switch:PM_ARM_COST_TABLE", "inside", None, "shadow runners", ALL),
    ("switch:PM_REST_TREE", "inside", None, "reads one small choices file; no runner calls it yet; never measured", ALL),
    ("switch:PM_RESTING_ARM", "inside", None, "reads small lessons files; the hourly props run declares orders when on; the box never measured (scorer 51 MB on a Mac, W185.1)", ALL),
    ("switch:PM_PLACEMENT_BRANCH", "inside", None, "shadow runners", ALL),
    ("switch:PM_SAME_GAME_DRAWS", "inside", None, "shadow runners", ALL),
    ("switch:PM_GAME_BOARD", "inside", None, "its own caller, scripts/run_game_board.py (190.1); the box not measured", ALL),
    ("switch:PM_GAME_PATH", "inside", None, "shadow runners", ALL),
    ("switch:PM_ONE_MACHINE", "inside", None, "shadow runners", ALL),
    ("switch:PM_SPLIT_NET", "inside", None, "shadow runners", ALL),
    ("switch:PM_PAPER_STAKE", "inside", None, "shadow runners", ALL),
    ("switch:PM_SPLIT_POOLING", "inside", None, "weekly evidence run", (10,)),
    ("switch:PM_PAM_NFL_LOG", "inside", None, "run_pregame_shadow", ALL),
    ("switch:PM_NBA_ARCHIVE_ZONES", "inside", None, "NBA pregame runner", ALL),
    ("switch:PM_NFL_COVERAGE_SPLITS", "inside", None, "run_pregame_shadow", ALL),
    ("switch:PM_NFL_PAM_WR_SPLITS", "inside", None, "run_pregame_shadow", ALL),
    ("install:systemd|t4-mlb.timer", "off", None, "retire (W171.3): not memory", ()),
    ("install:workflow|post_game_resolve.yml", "off", None, "retire (W171.3): runs on GitHub", ()),
    ("install:workflow|nhl_goalie_probe.yml", "off", None, "runs on GitHub: no box memory", ()),
    ("switch:PM_PROPS_C1", "off", None, "retire (W171.3)", ()),
    ("switch:PM_NHL_ARCHIVE_XG", "off", None, "retire (W171.3)", ()),
    ("switch:PM_ORDER_PERMIT", "inside", None, "order jobs (W176.6); never measured", ALL),
    ("switch:PM_ONE_BUDGET", "inside", None, "order jobs (W183.5); never measured", ALL),
    ("switch:PM_SCORER_REST", "inside", None, "scorer_rest_orders; never measured", ALL),
    ("switch:PM_EXIT_STREAMS", "inside", None, "exit_manager (W177.3); never measured", ALL),
    ("switch:PM_EXIT_MODE", "inside", None, "exit_manager (W177.3); never measured", ALL),
    ("switch:PM_BOARD_FACTS", "inside", None, "box dry run 12-25: 250 NBA, 205 NFL, 196 NHL against a 200 cap", BOARD),
    ("switch:PM_PROPS_CONTEXT", "inside", None, "runs with PM_BOARD_FACTS; not measured alone", BOARD),
    ("switch:PM_BOARD_SECOND_LEADS", "inside", None, "reads one saved game in place of another; no added memory", BOARD),
    ("switch:PM_BOARD_SECOND_PRICE", "inside", None, "a second produce and challenge step a sport, same caps, after the first; box dry runs bundle_{nba,nfl,nhl}_dry not run", BOARD),
    ("switch:PM_BOARD_LOW_MEM", "inside", None, "lowers the board run's own steps; Mac only (W187.1 adds one trimmed box.json load: NBA draw step 269-286 to 211-216 MB at 4, 6 and 12 games), box dry runs board_lowmem_{nba,nfl,nhl}_dry not run", BOARD),
    ("switch:PM_BOARD_GAME_QUOTES", "inside", None, "writes each game's quotes after the run; saves no memory itself; never measured", BOARD),
    ("switch:PM_NBA_NO_REPORT_PRICE", "inside", None, "board engine; never measured", BOARD),
    ("switch:PM_NBA_TOTAL_V2", "inside", None, "board engine; 25 MB over the load and 1.6 s a game on a Mac, not measured on the box", BOARD),
    ("switch:PM_NBA_PACE_FOLLOW", "inside", None, "board engine; two numbers a game, not measured on the box", BOARD),
    ("switch:PM_NFL_TEAM_FOLLOW", "inside", None, "board engine; reads the games table once, not measured on the box", BOARD),
    ("switch:PM_NBA_PERIODS", "inside", None, "board engine; never measured", BOARD),
    ("switch:PM_NBA_TRIES", "inside", None, "board engine; reads box.json once, not measured on the box", BOARD),
    ("switch:PM_NBA_SETTLED_FORM", "inside", None, "board engine; reuses the rows PM_NBA_TRIES already holds, one extra list of references; not measured on the box", BOARD),
    ("switch:PM_NBA_TRIM_CENTRE", "inside", None, "board engine; one short string a game, not measured on the box", BOARD),
    ("switch:PM_NBA_TEAM_MINUTES", "inside", None, "a few sums a team before the draw; Mac peak 216 MB on 12 games, unchanged (W189.4); the box not measured", BOARD),
    ("switch:PM_NBA_SOLVE_POINTS", "inside", None, "one (draws x players) array at a time inside a game's draw, not measured on the box", BOARD),
    ("switch:PM_NBA_THREE_FLOOR", "inside", None, "one array a game inside the draw, not measured on the box", BOARD),
    ("switch:PM_PROP_TIE_TOL", "inside", None, "one comparison a row", BOARD),
    ("switch:PM_NBA_PROPS_V2", "inside", None, "board engine; never measured", BOARD),
    ("switch:PM_NBA_ROSTER_MOVED", "inside", None, "board engine; never measured", BOARD),
    ("switch:PM_NBA_SHOT_MATCHUP", "inside", None, "board engine; never measured", BOARD),
    ("switch:PM_NFL_GAME_RATING", "inside", None, "ON from 12-26; box dry run 12-25 with all three NFL keys: 239.9 MB peak", BOARD),
    ("switch:PM_NFL_PLAYER_USAGE", "inside", None, "as PM_NFL_GAME_RATING", BOARD),
    ("switch:PM_NFL_SIM_V4", "inside", None, "as PM_NFL_GAME_RATING", BOARD),
    ("switch:PM_NFL_PLAYOFF_INPUTS", "inside", None, "board engine and game store; a few more weeks of rows, not measured", BOARD),
    ("switch:PM_NFL_WHO_IS_OUT", "inside", None, "board engine reads one committed file; the injury job's rebuild (2 snap files, rosters, every 6 h) is not measured on the box", BOARD),
    ("switch:PM_NFL_NAMED_PASSER", "inside", None, "as PM_NFL_QB_KNOWN", BOARD),
    ("switch:PM_NFL_QB_KNOWN", "inside", None, "as PM_NFL_GAME_RATING; reads one small committed file", BOARD),
    ("switch:PM_NFL_OWN_CENTRE", "inside", None, "board challenger job; measured off the box only, W182.3", BOARD),
    ("switch:PM_NFL_STARTER_FIX", "inside", None, "off-box builds only; no box job reads it, W182.3", BOARD),
    ("switch:PM_NFL_SEASON_STAKES", "inside", None, "board engine; never measured", BOARD),
    ("switch:PM_NHL_ENDGAME", "inside", None, "board engine (W182.4); never measured; row added by W183.5 when the inventory was regenerated", BOARD),
    ("switch:PM_NHL_PLAYER_USAGE", "inside", None, "box dry run 12-25: 290.5 MB peak of a 300 cap", BOARD),
    ("switch:PM_NHL_SCRATCHES", "inside", None, "board engine; never measured", BOARD),
    ("switch:PM_NHL_SHAPE_V2", "inside", None, "board engine; never measured", BOARD),
    ("switch:PM_NHL_SOURCE_STAMP", "inside", None, "board engine (W186.2); adds two short stamp fields", BOARD),
    ("switch:PM_NHL_LATE_REPRICE", "inside", None, "board engine writes one inputs file a game; the late pass is its own cron line, not installed, not measured on the box", BOARD),
    ("switch:PM_MUSE_STATUS_ROWS", "inside", None, "accepts one more column name; no memory", ALL),
    ("switch:PM_NHL_TEAM_FORM", "inside", None, "ON since 12-25; ran inside its cap", BOARD),
    ("switch:PM_NHL_WHO_PLAYS", "inside", None, "board engine; never measured", BOARD),
    ("switch:PM_REASON_SCORE", "inside", None, "tree reason score; never measured", ALL),
    ("switch:PM_ONE_MACHINE_PLAYERS", "inside", None, "reads small choices files; never measured", ALL),
    ("switch:PM_FRESH_WORTH", "inside", None, "reads one small night-rows file into the choices; never measured", ALL),
    ("switch:PM_PARLAY_LINKS_V2", "inside", None, "parlay log (W184.5); Mac replay with settle peak 63.7 MB; not measured on the box", ALL),
    ("switch:PM_POG_PAIR_PRICE", "inside", None, "pot of gold pair price; never measured", ALL),
    ("switch:PM_PROPS_TONIGHT", "inside", None, "props runner; never measured", ALL),
    ("install:cron|*/5 * * * *|scripts/run_exit_manager.py", "new", None, "W177.3; never measured on the box", ALL),
]

# the scheduled form of rows 1-2, at the three times the block asks about (11:00Z is no longer scheduled)
RUNNER = [(f"run_board_engines.py {t}Z", "new", 241, "Mac: NFL produce 226 + the parent", (h,))
          for t, h in (("07:05", 7), ("11:00", 11), ("14:30", 14))]


def parse(paths) -> dict:
    """{(month-day, hour): (lowest MB seen, {process: largest RSS MB at that low})} across every sampler result."""
    out: dict = {}
    for p in sorted(paths):
        with open(p, encoding="utf-8") as f:
            lines = [ln.rstrip("\n") for ln in f if LINE.match(ln.rstrip("\n"))]
        for line in lines:
            m = LINE.match(line)
            if not m:
                continue
            key, mb = (f"{m[1]}-{m[2]}", int(m[3])), int(m[4])
            if key in out and out[key][0] <= mb:
                continue
            procs: list = []
            for part in m[5].split("  + "):
                name, _, rss = part.removesuffix(" MB").rpartition(" ") if part.endswith(" MB") else ("", "", "")
                if name:
                    procs.append((name.strip(), float(rss)))
            out[key] = (mb, procs)
    return out


def window(samples: dict, days: int = DAYS) -> dict:
    """The last ``days`` calendar days of the record. A December-to-January record sorts by the year each month-day belongs to."""
    def day(k):
        mo, d = map(int, k[0].split("-"))
        return date(2027 if mo < 6 else 2026, mo, d)

    if not samples:
        return {}
    first = max(map(day, samples)) - timedelta(days=days - 1)
    return {k: v for k, v in samples.items() if day(k) >= first}


def lows(samples: dict) -> dict:
    """{hour: (lowest MB, month-day, processes)}"""
    out: dict = {}
    for (day, hour), (mb, procs) in sorted(samples.items()):
        if hour not in out or mb < out[hour][0]:
            out[hour] = (mb, day, procs)
    return out


def replay(samples: dict) -> dict:
    """The record with the W175.3 sizes: each sample gains what its two named processes no longer hold. An upper bound on the
    gain: the sampler keeps two processes, and a different minute may become the hour's low."""
    out = {}
    for k, (mb, procs) in samples.items():
        new = [(n, AFTER[n](r) if n in AFTER else r) for n, r in procs]
        out[k] = (int(round(mb + sum(a[1] - b[1] for a, b in zip(procs, new)))), new)
    return out


def span(hours) -> str:
    """(0,1,2,7) -> '00-02, 07'"""
    runs: list = []
    for h in sorted(hours):
        if runs and h == runs[-1][1] + 1:
            runs[-1][1] = h
        else:
            runs.append([h, h])
    return ", ".join(f"{a:02d}" if a == b else f"{a:02d}-{b:02d}" for a, b in runs) + "Z" if runs else "none"


def fit(low: dict, hours, need) -> tuple:
    """(verdict, hours that fit, most MB that may be added in the fitting hours). ``need`` None = size unknown: room only."""
    seen = [h for h in hours if h in low]
    ok = [h for h in seen if low[h][0] - (need or 0) >= SPARE_MB]
    room = min((low[h][0] - SPARE_MB for h in ok), default=0)
    if not seen:
        return "no record", [], 0
    if not ok:
        return "does not fit", ok, room
    if need is None:
        return "size needed", ok, room
    return ("fits" if len(ok) == len(seen) else "fits some hours"), ok, room


def cell(low: dict, kind: str, mb, hours) -> str:
    if kind == "off":
        return "-"
    if kind == "new" and mb is None:
        verdict, ok, room = fit(low, hours, None)
        return "does not fit" if not ok else f"size needed: room {room} MB at {span(ok)}"
    verdict, ok, room = fit(low, hours, mb)
    if verdict == "size needed":
        rooms = [low[h][0] - SPARE_MB for h in ok]
        no = [h for h in hours if h in low and h not in ok]
        return (f"does not fit {span(no)}; " if no else "") + f"{span(ok)} only if it adds <= {min(rooms)}-{max(rooms)} MB"
    return verdict if verdict in ("fits", "does not fit", "no record") else f"fits {span(ok)} only"


def table(samples: dict, items=None) -> str:
    before, after = lows(window(samples)), lows(window(replay(samples)))
    rows = ["| piece | MB (source) | runs | fits, measured | fits, after W175.3 (estimate) |", "|---|---|---|---|---|"]
    for ident, kind, mb, source, hours in (items if items is not None else ITEMS + RUNNER):
        name = ident.split("|")[-1].replace("scripts/", "").replace("switch:", "")
        size = f"{mb if mb is not None else '?'} ({source})" if kind != "off" else source
        rows.append(f"| {name} | {size} | {'all hours' if len(hours) == 24 else span(hours)} | {cell(before, kind, mb, hours)} "
                    f"| {cell(after, kind, mb, hours)} |")
    return "\n".join(rows)


def replay_table(samples: dict) -> str:
    before, after = lows(window(samples)), lows(window(replay(samples)))
    rows = ["| hour Z | low before | low after (estimate) | who is there after |", "|---|---|---|---|"]
    for h in sorted(before):
        who = " + ".join(f"{n.replace('prediction_market_bot.', '')} {r:.0f}" for n, r in after[h][2]) or "not named"
        rows.append(f"| {h:02d} | {before[h][0]} ({before[h][1]}) | {after[h][0]} | {who if after[h][0] < GATE_MB else '-'} |")
    return "\n".join(rows)


def under_gate(samples: dict, since: str = "12-15") -> list:
    """[((month-day, hour), (MB, processes))] for every hourly low under the gate since ``since`` (December dates)."""
    return sorted((k, v) for k, v in samples.items() if k[0] >= since and v[0] < GATE_MB)


def pairs(samples: dict, since: str = "12-15") -> list:
    under = [v for _, v in under_gate(samples, since)]
    c = collections.Counter(" + ".join(sorted(n for n, _ in procs)) for _, procs in under)
    jobs = collections.Counter(n for _, procs in under for n in {n for n, _ in procs})
    return [len(under), jobs.most_common(10), c.most_common(10)]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--results", type=Path, default=RESULTS)
    ap.add_argument("--peak", type=float, help="ask about one job: its peak MB (needs --hours)")
    ap.add_argument("--hours", help="UTC hours, comma separated")
    ap.add_argument("--replay", action="store_true")
    ap.add_argument("--pairs", action="store_true")
    a = ap.parse_args(argv)
    samples = parse(a.results.glob("*mem_sample_read*.md"))
    if not samples:
        print(f"no sampler results under {a.results}", file=sys.stderr)
        return 2
    if a.peak is not None:
        if not a.hours:
            ap.error("--peak needs --hours")
        verdict, ok, _ = fit(lows(window(samples)), [int(h) for h in a.hours.split(",")], a.peak)
        print(f"{verdict}: {span(ok)}")
    elif a.replay:
        print(replay_table(samples))
    elif a.pairs:
        total, jobs, both = pairs(samples)
        print(f"hours under {GATE_MB} MB since 12-15: {total}")
        for title, rows in (("job", jobs), ("pair", both)):
            for k, n in rows:
                print(f"{title}\t{n}\t{k}")
        for (day, hour), (mb, procs) in under_gate(samples):
            print(f"low\t{day} {hour:02d}Z\t{mb}\t" + " + ".join(f"{n} {r:.0f}" for n, r in procs))
    else:
        print(table(samples))
    return 0


if __name__ == "__main__":
    sys.exit(main())
