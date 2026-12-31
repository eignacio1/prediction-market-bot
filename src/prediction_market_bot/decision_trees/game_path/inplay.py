"""Bets during a game (block 189.3): the shared game played on from the score and clock. Covers nothing until the block fills COVERS."""
from __future__ import annotations

from typing import Any, Mapping, Optional

COVERS: frozenset = frozenset()


def decide(row: Mapping[str, Any], ctx: Mapping[str, Any]) -> Optional[dict]:
    return None
