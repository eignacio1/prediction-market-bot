"""W62.1 Part B: silent-arm alarm (GG-532 follow-on).

One question per arm: was at least one game scheduled to START inside this arm's window (last N hours, per the
arm's OWN schedule source) while the arm wrote ZERO rows in that window? Off-days and off-season have no games,
so they are never alarms. Computed on read; reads files only, writes nothing, touches no order/stake/cron.

Why this exists: the MLB postseason shadow wrote nothing for ~29h (GG-532) and was found by hand. Every other
freshness chip is mtime-based and goes quiet-green on an off-day; none asks "was there anything to write?".

W184.1 (GG-2194): "was there anything to write?" is not answered by the runner's own schedule alone. NBA, NFL and NHL have a SECOND SOURCE,
a schedule file committed to the repo, that fills every ET day the runner's store does not have (``SECOND_SOURCES``). An arm with none is
named in ``BLIND`` with the reason; ``tests/test_alarms_do_not_share_a_source.py`` fails on an arm that is in neither.

N per arm is stated on its ``ArmSpec.why``. Rows count if written up to ``lead_h`` BEFORE the window opens: the
pregame arms write T3 rows up to 60 minutes before a start, so a game at the window's left edge was
legitimately served by a row just before it.
"""
from __future__ import annotations

import json
import os
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Callable, Optional
from zoneinfo import ZoneInfo

from prediction_market_bot.io_jsonl import exists, gz_tail_lines

_NOT_STARTED = ("postponed", "cancel", "suspend")


@dataclass(frozen=True)
class ArmSpec:
    key: str
    name: str
    window_h: float      # N: games started in the last N hours must have been served by a row in that window
    lead_h: float        # rows written this long before the window opens still count (T3 writes <=1h pre-start)
    why: str             # reason N was chosen (shown in docs/tests, not the UI)
    # (min_h, max_h) horizon window of a T1-ONLY arm. Such an arm legitimately writes nothing once a game is inside
    # 12h of start, so "a row near the start" is the wrong question (W79.1): ask "was the game served at all inside
    # its own T1 window?" instead. None = the arm runs T2/T3 as well and the recency rule above applies.
    t1_window_h: Optional[tuple] = None
    # A game is only "expected to have a row" once it has been under way this long. GG-1440 (W95.3): T4 writes from first
    # pitch, the schedule holds the :00/:30-rounded start, so the first row trails it by 8-16 min every night. 0 = no grace.
    start_grace_h: float = 0.0
    # W142.4 / GG-2042: schedule-following modes. A once-a-day job cannot be judged by "games started in the last N hours":
    # for most of the day its last scheduled run is older than N. per_run = (lo_h, hi_h): the job is judged per SCHEDULED RUN
    # (from deploy/cron*): it is silent only when the latest run that should have finished (run_grace_h ago) served games
    # tipping lo_h..hi_h after it started, and wrote nothing since it started.
    per_run: Optional[tuple] = None
    run_grace_h: float = 1.0
    # run_gated: a job that only runs in certain hours (in-play pollers) cannot have served a game that started before its
    # first run of the day: a game counts only if a scheduled run fell between its start and now.
    run_gated: bool = False


@dataclass
class ArmInput:
    spec: ArmSpec
    game_starts: Optional[list[datetime]]   # tz-aware UTC starts from the arm's own schedule; None = unreadable
    last_row_ts: Optional[datetime]         # newest row the arm wrote (tz-aware UTC); None = none found
    note: str = ""                          # why a source was unreadable
    row_times: Optional[list] = None        # every recent row ts (tz-aware UTC); only T1-only arms need it
    runs: Optional[list] = None             # W142.4: scheduled run instants (UTC) from deploy/cron*, last ~72h up to now; None = unreadable


