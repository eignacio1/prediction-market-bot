"""W162.2 runner: coverage first, then scoring. REPORT ONLY (no verdict, no order, no ledger, no src edit). Public Kalshi reads only ($0).

  python3 run.py coverage [--sports nba nfl nhl] [--budget-s N] [--max-games N] [--cache DIR] [--nba-raw DIR]
      Counts, per sport and family, the admissible games (tip before 2026-11-06T01:03Z) whose prop ladders have quotes at tip - 1 h. Reads no
      outcome value (a market's settled / not settled flag is all it looks at).
  python3 run.py score    [same flags]       stand-in vs the prop's own mid on every admissible ladder; engine columns when the box's NBA inputs load
  python3 run.py combos   [--pages N --sample N]    the KXMVE combo universe, quote / trade availability at tip - 1 h; scores it when it can

Resumable: every collected game is one line in <cache>/<sport>.jsonl; a rerun skips what is there. ``--budget-s`` stops cleanly and says so.
``--deadline-s N`` (W165.3) is the WHOLE run's wall clock from process start, shared by every phase: the box allows a request 900 s and ``--budget-s 3300``
ran into it (exit 124 after 15 min, nothing printed). Each phase checkpoints to <cache> (games per line; the combo listing per series; the combo sample per
ticker), so the key finishes across nights; a run that stops on the deadline prints ``STATUS: INCOMPLETE`` with what is left and scores nothing partial.
Games: NBA 2026-27 from data/reference/nba_schedule_2026_27.json, NFL from data/schedules/nfl_2026.json (both pre-floor only); NBA 2025-26 and
the engine's draws come from the box's NBA inputs (``joint_structure/nba_inputs.load(raw)``) when ``--nba-raw`` loads, else they are absent and
the report says so. NHL has no schedule file: its events come from the settled KXNHLGOAL listing, tip PROXY 23:00Z of the ticker's date.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import ppl  # noqa: E402
from prediction_market_bot.board_draws import anchor as A, legs as L, price as P, quotes as Q  # noqa: E402
from prediction_market_bot.board_draws.contract import GameDraws  # noqa: E402
from prediction_market_bot.quant import props_candles as PC  # noqa: E402
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), ".."))
from _fence import safe_out  # noqa: E402  (12_EXPLORATORY isolation)

ET = ZoneInfo("America/New_York")
MON = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()
ALIAS = {"GS": "GSW", "NY": "NYK", "NO": "NOP", "SA": "SAS", "UTAH": "UTA", "WSH": "WAS"}
WINDOW_S = 6 * 3600
SD_M, MU_T, SD_T, N_STANDIN = {"nba": 13.0, "nfl": 13.5}, {"nba": 225.0, "nfl": 45.0}, {"nba": 18.0, "nfl": 10.5}, 20000


# ---------------------------------------------------------------------------------------------------------------- universe
def universe(sport: str, repo: str = REPO) -> list:
    out = []
    if sport == "nba":
        d = json.load(open(os.path.join(repo, "data/reference/nba_schedule_2026_27.json")))
        for date, home, away, tip in d["games"]:
            h, a = ALIAS.get(home, home), ALIAS.get(away, away)
            dt = datetime.strptime(date, "%Y-%m-%d")
            out.append(dict(sport="nba", suffix=f"{dt:%y}{MON[dt.month-1]}{dt:%d}{a}{h}", tip=tip.replace("Z", ":00Z"), season="2026-27"))
    elif sport == "nfl":
        d = json.load(open(os.path.join(repo, "data/schedules/nfl_2026.json")))
        for g in d["games"]:
            dt = datetime.strptime(g["gameday"], "%Y-%m-%d")
            hh, mm = map(int, g["gametime"].split(":"))
            tip = datetime(dt.year, dt.month, dt.day, hh, mm, tzinfo=ET).astimezone(timezone.utc)
            out.append(dict(sport="nfl", suffix=f"{dt:%y}{MON[dt.month-1]}{dt:%d}{g['away']}{g['home']}", tip=tip.strftime("%Y-%m-%dT%H:%M:%SZ"), season="2026"))
    return [g for g in out if ppl.admissible(g["tip"])]


def nhl_universe(fetch, max_pages: int = 40) -> list:
    """Events of the settled KXNHLGOAL listing before the floor date. Tip PROXY: 23:00Z of the ticker's date (7 pm ET), as W161.2 did."""
    seen = {}
    for m in PC.paged(fetch, "/markets", {"series_ticker": "KXNHLGOAL", "status": "settled", "limit": 1000}, max_pages=max_pages):
        suf = m["event_ticker"].split("-", 1)[1]
        seen[suf] = suf
    out = []
    for suf in sorted(seen):
        try:
            dt = datetime.strptime(suf[:7], "%y%b%d")
        except ValueError:
            continue
        tip = f"{dt:%Y-%m-%d}T23:00:00Z"
        if ppl.admissible(tip):
            out.append(dict(sport="nhl", suffix=suf, tip=tip, season="2026-27", tip_is_proxy=True))
    return out


