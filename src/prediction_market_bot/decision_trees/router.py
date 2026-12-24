"""W90.2 router: sends one market situation to FADE, RIDE, POT_OF_GOLD, MOMENTUM_FOLLOW, MOMENTUM_FADE or NO_BET.

Pure function of (situation, evidence). A tree gets traffic only when measured evidence supplied by the caller
says it should: no skill record -> no FADE; no ride-table cell with a positive net lower bound -> no RIDE; no
transition table -> no MOMENTUM; no HELD_OUT/FORWARD_PASSED longshot cell -> no POT_OF_GOLD (W106.1; precedence
pre-registered in 12_EXPLORATORY/pot_of_gold/ROUTER_PRECEDENCE.md). Everything else is NO_BET with reason codes. Nothing here sizes, places or logs.

When it applies: a pre-game, two-sided, priced market whose family has an evidence record. When it doesn't: in-play
markets, one-sided books, date-only tickers on game day (NFL D0) -- those are NO_BET by construction.
"""
from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import Mapping, Optional, Protocol, Sequence

from prediction_market_bot.decision_trees import longshot, ride
from prediction_market_bot.decision_trees.ride import RideCell, RideTable  # noqa: F401  (re-exported)
from prediction_market_bot.quant.money import net_edge

FADE, RIDE = "FADE", "RIDE"
MOMENTUM_FOLLOW, MOMENTUM_FADE = "MOMENTUM_FOLLOW", "MOMENTUM_FADE"
POT_OF_GOLD = "POT_OF_GOLD"
NO_BET = "NO_BET"
TREES = (FADE, RIDE, POT_OF_GOLD, MOMENTUM_FOLLOW, MOMENTUM_FADE, NO_BET)

PRICE_MIN, PRICE_MAX = 0.01, 0.99
TIGHT_HALF_SPREAD = 0.01  # W89.2 book-class definition: tight = half-spread <= 1c


@dataclass(frozen=True)
class Situation:
    sport: str
    family: str  # series ticker, e.g. KXMLBHIT
    ticker: str
    event: str
    tier: Optional[str]  # time-to-start tier (W89.2 calib.tier); None = started / unparseable
    yes_bid: Optional[float]
    yes_ask: Optional[float]
    half_spread: Optional[float] = None
    model_p: Optional[float] = None
    move_1h: Optional[float] = None  # 1h change in yes mid
    t3: Optional[str] = None  # ADR-0014 overlay: CONFIRM | FADE | NEUTRAL
    market_type: Optional[str] = None  # W111.3: leaf-map coordinates (with band and prev_mid)
    band: Optional[str] = None
    prev_mid: Optional[float] = None  # the same ticker's previous logged mid, for the leaf's move bin
    filters: Optional[Mapping] = None  # W112.1: {filter_name: leaf_label} from the sport's adapter (None = none supplied)
    depth: Optional[Mapping] = None  # W119.2: NBA depth leaves; routes only when PM_LEAF_MAP_VERSION carries +nba_depth
    props: Optional[Mapping] = None  # W121.2: NBA prop split leaves (minutes_trend / zone_defence / pace / rest); candidate only
    engine_delta: Optional[float] = None  # W162.4: RAW engine p minus devigged market p (YES side); None = not supplied (today). Routes only when Evidence.delta_splits is set
    facts: Optional[Mapping] = None  # W177.2: the row's reason facts as of its time; read only when PM_REASON_SCORE is on

    @property
    def mid(self) -> Optional[float]:
        if self.yes_bid is None or self.yes_ask is None:
            return None
        return (self.yes_bid + self.yes_ask) / 2.0


@dataclass(frozen=True)
class Skill:
    """Model-vs-market evidence for a (sport, family). weight = clip(1 - Bm/Bk, 0, 1); ci_lo = lower bound of
    (market Brier - model Brier); n = games scored."""
    weight: float
    ci_lo: Optional[float]
    n: int


@dataclass(frozen=True)
class MomentumCell:
    tree: str  # MOMENTUM_FOLLOW | MOMENTUM_FADE
    min_move: float
    net_lo: float


