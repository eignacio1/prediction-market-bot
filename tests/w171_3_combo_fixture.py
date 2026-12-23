"""W171.3: synthetic 10-game slate for the combo writer (box.json store, tips.json, fake Kalshi open-combo pages).

Sizes follow the box on 2026-12-22: box.json ~8.8 MB, ~5 KB and ~13 legs a market. Deterministic."""
from __future__ import annotations

import io
import json
import random
import urllib.parse
from datetime import date, datetime, timedelta, timezone

from prediction_market_bot.pregame_shadow.nba_forecaster import KALSHI_CODES

NOW = datetime(2026, 12, 22, 22, 40, tzinfo=timezone.utc)
CODES = sorted(KALSHI_CODES)[:30]
FIRST = ["Alan", "Ben", "Cal", "Dan", "Eli", "Finn", "Gus", "Hal", "Ike", "Jon", "Kai", "Lou", "Max"]
KEYS = ["minutes", "points", "fieldGoalsMade-fieldGoalsAttempted", "threePointFieldGoalsMade-threePointFieldGoalsAttempted",
        "freeThrowsMade-freeThrowsAttempted", "rebounds", "assists", "turnovers", "steals", "blocks", "offensiveRebounds",
        "defensiveRebounds", "fouls", "plusMinus"]
_MON = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]


def _last(code: str, i: int) -> str:
    return "Q" + code.lower() + "abcdefghijklm"[i]


def _sfx(d: date, away: str, home: str) -> str:
    return f"{d.year % 100:02d}{_MON[d.month - 1]}{d.day:02d}{away}{home}"


def slate() -> list:
    """[(date, away, home, tip)]: 10 games tonight (inside the 0-3 h window) and 10 on each of the next two days."""
    out = []
    for day in range(3):
        for i in range(10):
            d = date(2026, 12, 22) + timedelta(days=day)
            out.append((d, CODES[2 * i + 0], CODES[2 * i + 1], NOW + timedelta(days=day, minutes=20 + 15 * i)))
    return out