SPECS = {
    "mlb_shadow": ArmSpec("mlb_shadow", "MLB game-market shadow", 12, 1,
                          "T1 cron every 6h + T3 every 10 min in the 15-60 min pre-start window: any game that "
                          "started in 12h had >=2 T1 runs and a T3 pass, so zero rows in 12h is a dead arm"),
    "nfl_shadow": ArmSpec("nfl_shadow", "NFL shadow", 12, 1,
                          "same T1 6h / T2 hourly / T3 10-min cron shape as the MLB shadow"),
    "nfl_qb_challenger": ArmSpec("nfl_qb_challenger", "NFL QB challenger shadow", 12, 1,
                                 "W65.3: T1-ONLY 6h cron (--bands T1, no T2/T3 line). W79.1: it stops writing 12h before "
                                 "kickoff by design, so a game that started in the last 12h is served iff the arm wrote a "
                                 "row inside that game's own 12-48h T1 window (the W78.1 'silent 17.8h' alarm on the "
                                 "10-15 SEA@DEN game was false: 12 rows at horizons 42.0 -> 12.0h)",
                                 t1_window_h=(12.0, 48.0)),
    "nfl_v3_challenger": ArmSpec("nfl_v3_challenger", "NFL engine v3 challenger shadow (EXP-NFLD1-001)", 12, 1,
                                 "W141.4: runs inside the T1 pregame cron (--bands T1) only while PM_NFL_ENGINE_V3=on, so it is judged only when "
                                 "deploy/demo_fill.env (what the cron sources) says on; same 12-48h T1 window as the QB challenger, so a game that "
                                 "started in 12h is served iff a row landed inside its own T1 window. A stage that errors every run leaves "
                                 "_attempts.jsonl lines and no cell rows: that is exactly the silence this probe names",
                                 t1_window_h=(12.0, 48.0)),
    "nhl_shadow": ArmSpec("nhl_shadow", "NHL shadow", 12, 1,
                          "T1 daily 14:00Z, T2 every 30 min 15-01Z, T3 every 10 min 17-02Z: evening starts get "
                          "rows within the hour; 12h keeps a matinee start from false-alarming before T1 at 14Z"),
    "nba_preseason_shadow": ArmSpec("nba_preseason_shadow", "NBA preseason shadow", 12, 1,
                                    "hourly smoke-test cron (:57) writes whenever a preseason game is in window"),
    "nba_shadow": ArmSpec("nba_shadow", "NBA regular-season shadow", 12, 1,
                          "T1 6h / T2 hourly / T3 10-min crons, same shape as MLB/NFL"),
    "nba_player_points_shadow": ArmSpec("nba_player_points_shadow", "NBA player points shadow", 12, 1,
                                        "W67.1: EXP-039 points arm (T1 6h / T2 hourly / T3 10-min crons). The game-market "
                                        "arm excludes PLAYER_POINTS files (W78.3/GG-892) so neither arm masks the other"),
    "nba_player_points_minutes_shadow": ArmSpec(
        "nba_player_points_minutes_shadow", "NBA player points minutes+injury challenger (EXP-040)", 12, 1,
        "W70.2: EXP-040 rides the EXP-039 runner (same T1/T2/T3 crons), strike 15 only, own NBAMIN_*.jsonl ledgers; "
        "silent while EXP-039 writes means the challenger arm itself is dead (runner exits rc 3 and prints EXP-040 ARM FAILED)"),
    "nba_engine_v1": ArmSpec("nba_engine_v1", "NBA engine v1 (EXP-044)", 12, 1,
                             "W95.1: one cron pass every 10 min over 16-04 UTC logs each regular-season game once at the "
                             "first pass in [tip-60, tip); a game that tipped in 12h with no logged_at row inside the "
                             "window (or the hour before) means the runner or the daily refresh is dead"),
    "nba_engine_v2": ArmSpec("nba_engine_v2", "NBA engine v2 (EXP-044b)", 12, 1,
                             "W95.1: same cron line as v1 (run second); silent while v1 writes means v2 itself failed"),
    "nba_engine_v3": ArmSpec("nba_engine_v3", "NBA engine v3 (EXP-044c)", 12, 1,
                             "W97.1: own cron line (own lock) every 10 min over 16-04 UTC; a game that tipped in 12h with no "
                             "logged_at row means the v3 runner, its injury-snapshot log or the daily refresh is dead; silent "
                             "while v1/v2 write means v3 itself failed"),
    "nfl_passyds_snap": ArmSpec(
        "nfl_passyds_snap", "NFL passing-yards pre-kickoff snapshot (W81.3)", 12, 0.1,
        "W81.3: the snapshot cron runs every 20 min, so any listed game gets >=1 row inside the 30 min before its "
        "kickoff (thin-market pre-registration section 6). Served iff a snap row sits inside [kickoff-30min, kickoff] "
        "(+-6 min slack). A game Kalshi never listed KXNFLPASSYDS for reads as silent: check the listing first",
        t1_window_h=(0.0, 0.5)),
    "t1_mlb": ArmSpec("t1_mlb", "T1 MLB paper pipeline", 30, 0,
                      "the T1 pipeline runs once a day (11:00Z PIPE-05, 18:45Z PIPE-06pre); 30h = one missed "
                      "daily run plus slack"),
    "t4_mlb": ArmSpec("t4_mlb", "T4 MLB live", 3, 0,
                      "T4 writes a cycle-log row every 45-90s while a game is live; a game lasts ~3h, so a game "
                      "that started 3h ago with no row is a dead process (GG-163 ran 43h unnoticed). GG-1440: first "
                      "row trails the scheduled start by 8-16 min, so a game is only expected once 0.5h in",
                      start_grace_h=0.5),
    # ---- W130.5: every live writer of forecast or order rows has a probe (GG-163 class: an arm that goes dark with no alarm) ----
    "nba_props_exp047": ArmSpec("nba_props_exp047", "NBA player props EXP-047", 12, 1,
                                "W130.5: hourly :39 cron (run_nba_engine_props_shadow.py) logs T1/T2/T3 rows for every listed player-prop "
                                "market; a game that tipped in 12h with no NBAENG_* row in exp_output/PREGAME_SHADOW_EXP047 means the "
                                "runner, its box/tips inputs or the Kalshi listing read is dead (live since 11-12 with no probe before this)"),
    "nba_props_exp047_c1": ArmSpec("nba_props_exp047_c1", "NBA player props EXP-047-C1 (lineup-cross)", 12, 1,
                                   "W130.5: default OFF (PM_PROPS_C1); judged only once its ledger dir exists, then it must write whenever EXP-047 does"),
    "nba_props_exp047_c2": ArmSpec("nba_props_exp047_c2", "NBA player props EXP-047-C2", 12, 1,
                                   "W130.5: same cron pass as EXP-047, own ledger dir; silent while EXP-047 writes means the challenger itself failed"),
    "nba_props_exp047_s": ArmSpec("nba_props_exp047_s", "NBA player props EXP-047-S (shrunk means)", 12, 1,
                                  "W130.5: default ON since W129.2 (PM_PROPS_SHRUNK); same cron pass, own ledger dir PREGAME_SHADOW_EXP047_S"),
    "nba_props_exp047_pam5": ArmSpec("nba_props_exp047_pam5", "NBA player props EXP-047-PAM5 (archetype)", 12, 1,
                                     "W140.2 / GG-2041: default ON (W130.4); same cron pass, own ledger dir PREGAME_SHADOW_EXP047_PAM5; "
                                     "it died with C2 and S on 12-02 16:39Z (truncated box.json, GG-2035) and no alarm named it"),
    "ride_board": ArmSpec("ride_board", "Ride/fade board (decisions)", 12, 1,
                          "W130.5: cron every 5 min through the NBA/NHL/NFL windows logs a decision row per routed market; a game that "
                          "started in 12h with no decisions row (logs/ride_board/decisions_<day>.jsonl) means the board is dead"),
    "arm_orders": ArmSpec("arm_orders", "Arm orders (demo forward test)", 12, 1,
                          "W130.5: the router writes an arm_order / arm_would_order / arm_skip row for each routed forecast "
                          "(logs/arm_orders/orders.jsonl); a game that started in 12h with no row of any kind means the order path is dead"),
    "nba_combo_shadow": ArmSpec("nba_combo_shadow", "NBA combo pot-of-gold shadow (W126.4)", 12, 1,
                                "W130.5: paused and not installed on the box today; judged once exp_output/COMBO_SHADOW exists, so the probe "
                                "is armed the moment the cron goes live"),
    "combo_rfq_demo": ArmSpec("combo_rfq_demo", "NBA combo RFQ demo execution (W130.3)", 12, 1,
                              "W130.5: once-a-day demo RFQ run (18:17Z, deploy/cron.nba_combo_shadow). Judged once exp_output/COMBO_RFQ_DEMO exists. "
                              "W142.4 / GG-2042: judged PER SCHEDULED RUN, not by a 12h window (a 12h window read SILENT from ~07:30Z to 18:17Z "
                              "every day and refused two installs): silent only when the latest run due (1h grace) should have served games "
                              "tipping 0.5-30h after it (the script's own to-tip window) and wrote no row since it started",
                              per_run=(0.5, 30.0)),
    "nhl_inplay_shadow": ArmSpec("nhl_inplay_shadow", "NHL in-play shadow pricer (W129.7)", 3, 0,
                                 "W130.5: paused and not installed; polls every 2 min while a game is live, so a game started 3h ago with no "
                                 "row is dead. Judged once data/shadow/nhl_inplay exists. W142.4: run_gated, the poller only runs 17-06Z, so a game "
                                 "that started before its first run of the day is not a miss", run_gated=True),
    "nhl_inplay_t5_shadow": ArmSpec("nhl_inplay_t5_shadow", "NHL in-play T5 slice, final 5 min of regulation (W143.3, EXP-NHLINPLAY-002)", 6, 0,
                                    "W143.3: the same pass as nhl_inplay_shadow also writes data/shadow/nhl_inplay/<MARKET_TYPE>_T5.jsonl for a state in "
                                    "period 3 with <= 5.0 min left. A game only reaches that state ~2h15 after puck drop, so a game counts once it has been "
                                    "under way 3h (start_grace_h) and for 6h after it started; run_gated like its parent poller (17-06Z). Reads ONLY *_T5.jsonl: "
                                    "pass_log.jsonl is written on every pass (idle included) and would hide a dead slice. Judged once a *_T5.jsonl exists. "
                                    "A blowout can leave a legitimate game with no two-sided quote in the last 5 min, so the probe reads the arm, not one game",
                                    start_grace_h=3.0, run_gated=True),
    "nfl_inplay_shadow": ArmSpec("nfl_inplay_shadow", "NFL in-play shadow pricer (W130.1, probe added W140.1)", 3, 0,
                                 "installed 2026-11-26; polls every 2 min while a game is live, so an NFL game started 3h ago with no market "
                                 "row is dead. pass_log.jsonl is EXCLUDED: it is written every pass (IDLE / BLIND included), so it proves "
                                 "the cron ran, not that a game was priced. apisports_capture.jsonl is EXCLUDED too (W172.7, GG-2059): it is the recorder "
                                 "writing scoreboard rows, not a priced market. Expected to read SILENT while the ESPN scoreboard 403s the box (GG-2037). "
                                 "W142.4: run_gated, the poller only runs 17-06Z, so a game that started before its first run of the day is not a miss",
                                 run_gated=True),
}


# W172.7 / GG-2059: files in data/shadow/nfl_inplay that are written whether or not a market was priced. The pass log is
# written every pass; the API-Sports capture every poll of a live game (from kickoff, with or without a T5 price).
NFL_INPLAY_NOT_PRICES = ("pass_log.jsonl", "apisports_capture.jsonl")

