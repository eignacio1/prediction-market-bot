#!/usr/bin/env python3
"""W129.7 -- NHL in-play SHADOW logger for the T4NHL-ARITH cells. Evaluate-and-log only: imports no order code.

One pass per invocation (cron runs it every 2 minutes in the game window; it exits at once when none are):
  live games (NHL /score/now) -> play-by-play state with measured latency -> staleness gate -> pre-game goal rates
  -> in-play price per open Kalshi market of that game -> one JSONL row per market in
  data/shadow/nhl_inplay/<MARKET_TYPE>_T4NHL-ARITH.jsonl.
  W143.3 (EXP-NHLINPLAY-002): a row whose state is in the T5 window (period 3, regulation, <= 5.0 min left) is ALSO written, as a
  tagged copy (band "T5"), to <MARKET_TYPE>_T5.jsonl. The ARITH file is written first and exactly as before; the copy is append-only
  and never touches it. Same price, same quote, same pass: T5 is a judged slice, not a second model.

  W146.3 (EXP-NHLINPLAY-003): with PM_NHL_INPLAY_FLOW on (pre-committed, OFF), each priced row ALSO yields a T4NHL-FLOW row (the mid's move
  over the last 10 min beyond ARITH's own price change, shrunk, capped; c3_forecasting/nhl_inplay_flow.py) in <MARKET_TYPE>_T4NHL-FLOW.jsonl.
  No lookback sample = no FLOW row (never an identity copy). The ARITH and T5 files are written first and are untouched by it. Its
  lookback history is its own bounded state file (_flow_history.json), never a ledger read.

OFF unless PM_NHL_INPLAY is 1/on/true. No orders, kelly 0, no kelly import. DATA RULE: NHL data is fetched, never used to
train a model (Content-Signal ai-train=no).

  --health   one line OK|IDLE|FAIL for logs/health.log: FAIL = a pass in the last 24h saw a live game with a priceable
             market and wrote no row for longer than the write-recency limit.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Optional

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from prediction_market_bot.c1_signal_ingestion import nhl_ingest as ni  # noqa: E402
from prediction_market_bot.c1_signal_ingestion import nhl_live as nl  # noqa: E402
from prediction_market_bot.c3_forecasting import nhl_inplay as ip  # noqa: E402
from prediction_market_bot.c3_forecasting import nhl_inplay_flow as nf  # noqa: E402
from prediction_market_bot.c3_forecasting.nhl_pregame import MARKET_TYPE, parse_ticker  # noqa: E402
from prediction_market_bot.decision_trees import game_path  # noqa: E402

KALSHI = "https://api.elections.kalshi.com/trade-api/v2"
SERIES = {"KXNHLGAME": "NHL_MONEYLINE", "KXNHLSPREAD": "NHL_PUCK_LINE", "KXNHLTOTAL": "NHL_GAME_TOTAL"}
BAND = "T4NHL-ARITH"
T5_BAND = "T5"
T5_MAX_MIN_LEFT = 5.0   # EXP-NHLINPLAY-002: T5 = final 5 minutes of regulation (EXECUTION_BANDS "final 2-5 minutes", upper edge)
SHADOW_DIR = Path("data/shadow/nhl_inplay")
PASS_LOG = "pass_log.jsonl"
STATE_FILE = "_last_state.json"
ENV_FLAG = "PM_NHL_INPLAY"


def enabled(env=os.environ) -> bool:
    return str(env.get(ENV_FLAG, "")).strip().lower() in ("1", "on", "true", "yes")


def quote(m: dict) -> Optional[tuple[float, float]]:
    try:
        b, a = float(m["yes_bid_dollars"]), float(m["yes_ask_dollars"])
    except (KeyError, TypeError, ValueError):
        return None
    return (b, a) if 0.0 < b < a < 1.0 else None


def fetch_open_markets(series: str, th: ni.Throttle, opener=None) -> list[dict]:
    out, cur = [], ""
    while True:
        d = ni.http_get_json(f"{KALSHI}/markets?series_ticker={series}&status=open&limit=200" + (f"&cursor={cur}" if cur else ""),
                             th, opener=opener)
        out.extend(d.get("markets", []))
        cur = d.get("cursor") or ""
        if not cur:
            return out


def make_row(market: dict, info: dict, p_yes: float, state: dict, lam: tuple[float, float], run_id: str,
             quote_ts: datetime, now: datetime, code_sha: str) -> Optional[dict]:
    q = quote(market)
    if q is None:
        return None
    bid, ask = q
    return {
        "run_id": run_id, "ts_utc": now.isoformat(), "sport": "NHL", "market_type": MARKET_TYPE[info["series"]],
        "band": BAND, "event_ticker": market["event_ticker"], "market_ticker": market["ticker"],
        "p_yes": p_yes, "yes_bid": bid, "yes_ask": ask, "mid": (bid + ask) / 2.0, "half_spread": (ask - bid) / 2.0,
        "lam_h": lam[0], "lam_a": lam[1], "game_id": state["game_id"],
        "score_h": state["score_h"], "score_a": state["score_a"], "period": state["period"],
        "minutes_left_reg": state["minutes_left_reg"], "strength": state["strength"], "empty_net": state["empty_net"],
        "pp_secs_left": state.get("pp_secs_left"), "sog_h": state.get("sog_h"), "sog_a": state.get("sog_a"),
        "last_event_id": state.get("last_event_id"), "state_fetched_at_utc": state["fetched_at_utc"],
        "feed_latency_ms": state["latency_ms"], "quote_fetched_at_utc": quote_ts.isoformat(),
        "state_to_quote_s": round((quote_ts - datetime.fromisoformat(state["fetched_at_utc"])).total_seconds(), 3),
        "code_sha": code_sha,
    }


def in_t5_window(row: dict) -> bool:
    """T5 = regulation period 3 with 0 < minutes_left_reg <= 5.0 (OT / SO never reach here: the pricer abstains)."""
    ml = row.get("minutes_left_reg")
    return row.get("period") == 3 and ml is not None and 0.0 < ml <= T5_MAX_MIN_LEFT


def t5_row(row: dict) -> dict:
    """Tagged copy of an ARITH row for the T5 cell. Adds keys, changes only `band`; the source row is not mutated."""
    return {**row, "band": T5_BAND, "t5_window_max_min_left": T5_MAX_MIN_LEFT, "t5_source_band": row["band"]}


def with_ours(rows: list[dict], prev: dict) -> list[dict]:
    """Block 189.3: each row as written, plus ``game_decision`` when PM_GAME_PATH names inplay. The rows passed in are not changed."""
    out = []
    for r in rows:
        before = prev.get(str(r["game_id"]))
        score = None if not before else (before.get("score_h"), before.get("score_a"))
        out.append({**r, **game_path.decide(r, {"score_before": score})})
    return out


def append_rows(rows: list[dict], root: Path) -> int:
    n = 0
    root.mkdir(parents=True, exist_ok=True)
    for r in rows:
        with (root / f"{r['market_type']}_{r['band']}.jsonl").open("a") as f:
            f.write(json.dumps(r, sort_keys=True) + "\n")
        n += 1
    return n


def _git_sha() -> str:
    import subprocess
    try:
        return subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, text=True).strip()
    except Exception:
        return "unknown"


def load_prev(root: Path) -> dict:
    p = root / STATE_FILE
    try:
        return json.loads(p.read_text()) if p.exists() else {}
    except Exception:
        return {}


def flow_rows(rows: list[dict], history: dict, now_ts: float, skip) -> list[dict]:
    """W146.3: the T4NHL-FLOW rows for this pass's ARITH rows. A row with no usable lookback sample yields none (counted, not faked)."""
    out = []
    for r in rows:
        fp = nf.flow_price(r["p_yes"], r["mid"], history.get(r["market_ticker"], []), now_ts)
        if fp is None:
            skip("flow_no_history")
            continue
        out.append({**r, "band": nf.BAND, "mode": "flow", "experiment": nf.EXPERIMENT, **fp})
    return out


