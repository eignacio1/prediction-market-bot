"""W161.3: what each sport's producer reads on the box. One class per sport, each method returns the inputs ``producers.py`` hands to the engine.

NOT VERIFIED ON THE BOX AT WRITE TIME (the box run needs this PR merged, then the ``board_draws_*_dry`` tasks): these classes call the loaders the
live runners already use (``nba_engine.live`` / ``live_v3``, ``nfl_engine.matchup_book_v3``, ``pregame_shadow.nfl_v3_challenger``) and read the same
files, but their first run is the measurement. A loader that cannot find its input raises ``ProducerSkip(<reason>)``: that is a counted skip in the
run summary, never a guess. Inputs are point in time: ``as_of`` cuts every history read; every stamp is ``source @ <time the input was observed
through>`` and a stamp after ``as_of`` is refused by ``producers.assert_stamps_not_after``.

NBA   v4 means from the frozen v3 + v4 artifacts and the team-game store (``live.team_rating`` as of ``as_of``); PAM shift off (no frozen PAM artifact
      exists: ``MeansModel.pam`` None, stamped ``no_pam_artifact``, the board falls back to v4 for every game, which is what W151.5 shipped);
      rotation + player means from the props C2 forecaster over ``box.json`` / ``tips.json``.
NFL   weather + matchup book + library from ``v3_providers()`` and ``NFLV3Challenger``; the main spread and total are read from the PRICE_ARCHIVE
      at ``as_of`` (the latest row of each ladder rung at or before it, not older than ``MAX_QUOTE_AGE_S``), never from a later book.
NHL   W163.5 (GG-2090): the frozen fit (models/nhl_engine_board_v1.json, fit once on seasons before 2026-27, sha-checked) + the upcoming-game
      feature row built on the box from the two kept store seasons (``nhl_engine.frozen.UpcomingRows``: a zero placeholder team-game row at the
      tip through ``inputs.game_features``) + the Muse goalie snapshot rows at or before ``as_of``.
"""
from __future__ import annotations

import json
import os
from dataclasses import asdict, replace
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional

from prediction_market_bot.atomic_io import atomic_write_text
from prediction_market_bot.board_draws.producers import Game, ProducerSkip, utc

ROOT = Path(__file__).resolve().parents[3]
MAX_QUOTE_AGE_S = 2700            # the archive samples about every 20 min; the NBA live runner uses 45 min too (nba_engine.live.MAX_QUOTE_AGE)
# W165.3 (GG-2161): the NFL archiver only runs in game windows (deploy/cron.conf: Sun / Wed / Sat 17-23Z, Mon / Tue / Thu / Fri 0-3Z), so a
# Saturday game seen at 04Z Saturday has its newest rung ~25 h old and the 45-minute bound finds none. ``--next-slate`` (a measuring dry run) accepts
# the newest rung up to this age, and the age is stamped ("ladder_age_s"); the live pre-slate producer keeps MAX_QUOTE_AGE_S.
MAX_QUOTE_AGE_NEXT_SLATE_S = 36 * 3600
FROZEN_THROUGH = datetime(2026, 4, 13, tzinfo=timezone.utc)   # the frozen v3 / v4 artifacts were fitted through this date (engine_v4_pam docstring)
# W169.4: W168.4's share-based redistribution of a listed-inactive player's usage, as a versioned draws input. Default OFF = the draws are unchanged
# and carry no new stamp. A snapshot counts only when written before ``as_of``; with none, the draws are the base draws and the stamp says so.
AVAILABILITY_FLAG = "PM_NFL_AVAILABILITY"
NFL_SNAPSHOTS = ROOT / "qualitative_data" / "archive_vendor" / "snapshots" / "live" / "nfl"
MON = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()


def suffix_date(event: str) -> str:
    """'26DEC19LALDEN' -> '2026-12-19' (the ticker's date, as the schedule feeds label it)."""
    return f"20{event[:2]}-{MON.index(event[2:5]) + 1:02d}-{event[5:7]}"


def tonight_news(rec: dict, snaps, now: datetime) -> dict:
    """``who_plays.news``, and when it reads no lineup, the same read with Muse's full team names turned into codes first (GG-2176, the
    W177.5 workaround: the shared reader looks the team up as an abbreviation and drops every row). Codes pass through, so a fix there changes nothing."""
    from prediction_market_bot.nba_engine import who_plays as WP
    tonight = WP.news(rec, snaps, now)
    if tonight.get("lineup_at") is not None:
        return tonight
    from prediction_market_bot.archive_intake import snapshots as S
    from prediction_market_bot.archive_intake.nba_refs import TEAM_CODE
    from prediction_market_bot.nba_engine import availability as AV
    d = S.vendored_dir("nba", kind="lineups")
    f = None if d is None else d / f"lineups-{rec['date']}.jsonl"
    if f is None or not f.is_file():
        return tonight
    with open(f) as fh:  # ledger-read-ok: one date's lineup rows
        rows = [json.loads(x) for x in fh if x.strip()]
    rows = [{**r, "team": TEAM_CODE[r["team"]]} if r.get("team") in TEAM_CODE else r for r in rows]
    snap = AV.game_snapshot(AV.games_from_player_rows(rows, rec["date"]), rec["away"], rec["home"], rec["date"], now)
    if snap is None:
        return tonight
    return {**tonight, "lineup": {s: AV.statuses(snap, s, now) or None for s in ("home", "away")},
            "lineup_at": datetime.fromisoformat(str(snap["snapshot_at_utc"]).replace("Z", "+00:00"))}


def _low_mem() -> bool:
    return os.environ.get("PM_BOARD_LOW_MEM") == "on"


def slim_box(text: str) -> dict:
    """W187.1: box.json keeping only what the board's readers touch (parse_box, parse_attempts, season_rows, usage, box_free_throws):
    per event date, hdr and box.players[team.abbreviation, statistics[0].keys / athletes[name, position, stats, didNotPlay, starter]].
    Everything else is dropped as the file is read, and repeated strings are held once."""
    one: dict = {}

    def keep(d: dict) -> dict:
        if "athlete" in d and isinstance(d["athlete"], dict):
            a, pos = d["athlete"], d["athlete"].get("position")
            who = {"displayName": one.setdefault(a.get("displayName"), a.get("displayName"))} if "displayName" in a else {}
            if pos:
                who["position"] = {"abbreviation": one.setdefault(pos.get("abbreviation"), pos.get("abbreviation"))}
            out = {k: d[k] for k in ("didNotPlay", "starter") if k in d}
            out["athlete"] = who
            if "stats" in d:
                out["stats"] = [one.setdefault(v, v) for v in d["stats"] or []]
            return out
        st = d.get("statistics")
        if "team" in d and st and "athletes" in st[0]:
            return {"team": {"abbreviation": d["team"]["abbreviation"]}, "statistics": [{"keys": st[0]["keys"], "athletes": st[0]["athletes"]}]}
        if "players" in d and "teams" in d:
            return {"players": d["players"]}
        return d

    return json.loads(text, object_hook=keep)