def engine_universe(raw: str):
    """(data, games) from the box's NBA inputs (W161.4 recipe) or (None, reason). The games carry the true tip and the engine's split label."""
    try:
        sys.path[:0] = [os.path.join(REPO, "12_EXPLORATORY", "joint_structure")]
        import nba_inputs as NIN  # noqa: E402
        data = NIN.load(raw)
    except Exception as e:  # the box's stores are not in a cloud checkout; say what failed, never guess
        return None, f"{type(e).__name__}: {str(e)[:200]}"
    games = []
    for gm in data["games"]:
        suf = gm["inp"].game_id.split(":", 1)[1]
        tip = gm["inp"].tip_utc.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        if ppl.admissible(tip):
            games.append(dict(sport="nba", suffix=suf, tip=tip, season="2025-26+", split=gm["split"], _gm=gm))
    return dict(data=data, by_suffix={g["suffix"]: g["_gm"] for g in games}), games


# ---------------------------------------------------------------------------------------------------------------- collect
def _qd(q: Q.Quote) -> dict:
    return dict(ticker=q.ticker, bid=q.yes_bid, ask=q.yes_ask, ts=q.ts)


def _quotes(rows: list) -> list:
    return [Q.Quote(r["ticker"], r["bid"], r["ask"], r["ts"], None, "kalshi_candles") for r in rows]


def collect_game(fetch, g: dict) -> dict:
    """One game: main-line quotes + every prop series' markets (count, settled flag, quote at tip - 1 h, result). Reads a settlement only after
    the admissibility assertion; ``y`` stays in the record but ``coverage`` never reads it."""
    assert ppl.admissible(g["tip"]), f"inadmissible game {g['suffix']} tip {g['tip']}"
    dec = ppl.decision_ts(g["tip"])
    t = int(Q.parse_ts(dec))
    rec = dict(sport=g["sport"], suffix=g["suffix"], tip=g["tip"], decision=dec, season=g.get("season"), tip_is_proxy=g.get("tip_is_proxy", False),
               split=g.get("split"), main=[], families={}, failed=[])
    spec = ppl.SERIES[g["sport"]]
    for kind, series_list in (("game", spec["game"]), ("props", spec["props"])):
        for s in series_list:
            mk = ppl.list_event(fetch, s, g["suffix"])
            tickers = sorted(mk)
            cs, failed = ppl.batch_candles(fetch, tickers, t - WINDOW_S, t)
            qs = Q.quotes_from_candles(cs, dec, max_age_s=Q.DEFAULT_MAX_AGE_S)
            rec["failed"] += failed
            res = {tk: m.get("result") for tk, m in mk.items()}
            if kind == "game":
                rec["main"] += [_qd(q) for q in qs]
            rec["families"][s] = dict(kind=kind, markets=len(tickers), settled=sum(1 for v in res.values() if v in ("yes", "no")), quoted=len(qs),
                                      two_sided=sum(1 for q in qs if Q.two_sided(q)), quotes=[dict(_qd(q), result=res.get(q.ticker)) for q in qs])
    return rec


STOP_AT = [None]                                  # absolute time.time() of the run's deadline (--deadline-s), or None


def left() -> float:
    return float("inf") if STOP_AT[0] is None else STOP_AT[0] - time.time()


def collect(fetch, games: list, path: str, budget_s: float, max_games: int) -> tuple:
    budget_s = min(budget_s, left())
    have = {}
    if os.path.exists(path):
        for line in open(path):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            have[r["suffix"]] = r
    todo = [g for g in games if g["suffix"] not in have]
    if max_games:
        rnd = random.Random(162)                        # seeded sample of the not-yet-collected games, so a capped run is not date-biased
        rnd.shuffle(todo)
        todo = todo[: max(0, max_games - len(have))]
    t0, done = time.time(), 0
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(safe_out(path), "a") as fh:
        for g in todo:
            if time.time() - t0 > budget_s:
                break
            r = collect_game(fetch, g)
            fh.write(json.dumps(r) + "\n")
            fh.flush()
            have[g["suffix"]] = r
            done += 1
    wanted = {g["suffix"] for g in games}
    return [r for s, r in have.items() if s in wanted], dict(universe=len(games), collected_now=done, not_collected=len(wanted - set(have)))


