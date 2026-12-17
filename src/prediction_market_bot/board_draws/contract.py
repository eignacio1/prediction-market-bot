"""The frozen GameDraws spec (COMMON_RULES_W160.md): the one draw type every engine emits.

It GENERALIZES ``nba_engine.sgp_price.GameDraws`` by subclassing it, so every existing consumer (``price_combo``, ``combo_price``,
``scripts/nba_combo_shadow.py``) accepts it unchanged; it is not a parallel type. The base's ``home`` / ``away`` / ``players`` keep
their meaning; the spec adds ``periods`` and the provenance fields, all defaulted so a bare ``GameDraws(home, away, players)``
still constructs.

Fields (spec -> here):
- ``home``, ``away``: (n,) final scores as the market settles them (NBA points, NHL goals, NFL points, MLB runs; ties already resolved
  the way the sport's settlement does, or left as ties when the sport can tie, e.g. NFL).
- ``periods``: optional {period: (home, away)} of (n,) arrays. Period labels are the ones ``legs.py`` emits (``1H``, ``1Q``..``4Q``, ``1P``..``3P``, ``F3``, ``F5``, ``F7``).
- ``players``: {(side, player_id, stat): (n,) array}, same draw index as ``home`` / ``away``. ``side`` is ``home`` or ``away``;
  ``player_id`` is the Kalshi player code without team prefix or jersey digits ("JTATUM"), or ``slotN`` when an engine only knows a
  lineup slot (MLB before the lineup is posted); ``stat`` is the canonical name in ``legs.STATS``.
- ``n`` is a field as the spec says (last, optional): omitted it is set to ``len(home)``; a value that disagrees with the arrays raises.
- ``seed``, ``model_id``, ``sport``, ``game_id``, ``as_of`` (UTC ISO string: when the inputs were fixed), ``inputs_stamp``
  ({input_name: "source @ timestamp"}, point-in-time).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Mapping, Optional

import numpy as np

from prediction_market_bot.nba_engine.sgp_price import GameDraws as _BaseGameDraws

SPORTS = ("nba", "nfl", "nhl", "mlb")


@dataclass(frozen=True)
class GameDraws(_BaseGameDraws):
    periods: Optional[Mapping[str, tuple]] = None
    seed: Optional[int] = None
    model_id: str = ""
    sport: str = ""
    game_id: str = ""
    as_of: str = ""
    inputs_stamp: Mapping[str, str] = field(default_factory=dict)
    n: Optional[int] = None          # the spec's field. Derived from the arrays when omitted; a passed value must equal len(home)

    def __post_init__(self) -> None:
        h, a = np.asarray(self.home), np.asarray(self.away)
        if h.ndim != 1 or h.shape != a.shape:
            raise ValueError("home and away must be 1-d arrays of the same length")
        if self.n is not None and self.n != len(h):
            raise ValueError(f"n={self.n} but the draws have length {len(h)}")
        object.__setattr__(self, "n", len(h))
        for k, v in dict(self.players).items():
            if len(k) != 3 or k[0] not in ("home", "away"):
                raise ValueError(f"player key must be (side, player_id, stat) with side home|away, got {k!r}")
            if np.asarray(v).shape != h.shape:
                raise ValueError(f"player draws {k!r} are not on the same draw index as home/away")
        for p, (ph, pa) in (self.periods or {}).items():
            if np.asarray(ph).shape != h.shape or np.asarray(pa).shape != h.shape:
                raise ValueError(f"period {p!r} draws are not on the same draw index as home/away")
        if self.sport and self.sport not in SPORTS:
            raise ValueError(f"sport must be one of {SPORTS}, got {self.sport!r}")


def from_base(g: _BaseGameDraws, **meta) -> GameDraws:
    """Lift a plain ``sgp_price.GameDraws`` into the contract (same arrays, nothing copied)."""
    return GameDraws(g.home, g.away, g.players, **meta)
