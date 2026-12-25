"""W181.5: for one week of starts, when each sport's T2 and T3 looks are due (UTC). Reads start times only, never a score."""
import collections, json, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[2]
ET = ZoneInfo("America/New_York")
FIRST, LAST = "2026-12-28", "2027-01-03"
UTC = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(timezone.utc)

def starts(nhl_path):
    nfl = json.loads((ROOT / "data/schedules/nfl_2026.json").read_text())["games"]
    for g in nfl:
        yield "NFL", g["gameday"], datetime.fromisoformat(f"{g['gameday']}T{g['gametime']}").replace(tzinfo=ET).astimezone(timezone.utc)
    for day, _a, _h, tip in json.loads((ROOT / "data/reference/nba_schedule_2026_27.json").read_text())["games"]:
        yield "NBA", day, UTC(tip)
    for g in json.loads(Path(nhl_path).read_text()):
        yield "NHL", g["game_date_et"], UTC(g["start_time_utc"])

days = collections.defaultdict(list)
for sport, day, tip in starts(sys.argv[1]):
    if FIRST <= day <= LAST:
        days[(day, sport)].append(tip)
hm = lambda t: t.strftime("%H:%M")
print("| day (ET) | sport | games | starts UTC | T2 due UTC | T3 due UTC |\n|---|---|---|---|---|---|")
for (day, sport), tips in sorted(days.items()):
    a, b = min(tips), max(tips)
    print(f"| {day} | {sport} | {len(tips)} | {hm(a)}-{hm(b)} | {hm(a - timedelta(minutes=420))}-{hm(b - timedelta(minutes=240))} "
          f"| {hm(a - timedelta(minutes=45))}-{hm(b - timedelta(minutes=15))} |")
