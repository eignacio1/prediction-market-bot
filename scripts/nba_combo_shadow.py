"""W126.4 Part C (B-024): NBA same-game COMBO shadow writer. EVALUATE-AND-LOG ONLY. Off unless PM_COMBO_SHADOW=on.

Read-only Kalshi list (open multivariate combos) + the NBA props store (box.json / tips.json) -> one simulation per game
(engine_v2 team draws + joint.py player stats, same draw index) -> every combo whose legs are all one game's NBA markets is priced
(``nba_engine.combo_price``) and a row appended to exp_output/COMBO_SHADOW/NBA_SAME_GAME_COMBO.jsonl with the engine P, the
product-of-legs P, legs priced / unpriced, the Kalshi quote showing (or none), the default-fee cost and minutes to tip.
No order, position, fill, stake or kelly. Pre-registration: 12_EXPLORATORY/pot_of_gold/COMBO_PREREG.md.

  PM_COMBO_SHADOW=on PYTHONPATH=src:. python3 scripts/nba_combo_shadow.py [--now ISO] [--no-refresh] [--out DIR]
"""
from __future__ import annotations

if __name__ == "__main__":   # W163.4: one big job at a time on the 1 GB box; taken before the heavy imports below, so a waiter stays small
    from prediction_market_bot.big_lock import acquire as _big_lock
    _big_lock("nba_combo_shadow")

import argparse
import hashlib
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from prediction_market_bot.decision_trees import game_path  # noqa: E402
from prediction_market_bot.memory_guard import peak_rss_mb  # noqa: E402
from prediction_market_bot.nba_engine import combo_price as CP  # noqa: E402
from prediction_market_bot.nba_engine import joint as J  # noqa: E402
from prediction_market_bot.nba_engine.sgp_price import GameDraws  # noqa: E402
from prediction_market_bot.pregame_shadow.bands import band_for_horizon  # noqa: E402

KALSHI = "https://api.elections.kalshi.com/trade-api/v2"
MODEL_ID = "nba_combo_shadow_w128_2"    # W128.2: player legs priced from the C2 means (w126_4 rows used raw trailing means); rows carry player_means_sha256
BAND_MODEL_ID = "nba_combo_shadow_w143_2"   # rows carry `band` from W143.2 (cell T3, EXP-NBACOMBO-002); MODEL_ID is unchanged so the EXP-COMBO-001 population is the same
WINDOW_MIN = (0.0, 180.0)            # log combos whose game tips within 0-3 h (T-2h and T-30m both inside)
UNQUOTED_SAMPLE = 0.05               # share of no-quote, no-volume combos logged anyway (coverage of how often a price exists)
DEFAULT_FEE_MULT = 0.07              # taker; combo multiplier unverified (MECHANICS.md)

# --- W144.4 (EXP-NBAMULTI-001): NBA-only MULTI-GAME combos, own ledger + own MODEL_ID, behind PM_MULTIGAME_COMBO (OFF) ---
MULTI_MODEL_ID = "nba_multigame_combo_w144_4"
MULTI_LEDGER = "NBA_MULTIGAME_COMBO.jsonl"
MULTI_STATE = "NBA_MULTIGAME_COMBO.state.json"
MULTI_WINDOW_MIN = (15.0, 60.0)      # T3 (bands.PREGAME_WINDOWS): the EARLIEST leg's game tips 15-60 min out
MULTI_UNQUOTED_SAMPLE = 0.05         # same share as the same-game writer, own hash salt
MULTI_DAY_CAP_BYTES = 1_000_000      # hard cap: <= 1 MB of ledger per UTC day (the block's cap)
MULTI_RUN_CAP_BYTES = 250_000        # a quarter of the day per hourly run, so an early run cannot spend the evening's budget
_GAME_EVENT = re.compile(r"^KXNBA[A-Z0-9]*-(\d{2}[A-Z]{3}\d{2}[A-Z]{6})$")   # a NBA game-market event: <YY><MON><DD><AWAY3><HOME3>
_MON = {m: i for i, m in enumerate(["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"], 1)}


def _c2_sha() -> str:
    from prediction_market_bot.pregame_shadow import nba_engine_props_c2_forecaster as C2
    return C2.means_sha256()


