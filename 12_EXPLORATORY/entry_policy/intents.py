"""The router's intent for one market at one time, from candle quotes [end_ts, yes_bid, yes_ask]. No outcome, no engine price."""
from functools import lru_cache

from prediction_market_bot.board_draws import challenger as C
from prediction_market_bot.decision_trees import leaf_map as lm
from prediction_market_bot.decision_trees import ride
from prediction_market_bot.decision_trees.router import Evidence, route


@lru_cache(maxsize=1)
def evidence():
    return Evidence(ride=ride.load(), leaf_map=lm.default_map())


def quote_at(candles, t):
    best = None
    for c in candles:
        if c[0] <= t:
            best = c
        else:
            break
    if best is None or t - best[0] > 3600 or best[1] is None or best[2] is None or not 0 < best[1] < best[2] < 1:
        return None
    return best[1], best[2]


def could_route(sport, series, mid):
    """False when no move bin of this price bin's T2 leaf gives a side without an engine price."""
    mt = C.registry_names(series)[1]
    for prev in (None, mid, mid - 0.02, mid + 0.02):
        r = evidence().leaf_map.row_for(sport, mt, "T2", mid, prev, ticker=series, yes_bid=mid, yes_ask=mid)
        if evidence().leaf_map.decide(r).side:
            return True
    return False


def route_at(m, candles, lead_s, band, prev_lead_s=13 * 3600):
    """{'side': 'yes'|'no'|None, 'arm', 'leaf', 'reason'} at start-lead_s, or None with no quote."""
    q = quote_at(candles, m["start"] - lead_s)
    if q is None:
        return None
    prev = quote_at(candles, m["start"] - prev_lead_s)
    family, market_type = C.registry_names(m["series"])
    row = {"sport": m["sport"], "series_ticker": family, "market_type": market_type, "market_ticker": m["ticker"],
           "event_ticker": m["ticker"].rsplit("-", 1)[0], "yes_bid": q[0], "yes_ask": q[1],
           "half_spread": (q[1] - q[0]) / 2, "band": band}
    res = route(C.situation_from_row(row, "T2-6h" if lead_s >= 7200 else "T0-2h",
                                     prev_mid=None if prev is None else (prev[0] + prev[1]) / 2), evidence())
    leaf = res.leaf
    side = res.side.lower() if res.side else None
    return {"side": side, "arm": leaf.arm if leaf else res.tree, "leaf": leaf.leaf_id if leaf else None,
            "reason": str(res.reasons[0]) if res.reasons else ""}
