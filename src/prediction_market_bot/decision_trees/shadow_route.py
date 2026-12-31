"""W110.3 Part B / W111.3 Part A -- the router's decision for a pre-game shadow row. Logging only: no order path, no sizing.

Applies to rows the shadow runner writes (bands T1/T2/T3, horizon known). Does not apply to in-play rows (none are
written here). Since W111.3 the per-leaf arm map (W110.5, fit window only) decides; every row logs leaf_id, arm,
arm_source and the filters that fired. A thin or unseen leaf is logged NO_BET with the reason.
The move bin needs the ticker's previous mid: it is read from the cell's ledger tail (PM_SHADOW_DIR, default
exp_output/PREGAME_SHADOW); where that is unavailable the move bin is "na" and move_source says so.
"""
from __future__ import annotations

import os
from dataclasses import replace
import re
from functools import lru_cache
from typing import Optional

from prediction_market_bot.decision_trees import leaf_map as lm
from prediction_market_bot.decision_trees import ride
from prediction_market_bot.decision_trees.coverage import DEPTH
from prediction_market_bot.decision_trees.props_move import sport_of
from prediction_market_bot.decision_trees import placement_branch as _pb
from prediction_market_bot.decision_trees.router import Evidence, Situation, route

TAIL_BYTES = 2_000_000
_LAST_MID: dict = {}  # (cell file, size) -> {ticker: mid}
_SEEN: dict = {}  # ticker -> mid, set by this process after each decision


def tier_for_hours(h: Optional[float]) -> Optional[str]:
    """Same buckets as calib.tier (>=24 T>24h, >=6 T6-24h, >=2 T2-6h, else T0-2h)."""
    if h is None or h <= 0:
        return None
    return "T>24h" if h >= 24 else "T6-24h" if h >= 6 else "T2-6h" if h >= 2 else "T0-2h"


@lru_cache(maxsize=1)
def _ev() -> Evidence:
    return Evidence(ride=ride.load(), leaf_map=lm.default_map())


def _ledger_tail_mids(path: str) -> dict:
    import json

    out: dict = {}
    try:
        size = os.path.getsize(path)
        with open(path, "rb") as fh:
            fh.seek(max(0, size - TAIL_BYTES))
            data = fh.read().decode("utf-8", "ignore").splitlines()
        for line in data[1:] if size > TAIL_BYTES else data:
            try:
                r = json.loads(line)
                out[r["market_ticker"]] = float(r["mid"])
            except Exception:  # noqa: BLE001
                continue
    except OSError:
        return {}
    return out


def previous_mid(row: dict, ledger_path: Optional[str] = None) -> tuple:
    """(prev_mid, source). In-process memory first, then the cell ledger tail, else (None, 'unavailable').
    ledger_path (W115.3): the cell file of a writer that does not use PM_SHADOW_DIR naming (the NHL writer)."""
    t = row["market_ticker"]
    if t in _SEEN:
        return _SEEN[t], "process_memory"
    base = os.environ.get("PM_SHADOW_DIR", os.path.join("exp_output", "PREGAME_SHADOW"))
    path = ledger_path or os.path.join(base, f"{row.get('sport')}_{row.get('market_type')}_{row.get('band')}.jsonl")
    try:
        key = (path, os.path.getsize(path))
    except OSError:
        return None, "unavailable"
    if key not in _LAST_MID:
        _LAST_MID.clear()
        _LAST_MID[key] = _ledger_tail_mids(path)
    m = _LAST_MID[key].get(t)
    return (m, "ledger_tail") if m is not None else (None, "unavailable")


_NEUTRAL = ("unknown", "neutral", "mid", "calm", "")


_UNSET = object()  # GG-2175: "the caller did not say" differs from "no quote 6 to 18 hours ago"