PLAYER_MEANS_SHA256 = _c2_sha()


def enabled() -> bool:
    return os.environ.get("PM_COMBO_SHADOW", "off").strip().lower() in ("on", "1", "true")


def fee_default(p: float) -> float:
    """Taker fee per contract at the default multiplier, rounded up to the centi-cent."""
    import math
    return math.ceil(DEFAULT_FEE_MULT * p * (1 - p) * 1e4 - 1e-9) / 1e4


PAGE_SIZE = 250   # W134.1 (GG-2014): same 80,000-market coverage in 4x the pages; a 1000-market JSON page peaked ~225 MB, 250 peaked ~158 MB (box, 2026-11-29)


def fetch_open_combos(limit_pages: int = 320, keep=None, seen: dict | None = None, project=None) -> list:
    """``keep`` (W132.1, GG-2014): predicate applied while paging so only matching combos stay resident (a full
    fetch is ~80,000 market dicts, of which ~8 are same-game NBA); ``seen['fetched']`` still counts every combo."""
    out, cur = [], ""
    for _ in range(limit_pages):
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
            break
        page = [m for m in d.get("markets", []) if m.get("mve_selected_legs")]
        if seen is not None:
            seen["fetched"] = seen.get("fetched", 0) + len(page)
        if project is not None:   # W144.4: map each market to a compact row (or None to drop it) while paging, so ~30,000 multi-game combos never sit resident whole
            out += [x for x in (project(m) for m in page) if x is not None]
        else:
            out += [m for m in page if keep is None or keep(m)]
        cur = d.get("cursor") or ""
        if not cur:
            break
    return out


def same_game(m: dict):
    """(date+teams suffix) when every leg is an NBA market of ONE game, else None."""
    suf = set()
    for l in m["mve_selected_legs"]:
        ev = l["event_ticker"]
        if not ev.startswith("KXNBA"):
            return None
        suf.add(ev.split("-", 1)[1])
    return suf.pop() if len(suf) == 1 else None


def store_games(path: Path):
    """(event id, game) one at a time from box.json (one object, ~9 MB and growing), so the parsed tree of the whole season is never resident."""
    text = path.read_text()  # ledger-read-ok: W171.3 one string of the box store (parsed a game at a time, never as one tree)
    dec, gap = json.JSONDecoder(), re.compile(r"[\s,:]*")
    i = gap.match(text, text.index("{") + 1).end()
    while text[i] != "}":
        key, i = dec.raw_decode(text, i)
        game, i = dec.raw_decode(text, gap.match(text, i).end())
        yield key, game
        i = gap.match(text, i).end()


def make_tip_for(raw: Path):
    """suffix -> tip datetime|None, from tips.json alone (the same lookup the forecaster uses), without loading the box store."""
    from run_nba_engine_props_shadow import load_tips
    from prediction_market_bot.pregame_shadow.nba_engine_props_forecaster import NBAEngineProps
    cal = NBAEngineProps({}, {}, load_tips(raw / "tips.json"))

    def tip_for(suf):
        t = cal.kickoff_for_event("KXNBAPTS-" + suf)
        return t[0] if t else None

    return tip_for


def make_forecaster(raw: Path, now: datetime):
    """W128.2: the C2 props forecaster (stat-specific usage shift, Out lists from the injury store): ONE source of player means for props and combo legs."""
    from run_nba_engine_props_shadow import _c1_out_lookup, load_tips
    from prediction_market_bot.pregame_shadow import nba_engine_props_c2_forecaster as C2
    from prediction_market_bot.pregame_shadow import nba_engine_props_forecaster as F
    games, pl, att = {}, defaultdict(list), C2.Attempts()
    for key, game in store_games(raw / "box.json"):
        g1, p1 = F.parse_box({key: game})
        games.update(g1)
        for k, v in p1.items():
            pl[k] += v
        one = C2.parse_attempts({key: game})
        for k, v in one.items():
            att[k] += v
        for k, v in one.fg.items():          # W177.6: (2PA, 3PA) rows for the shot matchup switch
            att.fg.setdefault(k, []).extend(v)
    fc = C2.NBAEnginePropsC2(games, pl, load_tips(raw / "tips.json"), None, att)
    fc.out_lookup = _c1_out_lookup(fc)
    return fc


