"""EXP-044 live entry: price tonight's NBA board from the pinned v1 engine at tip-60 min and log it beside the archive quote.

Thin by design. It calls ``engine.simulate`` / ``board`` / ``ratings`` unchanged (pinned commit cfdc423, PR #363) and the
one ticker parser the EXP-038 arm already uses. It places no order, reads no ledger and writes only its own JSONL.

Strike rule (``quant/ladder.py``): ticker suffix N pays on X > N - 0.5, i.e. P(X >= N) for integer X; the engine's
``p_*_ge(n)`` takes that same N.
"""
from __future__ import annotations

import glob
import hashlib
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd

from prediction_market_bot.io_jsonl import glob_files, iter_lines, open_jsonl  # W119.4: reads .jsonl or .jsonl.gz
from prediction_market_bot.c1_signal_ingestion import nba_factors as F, nba_point_in_time as P
from prediction_market_bot.c1_signal_ingestion.nba_point_in_time import COMPLETION_BUFFER, ESPN_TO_NBA_ABBR
from prediction_market_bot.nba_engine import engine as E, ratings as R, why as W
from prediction_market_bot.pregame_shadow.nba_forecaster import parse_market_ticker
from prediction_market_bot.quant.ladder import parse_ts

ENGINE_COMMIT = "cfdc423"      # PR #363, W93.3 — the engine EXP-044 pins
K = 10.0                       # ratings shrinkage; chosen on a calibration season in 93.3 (won every test season)
CAL_SEASON = 2026              # calibration season for the 2026-27 arm
SEASON = 2027
N_SIM = 4000                   # as in the 93.3 held-out score
LEAD = timedelta(minutes=60)
MAX_QUOTE_AGE = timedelta(minutes=45)   # the archive samples about every 20 min; older than this = no quote, row skipped
OUT_DIR = Path("exp_output/NBA_ENGINE_LIVE")
ARCHIVE_DIR = Path("exp_output/PRICE_ARCHIVE")
SERIES = ("KXNBAGAME", "KXNBASPREAD", "KXNBATOTAL", "KXNBATEAMTOTAL")


SCHEDULE_COLS = ("game_id", "season", "season_type", "game_date", "home_team_abbreviation", "away_team_abbreviation")
ESPN_COLS = ("date", "home_abbreviation", "away_abbreviation")
TEAM_BOX_COLS = ("game_id", "team_id", "side", "points", "minutes", "field_goals_attempted", "free_throws_attempted", "rebounds_offensive", "turnovers")
ABBR_COLS = ("home_team_id", "home_team_abbreviation", "away_team_id", "away_team_abbreviation")


def _present(path, cols) -> list:
    """The wanted columns that this parquet file has, in the wanted order (a column the file lacks is left out, so a later use fails as it
    did before: a missing optional shot column is skipped by team_game_table, a missing required one is a KeyError there)."""
    import pyarrow.parquet as pq
    have = set(pq.read_schema(path).names)
    return [c for c in dict.fromkeys(cols) if c in have]   # dict.fromkeys: field_goals_attempted is in both lists; a duplicate column breaks the frame


def abbr_id_map(raw: str) -> dict:
    """team abbreviation -> team id from the schedule store; the 4 columns it uses, not the whole table (same dict as before)."""
    sched = pd.concat([pd.read_parquet(f, columns=list(ABBR_COLS)) for f in sorted(glob.glob(f"{raw}/schedule/*.parquet"))], ignore_index=True)
    out = {}
    for side in ("home", "away"):
        for _, r in sched.drop_duplicates(f"{side}_team_id").iterrows():
            out[r[f"{side}_team_abbreviation"]] = r[f"{side}_team_id"]
    return out


def _concat_kept(parts, keep=None) -> pd.DataFrame:
    """Concat frames as they arrive, keeping only rows whose game_id (as str) is in ``keep`` (None = all). One source frame is live at a time."""
    out = []
    for part in parts:
        out.append(part if keep is None else part[part["game_id"].astype(str).isin(keep)])
        del part
    return pd.concat(out, ignore_index=True)


