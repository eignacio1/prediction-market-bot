"""W177.1: the live prior ``who_plays`` reads: 2025-26 rotations, every player's last rating, the status rates, each player's family.

Usage: PYTHONPATH=src python3 build_prior.py <cache dir holding reproduce.py's build.pkl and factors.pkl>
Writes prior_2026.json (2026 = the season 2026-27 starts from) beside this file.
"""
from __future__ import annotations

import json
import pickle
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402
import reproduce as R  # noqa: E402
from prediction_market_bot.decision_trees.pam_splits import MIN_TOP, NBA_FAMILIES  # noqa: E402

ROOT = HERE.parents[1]


def families(names) -> dict:
    """{name: family} from each player's newest PAM snapshot (``name_map`` joins the box name to the PAM id)."""
    name_map = json.loads((ROOT / "qualitative_data" / "pam_pit" / "nba" / "name_map.json").read_text())
    last: dict = {}
    with (ROOT / "qualitative_data" / "pam_pit" / "nba" / "records.jsonl").open() as f:
        for line in f:
            r = json.loads(line)
            pid = str(r["player_id"])
            if pid not in last or r["effective_from"] > last[pid]["effective_from"]:
                last[pid] = r
    out = {}
    for n in names:
        r = last.get(str(name_map.get(n)))
        if r is None:
            continue
        top = max(r["archetypes"], key=lambda a: a["weight"])
        if top["weight"] >= MIN_TOP and top["id"] in NBA_FAMILIES:
            out[n] = NBA_FAMILIES[top["id"]]
    return out


def main(cache: Path):
    b = pickle.loads((cache / "build.pkl").read_bytes())
    _F, rates, _rdf, names = pickle.loads((cache / "factors.pkl").read_bytes())
    prior = R.make_prior(b, names, rates, R.T + 1)
    prior["family"] = families(prior["ratings"])
    safe_out(HERE / "prior_2026.json").write_text(json.dumps(prior, separators=(",", ":"), sort_keys=True) + "\n")
    print("teams", len(prior["rotation"]), "ratings", len(prior["ratings"]), "families", len(prior["family"]), "rates", prior["rates"])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
