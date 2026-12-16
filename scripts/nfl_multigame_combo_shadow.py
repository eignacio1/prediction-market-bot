"""W156.4: NFL-only MULTI-GAME combo shadow writer (pot-of-gold arm, EXP-NFLMULTI-001 DRAFT). EVALUATE-AND-LOG ONLY. Off unless PM_NFL_MULTIGAME_COMBO=on.

Method = W144.4's (scripts/nba_combo_shadow.py, read-only here), on the NFL engine: a combo whose every leg is a KXNFL* game-market event over 2+
games is split by game; each game's legs are priced by ``nfl_engine.combo_price.price_combo`` on that game's own joint (margin, total) board
(the same board and player layer the same-game writer uses); the combo price is the PRODUCT over games. INDEPENDENCE ACROSS GAMES IS DECLARED
(boards are built per game; nothing in them links games). A combo with any unpriced leg gets engine_p None ("unpriced"): the product of the priced
subsets is logged beside it, never promoted. Own ledger and MODEL_ID; the same-game ledger and the NBA multigame ledger are untouched.
No order, position, fill, stake or kelly. Pre-registration: 12_EXPLORATORY/pot_of_gold/PREREG_DRAFT_MULTIGAME_POOLED.md (a DRAFT until approved by name).

  PM_NFL_MULTIGAME_COMBO=on PYTHONPATH=src:. python3 scripts/nfl_multigame_combo_shadow.py [--now ISO] [--schedule F] [--out DIR] [--combos JSON] [--ladders JSON]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import resource
import sys
import tracemalloc
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

import nfl_combo_shadow as SG  # noqa: E402  (read-only reuse: fetch, Slate, ladders, fee, pick_arm)
from prediction_market_bot.nfl_engine import combo_price as CP  # noqa: E402
from prediction_market_bot.pregame_shadow.bands import band_for_horizon  # noqa: E402

MODEL_ID = "nfl_multigame_combo_w156_4"
LEDGER = "NFL_MULTIGAME_COMBO.jsonl"
STATE = "NFL_MULTIGAME_COMBO.state.json"
WINDOW_MIN = (15.0, 60.0)              # T3, as W144.4: the EARLIEST game kicks off 15 <= minutes < 60 from the run
UNQUOTED_SAMPLE = 0.05                 # own salt "nfmg|"
RUN_CAP_BYTES = 250_000
DAY_CAP_BYTES = 1_000_000
_KEEP = ("ticker", "mve_collection_ticker", "yes_bid_dollars", "yes_bid_size_fp", "yes_ask_dollars", "yes_ask_size_fp", "last_price_dollars", "volume_fp")
_f = SG._f


def enabled() -> bool:
    return os.environ.get("PM_NFL_MULTIGAME_COMBO", "off").strip().lower() in ("on", "1", "true")


def multigame_games(m: dict):
    """Sorted tuple of game suffixes when EVERY leg is a KXNFL* event of the form KXNFL...-<suffix> and the legs span 2+ games, else None. Never raises."""
    try:
        suf = set()
        for l in m.get("mve_selected_legs") or []:
            ev = str(l.get("event_ticker") or "")
            if not ev.startswith("KXNFL") or "-" not in ev:
                return None
            suf.add(ev.split("-", 1)[1])
        return tuple(sorted(suf)) if len(suf) >= 2 and all(suf) else None
    except Exception:  # noqa: BLE001
        return None


def _quoted(m: dict) -> bool:
    bid, ask = _f(m, "yes_bid_dollars"), _f(m, "yes_ask_dollars")
    return (0 < ask < 1 and _f(m, "yes_ask_size_fp") > 0) or (bid > 0 and _f(m, "yes_bid_size_fp") > 0) or _f(m, "volume_fp") > 0


def project(m: dict, tip_for, now: datetime):
    """While paging: a compact copy of a member whose EARLIEST game is in the T3 window, kept if quoted/traded or in the 5% hash sample; else None.
    A game with no known kickoff drops the combo here (counted by the caller from ``seen``, never guessed)."""
    games = multigame_games(m)
    if games is None:
        return None
    tips = [tip_for(g) for g in games]
    if any(t is None for t in tips):
        return None
    first = min((t - now).total_seconds() / 60.0 for t in tips)
    if not WINDOW_MIN[0] <= first < WINDOW_MIN[1]:
        return None
    if not _quoted(m) and int(hashlib.sha256(("nfmg|" + m["ticker"]).encode()).hexdigest()[:6], 16) / 0xFFFFFF >= UNQUOTED_SAMPLE:
        return None
    out = {k: m.get(k) for k in _KEEP}
    out["mve_selected_legs"] = [{k: l.get(k) for k in ("event_ticker", "market_ticker", "side")} for l in m["mve_selected_legs"]]
    return out


def price_multigame(per_game: dict) -> dict:
    """per_game = {suffix: price_combo(...) dict}. Product over games (independence across games declared)."""
    flags, unpriced, n_priced = [], [], 0
    p_sub, p_naive, ess = 1.0, 1.0, None
    all_priced, any_priced = True, False
    for g, r in per_game.items():
        flags += r["flags"]
        n_priced += len(r["legs_priced"])
        unpriced += [dict(u, game=g) for u in r["legs_unpriced"]]
        if r["ess"] is not None:
            ess = r["ess"] if ess is None else min(ess, r["ess"])
        if r["p_priced_subset"] is None:
            all_priced = False
            continue
        any_priced = True
        p_sub *= r["p_priced_subset"]
        p_naive *= r["p_naive"]
        if r["p_all"] is None:
            all_priced = False
    if not any_priced:
        return dict(p_all=None, p_priced_subset=None, p_naive=None, lift=None, flags=sorted(set(flags)), n_priced=0, unpriced=unpriced, ess=ess)
    return dict(p_all=p_sub if all_priced else None, p_priced_subset=p_sub, p_naive=p_naive, lift=(p_sub / p_naive if p_naive > 0 else None),
                flags=sorted(set(flags)), n_priced=n_priced, unpriced=unpriced, ess=ess)


def build_rows(combos: list, board_for, game_for, tip_for, now: datetime, run_id: str, players=None, to_nfl=None, source_for=None,
               run_cap_bytes: int = RUN_CAP_BYTES) -> tuple[list, dict]:
    """Pure core (tested). board_for(suffix) -> Board|None; game_for(suffix) -> (away, home)|None; tip_for(suffix) -> datetime|None.
    Quoted/traded combos first, then hash order, until run_cap_bytes (rows dropped by the cap are counted)."""
    st = dict(seen=len(combos), not_member=0, no_tip=0, outside_window=0, capped=0, rows=0, bytes=0)
    cands = []
    for m in combos:
        games = multigame_games(m)
        if games is None:
            st["not_member"] += 1
            continue
        tips = {g: tip_for(g) for g in games}
        if any(t is None for t in tips.values()):
            st["no_tip"] += 1
            continue
        mins = {g: (t - now).total_seconds() / 60.0 for g, t in tips.items()}
        first = min(mins.values())
        if not WINDOW_MIN[0] <= first < WINDOW_MIN[1]:
            st["outside_window"] += 1
            continue
        cands.append((0 if _quoted(m) else 1, hashlib.sha256(m["ticker"].encode()).hexdigest(), m, games, mins, first))
    cands.sort(key=lambda c: (c[0], c[1]))
    rows = []
    for _, _, m, games, mins, first in cands:
        by_game: dict = {}
        legs = []
        for l in m["mve_selected_legs"]:
            g = l["event_ticker"].split("-", 1)[1]
            by_game.setdefault(g, []).append((l["market_ticker"], l["side"]))
            legs.append((l["market_ticker"], l["side"], g))
        per_game = {}
        for g, gl in by_game.items():
            ah = game_for(g)
            per_game[g] = (CP.price_combo(board_for(g), ah[1], ah[0], gl, players=players, to_nfl=to_nfl) if ah
                           else CP.price_combo(None, "", "", gl))
        r = price_multigame(per_game)
        bid, ask = _f(m, "yes_bid_dollars"), _f(m, "yes_ask_dollars")
        has_ask = 0 < ask < 1 and _f(m, "yes_ask_size_fp") > 0
        has_bid = bid > 0 and _f(m, "yes_bid_size_fp") > 0
        arm, ey, en = SG.pick_arm(r["p_all"], bid if has_bid else 0.0, ask if has_ask else 0.0)
        unp = {u["ticker"]: u["reason"] for u in r["unpriced"]}
        row = dict(
            run_id=run_id, ts_utc=now.isoformat(), model_id=MODEL_ID, market_ticker=m["ticker"], collection=m.get("mve_collection_ticker"),
            games=list(games), n_games=len(games), minutes_to_tip=round(first, 1), game_minutes=[round(mins[g], 1) for g in games],
            band=band_for_horizon(first / 60.0), independence_across_games="assumed",
            line_source=[(source_for(g) if source_for else None) for g in games],
            yes_bid=bid if has_bid else None, yes_ask=ask if has_ask else None, last_price=_f(m, "last_price_dollars") or None,
            volume=_f(m, "volume_fp"), quote_state=("bid" if has_bid else "-") + ("ask" if has_ask else "-"),
            fee_at_ask_default=(SG.fee_default(ask) if has_ask else None), fee_multiplier_verified=False,
            engine_p=r["p_all"], p_priced_subset=r["p_priced_subset"], p_product_of_legs=r["p_naive"], lift=r["lift"],
            edge_yes_after_fee=ey, edge_no_after_fee=en, arm=arm, status=("priced" if r["p_all"] is not None else "unpriced"),
            n_legs=len(legs), n_priced=r["n_priced"], unpriced=[[i, unp[t]] for i, (t, _, _) in enumerate(legs) if t in unp],
            flags=r["flags"], ess=r["ess"], legs=[f"{t}:{sd[:1]}" for t, sd, _ in legs])
        size = len(json.dumps(row)) + 1
        if st["bytes"] + size > run_cap_bytes:
            st["capped"] += 1
            continue
        st["bytes"] += size
        rows.append(row)
    st["rows"] = len(rows)
    return rows, st


def day_budget(state: dict, now: datetime, cap: int = DAY_CAP_BYTES) -> int:
    spent = state.get("bytes", 0) if state.get("date") == now.date().isoformat() else 0
    return max(0, cap - spent)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--schedule")
    ap.add_argument("--out", default=str(ROOT / "exp_output" / "COMBO_SHADOW"))
    ap.add_argument("--now")
    ap.add_argument("--ladders")
    ap.add_argument("--combos", help="JSON list of combo markets (offline replay); default pages Kalshi")
    ap.add_argument("--player-cache", default=str(ROOT / "exp_output" / "NFL" / "passyds_cache"))
    ap.add_argument("--no-players", action="store_true")
    a = ap.parse_args(argv)
    if not enabled():
        print(json.dumps({"event": "NFL_MULTIGAME_COMBO_OFF", "reason": "PM_NFL_MULTIGAME_COMBO is not on"}))
        return 0
    now = datetime.fromisoformat(a.now) if a.now else datetime.now(timezone.utc)
    now = now if now.tzinfo else now.replace(tzinfo=timezone.utc)
    tracemalloc.start()
    sched = SG.load_schedule(a.schedule)
    lines_override = None
    if "spread_line" not in sched.columns or "total_line" not in sched.columns:
        mk = json.load(open(a.ladders)) if a.ladders else {s_: SG.fetch_series_markets(s_) for s_ in SG.LADDER_SERIES}  # ledger-read-ok: offline-replay fixture, not a ledger
        lines_override = SG.ladder_lines(mk)
    slate = SG.Slate(sched, lines_override=lines_override)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    sp = out / STATE
    state = json.loads(sp.read_text()) if sp.exists() else {}  # ledger-read-ok: the day-cap state file, one small JSON object, not a ledger
    room = day_budget(state, now)
    seen: dict = {}
    if a.combos:
        allc = json.load(open(a.combos))  # ledger-read-ok: offline-replay fixture
        seen.update(fetched=len(allc), pages=0, truncated=False)
        combos = [p for p in (project(m, slate.tip, now) for m in allc) if p]
    else:
        combos = _fetch_projected(slate.tip, now, seen)
    players, to_nfl = (None, None) if a.no_players else SG.load_players(a.player_cache)

    def game_for(suf):
        g = slate.games.get(suf)
        return (g["away"], g["home"]) if g else None

    rows, st = build_rows(combos, slate.board, game_for, slate.tip, now, now.strftime("%Y%m%dT%H%M%SZ"), players=players, to_nfl=to_nfl,
                          source_for=slate.line_source.get, run_cap_bytes=min(RUN_CAP_BYTES, room))
    with open(out / LEDGER, "a") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    state = dict(date=now.date().isoformat(), bytes=(state.get("bytes", 0) if state.get("date") == now.date().isoformat() else 0) + st["bytes"])
    sp.write_text(json.dumps(state))
    cur, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    rss_mb = rss / (1024 * 1024) if sys.platform == "darwin" else rss / 1024
    print(json.dumps({"event": "NFL_MULTIGAME_COMBO_RUN", "ts": now.isoformat(), "kalshi_combos_seen": seen.get("fetched"), "pages": seen.get("pages"),
                      "truncated": seen.get("truncated"), "kept": len(combos), "priced": sum(r["engine_p"] is not None for r in rows),
                      "unpriced": sum(r["engine_p"] is None for r in rows), "arms": dict(Counter(r["arm"] for r in rows)), "day_bytes": state["bytes"],
                      "py_peak_mb": round(peak / 1e6, 1), "rss_peak_mb": round(rss_mb, 1), **st}))
    return 0


def _fetch_projected(tip_for, now, seen):
    """Page Kalshi and keep only the compact projection of members (the list is ~100k market dicts: never hold it, GG-2014)."""
    out = []
    SG.fetch_open_combos(keep=lambda m: (lambda p: (out.append(p) if p else None, False)[1])(project(m, tip_for, now)), seen=seen)
    return out


if __name__ == "__main__":
    raise SystemExit(main())