def run_pass(root: Path, now: datetime, fcst: Any, th_nhl: ni.Throttle, th_k: ni.Throttle, opener_nhl=None,
             opener_k=None, run_id: Optional[str] = None, flow: Optional[bool] = None) -> dict:
    run_id = run_id or f"INPLAY-{now:%Y%m%dT%H%M}-{uuid.uuid4().hex[:4]}"
    flow = nf.enabled(os.environ) if flow is None else flow
    live = nl.list_live_game_ids(th_nhl, opener=opener_nhl)
    summary: dict = {"run_id": run_id, "ts_utc": now.isoformat(), "live_games": len(live), "rows": 0, "skips": {}}

    def skip(k: str) -> None:
        summary["skips"][k] = summary["skips"].get(k, 0) + 1

    prev_all = load_prev(root)
    last_row = prev_all.get("_last_row_utc")
    last_row_dt = datetime.fromisoformat(last_row) if last_row else None
    priceable = 0
    sha = _git_sha()
    if live:
        markets: dict[str, list[dict]] = {}
        for s in SERIES:
            for m in fetch_open_markets(s, th_k, opener_k):
                markets.setdefault(m["event_ticker"], []).append(m)
        quote_ts = nl.utcnow() if opener_k is None else now
        new_state: dict = {}
        by_gid: dict[int, list[tuple[dict, dict]]] = {}
        for ev, ms in markets.items():
            for m in ms:
                info = parse_ticker(m["ticker"])
                g = fcst._game(info) if info else None
                if g is not None and int(g["game_id"]) in live:
                    by_gid.setdefault(int(g["game_id"]), []).append((m, info))
        rows: list[dict] = []
        for gid in live:
            try:
                st = nl.fetch_state(gid, th_nhl, opener=opener_nhl, clock=(lambda: now) if opener_nhl else nl.utcnow)
            except Exception:
                skip("feed_error")
                continue
            why = nl.staleness(st, prev_all.get(str(gid)), now if opener_nhl else nl.utcnow())
            if why:
                skip(why)
                continue
            new_state[str(gid)] = st
            mk = by_gid.get(gid)
            if not mk:
                skip("no_open_market_for_game")
                continue
            try:
                game = fcst._game(dict(mk[0][1]))
                start = datetime.fromisoformat(game["start_time_utc"].replace("Z", "+00:00"))
                _l, lh, la = fcst.model.raw_ladder(fcst.feature_row(game, start))
            except Exception:
                skip("no_pregame_rates")
                continue
            for m, info in mk:
                priced = ip.price_ticker(m["ticker"], lh, la, st)
                if priced is None:
                    skip("not_priced")
                    continue
                priceable += 1
                row = make_row(m, info, priced[0], st, (lh, la), run_id, quote_ts, now, sha)
                if row is None:
                    skip("one_sided_book")
                    continue
                rows.append(row)
        summary["rows"] = append_rows(with_ours(rows, prev_all), root)
        summary["t5_rows"] = append_rows(with_ours([t5_row(r) for r in rows if in_t5_window(r)], prev_all), root)   # W143.3: after ARITH, own files
        if flow:   # W146.3: after ARITH and T5, own files, own bounded state; nothing above is read or changed by it
            now_ts = now.timestamp()
            hist = nf.prune(nf.load_history(root), now_ts)
            summary["flow_rows"] = append_rows(flow_rows(rows, hist, now_ts, skip), root)
            for r in rows:
                nf.record(hist, r["market_ticker"], now_ts, r["mid"], r["p_yes"])
            summary["flow_hist_tickers"], summary["flow_hist_bytes"] = len(hist), nf.save_history(root, hist)
        if summary["rows"]:
            last_row_dt = now
        new_state["_last_row_utc"] = last_row_dt.isoformat() if last_row_dt else None
        root.mkdir(parents=True, exist_ok=True)
        (root / STATE_FILE).write_text(json.dumps({**prev_all, **new_state}, sort_keys=True))
    status, detail = nl.write_recency(live if priceable else [], last_row_dt, now)
    summary["recency"], summary["recency_detail"], summary["priceable_markets"] = status, detail, priceable
    root.mkdir(parents=True, exist_ok=True)
    with (root / PASS_LOG).open("a") as f:
        f.write(json.dumps(summary, sort_keys=True) + "\n")
    return summary


