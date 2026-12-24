"""W176.1 step 3: does the Kalshi feed's score by period match an independent source, and which plays are missing?

Independent: NFL = nflverse play-by-play (2026); NBA = the repo's 2025-26 NBA play-by-play. Neither comes from Kalshi.
Usage: PYTHONPATH=src python3 verify.py --nfl-pbp F --nba-pbp F --nba-sched F --cache _out/vcache --out verify.json  (run from this folder)"""
from __future__ import annotations

import argparse
import collections
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd

from prediction_market_bot.c1_signal_ingestion import kalshi_live as kl

ET = ZoneInfo("America/New_York")
MON = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()
KALSHI_TO_NFLVERSE = {"WSH": "WAS", "LAR": "LA", "JAC": "JAX", "ARZ": "ARI"}


def safe_out(path) -> Path:   # local copy of 12_EXPLORATORY/_fence.safe_out; writes only inside this folder
    here = Path(__file__).resolve().parent
    p = Path(path).resolve()
    if here != p and here not in p.parents:
        raise PermissionError(f"EXPLORATORY fence: refusing to write outside {here}: {p}")
    p.parent.mkdir(parents=True, exist_ok=True)
    return p


def cached(cache: Path, name: str, fetch):
    p = cache / f"{name}.json"
    if p.exists():
        return json.loads(p.read_text())
    js = fetch()
    safe_out(p).write_text(json.dumps(js))
    return js


def milestones(cli, cache: Path, sport: str, since: str, pages: int = 6) -> list[dict]:
    def fetch():
        out, cursor = [], ""
        for _ in range(pages):
            params = [("type", kl.SPORTS[sport]["milestone"]), ("minimum_start_date", since), ("limit", 500)]
            js = cli.get("/milestones", params + ([("cursor", cursor)] if cursor else []))
            out += js["milestones"]
            cursor = js.get("cursor") or ""
            if not cursor:
                break
        return {"milestones": out}
    return cached(cache, f"ms_{sport}_{since[:10]}", fetch)


def split(body: str, codes: set, remap: dict):
    """(away, home) for an event body <yymonDD><AWAY><HOME>, using the independent source's codes."""
    teams = body[7:]
    for i in range(2, len(teams) - 1):
        a, h = remap.get(teams[:i], teams[:i]), remap.get(teams[i:], teams[i:])
        if a in codes and h in codes:
            return a, h
    return None


def day(body: str) -> str:
    return f"20{body[:2]}-{MON.index(body[2:5]) + 1:02d}-{body[5:7]}"


def spread_pick(xs: list, n: int) -> list:
    step = max(len(xs) / n, 1)
    return [xs[int(i * step)] for i in range(min(n, len(xs)))]


def quarter_points(rows, hcol, acol, qcol) -> list[tuple[int, int]]:
    out, ph, pa = [], 0, 0
    for n in range(1, int(rows[qcol].max()) + 1):
        r = rows[rows[qcol] == n]
        h = max(int(r[hcol].max()) if len(r) else ph, ph)
        a = max(int(r[acol].max()) if len(r) else pa, pa)
        out.append((h - ph, a - pa))
        ph, pa = h, a
    return out


def missing(ref: list[tuple[int, float]], got: list[kl.Play], tol: float) -> int:
    by = collections.defaultdict(list)
    for p in got:
        by[p.period].append(p.clock_s)
    return sum(1 for per, clk in ref if not any(abs(clk - c) <= tol for c in by[per]))


def run(sport: str, cli, cache: Path, games: list[tuple[kl.Game, object, str, str]], n: int) -> list[dict]:
    res = []
    for game, ref, hcode, acode in games:
        row = {"event": game.event_ticker, "milestone_id": game.milestone_id}
        try:
            live = cached(cache, f"live_{game.milestone_id}", lambda: cli.get(f"/live_data/milestone/{game.milestone_id}"))
            stats = cached(cache, f"stats_{game.milestone_id}", lambda: cli.game_stats(game.milestone_id))
            row["provider"] = live["live_data"]["details"].get("provider")
            state = kl.parse_live(live["live_data"], game, 0.0)
            plays = kl.parse_plays(stats, sport)
        except kl.LiveError as e:
            res.append({**row, "error": str(e)})
            continue
        if not plays:
            res.append({**row, "error": "no_plays"})
            continue
        mine = kl.period_scores(plays)
        theirs, ref_events = ref["periods"], ref["events"]
        wc = [p.wall_clock for p in plays if p.wall_clock is not None]
        res.append({**row, "status": state.status, "n_plays": len(plays), "periods_feed": mine, "periods_ref": theirs,
                    "periods_match": mine == theirs, "final_match": [state.home_score, state.away_score] == ref["final"],
                    "ref_events": len(ref_events), "missing": missing(ref_events, plays, 5.0),
                    "types": dict(collections.Counter(p.play_type for p in plays)),
                    "wall_clock_source": sorted({p.wall_clock_source for p in plays if p.wall_clock_source}),
                    "plays_without_stamp": len(plays) - len(wc), "clock_usable": kl.clock_usable(plays),
                    "span_h": round((max(wc) - min(wc)) / 3600, 2) if wc else None})
        print(sport, len(res), game.event_ticker, res[-1]["periods_match"], res[-1]["missing"], res[-1]["clock_usable"], flush=True)
        if len(res) >= n:
            break
    return res


