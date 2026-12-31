"""Same-game combinations (block 189.5): the joint of the legs from one saved game. Covers nothing until the block fills COVERS."""
from __future__ import annotations

from typing import Any, Mapping, Optional

COVERS: frozenset = frozenset()


def decide(row: Mapping[str, Any], ctx: Mapping[str, Any]) -> Optional[dict]:
    return None