# ---------------------------------------------------------------------------------------------------------------- coverage
def ladders_of(rec: dict, series: str) -> dict:
    fam = rec["families"][series]
    qs = _quotes([{k: v for k, v in r.items() if k != "result"} for r in fam["quotes"]])
    res = {r["ticker"]: r.get("result") for r in fam["quotes"]}
    return ppl.ladders(qs, res)


def coverage(records: list) -> dict:
    out: dict = {}
    for sp in sorted({r["sport"] for r in records}):
        rs = [r for r in records if r["sport"] == sp]
        main_ok = 0
        for r in rs:
            m = A.select_main(_quotes(r["main"]))
            main_ok += bool(m["ml"]) and bool(m["spread"]) and bool(m["total"])
        fam_out = {}
        for s in ppl.SERIES[sp]["props"]:
            c = Counter()
            for r in rs:
                f = r["families"].get(s)
                if not f or not f["markets"]:
                    continue
                lad = ladders_of(r, s)
                scoreable = {k: v for k, v in lad.items() if len(v) >= 2}
                c["games_with_event"] += 1
                c["games_with_a_quote"] += f["two_sided"] > 0
                c["games_with_scoreable_ladder"] += bool(scoreable)
                c["games_scoreable_and_game_anchorable"] += bool(scoreable) and A.select_main(_quotes(r["main"]))["total"] != [] and bool(A.select_main(_quotes(r["main"]))["spread"]) and bool(A.select_main(_quotes(r["main"]))["ml"])
                c["markets"] += f["markets"]
                c["markets_settled"] += f["settled"]
                c["markets_two_sided_at_tip-1h"] += f["two_sided"]
                c["ladders_scoreable(>=2 rungs)"] += len(scoreable)
                c["heldout_rungs"] += sum(len(v) - 1 for v in scoreable.values())
            fam_out[s] = dict(c)
        out[sp] = dict(games_collected=len(rs), games_with_main_ml_spread_total=main_ok, tip_is_proxy=any(r["tip_is_proxy"] for r in rs),
                       games_with_failed_fetch=sum(1 for r in rs if r["failed"]), families=fam_out)
    return out


# ---------------------------------------------------------------------------------------------------------------- stand-in game draws
def standin_game_draws(sport: str, suffix: str, decision: str) -> GameDraws:
    """The W161.2 generic shape: margin ~ N(0, SD_M), total ~ N(MU_T, SD_T), independent, integer; constants fixed a priori, never fitted."""
    r = np.random.default_rng(int(hashlib.sha256(suffix.encode()).hexdigest()[:8], 16))
    m, t = r.normal(0, SD_M[sport], N_STANDIN), r.normal(MU_T[sport], SD_T[sport], N_STANDIN)
    h, a = np.rint((t + m) / 2), np.rint((t - m) / 2)
    if sport == "nba":
        tie, up = h == a, r.random(N_STANDIN) < 0.5
        h, a = np.where(tie & up, h + 1, h), np.where(tie & ~up, a + 1, a)
    return GameDraws(h, a, {}, sport=sport, game_id=f"{sport}:{suffix}", model_id="standin_generic_shape", as_of=decision)


# ---------------------------------------------------------------------------------------------------------------- score props
def _engine_cols(rec: dict, eng: dict, versions: dict):
    """{col: (draws, weights|None, status)} for the engine columns the box can build for this game; {} when it cannot."""
    gm = (eng or {}).get("by_suffix", {}).get(rec["suffix"])
    if gm is None:
        return {}
    import importlib
    B = importlib.import_module("prediction_market_bot.nba_engine.board_draws_nba")
    out = {}
    mq = _quotes(rec["main"])
    for col, ver in versions.items():
        try:
            g = B.build_game_draws(gm["inp"], eng["data"]["model"]) if ver is None else B.build_game_draws(gm["inp"], eng["data"]["model"], ver)
        except Exception as e:
            out[col] = (None, None, f"build_failed:{type(e).__name__}")
            continue
        r = A.anchor(g, A.select_main(mq, g)["ml"] + A.select_main(mq, g)["spread"] + A.select_main(mq, g)["total"], decision_ts=rec["decision"],
                     ess_floor=A.default_ess_floor(g.n), max_age_s=Q.DEFAULT_MAX_AGE_S)
        out[col] = (g, r.w if r.status == "ok" else None, r.status)
    return out


