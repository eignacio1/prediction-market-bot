"""EXP-047 / W109.3 (B-070): NBA engine player points/rebounds/assists/threes pregame SHADOW evaluator. EVALUATE-AND-LOG ONLY.

Public ESPN scoreboard/summary GETs (incremental box-score store + upcoming tip times) and read-only Kalshi list
reads (series KXNBAPTS/KXNBAREB/KXNBAAST/KXNBA3PT) -> nba_engine_v2 draws -> props split -> rows appended to
exp_output/PREGAME_SHADOW_EXP047/NBAENG_<MARKET_TYPE>_<band>.jsonl. No order, no position, no fill, no sizing
(there is no ``on_row``). Pre-registration: 05_RESEARCH_EXPERIMENTS/EXP047_*.md.

  PYTHONPATH=src:. python3 scripts/run_nba_engine_props_shadow.py [--bands T1] [--no-refresh] [--dry-run]
"""
from __future__ import annotations

if __name__ == "__main__":   # W163.4: one big job at a time on the 1 GB box; taken before the heavy imports below, so a waiter stays small
    from prediction_market_bot.big_lock import acquire as _big_lock
    _big_lock("nba_engine_props_shadow")

import argparse
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from prediction_market_bot.atomic_io import atomic_write_text  # noqa: E402
from prediction_market_bot.c1_signal_ingestion.nba_ingest import kalshi_code  # noqa: E402
from prediction_market_bot.pregame_shadow import nba_engine_props_forecaster as F  # noqa: E402
from prediction_market_bot.pregame_shadow.runner import run_once  # noqa: E402

CELLS = [("NBA_PLAYER_POINTS", "KXNBAPTS"), ("NBA_PLAYER_REBOUNDS", "KXNBAREB"), ("NBA_PLAYER_ASSISTS", "KXNBAAST"), ("NBA_PLAYER_THREES", "KXNBA3PT")]
SEASON_START = date(2026, 10, 20)
SB = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates="
SUM = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/summary?event="


def code_sha() -> str:
    try:
        return subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "HEAD"], text=True).strip()
    except Exception:
        return "unknown"


def make_adapter():
    from prediction_market_bot.c5_execution.kalshi_client import KalshiMarketClient
    from prediction_market_bot.c5_execution.venue_adapter import KalshiVenueAdapter
    try:
        return KalshiVenueAdapter.from_env()
    except Exception:
        return KalshiVenueAdapter(KalshiMarketClient("public-read-only-no-auth"))


def _get(url: str):
    """One public GET, parsed. A 401/403 is the site's answer, not a glitch: no retry, no sleep, no other host
    (operator rule 12-02, GG-2033). None on any failure."""
    for i in range(3):
        try:
            return json.load(urllib.request.urlopen(url, timeout=25))
        except urllib.error.HTTPError as e:
            if e.code in (401, 403):
                return None
            time.sleep(1 + i)
        except Exception:
            time.sleep(1 + i)
    return None