class NbaBoxSource:
    """``raw`` = the NBA event store root (schedule / team_box), ``props_raw`` = the dir holding box.json / tips.json (the props runner's)."""

    def __init__(self, raw: str, props_raw: str, current_dir: Optional[str] = None) -> None:
        self.raw, self.props_raw, self.current_dir = Path(raw), Path(props_raw), current_dir
        self._ctx: Optional[dict] = None
        self.late: dict = {}          # W177.1: game_key -> the inputs record ``save_late`` writes

    def _load(self) -> dict:
        if self._ctx is None:
            import pandas as pd
            from prediction_market_bot.c1_signal_ingestion import nba_current_season as C
            from prediction_market_bot.nba_engine import engine_v4 as V4, live as L, live_v3 as L3
            art = L3.load_frozen(L3.FROZEN)
            art4 = V4.load_frozen(L3.V4_FROZEN, art)
            p, centers = V4.build_model(art, art4)
            cur_dir = Path(self.current_dir) if self.current_dir else C.DEFAULT_OUT
            cur = pd.read_parquet(cur_dir / f"team_game_{C.SEASON}.parquet")  # ledger-read-ok: the current-season team-game table (~1.2k rows), the same file live_v3 loads whole
            since = L.SEASON - 1 if _low_mem() else None     # W187.1: ratings and profiles read this season and last, nothing older
            tg = pd.concat([L.load_history(str(self.raw), since), cur[cur["season_type"] == "regular-season"]], ignore_index=True)
            tg = V4.game_stats(tg)
            self._ctx = dict(p=p, centers=centers, tg=tg, lg=V4.league_ref(tg, L.SEASON), ids=L.abbr_id_map(str(self.raw)), art=art, art4=art4,
                             stamp_through=cur_dir / f"team_game_{C.SEASON}.parquet")
        return self._ctx

    def tip_for(self, game: Game) -> Optional[datetime]:
        from run_nba_engine_props_shadow import load_tips
        t = load_tips(self.props_raw / "tips.json").get((suffix_date(game.event), frozenset((game.away, game.home))))
        return utc(t) if t else None

    def nba(self, game: Game, as_of: datetime):
        import pandas as pd
        from prediction_market_bot.nba_engine import board_draws_nba as B, engine_v4 as V4, joint as J, live as L
        from prediction_market_bot.c1_signal_ingestion.nba_point_in_time import COMPLETION_BUFFER
        c = self._load()
        hid, aid = c["ids"].get(game.home), c["ids"].get(game.away)
        if hid is None or aid is None:
            raise ProducerSkip("team_not_in_store", f"{game.away}@{game.home}")
        cut = pd.Timestamp(as_of)
        h, a = L.team_rating(c["tg"], hid, L.SEASON, cut), L.team_rating(c["tg"], aid, L.SEASON, cut)
        gm = L.game_means(h, a)
        x = V4.matchup_x(V4.profile_asof(c["tg"], hid, L.SEASON, cut), V4.profile_asof(c["tg"], aid, L.SEASON, cut), c["lg"])
        row = {**gm, **x}
        fc = self._forecaster(as_of)
        date = suffix_date(game.event)
        parsed = {"game_date": date, "home": game.home, "away": game.away}
        from prediction_market_bot.nba_engine import who_plays as WP
        if WP.enabled():
            built = self._who_plays(game, as_of, date, fc, c, row)
            if built is not None:
                return built
        rosters, names = {}, {}
        for side, team in (("home", game.home), ("away", game.away)):
            ros, mu = fc.team_means(team, date, parsed, as_of)
            if not ros:
                raise ProducerSkip("no_roster", team)
            rosters[side] = J.JointRoster(tuple(n for _, n, _ in ros), [m for m, _, _ in ros], {s: list(mu[s]) for s in J.STATS}, 0.0)
            names[side] = tuple(n for _, n, _ in ros)
        tries = self._tries(game, date, as_of, fc, {s: (names[s], rosters[s].mpg, rosters[s].mu) for s in ("home", "away")})
        if tries is not None:
            for s, (mpg, mu) in tries[0].items():
                rosters[s] = J.JointRoster(names[s], mpg, mu, 0.0)
        avail = self._availability(game, as_of, date, fc, rosters)
        held = {}
        rule = WP.load_minutes_rule() if WP.team_minutes_on() else {}
        if rule.get("blind"):                         # W189.4: once; this path never names who is out, so only if the table says so
            for s, r in list(rosters.items()):
                share = WP.play_share(fc.pl, getattr(game, s), date, r.players)
                mpg, mu, unlisted = WP.hold_240(r.mpg, r.mu, rule, share)
                rosters[s] = J.JointRoster(r.players, mpg, mu, r.team_mean_pts, r.usage, r.p_play)
                out = [m for m, k in zip(mpg, share) if rule.get("idle_out") and k == 0]
                held[s] = [round(sum(mpg) - sum(out), 1), round(unlisted, 1), len(out)]
        done = c["tg"][c["tg"]["tip_latest"] + COMPLETION_BUFFER <= cut]
        through = utc(pd.Timestamp(done["tip_latest"].max()).to_pydatetime()) if len(done) else as_of    # the last game folded into the ratings
        box_ts = datetime.fromtimestamp((self.props_raw / "box.json").stat().st_mtime, timezone.utc)
        stamps = {"team_game_store": (f"{c['stamp_through'].name} + history", min(through, as_of)),
                  "v3_v4_frozen": (f"v3 {c['art']['sha256'][:12]} / v4 {c['art4']['sha256'][:12]}", FROZEN_THROUGH),
                  "rosters": ("props C2 forecaster over box.json", min(box_ts, as_of))}
        if avail:
            stamps["availability"] = avail
        if tries is not None:
            stamps["nba_tries"] = (tries[1], as_of)
        if held:
            stamps["team_minutes"] = (json.dumps(held, sort_keys=True, separators=(",", ":")), as_of)
        from prediction_market_bot.nba_engine import season_shifts as SS
        if SS.enabled():
            stamps["season_shifts"] = ("not applied: who-plays did not build this game", as_of)
        inp = B.GameInputs(game.game_key, game.tip_utc or self.tip_for(game), as_of, B.MeansInput(row, {}, "no_pam_artifact"), rosters["home"], rosters["away"],
                           names["home"], names["away"], stamps)
        model = B.MeansModel(c["p"], c["centers"], None)
        from prediction_market_bot.nba_engine import player_form as PF
        if PF.enabled() or J.trim_centred():          # W186.3 / W187.1: the game's draw uses the minutes the prop is priced on
            model = replace(model, joint=replace(model.joint, blow_center=True))
        if J.three_floor_on():                        # W187.1
            model = replace(model, joint=replace(model.joint, three_floor=True))
        if J.solve_points_on():                       # W188.4
            model = replace(model, joint=replace(model.joint, solve_points=True))
        self._record_morning(game, date, as_of, inp, model, who_plays=False)
        return inp, model

    def _tries(self, game: Game, date: str, as_of: datetime, fc, sides: dict) -> Optional[tuple]:
        """W184.4, PM_NBA_TRIES (default OFF: None, nothing read). On: ``({side: (mpg, mu)}, stamp)`` for ``sides`` =
        {side: (names, mpg, mu)}. Each mean is moved by the ratio of the player price's (``base_means``: its rate, its minutes and
        the shot-volume terms) to this roster's, both with nobody ruled out, so a redistribution already made is kept. A player
        neither knows stays as he was. Anything failing leaves every mean and the stamp says why."""
        from prediction_market_bot.nba_engine import joint as J, shot_volume as SHOTS
        if not SHOTS.enabled():
            return None
        try:
            from prediction_market_bot.c1_signal_ingestion.nba_injury_reports import norm_name
            from prediction_market_bot.pregame_shadow import nba_engine_props_v2_forecaster as V2
            if not hasattr(self, "_v2"):
                self._v2 = V2.NBAEnginePropsV2(self._load_box(), {}, lambda *_a: (None, {}))
                if _low_mem():
                    self._v2.pl = fc.pl                      # W187.1: the same parse of the same file, held once
            parsed = {"game_date": date, "home": game.home, "away": game.away}
            look, fc.out_lookup = fc.out_lookup, lambda *_a: ()
            try:
                old = {s: fc.team_means(getattr(game, s), date, parsed, as_of) for s in sides}
            finally:
                fc.out_lookup = look
            out, moved, total = {}, 0, 0
            for side, (names, mpg, mu) in sides.items():
                team, other = (game.home, game.away) if side == "home" else (game.away, game.home)
                ros, base = old[side]
                new = self._v2.base_means(team, other, date, list(names))
                at = {n: i for i, (_m, n, _r) in enumerate(ros)}
                mins, means = [float(x) for x in mpg], {k: [float(x) for x in v] for k, v in mu.items()}
                for j, name in enumerate(names):
                    got, i = new.get(norm_name(name)), at.get(name)
                    total += 1
                    if got is None or i is None:
                        continue
                    moved += 1
                    if ros[i][0] > 0:
                        mins[j] = min(mins[j] * got[0] / float(ros[i][0]), J.JointParams.max_min)
                    for k in J.STATS:
                        if base[k][i] > 0:
                            means[k][j] *= got[1][k] / float(base[k][i])
                out[side] = (mins, means)
            return out, f"{SHOTS.VERSION} {moved} of {total} players, sha {self._v2.sha[:12]}"
        except Exception as e:  # noqa: BLE001 - a second set of player means may not stop the board
            return {}, f"not applied, means unchanged ({type(e).__name__}: {e})"

    def _season_shift(self, game: Game, date: str, as_of: datetime, fc) -> dict:
        """W178.4: the weighted season pieces for one game, from the inputs the W178 Dependencies fix."""
        from prediction_market_bot.nba_engine import season_shifts as SS
        from prediction_market_bot.pregame_shadow import nba_engine_props_c2_forecaster as C2
        from prediction_market_bot.pregame_shadow import nba_engine_props_forecaster as F
        if not hasattr(self, "_season"):
            games = self._forecaster(as_of).games if _low_mem() else F.parse_box(self._box)[0]
            finals = {}
            for g in games.values():
                h, a = g["pts"][g["home"]], g["pts"][g["away"]]
                finals[(g["date"], g["away"], g["home"])] = (h - a, h + a)
            try:
                prev = json.loads((ROOT / "data" / "reference" / "nba_prev_season_2025_26.json").read_text())  # ledger-read-ok: committed reference file
            except (OSError, ValueError):
                prev = None
            self._season = dict(games=games, attempts=C2.parse_attempts(self._box), prev_season=prev, finals=finals)
        s = self._season
        inputs = dict(games=s["games"], player_rows=fc.pl, attempts=s["attempts"], prev_season=s["prev_season"],
                      residuals=SS.residuals(date, s["finals"], morning=self.props_raw / SS.MORNING_NAME),
                      official=self._tonight["official"], lineup=self._tonight["lineup"])
        return SS.apply(game.home, game.away, date, as_of, inputs)

    def _record_morning(self, game: Game, date: str, as_of: datetime, inp, model, who_plays: bool) -> None:
        """W178.4: the engine's means before any season piece, one line, for this season's residuals. Only with who-plays on (the season
        switch needs it), so a switch-off board writes nothing. Never stops a build."""
        from prediction_market_bot.nba_engine import board_draws_nba as B, season_shifts as SS, who_plays as WP
        if not WP.enabled():
            return
        try:
            row = {k: v for k, v in inp.means.row.items() if k not in ("season_margin", "season_total")}
            m, t = B.team_means(model, B.MeansInput(row, inp.means.x_pam, inp.means.pam_missing))[:2]
            SS.record_morning(dict(game_id=game.game_key, date=date, home=game.home, away=game.away, eng_margin=round(float(m), 3),
                                   eng_total=round(float(t), 3), who_plays=who_plays, as_of=as_of.isoformat()),
                              self.props_raw / SS.MORNING_NAME)
        except Exception as e:  # noqa: BLE001 - a side record, not the board
            print(f"NBA_RESIDUAL_NOT_RECORDED {game.game_key} {type(e).__name__}: {e}")

    def _who_plays(self, game: Game, as_of: datetime, date: str, fc, c: dict, row: dict):
        """W177.1, PM_NBA_WHO_PLAYS. (GameInputs, MeansModel) with tonight's absences in both the team means and the player layer, or
        None (stale box, no rotation, no report): the caller then builds exactly the switch-off draws. Either way the game's inputs are
        kept in ``self.late[game_key]`` for the late pass, which ``save_late`` writes beside the draws."""
        from run_nba_engine_props_shadow import SEASON_START
        from prediction_market_bot.c1_signal_ingestion.nba_ingest import kalshi_code
        from prediction_market_bot.c1_signal_ingestion.nba_injury_reports import InjurySnapshots, norm_name
        from prediction_market_bot.c1_signal_ingestion.nba_point_in_time import COMPLETION_BUFFER
        from prediction_market_bot.nba_engine import joint as J, who_plays as WP
        import pandas as pd
        prior, table = WP.load_prior(), WP.load_share_table()
        self._load_box()
        parsed = {"game_date": date, "home": game.home, "away": game.away}
        tip = game.tip_utc or self.tip_for(game)
        if tip is None:                                              # no tip time, no report slot to read: the switch-off draws
            return None
        look, fc.out_lookup = fc.out_lookup, lambda *_a: ()          # the NO-ABSENCE means: absences are applied once, in compose
        try:
            means = {s: fc.team_means(getattr(game, s), date, parsed, as_of) for s in ("home", "away")}
        finally:
            fc.out_lookup = look
        rec = dict(game_key=game.game_key, away=game.away, home=game.home, date=date, tip=tip.isoformat(), row=dict(row),
                   params=asdict(c["p"]), centers=dict(c["centers"].mean), base={}, weights={}, through={}, why={}, redistribute={}, star={})
        for side, team in (("home", game.home), ("away", game.away)):
            ros, mu = means[side]
            if not ros:
                raise ProducerSkip("no_roster", team)
            gone = WP.moved_on(fc.pl, team, date)                    # the forecaster's roster keeps a traded player on the old team
            keep = [i for i, (_m, n, _r) in enumerate(ros) if norm_name(n) not in gone]
            names = [ros[i][1] for i in keep]
            rec["base"][side] = {"players": names, "mpg": [float(ros[i][0]) for i in keep], "mu": {s: [float(mu[s][i]) for i in keep] for s in J.STATS}}
            if WP.team_minutes_on():                                 # W189.4: games of the team's last few he played
                rec["base"][side]["share"] = WP.play_share(fc.pl, team, date, names)
            got, rec["why"][side] = WP.side_rotation(team, date, fc.pl, prior, SEASON_START)
            rec["weights"][side], rec["through"][side] = got if got else (None, None)
            rec["redistribute"][side] = sorted(WP.recently_played(fc.pl, team, date))
            rec["star"][side] = sorted(WP.stars(names, WP.usage(self._box, team, date, kalshi_code), table))
        if None in rec["weights"].values():
            return None
        done = c["tg"][c["tg"]["tip_latest"] + COMPLETION_BUFFER <= pd.Timestamp(as_of)]
        through = utc(done["tip_latest"].max().to_pydatetime()) if len(done) else as_of
        box_ts = datetime.fromtimestamp((self.props_raw / "box.json").stat().st_mtime, timezone.utc)
        rec["stamps"] = {"team_game_store": [f"{c['stamp_through'].name} + history", min(through, as_of).isoformat()],
                         "v3_v4_frozen": [f"v3 {c['art']['sha256'][:12]} / v4 {c['art4']['sha256'][:12]}", FROZEN_THROUGH.isoformat()],
                         "rosters": ["props C2 forecaster over box.json", min(box_ts, as_of).isoformat()]}
        tries = self._tries(game, date, as_of, fc, {s: (rec["base"][s]["players"], rec["base"][s]["mpg"], rec["base"][s]["mu"])
                                                    for s in ("home", "away")})
        if tries is not None:
            for s, (mpg, mu) in tries[0].items():
                rec["base"][s].update(mpg=mpg, mu=mu)
            rec["stamps"]["nba_tries"] = [tries[1], as_of.isoformat()]
        from prediction_market_bot.nba_engine import player_form as PF
        if PF.enabled() or J.trim_centred():
            rec["one_minutes"] = True                             # W186.3 / W187.1: compose centres the blowout trim, late pass included
        if J.three_floor_on():
            rec["three_floor"] = True                             # W187.1: compose keeps the three-point rate, late pass included
        if J.solve_points_on():
            rec["solve_points"] = True                            # W188.4: compose solves the points weights, late pass included
        if WP.team_minutes_on():
            rec["team_minutes"] = WP.load_minutes_rule()          # W189.4: the table travels with the game to the late pass
        from prediction_market_bot.nba_engine import season_shifts as SS
        tonight = tonight_news(rec, InjurySnapshots(ROOT / "data" / "raw" / "nba_injury"), as_of)
        tonight, blind = WP.without_report(tonight)                  # W181.1, PM_NBA_NO_REPORT_PRICE: a price before the report
        if SS.enabled():
            self._tonight = tonight                                  # W180.1: the ``credit`` piece reads the same two feeds
            try:
                got = self._season_shift(game, date, as_of, fc)
            except Exception as e:  # noqa: BLE001 - building the providers' inputs may not stop the board either
                got = {"margin": 0.0, "total": 0.0, "pieces": {}, "why": f"inputs not built, adds 0 ({type(e).__name__}: {e})"}
            rec["row"].update(season_margin=got["margin"], season_total=got["total"])
            rec["season"] = {"pieces": got["pieces"], "why": got["why"]}
            try:                                  # W179.1: the pieces' weights were fitted against this engine, not the frozen one
                rec["params"], rec["centers"], sha = SS.load_coeffs()
                rec["stamps"]["v3_v4_frozen"] = [f"season coefficients {sha[:12]}", FROZEN_THROUGH.isoformat()]
            except Exception as e:  # noqa: BLE001 - said, and the frozen coefficients stay
                rec["season"]["why"] += f"; season coefficients not loaded, frozen used ({type(e).__name__})"
            rec["stamps"]["season_shifts"] = [f"margin {got['margin']:+.2f} total {got['total']:+.2f}; {got['why']}", as_of.isoformat()]
        inp, model, meta = WP.compose(rec, prior, tonight, as_of, table)
        from prediction_market_bot.nba_engine import total_v2 as TV
        if TV.enabled() and inp is not None:                          # W182.7, PM_NBA_TOTAL_V2: the total from its own model
            self._total_v2(game, date, as_of, fc, c, rec, tonight, prior, inp, model)
            inp, model, meta = WP.compose(rec, prior, tonight, as_of, table)
        rec["p"] = None if blind else meta.get("p")                    # None: no report yet, so any report re-prices the game
        if blind and inp is not None:                                   # the row says so; the late pass rebuilds stamps without it
            inp.stamps["report_state"] = (WP.NO_REPORT, as_of)
        self.late[game.game_key] = rec
        if inp is None:
            return None
        self._record_morning(game, date, as_of, inp, model, who_plays=True)
        return inp, model

    def _total_v2(self, game: Game, date: str, as_of: datetime, fc, c: dict, rec: dict, tonight: dict, prior: dict, inp, model) -> None:
        """W182.7: move ``rec``'s total part of the way to ``total_v2``'s; the margin is not touched. Anything missing leaves the total
        as it was and the stamp says why. The late pass prices from the saved row, so it keeps the morning's correction."""
        import pandas as pd
        from prediction_market_bot.c1_signal_ingestion.nba_ingest import kalshi_code
        from prediction_market_bot.nba_engine import board_draws_nba as B, total_v2 as TV
        try:
            today = float(B.team_means(model, inp.means)[1])
            frame = pd.read_parquet(c["stamp_through"])  # ledger-read-ok: the current-season team-game table (~2.5k rows at season end)
            delta, got = TV.correction(TV.load_reference(), frame, c["ids"], self._box, kalshi_code, fc.pl, tonight, prior["rates"],
                                       date, game.home, game.away, today)
            if not abs(delta) < float("inf"):
                raise ValueError("correction is not a number")
            rec["row"]["season_total"] = rec["row"].get("season_total", 0.0) + delta
            if all(got.get("usual_pace") or [None]):                  # W183.1: what the players' pace follow reads
                rec["follow_pace"] = [got["pa"], *got["usual_pace"]]
            why = (f"total {delta:+.2f} from {today:.2f} toward {got['total']:.2f} (who {got['who_points']:+.2f}, level "
                   f"{got['offset']:+.2f} on {got['offset_games']} games, rows through {got['rows_through']})")
        except Exception as e:  # noqa: BLE001 - a second total may not stop the board
            why = f"not applied, total unchanged ({type(e).__name__}: {e})"
        rec["stamps"]["nba_total_v2"] = [why, as_of.isoformat()]

    def save_late(self, draws_path, draws) -> None:
        """Write the inputs file the late pass reads beside a game's draws (only games built with the switch on)."""
        rec = self.late.pop(draws.game_id, None)
        fp = Path(draws_path).with_suffix(".inputs.json")
        if rec is None:
            fp.unlink(missing_ok=True)          # never leave an older build's inputs beside newer draws
            return
        rec.update(seed=draws.seed, n=draws.n, joint_version=draws.inputs_stamp.get("joint_version", "base"))
        atomic_write_text(fp, json.dumps(rec, sort_keys=True))

    def _availability(self, game: Game, as_of: datetime, date: str, fc, rosters: dict):
        """W169.3, PM_NBA_AVAILABILITY (default off: None, rosters and stamps untouched). On: ``rosters`` is updated in place from the
        last lineup snapshot before ``as_of``, and the stamp says which snapshot, or why nothing was applied."""
        from prediction_market_bot.nba_engine import availability as AV
        from prediction_market_bot.c1_signal_ingestion.nba_injury_reports import norm_name
        if not AV.enabled():
            return None
        rows = AV.lineup_rows(date)
        if rows is None:
            return ("availability not applied: vendored lineup read is off or unverified", as_of)
        snap = AV.game_snapshot(rows, game.away, game.home, date, as_of)
        if snap is None:
            return ("availability not applied: no pre-game lineup snapshot", as_of)
        for side, team in (("home", game.home), ("away", game.away)):
            ros = rosters[side]
            out = {norm_name(x) for x in (fc.out_lookup({"game_date": date, "home": game.home, "away": game.away, "team": team}, as_of) or ())}
            last = sorted({d for (tm, _n), rs in fc.pl.items() if tm == team for d, _r in rs if d < date})[-10:]
            frac = [sum(d in last for d, _r in fc.pl.get((team, n), ())) / len(last) if last else 1.0 for n in ros.players]
            rosters[side] = AV.adjust(ros, snap, side, as_of, [n for n in ros.players if norm_name(n) in out], frac)
        return (f"muse_lineups {AV.VERSION}", utc(snap["snapshot_at_utc"]))

    def _load_box(self) -> dict:
        if not hasattr(self, "_box"):
            path = self.props_raw / "box.json"
            self._box = slim_box(path.read_text()) if _low_mem() else json.loads(path.read_text())  # ledger-read-ok: the props box store, loaded once for every reader here
        return self._box

    def _forecaster(self, now: datetime):
        if not hasattr(self, "_fc"):
            from prediction_market_bot.pregame_shadow import nba_engine_props_c2_forecaster as C2, nba_engine_props_forecaster as F
            from run_nba_engine_props_shadow import _c1_out_lookup, load_tips
            box = self._load_box() if _low_mem() else json.loads((self.props_raw / "box.json").read_text())  # ledger-read-ok: the props box store, loaded whole by run_nba_engine_props_shadow and nba_combo_shadow every run
            games, pl = F.parse_box(box)
            fc = C2.NBAEnginePropsC2(games, pl, load_tips(self.props_raw / "tips.json"), None, C2.parse_attempts(box))
            fc.out_lookup = _c1_out_lookup(fc)
            self._fc = fc
        return self._fc