def load_history(raw: str, min_season: Optional[int] = None) -> pd.DataFrame:
    """Team-game table from a rebuilt event store (``<raw>/schedule|espn_schedule|team_box``).

    ``min_season`` (W148.2 / B-149, default None = every season, as before): drop seasons below it BEFORE the concat, one file at a time.
    A caller passes it only for a window it can prove (``ratings.add_ratings`` reads the previous season's full means and nothing older), so the
    kept rows, and every number built from them, are the same; the older seasons were being held for nothing, 3 times every ten minutes."""
    # W139.3 (GG-2030): read only the columns tip_table / team_game_table use. The output table is the same frame; the unused columns of the
    # season-long box store were being held for nothing, three times every ten minutes (live, live_v2, live_v3 each load the history).
    rd = lambda n, cols, keep=None: _concat_kept((pd.read_parquet(f, columns=_present(f, cols)) for f in sorted(glob.glob(f"{raw}/{n}/*.parquet"))), keep)
    sch, esp = rd("schedule", SCHEDULE_COLS), rd("espn_schedule", ESPN_COLS)
    keep = None
    if min_season is not None:
        sch = sch[sch["season"] >= min_season]
        keep = set(sch["game_id"].astype(str))
    tb = rd("team_box", TEAM_BOX_COLS + tuple(F.SHOT_COLS), keep)
    tg = F.team_game_table(sch, tb, P.tip_table(sch, esp))
    return tg[tg["season_type"] == "regular-season"].reset_index(drop=True)   # 93.3 scored regular season only


def calibrate(tg: pd.DataFrame, k: float = K, cal_season: int = CAL_SEASON) -> dict:
    """hca, level bias, shape (s_p, s_e) from the calibration season's as-of residuals (copy of the 93.3 ``calibrate``)."""
    g = R.game_inputs(R.add_ratings(tg[tg["season"] <= cal_season], k=k))
    g = g[g["season"] == cal_season]
    mu_h, mu_a = g["mu_poss"] * g["ppp_h"] / 100.0, g["mu_poss"] * g["ppp_a"] / 100.0
    rm = (g["home_pts"] - g["away_pts"]) - (mu_h - mu_a)
    rt = (g["home_pts"] + g["away_pts"]) - (mu_h + mu_a)
    s_p, s_e = E.fit_shape(rm.to_numpy(), rt.to_numpy(), float(g["mu_poss"].mean()), float((mu_h + mu_a).mean()))
    return dict(hca=float(rm.mean()), tbias=float(rt.mean()), s_p=s_p, s_e=s_e, n_cal_games=int(len(g)), K=k)


def team_rating(tg: pd.DataFrame, team_id, season: int, cut: pd.Timestamp, k: float = K) -> dict:
    """As-of rating of one team for a game starting at ``cut``: same formula as ``ratings.add_ratings`` (tested equal)."""
    out = {}
    prev = tg[tg["season"] == season - 1]
    cur = tg[(tg["team_id"] == team_id) & (tg["season"] == season) & ((tg["tip_latest"] + COMPLETION_BUFFER) <= cut)]
    for c in R.STATS:
        p_team = prev.loc[prev["team_id"] == team_id, c]
        prior = float(p_team.mean()) if len(p_team) else float(prev[c].mean())
        out[c] = (float(cur[c].sum()) + k * prior) / (len(cur) + k)
    out["n_prior"] = int(len(cur))
    return out


def game_means(h: dict, a: dict) -> dict:
    return dict(mu_poss=(h["pace"] + a["pace"]) / 2, ppp_h=(h["ortg"] + a["drtg"]) / 2, ppp_a=(a["ortg"] + h["drtg"]) / 2)


def sim_game(row: dict, cal: dict, seed: int) -> E.GameSample:
    adj = cal["tbias"] / 2.0 / (row["mu_poss"] / 100.0)   # 93.3: level bias spread across both teams' ppp
    return E.simulate(row["mu_poss"], row["ppp_h"] + adj, row["ppp_a"] + adj, cal["hca"], cal["s_p"], cal["s_e"], N_SIM, seed)


def engine_p(s: E.GameSample, parsed: dict) -> Optional[float]:
    """P(contract resolves YES) from one sample; None for a ticker the engine does not price."""
    mt, subj, n = parsed["market_type"], parsed["subject"], parsed["strike"]
    home, away = parsed["home"], parsed["away"]
    if mt == "NBA_MONEYLINE":
        p = E.p_moneyline_home(s)
        return p if subj == home else 1.0 - p if subj == away else None
    k = int(round(n + 0.5))
    if mt == "NBA_GAME_TOTAL":
        return E.p_total_ge(s, k)
    if subj == home:
        return E.p_margin_ge(s, k) if mt == "NBA_SPREAD" else E.p_team_total_ge(s, "home", k)
    if subj == away:
        return E.p_away_margin_ge(s, k) if mt == "NBA_SPREAD" else E.p_team_total_ge(s, "away", k)
    return None