# W142.4 / GG-2042: which deploy/cron* line(s) carry each probe's job: (tokens, exclude). tests/test_silent_arm_windows.py pins every
# probe to either a binding here or a stated reason it has none, and fails when a window is shorter than the longest wait between
# the job's scheduled runs (that shape reads SILENT on a healthy job). None = the job has no cron line of its own.
CRON_BINDING: dict = {
    "mlb_shadow": (("run_mlb_pregame_shadow.py",), ()),
    "nfl_shadow": (("run_pregame_shadow.py",), ()),
    "nfl_qb_challenger": (("run_nfl_qb_challenger_shadow.py",), ()),
    "nfl_v3_challenger": None,       # a stage inside the nfl_shadow T1 line (--bands T1); no cron line of its own
    "nfl_passyds_snap": (("passyds_prekickoff_snapshot.py",), ()),
    "nhl_shadow": (("run_nhl_shadow_staked.py",), ()),
    "nba_preseason_shadow": (("run_nba_pregame_shadow.py --preseason",), ()),
    "nba_shadow": (("run_nba_pregame_shadow.py",), ("--preseason",)),
    "nba_player_points_shadow": (("run_nba_player_points_shadow.py",), ("--preseason", "_settle")),
    "nba_player_points_minutes_shadow": (("run_nba_player_points_shadow.py",), ("--preseason", "_settle")),
    "nba_engine_v1": (("nba_engine.live",), ("nba_engine.live_v3",)),
    "nba_engine_v2": (("nba_engine.live",), ("nba_engine.live_v3",)),
    "nba_engine_v3": (("nba_engine.live_v3",), ()),
    "t1_mlb": (("run_mlb_paper_trade.py", "run_mlb_pregame.py"), ()),
    "t4_mlb": None,                  # systemd t4-mlb.timer / service, not a cron line
    "nba_props_exp047": (("run_nba_engine_props_shadow.py",), ()),
    "nba_props_exp047_c1": (("run_nba_engine_props_shadow.py",), ()),
    "nba_props_exp047_c2": (("run_nba_engine_props_shadow.py",), ()),
    "nba_props_exp047_s": (("run_nba_engine_props_shadow.py",), ()),
    "nba_props_exp047_pam5": (("run_nba_engine_props_shadow.py",), ()),
    "ride_board": (("run_ride_board.py",), ()),
    "arm_orders": (("run_ride_board.py",), ()),
    "nba_combo_shadow": (("nba_combo_shadow.py",), ()),
    "combo_rfq_demo": (("combo_rfq_demo.py",), ()),
    "nhl_inplay_shadow": (("nhl_inplay_shadow.py",), ()),
    "nhl_inplay_t5_shadow": (("nhl_inplay_shadow.py",), ()),
    "nfl_inplay_shadow": (("run_nfl_inplay_shadow.py",), ()),
}


def _cron_lines(repo: Path, key: str) -> Optional[list]:
    from prediction_market_bot.pregame_shadow import cron_schedule as cs
    b = CRON_BINDING.get(key)
    if not b:
        return None
    tokens, exclude = b
    return [x for t in tokens for x in cs.job_lines(repo, t, exclude)]


def scheduled_runs(repo: Path, key: str, now: datetime, hours: float = 72.0) -> Optional[list]:
    """Scheduled run instants (UTC) of the probe's job in the last ``hours`` up to ``now``. None = no cron line / unparsable line
    (the probe reports 'cannot check', never a guess)."""
    from prediction_market_bot.pregame_shadow import cron_schedule as cs
    lines = _cron_lines(Path(repo), key)
    if not lines or any(cs.parse_line(ln) is None for _, ln in lines):
        return None
    return cs.runs_between(lines, _aware(now) - timedelta(hours=hours), _aware(now))


def window_sweep(repo: Path) -> list:
    """One row per probe: its window vs the longest wait between its job's scheduled runs. ``verdict``:
    ok (window covers the longest gap) | per_run / run_gated (judged by schedule, window is informational) |
    FALSE_ALARM_RISK (window shorter than the longest gap: reads SILENT on a healthy job) | no_cron_line | unparsable."""
    from prediction_market_bot.pregame_shadow import cron_schedule as cs
    out = []
    for key, spec in SPECS.items():
        lines = _cron_lines(Path(repo), key)
        row = {"key": key, "window_h": spec.window_h, "lead_h": spec.lead_h, "max_gap_h": None, "verdict": "", "cron_lines": 0}
        if key in CRON_BINDING and CRON_BINDING[key] is None:
            row["verdict"] = "no_cron_line"
        elif not lines:
            row["verdict"] = "no_cron_line"
        else:
            row["cron_lines"] = len(lines)
            if any(cs.parse_line(ln) is None for _, ln in lines):
                row["verdict"] = "unparsable"
            else:
                gap = cs.max_gap_hours(lines)
                row["max_gap_h"] = gap
                if spec.per_run is not None:
                    row["verdict"] = "per_run"
                elif spec.run_gated:
                    row["verdict"] = "run_gated"
                elif gap is not None and gap > spec.window_h + spec.lead_h:
                    row["verdict"] = "FALSE_ALARM_RISK"
                else:
                    row["verdict"] = "ok"
        out.append(row)
    return out


def _aware(t: datetime) -> datetime:
    return t if t.tzinfo else t.replace(tzinfo=timezone.utc)


def _idle_reason(inp: ArmInput, now: datetime) -> str:
    """Why nothing is expected: the last scheduled game seen, or an empty schedule (offseason)."""
    past = [g for g in (_aware(x) for x in inp.game_starts) if g <= now]
    ahead = [g for g in (_aware(x) for x in inp.game_starts) if g > now]
    if ahead:
        return f"next game {min(ahead).strftime('%Y-%m-%d %H:%MZ')}"
    if past:
        return f"last game {max(past).strftime('%Y-%m-%d')}, none scheduled after"
    return "no games on the schedule (offseason or no slate)"


def schedule_ran_out(inputs: list, arms: list, now: datetime) -> list:
    """GG-2194: an arm whose own schedule ends while another arm of the same sport has games is SILENT, not idle. 15 NBA cells stopped after the
    12-24 slate because their schedule store ran out; this alarm read the same store and said "none scheduled after"."""
    now = _aware(now)
    busy = {i.spec.key.split("_")[0]: a["name"] for i, a in zip(inputs, arms) if a.get("games_in_window")}
    out = []
    for i, a in zip(inputs, arms):
        starts = [_aware(x) for x in (i.game_starts or [])]
        sib = busy.get(i.spec.key.split("_")[0])
        if a["status"] == "idle" and sib and starts and max(starts) <= now and "preseason" not in i.spec.key:
            a = {**a, "status": "silent", "text": f"{a['name']} is SILENT: its schedule ends {max(starts):%Y-%m-%d} while {sib} has games now (its schedule source stopped)"}
        out.append(a)
    return out


def evaluate_arm(inp: ArmInput, now: datetime) -> dict:
    """Pure. status: silent | ok | idle | unknown."""
    now = _aware(now)
    s = inp.spec
    base = {"key": s.key, "name": s.name, "window_h": s.window_h}
    if inp.game_starts is None:
        return {**base, "status": "unknown", "games_in_window": None, "hours_silent": None,
                "text": f"{s.name}: cannot check ({inp.note or 'schedule source unreadable'})"}
    last = _aware(inp.last_row_ts) if inp.last_row_ts else None
    if s.per_run is not None:
        return _evaluate_per_run(inp, last, now)
    win_start = now - timedelta(hours=s.window_h)
    games = [g for g in (_aware(x) for x in inp.game_starts)
             if win_start <= g <= now - timedelta(hours=s.start_grace_h)]
    if s.run_gated and games:
        if inp.runs is None:
            return {**base, "status": "unknown", "games_in_window": None, "hours_silent": None,
                    "text": f"{s.name}: cannot check (cron schedule unreadable)"}
        runs = [_aware(r) for r in inp.runs]
        games = [g for g in games if any(g <= r <= now for r in runs)]
    if s.t1_window_h is not None and games:
        return _evaluate_t1_only(inp, games, last, now)
    wrote = last is not None and last >= win_start - timedelta(hours=s.lead_h)
    last_txt = last.strftime("%Y-%m-%d %H:%MZ") if last else "none found"
    if not games:
        return {**base, "status": "idle", "games_in_window": 0, "hours_silent": None,
                "last_row": last.isoformat() if last else None,
                "text": f"{s.name}: no games in the last {s.window_h:g}h, nothing expected ({_idle_reason(inp, now)})"}
    if wrote:
        return {**base, "status": "ok", "games_in_window": len(games), "hours_silent": None,
                "last_row": last.isoformat(),
                "text": f"{s.name}: {len(games)} game(s) started in the last {s.window_h:g}h, rows written"}
    hrs = round((now - last).total_seconds() / 3600, 1) if last else None
    since = f"no rows for {hrs:g}h" if hrs is not None else f"no rows found (looked back {s.window_h:g}h)"
    return {**base, "status": "silent", "games_in_window": len(games), "hours_silent": hrs,
            "last_row": last.isoformat() if last else None,
            "text": f"{s.name} is SILENT: {len(games)} game(s) started in the last {s.window_h:g}h but {since} "
                    f"(last row {last_txt})"}