def nfl_availability(roster, as_of: datetime, home: str, away: str, directory=NFL_SNAPSHOTS) -> tuple:
    """(roster, stamps). ``home`` / ``away`` are nflverse codes. A listed player leaves the roster (his props are unpriced) and his targets /
    carries move to teammates by ``player_layer.SHARE_LAMBDA``; the spread and total anchor is untouched."""
    if os.environ.get(AVAILABILITY_FLAG, "").strip().lower() not in ("1", "true", "on", "yes"):
        return roster, {}
    from prediction_market_bot.nfl_engine import player_layer as PL
    if roster is None:
        return roster, {"availability": "not_applied:no_player_rates"}
    try:
        inactives, src = PL.inactives_as_of(directory, as_of, home, away)
        if src is None:
            return roster, {"availability": "not_applied:no_snapshot_before_as_of"}
        new, rep = PL.apply_inactives(roster, inactives, PL.SHARE_VERSION)
    except (OSError, ValueError, KeyError) as e:
        return roster, {"availability": f"not_applied:{type(e).__name__}"}
    name, _, at = src.partition("@")
    return new, {"availability": f"{PL.SHARE_VERSION};teams={len(inactives)};matched={len(rep['matched'])};unmatched={len(rep['unmatched'])}",
                 "availability_inactives": f"{name} @ {at}"}