def prop_rows(records: list, eng=None, versions=None) -> tuple:
    versions = versions or {"engine": None, "engine_corr": "w161_4_nba_a"}
    rows, status = [], defaultdict(Counter)
    for rec in records:
        ec = _engine_cols(rec, eng, versions) if eng and rec["sport"] == "nba" else {}
        for col, (_, _, st) in ec.items():
            status[col][st] += 1
        for s in ppl.SERIES[rec["sport"]]["props"]:
            if s not in rec["families"] or not rec["families"][s]["markets"]:
                continue
            for (side, player, stat), rungs in ladders_of(rec, s).items():
                if len(rungs) < 2:
                    continue
                main = ppl.pick_main(rungs)
                for r in rungs:
                    if r is main:
                        continue
                    row = dict(game=rec["suffix"], sport=rec["sport"], series=s, stat=stat, player=player, line=r["line"], main_line=main["line"],
                               y=r["y"], mid=r["mid"], main_mid=main["mid"], split=rec.get("split"),
                               standin=ppl.standin_p(stat, main["line"], main["mid"], r["line"]),
                               standin_cv_lo=ppl.standin_p(stat, main["line"], main["mid"], r["line"], 0.8),
                               standin_cv_hi=ppl.standin_p(stat, main["line"], main["mid"], r["line"], 1.25),
                               engine=None, engine_corr=None, engine_rung=None, engine_corr_rung=None)
                    for col, (g, w, st) in ec.items():
                        x = None if g is None else g.players.get((side, player, stat))
                        if x is None:
                            continue
                        x = np.asarray(x)
                        row[col] = ppl.engine_p(x, r["line"], w)
                        row[col + "_rung"] = ppl.engine_rung_p(x, main["line"], main["mid"], r["line"], w)
                    if row["standin"] is not None:
                        rows.append(row)
    return rows, {k: dict(v) for k, v in status.items()}


def score_tables(rows: list) -> dict:
    out = {}
    keys = [("all", lambda r: True)] + [(sp, (lambda sp: lambda r: r["sport"] == sp)(sp)) for sp in sorted({r["sport"] for r in rows})]
    keys += [(s, (lambda s: lambda r: r["series"] == s)(s)) for s in sorted({r["series"] for r in rows})]
    for name, f in keys:
        sub = [r for r in rows if f(r)]
        if not sub:
            continue
        t = {"standin_vs_mid": ppl.table(sub, ["standin", "mid"], [("standin", "mid")]),
             "standin_vs_mid[mid 0.10-0.90]": ppl.table([r for r in sub if 0.10 <= r["mid"] <= 0.90], ["standin", "mid"], [("standin", "mid")])}
        for lo, hi in (("standin_cv_lo", "standin_cv_hi"),):
            t["standin_cv_sensitivity_logloss"] = {c: float(np.mean([ppl.ll(r[c], r["y"]) for r in sub if r[c] is not None])) for c in ("standin_cv_lo", "standin", "standin_cv_hi")}
        if any(r["engine"] is not None for r in sub):
            t["engine_set"] = ppl.table(sub, ["engine", "engine_corr", "standin", "mid"],
                                        [("engine", "mid"), ("engine", "standin"), ("engine_corr", "engine"), ("engine_corr", "standin"), ("engine_corr", "mid")])
            t["engine_set[split=test]"] = ppl.table([r for r in sub if r.get("split") == "test"], ["engine", "engine_corr", "standin", "mid"],
                                                    [("engine", "standin"), ("engine_corr", "standin"), ("engine_corr", "engine")])
            t["engine_shape_at_market_level"] = ppl.table(sub, ["engine_rung", "engine_corr_rung", "standin", "mid"],
                                                          [("engine_rung", "standin"), ("engine_corr_rung", "standin"), ("engine_rung", "mid")])
        out[name] = t
    return out


