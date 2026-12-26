"""W182.4: one full slate through the real producer (nhl_181/slate.py), player layer and shape switches on, PM_NHL_ENDGAME off or on.

    python3 slate.py STORE QUOTES DAY_PREFIX ON(0|1) [OUT.md]      # QUOTES = nhl_props_shape/out/collected_nhl_props.jsonl.gz
"""
import gzip
import json
import os
import resource
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE.parent), str(ROOT / "src")]
from _fence import safe_out  # noqa: E402
from prediction_market_bot.board_draws import box_sources as BS, legs as L, price as PR, producers as P  # noqa: E402

store, quotes, day, on = sys.argv[1], Path(sys.argv[2]), sys.argv[3], sys.argv[4]
os.environ.update(PM_NHL_PLAYER_DRAWS="1", PM_NHL_PLAYER_USAGE="1", PM_NHL_SHAPE_V2="on", PM_NHL_ENDGAME="on" if on == "1" else "0")
src = BS.NhlBoxSource(store_root=store, muse_dir=str(ROOT / "qualitative_data/archive_vendor/snapshots/live/nhl"))
rows, held = [], []
for rec in (json.loads(x) for x in gzip.open(quotes, "rt")):
    if not rec["suffix"].startswith(day):
        continue
    g = P.parse_game("nhl", rec["suffix"])
    g = P.Game("nhl", g.event, g.away, g.home, src.tip_for(g))
    d = P.produce(g, datetime.strptime(rec["decision"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc), source=src)
    held.append(d)                                   # the facts step keeps the slate's draws
    pts = []
    for q in rec["families"].get("KXNHLPTS", {}).get("quotes", []):
        leg = L.parse_ticker(q["ticker"])
        p = PR.price_leg(d, leg)["p"]
        if p is not None and q["ticker"].endswith("-1"):
            pts.append((p, f"{leg.player} {p:.2f}"))
    rows.append(f"| {g.away} @ {g.home} | {d.n} | {np.mean(d.home > d.away):.3f} | {np.mean(d.home + d.away > 5.5):.3f} | {np.mean(d.home - d.away > 1.5):.3f} | {d.model_id} | "
                f"{d.inputs_stamp.get('player_layer', {}).get('source')} | {'; '.join(t for _, t in sorted(pts, reverse=True)[:3])} |")
peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1e6 if sys.platform == "darwin" else 1e3)
text = (f"Slate {day}, PM_NHL_ENDGAME {'ON' if on == '1' else 'OFF'}: {len(rows)} games, peak process memory {peak:.0f} MB.\n\n"
        "| game | draws | home wins | over 5.5 | home by 2+ | draws model | player layer | top three for 1+ point |\n|---|---|---|---|---|---|---|---|\n" + "\n".join(rows) + "\n")
print(text)
if len(sys.argv) > 5:
    safe_out(Path(sys.argv[5]).resolve()).write_text(text)
