"""W160.1 item 6: the ONE challenger runner. Default OFF (PM_BOARD_CHALLENGER=on to run); installs nothing, schedules nothing.

Reads the tail of a shadow ledger (``--rows``, bounded), loads each game's GameDraws from the store the sport engines write
(``--draws-root``, board_draws/store.py), and appends one ledger row per shadow row to exp_output/BOARD_CHALLENGER/ (board_draws/challenger.py).
Orders nothing, sizes nothing (Kelly 0). Memory: one GameDraws in hand at a time per distinct game, rows streamed from the tail.
Usage: PM_BOARD_CHALLENGER=on python3 scripts/run_board_challenger.py --rows LEDGER.jsonl --draws-root DIR [--tail 500] [--out PATH]

W161.3: ``--board --sport nba|nhl|nfl`` logs a row for EVERY open ticker of the slate the ticker grammar prices (serving_p None; families with no serving
price at all, the fast lane), from the public Kalshi open-market list (``--markets FILE`` for a saved list), capped per run (``challenger.MAX_BOARD_ROWS``).
When 161.2's ``board_draws.quotes`` / ``anchor`` are on the tree the draws are anchored to the quotes at decision time (``--no-anchor`` skips);
until then the v2 anchor fields are None and the engine route is on the raw engine p (flagged ``raw_engine``). Prints one JSON summary line.

W166.1: with ``PM_BOARD_PROP_SHAPES=on`` (default OFF) every player-prop row is also priced by its (sport, stat) route in ``board_draws/prop_shapes.py`` and carries
``prop_shape`` / ``prop_shape_evidence`` / ``prop_shape_route`` / ``prop_shape_status`` / ``prop_shape_p``; the summary line adds ``prop_rows``, the count of prop rows
by ``sport|stat|shape|route`` (the shape that actually priced; a fallback shows its generic), and ``prop_status``.
"""
from __future__ import annotations

import argparse
import json
import os
import resource
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.append(str(ROOT / "scripts"))

from run_board_engines import GAME_FAMILIES, MARGIN_SPORTS, PERIODS, board_series, low_mem  # noqa: E402,F401  (stdlib only)

low_mem()                                                  # W182.6: before any pyarrow import

from prediction_market_bot import io_jsonl  # noqa: E402
from prediction_market_bot.board_draws import challenger as C  # noqa: E402
from prediction_market_bot.board_draws import prop_shapes as PS  # noqa: E402
from prediction_market_bot.board_draws import store  # noqa: E402
from prediction_market_bot.decision_trees import leaf_map as lm  # noqa: E402
from prediction_market_bot.decision_trees import ride  # noqa: E402
from prediction_market_bot.decision_trees.router import Evidence  # noqa: E402
from prediction_market_bot.decision_trees.shadow_route import tier_for_hours  # noqa: E402


PREV_TAIL = 3 * C.MAX_BOARD_ROWS              # last rows of our own ledger read for the previous mid (momentum)


def previous_mids(ledger: str, tickers: set) -> dict:
    """ticker -> the mid of its newest earlier row in our own ledger (W180.6, momentum's side). A missing ledger = no previous quote."""
    out: dict = {}
    if not os.path.exists(ledger):
        return out
    for line in io_jsonl.ledger_tail_lines(ledger, PREV_TAIL):
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if r.get("ticker") in tickers and r.get("mid") is not None:
            out[r["ticker"]] = r["mid"]
    return out


KALSHI = "https://api.elections.kalshi.com/trade-api/v2"
RETRY_WAITS_S = (1.0, 2.0, 4.0, 8.0)     # W185.4, per request
RETRY_BUDGET_S = 300.0                   # per run, waits and hung requests together; past it each series is asked once (step timeout 900 s)