def nfl_games(cli, cache: Path, pbp: str, n: int):
    d = pd.read_parquet(pbp, columns=["game_id", "game_date", "home_team", "away_team", "qtr", "quarter_seconds_remaining",
                                      "total_home_score", "total_away_score", "play_type"])
    d = d[(d.game_date >= "2026-09-01") & (d.game_date <= "2026-10-31")]
    codes = set(d.home_team) | set(d.away_team)
    idx = {(g.game_date.iloc[0], g.away_team.iloc[0], g.home_team.iloc[0]): g for _, g in d.groupby("game_id")}
    out = []
    for m in kl.parse_games(milestones(cli, cache, "NFL", "2026-09-01T00:00:00Z"), "NFL"):
        body = m.event_ticker.split("-")[1]
        ah = split(body, codes, KALSHI_TO_NFLVERSE)
        g = ah and idx.get((day(body), *ah))
        if g is None:
            continue
        last = g.sort_values(["qtr"])
        ev = g[g.play_type.isin(["run", "pass", "punt", "field_goal", "kickoff", "extra_point"])]
        ref = {"periods": quarter_points(last, "total_home_score", "total_away_score", "qtr"),
               "final": [int(g.total_home_score.max()), int(g.total_away_score.max())],
               "events": [(int(q), float(c)) for q, c in zip(ev.qtr, ev.quarter_seconds_remaining)]}
        out.append((m, ref, ah[1], ah[0]))
    return spread_pick(sorted(out, key=lambda x: x[0].start), n)


def nba_games(cli, cache: Path, pbp: str, sched: str, n: int):
    s = pd.read_parquet(sched)
    codes = set(s.home_team_abbreviation) | set(s.away_team_abbreviation)
    idx = {(str(r.game_date), r.away_team_abbreviation, r.home_team_abbreviation): r for r in s.itertuples()}
    d = pd.read_parquet(pbp, columns=["game_id", "period", "seconds_remaining", "event_type", "score_home", "score_away"])
    by = {k: v for k, v in d.groupby("game_id")}
    out = []
    for since in ("2025-10-20T00:00:00Z", "2026-03-01T00:00:00Z"):
        for m in kl.parse_games(milestones(cli, cache, "NBA", since, pages=3), "NBA"):
            body = m.event_ticker.split("-")[1]
            ah = split(body, codes, {})
            r = ah and idx.get((day(body), *ah))
            if r is None or r.game_id not in by:
                continue
            g = by[r.game_id].copy()
            for c in ("score_home", "score_away"):
                g[c] = pd.to_numeric(g[c], errors="coerce").ffill().fillna(0)
            ev = g[g.seconds_remaining.notna()]
            ref = {"periods": quarter_points(g, "score_home", "score_away", "period"), "final": [int(r.home_pts), int(r.away_pts)],
                   "events": [(int(p), float(c)) for p, c in zip(ev.period, ev.seconds_remaining)]}
            out.append((m, ref, ah[1], ah[0]))
    uniq = {x[0].milestone_id: x for x in out}
    return spread_pick(sorted(uniq.values(), key=lambda x: x[0].start), n)


def main() -> int:
    ap = argparse.ArgumentParser()
    for a in ("nfl-pbp", "nba-pbp", "nba-sched", "cache", "out"):
        ap.add_argument("--" + a, required=True)
    a = ap.parse_args()
    cache = safe_out(a.cache)   # inside this folder, e.g. _out/vcache
    cache.mkdir(exist_ok=True)
    cli = kl.KalshiLive(min_gap_s=1.2)
    out = {"run_utc": datetime.utcnow().isoformat() + "Z",
           "NFL": run("NFL", cli, cache, nfl_games(cli, cache, a.nfl_pbp, 30), 30),
           "NBA": run("NBA", cli, cache, nba_games(cli, cache, a.nba_pbp, a.nba_sched, 30), 30)}
    for s in ("NFL", "NBA"):
        r = out[s]
        out[f"{s}_summary"] = {"games": len(r), "errors": sum("error" in x for x in r),
                               "periods_match": sum(bool(x.get("periods_match")) for x in r),
                               "final_match": sum(bool(x.get("final_match")) for x in r),
                               "ref_events": sum(x.get("ref_events", 0) for x in r), "missing": sum(x.get("missing", 0) for x in r),
                               "clock_usable": sum(bool(x.get("clock_usable")) for x in r),
                               "providers": dict(collections.Counter(x.get("provider") for x in r)),
                               "types": dict(sum((collections.Counter(x.get("types", {})) for x in r), collections.Counter()))}
        print(s, json.dumps(out[f"{s}_summary"]))
    safe_out(a.out).write_text(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