def iter_archive(day: str, archive_dir: Path = ARCHIVE_DIR):
    """Rows of one day's price archive for the four NBA series, one at a time (W139.3: the day is ~100 MB of JSON; as a list of dicts it
    was several hundred MB, held twice while the second day built)."""
    for f in glob_files(str(archive_dir / f"prices_{day}.jsonl")):
        with open_jsonl(f) as fh:
            for line in fh:
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                if r.get("series_ticker") in SERIES:
                    yield r


def read_archive(day: str, archive_dir: Path = ARCHIVE_DIR) -> list:
    return list(iter_archive(day, archive_dir))


def _fold_quote(best: dict, r: dict, cutoff: datetime) -> None:
    """One step of quote_at: keep, per ticker, the latest row at or before ``cutoff`` and not older than MAX_QUOTE_AGE (first wins a tie)."""
    ts = parse_ts(r["run_ts"])
    if ts > cutoff or cutoff - ts > MAX_QUOTE_AGE:
        return
    cur = best.get(r["ticker"])
    if cur is None or ts > cur[0]:
        best[r["ticker"]] = (ts, r)


def quote_at(rows, cutoff: datetime) -> dict:
    """ticker -> latest archive row at or before ``cutoff`` and not older than MAX_QUOTE_AGE."""
    best = {}
    for r in rows:
        _fold_quote(best, r, cutoff)
    return {t: v[1] for t, v in best.items()}


def pending_quotes(days: list, archive_dir: Path, parse, done: set, tips: dict, now: datetime, seen: dict) -> list:
    """What the three runners' per-day block did, without holding the day's rows (W139.3, GG-2030).

    Before: ``arch`` = every NBA row of the two days as one list, ``by_event`` from a pass over it, then for each event still to log a
    ``quote_at`` over a filtered copy. Now: one streamed pass builds ``by_event``; the events to log are chosen exactly as before (same order,
    same skips); a second streamed pass folds the quote of each of them. Returns [(event, parsed, tip, quote_by_ticker)] in by_event order
    and records every event in ``seen`` as before. The quote of an event is quote_at over the rows of its own tickets, in archive order."""
    by_event: dict = {}
    for d in days:
        for r in iter_archive(d, archive_dir):
            p = parse(r["ticker"])
            if p:
                by_event.setdefault(p["event_ticker"], {})[r["ticker"]] = p
    chosen = []
    for ev, parsed in by_event.items():
        seen.setdefault(ev, next(iter(parsed.values())))
        if ev in done:
            continue
        p0 = next(iter(parsed.values()))
        tip = tips.get((p0["game_date"], p0["home"], p0["away"]))
        if tip is None or now < tip - LEAD or now >= tip:
            continue
        chosen.append((ev, parsed, tip))
    best = {ev: {} for ev, _, _ in chosen}
    owner = {t: ev for ev, parsed, _ in chosen for t in parsed}
    cutoff = {ev: tip - LEAD for ev, _, tip in chosen}
    if chosen:
        for d in days:
            for r in iter_archive(d, archive_dir):
                ev = owner.get(r["ticker"])
                if ev is not None:
                    _fold_quote(best[ev], r, cutoff[ev])
    return [(ev, parsed, tip, {t: v[1] for t, v in best[ev].items() if t in parsed}) for ev, parsed, tip in chosen]


def tip_index(espn_schedule: pd.DataFrame) -> dict:
    """(ET game date, home nba abbr, away nba abbr) -> tip instant (UTC)."""
    e = espn_schedule.copy()
    e["tip"] = pd.to_datetime(e["date"], utc=True, errors="coerce")
    e["et_day"] = e["tip"].dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d")
    out = {}
    for _, r in e.dropna(subset=["tip"]).iterrows():
        key = (r["et_day"], ESPN_TO_NBA_ABBR.get(r["home_abbreviation"], r["home_abbreviation"]),
               ESPN_TO_NBA_ABBR.get(r["away_abbreviation"], r["away_abbreviation"]))
        out[key] = r["tip"].to_pydatetime()
    return out