def nfl_who_plays(roster, as_of: datetime, home: str, away: str, season: int, week: int, gameday: str) -> tuple:
    """(roster, stamps). W187.2. PM_NFL_WHO_IS_OUT: receivers, backs and tight ends on the who-is-out list leave and their
    shares move to the men behind them. PM_NFL_NAMED_PASSER: the starter (a dated change, else the ratings file's) takes
    the passing lines and the benched man none (GG-2214). Both OFF unless set; nothing is read when off."""
    from prediction_market_bot.nfl_engine import game_rating as GR, player_layer as PL, who_is_out as W
    stamps: dict = {}
    if roster is None or not (W.on() or PL.named_passer_on()):
        return roster, stamps
    try:
        if W.on():
            rows, gone, said = W.load(), {}, []
            for team in (home, away):
                men, state = W.for_team(rows, season, week, team, as_of)
                if W.names_out(men):
                    gone[team] = W.names_out(men)
                said.append(f"{team} {','.join(W.names_out(men)) or 'none'}" + ("" if state == "ok" else f" [{state}]"))
            stamps["who_is_out"] = "; ".join(said) + (f" (list built {rows[0]['built_utc'][:10]})" if rows else "")
            if gone:
                roster, rep = PL.apply_inactives(roster, gone, PL.SHARE_VERSION)
                stamps["who_is_out_applied"] = f"matched={len(rep['matched'])};nothing_to_vacate={len(rep['nothing_to_vacate'])};unmatched={len(rep['unmatched'])}"
        if PL.named_passer_on():
            changes = PL.passer_changes(roster, GR.file_starters(season, week, (home, away), as_of))
            changes.update(GR.named_passers(season, week, (home, away), gameday, as_of))      # a dated change wins
            if changes:
                roster, rep = PL.name_passer(roster, changes)
                stamps["named_passer"] = "; ".join(f"{t}: {v}" for t, v in sorted(rep.items()))
    except (OSError, ValueError, KeyError) as e:
        stamps["who_plays"] = f"not_applied:{type(e).__name__}"
    return roster, stamps


