#!/usr/bin/env python3
"""W187.1 step 4: a 6- or 12-game night for the MEMORY and IDENTITY checks only (no saved night that size exists). 12-28's four
games' quotes and markets are copied onto other matchups in tips.json by renaming the event and team codes. Cloned player tickers name
the template's players, so nothing here says anything about prices. usage: clone_night.py N OUT_DIR  (prints the --games list)."""
import json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[1] / "src")]
from _fence import safe_out  # noqa: E402
from prediction_market_bot.io_jsonl import iter_lines  # noqa: E402

REAL = ["26DEC28CLEBOS", "26DEC28GSWPHX", "26DEC28MINDEN", "26DEC28NOPTOR"]
n, out = int(sys.argv[1]), Path(sys.argv[2])
tips = json.loads((HERE / "_raw/props/tips.json").read_text())
more = ["26DEC29" + "".join(k.split("|")[1:]) for k in tips if k.startswith("2026-12-29|")]
clones = [(new, REAL[i % 4]) for i, new in enumerate(more[: n - 4])]
assert len(clones) == n - 4, len(more)


def rename(text: str, new: str, old: str) -> str:
    text = text.replace(old, new)
    for a, b in ((old[7:10], new[7:10]), (old[10:], new[10:])):
        text = re.sub(rf'(-{new}-){a}', rf'\g<1>{b}', text)
    return text


with safe_out(out / "quotes/prices_2026-12-28.jsonl").open("w") as f:
    for line in iter_lines(HERE / "_raw/r1228/quotes/prices_2026-12-28.jsonl"):
        line = line.rstrip("\n") + "\n"
        if "KXNBA" not in line:
            f.write(line)
            continue
        f.write(line)
        for new, old in clones:
            if old in line:
                f.write(rename(line, new, old))
markets = json.loads((HERE / "_raw/r1228/markets.json").read_text())
for new, old in clones:
    markets += [json.loads(rename(json.dumps(m), new, old)) for m in markets if m["event_ticker"].endswith(old)]
safe_out(out / "markets.json").write_text(json.dumps(markets))
print(",".join(REAL + [c[0] for c in clones]))