def refresh(store: Path, tips_path: Path, now: datetime) -> None:
    """Incremental: add newly completed games' box scores; rewrite tip times for today..today+2 (ET-ish dates).

    W139.1 / GG-2033: ESPN 403s the box. The first scoreboard call that fails ends the ESPN pass for this run (no
    ~45-call rescan against a block), and any tip ESPN did not supply comes from the vendored schedule
    (``nba_static_schedule``, point in time). Those keys are listed in ``tips_static.json`` so a row's
    ``start_time_source`` says which source its tip came from. Box scores have no static source: they go stale while
    ESPN is blocked (registered GG, not routed around)."""
    from prediction_market_bot.c1_signal_ingestion import nba_static_schedule as NS
    box = json.loads(store.read_text()) if store.exists() else {}
    d, today = SEASON_START, (now - timedelta(hours=5)).date()
    tips, espn_ok, espn_calls = {}, True, 0
    while d <= today + timedelta(days=2) and espn_ok:
        sb = _get(SB + d.strftime("%Y%m%d"))
        espn_calls += 1
        if sb is None:
            espn_ok = False
            break
        for e in sb.get("events", []):
            comp = e["competitions"][0]["competitors"]
            if e["status"]["type"]["completed"] and e["id"] not in box:
                s = _get(SUM + e["id"])
                time.sleep(0.5)
                if s:
                    box[e["id"]] = {"date": d.isoformat(), "box": s["boxscore"], "hdr": [
                        c["team"]["abbreviation"] + ":" + str(c.get("homeAway")) + ":" + str(c.get("score")) for c in comp]}
            elif not e["status"]["type"]["completed"] and d >= today:
                k = d.isoformat() + "|" + "|".join(sorted(kalshi_code(c["team"]["abbreviation"]) for c in comp))
                tips[k] = e["date"]
        d += timedelta(days=1)
    n_espn = len(tips)
    # W140.2 / GG-2040: pick up reschedules, added games (Cup knockout, play-in) and removals from the same GitHub release file the
    # vendored schedule came from; each change is stamped with this run's time and applies only from then. Never raises.
    am_path = tips_path.with_name("schedule_amendments.json")
    am = NS.refresh_amendments(now, path=am_path)
    print(f"schedule_refresh: {am}", flush=True)
    since, until = NS.window(now)
    static = NS.tips_for(now, since, until, extra=NS.load_runtime_amendments(am_path))
    filled = [k for k in static if k not in tips]
    for k in filled:
        tips[k] = static[k]
    store.parent.mkdir(parents=True, exist_ok=True)
    # W139.1: atomic (tmp + fsync + replace). Three crons write these files and the :39 run re-reads box.json for each challenger; a
    # plain write_text let a reader see a truncated file (JSONDecodeError at ~char 1.8M) and killed C2, S and PAM5 (GG-2035).
    atomic_write_text(store, json.dumps(box))
    atomic_write_text(tips_path, json.dumps(tips))
    atomic_write_text(tips_path.with_name("tips_static.json"), json.dumps(sorted(filled)))
    print(f"refresh: espn_ok={espn_ok} espn_calls={espn_calls} tips_espn={n_espn} tips_static={len(filled)} "
          f"box_games={len(box)} (box scores {'current' if espn_ok else 'STALE: ESPN blocked, no permitted source'})", flush=True)
    # W141.7 / GG-2036: PM_NBA_BOX_SOURCE=apisports appends the games ESPN did not supply (API-NBA, free plan, budgeted; append-only,
    # source + retrieved_utc on each). Default espn: nothing here runs.
    from prediction_market_bot.c1_signal_ingestion import nba_apisports as AP
    if AP.source_selected():
        print(f"apisports_box: {AP.run_sync(now, box_path=store, cache_root=store.parent.parent / 'nba_apisports')}", flush=True)


class Tips(dict):
    """{(ET date, frozenset{a,b}): tip UTC}; ``static`` holds the keys that came from the vendored schedule."""
    static: frozenset = frozenset()


def load_tips(path: Path) -> dict:
    out = Tips()
    if path.exists():
        sp = path.with_name("tips_static.json")
        static_keys = set(json.loads(sp.read_text())) if sp.exists() else set()
        static = set()
        for k, v in json.loads(path.read_text()).items():
            ds, a, b = k.split("|")
            t = datetime.fromisoformat(v.replace("Z", "+00:00"))
            out[(ds, frozenset((a, b)))] = t if t.tzinfo else t.replace(tzinfo=timezone.utc)
            if k in static_keys:
                static.add((ds, frozenset((a, b))))
        out.static = frozenset(static)
    return out


def _props_supply(games, pl):
    """W121.2: prop split leaves for the router candidate; None (rows log without them) if the profiles are missing."""
    try:
        from prediction_market_bot.decision_trees.filter_supply import nba_depth_profiles
        from prediction_market_bot.decision_trees.filters.nba_props import make_props_supply
        return make_props_supply(games, pl, nba_depth_profiles())
    except Exception:  # noqa: BLE001
        return None


