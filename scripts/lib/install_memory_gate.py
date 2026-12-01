"""W134.2 (GG-2014): a new install proves it fits in memory before it is installed.

The box has 984,676 kB of RAM. Jobs that each looked small were added until the sum killed 20-39 processes a day, and nothing checked the
fit. Rule (derived, see src/prediction_market_bot/memory_guard.py for the 250 MB floor and its stems):

    MemTotal - (box peak use + declared peak) >= FLOOR_MB      with   box peak use = MemTotal - min_available_7d

which is  ``min_available_7d - peak_mb >= FLOOR_MB``. ``min_available_7d`` is the lowest MemAvailable the box recorded in the last 7 days
(logs/mem_samples.jsonl, written by every healthcheck run, plus the current read). It is the box's OWN worst moment, not an average, so a
job is only admitted if it would have fit at the worst point of the week.

A job REFUSES when it declares no ``peak_mb``, declares one without a ``peak_source``, or the box has no 7-day reading: an unproven fit is
not a fit. This module only decides; it installs nothing and holds no state.

INSTALL TEMPLATE (what a new ``scripts/<job>_install.py`` does, before it touches the crontab or systemd):

    from lib.install_memory_gate import enforce          # scripts/lib is on the installer's path
    blocking = enforce({k for k, _ in add}, reg, ev)      # reg = runtime_registry.load(), ev = the budget read (it carries ev["memory"])
    if blocking:
        print("REFUSED: memory gate (W134.2):"); [print("  - " + r) for r in blocking]; return 0

and the job's registry entry carries ``peak_mb = "<measured MB>"`` and ``peak_source = "<BOX_TASKS stem or file>"``.

NOT wired into the five already-approved installs (W134.6 runs them); that is the registered follow-up, see the W134.2 handoff.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Iterable, Optional

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from prediction_market_bot.memory_guard import FLOOR_MB  # noqa: E402


def check(key: str, entry: Optional[dict], mem: Optional[dict], floor_mb: float = FLOOR_MB) -> Optional[str]:
    """None when ``key`` fits, else the one-line refusal reason."""
    if entry is None:
        return f"{key}: not in RUNTIME_REGISTRY.toml, so no declared peak"
    try:
        peak = float(entry.get("peak_mb"))
    except (TypeError, ValueError):
        peak = 0.0
    if peak <= 0:
        return f"{key}: no peak_mb declared (measure the job's peak resident memory and register it with its source)"
    if not str(entry.get("peak_source", "")).strip():
        return f"{key}: peak_mb {peak:.0f} has no peak_source (a number with no measurement behind it)"
    low = (mem or {}).get("min_available_7d_mb")
    if low is None:
        return f"{key}: the box's 7-day memory low is unknown (no memory read), so the fit cannot be shown"
    left = low - peak
    if left < floor_mb:
        return (f"{key}: declared peak {peak:.0f} MB + the box's worst 7-day use leaves {left:.0f} MB "
                f"(box low {low:.0f} MB available) < {floor_mb:.0f} MB floor")
    return None


def enforce(keys: Iterable[str], reg: list, ev: dict, floor_mb: float = FLOOR_MB) -> list:
    """Refusal reasons for the install keys (empty = every key fits). ``ev`` is the SURFACE BUDGET read; ``ev["memory"]`` the probe field."""
    by_key = {c.get("key"): c for c in reg}
    mem = (ev or {}).get("memory")
    out = []
    for k in sorted(keys):
        why = check(k, by_key.get(k), mem, floor_mb)
        if why:
            out.append(why)
    return out