@dataclass
class Evidence:
    skill: Mapping[tuple, Skill] = field(default_factory=dict)  # (sport, family) -> Skill
    ride: Optional[RideTable] = None
    momentum: Sequence[MomentumCell] = ()
    longshot: Optional[longshot.Table] = None  # None -> the shipped longshot_cells.toml (all IN_SAMPLE today)
    leaf_map: Optional[object] = None  # W111.3: a leaf_map.LeafMap; when set and the situation has a band, it decides
    filter_splits: Optional[object] = None  # W112.1: a leaf_map.FilterSplits; None -> the shipped filter_splits.json
    prop_splits: Optional[object] = None  # W121.2: a leaf_map.PropSplits; None -> prop splits do not apply (v1 path untouched)
    depth_on: Optional[bool] = None  # W120.2: candidate "+nba_depth" arm without the env switch; None -> leaf_map.depth_enabled()
    delta_splits: Optional[object] = None  # W162.4: a leaf_map.DeltaSplits; None -> the engine-delta split does not apply (default OFF, route() unchanged)


@dataclass(frozen=True)
class Route:
    tree: str
    side: Optional[str]
    reasons: tuple
    agreed: bool = False
    cell: Optional[object] = None  # the measured cell behind a POT_OF_GOLD route (carries its status for the order gate)
    leaf: Optional[object] = None  # W111.3: the leaf_map.LeafDecision behind the route (leaf_id, verbatim arm, held-out stats)
    split: Optional[dict] = None  # W112.1: the filter-split lookup (kept / logged_only / untested / arm / conflict) when filters came in
    arm_pre_split: Optional[str] = None  # the market-state leaf's own arm before a kept split replaced it
    depth_split: Optional[dict] = None  # W119.2: the depth-split lookup when the switch is on and the row carried depth leaves
    prop_split: Optional[dict] = None  # W121.2: the prop-split lookup when a candidate supplied PropSplits and the row carried prop leaves
    delta_split: Optional[dict] = None  # W162.4: the delta-split lookup when a candidate supplied DeltaSplits and the situation carried engine_delta (not in route_record)
    # W147.2 (GG-2057), logging only: the arm at each stage, so a reader can tell the map's own arm from an override. Nothing reads these to route or order.
    arm_map: Optional[str] = None  # the leaf map's own arm, before any filter / depth / prop override
    side_map: Optional[str] = None
    arm_after_filter: Optional[str] = None  # after the live filter_splits.json KEPT split (== arm_map when none applied)
    arm_after_depth: Optional[str] = None  # after the depth split
    filter_overrode: bool = False  # True when the live filter split replaced the arm
    arm_cost: Optional[dict] = None  # W166.3: the frozen arm-cost row (taker cost, fill share, evidence id) for (tree, family); set only when PM_ARM_COST_TABLE is on and the pair was measured. Annotation only: never changes tree, side or size
    reason: Optional[dict] = None  # W177.2: the reason-score record (PM_REASON_SCORE); None when the switch is off or the row is not covered


def book_classes(s: Situation) -> tuple:
    """Book classes a situation belongs to, most specific first; the 'all' view always applies."""
    hs = s.half_spread if s.half_spread is not None else (s.yes_ask - s.yes_bid) / 2.0
    return ("tight" if hs <= TIGHT_HALF_SPREAD else "wide", "all")


def _disqualify(s: Situation) -> Optional[str]:
    if s.yes_bid is None or s.yes_ask is None or s.yes_bid <= 0 or s.yes_ask >= 1 or s.yes_ask < s.yes_bid:
        return "no_two_sided_book"
    if s.tier is None:
        return "started_or_unparseable"
    if s.tier == "D0":
        return "date_only_game_day"
    m = s.mid
    if m < PRICE_MIN or m > PRICE_MAX:
        return "price_extreme"
    return None


def _fade(s: Situation, ev: Evidence):
    sk = ev.skill.get((s.sport, s.family))
    if sk is None or s.model_p is None:
        return None, "fade:no_skill_record_or_model_p"
    if not (sk.weight > 0 and sk.ci_lo is not None and sk.ci_lo > 0):
        return None, "fade:no_measured_skill"
    e = net_edge(s.model_p, s.yes_bid, s.yes_ask)
    if e["edge"] <= 0:
        return None, "fade:no_net_edge"
    return e["side"], "fade:measured_skill_and_edge"


