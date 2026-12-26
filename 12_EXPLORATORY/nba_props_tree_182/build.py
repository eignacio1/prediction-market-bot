"""W182.1: join the pull (quotes, settlement) with price.py's v2 prices into one compressed table, and read it back.
Usage: build.py --raw <pull dir> --prices <prices.json> --store <raw store>   -> quotes.json.gz beside this file
read() is the one reader. README.md says what each column is."""
from __future__ import annotations

import argparse
import collections
import gzip
import json
import sys
from datetime import date as date_
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402

OUT = HERE / "quotes.json.gz"
TIMES = (240, 60, 30)
COLS = (["game", "date", "season_type", "player", "name", "team", "stat", "strike", "mean_before", "games_before", "ticker",
         "settle"] + [f"{k}{t}" for t in TIMES for k in ("bid", "ask", "vol")]
        + ["mid240", "mid60", "mid30", "spread240", "low_next_hour", "high_next_hour", "v2", "mean_exp", "nb_size", "min_exp",
           "sd_min", "rate_exp", "role_min", "last5", "games_n", "stars_out", "vac_min", "listed_out", "found_in_lineup", "b2b",
           "games_missed", "played", "min_played", "actual", "rate_real", "over"])
BOXCOL = {"points": "points", "rebounds": "rebounds_total", "assists": "assists", "threes": "three_pointers_made"}


def quote_at(candles, t):
    """(bid, ask, volume so far) from the last candle ending at or before t; no two-sided book -> (None, None, volume)."""
    upto = [c for c in candles if c[0] <= t]
    vol = round(sum(c[5] for c in upto), 2)
    if not upto:
        return None, None, vol
    bid, ask = upto[-1][1], upto[-1][2]
    return (bid, ask, vol) if bid is not None and ask is not None and 0 < bid < ask < 1 else (None, None, vol)


def read() -> pd.DataFrame:
    d = json.loads(gzip.open(OUT, "rt").read())
    return pd.DataFrame(d["rows"], columns=d["columns"])


def minutes(x) -> float:
    a = str(x).split(":")
    try:
        return int(a[0]) + (float(a[1]) / 60 if len(a) > 1 else 0.0)
    except ValueError:
        return 0.0


def box_tables(store: Path):
    """2025-26 results: player line, each team's game dates in order, and each player's team games."""
    b = pd.read_parquet(store / "player_box" / "player_box_2026.parquet")
    b["gk"] = b.game_id.astype(str).str.lstrip("0")
    b["min"] = b.minutes.map(minutes)
    line = {(r.gk, r.person_id): r for r in b.itertuples()}
    s = pd.read_parquet(store / "schedule" / "schedule_2026.parquet", columns=["game_id", "game_date"])
    date = dict(zip(s.game_id.astype(str).str.lstrip("0"), s.game_date.astype(str).str[:10]))
    team_games = {t: sorted((date[g], g) for g in set(x.gk)) for t, x in b.groupby("team_tricode")}
    appeared = {p: set(x.gk[x["min"] > 0]) for p, x in b.groupby("person_id")}
    return line, team_games, appeared


def main(raw: Path, prices: Path, store: Path) -> None:
    line, team_games, appeared = box_tables(store)
    px = {r["ticker"]: r for r in json.loads(prices.read_text())["prices"]}
    rows, counts, skipped = [], collections.Counter(), collections.Counter()
    for f in sorted(raw.glob("g*.json.gz")):
        g = json.load(gzip.open(f, "rt"))
        counts["games_pulled"] += 1
        skipped.update(g["skipped"])
        if not g["listed"]:
            continue
        counts["games_with_markets"] += 1
        counts["player_stats_listed"] += g["listed"]
        for m in g["markets"]:
            p = px.get(m["ticker"])
            if p is None:
                counts["no_v2_price"] += 1
                continue
            t240 = g["tip"] - 14400
            hour = [c for c in m["candles"] if t240 < c[0] <= t240 + 3600]
            q = [v for t in TIMES for v in quote_at(m["candles"], g["tip"] - 60 * t)]
            gk = g["game"].lstrip("0")
            before = [(d, x) for d, x in team_games.get(m["team"], []) if d < g["date"]]
            b2b = bool(before) and (date_.fromisoformat(g["date"]) - date_.fromisoformat(before[-1][0])).days == 1
            missed = 0
            for _, x in reversed(before):
                if x in appeared.get(m["player"], ()):
                    break
                missed += 1
            r = line.get((gk, m["player"]))
            mins = float(r.min) if r is not None else 0.0
            actual = int(getattr(r, BOXCOL[m["stat"]])) if mins > 0 else None
            mids = [None if q[i] is None else round((q[i] + q[i + 1]) / 2, 4) for i in (0, 3, 6)]
            rows.append([g["game"], g["date"], g["season_type"], m["player"], m["name"], m["team"], m["stat"], m["strike"],
                         m["mean_before"], m["games_before"], m["ticker"],
                         None if m["settle"] is None else float(m["settle"]), *q, *mids,
                         None if q[0] is None else round(q[1] - q[0], 4),
                         min((c[3] for c in hour if c[3] is not None), default=None),
                         max((c[4] for c in hour if c[4] is not None), default=None),
                         p["v2"], p["mean"], p["size"], p["min_exp"], p["sd_min"], round(p["mean"] / p["min_exp"], 5),
                         p["role_min"], p["last5"], p["games_n"], p["stars_out"], p["vac_min"], p["listed_out"],
                         p["found_in_lineup"], b2b, missed, mins > 0, round(mins, 2), actual,
                         None if actual is None else round(actual / mins, 5),
                         None if actual is None else int(actual >= int(m["strike"] + 0.5))])
    meta = {**counts, "skipped_in_pull": skipped, "rows": len(rows)}
    safe_out(OUT).write_bytes(gzip.compress(json.dumps({"meta": meta, "columns": COLS, "rows": rows}).encode(), 9, mtime=0))
    print(json.dumps(meta, indent=1), f"\n{OUT.stat().st_size / 1e6:.2f} MB")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", type=Path, required=True)
    ap.add_argument("--prices", type=Path, required=True)
    ap.add_argument("--store", type=Path, required=True)
    a = ap.parse_args()
    main(a.raw, a.prices, a.store)