def router_fields(row: dict, series: str, prev_mid: Optional[float] = None, filters: Optional[dict] = None,
                  filters_note: Optional[str] = None, ledger_path: Optional[str] = None,
                  depth: Optional[dict] = None, props: Optional[dict] = None, props_prev_mid=_UNSET) -> dict:
    """{'router': {...}} for a shadow row; never raises (a failure is recorded as branch ERROR).

    filters: optional {filter_name: leaf_or_bool} from nfl_engine.filters / the NBA granularity filter, computed by a
    caller that has the per-game context (W112.1: runner.run_once via filter_supply); absent -> filters_fired is [] and
    filters_note says why (the supply's note, else "no per-row filter input"). Logs the split path: the market-state leaf, then
    each tested filter condition that was kept (changed or agreed with the arm), logged only, or untested."""
    try:
        cand_prev = None
        one = _one_machine(row, prev_mid, ledger_path)  # W183.2 (OFF: nothing is read); before route_row, which updates _SEEN
        if candidate_arms_on():  # v1's route_row updates _SEEN with this row's mid, so resolve the previous mid first
            cand_prev = prev_mid if prev_mid is not None else previous_mid(row, ledger_path)[0]
        from prediction_market_bot.decision_trees import game_path as GP
        if GP.parts_on():                               # Wave 189 (PM_GAME_PATH, OFF: nothing is read); before route_row, as above
            one = {**one, **GP.decide(row, {"prev_mid": prev_mid if prev_mid is not None else previous_mid(row, ledger_path)[0], "ledger_path": ledger_path})}
        out = {"router": route_row(row, series, prev_mid, filters, filters_note, ledger_path, depth), **one}
        if candidate_arms_on():  # W120.2: shadow only; the v1 block above is what orders read and is never altered
            out["router_candidates"] = candidate_fields(row, series, cand_prev, filters, ledger_path, depth, props, props_prev_mid)
        return out
    except Exception as e:  # noqa: BLE001
        # W115.3 (GG-1939): the type name alone hid the cause of 5,390 ERROR rows on the box; the message rides along.
        return {"router": {"branch": "ERROR", "side": None, "depth": None, "tier": None,
                           "reason": (type(e).__name__ + ":" + str(e))[:160], "orders": "off"}}


def _one_machine(row: dict, prev_mid: Optional[float], ledger_path: Optional[str]) -> dict:
    """W183.2: the choice that asks about the game, logged beside the old one. {} with PM_ONE_MACHINE off (the row is unchanged) or
    with no choices cell for it. Its own try: a bad choices file or saved game never costs the row its router block."""
    from prediction_market_bot.decision_trees import line_answers as LA

    if not LA.enabled():
        return {}
    try:
        prev = prev_mid if prev_mid is not None else previous_mid(row, ledger_path)[0]
        got = LA.live(row, prev, ledger_path)
        return {} if got is None else {"router_one_machine": got}
    except Exception as e:  # noqa: BLE001
        return {"router_one_machine": {"pick": None, "error": (type(e).__name__ + ":" + str(e))[:160], "orders": "off"}}


def _nfl_splits_on() -> bool:
    from prediction_market_bot.decision_trees.filters.nfl_splits import nfl_splits_on

    return nfl_splits_on()


def _nhl_depth_on() -> bool:
    from prediction_market_bot.decision_trees.filters.nhl_depth import nhl_depth_on

    return nhl_depth_on()


def _nfl_playlevel_on() -> bool:
    from prediction_market_bot.decision_trees.filters.nfl_playlevel import nfl_playlevel_on

    return nfl_playlevel_on()


def candidate_arms_on() -> bool:
    """W120.2: logs the arm each candidate map would pick beside v1. ON by default (operator approved queue item 7, 2026-11-18 21:19 PT);
    PM_CANDIDATE_ARMS=off is the off-switch. Shadow only: orders follow v1."""
    return os.environ.get("PM_CANDIDATE_ARMS", "on").strip().lower() != "off"