# ---------------------------------------------------------------------------------------------------------------- combos
def combo_legs(m: dict) -> list:
    """mve_selected_legs of a market dict, or rebuilt from custom_strike (historical rows carry both on some series)."""
    legs = m.get("mve_selected_legs")
    if legs:
        return legs
    cs = m.get("custom_strike") or {}
    mk, sd = (cs.get("Associated Markets") or "").split(","), (cs.get("Associated Market Sides") or "").split(",")
    return [dict(market_ticker=a, side=b) for a, b in zip(mk, sd) if a]


def _jl_read(path: str) -> dict:
    out = {}
    if path and os.path.exists(path):
        for line in open(path):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            out[r["key"]] = r["val"]
    return out


def _jl_add(path: str, key: str, val) -> None:
    with open(safe_out(path), "a") as fh:
        fh.write(json.dumps(dict(key=key, val=val), default=float) + "\n")
        fh.flush()


def combo_survey(fetch, univ: dict, pages: int, sample: int, series=ppl.COMBO_SERIES, cache_dir: str = "") -> dict:
    """Page the HISTORICAL combo listing (settled combos are served only there; no filter by game exists, so this is client-side), keep combos
    whose every leg parses to an admissible game in ``univ`` ({suffix: game}), and, for a seeded sample, look for a two-sided quote and for a
    last trade at or before tip - 1 h (earliest leg-game tip). Counts only."""
    listed, keep, incomplete = Counter(), [], []
    lpath = os.path.join(cache_dir, "combo_listing.jsonl") if cache_dir else ""
    done_series = _jl_read(lpath)                          # {series_pages: {listed, keep}}: a series is listed whole or not at all (W165.3)
    for s in series:
        ck = f"{s}|pages={pages}|univ={len(univ)}"
        if ck in done_series:
            listed[s] += done_series[ck]["listed"]
            keep += done_series[ck]["keep"]
            continue
        if left() < 60:
            incomplete.append(f"listing:{s}")
            continue
        n_listed, kept = 0, []
        for m in PC.paged(fetch, "/historical/markets", {"series_ticker": s, "limit": 1000}, max_pages=pages):
            n_listed += 1
            c = L.parse_combo(dict(m, mve_selected_legs=combo_legs(m)))
            suff = {gk.split(":", 1)[1] for gk in c.games}
            if c.n_unparsed or not suff or not all(x in univ for x in suff):
                continue
            kept.append(dict(ticker=m["ticker"], series=s, suffixes=sorted(suff), n_legs=len(c.legs), same_game=c.same_game, result=m.get("result"),
                             volume=float(m.get("volume_fp") or 0), legs=combo_legs(m)))
        listed[s] += n_listed
        keep += kept
        if lpath:
            _jl_add(lpath, ck, dict(listed=n_listed, keep=kept))
    out = dict(listed=dict(listed), pages_cap=pages, in_universe=len(keep), same_game=sum(k["same_game"] for k in keep),
               multigame=sum(not k["same_game"] for k in keep), games_with_a_combo=len({x for k in keep for x in k["suffixes"]}), sample=[])
    traded = [k for k in keep if k["volume"] > 0]          # a trade at or before tip - 1 h needs a trade at all: a necessary condition, not an outcome
    out["in_universe_ever_traded"] = len(traded)
    smp = random.Random(162).sample(traded, min(sample, len(traded)))
    c = Counter()
    spath = os.path.join(cache_dir, "combo_sample.jsonl") if cache_dir else ""
    have = _jl_read(spath)                                 # per-ticker checkpoint: {ticker: {quote, trade, decision, nc}}
    for k in smp:
        tip = min(univ[x]["tip"] for x in k["suffixes"])
        dec = ppl.decision_ts(tip)
        t = int(Q.parse_ts(dec))
        if k["ticker"] in have:
            v = have[k["ticker"]]
            q, tr, nc = v["quote"], v["trade"], v["no_candle"]
        else:
            if left() < 45:
                incomplete.append("sample")
                break
            cs = sorted(PC.fetch_candles_one(fetch, k["ticker"], t - WINDOW_S, t, 1), key=lambda x: x["end_period_ts"])
            q, tr, nc = PC.quote_at(cs, t), ppl.last_trade_at(cs, t), not cs
            if spath:
                _jl_add(spath, k["ticker"], dict(quote=q, trade=tr, no_candle=nc))
        c["sampled"] += 1
        c["two_sided_quote_at_tip-1h"] += q is not None
        c["trade_price_within_6h_before_tip-1h"] += tr is not None
        c["no_candle_in_window"] += nc
        out["sample"].append(dict(ticker=k["ticker"], quote=q, trade=tr, same_game=k["same_game"], n_legs=k["n_legs"], suffixes=k["suffixes"],
                                  result=k["result"], legs=k["legs"], decision=dec))
    out["sample_counts"] = dict(c)
    out["incomplete"] = sorted(set(incomplete))
    return out