def _evaluate_per_run(inp: ArmInput, last: Optional[datetime], now: datetime) -> dict:
    """W142.4: judge a once-a-day (or sparse) job per scheduled run. Silent only when a run that should be finished wrote nothing."""
    s = inp.spec
    lo_h, hi_h = s.per_run
    base = {"key": s.key, "name": s.name, "window_h": s.window_h}
    if inp.runs is None:
        if not inp.game_starts:      # nothing on the schedule (paused / not installed): nothing to judge, so nothing to be unsure of
            return {**base, "status": "idle", "games_in_window": 0, "hours_silent": None,
                    "text": f"{s.name}: no games on the schedule, nothing expected"}
        return {**base, "status": "unknown", "games_in_window": None, "hours_silent": None,
                "text": f"{s.name}: cannot check (cron schedule unreadable)"}
    due = [r for r in (_aware(x) for x in inp.runs) if r <= now - timedelta(hours=s.run_grace_h)]
    last_txt = last.strftime("%Y-%m-%d %H:%MZ") if last else "none found"
    if not due:
        return {**base, "status": "idle", "games_in_window": 0, "hours_silent": None, "last_row": last.isoformat() if last else None,
                "text": f"{s.name}: no scheduled run has come due yet, nothing expected"}
    run = max(due)
    games = [g for g in (_aware(x) for x in inp.game_starts)
             if run + timedelta(hours=lo_h) <= g <= run + timedelta(hours=hi_h)]
    run_txt = run.strftime("%Y-%m-%d %H:%MZ")
    if not games:
        return {**base, "status": "idle", "games_in_window": 0, "hours_silent": None, "last_row": last.isoformat() if last else None,
                "text": f"{s.name}: the {run_txt} run had no games tipping {lo_h:g}-{hi_h:g}h after it, nothing expected"}
    if last is not None and last >= run:
        return {**base, "status": "ok", "games_in_window": len(games), "hours_silent": None, "last_row": last.isoformat(),
                "text": f"{s.name}: the {run_txt} run served {len(games)} game(s) and wrote rows"}
    hrs = round((now - last).total_seconds() / 3600, 1) if last else None
    return {**base, "status": "silent", "games_in_window": len(games), "hours_silent": hrs,
            "last_row": last.isoformat() if last else None,
            "text": f"{s.name} is SILENT: the {run_txt} run should have served {len(games)} game(s) and wrote nothing (last row {last_txt})"}


def _evaluate_t1_only(inp: ArmInput, games: list, last: Optional[datetime], now: datetime) -> dict:
    """T1-only arms: each game that started in the window must have >=1 row inside [start-max_h, start-min_h]
    (plus a lead_h slack either side for the run-time vs. horizon rounding)."""
    s = inp.spec
    lo_h, hi_h = s.t1_window_h
    slack = timedelta(hours=s.lead_h)
    rows = [_aware(t) for t in (inp.row_times or [])]
    unserved = [g for g in games
                if not any(g - timedelta(hours=hi_h) - slack <= t <= g - timedelta(hours=lo_h) + slack for t in rows)]
    base = {"key": s.key, "name": s.name, "window_h": s.window_h, "games_in_window": len(games),
            "last_row": last.isoformat() if last else None}
    if not unserved:
        return {**base, "status": "ok", "hours_silent": None,
                "text": f"{s.name}: {len(games)} game(s) started in the last {s.window_h:g}h, all served inside their "
                        f"T1 window ({lo_h:g}-{hi_h:g}h pre-start)"}
    hrs = round((now - last).total_seconds() / 3600, 1) if last else None
    last_txt = last.strftime("%Y-%m-%d %H:%MZ") if last else "none found"
    return {**base, "status": "silent", "hours_silent": hrs,
            "text": f"{s.name} is SILENT: {len(unserved)} of {len(games)} game(s) started in the last {s.window_h:g}h "
                    f"had no row inside their T1 window ({lo_h:g}-{hi_h:g}h pre-start) (last row {last_txt})"}


def silent_arms(inputs: list[ArmInput], now: datetime) -> dict:
    arms = schedule_ran_out(inputs, [evaluate_arm(i, now) for i in inputs], now)
    return {"as_of": _aware(now).strftime("%Y-%m-%dT%H:%M:%SZ"), "arms": arms,
            "silent": [a for a in arms if a["status"] == "silent"],
            "unknown": [a for a in arms if a["status"] == "unknown"]}


# ── loaders (read-only; every failure becomes "unknown", never a crash and never a false alarm) ──────────────

def _parse(ts) -> Optional[datetime]:
    if not ts or not isinstance(ts, str):
        return None
    try:
        from prediction_market_bot.timeparse import parse_ts as _tol  # GG-1934
        d = _tol(ts)
        if d is None:
            raise ValueError(ts)
        return _aware(d)
    except ValueError:
        return None


def _tail_lines(p: Path, nbytes: int) -> list[str]:
    if (p.parent / "segments" / p.stem).is_dir():
        # W144.5: a rotated ledger (EXP-047 families): tail of segments + live file, so a dormant ledger whose live file was emptied
        # by rotation still reports its real last row instead of looking silent
        from prediction_market_bot.io_jsonl import ledger_tail_lines_bytes
        return ledger_tail_lines_bytes(p, nbytes)
    if not p.exists():          # W171.3: compressed by disk_retention
        return gz_tail_lines(p, nbytes=nbytes)
    with p.open("rb") as f:
        f.seek(0, os.SEEK_END)
        size = f.tell()
        f.seek(max(0, size - nbytes))
        data = f.read().decode("utf-8", "replace")
    lines = data.splitlines()
    return lines[1:] if size > nbytes and lines else lines   # first line may be cut mid-row


def last_ts_in_files(files: list[Path], keys=("ts_utc", "ts", "timestamp"), nbytes: int = 1_048_576,
                     accept: Optional[Callable[[dict], bool]] = None,
                     until: Optional[datetime] = None) -> Optional[datetime]:
    """Newest row timestamp at or before ``until`` (default: no bound; the bound makes as-of replays honest)."""
    best = None
    for p in files:
        if not exists(p):
            continue
        for ln in reversed(_tail_lines(p, nbytes)):
            try:
                r = json.loads(ln)
            except ValueError:
                continue
            if accept and not accept(r):
                continue
            t = next((x for x in (_parse(r.get(k)) for k in keys) if x), None)
            if t and (until is None or t <= until):
                best = t if best is None or t > best else best
                break
    return best


def row_times_in_files(files: list[Path], keys=("ts_utc", "ts", "timestamp"), nbytes: int = 1_048_576,
                       until: Optional[datetime] = None) -> list[datetime]:
    """Every row timestamp in each file's tail (T1-only arms judge a game by rows inside its own T1 window)."""
    out = []
    for p in files:
        if not p.exists():
            continue
        for ln in _tail_lines(p, nbytes):
            try:
                r = json.loads(ln)
            except ValueError:
                continue
            t = next((x for x in (_parse(r.get(k)) for k in keys) if x), None)
            if t and (until is None or t <= until):
                out.append(t)
    return out


# GG-892 / W79.1 (Hard Rule 13 sweep): an arm's ledger files are chosen by EXACT market-type name, never by a
# sport-prefix glob. A prefix glob (MLB_*, NFL_*, NBA_*) also matches every other arm that shares the sport and
# lets its fresh rows hide a dead arm. Each name list mirrors the arm's runner CELLS (pinned by a test).
GAME_CELLS = {
    "MLB": ("MLB_MONEYLINE", "MLB_RUN_LINE", "MLB_GAME_TOTAL", "MLB_TEAM_TOTAL"),
    "NFL": ("NFL_MONEYLINE", "NFL_SPREAD", "NFL_GAME_TOTAL", "NFL_TEAM_TOTAL"),
    "NBA": ("NBA_MONEYLINE", "NBA_SPREAD", "NBA_GAME_TOTAL", "NBA_TEAM_TOTAL"),
    "NHL": ("NHL_MONEYLINE", "NHL_PUCK_LINE", "NHL_GAME_TOTAL"),
}