def game_draws(fc, suffix: str, n_draws: int, as_of=None):
    """GameDraws for one game from the props engine (team draws) + joint.py (player stats; means from ``fc.team_means``, the same C2 means the props price from), or None if the roster data is missing."""
    from prediction_market_bot.pregame_shadow.nba_player_points_forecaster import _initial, _norm_surname
    mon = {m: i for i, m in enumerate(["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"], 1)}
    date = f"20{suffix[:2]}-{mon[suffix[2:5]]:02d}-{suffix[5:7]}"
    away, home = suffix[7:10], suffix[10:13]
    p = {"game_date": date, "home": home, "away": away}
    try:
        h, a = fc._game_draws(p)
    except Exception:  # noqa: BLE001  (no history for a team -> unpriced, logged as such)
        return None, None
    seed = int(hashlib.sha256(("combo|" + suffix).encode()).hexdigest()[:8], 16) % 99991
    rng = np.random.default_rng(seed)
    marg = np.abs(np.asarray(h, float) - np.asarray(a, float))
    players = {}
    for side, team, pts, opp, opp_t in (("home", home, h, a, away), ("away", away, a, h, home)):
        ros, mu = fc.team_means(team, date, p, as_of or datetime.now(timezone.utc))
        if not ros:
            continue
        jr = J.JointRoster(tuple(n for _, n, _ in ros), [m for m, _, _ in ros], {s: list(mu[s]) for s in J.STATS}, float(np.mean(pts)))
        d = J.simulate_team(pts, marg, jr, rng, opp_pts=opp, opp_mean_pts=float(np.mean(opp)))
        for i, (_, name, _) in enumerate(ros):
            for stat in J.STATS:
                players[(side, _initial(name) + _norm_surname(name), stat)] = d.stat[stat][:, i]
    return GameDraws(np.asarray(h), np.asarray(a), players), (date, home, away)


def _f(m: dict, k: str) -> float:
    try:
        return float(m.get(k) or 0)
    except (TypeError, ValueError):
        return 0.0


def row_minutes(m: dict, suf: str, tip_for, now: datetime):
    """Minutes to tip when this same-game combo gets a row this run (tip known, inside the window, quoted / traded or in the hash sample), else None."""
    tip = tip_for(suf)
    if tip is None:
        return None
    mins = (tip - now).total_seconds() / 60.0
    if not WINDOW_MIN[0] <= mins <= WINDOW_MIN[1]:
        return None
    if not _quoted(m) and int(hashlib.sha256(m["ticker"].encode()).hexdigest()[:6], 16) / 0xFFFFFF >= UNQUOTED_SAMPLE:
        return None
    return mins


def build_rows(combos: list, draws_for, tip_for, now: datetime, run_id: str) -> list:
    """Pure core (tested). draws_for(suffix) -> GameDraws|None; tip_for(suffix) -> tip datetime|None."""
    rows = []
    for m in combos:
        suf = same_game(m)
        if suf is None:
            continue
        mins = row_minutes(m, suf, tip_for, now)
        if mins is None:
            continue
        bid, ask = _f(m, "yes_bid_dollars"), _f(m, "yes_ask_dollars")
        has_ask = 0 < ask < 1 and _f(m, "yes_ask_size_fp") > 0
        has_bid = bid > 0 and _f(m, "yes_bid_size_fp") > 0
        g = draws_for(suf)
        legs = [(l["market_ticker"], l["side"]) for l in m["mve_selected_legs"]]
        r = CP.price_kalshi_combo(g, legs) if g is not None else dict(
            n_legs=len(legs), legs_priced=[], legs_unpriced=[{"ticker": t, "side": s, "reason": "no_game_draws"} for t, s in legs],
            flags=[], n_draws=0, p_all=None, p_priced_subset=None, p_naive=None, lift=None, mc_se=None, resolved=False)
        rows.append(dict(
            run_id=run_id, ts_utc=now.isoformat(), model_id=MODEL_ID, player_means_sha256=PLAYER_MEANS_SHA256, market_ticker=m["ticker"], game=suf, minutes_to_tip=round(mins, 1),
            yes_bid=bid if has_bid else None, yes_ask=ask if has_ask else None, yes_ask_size=_f(m, "yes_ask_size_fp") if has_ask else None,
            last_price=_f(m, "last_price_dollars") or None, volume=_f(m, "volume_fp"), quote_state=("bid" if has_bid else "-") + ("ask" if has_ask else "-"),
            fee_at_ask_default=(fee_default(ask) if has_ask else None), fee_multiplier_verified=False,
            engine_p=r["p_all"], p_priced_subset=r["p_priced_subset"], p_product_of_legs=r["p_naive"], lift=r["lift"], mc_se=r["mc_se"],
            resolved=r["resolved"], band=band_for_horizon(mins / 60.0), band_model_id=BAND_MODEL_ID, n_legs=r["n_legs"], legs_priced=r["legs_priced"], legs_unpriced=r["legs_unpriced"], flags=r["flags"],
            n_draws=r["n_draws"], legs=[{"ticker": t, "side": s} for t, s in legs]))
        # W189.5: the joint's lean beside today's fields; {} unless PM_GAME_PATH names combos. The socket needs a market name the row lacks.
        rows[-1].update(game_path.decide({**rows[-1], "sport": "nba", "market_type": "nba_same_game_combo"}, {"g": g}))
    return rows


