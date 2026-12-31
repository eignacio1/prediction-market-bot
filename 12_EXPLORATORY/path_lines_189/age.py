"""How old a saved game may be (SPEC line 4): share of game lines whose market mid moved 3c or more over an age.
Run: python3 age.py <price archive dir> <first day DD> <last day DD> (December 2026)."""
import json
import re
import sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from prediction_market_bot.io_jsonl import open_jsonl  # noqa: E402

AGES = (1, 2, 3, 6, 9, 12, 18, 24)
SERIES = re.compile(r"^KX(NBA|NFL|NHL)(GAME|SPREAD|TOTAL|TEAMTOTAL)$")
DATE = re.compile(r"-(\d\d[A-Z]{3}\d\d)")


def main(folder, first, last):
    mids = defaultdict(dict)  # ticker -> {hour: mid}, the first snapshot of the hour
    for day in range(int(first), int(last) + 1):
        with open_jsonl(f"{folder}/prices_2026-12-{day:02d}.jsonl") as fh:  # ledger-read-ok: streamed
            for line in fh:
                r = json.loads(line)
                if not SERIES.match(r["series_ticker"]):
                    continue
                t = datetime.fromisoformat(r["run_ts"].replace("Z", "+00:00"))
                hour = int(t.timestamp() // 3600)
                if hour in mids[r["ticker"]]:
                    continue
                bid, ask = float(r["yes_bid"] or 0), float(r["yes_ask"] or 0)
                mids[r["ticker"]][hour] = (bid + ask) / 2 if 0 < bid <= ask < 1 and ask - bid <= 0.10 else None
    n, moved = defaultdict(int), defaultdict(int)
    for ticker, by_hour in mids.items():
        sport = ticker[2:5]
        date = datetime.strptime(DATE.search(ticker).group(1), "%y%b%d").replace(tzinfo=timezone.utc)
        for hour, now in by_hour.items():
            t = datetime.fromtimestamp(hour * 3600, timezone.utc)
            h = (t - date) / timedelta(hours=1)          # hours after 00:00Z of the game's date
            if h < 0:
                band = "T1"
            elif 12 <= h < 17:
                band = "T2"
            elif 17 <= h < 23 and date.weekday() < 3 and sport != "NFL":
                band = "T3"
            else:
                continue
            for age in AGES:
                then = by_hour.get(hour - age)
                if now is None or then is None or not 0.05 < then < 0.95:
                    continue
                n[band, sport, age] += 1
                moved[band, sport, age] += abs(now - then) >= 0.03 - 1e-9
    print("share of lines moved 3c or more (rows)")
    for band in ("T1", "T2", "T3"):
        for sport in ("NBA", "NFL", "NHL"):
            cells = [f"{a}h {moved[band, sport, a] / n[band, sport, a]:.0%} ({n[band, sport, a]})" for a in AGES if n[band, sport, a] >= 200]
            if cells:
                print(band, sport, " | ".join(cells))


if __name__ == "__main__":
    main(*sys.argv[1:4])