def cell_files(directory: Path, sport: str, prefix: str = "") -> list[Path]:
    """Ledger files of this sport's game-market cells only: ``{prefix}{cell}_*.jsonl`` (T1/T2/T3 bands)."""
    d = Path(directory)
    return sorted(p for c in GAME_CELLS[sport] for p in d.glob(f"{prefix}{c}_*.jsonl"))


_MLB_COLS = ["season", "game_type", "status", "start_utc"]


def _mlb_starts(repo: Path) -> list[datetime]:
    import pandas as pd
    from prediction_market_bot.pregame_shadow.mlb_forecaster import is_placeholder_start
    cache = repo / "exp_output" / "MLB_GAME" / "cache_w47"
    cols = _MLB_COLS      # W157.4: only the four columns used below (the cache has ~60; reading all added ~100 MB)
    g = pd.read_parquet(cache / "games.parquet", columns=cols)
    cur = cache / "games_current.parquet"
    if cur.exists():
        c = pd.read_parquet(cur, columns=cols)
        g = pd.concat([g[~g.season.isin(c.season.unique())], c], ignore_index=True)
    g = g[g.game_type.isin(["R", "F", "D", "L", "W"])]
    g = g[~g.status.astype(str).str.lower().str.contains("|".join(_NOT_STARTED))]
    out = []
    for t in pd.to_datetime(g.start_utc, utc=True, errors="coerce").dropna():
        if not is_placeholder_start(t):      # a 07:33Z placeholder is not a real start (GG-532)
            out.append(t.to_pydatetime())
    return out


def _nfl_starts(repo: Path) -> list[datetime]:
    import pandas as pd
    p = repo / "exp_output" / "NFL" / "cache_w47" / "schedule_extended.parquet"
    import pyarrow.parquet as pq
    have = set(pq.ParquetFile(p).schema_arrow.names)
    s = pd.read_parquet(p, columns=[c for c in ("gameday", "gametime") if c in have])   # W157.4: two columns of ~50
    et = ZoneInfo("America/New_York")
    out = []
    for r in s.itertuples():
        gt = getattr(r, "gametime", None)
        if isinstance(gt, str) and ":" in gt:
            hh, mm = gt.split(":")[:2]
            out.append(datetime.fromisoformat(str(r.gameday)).replace(hour=int(hh), minute=int(mm), tzinfo=et)
                       .astimezone(timezone.utc))
    return out


def _nhl_starts(repo: Path, now: datetime) -> list[datetime]:
    base = repo / "data" / "raw" / "nhl" / "schedule"
    season = now.year - (1 if now.month < 8 else 0)
    out = []
    for s in (season, season - 1):
        p = base / f"{s}.json"
        if p.exists():
            for g in json.loads(p.read_text()).get("games", []):
                t = _parse(g.get("start_time_utc"))
                if t:
                    out.append(t)
    return out


def _nba_games(repo: Path) -> list:
    import sys
    sys.path.insert(0, str(repo / "scripts"))
    import run_nba_pregame_shadow as nba     # reuse the arm's own game loader
    return nba.load_games(repo / "data" / "raw" / "nba")


def _nba_starts(repo: Path, season_type: int, games: Optional[list] = None) -> list[datetime]:
    if games is None:
        games = _nba_games(repo)
    return [t for t in (_parse(g.get("start_time_utc")) for g in games if g.get("season_type") == season_type) if t]


def _nba_engine_starts(repo: Path) -> list[datetime]:
    """Tips of the current-season regular-season games, from the event store the runner itself reads."""
    import pandas as pd
    e = pd.read_parquet(repo / "exp_output" / "NBA_EVENTS" / "raw" / "espn_schedule" / "espn_schedule_2027.parquet",
                        columns=["date", "season_type", "status_type_name"])
    e = e[e["season_type"] == 2]
    e = e[~e["status_type_name"].astype(str).str.lower().str.contains("|".join(_NOT_STARTED))]
    tips = pd.to_datetime(e["date"], utc=True, errors="coerce").dropna()
    return [t.to_pydatetime() for t in tips]


# ── W184.1: the alarm's own eyes. Each file is in git, so a broken or stopped fetch on the box cannot shorten it. These parsers are this
# module's own on purpose: nothing a runner's loader does to its schedule can reach them.
SECOND_SOURCES = {
    "NBA": "data/reference/nba_schedule_2026_27.json",     # regular season; the NBA pre-game runner also fills from it (since 12-26)
    "NFL": "data/schedules/nfl_2026.json",                 # regular season; a committed snapshot of the runner's nflverse schedule
    "NHL": "data/reference/nhl_schedule_2026_27.json",     # regular season; NHL API, fetched 12-28; no runner reads it
}
# arm key -> why the alarm still cannot see it from outside its own inputs
BLIND = {
    "mlb_shadow": "no second MLB schedule in the repo (season over until 2027)",
    "t1_mlb": "no second MLB schedule in the repo (season over until 2027)",
    "t4_mlb": "no second MLB schedule in the repo (season over until 2027)",
    "nba_preseason_shadow": "the second NBA file holds the regular season only",
}
_ET = ZoneInfo("America/New_York")


def _second_starts(repo: Path, sport: str) -> list[datetime]:
    """Starts in the sport's second source; [] when the file is absent or unreadable (the alarm then judges as it did before)."""
    try:
        d = json.loads((Path(repo) / SECOND_SOURCES[sport]).read_text())  # ledger-read-ok: committed schedule file, not a ledger
        if sport == "NBA":
            games = {(day, h, a): tip for day, h, a, tip in d["games"]}
            for m in d.get("amendments", []):
                games.pop((m.get("old_date_et") or m["date_et"], m["home"], m["away"]), None)
                if m.get("tip_utc"):
                    games[(m["date_et"], m["home"], m["away"])] = m["tip_utc"]
            return [t for t in map(_parse, games.values()) if t]
        if sport == "NFL":
            return [datetime.fromisoformat(f"{g['gameday']}T{g['gametime']}").replace(tzinfo=_ET).astimezone(timezone.utc)
                    for g in d["games"] if g.get("gametime")]
        return [t for t in (_parse(g.get("start_time_utc")) for g in d["games"] if g.get("schedule_state", "OK") == "OK") if t]
    except (OSError, ValueError, KeyError, TypeError):
        return []


def _with_second(repo: Path, sport: str, store: Callable) -> list[datetime]:
    """The runner's store, plus the second source's starts on every ET day the store has no game. Day level: a day the store knows about
    keeps the store's own times, so a retimed game is not counted twice. An unreadable store is judged from the second source alone."""
    err = None
    try:
        own = list(store())
    except Exception as e:
        own, err = [], e
    other = _second_starts(repo, sport)
    if not other:
        if err:
            raise err
        return own
    have = {t.astimezone(_ET).date() for t in own}
    extra = [t for t in other if t.astimezone(_ET).date() not in have]
    return sorted(own + extra) if extra else own


def _all_sport_starts(repo: Path, now: datetime, fns: Optional[tuple] = None) -> list[datetime]:
    """NBA + NFL + NHL starts (the sports the board and the arm orders run in). Unreadable sports are skipped; all unreadable raises."""
    out: list = []
    errs = 0
    for fn in fns or (lambda: _nba_engine_starts(repo), lambda: _nfl_starts(repo), lambda: _nhl_starts(repo, now)):
        try:
            out += fn()
        except Exception:
            errs += 1
    if errs == 3:
        raise RuntimeError("no sport schedule readable")
    return out


