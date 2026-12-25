"""W133.4: NFL same-game COMBO shadow writer (pot-of-gold arm). EVALUATE-AND-LOG ONLY. Off unless PM_NFL_COMBO_SHADOW=on.

Read-only Kalshi list (open multivariate combos), filtered WHILE paging to NFL same-game combos (the full list is ~80,000 market dicts,
issue #617 / GG-2014: never hold it). Each kept combo is priced EXACTLY from the NFL engine's joint (margin, total) board
(``nfl_engine.combo_price``; main lines from the nflverse schedule row of that game) and one row per combo per run is appended to
exp_output/COMBO_SHADOW/NFL_SAME_GAME_COMBO.jsonl: combo id, legs, model p, market p, edge after fees, the arm the tree would pick.
Unsupported legs are logged "unpriced: <reason>", counted, never guessed. No order, position, fill, stake or kelly.
Pre-registration: 12_EXPLORATORY/nfl_combos/PREREG.md.

  PM_NFL_COMBO_SHADOW=on PYTHONPATH=src:. python3 scripts/nfl_combo_shadow.py [--now ISO] [--schedule CSV|PARQUET] [--out DIR] [--combos JSON]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import resource
import sys
import time
import tracemalloc
import urllib.parse
import urllib.request
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from prediction_market_bot.pregame_shadow.bands import band_for_horizon  # noqa: E402

KALSHI = "https://api.elections.kalshi.com/trade-api/v2"
MODEL_ID = "nfl_combo_shadow_w133_4"
BAND_MODEL_ID = "nfl_combo_shadow_w142_1"   # rows carry `band` + `line_source` from W142.1 (cells T1/T2/T3, EXP-NFLCOMBO-003)
SEASON = 2026
WINDOW_MIN = (0.0, 48 * 60.0)        # W142.1: 0-48 h so the T1 window (12-48 h) is covered; EXP-NFLCOMBO-001 scored rows (T-120 / T-30) are unchanged
SCHEDULE_CANDIDATES = (              # GG-2045: the first one that exists. The box has the first; the second is the dev / Muse store.
    ("exp_output", "NFL", "cache_w47", "schedule_extended.parquet"),
)
LEGACY_SCHEDULE_DIR = ("exp_output", "NFL_EVENTS", "raw", "schedules")
LADDER_SERIES = ("KXNFLSPREAD", "KXNFLTOTAL")
UNQUOTED_SAMPLE = 0.05               # share of no-quote, no-volume combos logged anyway (coverage of how often a price exists)
DEFAULT_FEE_MULT = 0.07              # taker; combo multiplier unverified
EDGE_MARGIN = 0.03                   # same margin over ask+fee the NBA prereg uses
POT_OF_GOLD_ASK = 0.15               # longshot class: YES ask at or below this
PAGE_SIZE = 250                      # W134.1 (GG-2014): smaller JSON pages lower the peak (~225 -> ~158 MB measured on the NBA twin)
MAX_PAGES = 1600                     # 400k markets at PAGE_SIZE; the run reports pages_exhausted if the cursor was still live


def enabled() -> bool:
    return os.environ.get("PM_NFL_COMBO_SHADOW", "off").strip().lower() in ("on", "1", "true")


def fee_default(p: float) -> float:
    return math.ceil(DEFAULT_FEE_MULT * p * (1 - p) * 1e4 - 1e-9) / 1e4


def same_game(m: dict):
    """Event suffix (date+teams) when every leg is an NFL market of ONE game, else None."""
    suf = set()
    for l in m["mve_selected_legs"]:
        ev = l["event_ticker"]
        if not ev.startswith("KXNFL"):
            return None
        suf.add(ev.split("-", 1)[1])
    return suf.pop() if len(suf) == 1 else None


def fetch_open_combos(keep=None, seen: dict | None = None, max_pages: int = MAX_PAGES) -> list:
    """Pages open combos; ``keep`` is applied while paging. ``seen`` counts every combo and records ``pages`` / ``truncated``
    (truncated = the cursor was still live at ``max_pages``, or a page failed after retries: the list is then incomplete)."""
    out, cur = [], ""
    if seen is not None:
        seen.update(fetched=0, pages=0, truncated=False)
    for _ in range(max_pages):
        q = {"status": "open", "mve_filter": "only", "limit": PAGE_SIZE, **({"cursor": cur} if cur else {})}
        d = None
        for i in range(4):
            try:
                req = urllib.request.Request(KALSHI + "/markets?" + urllib.parse.urlencode(q), headers={"User-Agent": "research-client"})
                d = json.load(urllib.request.urlopen(req, timeout=60))
                break
            except Exception:
                time.sleep(2 + i)
        if d is None:
            if seen is not None:
                seen["truncated"] = True
            return out
        page = [m for m in d.get("markets", []) if m.get("mve_selected_legs")]
        if seen is not None:
            seen["fetched"] += len(page)
            seen["pages"] += 1
        out += [m for m in page if keep is None or keep(m)]
        cur = d.get("cursor") or ""
        if not cur:
            return out
    if seen is not None:
        seen["truncated"] = True
    return out


def load_schedule(path: str | None):
    """GG-2045: default to the schedule the box has (``schedule_extended.parquet``, no closing lines), else the legacy NFL_EVENTS store
    (which has them). A frame without ``spread_line`` / ``total_line`` is fine: ``Slate`` then takes lines from the Kalshi ladders and the
    library from the frozen committed snapshot. Nothing found -> a clear exit naming every path tried."""
    import pandas as pd
    if path is None:
        tried = [ROOT.joinpath(*c) for c in SCHEDULE_CANDIDATES]
        legacy = sorted(ROOT.joinpath(*LEGACY_SCHEDULE_DIR).glob("*.parquet"))
        found = [c for c in tried if c.exists()] + legacy[-1:]
        if not found:
            raise SystemExit("no schedule given and none found: " + ", ".join(str(t) for t in tried + [ROOT.joinpath(*LEGACY_SCHEDULE_DIR)]))
        path = str(found[0])
    return pd.read_parquet(path) if path.endswith(".parquet") else pd.read_csv(path)


def fetch_series_markets(series: str, max_pages: int = 20) -> list:
    """Open markets of one (small) series, e.g. KXNFLSPREAD. [] on a failed page (the caller records no_ladder, never guesses)."""
    out, cur = [], ""
    for _ in range(max_pages):
        q = {"status": "open", "series_ticker": series, "limit": 1000, **({"cursor": cur} if cur else {})}
        d = None
        for i in range(3):
            try:
                req = urllib.request.Request(KALSHI + "/markets?" + urllib.parse.urlencode(q), headers={"User-Agent": "research-client"})
                d = json.load(urllib.request.urlopen(req, timeout=60))
                break
            except Exception:
                time.sleep(2 + i)
        if d is None:
            return out
        out += d.get("markets", [])
        cur = d.get("cursor") or ""
        if not cur:
            break
    return out


def ladder_lines(markets_by_series: dict) -> dict:
    """{event suffix: (home spread line, total line)} from the Kalshi spread / total ladders (the same reading the W141.4 v3 challenger uses:
    mid-price ladder, linear crossing of 0.5, never extrapolated). A game whose ladder does not straddle 0.5 is absent (no line, no board)."""
    from prediction_market_bot.pregame_shadow.nfl_v3_challenger import game_ladders, ladder_median
    by_ev: dict = {}
    for series, ms in markets_by_series.items():
        for m in ms or []:
            ev = (m.get("event_ticker") or m.get("ticker", "").rsplit("-", 1)[0])
            if "-" in ev:
                by_ev.setdefault(ev.split("-", 1)[1], {}).setdefault(series, []).append(m)
    out = {}
    for suf, per in by_ev.items():
        for lad in game_ladders(per).values():
            sp, _ = ladder_median(lad["spread"])
            tt, _ = ladder_median(lad["total"])
            if sp is not None and tt is not None:
                out[suf] = (sp, tt)
    return out


class Slate:
    """Schedule-backed game map + a per-game board cache (a game's board is built once per run).

    GG-2045: when the schedule carries closing lines (``spread_line`` / ``total_line``) the library and lines come from it as before
    (``line_source`` "schedule"). When it does not (the box's ``schedule_extended.parquet``), the library is the frozen committed
    ``nfl_board_library.csv`` and the lines are the Kalshi ladders passed as ``lines_override`` (``line_source`` "kalshi_ladder")."""

    def __init__(self, sched, season: int = SEASON, lines_override: dict | None = None, library_frame=None):
        from prediction_market_bot.nfl_engine.board_v2 import build_library
        from prediction_market_bot.nfl_engine.forward_test import GAME_TYPES, games_from_schedule
        import pandas as pd
        self.games = games_from_schedule(sched, season)
        has_lines = "spread_line" in sched.columns and "total_line" in sched.columns
        if has_lines:
            self.lib = build_library(sched, before_season=season)
        else:
            if library_frame is None:
                from prediction_market_bot.pregame_shadow.nfl_v3_challenger import load_library_frame
                library_frame = load_library_frame()[0]
            self.lib = build_library(library_frame, before_season=season)
        self.lines, self.line_source = {}, {}
        if has_lines:
            rows = sched[(sched.season == season) & sched.game_type.isin(GAME_TYPES)]
            _a = {"LA": "LAR"}
            for r in rows.itertuples():
                if pd.notna(r.spread_line) and pd.notna(r.total_line):
                    d = pd.Timestamp(r.gameday)
                    h, a = _a.get(r.home_team, r.home_team), _a.get(r.away_team, r.away_team)
                    key = f"{d:%y}{CP_MON[d.month - 1]}{d:%d}{a}{h}"
                    self.lines[key] = (float(r.spread_line), float(r.total_line))
                    self.line_source[key] = "schedule"
        for key, ln in (lines_override or {}).items():
            if key not in self.lines and key in self.games:
                self.lines[key] = (float(ln[0]), float(ln[1]))
                self.line_source[key] = "kalshi_ladder"
        self._boards: dict = {}

    def board(self, suf: str):
        from prediction_market_bot.nfl_engine.board_v2 import price_board
        if suf not in self._boards:
            ln = self.lines.get(suf)
            self._boards[suf] = price_board(self.lib, *ln) if ln else None
        return self._boards[suf]

    def tip(self, suf: str):
        g = self.games.get(suf)
        return datetime.fromisoformat(g["ko"].replace("Z", "+00:00")) if g else None


CP_MON = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()


def _f(m: dict, k: str) -> float:
    try:
        return float(m.get(k) or 0)
    except (TypeError, ValueError):
        return 0.0


def _cp():
    """Lazy: nfl_engine.combo_price pulls pandas + scipy + pyarrow at import. pick_arm / POT_OF_GOLD_ASK (what run_pot_of_gold reads) need none of it (W164.1)."""
    from prediction_market_bot.nfl_engine import combo_price
    return combo_price


def pick_arm(p, bid, ask):
    """Arm the tree would pick for this combo (flat rule until a tested tree exists; per-leaf scoring is in the PREREG).
    Returns (arm, edge_yes_after_fee, edge_no_after_fee)."""
    if p is None:
        return "no_bet", None, None
    ey = (p - ask - fee_default(ask)) if ask else None
    en = ((bid - p) - fee_default(1 - bid)) if bid else None
    if ey is not None and ey >= EDGE_MARGIN:
        return ("pot_of_gold" if ask <= POT_OF_GOLD_ASK else "fade_yes"), ey, en
    if en is not None and en >= EDGE_MARGIN:
        return "fade_no", ey, en
    if ask or bid:
        return "ride", ey, en
    return "no_bet", ey, en


def eligible(m: dict, now: datetime, tip_for):
    """The population test (same game, in the pre-tip window, quoted or in the 5% hash sample of unquoted). Applied while PAGING so
    ineligible combos are never held (#617: bounded memory) and again in build_rows (one definition, no drift).
    Returns (suf, mins, bid, ask, has_bid, has_ask) or None."""
    suf = same_game(m)
    if suf is None:
        return None
    tip = tip_for(suf)
    if tip is None:
        return None
    mins = (tip - now).total_seconds() / 60.0
    if not WINDOW_MIN[0] <= mins <= WINDOW_MIN[1]:
        return None
    bid, ask = _f(m, "yes_bid_dollars"), _f(m, "yes_ask_dollars")
    has_ask = 0 < ask < 1 and _f(m, "yes_ask_size_fp") > 0
    has_bid = bid > 0 and _f(m, "yes_bid_size_fp") > 0
    traded = _f(m, "volume_fp") > 0
    if not (has_ask or has_bid or traded):
        if int(hashlib.sha256(m["ticker"].encode()).hexdigest()[:6], 16) / 0xFFFFFF >= UNQUOTED_SAMPLE:
            return None
    return suf, mins, bid, ask, has_bid, has_ask


def build_rows(combos: list, board_for, game_for, tip_for, now: datetime, run_id: str, players=None, to_nfl=None, source_for=None) -> list:
    """Pure core (tested). board_for(suffix) -> Board|None; game_for(suffix) -> (away, home)|None; tip_for(suffix) -> datetime|None.
    ``players`` = a player_layer.PlayerPricer (None: player legs stay unpriced). ``source_for(suffix)`` -> where the main lines came from.
    Every row carries ``band`` (T1 12-48 h, T2 4-8 h, T3 15-60 min before kickoff, else None) so the per-band cells can be read apart."""
    rows = []
    for m in combos:
        e = eligible(m, now, tip_for)
        if e is None:
            continue
        suf, mins, bid, ask, has_bid, has_ask = e
        legs = [(l["market_ticker"], l["side"]) for l in m["mve_selected_legs"]]
        away_home = game_for(suf)
        b = board_for(suf)
        r = (_cp().price_combo(b, away_home[1], away_home[0], legs, players=players, to_nfl=to_nfl) if away_home
             else _cp().price_combo(None, "", "", legs))
        arm, ey, en = pick_arm(r["p_all"], bid if has_bid else 0.0, ask if has_ask else 0.0)
        rows.append(dict(
            run_id=run_id, ts_utc=now.isoformat(), model_id=BAND_MODEL_ID, market_ticker=m["ticker"], game=suf, minutes_to_tip=round(mins, 1),
            band=band_for_horizon(mins / 60.0), line_source=(source_for(suf) if source_for else None),
            yes_bid=bid if has_bid else None, yes_ask=ask if has_ask else None, last_price=_f(m, "last_price_dollars") or None,
            volume=_f(m, "volume_fp"), quote_state=("bid" if has_bid else "-") + ("ask" if has_ask else "-"),
            market_p=(ask if has_ask else None), fee_at_ask_default=(fee_default(ask) if has_ask else None), fee_multiplier_verified=False,
            engine_p=r["p_all"], p_priced_subset=r["p_priced_subset"], p_product_of_legs=r["p_naive"], lift=r["lift"],
            edge_yes_after_fee=ey, edge_no_after_fee=en, arm=arm, ess=r["ess"], n_legs=r["n_legs"], legs_priced=r["legs_priced"],
            legs_unpriced=r["legs_unpriced"], flags=r["flags"], legs=[{"ticker": t, "side": s} for t, s in legs]))
    return rows


def summarise(rows: list) -> dict:
    unp = Counter(u["reason"] for r in rows for u in r["legs_unpriced"])
    return dict(combos=len(rows), priced=sum(r["engine_p"] is not None for r in rows),
                partially_priced=sum(r["engine_p"] is None and r["p_priced_subset"] is not None for r in rows),
                unpriced_leg_reasons=dict(unp), arms=dict(Counter(r["arm"] for r in rows)))


def load_players(cache: str):
    """-> (PlayerPricer | None, kalshi->nflverse fn). Verifies the frozen artifact's sha256; any failure leaves player legs unpriced."""
    try:
        from prediction_market_bot.nfl_engine import player_layer as PL
        from prediction_market_bot.pregame_shadow.nfl_forecaster import kalshi_to_nflverse
        layer = PL.load_frozen(ROOT / "models")
        d = PL.load_week_stats(Path(cache), range(2018, SEASON + 1), columns=PL.RUNTIME_COLS)
        if d.empty:
            raise RuntimeError(f"no player-week parquet under {cache}")
        return PL.PlayerPricer(layer, PL.Roster(layer, d)), kalshi_to_nflverse
    except Exception as e:                       # noqa: BLE001 - degrade to game legs only, loudly
        print(json.dumps({"event": "NFL_PLAYER_LAYER_UNAVAILABLE", "error": repr(e)[:300]}))
        return None, None


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--schedule")
    ap.add_argument("--out", default=str(ROOT / "exp_output" / "COMBO_SHADOW"))
    ap.add_argument("--now")
    ap.add_argument("--ladders", help="JSON {series: [markets]} of KXNFLSPREAD / KXNFLTOTAL (offline replay); default pages Kalshi")
    ap.add_argument("--combos", help="JSON list of combo markets (offline replay); default pages Kalshi")
    ap.add_argument("--player-cache", default=str(ROOT / "exp_output" / "NFL" / "passyds_cache"),
                    help="nflverse player-week parquet cache for the player layer (W134.4); missing -> player legs stay unpriced")
    ap.add_argument("--no-players", action="store_true", help="price game legs only (the W133.4 behaviour; used for the before/after)")
    ap.add_argument("--no-window", action="store_true", help="report mode: ignore the 24 h window and log unquoted combos too")
    a = ap.parse_args(argv)
    if not enabled():
        print(json.dumps({"event": "NFL_COMBO_SHADOW_OFF", "reason": "PM_NFL_COMBO_SHADOW is not on"}))
        return 0
    global WINDOW_MIN, UNQUOTED_SAMPLE
    if a.no_window:                      # report mode: every same-game combo, quoted or not
        WINDOW_MIN, UNQUOTED_SAMPLE = (-1e9, 1e9), 1.01
    now = datetime.fromisoformat(a.now) if a.now else datetime.now(timezone.utc)
    now = now if now.tzinfo else now.replace(tzinfo=timezone.utc)
    tracemalloc.start()
    sched = load_schedule(a.schedule)
    lines_override = None
    if "spread_line" not in sched.columns or "total_line" not in sched.columns:     # GG-2045: the box schedule has no closing lines
        mk = json.load(open(a.ladders)) if a.ladders else {s_: fetch_series_markets(s_) for s_ in LADDER_SERIES}  # ledger-read-ok: offline-replay fixture of a few hundred market dicts, not a ledger
        lines_override = ladder_lines(mk)
    slate = Slate(sched, lines_override=lines_override)
    seen: dict = {}
    if a.combos:
        allc = json.load(open(a.combos))
        seen.update(fetched=len(allc), pages=0, truncated=False)
        combos = [m for m in allc if eligible(m, now, slate.tip)]
    else:
        combos = fetch_open_combos(keep=lambda m: eligible(m, now, slate.tip) is not None, seen=seen)
    players, to_nfl = None, None
    if not a.no_players:
        players, to_nfl = load_players(a.player_cache)

    def game_for(suf):
        g = slate.games.get(suf)
        return (g["away"], g["home"]) if g else None

    rows = build_rows(combos, slate.board, game_for, slate.tip, now, now.strftime("%Y%m%dT%H%M%SZ"), players=players, to_nfl=to_nfl,
                      source_for=slate.line_source.get)
    cur, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "NFL_SAME_GAME_COMBO.jsonl", "a") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    rss_mb = rss / (1024 * 1024) if sys.platform == "darwin" else rss / 1024
    print(json.dumps({"event": "NFL_COMBO_SHADOW_RUN", "ts": now.isoformat(), "kalshi_combos_seen": seen.get("fetched"),
                      "pages": seen.get("pages"), "truncated": seen.get("truncated"), "same_game_kept": len(combos),
                      "games_boarded": sum(b is not None for b in slate._boards.values()),
                      "games_with_lines": len(slate.lines), "line_sources": dict(Counter(slate.line_source.values())),
                      "bands": dict(Counter(str(r["band"]) for r in rows)), "py_peak_mb": round(peak / 1e6, 1),
                      "rss_peak_mb": round(rss_mb, 1), **summarise(rows)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