# name -> (map version, sports it applies to or None for all, depth switch)
CANDIDATES = {"router_v2": ("v2", None, False), "nba_depth": ("v1+nba_depth", ("NBA",), True),
              "nhl_v2": ("nhl_v2", ("NHL",), False),
              # W121.2: NBA player-prop market-state leaves + 4 player splits (EXP-NBAPROPS-001); applies to NBA_PLAYER_* rows only
              "nba_props": ("nba_props", ("NBA",), False),
              # W122.4 (GG-1957): the pinned MLB 2027 pre-registered map's arm beside v1 on every MLB game-cell row; shadow only
              "mlb_2027": ("mlb_2027", ("MLB",), False),
              # W126.5: NFL factor splits (EXP-NFLSPLITS-001) log their leaves beside the router-v2 arm; off unless PM_NFL_SPLITS=on
              "nfl_splits": ("v2", ("NFL",), False),
              # W128.3: NFL play-level personnel / coverage / motion crosses (EXP-NFLPLAYLEVEL-001); off unless PM_NFL_PLAYLEVEL=on
              "nfl_playlevel": ("v2", ("NFL",), False),
              # W128.1: NHL goalie / referee / availability splits (EXP-NHLDEPTH-001) log their leaves beside nhl_v2's arm; ON by default (W129.1), PM_NHL_DEPTH=off is the off-switch
              "nhl_depth": ("nhl_v2", ("NHL",), False),
              # W141.2 (LEAF-MAP-V2-FWD): the pre-registered shadow challenger map beside v1 on every row; orders follow v1 only
              "leaf_challenger_w141": ("challenger_w141", None, False)}


_OWN_OVERRIDE = ("nba_depth", "nba_props")  # W147.2: candidates whose depth / prop override is their own arm


@lru_cache(maxsize=None)
def _cand_ev(version: str, depth_on: bool):
    import hashlib

    path = lm.map_path(version)
    with open(path, "rb") as fh:
        sha = hashlib.sha256(fh.read()).hexdigest()  # ledger-read-ok: frozen model / map / table committed to git (4-200 kB), changes only through a PR
    ev = Evidence(ride=ride.load(), leaf_map=lm.LeafMap.load(path), depth_on=depth_on,
                  prop_splits=lm.default_prop_splits() if version == "nba_props" else None)
    return ev, os.path.basename(path), sha


