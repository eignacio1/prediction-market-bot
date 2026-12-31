"""Time and peak memory for the route stage on one saved game at every band, and the other fields unchanged.
    python measure.py <path_lines_189 folder> <sport>"""
import copy
import json
import resource
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pages as P  # noqa: E402

root, sport = Path(sys.argv[1]), sys.argv[2]
g, given = P.rows(sport, root, bands=("T1", "T2", "T3", "T4"))
before = json.dumps(given, sort_keys=True, default=str)
base = P.B.build(copy.deepcopy(given), {"sport": sport.upper(), "draws": g}, {P.B.SWITCH: "arms"})["strings"]
t = time.time()
got = P.B.build(given, {"sport": sport.upper(), "draws": g}, P.ENV)
took = time.time() - t
assert not got["notes"], got["notes"][:3]
drop = lambda rows: [{k: v for k, v in s.items() if k not in ("story", "route")} for s in rows]  # noqa: E731
same = json.dumps(drop(base), sort_keys=True, default=str) == json.dumps(drop(got["strings"]), sort_keys=True, default=str)
assert same and json.dumps(given, sort_keys=True, default=str) == before
rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1024 * 1024 if sys.platform == "darwin" else 1024)
print(f"{sport}: {len(given)} rows, {len(got['strings'])} strings, arms+routes {took:.1f} s, peak {rss:.0f} MB; other fields and input rows identical")