# ---------------------------------------------------------------------------------------------------------------------------------
# W144.4 NBA-only MULTI-GAME combos (EXP-NBAMULTI-001). Everything below is new; build_rows / same_game / MODEL_ID above are untouched.
# ---------------------------------------------------------------------------------------------------------------------------------
def multigame_enabled() -> bool:
    return os.environ.get("PM_MULTIGAME_COMBO", "off").strip().lower() in ("on", "1", "true")


def multigame_games(m: dict):
    """Sorted tuple of game suffixes when EVERY leg is a NBA game-market event and the legs span 2+ games, else None.
    Never raises: a leg with a missing/odd event ticker (a futures market, an unknown grammar) makes the combo not a member."""
    try:
        suf = set()
        for l in m.get("mve_selected_legs") or []:
            mt = _GAME_EVENT.match(str(l.get("event_ticker") or ""))
            if not mt:
                return None
            suf.add(mt.group(1))
        return tuple(sorted(suf)) if len(suf) >= 2 else None
    except Exception:  # noqa: BLE001
        return None


def _suffix_date(suf: str):
    try:
        return datetime(2000 + int(suf[:2]), _MON[suf[2:5]], int(suf[5:7])).date()
    except (KeyError, ValueError):
        return None


def _quoted(m: dict) -> bool:
    bid, ask = _f(m, "yes_bid_dollars"), _f(m, "yes_ask_dollars")
    return (0 < ask < 1 and _f(m, "yes_ask_size_fp") > 0) or (bid > 0 and _f(m, "yes_bid_size_fp") > 0) or _f(m, "volume_fp") > 0


def multigame_project(m: dict, now: datetime):
    """While paging: a compact copy of an NBA-only multi-game combo whose earliest game is dated today (+-1 day), kept if quoted/traded or in the
    5% hash sample of the rest; else None. The copy keeps only what pricing and the row need (titles and strikes are dropped)."""
    games = multigame_games(m)
    if games is None:
        return None
    d0 = _suffix_date(games[0])
    if d0 is None or abs((d0 - now.date()).days) > 1:
        return None
    if not _quoted(m) and int(hashlib.sha256(("mg|" + m["ticker"]).encode()).hexdigest()[:6], 16) / 0xFFFFFF >= MULTI_UNQUOTED_SAMPLE:
        return None
    return _compact(m)


_KEEP = ("ticker", "mve_collection_ticker", "yes_bid_dollars", "yes_bid_size_fp", "yes_ask_dollars", "yes_ask_size_fp", "last_price_dollars", "volume_fp")


def _compact(m: dict) -> dict:
    """Only what pricing and the row read (a whole market dict is ~5 kB of titles and rules). Strings are interned: legs repeat across combos."""
    out = {k: m.get(k) for k in _KEEP}
    out["mve_selected_legs"] = [{k: sys.intern(l[k]) if isinstance(l.get(k), str) else l.get(k) for k in ("event_ticker", "market_ticker", "side")}
                                for l in m["mve_selected_legs"]]
    return out