def candidate_fields(row: dict, series: str, prev_mid: Optional[float], filters: Optional[dict],
                     ledger_path: Optional[str], depth: Optional[dict], props: Optional[dict] = None,
                     props_prev_mid=_UNSET) -> dict:
    """{name: {arm, branch, side, leaf_id, reason, map, map_version, map_sha256}} for each candidate that applies to the
    row's sport. A candidate that errors logs ERROR with its message; it never blocks the row or touches v1's block."""
    out: dict = {}
    sport = str(row.get("sport", "")).upper()
    for name, (version, sports, dep) in CANDIDATES.items():
        # GG-2175: the props engine labels its rows NBAENG; the props map is keyed NBA. Only this candidate reads the real sport,
        # so every other block keeps the label it has always logged.
        c_sport = sport_of(sport) if name == "nba_props" else row.get("sport", "")
        c_prev = prev_mid if name != "nba_props" or props_prev_mid is _UNSET else props_prev_mid
        if sports is not None and str(c_sport).upper() not in sports:
            continue
        if name == "nba_props" and not str(row.get("market_type", "")).startswith("NBA_PLAYER_"):
            continue
        if name == "nfl_splits" and not _nfl_splits_on():  # W126.5: default off
            continue
        if name == "nhl_depth" and not _nhl_depth_on():  # W129.1: default on; PM_NHL_DEPTH=off turns it off
            continue
        if name == "nfl_playlevel" and not _nfl_playlevel_on():  # W128.3: default off
            continue
        rec = {"map_version": version}
        try:
            ev, fname, sha = _cand_ev(version, dep)
            rec.update(map=fname, map_sha256=sha)
            s = Situation(sport=c_sport, family=series, ticker=row["market_ticker"], event=row["event_ticker"],
                          tier=tier_for_hours(row.get("horizon_hours_to_start")), yes_bid=row["yes_bid"],
                          yes_ask=row["yes_ask"], half_spread=row.get("half_spread"), model_p=row.get("p_yes"),
                          market_type=row.get("market_type"), band=row.get("band"), prev_mid=c_prev,
                          filters=(None if name == "nba_props" else filters or None), depth=(depth or {}).get("leaves") or None,  # nba_props: EXP-NBAPROPS-002 is frozen, no live filter split reaches it
                          props=(props if name == "nba_props" else None) or None)
            r = route(s, ev)
            d = r.leaf
            rec.update(arm=d.arm if d else r.tree, branch=r.tree, side=r.side, leaf_id=d.leaf_id if d else None,
                       reason=";".join(map(str, r.reasons))[:160])
            # W147.2 (GG-2057): `arm` above is post-override and stays for old readers. map_arm is the candidate's OWN arm: the map's
            # arm with no override (nba_depth / nba_props keep their own depth / prop override, the live filter split is stripped).
            # Logging only: v1's block and every order are unaffected.
            if name in _OWN_OVERRIDE:
                r_own = route(replace(s, filters=None), ev)  # same map, same depth / prop input, live filter split off
                map_arm = r_own.leaf.arm if r_own.leaf else r_own.tree
                map_side = r_own.side
            else:
                map_arm = r.arm_map if d else r.tree
                map_side = r.side_map if d else r.side
            if name == "leaf_challenger_w141" and d is None:
                map_arm, map_side = "NO_BET", None
            rec.update(map_arm=map_arm, map_side=map_side, filter_split_overrode=bool(r.filter_overrode),
                       arm_after_filter=r.arm_after_filter, arm_after_depth=r.arm_after_depth)
            if name == "leaf_challenger_w141" and d is None:
                # W141.2: a row with no band skips the leaf map and the router falls to the legacy ride/fade/pot tables (box read
                # 12-04: 9 NHL rows logged RIDE from a map with no armed leaf). The challenger's arm is the MAP's arm only: no leaf, no bet.
                rec.update(arm="NO_BET", side=None, reason="map_not_applied_no_band:" + rec["reason"][:120])
            if name == "nfl_splits":  # W126.5: tag only; the arm is router v2's, the split leaves are logged, never acted on
                rec.update(split_leaves=props or None, split_applied=False)
            if name == "nhl_depth":  # W128.1: tag only; the arm is nhl_v2's, the leaves are logged (None = no Muse data: abstain), never acted on
                from prediction_market_bot.decision_trees.filters.nhl_depth import depth_for_row
                _d = depth_for_row(row)  # W129.1: (leaves, expected_starters) from the event store prior + Muse; None = nothing knows the game
                rec.update(split_leaves=_d[0] if _d else None, expected_starters=_d[1] if _d else None, split_applied=False)
            if name == "nfl_playlevel":  # W128.3: tag only; the arm is router v2's, the cross leaves are logged, never acted on
                rec.update(playlevel_leaves=props or None, playlevel_applied=False)
            if name == "nba_props":  # W121.2: which splits fired and whether they are BH-earned, and the leaves that were logged only
                ps = r.prop_split
                rec.update(prop_leaves=props or None, prop_split_kept=ps["kept"] if ps else [], prop_split_earned=ps["earned"] if ps else [],
                           prop_split_applied=bool(ps and ps["arm"] and not ps["conflict"]), prop_split_conflict=bool(ps and ps["conflict"]))
        except Exception as e:  # noqa: BLE001
            rec.update(arm="ERROR", branch="ERROR", side=None, leaf_id=None, reason=(type(e).__name__ + ":" + str(e))[:160])
        out[name] = rec
    pot = pot_of_gold_candidate(row, series)  # W122.2: a new key only; applies to pot-of-gold price buckets
    if pot is not None:
        out["pot_of_gold"] = pot
    return out


_POT_TABLE = "longshot_cells_w122.toml"
_DATE_TK = re.compile(r"-(\d{2})([A-Z]{3})(\d{2})(\d{4})?")
_MON = {m: i + 1 for i, m in enumerate("JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split())}


def _pot_tier(row: dict) -> Optional[str]:
    """Time tier in calib.tier's vocabulary, from the row's own fields only (no look-ahead). Tickers with HHMM (MLB) use the logged
    horizon; date-only tickers (NFL / NBA / NHL, props included) use ET calendar days from the row's ts_utc to the event date."""
    m = _DATE_TK.search(str(row.get("event_ticker", "")))
    if not m:
        return tier_for_hours(row.get("horizon_hours_to_start"))
    if m.group(4):
        return tier_for_hours(row.get("horizon_hours_to_start"))
    from datetime import date, datetime
    from zoneinfo import ZoneInfo
    ts = datetime.fromisoformat(str(row["ts_utc"]).replace("Z", "+00:00"))
    days = (date(2000 + int(m.group(1)), _MON[m.group(2)], int(m.group(3))) - ts.astimezone(ZoneInfo("America/New_York")).date()).days
    return None if days < 0 else "D0" if days == 0 else "D1" if days == 1 else "D2+"


@lru_cache(maxsize=1)
def _pot_table():
    import hashlib

    from prediction_market_bot.decision_trees import longshot

    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), _POT_TABLE)
    with open(path, "rb") as fh:
        sha = hashlib.sha256(fh.read()).hexdigest()  # ledger-read-ok: frozen model / map / table committed to git (4-200 kB), changes only through a PR
    return longshot.load(path), _POT_TABLE, sha


