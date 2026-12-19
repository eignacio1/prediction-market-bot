"""W166.3: the frozen arm-cost table (config + loader), default OFF.

Per (arm, family): the measured taker cost and fill share from the execution backfill (12_EXPLORATORY/exec_backfill), each row carrying the
evidence id of the printed table it came from. The router reads it only when PM_ARM_COST_TABLE is on, and only to ATTACH the row to the Route
(``Route.arm_cost``). Nothing here changes a tree, a side, a size or an order: with the switch absent ``route()`` is byte-identical to before
(tests/test_w166_3_arm_costs.py pins 1,200 routes by hash). BACKFILL, never live execution evidence (GG-527).
"""
from __future__ import annotations

import json
import os
from functools import lru_cache
from pathlib import Path
from typing import Optional

TABLE_PATH = Path(__file__).with_name("arm_cost_table.json")
SWITCH = "PM_ARM_COST_TABLE"
REQUIRED = ("arm", "family", "taker_cost_cents", "taker_fill_share", "n_games", "evidence_id")


def enabled() -> bool:
    return os.environ.get(SWITCH, "").strip().lower() in ("1", "on", "true", "yes")


class ArmCostTable:
    def __init__(self, doc: dict):
        self.version = doc.get("version")
        self.label = doc.get("label")
        self._rows: dict = {}
        for e in doc.get("entries", []):
            missing = [k for k in REQUIRED if e.get(k) in (None, "")]
            if missing:
                raise ValueError(f"arm cost row {e.get('arm')}/{e.get('family')}: missing {missing}")  # no unevidenced number
            if not (0.0 <= float(e["taker_fill_share"]) <= 1.0):
                raise ValueError(f"arm cost row {e['arm']}/{e['family']}: taker_fill_share outside [0, 1]")
            key = (e["arm"], e["family"])
            if key in self._rows:
                raise ValueError(f"arm cost table: duplicate row {key}")
            self._rows[key] = dict(e)

    @classmethod
    def load(cls, path: Optional[os.PathLike] = None) -> "ArmCostTable":
        with open(path or TABLE_PATH) as fh:
            return cls(json.load(fh))  # ledger-read-ok: frozen table committed to git, changes only through a PR

    def __len__(self) -> int:
        return len(self._rows)

    def lookup(self, arm: str, family: str) -> Optional[dict]:
        """The row, or None when that (arm, family) was never measured. None is 'not measured', not 'free'."""
        r = self._rows.get((arm, family))
        return dict(r) if r is not None else None


@lru_cache(maxsize=1)
def default_table() -> ArmCostTable:
    return ArmCostTable.load()