def _standin_joint(rec: dict, legs: list, g: GameDraws, w) -> tuple:
    """(joint, product of marginals) for the stand-in: the anchored generic draws price the full-game legs together (their margin / total
    dependence is only what the generic shape implies); every player leg is an independent generic-shape marginal anchored at that player's
    main rung. None when a player leg's ladder is not in the record (a stat or player the ladders do not carry)."""
    lad = {}
    for s_ in ppl.SERIES[rec["sport"]]["props"]:
        if s_ in rec["families"] and rec["families"][s_]["markets"]:
            lad.update(ladders_of(rec, s_))
    game_legs = [l for l in legs if l.kind != "player"]
    joint = prod = 1.0
    if game_legs:
        j = P.price_joint(g, game_legs, w)
        if j["p_all"] is None:
            return None, None
        joint, prod = j["p_all"], j["p_naive"]
    for l in legs:
        if l.kind != "player":
            continue
        rungs = lad.get((l.side, l.player, l.stat))
        if not rungs:
            return None, None
        main = ppl.pick_main(rungs)
        p = ppl.standin_p(l.stat, main["line"], main["mid"], l.line)
        if p is None:
            return None, None
        p = p if l.yes else 1 - p
        joint, prod = joint * p, prod * p
    return joint, prod


def combo_rows(sample: list, recs: dict, eng=None) -> tuple:
    """Parlay rows for SAME-GAME combos whose legs are full-game legs and / or player legs of the four prop families, game collected.
    bar = the last TRADE price (a combo has no mid: see combo_survey). Models: stand-in (``_standin_joint``), and on the box engine / engine_corr
    (NBA draws, the game anchor's weights; every leg priced from one draw index, so dependence survives). joint = the model's P(all legs);
    prod = the product of that model's own marginals (independence)."""
    rows, why = [], Counter()
    for k in sample:
        if k["trade"] is None or k["result"] not in ("yes", "no"):
            why["no_trade_price_or_result"] += 1
            continue
        if not k["same_game"] or len(k["suffixes"]) != 1:
            why["not_same_game"] += 1
            continue
        suf = k["suffixes"][0]
        rec = recs.get(suf)
        if rec is None:
            why["game_not_collected"] += 1
            continue
        legs = [L.parse_ticker(l["market_ticker"], l.get("side", "yes")) for l in k["legs"]]
        if any(l.kind not in ("ml", "spread", "total", "team_total", "player") or l.period is not None for l in legs):
            why["has_period_or_unmodelled_leg"] += 1
            continue
        row = dict(game=suf, ticker=k["ticker"], y=1.0 if k["result"] == "yes" else 0.0, bar=k["trade"]["price"], n_legs=len(legs),
                   n_player_legs=sum(l.kind == "player" for l in legs), split=rec.get("split"))
        mq = _quotes(rec["main"])
        sg = standin_game_draws(rec["sport"], suf, rec["decision"])
        sm = A.select_main(mq, sg)
        r = A.anchor(sg, sm["ml"] + sm["spread"] + sm["total"], decision_ts=rec["decision"], ess_floor=A.default_ess_floor(sg.n), max_age_s=Q.DEFAULT_MAX_AGE_S)
        row["standin_joint"], row["standin_prod"] = _standin_joint(rec, legs, sg, r.w if r.status == "ok" else None)
        row["standin"] = row["standin_joint"]
        if row["standin"] is None:
            why["standin_unpriced"] += 1
            continue
        if eng and rec["sport"] == "nba" and suf in eng["by_suffix"]:
            import importlib
            B = importlib.import_module("prediction_market_bot.nba_engine.board_draws_nba")
            for m, ver in (("engine", None), ("engine_corr", "w161_4_nba_a")):
                try:
                    g = B.build_game_draws(eng["by_suffix"][suf]["inp"], eng["data"]["model"]) if ver is None else \
                        B.build_game_draws(eng["by_suffix"][suf]["inp"], eng["data"]["model"], ver)
                except Exception as e:
                    why[f"{m}_build_failed:{type(e).__name__}"] += 1
                    continue
                sm = A.select_main(mq, g)
                ra = A.anchor(g, sm["ml"] + sm["spread"] + sm["total"], decision_ts=rec["decision"], ess_floor=A.default_ess_floor(g.n), max_age_s=Q.DEFAULT_MAX_AGE_S)
                j = P.price_joint(g, legs, ra.w if ra.status == "ok" else None)
                row[m], row[f"{m}_joint"], row[f"{m}_prod"], row[f"{m}_status"] = j["p_all"], j["p_all"], j["p_naive"], ra.status
        rows.append(row)
    return rows, dict(why)


