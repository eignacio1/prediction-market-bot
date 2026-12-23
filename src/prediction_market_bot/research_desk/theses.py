"""Thesis registry (W167.6). One entry per DESK row of HYPOTHESIS_DOCTRINE II.10, loaded from 12_EXPLORATORY/research_desk/theses.toml."""
from __future__ import annotations

import re
from dataclasses import dataclass, fields
from pathlib import Path
from typing import Dict, Tuple

try:
    import tomllib
except ImportError:  # pragma: no cover - python < 3.11
    import tomli as tomllib

REPO = Path(__file__).resolve().parents[3]
REGISTRY = REPO / "12_EXPLORATORY" / "research_desk" / "theses.toml"
DOCTRINE = REPO / "02_ARCHITECTURE_DESIGN" / "HYPOTHESIS_DOCTRINE.md"
AXES = ("What", "When", "How", "How much", "With what", "Exit")
ZONES = ("EXPLORE", "CONFIRM", "DEPLOY")


@dataclass(frozen=True)
class Thesis:
    id: str
    source: str
    axis: str
    locus: str
    mechanism: str
    arm: str
    baseline: str
    candidates: Tuple[str, ...]
    measure: str
    consequence: str
    zone: str
    status: str


def load(path: Path = REGISTRY) -> Dict[str, Thesis]:
    with open(path, "rb") as fh:
        doc = tomllib.load(fh)
    out: Dict[str, Thesis] = {}
    for e in doc.get("thesis", []):
        missing = [f.name for f in fields(Thesis) if f.name != "candidates" and not str(e.get(f.name, "")).strip()]
        if missing:
            raise ValueError("thesis %s: empty %s" % (e.get("id", "?"), missing))
        if e["axis"] not in AXES or e["zone"] not in ZONES:
            raise ValueError("thesis %s: unknown axis or zone" % e["id"])
        if e["id"] in out:
            raise ValueError("duplicate thesis %s" % e["id"])
        out[e["id"]] = Thesis(**{f.name: (tuple(e.get("candidates", [])) if f.name == "candidates" else e[f.name]) for f in fields(Thesis)})
    return out


def doctrine_desk_ids(path: Path = DOCTRINE) -> list:
    # ledger-read-ok: the doctrine markdown, a small hand-edited doc
    return re.findall(r"^\| (DESK-[A-Z0-9-]+) \|", path.read_text(encoding="utf-8"), re.M)