def health(root: Path, now: datetime) -> tuple[str, str]:
    p = root / PASS_LOG
    if not p.exists():
        return "IDLE", "no in-play pass logged yet"
    cut = now - timedelta(hours=24)
    from prediction_market_bot.io_jsonl import iter_lines   # W138.5: stream; only the last 24 h of passes is kept
    recent = []
    for l in iter_lines(p):
        if l.strip():
            x = json.loads(l)
            if datetime.fromisoformat(x["ts_utc"]) >= cut:
                recent.append(x)
    bad = [x for x in recent if x.get("recency") == "FAIL"]
    if bad:
        return "FAIL", f"{len(bad)} pass(es) in 24h with a live game and no row: last {bad[-1]['ts_utc']} ({bad[-1]['recency_detail']})"
    live = [x for x in recent if x.get("live_games")]
    rows = sum(x.get("rows", 0) for x in recent)
    return ("OK", f"{len(recent)} passes, {len(live)} with live games, {rows} rows in 24h") if live else \
           ("IDLE", f"{len(recent)} passes in 24h, no live games")


def build_forecaster(now: datetime):
    from prediction_market_bot.c2_feature_store.nhl_features import NhlFeatureStore
    from prediction_market_bot.c3_forecasting.nhl_pregame import NhlPregameForecaster, load_model
    model, sha = load_model()
    cur = now.year - (1 if now.month < 8 else 0)
    sched = ni.load_schedule(cur) + ni.load_schedule(cur - 1)
    return NhlPregameForecaster(model, sha, NhlFeatureStore(ni.load_games()), sched)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(SHADOW_DIR))
    ap.add_argument("--health", action="store_true")
    a = ap.parse_args(argv)
    now = datetime.now(timezone.utc)
    root = Path(a.root)
    if a.health:
        st, detail = health(root, now)
        print(f"{st}: nhl_inplay {detail}")
        return 0
    if not enabled():
        print(f"{ENV_FLAG} is off: nothing fetched, nothing written")
        return 0
    s = run_pass(root, now, build_forecaster(now), ni.Throttle(1.0), ni.Throttle(1.0))
    print(json.dumps(s, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