def combo_tables(rows: list) -> dict:
    out = {"standin_vs_bar": ppl.table(rows, ["standin", "bar"], [("standin", "bar")]), "lift": ppl.lift_summary(rows, ["standin", "engine", "engine_corr"])}
    if any(r.get("engine") is not None for r in rows):
        out["engine_set"] = ppl.table(rows, ["engine", "engine_corr", "standin", "bar"],
                                      [("engine", "standin"), ("engine_corr", "engine"), ("engine_corr", "standin"), ("engine", "bar"), ("engine_corr", "bar"), ("standin", "bar")])
    return out


# ---------------------------------------------------------------------------------------------------------------- main
def run_combos(a, fetch, games: list, eng, notes: dict) -> dict:
    univ = {g["suffix"]: g for g in games}
    res = combo_survey(fetch, univ, a.pages, a.sample, cache_dir=a.cache)
    res["notes"] = notes
    if res.get("incomplete"):
        print("\nCOMBOS: STATUS: INCOMPLETE", json.dumps(dict(waiting_on=res["incomplete"], sampled_so_far=res["sample_counts"].get("sampled", 0), seconds_left=round(left()))), flush=True)
        if a.out and a.cmd == "combos":
            json.dump(dict(res, status="INCOMPLETE"), open(safe_out(a.out), "w"), indent=1, default=float)
        return res
    touched = sorted({s for k in res["sample"] if k["trade"] is not None and k["same_game"] for s in k["suffixes"]})
    recs, prog = collect(fetch, [univ[s] for s in touched], os.path.join(a.cache, "combo_games.jsonl"), a.budget_s, 0)
    if prog["not_collected"]:
        res.update(game_collect=prog, status="INCOMPLETE")
        print("\nCOMBOS: STATUS: INCOMPLETE", json.dumps(dict(waiting_on="combo_games", game_collect=prog, seconds_left=round(left()))), flush=True)
        return res
    rows, why = combo_rows(res["sample"], {r["suffix"]: r for r in recs}, eng)
    res.update(game_collect=prog, scored_combos=len(rows), not_scored=why, tables=combo_tables(rows) if rows else {})
    print("\nCOMBOS:", json.dumps({k: v for k, v in res.items() if k != "sample"}, indent=1, default=float))
    if a.out and a.cmd == "combos":
        json.dump(res, open(safe_out(a.out), "w"), indent=1, default=float)
    return res