def pot_of_gold_candidate(row: dict, series: str) -> Optional[dict]:
    """W122.2 (B-024): the pot-of-gold arm beside v1, shadow only. Applies to a priced two-sided pre-game row whose YES mid sits in
    a pot-of-gold bucket (1-15c / 85-99c); any other row gets no key. Uses longshot.decide unchanged: orderable status only, so
    a candidate arm other than NO_BET needs a HELD_OUT / FORWARD_PASSED pre-registered cell."""
    from prediction_market_bot.decision_trees import longshot
    from prediction_market_bot.quant.longshot_bias import pot_bucket

    bid, ask = row.get("yes_bid"), row.get("yes_ask")
    if bid is None or ask is None:
        return None
    bid, ask = float(bid), float(ask)
    if not bid or not ask or ask < bid:
        return None
    mid = (bid + ask) / 2.0
    b = pot_bucket(mid)
    if b is None:
        return None
    rec = {"map_version": "pot_of_gold", "bucket": b}
    try:
        tier = _pot_tier(row)
        table, fname, sha = _pot_table()
        rec.update(map=fname, map_sha256=sha, tier=tier)
        if tier in (None, "D0"):  # the cells exclude D0 (a date-only D0 snapshot may be in play)
            rec.update(arm=longshot.NO_BET, branch="POT_OF_GOLD", side=None, leaf_id=None, reason=f"tier {tier} not measured")
            return rec
        d = longshot.decide(series, tier, mid, (ask - bid) / 2.0, table)
        c = d.cell
        rec.update(arm=d.action, branch="POT_OF_GOLD", side=d.side, leaf_id=f"{series}/{tier}/{b}" if c else None,
                   reason=d.reason[:160], cell_status=c.status if c else None)
    except Exception as e:  # noqa: BLE001
        rec.update(arm="ERROR", branch="ERROR", side=None, leaf_id=None, reason=(type(e).__name__ + ":" + str(e))[:160])
    return rec


def _depth_fields(depth: Optional[dict], ds: Optional[dict]) -> dict:
    """W119.2: depth leaves, pinned archive SHA and the depth-split verdict, logged on every NBA row (switch on or off).
    Nothing is added to rows without depth input, so non-NBA and v1 rows are byte-identical to before."""
    if not depth:
        return {}
    return {"depth_leaves": depth.get("leaves"), "depth_archive_sha": depth.get("archive_sha"),
            "depth_season": depth.get("season"), "depth_logged_only": depth.get("logged_only"),
            "depth_split_applied": bool(ds and ds["kept"] and ds["arm"] and not ds["conflict"]),
            "depth_split_kept": ds["kept"] if ds else [], "depth_split_conflict": bool(ds and ds["conflict"])}