def frozen_params_hash(cal: dict) -> str:
    blob = json.dumps(dict(commit=ENGINE_COMMIT, K=K, cal_season=CAL_SEASON, n_sim=N_SIM,
                           cal={k: round(v, 6) if isinstance(v, float) else v for k, v in sorted(cal.items())}), sort_keys=True)
    return hashlib.sha256(blob.encode()).hexdigest()[:16]


def price_event_rows(event_rows: dict, parsed_by_ticker: dict, tg: pd.DataFrame, team_ids: dict, cal: dict,
                     tip: datetime, now: datetime, seed: int) -> list:
    """Rows for one game: engine p beside the archive quote nearest at or before tip - 60 min. ``now`` is the run time."""
    any_p = next(iter(parsed_by_ticker.values()))
    home, away = any_p["home"], any_p["away"]
    if home not in team_ids or away not in team_ids:
        return []
    cut = pd.Timestamp(tip)
    h = team_rating(tg, team_ids[home], SEASON, cut)
    a = team_rating(tg, team_ids[away], SEASON, cut)
    s = sim_game(game_means(h, a), cal, seed)
    cf = _counterfactual_samples(tg, h, a, cal, seed)   # W99.3: one re-sim per input at the league average (logging only)
    rows = []
    for t, q in event_rows.items():
        p = parsed_by_ticker[t]
        pe = engine_p(s, p)
        if pe is None or q.get("yes_mid") is None:
            continue
        rows.append(W.attach(dict(ticker=t, event_ticker=p["event_ticker"], family=p["market_type"], game_date=p["game_date"],
                         home=home, away=away, subject=p["subject"], strike_n=None if p["strike"] is None else int(round(p["strike"] + 0.5)),
                         p_engine=float(pe), p_market=float(q["yes_mid"]), half_spread=q.get("half_spread"),
                         quote_ts=q["run_ts"], tip_utc=tip.isoformat(), logged_at=now.isoformat(),
                         n_games_home=h["n_prior"], n_games_away=a["n_prior"], engine_commit=ENGINE_COMMIT),
                           lambda p=p, pe=pe: W.top_reasons(pe, [(lab, val, engine_p(sc, p)) for lab, val, sc in cf])))
    return rows


def _counterfactual_samples(tg, h: dict, a: dict, cal: dict, seed: int) -> list:
    """[(label, value, sample)] -- the game re-simulated (same seed) with one team stat at its league average."""
    try:
        lm = W.league_means(tg, SEASON)
        out = []
        for side, r in (("home", h), ("away", a)):
            for stat in W.STATS:
                r2 = dict(r, **{stat: lm[stat]})
                hh, aa = (r2, a) if side == "home" else (h, r2)
                out.append((W.team_label(side, stat), r[stat], sim_game(game_means(hh, aa), cal, seed)))
        return out
    except Exception:  # noqa: BLE001 - logging only
        return []


def coverage_misses(seen: dict, tips: dict, done: set, now: datetime) -> list:
    """Events in the archive that are not logged and can no longer be: tip has passed (or no tip is known).

    ``seen`` maps event_ticker -> parsed first ticker. Pure; used by every live runner so a game that goes unlogged
    is always accounted for with a reason instead of vanishing (W98.1 / B-030).
    """
    out = []
    for ev, p0 in sorted(seen.items()):
        if ev in done:
            continue
        tip = tips.get((p0["game_date"], p0["home"], p0["away"]))
        if tip is None:
            out.append(dict(event_ticker=ev, reason="no_tip_in_schedule", tip_utc=None))
        elif now >= tip:
            out.append(dict(event_ticker=ev, reason="window_closed_without_a_successful_run", tip_utc=tip.isoformat()))
    return out


def write_coverage(out_dir: Path, misses: list, now: datetime) -> int:
    """Append each (event, reason) to ``coverage.jsonl`` once. Never touches rows.jsonl. Returns rows appended."""
    f = out_dir / "coverage.jsonl"
    have = set()
    if f.exists():
        have = {(d["event_ticker"], d["reason"]) for d in map(json.loads, (l for l in iter_lines(f) if l.strip()))}   # W138.5: streamed
    new = [dict(m, first_seen=now.isoformat()) for m in misses if (m["event_ticker"], m["reason"]) not in have]
    if new:
        with open(f, "a") as fh:
            for m in new:
                fh.write(json.dumps(m) + "\n")
    return len(new)