def fetch_board_markets(sport: str, game_keys: set, http_get=None, stats: dict = None, sleep=time.sleep) -> list:
    """Open markets of the priced series whose game is in ``game_keys`` -> compact dicts (ticker, event_ticker, yes_bid, yes_ask), paged, only the slate's games kept.
    W185.4 (GG-2208): a 429 or a server error is waited out and asked again; ``stats`` gets the series asked for, listed and lost."""
    import urllib.parse
    import urllib.request
    from prediction_market_bot.board_draws import legs as L

    def get(url):
        req = urllib.request.Request(url, headers={"User-Agent": "research-client"})
        return json.load(urllib.request.urlopen(req, timeout=60))
    http_get = http_get or get
    waited = [0.0]
    down = []                                # set when the budget is spent on a dead connection: the rest is lost unasked, so the count still gets written

    def ask(url):
        for n in range(len(RETRY_WAITS_S) + 1):
            began = time.monotonic()
            try:
                return http_get(url)
            except Exception as e:  # noqa: BLE001
                waited[0] += time.monotonic() - began
                code = getattr(e, "code", None)
                passing = code == 429 or code is None or code >= 500      # no code: a dropped or timed-out connection
                if not passing or n == len(RETRY_WAITS_S) or waited[0] >= RETRY_BUDGET_S:
                    if code is None and waited[0] >= RETRY_BUDGET_S:
                        down.append(url)
                    raise
                after = str((getattr(e, "headers", None) or {}).get("Retry-After") or "")
                pause = max(RETRY_WAITS_S[n], min(float(after), 30.0) if after.isdigit() else 0.0)
                sleep(pause)
                waited[0] += pause

    out, series, lost = [], board_series(sport), {}
    for ser in series:
        if down:
            lost[ser] = "not_asked_outage"
            continue
        cur = ""
        for _ in range(30):
            q = {"status": "open", "series_ticker": ser, "limit": 1000, **({"cursor": cur} if cur else {})}
            try:
                d = ask(KALSHI + "/markets?" + urllib.parse.urlencode(q))
            except Exception as e:  # noqa: BLE001  (a lost series is counted and alarmed below, never a stop)
                lost[ser] = str(getattr(e, "code", None) or type(e).__name__)
                break
            for m in d.get("markets", []):
                if L.parse_ticker(m["ticker"]).game_key in game_keys:
                    f = lambda k: (float(m[k]) if m.get(k) not in (None, "") else None)  # noqa: E731
                    out.append({"ticker": m["ticker"], "event_ticker": m.get("event_ticker"), "yes_bid": f("yes_bid_dollars"), "yes_ask": f("yes_ask_dollars")})
            cur = d.get("cursor") or ""
            if not cur:
                break
    if stats is not None:
        stats.update(asked=len(series), got=len(series) - len(lost), lost=lost)
    return out


def make_anchor_fn(quote_root: str):
    """161.2's anchor wired as ``anchor_fn(draws, game_key, decision_ts)``; None while ``board_draws.quotes`` / ``anchor`` are not on this tree."""
    try:
        from prediction_market_bot.board_draws import anchor as A, quotes as Q
    except ImportError:
        return None

    def fn(draws, game_key, decision_ts):
        tickers = fn.tickers_by_game.get(game_key, [])
        quotes = Q.quotes_at(tickers, decision_ts, max_age_s=2700, root=fn.root)
        return A.anchor(draws, quotes, decision_ts=decision_ts, ess_floor=0.1 * draws.n, max_age_s=2700)
    fn.tickers_by_game, fn.root = {}, quote_root      # main() may point root at the slate's own copy (W182.6)
    return fn


def make_quotes_for(anchor_fn, quote_root: str):
    """``quotes_for(game_key, decision_ts)`` for the prop-shape hook: the archive book of every board ticker of that game (the tickers the anchor reads), read
    once per (game, ts). [] when there is no anchor wiring on this tree (the shape rows then say ``no_two_sided_main_rung``)."""
    memo: dict = {}

    def fn(game_key, decision_ts):
        if anchor_fn is None:
            return []
        k = (game_key, decision_ts)
        if k not in memo:
            memo.clear()
            from prediction_market_bot.board_draws import quotes as Q
            memo[k] = Q.quotes_at(anchor_fn.tickers_by_game.get(game_key, []), decision_ts, max_age_s=2700, root=quote_root)
        return memo[k]
    return fn


def slate_price_root(quote_root: str, decision_ts: str, tickers: set, into: str) -> str:
    """W182.6 (PM_BOARD_LOW_MEM): copy the rows of ``tickers`` from the price-archive day files the anchor can read into ``into``, one line at a time,
    and return it. ``quotes._load_day`` holds every sport's rows of a whole day; a run only ever asks for its own slate's tickers."""
    from prediction_market_bot.board_draws import quotes as Q
    t = Q.parse_ts(decision_ts)
    for day in Q._days(t - 2700, t):
        name = f"prices_{day}.jsonl"
        try:
            src = io_jsonl.open_jsonl(os.path.join(quote_root, name))
        except FileNotFoundError:
            continue
        with src, open(os.path.join(into, name), "w") as dst:  # ledger-read-ok: streamed line by line
            for line in src:
                if not Q._SPORTS_SERIES.search(line[:140]):
                    continue
                try:
                    keep = json.loads(line).get("ticker") in tickers
                except (ValueError, AttributeError):
                    continue
                if keep:
                    dst.write(line)
    return into