def _context_extra(now):
    """W176.4: ``row_extra_for`` adding the props context to each row; None (rows unchanged) unless PM_PROPS_CONTEXT is on."""
    try:
        from prediction_market_bot.decision_trees.props_context_data import context_fn
        fn = context_fn(ROOT)
    except Exception as e:  # noqa: BLE001  (context never costs a run)
        print(f"props_context: unavailable ({type(e).__name__})", flush=True)
        return None
    return None if fn is None else (lambda ticker: {"context": fn(ticker, now)})


def _row_extra(now, fc):
    """The logged-only row columns: props context (W176.4) and tonight's minutes (W179.2). None when both switches are OFF."""
    from prediction_market_bot.nba_engine import prop_minutes
    context = _context_extra(now)
    minutes = prop_minutes.row_fn(fc, ROOT, now, F.parse_market_ticker, F._initial, F._norm_surname)
    if minutes is None:
        return context
    return lambda ticker: {**(context(ticker) if context else {}), "tonight": minutes(ticker)}


def _c1_out_lookup(fc):
    """W125.4: names listed Out at the latest pre-tip report slot (<= min(now, tip - 4h)); empty when no report is readable."""
    from prediction_market_bot.c1_signal_ingestion.nba_injury_reports import InjurySnapshots
    snaps = InjurySnapshots(ROOT / "data" / "raw" / "nba_injury")

    def look(parsed, as_of):
        tip = fc.tip_for(parsed)
        snap = snaps.snapshot(tip, as_of)[0] if tip else None
        return {n for n, st in (snap or {}).items() if st == "Out"}
    return look


