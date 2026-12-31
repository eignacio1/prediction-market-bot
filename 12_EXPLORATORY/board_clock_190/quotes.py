"""How long a price stays good, and how long a resting bid waits, from our own hourly quote archive. No result, no fill, no order is read.

    python3 quotes.py <price archive dir> <first DD> <last DD> (December 2026)
Game lines only (GAME / SPREAD / TOTAL / TEAMTOTAL), so no NBA player prop path is opened. Hours to the start are 189.1's stand-in
(``path_lines_189/age.py``): T1 before 00:00Z of the game's date, T2 12-17h after it, T3 17-23h after it (Mon-Wed, not NFL).
Stale: share of lines whose mid moved 3c or more over an age. Waiting: share of bids the other side of the book came to within k hours,
and the median hours when it did. A quote reaching the bid is not a fill (no queue), so it is a floor on the wait."""
import gzip
import io
import json
import re
import sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

AGES = (1, 2, 3, 6, 9, 12, 18, 24)
SERIES = re.compile(r"^KX(NBA|NFL|NHL)(GAME|SPREAD|TOTAL|TEAMTOTAL)$")
DATE = re.compile(r"-(\d\d[A-Z]{3}\d\d)")
MARKET = {"GAME": "moneyline", "SPREAD": "spread", "TOTAL": "game_total", "TEAMTOTAL": "team_total"}


def lines(path: Path):
    raw = path.read_bytes()
    while raw[:2] == b"\x1f\x8b":                      # backup copies are sometimes gzipped twice
        raw = gzip.decompress(raw)
    yield from io.StringIO(raw.decode())


def main(folder, first, last):
    books = defaultdict(dict)                          # ticker -> {hour: (bid, ask)}, first snapshot of the hour
    for day in range(int(first), int(last) + 1):
        for path in sorted(Path(folder).glob(f"prices_2026-12-{day:02d}.jsonl*")):
            for line in lines(path):
                if '"KXN' not in line:
                    continue
                r = json.loads(line)
                if not SERIES.match(r["series_ticker"]):
                    continue
                hour = int(datetime.fromisoformat(r["run_ts"].replace("Z", "+00:00")).timestamp() // 3600)
                if hour not in books[r["ticker"]]:
                    bid, ask = float(r["yes_bid"] or 0), float(r["yes_ask"] or 0)
                    books[r["ticker"]][hour] = (bid, ask) if 0 < bid <= ask < 1 and ask - bid <= 0.10 else None
    n, moved = defaultdict(int), defaultdict(int)
    tried, hit, waits = defaultdict(int), defaultdict(int), defaultdict(list)
    for ticker, by_hour in books.items():
        m = SERIES.match(ticker.split("-")[0])
        sport, market = m.group(1).lower(), MARKET[m.group(2)]
        date = datetime.strptime(DATE.search(ticker).group(1), "%y%b%d").replace(tzinfo=timezone.utc)
        for hour, now in by_hour.items():
            h = (datetime.fromtimestamp(hour * 3600, timezone.utc) - date) / timedelta(hours=1)
            if h < 0:
                band, end = "T1", 0
            elif 12 <= h < 17:
                band, end = "T2", 17 if sport == "nfl" else 23
            elif 17 <= h < 23 and date.weekday() < 3 and sport != "nfl":
                band, end = "T3", 23
            else:
                continue
            if now is None:
                continue
            mid = sum(now) / 2
            for age in AGES:
                then = by_hour.get(hour - age)
                if then is None or not 0.05 < sum(then) / 2 < 0.95:
                    continue
                for key in ((sport, market, band), (sport, "all", band)):
                    n[key, age] += 1
                    moved[key, age] += abs(mid - sum(then) / 2) >= 0.03 - 1e-9
            if not 0.05 < mid < 0.95:
                continue
            left = int(end - h)                        # whole hours before the stand-in start
            for side in ("yes", "no"):
                first_hit = next((k for k in range(1, left + 1) if by_hour.get(hour + k) and (by_hour[hour + k][1] <= now[0] + 1e-9 if side == "yes" else by_hour[hour + k][0] >= now[1] - 1e-9)), None)
                for k in (1, 3, 6):
                    if left >= k:
                        for key in ((sport, market, band), (sport, "all", band)):
                            tried[key, k] += 1
                            hit[key, k] += first_hit is not None and first_hit <= k
                if first_hit is not None and left >= 6 and first_hit <= 6:
                    for key in ((sport, market, band), (sport, "all", band)):
                        waits[key].append(first_hit)
    out = {"days": [f"2026-12-{int(first):02d}", f"2026-12-{int(last):02d}"], "cells": {}}
    for key in sorted({k for k, _ in n}):
        stale = {a: [round(moved[key, a] / n[key, a], 4), n[key, a]] for a in AGES if n[key, a] >= 200}
        rest = {k: [round(hit[key, k] / tried[key, k], 4), tried[key, k]] for k in (1, 3, 6) if tried[key, k] >= 200}
        w = sorted(waits[key])
        out["cells"]["|".join(key)] = {"moved3c_by_age_h": stale, "bid_reached_within_h": rest,
                                       "median_h_when_reached_in_6": w[len(w) // 2] if len(w) >= 100 else None}
    Path(__file__).with_name("quotes.json").write_text(json.dumps(out, indent=1))
    for k, v in out["cells"].items():
        print(f"{k:28s}", " ".join(f"{a}h {x:.0%}" for a, (x, _) in v["moved3c_by_age_h"].items()), "| reached", " ".join(f"{a}h {x:.0%}" for a, (x, _) in v["bid_reached_within_h"].items()))


if __name__ == "__main__":
    main(*sys.argv[1:4])