def prop_report(out: list) -> dict:
    """{"prop_rows": {"sport|stat|shape|route": n}, "prop_status": {status: n}} over the ledger rows this run wrote (rows with a shape column only)."""
    from collections import Counter
    rows, st = Counter(), Counter()
    for r in out:
        if r.get("error") or r.get("prop_shape_status") is None:
            continue
        lg = r.get("leg") or {}
        rows["|".join(str(x) for x in (r.get("sport"), lg.get("stat"), r.get("prop_shape"), r.get("prop_shape_route")))] += 1
        st[r["prop_shape_status"]] += 1
    return {"prop_rows": dict(sorted(rows.items())), "prop_status": dict(sorted(st.items()))}


def player_report(out: list) -> dict:
    """W175.1: player rows by stat (rows, engine priced, shape priced) and the players the engine missed, by name and reason."""
    from collections import Counter
    by: dict = {}
    missed: dict = {}
    for r in out:
        lg = r.get("leg") or {}
        if r.get("error") or lg.get("kind") != "player":
            continue
        c = by.setdefault(str(lg.get("stat")), Counter())
        c["rows"] += 1
        c["engine_priced"] += r.get("engine_p") is not None
        c["shape_priced"] += r.get("prop_shape_p") is not None
        if r.get("engine_p") is None:
            missed.setdefault(str(r.get("engine_unpriced_reason")), {}).setdefault(str(lg.get("player")), Counter())[str(lg.get("stat"))] += 1
    return {"player_stats": {k: dict(v) for k, v in sorted(by.items())},
            "players_missed": {k: {n: dict(c) for n, c in sorted(v.items())} for k, v in sorted(missed.items())}}