def status_params(out_dir: Path, fresh: Optional[dict], keys: tuple) -> dict:
    """The model fields of status.json. A run with no game due loads no history (W172.7), so it repeats the last run's and says so."""
    if fresh is not None:
        return fresh
    try:
        last = json.loads((Path(out_dir) / "status.json").read_text())   # ledger-read-ok: the arm's own status.json, a few hundred bytes
    except (OSError, ValueError):
        last = {}
    return dict({k: last.get(k) for k in keys}, params_carried=True)


def run(raw: str, espn_schedule: pd.DataFrame, current_tg: pd.DataFrame, now: Optional[datetime] = None,
        out_dir: Path = OUT_DIR, archive_dir: Path = ARCHIVE_DIR) -> dict:
    """Log rows for every game whose tip - 60 min has passed and that is not yet logged. Idempotent per event."""
    now = now or datetime.now(timezone.utc)
    ctx: dict = {}

    def load() -> dict:   # W172.7 (GG-1773): history is read only once a game is due and quoted
        if not ctx:
            hist = load_history(raw, min_season=CAL_SEASON - 1)   # W148.2: calibrate() reads CAL_SEASON with CAL_SEASON-1 as prior; team_rating reads SEASON-1 = CAL_SEASON
            cal = calibrate(hist)
            ctx.update(tg=pd.concat([hist, current_tg[current_tg["season_type"] == "regular-season"]], ignore_index=True),
                       cal=cal, pid=frozen_params_hash(cal), abbr_id=abbr_id_map(raw))
        return ctx

    tips = tip_index(espn_schedule)
    out_dir.mkdir(parents=True, exist_ok=True)
    f_out = out_dir / "rows.jsonl"
    done = set()
    if f_out.exists():
        done = {json.loads(l)["event_ticker"] for l in iter_lines(f_out) if l.strip()}   # W138.5: streamed, not read whole
    logged, skipped, seen = 0, [], {}
    for day in sorted({(now + timedelta(days=d)).strftime("%Y-%m-%d") for d in (0, 1)}):
        for ev, parsed, tip, q in pending_quotes([day, (now - timedelta(days=1)).strftime("%Y-%m-%d")], archive_dir, parse_market_ticker, done, tips, now, seen):
            if not q:
                skipped.append((ev, "no_quote_at_tip_minus_60"))
                continue
            c = load()
            rows = price_event_rows(q, parsed, c["tg"], c["abbr_id"], c["cal"], tip, now, seed=int(hashlib.sha256(ev.encode()).hexdigest()[:6], 16))
            for r in rows:
                r["params_hash"] = c["pid"]
            with open(f_out, "a") as fh:
                for r in rows:
                    fh.write(json.dumps(r) + "\n")
            done.add(ev)
            logged += len(rows)
    misses = coverage_misses(seen, tips, done, now)
    write_coverage(out_dir, misses, now)
    status = dict(as_of=now.isoformat(), rows_logged_this_run=logged, events_logged_total=len(done), skipped=skipped,
                  unlogged_past_tip=len(misses), **status_params(out_dir, {"params_hash": ctx["pid"]} if ctx else None, ("params_hash",)))
    (out_dir / "status.json").write_text(json.dumps(status, indent=2) + "\n")
    return status


def main(argv: Optional[list] = None) -> int:
    import argparse
    from prediction_market_bot.c1_signal_ingestion import nba_current_season as C
    ap = argparse.ArgumentParser(description="EXP-044: log v1 engine prices at tip-60 beside the Kalshi archive quote.")
    ap.add_argument("--raw", required=True, help="NBA event store root holding schedule/espn_schedule/team_box (<= 2026)")
    ap.add_argument("--current-dir", type=Path, default=C.DEFAULT_OUT, help="where nba_current_season writes team_game_2027.parquet")
    ap.add_argument("--no-refresh", action="store_true", help="use the current-season table as it is")
    a = ap.parse_args(argv)
    if not a.no_refresh:
        C.refresh(a.current_dir)
    espn, _ = C.fetch("espn_schedule")
    cur = pd.read_parquet(a.current_dir / f"team_game_{C.SEASON}.parquet")
    from prediction_market_bot.nba_engine.attempts import attempt  # W102.1: a start with no end = the kernel killed this run
    with attempt("v1", OUT_DIR):
        out = run(a.raw, espn, cur)
    print(json.dumps(out, indent=2, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