def _ride(s: Situation, ev: Evidence):
    d = ride.decide(s.family, s.tier, s.mid, s.half_spread, ev.ride, book_classes(s))
    return d.side, d.reason


_DEFAULT_LONGSHOT: Optional[longshot.Table] = None


def _pot(s: Situation, ev: Evidence):
    global _DEFAULT_LONGSHOT
    t = ev.longshot
    if t is None:
        if _DEFAULT_LONGSHOT is None:
            _DEFAULT_LONGSHOT = longshot.load()
        t = _DEFAULT_LONGSHOT
    hs = s.half_spread if s.half_spread is not None else (s.yes_ask - s.yes_bid) / 2.0
    d = longshot.decide(s.family, s.tier, s.mid, hs, t)
    if d.action == longshot.NO_BET:
        return None, f"longshot:{d.reason}", d.cell
    return d.side, f"longshot:{d.action}", d.cell


def _momentum(s: Situation, ev: Evidence):
    if not ev.momentum or s.move_1h is None:
        return None, None, "momentum:no_table"
    for c in ev.momentum:
        if c.net_lo > 0 and abs(s.move_1h) >= c.min_move:
            up = s.move_1h > 0
            follow = c.tree == MOMENTUM_FOLLOW
            side = "yes" if up == follow else "no"
            return c.tree, side, "momentum:measured_transition"
    return None, None, "momentum:no_cell"


def _route_leaf(s: Situation, ev: Evidence) -> Route:
    """The per-leaf arm map decides (W111.3). Only the book and price-extreme checks apply: the band comes from the
    row, so the date-only (D0) ticker bound does not; the arm is read from the map's fit window, so the order gate's
    IN_SAMPLE status does not block the LOGGED arm (orders stay off in the caller). The legacy router result is kept
    in the reasons when it disagrees."""
    if s.yes_bid is None or s.yes_ask is None or s.yes_bid <= 0 or s.yes_ask >= 1 or s.yes_ask < s.yes_bid:
        return Route(NO_BET, None, ("no_two_sided_book",))
    if s.mid < PRICE_MIN or s.mid > PRICE_MAX:
        return Route(NO_BET, None, ("price_extreme",))
    from prediction_market_bot.decision_trees import leaf_map as lm

    row = lm.LeafMap.row_for(s.sport, s.market_type or "", s.band, s.mid, s.prev_mid,
                             ticker=s.ticker, yes_bid=s.yes_bid, yes_ask=s.yes_ask)
    d = ev.leaf_map.decide(row, s.model_p)
    arm_map, side_map = d.arm, d.side
    split, pre = None, None
    filter_overrode = False
    if s.filters:  # W112.1: leaf = market-state leaf x filter condition; only KEPT (tested per leaf) splits change the arm
        fs = ev.filter_splits if ev.filter_splits is not None else lm.default_splits()
        split = fs.lookup(s.sport.upper(), s.family, dict(s.filters))
        if split["arm"] and not d.thin and d.known and split["arm"] != d.arm:
            pre = d.arm
            d = ev.leaf_map.decide(row, s.model_p, arm_override=split["arm"])
            d = replace(d, reason=f"split_arm:{split['arm']};{d.reason}")
            filter_overrode = True
    arm_after_filter = d.arm
    dsplit = None
    if s.depth and (ev.depth_on if ev.depth_on is not None else lm.depth_enabled()):  # W119.2: depth splits (EXP-NBADEPTH-001), switch-gated; v1 path above is untouched when off
        dsplit = lm.default_depth_splits().lookup(s.market_type or "", s.band or "", dict(s.depth))
        prior = split["arm"] if split else None
        if (dsplit["arm"] and not dsplit["conflict"] and not (split and split["conflict"])
                and (prior is None or prior == dsplit["arm"]) and not d.thin and d.known and dsplit["arm"] != d.arm):
            pre = pre or d.arm
            d = ev.leaf_map.decide(row, s.model_p, arm_override=dsplit["arm"])
            d = replace(d, reason=f"depth_arm:{dsplit['arm']};{d.reason}")
        elif dsplit["arm"] and prior and prior != dsplit["arm"]:
            dsplit = {**dsplit, "conflict": True}  # depth and the live split disagree: nothing changes
    arm_after_depth = d.arm
    psplit = None
    if s.props and ev.prop_splits is not None:  # W121.2: prop splits (EXP-NBAPROPS-001); only a candidate sets ev.prop_splits
        psplit = ev.prop_splits.lookup(d.leaf_id, dict(s.props))
        prior = split["arm"] if split else None
        if (psplit["arm"] and not psplit["conflict"] and not (split and split["conflict"])
                and (prior is None or prior == psplit["arm"]) and not d.thin and d.known and psplit["arm"] != d.arm):
            pre = pre or d.arm
            d = ev.leaf_map.decide(row, s.model_p, arm_override=psplit["arm"])
            d = replace(d, reason=f"prop_arm:{psplit['arm']};{d.reason}")
        elif psplit["arm"] and prior and prior != psplit["arm"]:
            psplit = {**psplit, "conflict": True}
    xsplit = None
    if s.engine_delta is not None and ev.delta_splits is not None:  # W162.4: engine-delta split (H-ANCHOR-CMP-1); only a candidate sets ev.delta_splits
        xsplit = ev.delta_splits.lookup(d.leaf_id, s.engine_delta)
        prior = split["arm"] if split else None
        if (xsplit["arm"] and not xsplit["conflict"] and not (split and split["conflict"])
                and (prior is None or prior == xsplit["arm"]) and not d.thin and d.known and xsplit["arm"] != d.arm):
            pre = pre or d.arm
            d = ev.leaf_map.decide(row, s.model_p, arm_override=xsplit["arm"])
            d = replace(d, reason=f"delta_arm:{xsplit['arm']};{d.reason}")
        elif xsplit["arm"] and prior and prior != xsplit["arm"]:
            xsplit = {**xsplit, "conflict": True}
    if d.arm == "NO_BET":
        return Route(NO_BET, None, (d.reason,), leaf=d, split=split, arm_pre_split=pre, depth_split=dsplit, prop_split=psplit, delta_split=xsplit, arm_map=arm_map, side_map=side_map, arm_after_filter=arm_after_filter, arm_after_depth=arm_after_depth, filter_overrode=filter_overrode)
    return Route(lm.ARM_TREE[d.arm], d.side, (d.reason,), leaf=d, split=split, arm_pre_split=pre, depth_split=dsplit, prop_split=psplit, delta_split=xsplit, arm_map=arm_map, side_map=side_map, arm_after_filter=arm_after_filter, arm_after_depth=arm_after_depth, filter_overrode=filter_overrode)