class NflBoxSource:
    """``archive_dir`` = exp_output/PRICE_ARCHIVE; the providers and library are the T1 v3 challenger's own."""

    def __init__(self, archive_dir: str, tips: Optional[dict] = None, max_quote_age_s: int = MAX_QUOTE_AGE_S) -> None:
        self.archive_dir, self.tips, self._ctx, self.max_quote_age_s = Path(archive_dir), tips or {}, None, max_quote_age_s

    def tip_for(self, game: Game) -> Optional[datetime]:
        """Kickoff from the schedule feed the NFL combo runner reads (``schedule_extended.parquet``), one season at a time."""
        if not self.tips:
            import sys
            sys.path.insert(0, str(ROOT / "scripts"))
            import nfl_combo_shadow as N
            from prediction_market_bot.nfl_engine.forward_test import games_from_schedule
            sched = N.load_schedule(None)
            sched = sched.replace({"home_team": {"JAX": "JAC"}, "away_team": {"JAX": "JAC"}})     # W175.1: Kalshi says JAC; every Jacksonville game was ``no_tip``
            self.tips = {k: utc(g["ko"]) for k, g in games_from_schedule(sched, N.SEASON).items()}
        return self.tips.get(game.event)

    def ladders_at(self, game: Game, as_of: datetime) -> dict:
        """{series: [market dict]} for the game's KXNFLSPREAD / KXNFLTOTAL rungs: the latest archive row of each ticker at or before ``as_of`` and
        not older than MAX_QUOTE_AGE_S. Rows carry floor_strike and yes_bid/yes_ask dollars as the archiver wrote them."""
        from prediction_market_bot.io_jsonl import glob_files, open_jsonl
        from prediction_market_bot.pregame_shadow.nfl_schedule_index import parse_market_ticker
        out: dict = {"KXNFLSPREAD": [], "KXNFLTOTAL": []}
        best: dict = {}
        days = {(as_of - timedelta(seconds=s)).strftime("%Y-%m-%d") for s in range(0, int(self.max_quote_age_s) + 86400, 86400)} | {as_of.strftime("%Y-%m-%d")}
        for day in sorted(days):
            for f in glob_files(str(self.archive_dir / f"prices_{day}.jsonl")):
                with open_jsonl(f) as fh:
                    for line in fh:
                        if game.event not in line:                       # cheap pre-filter; the day file is ~100 MB, never held whole
                            continue
                        try:
                            r = json.loads(line)
                        except ValueError:
                            continue
                        if r.get("series_ticker") not in out or not str(r.get("ticker", "")).split("-")[1:2] == [game.event]:
                            continue
                        ts = utc(r["run_ts"])
                        if ts > as_of or (as_of - ts).total_seconds() > self.max_quote_age_s:
                            continue
                        cur = best.get(r["ticker"])
                        if cur is None or ts > cur[0]:
                            best[r["ticker"]] = (ts, r)
        newest = None
        for _tk, (ts, r) in best.items():
            # W167.4: the archiver stores ``yes_bid`` / ``yes_ask`` and no ``floor_strike`` (archive_market_prices.SNAPSHOT_FIELDS); the challenger
            # reads the API names, so map them here. The strike comes from the ticker (strike N = n - 0.5, nfl_schedule_index).
            pm = parse_market_ticker(r["ticker"])
            out[r["series_ticker"]].append({"ticker": r["ticker"], "event_ticker": r["ticker"].rsplit("-", 1)[0],
                                            "floor_strike": r.get("floor_strike", pm["strike"] if pm else None),
                                            "yes_bid_dollars": r.get("yes_bid_dollars", r.get("yes_bid")), "yes_ask_dollars": r.get("yes_ask_dollars", r.get("yes_ask"))})
            newest = ts if newest is None or ts > newest else newest
        out["_newest"] = newest
        return out

    def nfl(self, game: Game, as_of: datetime):
        from prediction_market_bot.nfl_engine import game_rating
        from prediction_market_bot.nfl_engine.matchup_book_v3 import v3_providers
        from prediction_market_bot.pregame_shadow import nfl_v3_challenger as V
        ctx = self._ctx
        if ctx is None:
            prov = v3_providers()
            if prov is None:
                raise ProducerSkip("nfl_providers_missing", "nfl filter_data snapshots")
            frame, lib_id = V.load_library_frame()
            ctx = self._ctx = (prov, frame, lib_id)
        prov, frame, lib_id = ctx
        lad = self.ladders_at(game, as_of)
        newest = lad.pop("_newest")
        if not (lad["KXNFLSPREAD"] and lad["KXNFLTOTAL"]):
            raise ProducerSkip("no_ladder", "no PRICE_ARCHIVE spread/total rungs at or before as_of")
        fc = V.NFLV3Challenger(frame, prov, lad, library_id=lib_id, n_draws=1000)
        pe = V.parse_event_ticker(f"KXNFLSPREAD-{game.event}")
        if pe is None:
            raise ProducerSkip("bad_event", game.event)
        key = pe[1:]
        gs = fc._game(key, {"event_ticker": f"KXNFLSPREAD-{game.event}", "home": key[2], "away": key[1]}, as_of)
        if isinstance(gs, str):
            raise ProducerSkip(gs)
        inp = gs.inputs
        from prediction_market_bot.nfl_engine import player_layer as PL
        try:
            layer = PL.load_frozen(ROOT / "models")
            wk = PL.load_week_stats(ROOT / "exp_output" / "NFL" / "passyds_cache", range(2018, as_of.year + 1), columns=PL.RUNTIME_COLS)
            from prediction_market_bot.nfl_engine.draws_adapter import roster_asof
            g = prov.game({"event_ticker": f"KXNFLSPREAD-{game.event}", "ts_utc": as_of.isoformat()})
            roster = roster_asof(layer, wk, int(g["season"]), int(g["week"])) if len(wk) else None
        except Exception:  # noqa: BLE001  (no player rates = team-level draws; the player legs come back player_not_in_draws, said in the stamp)
            roster = None
        roster, avail = nfl_availability(roster, as_of, key[2], key[1])
        try:
            g = prov.game({"event_ticker": f"KXNFLSPREAD-{game.event}", "ts_utc": as_of.isoformat()})
            roster, who = nfl_who_plays(roster, as_of, key[2], key[1], int(g["season"]), int(g["week"]), str(g["gameday"])[:10])
        except ValueError:      # the game is not on the schedule: said, nothing applied
            who = {}
        avail = {**avail, **who}
        from prediction_market_bot.nfl_engine.season_stakes_nfl import apply_weekly   # W178.6 / W179.4: PM_NFL_SEASON_STAKES, OFF
        roster, season = apply_weekly(roster, as_of, key[2], key[1])
        avail = {**avail, **season}
        week = int(prov.game({"event_ticker": f"KXNFLSPREAD-{game.event}", "ts_utc": as_of.isoformat()})["week"])     # W179.4: 19+ is a playoff week
        usual = None
        from prediction_market_bot.nfl_engine import draws_adapter as DA   # W183.1: PM_NFL_TEAM_FOLLOW, OFF; nothing read when off
        if DA.team_follow_on():
            try:
                import pandas as pd
                sched = pd.read_parquet(ROOT / "exp_output" / "NFL" / "passyds_cache" / "games.parquet",
                                        columns=["season", "week", "home_team", "away_team", "home_score", "spread_line", "total_line"])
                usual = DA.usual_points(sched, key[2], key[1], int(g["season"]), int(g["week"]))
            except Exception:  # noqa: BLE001  (no schedule = the board as it is, said in the stamp)
                usual = None
            avail = {**avail, "team_follow_usual": "none" if usual is None else f"{usual[0]:.2f}/{usual[1]:.2f}"}
        stamps = {"ladder_quotes": f"price_archive @ {newest.strftime('%Y-%m-%dT%H:%M:%SZ')}", "ladder_age_s": str(int((as_of - newest).total_seconds())), "ladder_line_total": f"{inp['main_spread_home']:.3f} / {inp['main_total']:.3f}",
                  "weather": f"{inp['weather']['source']} issued {inp['weather']['issued_utc']}", "matchup_book": f"{inp['matchup']['book_id']} through {inp['matchup']['data_through_utc']}",
                  "library": f"{lib_id} before_season {inp['library']['before_season']}", **avail,
                  **game_rating.stamp(key[2], key[1], as_of)}   # W180.2: PM_NFL_GAME_RATING, OFF; logged beside the market's, moves nothing
        return {"cond": gs.cond, "line": inp["main_spread_home"], "total": inp["main_total"], "home": key[2], "away": key[1], "roster": roster, "stamps": stamps, "playoff": week >= 19, "usual_pts": usual}