def price_by_game(combos: list, draw_game, release, tip_for, now: datetime, run_id: str) -> tuple[list, int]:
    """(ledger lines in ``combos`` order, games drawn): one game is simulated, its combos priced and serialised, then ``release()`` frees its
    draws before the next game. Lines are what ``build_rows`` over the whole list would give (test). Consumes ``combos``."""
    groups: dict = {}
    for i, m in enumerate(combos):
        groups.setdefault(same_game(m), []).append(i)
    lines: list = [None] * len(combos)
    for suf, idx in groups.items():
        g = draw_game(suf)
        for i in idx:
            lines[i] = json.dumps(build_rows([combos[i]], lambda _s: g, tip_for, now, run_id)[0]) + "\n"
            combos[i] = None
        g = None
        release()
    return lines, len(groups)


def price_multigame(draws_by_game: dict, legs: list) -> dict:
    """Joint price of a multi-game combo = PRODUCT of the per-game joint draws' probabilities (independence ACROSS games is declared, EXP-NBAMULTI-001);
    within a game the draws carry the engine's dependence. legs = [(market_ticker, side, game_suffix)]. A game with an unpriced leg makes ``p_all`` None
    (the product of the priced subsets is still logged: an upper bound on the full combo)."""
    by_game: dict = {}
    for t, sd, g in legs:
        by_game.setdefault(g, []).append((t, sd))
    parts = {g: CP.price_kalshi_combo(draws_by_game[g], gl) for g, gl in by_game.items()}
    flags, unpriced, n_priced, n_draws = [], [], 0, None
    p_all, p_sub, p_naive, rel2, resolved = 1.0, 1.0, 1.0, 0.0, True
    all_priced, any_priced = True, False
    for g, r in parts.items():
        flags += r["flags"]
        n_priced += len(r["legs_priced"])
        n_draws = r["n_draws"] if n_draws is None else min(n_draws, r["n_draws"])
        unpriced += [(u["ticker"], u["reason"]) for u in r["legs_unpriced"]]
        if r["p_priced_subset"] is None:
            all_priced = False
            continue
        any_priced = True
        p_sub *= r["p_priced_subset"]
        p_naive *= r["p_naive"]
        resolved = resolved and bool(r["resolved"])
        if r["p_priced_subset"] > 0 and r["mc_se"] is not None:
            rel2 += (r["mc_se"] / r["p_priced_subset"]) ** 2
        if r["p_all"] is None:
            all_priced = False
    if not any_priced:
        return dict(p_all=None, p_priced_subset=None, p_naive=None, lift=None, mc_se=None, resolved=False, flags=sorted(set(flags)),
                    n_priced=0, unpriced=unpriced, n_draws=n_draws or 0)
    se = p_sub * rel2 ** 0.5
    return dict(p_all=p_sub if all_priced else None, p_priced_subset=p_sub, p_naive=p_naive, lift=(p_sub / p_naive if p_naive > 0 else None), mc_se=se,
                resolved=resolved and all_priced, flags=sorted(set(flags)), n_priced=n_priced, unpriced=unpriced, n_draws=n_draws or 0)


