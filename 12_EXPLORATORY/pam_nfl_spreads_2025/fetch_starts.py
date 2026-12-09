"""W153.4 step 0: NFL game starts for the 2025 season from Kalshi public milestones (unauthenticated GET /milestones, $0).
Window 2025-09-01..2026-03-01 only (COMMON_RULES_W153 rule 3: nothing from 2026-11-12 on). Writes data/starts_nfl_2025.json {event_ticker: start_iso}."""
import json, os, sys, time, urllib.error, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from _fence import safe_out  # noqa: E402
B = "https://api.elections.kalshi.com/trade-api/v2"


def get(p):
    for a in range(6):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(B + p, headers={"User-Agent": "research-client"}), timeout=60))
        except urllib.error.HTTPError as e:
            time.sleep(2 + 3 * a)
            if e.code != 429 and e.code < 500:
                return None
        except Exception:
            time.sleep(2)


def main():
    starts, cur, pages = {}, "", 0
    while True:
        d = get("/milestones?minimum_start_date=2025-09-01T00:00:00Z&maximum_start_date=2026-03-01T00:00:00Z&limit=500&type=football_game"
                + (f"&cursor={cur}" if cur else ""))
        time.sleep(0.4)
        if not d:
            break
        for m in d.get("milestones", []):
            if m.get("type") == "football_game":
                for e in set((m.get("related_event_tickers") or []) + (m.get("primary_event_tickers") or [])):
                    starts[e] = m["start_date"]
        pages += 1
        cur = d.get("cursor") or ""
        print(pages, len(starts), flush=True)
        if not cur or not d.get("milestones"):
            break
    json.dump(starts, open(safe_out(os.path.join(HERE, "data", "starts_nfl_2025.json")), "w"))
    print("starts", len(starts))


if __name__ == "__main__":
    main()
