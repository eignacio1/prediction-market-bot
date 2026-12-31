"""The age limit each sport, market and band earns from quotes.json: the longest measured age such that at every measured age up to it
under 25% of prices had moved 3c or more (189.1's rule, 12_EXPLORATORY/path_lines_189/age.py). Also how long a resting price waits.

    python3 limits.py            prints the two tables clock.py carries."""
import json
from pathlib import Path

CELLS = json.loads((Path(__file__).parent / "quotes.json").read_text())["cells"]
SHARE = 0.25


def limit(moved: dict):
    ok = None
    for age, (share, _n) in sorted(moved.items(), key=lambda kv: int(kv[0])):
        if share >= SHARE:
            break
        ok = int(age)
    return ok


if __name__ == "__main__":
    print("AGE_H =", {k: limit(v["moved3c_by_age_h"]) for k, v in CELLS.items()})
    print("WAIT =", {k: (v["median_h_when_reached_in_6"], (v["bid_reached_within_h"].get("1") or [None])[0]) for k, v in CELLS.items()})