def _iter_tail_lines(p: Path, nbytes: int):
    """W157.4: the lines ``_tail_lines`` returns, one at a time (the last ``nbytes`` of the file, the first line dropped when the file
    is longer than that). Same text for any ledger whose rows are separated by ``\n`` / ``\r\n`` (json.dumps rows hold no other separator)."""
    if not p.exists():
        yield from gz_tail_lines(p, nbytes=nbytes)
        return
    with p.open("rb") as f:
        f.seek(0, os.SEEK_END)
        size = f.tell()
        f.seek(max(0, size - nbytes))
        first = size > nbytes
        for raw in f:
            if first:
                first = False
                continue
            yield raw.rstrip(b"\r\n").decode("utf-8", "replace")


def _t1_last(logs: Path, until: datetime) -> Optional[datetime]:
    p = logs / "audit_mlb.jsonl"
    if not exists(p):
        return None
    best = None
    for ln in _iter_tail_lines(p, 12_000_000):   # ~2-3 days of audit rows; PT-/PG- sessions are the T1 pipeline
        if '"session_id": "PT-' not in ln and '"session_id": "PG-' not in ln:
            continue
        try:
            t = _parse(json.loads(ln).get("timestamp"))
        except ValueError:
            continue
        if t and t <= until and (best is None or t > best):
            best = t
    return best


# W81.3: the snapshot job went live at this instant; a game that kicked off before it could not have been snapshotted,
# so it is not a silent-arm miss (the first box install read RED on exactly that).
PASSYDS_LIVE_SINCE = datetime(2026, 10, 20, 6, 0, tzinfo=timezone.utc)


def nfl_v3_flag_on(repo: Path) -> bool:
    """Is the NFL v3 challenger switched on where the T1 cron reads it? deploy/demo_fill.env (sourced by that cron line) is the
    shipped switch; the process env is honoured too. Missing file / key = off. Reads files only."""
    on = os.environ.get("PM_NFL_ENGINE_V3", "").strip().lower() == "on"
    try:
        for ln in (Path(repo) / "deploy" / "demo_fill.env").read_text().splitlines():
            ln = ln.strip()
            if ln.startswith("PM_NFL_ENGINE_V3="):
                on = ln.split("=", 1)[1].strip().lower() == "on"      # the last assignment wins, as `export $(grep ... | xargs)` does
    except OSError:
        pass
    return on


# A game can only have been served by the v3 challenger if a T1 run (every 6h, 12-48h before start) happened AFTER the switch went on:
# a start at least 12h + one 6h run interval after the switch has a post-switch run inside its own T1 window. Earlier starts are excused.
V3_FIRST_SERVABLE_AFTER_H = 18.0


def _v3_live_since(repo: Path) -> Optional[datetime]:
    """When the challenger could first have served a game: the first attempt row (the stage ran), else the switch file's mtime."""
    first = None
    try:
        with (Path(repo) / "exp_output" / "PREGAME_SHADOW_NFLV3" / "_attempts.jsonl").open() as fh:
            for ln in fh:
                try:
                    t = _parse(json.loads(ln).get("ts_utc"))
                except ValueError:
                    continue
                if t and (first is None or t < first):
                    first = t
    except OSError:
        pass
    if first is None:
        try:
            first = datetime.fromtimestamp((Path(repo) / "deploy" / "demo_fill.env").stat().st_mtime, tz=timezone.utc)
        except OSError:
            return None
    return first + timedelta(hours=V3_FIRST_SERVABLE_AFTER_H)


def load_inputs(repo: Path, logs: Optional[Path] = None, now: Optional[datetime] = None) -> list[ArmInput]:
    repo = Path(repo)
    logs = Path(logs) if logs else repo / "logs"
    now = _aware(now or datetime.now(timezone.utc))
    led = repo / "exp_output" / "PREGAME_SHADOW"
    pre = repo / "exp_output" / "PREGAME_SHADOW_PRESEASON"
    mlb_starts: list = []
    mlb_err = ""
    try:
        mlb_starts = _mlb_starts(repo)
    except Exception as e:
        mlb_err = f"MLB games cache: {type(e).__name__}"

    # W157.4: each schedule source is read once per pass and shared by every arm that judges against it (the NFL schedule was read 7
    # times, the NBA event schedule 10, the NBA season JSONs 4); a source that fails fails the same way for every arm, as before
    memo: dict = {}

    def once(key, fn):
        def call():
            if key not in memo:
                try:
                    memo[key] = (True, fn())
                except Exception as e:
                    memo[key] = (False, e)
            ok, v = memo[key]
            if ok:
                return v
            raise v
        return call

    nfl_s = once("nfl", lambda: _with_second(repo, "NFL", lambda: _nfl_starts(repo)))
    nba_eng_s = once("nba_eng", lambda: _with_second(repo, "NBA", lambda: _nba_engine_starts(repo)))
    nhl_s = once("nhl", lambda: _with_second(repo, "NHL", lambda: _nhl_starts(repo, now)))
    nba_games = once("nba_games", lambda: _nba_games(repo))
    nba_s = lambda st: once(("nba", st), lambda: _nba_starts(repo, st, nba_games()))   # noqa: E731
    nba_s1 = nba_s(1)
    nba_s2 = once("nba_s2", lambda: _with_second(repo, "NBA", nba_s(2)))
    all_s = once("all", lambda: _all_sport_starts(repo, now, (nba_eng_s, nfl_s, nhl_s)))

    def qb_files():
        # the QB arm's ledgers are NFLQB_{market_type}_{band}.jsonl; exact cell names, same rule as the others
        return cell_files(repo / "exp_output" / "PREGAME_SHADOW_NFLQB", "NFL", "NFLQB_")

    def v3_starts():
        # judged only while the switch the T1 cron reads is on, and only for starts the challenger could have served
        if not nfl_v3_flag_on(repo):
            return []
        since = _v3_live_since(repo)
        return [t for t in nfl_s() if since is None or t >= since]

    def v3_files():
        # W141.4: NFLV3_{market_type}_{band}.jsonl; exact cell names. _attempts.jsonl is deliberately outside the glob
        return cell_files(repo / "exp_output" / "PREGAME_SHADOW_NFLV3", "NFL", "NFLV3_")

    def passyds_files():
        # W81.3 snapshot store: snap_YYYY-MM-DD.jsonl, one file per UTC day; exact store, no shared glob (GG-892)
        return sorted((repo / "exp_output" / "PREGAME_SHADOW_PASSYDS").glob("snap_????-??-??.jsonl"))

    def arm(key, starts_fn, last_fn, row_times_fn=None):
        spec = SPECS[key]
        try:
            starts, err = starts_fn(), ""
        except Exception as e:
            starts, err = None, f"schedule: {type(e).__name__}"
        try:
            last = last_fn()
        except Exception:
            last = None
        try:
            rows = row_times_fn() if row_times_fn else None
        except Exception:
            rows = None
        runs = None
        if spec.per_run is not None or spec.run_gated:
            try:
                runs = scheduled_runs(repo, key, now)
            except Exception:
                runs = None
        return ArmInput(spec, starts, last, err, rows, runs=runs)

    def mlb_starts_fn():
        if mlb_err:
            raise RuntimeError(mlb_err)
        return mlb_starts

    def dir_files(d: Path, pat: str):
        from prediction_market_bot.io_jsonl import ledger_files
        return ledger_files(d, pat)      # W144.5: includes ledgers whose live rows were all rotated into segments

    def when_installed(d: Path, starts_fn):
        # a paused / not-yet-installed writer has no directory: nothing is expected (idle), never a false alarm
        return starts_fn if Path(d).exists() else (lambda: [])

    ex = repo / "exp_output"
    props = {k: ex / v for k, v in (("nba_props_exp047", "PREGAME_SHADOW_EXP047"), ("nba_props_exp047_c1", "PREGAME_SHADOW_EXP047_C1"),
                                    ("nba_props_exp047_c2", "PREGAME_SHADOW_EXP047_C2"), ("nba_props_exp047_s", "PREGAME_SHADOW_EXP047_S"),
                                    ("nba_props_exp047_pam5", "PREGAME_SHADOW_EXP047_PAM5"))}
    combo = ex / "COMBO_SHADOW"
    inplay = repo / "data" / "shadow" / "nhl_inplay"
    nfl_inplay = repo / "data" / "shadow" / "nfl_inplay"

    return [
        arm("mlb_shadow", mlb_starts_fn, lambda: last_ts_in_files(cell_files(led, "MLB", "MLB_"), until=now)),
        arm("nfl_shadow", lambda: nfl_s(), lambda: last_ts_in_files(cell_files(led, "NFL", "NFL_"), until=now)),
        arm("nfl_qb_challenger", lambda: nfl_s(),
            lambda: last_ts_in_files(qb_files(), until=now), row_times_fn=lambda: row_times_in_files(qb_files(), until=now)),
        arm("nfl_v3_challenger", v3_starts,
            lambda: last_ts_in_files(v3_files(), until=now), row_times_fn=lambda: row_times_in_files(v3_files(), until=now)),
        arm("nfl_passyds_snap", lambda: [t for t in nfl_s() if t >= PASSYDS_LIVE_SINCE],
            lambda: last_ts_in_files(passyds_files(), until=now),
            row_times_fn=lambda: row_times_in_files(passyds_files(), until=now)),
        arm("nhl_shadow", lambda: nhl_s(),
            lambda: last_ts_in_files(cell_files(repo / "data" / "shadow" / "nhl", "NHL"), until=now)),
        arm("nba_engine_v1", lambda: nba_eng_s(),
            lambda: last_ts_in_files([repo / "exp_output" / "NBA_ENGINE_LIVE" / "rows.jsonl"], keys=("logged_at",), until=now)),
        arm("nba_engine_v2", lambda: nba_eng_s(),
            lambda: last_ts_in_files([repo / "exp_output" / "NBA_ENGINE_LIVE_V2" / "rows.jsonl"], keys=("logged_at",), until=now)),
        arm("nba_engine_v3", lambda: nba_eng_s(),
            lambda: last_ts_in_files([repo / "exp_output" / "NBA_ENGINE_LIVE_V3" / "rows.jsonl"], keys=("logged_at",), until=now)),
        arm("nba_preseason_shadow", lambda: nba_s1(), lambda: last_ts_in_files(cell_files(pre, "NBA", "NBA_"), until=now)),
        arm("nba_shadow", lambda: nba_s2(), lambda: last_ts_in_files(cell_files(led, "NBA", "NBA_"), until=now)),
        arm("nba_player_points_shadow", lambda: nba_s2(),
            lambda: last_ts_in_files(sorted(led.glob("NBA_NBA_PLAYER_POINTS_*.jsonl")), until=now)),
        arm("nba_player_points_minutes_shadow", lambda: nba_s2(),
            lambda: last_ts_in_files(sorted((repo / "exp_output" / "PREGAME_SHADOW_EXP040").glob("NBAMIN_*.jsonl")), until=now)),
        arm("t1_mlb", mlb_starts_fn, lambda: _t1_last(logs, now)),
        arm("t4_mlb", mlb_starts_fn, lambda: last_ts_in_files([logs / "t4_mlb_cycle_log.jsonl"], nbytes=262144, until=now)),
        *[arm(k, when_installed(d, lambda: nba_eng_s()) if k.endswith("_c1") else (lambda: nba_eng_s()),
              (lambda d=d: last_ts_in_files(dir_files(d, "NBAENG_*.jsonl"), until=now)))
          for k, d in props.items()],
        arm("ride_board", lambda: all_s(),
            lambda: last_ts_in_files(sorted((logs / "ride_board").glob("decisions*.jsonl")), until=now)),
        arm("arm_orders", lambda: all_s(),
            lambda: last_ts_in_files([logs / "arm_orders" / "orders.jsonl"], until=now)),
        arm("nba_combo_shadow", when_installed(combo, lambda: nba_eng_s()),
            lambda: last_ts_in_files(dir_files(combo, "*.jsonl"), until=now)),
        arm("combo_rfq_demo", when_installed(repo / "exp_output" / "COMBO_RFQ_DEMO", lambda: nba_eng_s()),
            lambda: last_ts_in_files(dir_files(repo / "exp_output" / "COMBO_RFQ_DEMO", "*.jsonl"), until=now)),
        # W147.5 / GG-2050: pass_log.jsonl is written on every pass (idle included), so it must not satisfy the probe.
        arm("nhl_inplay_shadow", when_installed(inplay, lambda: nhl_s()),
            lambda: last_ts_in_files([f for f in dir_files(inplay, "*.jsonl") if f.name != "pass_log.jsonl"], until=now)),
        arm("nhl_inplay_t5_shadow", when_installed(inplay, lambda: nhl_s()),
            lambda: last_ts_in_files(dir_files(inplay, "*_T5.jsonl"), until=now)),
        arm("nfl_inplay_shadow", when_installed(nfl_inplay, lambda: nfl_s()),
            lambda: last_ts_in_files([f for f in dir_files(nfl_inplay, "*.jsonl") if f.name not in NFL_INPLAY_NOT_PRICES], until=now)),
    ]


