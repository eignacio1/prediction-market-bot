#!/usr/bin/env python3
"""GG-2206: ask every Kalshi address this project reads from whether it still answers a GET, and whether old and new give the same market.

Read-only, public, unsigned, one request each with a short pause. Exit 1 when an address our code uses for reads does not answer 200.
"""
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from prediction_market_bot.c5_execution import kalshi_client as kc  # noqa: E402

HOSTS = {
    "demo trading": kc._KALSHI_DEMO_BASE_URL,
    "demo read": "https://external-api-read.demo.kalshi.co/trade-api/v2",
    "production trading": kc._KALSHI_LIVE_BASE_URL,
    "production read": "https://external-api-read.kalshi.com/trade-api/v2",
    "production shared": "https://api.elections.kalshi.com/trade-api/v2",
}


def get(url: str) -> tuple:
    t = time.time()
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "prediction-market-bot/0.1.0"}), timeout=15) as r:
            return r.status, json.loads(r.read()), round(time.time() - t, 2)
    except urllib.error.HTTPError as e:
        return e.code, e.read()[:160].decode("utf-8", "replace"), round(time.time() - t, 2)
    except Exception as e:  # noqa: BLE001
        return None, f"{type(e).__name__}: {e}"[:160], round(time.time() - t, 2)


def main() -> int:
    used = {kc._read_base(kc._KALSHI_DEMO_BASE_URL), kc._read_base(kc._KALSHI_LIVE_BASE_URL), HOSTS["production shared"]}
    bad = 0
    for name, base in HOSTS.items():
        code, body, s = get(base + "/exchange/status")
        bad += base in used and code != 200
        print(f"{name:20} {'USED FOR READS' if base in used else '':15} {code} {s}s {json.dumps(body)[:200]}")
        time.sleep(0.5)
    code, body, _ = get(HOSTS["production shared"] + "/markets?limit=1&status=open&series_ticker=KXNBAGAME")
    t = body["markets"][0]["ticker"] if code == 200 and body.get("markets") else None
    print("same market from each production address:", t)
    for name in ("production trading", "production read", "production shared") if t else ():
        code, body, _ = get(f"{HOSTS[name]}/markets/{t}")
        m = body.get("market", {}) if code == 200 else {}
        print(f"  {name:20} {code}", {k: m.get(k) for k in ("status", "yes_bid_dollars", "yes_ask_dollars", "volume_fp")})
        time.sleep(0.5)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