def route_row(row: dict, series: str, prev_mid: Optional[float] = None, filters: Optional[dict] = None,
              filters_note: Optional[str] = None, ledger_path: Optional[str] = None,
              depth: Optional[dict] = None) -> dict:
    """The router block for a row. Raises on a malformed row (router_fields records that as branch ERROR)."""
    move_src = "caller"
    if prev_mid is None:
        prev_mid, move_src = previous_mid(row, ledger_path)
    s = Situation(sport=row.get("sport", ""), family=series, ticker=row["market_ticker"], event=row["event_ticker"],
                  tier=tier_for_hours(row.get("horizon_hours_to_start")), yes_bid=row["yes_bid"],
                  yes_ask=row["yes_ask"], half_spread=row.get("half_spread"), model_p=row.get("p_yes"),
                  market_type=row.get("market_type"), band=row.get("band"), prev_mid=prev_mid, filters=filters or None,
                  depth=(depth or {}).get("leaves") or None)
    r = route(s, _ev())
    d = r.leaf
    if s.mid is not None:
        _SEEN[row["market_ticker"]] = s.mid
    fired = sorted(k for k, v in (filters or {}).items() if v is True or (v and str(v) not in _NEUTRAL))
    sp = r.split
    out = {"branch": r.tree, "side": r.side, "depth": DEPTH.get(row.get("band"), "stripped"), "tier": s.tier,
           "reason": ";".join(map(str, r.reasons)), "orders": "off",
           "leaf_id": d.leaf_id if d else None, "arm": d.arm if d else None,
           "arm_source": lm.ARM_SOURCE if d else None, "thin": d.thin if d else None,
           "filters_fired": fired,
           "filters_note": None if filters is not None else (filters_note or "no per-row filter input"),
           "filters_n": len(filters) if filters else 0,
           "split_kept": sp["kept"] if sp else [], "split_logged_only": sp["logged_only"] if sp else [],
           "split_untested_n": len(sp["untested"]) if sp else 0, "split_conflict": bool(sp and sp["conflict"]),
           "arm_pre_split": r.arm_pre_split,
           "split_path": (d.leaf_id + (" > " + " > ".join(sp["kept"]) if sp and sp["kept"] else "")) if d else None,
           **_depth_fields(depth, r.depth_split),
           "move_source": move_src if prev_mid is not None else f"na:{move_src}"}
    # W172.5: the held-out net of the arm a kept split chose. Flag PM_SPLIT_NET, default OFF: the key is absent and the row is unchanged.
    from prediction_market_bot.decision_trees import split_net as _sn
    if _sn.enabled() and r.filter_overrode:
        sn = _sn.fields(s.sport.upper(), s.family, out["split_kept"])
        if sn:
            out["split_net"] = sn
    # W135.3: the placement branch (rest / cross / skip) is LOGGED on every routed row, switch on or off; it places nothing.
    out["placement_branch"] = _pb.fields(row, series, out["arm"], out["side"])
    # W138.2: the PAM / archive candidate leaf VALUES (unknown kept) so router v2's pooling can read them (weekly.split_leaves_of).
    # Flag PM_FILTER_LEAVES, default OFF: with it off the key is absent and the row is byte-identical to before.
    from prediction_market_bot.decision_trees.filter_supply import candidate_leaves, filter_leaves_on
    if filter_leaves_on():
        fl = candidate_leaves(filters)
        if fl:
            out["filter_leaves"] = fl
    # W148.3: NFL v3's weather / matchup inputs and priced shift as LOGGED-ONLY leaves (PREREG H-DEPTH-NFL-V3-1). Flag PM_NFL_V3_SPLITS, default OFF:
    # off = the key is absent and the row is byte-identical. Not in ``filters``: it cannot touch filters_n, the split path or the arm.
    from prediction_market_bot.decision_trees import nfl_v3_splits as _v3s
    if _v3s.v3_splits_on() and str(row.get("sport", "")).upper() == "NFL":
        f3 = _v3s.router_field(row, series)
        if f3:
            out[_v3s.FIELD] = f3
    return out


def hook_for(ledger_path_for=None, supply=None):
    """W115.3: the router hook for a shadow writer that does not go through pregame_shadow.runner (the NHL writer).
    Returns ``extra_for(row) -> {'router': {...}}``: filters from the supply (known before the row's ts_utc), the previous
    mid from the writer's own cell file, then the same router_fields the runner calls. Logging only; never raises."""
    def extra_for(row: dict) -> dict:
        try:
            from prediction_market_bot.decision_trees.filter_supply import default_supply
            sup = supply or default_supply()
            flt, note = sup.for_row(row)
            series = str(row.get("market_ticker", "")).split("-", 1)[0]
            path = str(ledger_path_for(row)) if ledger_path_for else None
            return router_fields(row, series, filters=flt, filters_note=note, ledger_path=path, depth=getattr(sup, "depth_for_row", lambda r: None)(row))
        except Exception as e:  # noqa: BLE001
            return {"router": {"branch": "ERROR", "side": None, "depth": None, "tier": None,
                               "reason": ("hook:" + type(e).__name__ + ":" + str(e))[:160], "orders": "off"}}
    return extra_for
