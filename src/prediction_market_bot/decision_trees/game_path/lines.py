"""Game lines before the start (block 189.1). Starts from Wave 183's choices, which ask the shared game and were never switched on.
Covers nothing until the block fills COVERS."""
from __future__ import annotations

from typing import Any, Mapping, Optional

COVERS: frozenset = frozenset()


def decide(row: Mapping[str, Any], ctx: Mapping[str, Any]) -> Optional[dict]:
    from prediction_market_bot.decision_trees import line_answers as LA

    got = LA.live(dict(row), ctx.get("prev_mid"), ctx.get("ledger_path"))
    if got is None:
        return None
    from prediction_market_bot.decision_trees.game_path import lean
    from prediction_market_bot.pregame_shadow.fees import fee_k007

    fee = float(fee_k007(float(row["mid"])))            # the row's own fee fields use the same rate; the block checks it by series
    return {**got, "lean": lean(got["our_p"], row.get("yes_bid"), row.get("yes_ask"), fee), "pick": got["pick"] if got["our_p"] is not None and got["pick"] else "NO_BET",
            "no_price": got["no_price"] or (None if got["our_p"] is not None else "no saved game")}