# ── W130.5: writer coverage. EVERY live RUNTIME_REGISTRY component is classified here; tests/test_silent_arms_coverage.py fails
# when a live component matches no token (a new writer must be classified) or a token names a probe that does not exist.
# A token is matched as a substring of the component's key + its `writes` paths. ("probe", keys) = the silent-arms probes that watch what it
# writes. ("exempt", reason) = it writes no forecast or order rows. Approximations are stated in the reason, not hidden.
WRITER_COVERAGE: dict = {
    # forecast / order row writers -> probes
    "run_mlb_pregame_shadow.py": ("probe", ("mlb_shadow",)),
    "run_pregame_shadow.py": ("probe", ("nfl_shadow", "nfl_v3_challenger")),
    "run_nfl_qb_challenger_shadow.py": ("probe", ("nfl_qb_challenger",)),
    "passyds_prekickoff_snapshot.py": ("probe", ("nfl_passyds_snap",)),
    "run_nhl_shadow_staked.py": ("probe", ("nhl_shadow",)),
    "run_nba_pregame_shadow.py": ("probe", ("nba_shadow", "nba_preseason_shadow")),
    "run_nba_player_points_shadow.py": ("probe", ("nba_player_points_shadow", "nba_player_points_minutes_shadow")),
    "NBA_ENGINE_LIVE/rows.jsonl": ("probe", ("nba_engine_v1", "nba_engine_v2")),
    "NBA_ENGINE_LIVE_V3/rows.jsonl": ("probe", ("nba_engine_v3",)),
    "NBA_ENGINE_LIVE/attempts.jsonl": ("probe", ("nba_engine_v1", "nba_engine_v2", "nba_engine_v3")),
    "run_nba_engine_props_shadow.py": ("probe", ("nba_props_exp047", "nba_props_exp047_c1", "nba_props_exp047_c2", "nba_props_exp047_s", "nba_props_exp047_pam5")),
    "run_ride_board.py": ("probe", ("ride_board", "arm_orders")),
    "nba_combo_shadow.py": ("probe", ("nba_combo_shadow",)),
    "combo_rfq_demo.py": ("probe", ("combo_rfq_demo",)),
    "nhl_inplay_shadow.py": ("probe", ("nhl_inplay_shadow", "nhl_inplay_t5_shadow")),
    "run_nfl_inplay_shadow.py": ("probe", ("nfl_inplay_shadow",)),
    "run_t4_live.py": ("probe", ("t4_mlb",)),
    "t4-mlb.service": ("probe", ("t4_mlb",)),
    # legacy MLB paper pipeline: one probe (the T1 audit sessions) stands for the pipeline. T2/T3 passes are an approximation.
    "run_mlb_paper_trade.py": ("probe", ("t1_mlb",)),
    "run_mlb_pregame.py": ("probe", ("t1_mlb",)),
    "run_t3_mlb_pretip.py": ("probe", ("t1_mlb",)),
    "run_t2_mlb_sameday.py": ("probe", ("t1_mlb",)),
    # legacy NBA paper book: FROZEN (ADR-0035/0037, GG-630; run_paper_trade.NBA_BOOK_FROZEN): opens no positions, writes no forecast rows
    "mem_sample.py": ("exempt", "box memory sampler (W134.6, GG-2014): one /proc/meminfo line a minute, no forecast or order rows"),
    "run_paper_trade.py": ("exempt", "legacy NBA paper book frozen (NBA_BOOK_FROZEN, GG-630): no rows"),
    "run_pregame.py": ("exempt", "legacy NBA pre-game run, same frozen book (GG-630): no rows"),
    "run_t3_pretip.py": ("exempt", "legacy NBA T3 pass on the frozen book; writes t3_skips / reports, no forecast or order rows"),
    # everything below writes no forecast or order rows
    "deploy/check_model_freshness.py": ("exempt", "health check"),
    "deploy/healthcheck.sh": ("exempt", "health check"),
    "vps_deploy.sh": ("exempt", "deploy"),
    "demo_cancel_sweeper.py": ("exempt", "cancels stale demo orders; writes none"),
    "demo_fill_forward_report.py": ("exempt", "report over existing orders"),
    "demo_fill_markout_collector.py": ("exempt", "markouts of existing fills"),
    "archive_market_prices.py": ("exempt", "price archive, not a forecast"),
    "archive_dense_capture.py": ("exempt", "price archive, not a forecast"),
    "build_picks_sheet.py": ("exempt", "report"),
    "build_t4_resolved_ledger.py": ("exempt", "settles existing T4 rows"),
    "calibration_engine.py": ("exempt", "calibration read"),
    "nba_backfill.py": ("exempt", "history backfill"),
    "nba_cell_autoflip.py": ("exempt", "cell status toggle"),
    "nba_lineup_window_capture.py": ("exempt", "input capture"),
    "nba_player_box_backfill.py": ("exempt", "history backfill"),
    "nfl_injury_snapshot.py": ("exempt", "input capture"),
    "run_nba_late_reprice.py": ("exempt", "re-prices saved NBA games on news; its rows are the board engines' ledger, its silence is the 26h log staleness in RUNTIME_REGISTRY"),
    "run_nhl_late_reprice.py": ("exempt", "re-prices saved NHL games when the goalie is named; its rows are the board engines' ledger, its silence is the 26h log staleness in RUNTIME_REGISTRY"),
    "nhl_backfill.py": ("exempt", "history backfill"),
    "nhl_shadow_settle.py": ("exempt", "settles existing rows"),
    "run_mlb_calib_monitor.py": ("exempt", "monitor"),
    "run_nba_player_points_shadow_settle.py": ("exempt", "settles existing rows"),
    "run_nba_pregame_shadow_settle.py": ("exempt", "settles existing rows"),
    "run_pregame_shadow_settle.py": ("exempt", "settles existing rows"),
    "run_props_arm_orders.py": ("exempt", "places demo orders from existing rows; own skip counts and staleness alarm (W143.5)"),
    "run_disk_retention.py": ("exempt", "plumbing: compresses old files; staleness alarm on logs/disk_retention.log (W143.5)"),
    "run_t140_check.py": ("exempt", "check"),
    "run_band_monitor.py": ("exempt", "band monitor read"),
    "source_capture_nfl.py": ("exempt", "input capture"),
    "thin_market_depth_capture.py": ("exempt", "input capture"),
    "run_resolve.py": ("exempt", "settles existing rows"),
    "run_resolve_mlb.py": ("exempt", "settles existing rows"),
    "run_schedule_validator_mlb.py": ("exempt", "validator"),
    "run_evidence_weekly.py": ("exempt", "weekly read"),
    # SW-12 12-23: twice a day, so a 12h window would read SILENT on a healthy job. The SURFACE BUDGET goes RED on a log older than 26h, and
    # board_engines_read prints rows and failures per sport. A per-sport probe (NFL writing nothing while NBA writes) follows its first box rows.
    "run_board_engines.py": ("exempt", "board draws + challenger rows at 07:05Z and 14:30Z (no orders); log staleness 26h, rows per sport via board_engines_read"),
    "mlb_board_daily.py": ("exempt", "board pricing to exp_output/MLB_BOARD (no orders); paused today"),
    "team_game_2027.parquet": ("exempt", "NBA event store refresh"),
    "pmbot-web-dashboard.service": ("exempt", "dashboard"),
    "workflow|": ("exempt", "CI / relay workflow"),
    "scripts/results_back.py": ("exempt", "writes lessons from settled rows, not an arm; watched by its own ALARM line and max_age_h 36 on logs/results_back.log"),
    "scripts/resting_forward.py": ("exempt", "scores declared resting orders the morning after (EXP-NBAREST-001), not an arm; watched by max_age_h 26 on logs/resting_forward.log"),
    "cmd:": ("exempt", "ad hoc command line; its writes paths are the classification"),
}