def write_store(raw, n_games: int = 940) -> None:
    rng = random.Random(1)
    box = {}
    for g in range(n_games):
        d = date(2025, 10, 21) + timedelta(days=g * 420 // n_games)
        away, home = rng.sample(CODES, 2)
        players, hdr = [], []
        for code, side in ((home, "home"), (away, "away")):
            athletes = []
            for i in range(13):
                m = max(0, 34 - 3 * i + rng.randint(-3, 3))
                stats = [str(m), str(rng.randint(0, 30)), "5-11", f"{rng.randint(0, 5)}-{rng.randint(5, 9)}", "2-2",
                         str(rng.randint(0, 12)), str(rng.randint(0, 9)), "1", "1", "0", "1", "3", "2", "+4"]
                athletes.append({"athlete": {"id": str(1000 * CODES.index(code) + i), "displayName": f"{FIRST[i]} {_last(code, i)}",
                                             "shortName": f"{FIRST[i][0]}. {_last(code, i)}",
                                             "links": [{"href": "https://example.invalid/player/" + "x" * 60}]},
                                 "didNotPlay": m == 0, "starter": i < 5, "stats": [] if m == 0 else stats})
            players.append({"team": {"abbreviation": code, "displayName": code, "logo": "x" * 80},
                            "statistics": [{"keys": KEYS, "athletes": athletes}]})
            hdr.append(f"{code}:{side}:{rng.randint(95, 130)}")
        box[str(401000000 + g)] = {"date": d.isoformat(), "box": {"players": players}, "hdr": hdr}
    raw.mkdir(parents=True, exist_ok=True)
    (raw / "box.json").write_text(json.dumps(box))
    (raw / "tips.json").write_text(json.dumps({f"{d.isoformat()}|" + "|".join(sorted((a, h))): t.isoformat() for d, a, h, t in slate()}))


def _leg(rng, sfx: str, away: str, home: str) -> dict:
    series = rng.choice(["KXNBAGAME", "KXNBASPREAD", "KXNBATOTAL", "KXNBAPTS", "KXNBAPTS", "KXNBAREB", "KXNBAAST", "KXNBA3PT"])
    team = rng.choice([away, home])
    if series == "KXNBAGAME":
        tail = team
    elif series == "KXNBASPREAD":
        tail = f"{team}{rng.randint(1, 12)}"
    elif series == "KXNBATOTAL":
        tail = str(rng.randint(200, 250))
    else:
        i = rng.randint(0, 9)
        tail = f"{team}{FIRST[i][0]}{_last(team, i).upper()}{i}-{rng.randint(1, 25)}"
    ev = f"{series}-{sfx}"
    return {"event_ticker": ev, "market_ticker": f"{ev}-{tail}", "side": rng.choice(["yes", "yes", "no"])}


def page(i: int, size: int = 250) -> dict:
    """Page i of the open multivariate combos: ~18% same-game NBA, the rest multi-game or another sport."""
    rng = random.Random(1000 + i)
    games, out = slate(), []
    for k in range(size):
        ticker = f"KXMVECROSSCATEGORY-S2026FIX{i:04d}-{k:04d}{rng.randrange(16**8):08X}"
        u, n = rng.random(), rng.randint(2, 24)
        if u < 0.18:
            d, a, h, _ = games[rng.randrange(10) if rng.random() < 0.6 else rng.randrange(30)]
            legs = [_leg(rng, _sfx(d, a, h), a, h) for _ in range(n)]
        else:
            legs = []
            for _ in range(n):
                d, a, h, _ = games[rng.randrange(10)]
                legs.append(_leg(rng, _sfx(d, a, h), a, h))
            if u > 0.6:
                for leg in legs:
                    leg["event_ticker"] = leg["event_ticker"].replace("KXNBA", "KXNHL")
        q = rng.random() < 0.05
        words = ",".join("yes Some Player: 4+" for _ in range(n))
        out.append({"ticker": ticker, "event_ticker": ticker.rsplit("-", 1)[0], "mve_collection_ticker": "KXMVECROSSCATEGORY-R",
                    "mve_selected_legs": legs, "title": words, "yes_sub_title": words, "no_sub_title": words,
                    "custom_strike": {"Associated Markets": ",".join(leg["market_ticker"] for leg in legs),
                                      "Associated Events": ",".join(leg["event_ticker"] for leg in legs),
                                      "Associated Market Sides": ",".join(leg["side"] for leg in legs)},
                    "price_ranges": [{"start": "0.0000", "end": "0.0100", "step": "0.0001"}] * 3,
                    "rules_secondary": "Kalshi is not affiliated, associated, authorized or endorsed by any league. " * 6,
                    "status": "active", "market_type": "binary", "open_time": NOW.isoformat(), "close_time": NOW.isoformat(),
                    "yes_bid_dollars": "0.0100" if q else "0.0000", "yes_bid_size_fp": "5.00" if q else "0.00",
                    "yes_ask_dollars": "0.0500" if q else "0.0000", "yes_ask_size_fp": "30.00" if q else "0.00",
                    "last_price_dollars": "0.0000", "volume_fp": "0.00", "open_interest_fp": "0.00"})
    return {"markets": out, "cursor": str(i + 1)}


def urlopen(n_pages: int = 320):
    """Stand-in for urllib.request.urlopen: serves ``n_pages`` pages, then an empty cursor."""
    def _open(req, timeout=None):
        if "/markets?" not in getattr(req, "full_url", ""):
            raise OSError("fixture: no network")   # the injury-report PDFs: no report readable
        i = int(urllib.parse.parse_qs(urllib.parse.urlparse(req.full_url).query).get("cursor", ["0"])[0])
        d = page(i)
        if i >= n_pages - 1:
            d["cursor"] = ""
        return io.BytesIO(json.dumps(d).encode())
    return _open