def build_multigame_rows(combos: list, draws_cached, tip_for, now: datetime, run_id: str, box_latest: str | None = None,
                         run_cap_bytes: int = MULTI_RUN_CAP_BYTES) -> tuple[list, dict]:
    """Pure core (tested). ``draws_cached(suffix)`` returns GameDraws or None and MUST NOT compute new draws (games drawn this run only);
    ``tip_for(suffix)`` -> tip datetime|None. Returns (rows, stats). Members: NBA-only game legs on 2+ games, EARLIEST game tipping 15-60 min out (T3),
    every game already drawn. Quoted/traded combos first, then the hash sample, until ``run_cap_bytes``."""
    st = dict(seen=len(combos), not_member=0, no_tip=0, outside_window=0, undrawn=0, capped=0, rows=0, bytes=0)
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
        if not MULTI_WINDOW_MIN[0] <= first < MULTI_WINDOW_MIN[1]:
            st["outside_window"] += 1
            continue
        draws = {g: draws_cached(g) for g in games}
        if any(d is None for d in draws.values()):
            st["undrawn"] += 1
            continue
        cands.append((0 if _quoted(m) else 1, hashlib.sha256(m["ticker"].encode()).hexdigest(), m, games, mins, first, draws))
    cands.sort(key=lambda c: (c[0], c[1]))
    rows = []
    for _, _, m, games, mins, first, draws in cands:
        legs3 = [(l["market_ticker"], l["side"], _GAME_EVENT.match(l["event_ticker"]).group(1)) for l in m["mve_selected_legs"]]
        r = price_multigame(draws, legs3)
        bid, ask = _f(m, "yes_bid_dollars"), _f(m, "yes_ask_dollars")
        has_ask = 0 < ask < 1 and _f(m, "yes_ask_size_fp") > 0
        has_bid = bid > 0 and _f(m, "yes_bid_size_fp") > 0
        unp = {t for t, _ in r["unpriced"]}
        row = dict(
            run_id=run_id, ts_utc=now.isoformat(), model_id=MULTI_MODEL_ID, player_means_sha256=PLAYER_MEANS_SHA256, market_ticker=m["ticker"],
            collection=m.get("mve_collection_ticker"), games=list(games), minutes_to_tip=round(first, 1), game_minutes=[round(mins[g], 1) for g in games],
            band=band_for_horizon(first / 60.0), independence_across_games="assumed", inputs_box_latest=box_latest,
            yes_bid=bid if has_bid else None, yes_ask=ask if has_ask else None, yes_ask_size=_f(m, "yes_ask_size_fp") if has_ask else None,
            last_price=_f(m, "last_price_dollars") or None, volume=_f(m, "volume_fp"), quote_state=("bid" if has_bid else "-") + ("ask" if has_ask else "-"),
            fee_at_ask_default=(fee_default(ask) if has_ask else None), fee_multiplier_verified=False,
            engine_p=r["p_all"], p_priced_subset=r["p_priced_subset"], p_product_of_legs=r["p_naive"], lift=r["lift"], mc_se=r["mc_se"], resolved=r["resolved"],
            n_legs=len(legs3), n_priced=r["n_priced"], unpriced=[[i, dict(r["unpriced"])[t]] for i, (t, _, _) in enumerate(legs3) if t in unp],
            flags=r["flags"], n_draws=r["n_draws"], legs=[f"{t}:{sd[:1]}" for t, sd, _ in legs3])
        size = len(json.dumps(row)) + 1
        if st["bytes"] + size > run_cap_bytes:
            st["capped"] += 1
            continue
        st["bytes"] += size
        rows.append(row)
    st["rows"] = len(rows)
    return rows, st