def declare_resting(*, fc, pl, list_markets, ledger_dir: Path, run_id: str, now: datetime, sha: str, clock=None) -> dict:
    """W185.1 / EXP-NBAREST-001: write tonight's declared resting NO orders, one per player, stat and game. No order is sent.
    One :39 run (4h <= tip - minute < 5h). Returns counts; lists nothing when no scheduled game is due."""
    from prediction_market_bot.c1_signal_ingestion.nba_injury_reports import norm_name
    from prediction_market_bot.decision_trees.arm_costs import resting as R
    from prediction_market_bot.pregame_shadow.runner import book_fields, quote_fields
    counts: dict = {}

    def count(k):
        counts[k] = counts.get(k, 0) + 1

    if not any(R.due(t, now) for t in getattr(fc, "tips", {}).values()):
        return {"no_game_due": 1}
    games_of: dict = {}                                    # norm name -> {team code: [(date, box row)]}
    for (team, name), rows in pl.items():
        games_of.setdefault(norm_name(name), {}).setdefault(team, []).extend(rows)

    def history(name, team, before):
        by = games_of.get(name, {})
        dates = [d for rows in by.values() for d, _ in rows]
        if len(dates) != len(set(dates)):                  # two people share the name: the ticker's team only
            by = {team: by.get(team, [])}
        return [r for rows in by.values() for d, r in rows if d < before]

    path = ledger_dir / "orders.jsonl"
    seen = set()
    if path.exists():
        for line in path.read_text().splitlines():  # ledger-read-ok: one line per order, about 30 a night
            o = json.loads(line)
            seen.add((o["event_ticker"], norm_name(o["player"]), o["stat"]))
    made = []
    for _, series in CELLS:
        ok, markets = list_markets(series)
        if not ok:
            count("list_failed")
        groups: dict = {}
        for m in markets:
            t = F.parse_market_ticker(m.get("ticker", ""))
            name = str(m.get("yes_sub_title") or "").split(":")[0].strip()
            if t and name:
                groups.setdefault((t["event_ticker"], t["stat"], name), []).append((m, t))
        for (event, stat, player), pairs in groups.items():
            kick = fc.kickoff_for_event(event)
            if not kick or not R.due(kick[0], now):
                continue
            t = pairs[0][1]
            if (event, norm_name(player), stat) in seen:
                count("already_declared")
                continue
            past = history(norm_name(player), t["team"], t["game_date"])
            if len(past) < R.MIN_GAMES:
                count("fewer_than_3_games")
                continue
            mean = sum(r[stat] for r in past) / len(past)
            m = R.pick_strike([m for m, _ in pairs], mean)
            if m is None:
                count("no_strike")
                continue
            q = quote_fields(m, now)
            placed = datetime.fromisoformat(q["quote_ts_utc"]) if q["quote_ts_utc"] else (clock() if clock else datetime.now(timezone.utc))
            cancel = kick[0] - timedelta(minutes=R.CANCEL_MINUTES)
            if placed >= cancel:
                count("too_late")
                continue
            try:
                bid, ask = float(m.get("yes_bid_dollars")), float(m.get("yes_ask_dollars"))
            except (TypeError, ValueError):
                count("no_book")
                continue
            price = R.offer(bid, ask)
            if price is None:
                count("book_test_failed")
                continue
            try:                                           # kept for W185.2; the rule never reads it
                f = fc.forecast(m["ticker"], now)
                ours = f.p_yes if f is not None else None
            except Exception:  # noqa: BLE001
                ours = None
                count("our_price_failed")
            seen.add((event, norm_name(player), stat))
            made.append({"run_id": run_id, "ts_utc": now.isoformat(), "quote_ts_utc": q["quote_ts_utc"], "ticker": m["ticker"],
                         "event_ticker": event, "game_date": t["game_date"], "player": player, "stat": stat,
                         "strike": m["floor_strike"] + 0.5, "mean_before": round(mean, 3), "games_before": len(past),
                         "judged": stat in R.JUDGED, "side": "NO", "price": price, "yes_bid": bid, "yes_ask": ask,
                         "spread": round(ask - bid, 4), **book_fields(m), "our_p_yes": ours, "tip_utc": kick[0].isoformat(),
                         "tip_source": kick[1], "place_ts": placed.isoformat(), "cancel_ts": cancel.isoformat(),
                         "rule_version": R.rule_version(), "code_sha": sha, "orders": False, "kelly_fraction": 0})
    if made:
        ledger_dir.mkdir(parents=True, exist_ok=True)
        with path.open("a") as fh:
            fh.write("".join(json.dumps(o, sort_keys=True) + "\n" for o in made))
    counts["declared"] = len(made)
    counts["declared_judged"] = sum(o["judged"] for o in made)
    return counts


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default=str(ROOT / "data" / "raw" / "nba_props"))
    ap.add_argument("--ledger-dir", default=str(ROOT / "exp_output" / "PREGAME_SHADOW_EXP047"))
    ap.add_argument("--bands", default="", help="comma list of T1,T2,T3 (default: all in-window)")
    ap.add_argument("--no-refresh", action="store_true", help="use the stores as they are (no ESPN calls)")
    ap.add_argument("--now", help="ISO UTC override (testing only)")
    ap.add_argument("--c1", action="store_true", help="W125.4: also log EXP-047-C1 (lineup-cross) beside EXP-047; env PM_PROPS_C1=on does the same")
    ap.add_argument("--c2", action="store_true", help="W126.2: also log EXP-047-C2 (stat-specific absorption); env PM_PROPS_C2=on does the same")
    ap.add_argument("--dry-run", action="store_true", help="evaluate into a throwaway ledger dir")
    a = ap.parse_args(argv)
    # W142.2 / GG-2047: this runner has no order path (on_row=None below) and its cron does not source deploy/demo_fill.env, so the leaf-logging
    # switches would never reach its rows. Load ONLY the logging keys (the three leaf switches + PM_NBA_BOX_SOURCE, W143.4: refresh() below reads it); ARM_ORDERS / ARM_BOOK_CAPS / ... never enter this process.
    from prediction_market_bot.decision_trees.logging_switches import load_logging_switches
    switches = load_logging_switches()
    if switches:
        print(f"logging_switches: {switches}", flush=True)
    now = datetime.fromisoformat(a.now) if a.now else datetime.now(timezone.utc)
    if now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)
    raw = Path(a.raw)
    store, tips_path = raw / "box.json", raw / "tips.json"
    if not a.no_refresh:
        refresh(store, tips_path, now)
    if not store.exists():
        raise SystemExit(f"no box-score store at {store} -- run without --no-refresh once")
    raw_box = json.loads(store.read_text())      # read ONCE per run: every challenger below prices from this same parse (GG-2035)
    games, pl = F.parse_box(raw_box)
    from prediction_market_bot.nba_engine.who_plays import roster_rule   # W178.3 (GG-2181), PM_NBA_ROSTER_MOVED, default OFF
    fc = roster_rule(F.NBAEngineProps(games, pl, load_tips(tips_path)))
    ledger_dir = Path(a.ledger_dir)
    if a.dry_run:
        import tempfile
        ledger_dir = Path(tempfile.mkdtemp(prefix="nba_engprops_dry_"))
    ad = make_adapter()
    run_id = now.strftime("%Y%m%dT%H%M%SZ")
    row_extra = _row_extra(now, fc)

    res = run_once(forecaster=fc, cells=CELLS, list_markets=ad.list_series_markets_raw,
                   kickoff_for=lambda ev: fc.kickoff_for_event(ev), ledger_dir=ledger_dir, run_id=run_id,
                   now_utc=now, code_sha=code_sha(),
                   raw_filter=lambda m: F.parse_market_ticker(m.get("ticker", "")) is not None,
                   only_bands=({b.strip() for b in a.bands.split(",") if b.strip()} or None), on_row=None,
                   props_for=_props_supply(games, pl), row_extra_for=row_extra)
    print(f"run_id={run_id} ledger_dir={ledger_dir}")
    print("written:", dict(res["written"]))
    print("skipped:", dict(res["skipped"]))
    def _run_c1():      # default OFF; activation is an operator-dated proposal
        if not (a.c1 or os.environ.get("PM_PROPS_C1", "off").lower() == "on"):
            return
        from prediction_market_bot.pregame_shadow import nba_engine_props_c1_forecaster as C1
        fc1 = roster_rule(C1.NBAEnginePropsC1(games, pl, load_tips(tips_path), None))
        fc1.out_lookup = _c1_out_lookup(fc1)
        c1_dir = ledger_dir.parent / "PREGAME_SHADOW_EXP047_C1" if not a.dry_run else ledger_dir / "c1"
        r1 = run_once(forecaster=fc1, cells=CELLS, list_markets=ad.list_series_markets_raw,
                      kickoff_for=lambda ev: fc1.kickoff_for_event(ev), ledger_dir=c1_dir, run_id=run_id,
                      now_utc=now, code_sha=code_sha(),
                      raw_filter=lambda m: F.parse_market_ticker(m.get("ticker", "")) is not None,
                      only_bands=({b.strip() for b in a.bands.split(",") if b.strip()} or None), on_row=None,
                      props_for=_props_supply(games, pl), row_extra_for=row_extra)
        print(f"C1 ledger_dir={c1_dir} written:", dict(r1["written"]))
    def _run_c2():      # default ON (W127.1, shadow logging only); PM_PROPS_C2=off is the off-switch
        if not (a.c2 or os.environ.get("PM_PROPS_C2", "on").lower() != "off"):
            return
        from prediction_market_bot.pregame_shadow import nba_engine_props_c2_forecaster as C2
        fc2 = roster_rule(C2.NBAEnginePropsC2(games, pl, load_tips(tips_path), None, C2.parse_attempts(raw_box)))
        fc2.out_lookup = _c1_out_lookup(fc2)
        c2_dir = ledger_dir.parent / "PREGAME_SHADOW_EXP047_C2" if not a.dry_run else ledger_dir / "c2"
        r2 = run_once(forecaster=fc2, cells=CELLS, list_markets=ad.list_series_markets_raw,
                      kickoff_for=lambda ev: fc2.kickoff_for_event(ev), ledger_dir=c2_dir, run_id=run_id,
                      now_utc=now, code_sha=code_sha(),
                      raw_filter=lambda m: F.parse_market_ticker(m.get("ticker", "")) is not None,
                      only_bands=({b.strip() for b in a.bands.split(",") if b.strip()} or None), on_row=None,
                      props_for=_props_supply(games, pl), row_extra_for=row_extra)
        print(f"C2 ledger_dir={c2_dir} written:", dict(r2["written"]))
    def _run_s():      # default ON (W129.2, shadow logging only); PM_PROPS_SHRUNK=off is the off-switch
        if not (os.environ.get("PM_PROPS_SHRUNK", "on").lower() != "off"):
            return
        from prediction_market_bot.nba_engine import shrunk_means as SM
        from prediction_market_bot.pregame_shadow import nba_engine_props_c2_forecaster as C2
        from prediction_market_bot.pregame_shadow import nba_engine_props_shrunk_forecaster as SH
        prev_path = ROOT / "data" / "reference" / "nba_prev_season_2025_26.json"       # frozen 2025-26 totals by norm_name
        prev = json.loads(prev_path.read_text())["players"]
        fcs = roster_rule(SH.NBAEnginePropsShrunk(games, pl, load_tips(tips_path), None, C2.parse_attempts(raw_box),
                                                  prev=prev, league=SM.league_band_rates(prev)))
        fcs.out_lookup = _c1_out_lookup(fcs)
        s_dir = ledger_dir.parent / "PREGAME_SHADOW_EXP047_S" if not a.dry_run else ledger_dir / "shrunk"
        rs = run_once(forecaster=fcs, cells=CELLS, list_markets=ad.list_series_markets_raw,
                      kickoff_for=lambda ev: fcs.kickoff_for_event(ev), ledger_dir=s_dir, run_id=run_id,
                      now_utc=now, code_sha=code_sha(),
                      raw_filter=lambda m: F.parse_market_ticker(m.get("ticker", "")) is not None,
                      only_bands=({b.strip() for b in a.bands.split(",") if b.strip()} or None), on_row=None,
                      props_for=_props_supply(games, pl), row_extra_for=row_extra)
        print(f"S ledger_dir={s_dir} written:", dict(rs["written"]))
    def _run_pam5():      # W130.4 H-DEPTH-PAM-5 forward arm: S's p_yes + archetype cell in reasons; PM_PROPS_PAM5=off is the off-switch
        if not (os.environ.get("PM_PROPS_PAM5", "on").lower() != "off"):
            return
        from prediction_market_bot.nba_engine import shrunk_means as SM
        from prediction_market_bot.c1_signal_ingestion.nba_injury_reports import norm_name
        from prediction_market_bot.pregame_shadow import nba_engine_props_c2_forecaster as C2
        from prediction_market_bot.pregame_shadow import nba_engine_props_archetype_forecaster as AR
        prev = json.loads((ROOT / "data" / "reference" / "nba_prev_season_2025_26.json").read_text())["players"]  # ledger-read-ok: frozen reference table, not a ledger
        pit_root = ROOT / "qualitative_data" / "pam_pit"
        name_map = json.loads((pit_root / "nba" / "name_map.json").read_text()) if (pit_root / "nba" / "name_map.json").exists() else {}  # ledger-read-ok: PAM name map, a small reference file
        pit_counts: dict = {}
        pit_lookup = AR.make_pit_lookup(pit_root, name_map, norm_name, pit_counts)   # W132.3: point in time, counted
        fca = roster_rule(AR.NBAEnginePropsArchetype(games, pl, load_tips(tips_path), None, C2.parse_attempts(raw_box),
                                                     prev=prev, league=SM.league_band_rates(prev), lookup=pit_lookup))
        fca.out_lookup = _c1_out_lookup(fca)
        a_dir = ledger_dir.parent / "PREGAME_SHADOW_EXP047_PAM5" if not a.dry_run else ledger_dir / "pam5"
        ra = run_once(forecaster=fca, cells=CELLS, list_markets=ad.list_series_markets_raw,
                      kickoff_for=lambda ev: fca.kickoff_for_event(ev), ledger_dir=a_dir, run_id=run_id,
                      now_utc=now, code_sha=code_sha(),
                      raw_filter=lambda m: F.parse_market_ticker(m.get("ticker", "")) is not None,
                      only_bands=({b.strip() for b in a.bands.split(",") if b.strip()} or None), on_row=None,
                      props_for=_props_supply(games, pl), row_extra_for=row_extra)
        print(f"PAM5 ledger_dir={a_dir} written:", dict(ra["written"]))
        pc = fca.row_counts
        n_rows = pc["player_classified"] + pc["player_unclassified"]
        print(f"PAM5 archetype: records_loaded={'yes' if (pit_root / 'nba' / 'records.jsonl').exists() else 'NO'} "
              f"rows_classified={pc['player_classified']} rows_unclassified={pc['player_unclassified']} "
              f"classified_share={(pc['player_classified'] / n_rows if n_rows else float('nan')):.3f} "
              f"lookups={dict(pit_counts)}")
    def _run_v2():      # W180.1: the v2 price on tonight's minutes, logged beside the others. PM_NBA_PROPS_V2, default OFF
        from prediction_market_bot.nba_engine import props_v2
        if not props_v2.enabled():
            return
        from prediction_market_bot.board_draws.box_sources import tonight_news
        from prediction_market_bot.c1_signal_ingestion.nba_injury_reports import InjurySnapshots
        from prediction_market_bot.pregame_shadow import nba_engine_props_v2_forecaster as V2
        snaps = InjurySnapshots(ROOT / "data" / "raw" / "nba_injury")

        def feeds(rec, as_of):
            t = tonight_news(rec, snaps, as_of)
            return t["official"], t["lineup"]
        fcv = V2.NBAEnginePropsV2(raw_box, load_tips(tips_path), feeds)
        v_dir = ledger_dir.parent / "PREGAME_SHADOW_EXP047_V2" if not a.dry_run else ledger_dir / "v2"
        rv = run_once(forecaster=fcv, cells=CELLS, list_markets=ad.list_series_markets_raw,
                      kickoff_for=lambda ev: fc.kickoff_for_event(ev), ledger_dir=v_dir, run_id=run_id,
                      now_utc=now, code_sha=code_sha(),
                      raw_filter=lambda m: F.parse_market_ticker(m.get("ticker", "")) is not None,
                      only_bands=({b.strip() for b in a.bands.split(",") if b.strip()} or None), on_row=None,
                      props_for=_props_supply(games, pl),
                      row_extra_for=lambda t: {**(row_extra(t) if row_extra else {}), **fcv.row_note(t)})
        print(f"V2 ledger_dir={v_dir} written:", dict(rv["written"]))
        why: dict = {}
        for reason in fcv.skips.values():
            why[reason] = why.get(reason, 0) + 1
        print("V2 unpriced by reason:", why)
    def _run_rest():      # W185.1 EXP-NBAREST-001 declared orders. PM_RESTING_ARM, default OFF. No order is sent
        from prediction_market_bot.decision_trees.arm_costs import resting as R
        if not R.enabled():
            return
        r_dir = ledger_dir.parent / "PREGAME_SHADOW_NBAREST" if not a.dry_run else ledger_dir / "nbarest"
        print(f"REST ledger_dir={r_dir}", declare_resting(fc=fc, pl=pl, list_markets=ad.list_series_markets_raw,
                                                          ledger_dir=r_dir, run_id=run_id, now=now, sha=code_sha(),
                                                          clock=(lambda: now) if a.now else None))
    failures = []
    for name, fn in (("REST", _run_rest), ("C1", _run_c1), ("C2", _run_c2), ("S", _run_s), ("PAM5", _run_pam5), ("V2", _run_v2)):
        try:        # W139.1 / GG-2035: one challenger raising must not silence the ones after it (C2 took S and PAM5 down with it)
            fn()
        except Exception:  # noqa: BLE001
            failures.append(name)
            import traceback
            print(f"CHALLENGER_FAILED {name} run_id={run_id}\n{traceback.format_exc()}", flush=True)
    if failures:
        print(f"challengers failed: {','.join(failures)} (EXP-047 main rows above were written)", flush=True)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