class NhlBoxSource:
    """W163.5 (GG-2090). ``store_root`` = the NHL event store (exp_output/NHL_EVENTS, the two seasons the box keeps), ``muse_dir`` = the Muse goalie
    snapshots (NHL_MUSE_DIR / the vendored live directory), ``artifact`` = the frozen fit (models/nhl_engine_board_v1.json, sha-checked on load).

    The game's team codes are Kalshi's (LA NJ SJ TB); the store and Muse use LAK NJD SJS TBL (``frozen.KALSHI_TO_STORE``). A game missing from the
    store's schedule, a team with no finished game, or a store with no schedule file is a counted skip, never a default."""

    def __init__(self, store_root: str = "", muse_dir: str = "", artifact: str = "") -> None:
        self.store_root = store_root or str(ROOT / "exp_output" / "NHL_EVENTS")
        self.muse_dir, self.artifact = muse_dir, artifact
        self._frozen = self._rows = None
        self.late: dict = {}          # W187.3: game_key -> the inputs record ``save_late`` writes

    def save_late(self, draws_path, draws) -> None:
        """W187.3, PM_NHL_LATE_REPRICE (off: nothing is written or removed): the inputs file the late goalie pass reads."""
        if os.environ.get("PM_NHL_LATE_REPRICE", "").strip().lower() != "on":
            return
        rec = self.late.pop(draws.game_id, None)
        fp = Path(draws_path).with_suffix(".inputs.json")
        if rec is None:
            fp.unlink(missing_ok=True)          # never leave an older build's inputs beside newer draws
            return
        goalie = draws.inputs_stamp.get("goalie") or {}
        rec.update(seed=draws.seed, n=len(draws.home), joint_version=draws.inputs_stamp.get("joint_version", "base"),
                   goalies=[(goalie.get(side) or {}).get("name") for side in ("home", "away")])
        atomic_write_text(fp, json.dumps(rec, sort_keys=True, default=lambda v: v.item() if hasattr(v, "item") else str(v)))

    def _load(self):
        if self._rows is None:
            from prediction_market_bot.nhl_engine import frozen as F
            try:
                self._frozen = F.load_frozen(self.artifact or None)
                self._rows = F.UpcomingRows(self.store_root, self._frozen)
            except FileNotFoundError as e:
                raise ProducerSkip("nhl_store_missing", str(e)[:160]) from e
        return self._frozen, self._rows

    def _sched(self, game: Game):
        _f, rows = self._load()
        return rows.lookup(suffix_date(game.event), self._code(game.home), self._code(game.away))

    @staticmethod
    def _code(k: str) -> str:
        from prediction_market_bot.nhl_engine.frozen import store_code
        return store_code(k)

    def tip_for(self, game: Game) -> Optional[datetime]:
        try:
            m = self._sched(game)
        except ProducerSkip:
            return None
        return utc(m["start_time_utc"]) if m is not None else None

    def _muse_rows(self, date: str) -> list:
        import glob
        d = self.muse_dir
        if not d:   # GG-2188: the refreshed folder first; NHL_MUSE_DIR is pinned to H-DEPTH-NHL-1's frozen files and must stay there
            from prediction_market_bot.archive_intake.snapshots import vendored_dir
            from prediction_market_bot.decision_trees.filters.nhl_depth import muse_dir
            d = str(vendored_dir("nhl", kind="goalies") or "") or muse_dir() or ""
        if not d or not Path(d).is_dir():
            return []
        out = []
        for f in sorted(glob.glob(str(Path(d) / f"goalies-{date}.jsonl"))):
            with open(f) as fh:
                out += [json.loads(x) for x in fh if x.strip()]
        return out

    def nhl(self, game: Game, as_of: datetime):
        frozen, rows = self._load()
        m = self._sched(game)
        if m is None:
            raise ProducerSkip("game_not_in_schedule", f"{game.event} not in the store's schedule for seasons {rows.seasons}")
        try:
            row, feat_as_of = rows.row_for(m, as_of, game.tip_utc)
        except LookupError as e:
            raise ProducerSkip(str(e).split(":")[0], str(e)) from e
        date = suffix_date(game.event)
        home, away = self._code(game.home), self._code(game.away)
        from prediction_market_bot.nhl_engine.player_layer_v1 import box_player_layer      # W174.5: None unless PM_NHL_PLAYER_DRAWS=1
        team_ids = {"home": int(m["home_team_id"]), "away": int(m["away_team_id"])}
        layer = box_player_layer(rows.root, rows.seasons, season=int(m["season"]), team_ids=team_ids, row=row, as_of=as_of)
        spec = {"fit": frozen.fit, "row": row, "features_as_of": feat_as_of, "snapshot_rows": self._muse_rows(date),
                "snapshot_key": f"{home}-{away}-{date}", "gsax_by_goalie": rows.goalie_gsax(as_of), "period_shares": frozen.period_shares,
                "period_shares_source": f"frozen_fit:{frozen.fit_id}", "fit_id": frozen.fit_id, "player_layer": layer,
                **self._team_form(rows, int(m["season"]), home, away, str(m["game_date_et"])[:10], as_of)}
        if os.environ.get("PM_NHL_LATE_REPRICE", "").strip().lower() == "on":
            cell = lambda v: v.isoformat() if hasattr(v, "isoformat") else v.item() if hasattr(v, "item") else v  # noqa: E731
            self.late[game.game_key] = {
                "game_key": game.game_key, "away": game.away, "home": game.home, "tip": game.tip_utc.isoformat(), "as_of": as_of.isoformat(),
                "features_as_of": cell(feat_as_of), "row": {k: cell(v) for k, v in row.iloc[0].items()},
                "gsax_by_goalie": dict(spec["gsax_by_goalie"] or {}), "period_shares": list(frozen.period_shares),
                "season": int(m["season"]), "team_ids": team_ids, "store_root": str(rows.root), "seasons": [int(x) for x in rows.seasons],
                "switches": {k: v for k, v in os.environ.items() if k.startswith(("PM_NHL_", "PM_BOARD_LOW_MEM")) and k != "PM_NHL_LATE_REPRICE"},
                **{k: spec[k] for k in ("snapshot_key", "period_shares_source", "fit_id", "team_form", "who_out") if k in spec}}
        return spec

    @staticmethod
    def _team_form(rows, season: int, home: str, away: str, date_et: str, as_of: datetime) -> dict:
        """{} unless a hockey challenger switch is on. ``PM_NHL_TEAM_FORM`` (W179.3): the form-and-absences shift; else
        ``PM_NHL_WHO_PLAYS`` (W178.5, failed its pass rule): who is out. ``emit_game_draws`` applies whichever it is handed."""
        from prediction_market_bot.nhl_engine import team_form_nhl, who_plays_nhl
        form = team_form_nhl.for_game(rows, season, home, away, date_et, as_of)
        if form is not None:
            return {"team_form": form}
        who = who_plays_nhl.for_game(rows.root, season, home, away, date_et, as_of) if who_plays_nhl.enabled() else None
        return {} if who is None else {"who_out": who}


def build_source(sport: str, *, raw: str = "", props_raw: str = "", archive_dir: str = "", tips: Optional[dict] = None, next_slate: bool = False):
    if sport == "nba":
        return NbaBoxSource(raw, props_raw)
    if sport == "nfl":
        return NflBoxSource(archive_dir, tips, MAX_QUOTE_AGE_NEXT_SLATE_S if next_slate else MAX_QUOTE_AGE_S)
    if sport == "nhl":
        return NhlBoxSource()
    return None