def route(s: Situation, ev: Evidence) -> Route:
    r = _route_core(s, ev)
    from prediction_market_bot.decision_trees import arm_costs, reasons

    if reasons.enabled():  # W177.2: after every split; its NO_BET wins. Switch absent: the core result, untouched
        r = reasons.apply(s, r)

    if not arm_costs.enabled() or r.tree == NO_BET:  # switch absent: the core result, untouched
        return r
    row = arm_costs.default_table().lookup(r.tree, s.family)
    return replace(r, arm_cost=row) if row is not None else r


def _route_core(s: Situation, ev: Evidence) -> Route:
    if ev.leaf_map is not None and s.band:
        return _route_leaf(s, ev)
    dq = _disqualify(s)
    if dq:
        return Route(NO_BET, None, (dq,))
    fside, fwhy = _fade(s, ev)
    rside, rwhy = _ride(s, ev)
    pside, pwhy, pcell = _pot(s, ev)
    if fside and s.t3 == "FADE":  # ADR-0014 overlay: price moved against the model -> HOLD
        fside, fwhy = None, "t3_hold"
    # ROUTER_PRECEDENCE.md: opposite sides -> NO_BET; same side -> named RIDE, then POT_OF_GOLD, then FADE.
    claims = [(t, sd, why) for t, sd, why in ((RIDE, rside, rwhy), (POT_OF_GOLD, pside, pwhy), (FADE, fside, fwhy)) if sd]
    if len({c[1] for c in claims}) > 1:
        return Route(NO_BET, None, ("conflict", fwhy, rwhy, pwhy))
    if claims:
        tree, side, why = claims[0]
        others = tuple(f"{t.lower()}_agrees" for t, _, _ in claims[1:])
        return Route(tree, side, (why,) + others, agreed=bool(others), cell=pcell if tree == POT_OF_GOLD else None)
    mtree, mside, mwhy = _momentum(s, ev)
    if mtree:
        return Route(mtree, mside, (mwhy,))
    return Route(NO_BET, None, ("no_tree_claims", fwhy, rwhy, pwhy, mwhy))