def _rss_mb() -> float:
    r = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return round(r / 1e6 if sys.platform == "darwin" else r / 1e3, 1)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", help="shadow ledger (shadow mode)")
    ap.add_argument("--draws-root", required=True)
    ap.add_argument("--tail", type=int, default=500)
    ap.add_argument("--out", default=str(ROOT / C.LEDGER))
    ap.add_argument("--board", action="store_true", help="board mode: a row for every priced open ticker of the slate, serving_p None")
    ap.add_argument("--sport", choices=("nba", "nhl", "nfl", "mlb"), help="board mode: the sport whose stored draws define the slate")
    ap.add_argument("--markets", help="board mode: JSON list of open markets (ticker, event_ticker, yes_bid, yes_ask); default fetches Kalshi public")
    ap.add_argument("--save-markets", help="write the open-market list this run priced (W184.2)")
    ap.add_argument("--max-rows", type=int, default=C.MAX_BOARD_ROWS)
    ap.add_argument("--no-anchor", action="store_true")
    ap.add_argument("--now", help="replay only: ISO UTC time the rows are built as (default: the clock)")
    ap.add_argument("--switches", default="", help="W184.2 second pass only: written into every row as bundle_switches")
    ap.add_argument("--quote-root", default=str(ROOT / "exp_output" / "PRICE_ARCHIVE"))
    a = ap.parse_args(argv)
    if not C.enabled():
        print(f"{C.SWITCH} is not 'on': nothing read, nothing written.")
        return 0
    t0 = time.time()
    clock = datetime.fromisoformat(a.now.replace("Z", "+00:00")) if a.now else datetime.now(timezone.utc)
    now_iso = clock.strftime("%Y-%m-%dT%H:%M:%SZ")
    cache: dict = {}

    def draws_for(gk):
        if gk not in cache:
            cache.clear()                                   # one game in hand at a time
            cache[gk] = store.load(a.draws_root, gk)
        return cache[gk]

    anchor_fn = None if a.no_anchor else make_anchor_fn(a.quote_root)
    stats: dict = {}
    series = {}
    if a.board:
        if not a.sport:
            ap.error("--board needs --sport")
        sdir = os.path.join(a.draws_root, a.sport)
        keys = {f"{a.sport}:{f[:-4]}" for f in (os.listdir(sdir) if os.path.isdir(sdir) else []) if f.endswith(".npz") and not f.endswith(".tmp.npz")}
        mk = json.load(open(a.markets)) if a.markets else fetch_board_markets(a.sport, keys, stats=series)  # ledger-read-ok: saved open-market list (a few thousand compact dicts), not a ledger
        if a.save_markets:                          # W184.2: the second price reads this list, so both price the same markets
            with open(a.save_markets, "w") as f:
                json.dump(mk, f)
        seen, kept, no_draws = len(mk), [], {}              # W175.1: a market of a game with no draws is a counted reason, not a silent drop
        for m in mk:
            gk = C.L.parse_ticker(m.get("ticker") or m.get("market_ticker")).game_key
            if gk in keys:
                kept.append(m)
            else:
                no_draws[str(gk)] = no_draws.get(str(gk), 0) + 1
        mk = kept
        hz = {}                                              # W166.5: horizon from the tip the producer stamped in the draws (None when a sport does not stamp one)
        now_dt = clock
        for gk in sorted(keys):
            d = store.load(a.draws_root, gk)
            tip = (d.inputs_stamp or {}).get("tip_utc") if d is not None else None
            if tip:
                hz[gk] = (datetime.fromisoformat(str(tip).replace("Z", "+00:00")) - now_dt).total_seconds() / 3600
            del d
        for m in mk:
            gk = C.L.parse_ticker(m.get("ticker") or m.get("market_ticker")).game_key
            if gk in hz and m.get("horizon_hours_to_start") is None:
                m["horizon_hours_to_start"] = hz[gk]
        rows, stats = C.board_rows(mk, max_rows=a.max_rows)
        stats.update(markets_seen=seen, no_draws_markets=sum(no_draws.values()), no_draws_games=dict(sorted(no_draws.items())))
        if anchor_fn is not None:
            for r in rows:
                anchor_fn.tickers_by_game.setdefault(C.L.parse_ticker(r["market_ticker"]).game_key, []).append(r["market_ticker"])
        tier_for, source = (lambda r: tier_for_hours(r.get("horizon_hours_to_start"))), "board"
    else:
        if not a.rows:
            ap.error("shadow mode needs --rows")
        rows = [json.loads(l) for l in io_jsonl.ledger_tail_lines(a.rows, a.tail) if l.strip()]
        tier_for, source = (lambda r: tier_for_hours(r.get("horizon_hours_to_start"))), "shadow"
    rows.sort(key=lambda r: str(r.get("event_ticker")))      # same game together, so the one-game cache hits
    ev = Evidence(ride=ride.load(), leaf_map=lm.default_map())
    slate_dir = None
    if a.board and anchor_fn is not None and low_mem():     # W182.6: this slate's quotes only, not every sport's whole day
        slate_dir = tempfile.TemporaryDirectory(prefix="board_quotes_")
        a.quote_root = slate_price_root(a.quote_root, now_iso, {r["market_ticker"] for r in rows}, slate_dir.name)
        anchor_fn.root = a.quote_root
    prop_shape_fn = None
    if PS.enabled():
        prop_shape_fn = PS.prop_shape_fn_from(make_quotes_for(anchor_fn, a.quote_root))
    prev = previous_mids(a.out, {r.get("market_ticker") for r in rows})
    append = C.append_jsonl(a.out)
    if a.switches:                                  # W184.2: every saved price of the second pass names its switches
        write, append = append, lambda row: write(dict(row, bundle_switches=a.switches))
    out = C.run(rows, draws_for, ev, tier_for=tier_for, now_iso=now_iso, append=append, anchor_fn=anchor_fn, row_source=source,
                prop_shape_fn=prop_shape_fn, quote_prev_for=lambda r: prev.get(r["market_ticker"]))
    if slate_dir is not None:
        slate_dir.cleanup()
    ok = [r for r in out if not r.get("error")]
    print(json.dumps({"event": "BOARD_CHALLENGER_RUN", "mode": source, "sport": a.sport, "rows": len(out), "errors": len(out) - len(ok), "out": a.out,
                      "engine_priced": sum(1 for r in ok if r.get("engine_p") is not None),
                      "anchored": sum(1 for r in ok if r.get("anchored_p") is not None), "raw_engine_route": sum(1 for r in ok if r.get("engine_route_basis") == "raw_engine"),
                      "anchor": "none" if anchor_fn is None else "board_draws.anchor", "board": stats,
                      "series": series,
                      "prop_shapes": "on" if prop_shape_fn is not None else "off", **prop_report(out), **player_report(out), "seconds": round(time.time() - t0, 1),
                      "peak_rss_mb": _rss_mb()}, sort_keys=True, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