def fmt_cov(cov: dict) -> str:
    lines = []
    for sp, d in cov.items():
        lines.append(f"\n{sp.upper()}: games collected {d['games_collected']} | with main ML + spread + total quoted at tip-1h {d['games_with_main_ml_spread_total']} | "
                     f"games with a failed fetch {d['games_with_failed_fetch']}" + (" | TIP IS A PROXY" if d["tip_is_proxy"] else ""))
        lines.append("  family | games w/ event | games w/ quote | games w/ scoreable ladder | + game-anchorable | markets | settled | two-sided | ladders>=2 rungs | held-out rungs")
        for s, c in d["families"].items():
            lines.append(f"  {s} | {c.get('games_with_event', 0)} | {c.get('games_with_a_quote', 0)} | {c.get('games_with_scoreable_ladder', 0)} | "
                         f"{c.get('games_scoreable_and_game_anchorable', 0)} | {c.get('markets', 0)} | {c.get('markets_settled', 0)} | "
                         f"{c.get('markets_two_sided_at_tip-1h', 0)} | {c.get('ladders_scoreable(>=2 rungs)', 0)} | {c.get('heldout_rungs', 0)}")
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["coverage", "score", "combos"])
    ap.add_argument("--sports", nargs="*", default=["nba", "nfl"])
    ap.add_argument("--budget-s", type=float, default=2400)
    ap.add_argument("--deadline-s", type=float, default=0, help="whole-run wall clock from start, shared by every phase; the box allows 900 s, so its key passes 720")
    ap.add_argument("--max-games", type=int, default=0)
    ap.add_argument("--cache", default="12_EXPLORATORY/props_parlays/out")
    ap.add_argument("--nba-raw", default="")
    ap.add_argument("--pages", type=int, default=30)
    ap.add_argument("--sample", type=int, default=200)
    ap.add_argument("--out", default="")
    ap.add_argument("--sleep", type=float, default=0.35)
    ap.add_argument("--combos", action="store_true", help="after score: also the combo survey and its scoring")
    a = ap.parse_args(argv)
    STOP_AT[0] = time.time() + a.deadline_s if a.deadline_s else None
    fetch = PC.make_fetch(sleep=a.sleep)
    games, notes, eng = [], {}, None
    for sp in a.sports:
        if sp == "nhl":
            games += nhl_universe(fetch)
        else:
            games += universe(sp)
    if a.nba_raw == "auto":                        # the box's NBA_EVENTS raw store: first candidate that exists (not verified from a cloud checkout)
        cands = [os.path.join(REPO, "exp_output", "NBA_EVENTS", "raw"), os.path.join(REPO, "exp_output", "NBA_EVENTS")]
        a.nba_raw = next((c for c in cands if os.path.isdir(c)), "")
        if not a.nba_raw:
            notes["engine_inputs"] = f"NOT LOADED (none of {cands} exists); engine columns are absent from this run"
    if "nba" in a.sports and a.nba_raw:
        eng, g2 = engine_universe(a.nba_raw)
        if eng is None:
            notes["engine_inputs"] = f"NOT LOADED ({g2}); engine columns are absent from this run"
        else:
            have = {g["suffix"] for g in games}
            games += [g for g in g2 if g["suffix"] not in have]
            for g in games:
                g.pop("_gm", None)
            notes["engine_inputs"] = f"loaded: {len(g2)} admissible games with engine inputs"
    elif "nba" in a.sports and "engine_inputs" not in notes:
        notes["engine_inputs"] = "not requested (--nba-raw absent): engine columns are absent from this run"
    games = [dict((k, v) for k, v in g.items() if k != "_gm") for g in games]
    if a.cmd == "combos":
        run_combos(a, fetch, games, eng, notes)
        return
    records, prog = [], {}
    for sp in a.sports:
        gs = [g for g in games if g["sport"] == sp]
        r, p = collect(fetch, gs, os.path.join(a.cache, f"{sp}.jsonl"), a.budget_s / max(1, len(a.sports)), a.max_games)
        records += r
        prog[sp] = p
    out = dict(progress=prog, notes=notes, coverage=coverage(records))
    print(json.dumps(dict(progress=prog, notes=notes), indent=1))
    print(fmt_cov(out["coverage"]))
    left_over = {sp: p["not_collected"] for sp, p in prog.items() if p["not_collected"]}
    if left_over and a.cmd == "score":                   # a partial population is not scored: the table would be a different sample every night
        out["status"] = "INCOMPLETE"
        print("\nSTATUS: INCOMPLETE", json.dumps(dict(games_not_collected=left_over, seconds_left=round(left()), next="rerun the same key; it resumes from the cache")), flush=True)
        if a.out:
            json.dump(out, open(safe_out(a.out), "w"), indent=1, default=float)
        return
    if a.cmd == "score":
        rows, status = prop_rows(records, eng)
        out["anchor_status"], out["rows"], out["tables"] = status, len(rows), score_tables(rows)
        print("\nANCHOR STATUS (game anchor of the engine draws):", json.dumps(status))
        print("scored held-out prop rungs:", len(rows))
        for name, t in out["tables"].items():
            for k, v in t.items():
                print(f"\n[{name}] {k}")
                print(json.dumps({m: ([round(x, 4) for x in z] if isinstance(z, list) else (round(z, 4) if isinstance(z, float) else z)) for m, z in v.items()}))
    if a.cmd == "score" and a.combos:
        out["combos"] = run_combos(a, fetch, games, eng, notes)
        if out["combos"].get("status") == "INCOMPLETE" or out["combos"].get("incomplete"):
            out["status"] = "INCOMPLETE"
    if "status" not in out:
        print("\nSTATUS: COMPLETE", flush=True)
    if a.out:
        json.dump(out, open(safe_out(a.out), "w"), indent=1, default=float)


if __name__ == "__main__":
    main()
