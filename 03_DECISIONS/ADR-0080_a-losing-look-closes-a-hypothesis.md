# ADR-0080: A losing look closes a hypothesis, not an arm

**Status:** PROPOSED (W174.6). Not in force until the operator accepts it; DOCTRINE.md already states the rule and wins in the meantime.
**Date:** 2026-12-23 **Last reviewed:** 2026-12-23 **Pillar:** PLUMBING
**Relation:** would supersede ADR-0078 decision items 2 and 6, and item 5's and the Consequences' "closed arms" wording. Does not edit ADR-0078 or any
frozen pre-registration.

## Context
ADR-0078 item 2 says a released `RULED_OUT` look "closes the FADE arm only". The operator replaced that reading on 2026-11-11 16:51 PT (DOCTRINE.md,
"What a losing look closes"): it closes that specific hypothesis, not an arm. W112.2 moved the code: a look records a `closed_hypotheses` entry, no
registry cell sets `closed_arms` (`market_type_registry.py`, `calibration_engine.py`; `tests/test_market_type_registry.py`). The ADR still says otherwise.

## Decision (proposed)
1. A released look that loses (frozen label `RULED_OUT`) closes **that test only**: "hypothesis closed (<EXP-id>, parked for R&D)". No cell, market or
   arm closes. Every arm, FADE included, stays open to another model, filter, leaf or horizon.
2. The frozen label is still reported unchanged as `verdict_preregistered`; registry status does not change.
3. `closed_arms` stays in the schema as an unused legacy field. No scored look sets it.
4. ADR-0078 items 1, 3, 4 and 7 stand. NFL_GAME_TOTAL T1 and T2 stay SHADOW, with a closed hypothesis in place of `closed_arms={FADE}`.

## Consequences
Records match the code and DOCTRINE. No code, row or score changes. The pre-registration addenda written under the older wording
(`*_ADDENDUM_W111_1_ROUTING_*`) are left as they are.