def day_budget(state: dict, now: datetime, cap: int = MULTI_DAY_CAP_BYTES) -> int:
    """Bytes still writable today (UTC). ``state`` = {'date': 'YYYY-MM-DD', 'bytes': n}; a new date starts at 0."""
    spent = state.get("bytes", 0) if state.get("date") == now.date().isoformat() else 0
    return max(0, cap - spent)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default=str(ROOT / "data" / "raw" / "nba_props"))
    ap.add_argument("--out", default=str(ROOT / "exp_output" / "COMBO_SHADOW"))
    ap.add_argument("--no-refresh", action="store_true")
    ap.add_argument("--now")
    ap.add_argument("--draws", type=int, default=4000)
    a = ap.parse_args(argv)
    if not enabled():
        print(json.dumps({"event": "COMBO_SHADOW_OFF", "reason": "PM_COMBO_SHADOW is not on"}))
        return 0
    from prediction_market_bot.decision_trees.logging_switches import load_logging_switches
    _sw: dict = {}   # W144.4: read PM_MULTIGAME_COMBO (and ONLY it) from deploy/demo_fill.env (commented = OFF); the cron line does not source that file,
    load_logging_switches(environ=_sw)   # and the file's other logging keys (PM_NBA_BOX_SOURCE ...) must not reach the same-game path
    if "PM_MULTIGAME_COMBO" in _sw:
        os.environ.setdefault("PM_MULTIGAME_COMBO", _sw["PM_MULTIGAME_COMBO"])
    from run_nba_engine_props_shadow import refresh
    now = datetime.fromisoformat(a.now) if a.now else datetime.now(timezone.utc)
    now = now if now.tzinfo else now.replace(tzinfo=timezone.utc)
    raw = Path(a.raw)
    if not a.no_refresh:
        refresh(raw / "box.json", raw / "tips.json", now)
    run_id = now.strftime("%Y%m%dT%H%M%SZ")
    tip_for = make_tip_for(raw)   # W171.3: tips come from tips.json alone, so combos are filtered while paging, before the box store is loaded
    multi = multigame_enabled()
    multis: list = []
    n_same = [0]

    def project(m):   # keeps a compact copy of the same-game combos that get a row this run; multi-game ones go to their own list
        suf = same_game(m)
        if suf is None:
            if multi:
                x = multigame_project(m, now)
                if x is not None:
                    multis.append(x)
            return None
        n_same[0] += 1
        return None if row_minutes(m, suf, tip_for, now) is None else _compact(m)

    combos = fetch_open_combos(project=project)
    import gc
    gc.collect()   # W163.4: the page parse garbage is gone before the forecaster (box.json, grows all season) is loaded: they are no longer resident together
    peak = {"pages": peak_rss_mb()}
    cache: dict = {}
    n_rows, n_games = 0, 0
    if combos or multis:
        fc = make_forecaster(raw, now)
        gc.collect()
        peak["box_store"] = peak_rss_mb()

        def draw_game(suf):
            g = game_draws(fc, suf, a.draws, now)[0]
            if multi:   # the multi-game pass prices from these; OFF, nothing keeps them
                cache[suf] = g
            return g

        def release():
            if not multi:
                fc._draws.clear()

        lines, n_games = price_by_game(combos, draw_game, release, tip_for, now, run_id)
        n_rows = len(lines)
    else:
        lines, fc = [], None
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "NBA_SAME_GAME_COMBO.jsonl", "a") as f:
        f.writelines(lines)
    peak["rows"] = peak_rss_mb()
    ev = {"event": "COMBO_SHADOW_RUN", "rows": n_rows, "games": n_games, "ts": now.isoformat(), "peak_rss_mb": peak}
    if multi:
        try:
            st = _run_multigame(multis, cache, fc, now, run_id, out) if fc is not None else {"rows": 0, "seen": 0, "not_member": 0}
            st["seen"] += n_same[0]           # the same-game combos of the pass, counted as before (never members)
            st["not_member"] += n_same[0]
            ev["multigame"] = st
        except Exception as e:  # noqa: BLE001  (the multi-game side never takes the same-game run down)
            ev["multigame"] = {"error": repr(e)[:200]}
    print(json.dumps(ev))
    return 0


def _run_multigame(fetched: list, cache: dict, fc, now: datetime, run_id: str, out: Path) -> dict:
    """Price the multi-game combos from the draws ALREADY in ``cache`` (this run's same-game pass; no new draws) and append under the day cap."""
    sp = out / MULTI_STATE
    try:
        state = json.loads(sp.read_text())  # ledger-read-ok: a 2-key state file, not a ledger
    except (OSError, ValueError):
        state = {}
    room = day_budget(state, now)
    try:
        latest = max(g["date"] for g in fc.games.values())
    except Exception:  # noqa: BLE001
        latest = None

    def tip_for(suf):
        t = fc.kickoff_for_event("KXNBAPTS-" + suf)
        return t[0] if t else None

    rows, st = build_multigame_rows(fetched, lambda g: cache.get(g), tip_for, now, run_id, box_latest=latest, run_cap_bytes=min(MULTI_RUN_CAP_BYTES, room))
    if rows:
        with open(out / MULTI_LEDGER, "a") as f:
            for r in rows:
                f.write(json.dumps(r) + "\n")
        spent = (state.get("bytes", 0) if state.get("date") == now.date().isoformat() else 0) + st["bytes"]
        sp.write_text(json.dumps({"date": now.date().isoformat(), "bytes": spent}))
    st["day_room_before"] = room
    return st


if __name__ == "__main__":
    raise SystemExit(main())