def classify_component(key: str, writes) -> list:
    """Every WRITER_COVERAGE token found in the component's key + writes paths ([] = unclassified)."""
    hay = key + " " + " ".join(writes or [])
    return [t for t in WRITER_COVERAGE if t in hay]


# GG-621 / W71.2: static inputs an arm silently starves without. A missing file writes no error anywhere - the arm
# just logs nothing - so the file's existence and size are checked here, independent of any game being in window.
DATA_PREREQS = (
    ("nba_player_box_2026", "data/raw/nba/players_2026.json", "games", 1000,
     "EXP-039/EXP-040 early-season rows (restore: scripts/nba_player_box_backfill.py --seasons 2026)"),
)


def data_prereqs(repo: Path) -> list[dict]:
    out = []
    for key, rel, field, min_rows, why in DATA_PREREQS:
        p = Path(repo) / rel
        rows, status = 0, "missing"
        if p.exists():
            try:
                d = json.loads(p.read_text())
                rows = len(d.get(field, {})) if isinstance(d, dict) else 0
                status = "ok" if rows > min_rows else "thin"
            except (OSError, ValueError):
                status = "unreadable"
        text = (f"{key}: {rel} {status} ({rows} {field}, need >{min_rows}) - {why}"
                if status != "ok" else f"{key}: {rel} ok ({rows} {field})")
        out.append({"key": key, "path": rel, "status": status, "rows": rows, "min_rows": min_rows, "text": text})
    return out


def compute(repo: Path, logs: Optional[Path] = None, now: Optional[datetime] = None) -> dict:
    now = _aware(now or datetime.now(timezone.utc))
    res = silent_arms(load_inputs(repo, logs, now), now)
    res["data_prereqs"] = data_prereqs(repo)
    return res


def compute_isolated(repo: Path, logs: Optional[Path] = None, timeout: int = 40) -> dict:
    """compute() in the repo's own venv python. The dashboard service runs on system python3 (no pandas), and
    the MLB/NFL schedule caches are parquet -- run in-process there, every arm reads 'cannot check'. Stdlib only."""
    import json
    import os
    import subprocess
    import sys
    repo = Path(repo)
    py = repo / "venv" / "bin" / "python"
    cmd = [str(py) if py.exists() else sys.executable, "-m", "prediction_market_bot.pregame_shadow.silent_arms", "--json"]
    if logs:
        cmd += ["--logs", str(logs)]
    r = subprocess.run(cmd, cwd=str(repo), env={**os.environ, "PYTHONPATH": str(repo / "src")},
                       capture_output=True, text=True, timeout=timeout)
    return json.loads(r.stdout[r.stdout.index("{"):])


if __name__ == "__main__":   # `python -m prediction_market_bot.pregame_shadow.silent_arms [YYYY-MM-DDTHH:MMZ] [--json] [--logs DIR]`
    import sys
    args = sys.argv[1:]
    as_json = "--json" in args
    logs = Path(args[args.index("--logs") + 1]) if "--logs" in args else None
    pos = [a for i, a in enumerate(args) if not a.startswith("--") and (i == 0 or args[i - 1] != "--logs")]
    root = Path(__file__).resolve().parents[3]
    at = _parse(pos[0].replace("Z", "+00:00")) if pos else None
    res = compute(root, logs=logs, now=at)
    if as_json:
        import json
        print(json.dumps(res, default=str))
    else:
        for a in res["arms"]:
            print(f"[{a['status'].upper():7}] {a['text']}")
        for d in res.get("data_prereqs", []):
            print(f"[{('OK' if d['status'] == 'ok' else 'MISSING' if d['status'] == 'missing' else 'THIN'):7}] {d['text']}")