# ---------------------------------------------------------------------------------------------------------------------------------
# W160.1 (item 5): the dual-p routing record. ADDITIVE ONLY: route() above is untouched; this calls it twice. Nothing reads a DualRoute
# to place, size or order anything: it is a logged record that lets the one challenger runner (board_draws/challenger.py) compare the
# leaf and arm the tree picks on the SERVING price against the one it picks on the ENGINE's price for the same row.
# ---------------------------------------------------------------------------------------------------------------------------------
def route_record(r: Route) -> dict:
    """Plain, JSON-safe view of one Route: the tree, side and the leaf behind it (id, held-out stats), arms at each stage."""
    d = r.leaf
    return {"tree": r.tree, "side": r.side, "reasons": [str(x) for x in r.reasons], "leaf_id": d.leaf_id if d else None,
            "leaf_arm": d.arm if d else None, "thin": d.thin if d else None, "known": d.known if d else None,
            "heldout": d.heldout if d else None, "arm_map": r.arm_map, "arm_after_filter": r.arm_after_filter,
            "arm_after_depth": r.arm_after_depth, **({"reason": r.reason} if r.reason is not None else {})}


@dataclass(frozen=True)
class DualRoute:
    """route(s) on the serving model_p and route(s with model_p = engine_p) for ONE situation. ``engine`` is None when the engine had no
    price for the row (``engine_p`` None): nothing is routed on a missing price. W162.4: ``engine_delta`` / ``delta_leaf`` are set only when the
    situation carried an engine_delta; ``delta_leaf`` = the delta bin and the arm the frozen split config gives it in the leaf's scope."""
    serving: Route
    engine: Optional[Route]
    serving_p: Optional[float]
    engine_p: Optional[float]
    engine_delta: Optional[float] = None
    delta_leaf: Optional[dict] = None

    def record(self) -> dict:
        s, e = route_record(self.serving), (route_record(self.engine) if self.engine is not None else None)
        rec = {"serving_p": self.serving_p, "engine_p": self.engine_p, "serving": s, "engine": e,
               "same_tree": None if e is None else s["tree"] == e["tree"],
               "same_side": None if e is None else s["side"] == e["side"],
               "same_leaf": None if e is None else s["leaf_id"] == e["leaf_id"]}
        if self.engine_delta is not None:  # W162.4: absent otherwise, so every existing record keeps its exact keys
            rec["engine_delta"] = self.engine_delta
            rec["delta_leaf"] = self.delta_leaf
        return rec


def route_dual(s: Situation, ev: Evidence, engine_p: Optional[float]) -> DualRoute:
    """The serving call is exactly ``route(s, ev)`` (tests pin it byte-identical); the engine call is the same situation with only
    ``model_p`` replaced. The model price enters the route only through the FADE arm (``_fade``) and the leaf map's MODEL_FADE side, so
    the two calls differ exactly where an arm reads the model."""
    serving = route(s, ev)
    engine = route(replace(s, model_p=engine_p), ev) if engine_p is not None else None
    delta_leaf = None
    if s.engine_delta is not None:  # W162.4: record the bin (from the shipped frozen config when the candidate set none) and the arm it gives
        from prediction_market_bot.decision_trees import leaf_map as lm

        ds = ev.delta_splits if ev.delta_splits is not None else lm.default_delta_splits()
        lf = (engine.leaf if engine is not None and engine.leaf is not None else serving.leaf)
        if lf is not None:
            delta_leaf = {**ds.lookup(lf.leaf_id, s.engine_delta), "leaf_id": lf.leaf_id, "applied": ev.delta_splits is not None}
    return DualRoute(serving, engine, s.model_p, engine_p, s.engine_delta, delta_leaf)
