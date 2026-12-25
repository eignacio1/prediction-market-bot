#!/usr/bin/env python3
"""W178.4: how far the NBA engine was from Kalshi and from the result, every night, with and without each piece.

For every scheduled game of an ET date already past: our price and Kalshi's mid an hour before tip, for the winner, the main spread and
the main total. Variants: plain engine; plus who plays; plus each season piece at its committed weight; ``ours`` (all of them, what the
switches would price). After settlement: one line per game in ``games.jsonl``, one per night in ``nights.jsonl``, both append-only and keyed
(a rerun skips what is written). A scheduled game is either scored or listed ``missing`` with the reason.

Read-only on everything else: the saved inputs beside the board draws, the price archive, the injury reports already on disk (nothing is
fetched), the props box store. No order, no size, no ledger row.

Usage: PM_NBA_WHO_PLAYS=on python3 scripts/engine_vs_kalshi_nightly.py [--date YYYY-MM-DD]
"""
from __future__ import annotations

import argparse
import json
import math
import resource
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]

from prediction_market_bot.board_draws.legs import parse_ticker  # noqa: E402
from prediction_market_bot.c1_signal_ingestion.nba_ingest import kalshi_code  # noqa: E402
from prediction_market_bot.io_jsonl import iter_lines, open_jsonl  # noqa: E402

ET = ZoneInfo("America/New_York")
LEAD = timedelta(minutes=60)          # the price is read an hour before tip
MAX_AGE = timedelta(minutes=65)       # the archive runs every 20 minutes from 17Z and hourly from 12Z
GRACE_DAYS = 3                        # a game with no final score is waited for this long, then listed missing
SERIES = {"winner": "KXNBAGAME", "spread": "KXNBASPREAD", "total": "KXNBATOTAL"}
PIECES = ("form", "stakes", "value", "rest")


def ts(text: str) -> datetime:
    return datetime.fromisoformat(str(text).replace("Z", "+00:00"))


def suffix(day: str, away: str, home: str) -> str:
    return date.fromisoformat(day).strftime("%y%b%d").upper() + away + home


def price(p, family: str, m: float, t: float, side, n) -> float:
    """The engine's probability that a contract settles YES. ``side``: the team the contract is about (None for a total); ``n``: the
    inclusive threshold (margin or total at least n)."""
    from prediction_market_bot.nba_engine import engine_v2 as V
    fam = "ml" if family == "winner" else family
    signed = -m if side == "away" else m
    return float(V.calibrated(p, fam, V.raw_prob(p, fam, signed, t, 1 if fam == "ml" else int(math.ceil(n)))))


def settled(family: str, side, n, margin: float, total: float) -> int:
    if family == "total":
        return int(total >= n)
    signed = -margin if side == "away" else margin
    return int(signed > 0) if family == "winner" else int(signed >= n)


def read_quotes(archive: Path, wanted: dict) -> dict:
    """{event suffix: {ticker: (seen, bid, ask)}}: per ticker the last row at or before the game's price time, not older than MAX_AGE.
    ``wanted``: {suffix: price time}. Day files are ~100 MB: read one line at a time, parse only the lines of tonight's games."""
    days = sorted({d for at in wanted.values() for d in ((at - MAX_AGE).astimezone(timezone.utc).date(), at.astimezone(timezone.utc).date())})
    keys = tuple(f"-{s}" for s in wanted)
    best: dict = {s: {} for s in wanted}
    for day in days:
        try:
            fh = open_jsonl(Path(archive) / f"prices_{day.isoformat()}.jsonl")
        except FileNotFoundError:
            continue
        with fh:
            for line in fh:
                if "KXNBA" not in line or not any(k in line for k in keys):
                    continue
                try:
                    r = json.loads(line)
                    series, ev = r["ticker"].split("-")[:2]
                    if series not in SERIES.values() or ev not in wanted:
                        continue
                    seen = ts(r["run_ts"])
                    if not wanted[ev] - MAX_AGE <= seen <= wanted[ev]:
                        continue
                    old = best[ev].get(r["ticker"])
                    if old is None or seen >= old[0]:
                        best[ev][r["ticker"]] = (seen, float(r.get("yes_bid") or 0), float(r.get("yes_ask") or 1))
                except (ValueError, KeyError, TypeError):
                    continue
    return best


def contracts(quotes: dict, home: str) -> dict:
    """{family: (ticker, side, n, bid, ask, seen)}: the home winner contract (else the away one), and the spread and total whose mid is
    nearest one half. Two-sided quotes only."""
    two = {tk: q for tk, q in quotes.items() if q[1] > 0 and q[2] < 1 and q[1] <= q[2]}
    out: dict = {}
    for family, series in SERIES.items():
        found = []
        for tk, (seen, bid, ask) in two.items():
            if not tk.startswith(series + "-"):
                continue
            leg = parse_ticker(tk)
            if leg.kind != ("ml" if family == "winner" else family):
                continue
            rank = (leg.team != home) if family == "winner" else abs((bid + ask) / 2 - 0.5)
            found.append((rank, tk, leg.side, 1 if family == "winner" else leg.line, bid, ask, seen))
        if found:
            out[family] = min(found, key=lambda x: (x[0], x[1]))[1:]
    return out


def score_game(p, variants: dict, quotes: dict, home: str, margin: float, total: float) -> dict:
    """One game's record body. ``variants``: {name: (mean margin, mean total)}; it must hold "plain" and "ours"."""
    markets = {}
    for family, (tk, side, n, bid, ask, seen) in contracts(quotes, home).items():
        markets[family] = dict(ticker=tk, side=side, n=n, bid=bid, ask=ask, mid=round((bid + ask) / 2, 4),
                               quote_at=seen.strftime("%Y-%m-%dT%H:%M:%SZ"), y=settled(family, side, n, margin, total),
                               p={k: round(price(p, family, m, t, side, n), 6) for k, (m, t) in variants.items()})
    return dict(margin=margin, total=total, means={k: [round(m, 3), round(t, 3)] for k, (m, t) in variants.items()}, markets=markets)


class Saved:
    """The variants of a game from the inputs the producer saved beside its draws, with the news known at the price time."""

    def __init__(self, draws: Path, cache: Path) -> None:
        self.draws, self.cache = Path(draws), Path(cache)
        self._ctx = None

    def _load(self):
        if self._ctx is None:
            from prediction_market_bot.c1_signal_ingestion.nba_injury_reports import InjurySnapshots
            from prediction_market_bot.nba_engine import who_plays as WP

            def no_fetch(*_a, **_k):
                raise OSError("the nightly score reads saved reports only")

            self._ctx = (WP, WP.load_prior(), InjurySnapshots(self.cache, fetch=no_fetch))
        return self._ctx

    def __call__(self, day: str, away: str, home: str, at: datetime):
        """(params, {variant: (m, t)}, meta) or (None, None, {"missing": why})."""
        from prediction_market_bot.board_draws.box_sources import tonight_news
        from prediction_market_bot.nba_engine import engine_v2 as V2, engine_v3 as V3, engine_v4_pam as EP
        fp = self.draws / "nba" / f"{suffix(day, away, home)}.inputs.json"
        try:
            rec = json.loads(fp.read_text())  # ledger-read-ok: one game's inputs record (~20 KB)
        except (OSError, ValueError):
            return None, None, {"missing": "no saved inputs (who-plays off, or the board was not built)"}
        WP, prior, snaps = self._load()
        p, cen = V2.V2Params(**rec["params"]), V3.Centers(rec["centers"])
        row0 = {k: v for k, v in rec["row"].items() if k not in WP.FACTORS and k not in ("season_margin", "season_total")}
        plain = EP.means(p, cen, row0)
        tonight = tonight_news(rec, snaps, at)
        sides = {}
        for side in ("home", "away"):
            w = rec["weights"].get(side)
            sides[side] = None if w is None else WP.from_weights(rec[side], w, prior, tonight["official"], tonight["lineup"].get(side))[0]
        season = rec.get("season") or {}
        meta = {"report_at": tonight["official_at"].isoformat() if tonight["official_at"] else None,
                "lineup_at": tonight["lineup_at"].isoformat() if tonight["lineup_at"] else None,
                "pieces": season.get("pieces") or {}, "who_plays": all(sides.values())}
        if not meta["who_plays"]:                      # the board then carries neither who plays nor a season piece
            meta["why"] = "no report or rotation: priced as the plain engine"
            names = ("who", "ours") + tuple("+" + n for n in PIECES if n in meta["pieces"])
            return p, {"plain": plain, **{n: plain for n in names}}, meta
        who = EP.means(p, cen, {**row0, **WP.pair(sides["home"], sides["away"])})
        variants = {"plain": plain, "who": who}
        for name, v in meta["pieces"].items():
            m, t, wm, wt = v if len(v) == 4 else (*v, v[2])      # a record saved before W179.1 had one weight
            variants["+" + name] = (who[0] + wm * m, who[1] + wt * t)
        sm, st = float(rec["row"].get("season_margin") or 0.0), float(rec["row"].get("season_total") or 0.0)
        variants["ours"] = (who[0] + sm, who[1] + st)
        return p, variants, meta


def load_lines(path: Path) -> list:
    if not Path(path).is_file():
        return []
    return [json.loads(x) for x in iter_lines(path) if x.strip()]


def append(path: Path, rec: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a") as f:
        f.write(json.dumps(rec, sort_keys=True) + "\n")


def schedule(path: Path) -> dict:
    """{ET date: [(away, home, tip)]} in Kalshi codes."""
    out: dict = {}
    for day, home, away, tip in json.loads(Path(path).read_text())["games"]:  # ledger-read-ok: the season's fixed schedule
        out.setdefault(day, []).append((kalshi_code(away), kalshi_code(home), ts(tip)))
    return out


def finals(path: Path) -> dict:
    """{(date, away, home): (home margin, total)} from the props box store's headers."""
    out = {}
    for g in json.loads(Path(path).read_text()).values():  # ledger-read-ok: the props box store (~2 MB), read whole by the props runner too
        try:
            s = {h.split(":")[1]: (kalshi_code(h.split(":")[0]), int(h.split(":")[2])) for h in g["hdr"]}
            (a, ap), (h, hp) = s["away"], s["home"]
        except (KeyError, IndexError, ValueError):
            continue
        if ap or hp:
            out[(str(g["date"])[:10], a, h)] = (hp - ap, hp + ap)
    return out


def night_record(day: str, games: list) -> dict:
    """The night's averages over its game lines. A family's averages use the games that have it, the same games for us and Kalshi."""
    done = [g for g in games if "missing" not in g]
    brier: dict = {}
    for family in SERIES:
        have = [g["markets"][family] for g in done if family in g["markets"]]
        if have:
            names = sorted(set.intersection(*(set(m["p"]) for m in have)))
            brier[family] = {"games": len(have), "kalshi": _mean(100 * (m["mid"] - m["y"]) ** 2 for m in have),
                             **{n: _mean(100 * (m["p"][n] - m["y"]) ** 2 for m in have) for n in names},
                             "gap_c": _mean(100 * abs(m["p"]["ours"] - m["mid"]) for m in have)}
    err = {}
    for i, key, result in ((0, "margin", "margin"), (1, "total", "total")):
        if done:
            err[key] = {n: _mean(abs(g["means"][n][i] - g[result]) for g in done) for n in ("plain", "who", "ours")}
    return dict(date=day, scheduled=len(games), scored=len(done), brier=brier, error=err,
                weights={n: max(v[2:], key=abs) for g in done for n, v in g.get("pieces", {}).items()},
                missing=[f"{g['away']}@{g['home']}: {g['missing']}" for g in games if "missing" in g],
                no_market=[f"{g['away']}@{g['home']} {f}" for g in done for f in SERIES if f not in g["markets"]],
                plain_only=[f"{g['away']}@{g['home']}" for g in done if not g.get("who_plays", True)])


def _mean(values) -> float:
    v = list(values)
    return round(sum(v) / len(v), 3)


def night_line(n: dict) -> str:
    """The one line a reader sees."""
    def three(name):
        return "/".join(f"{n['brier'][f][name]:.1f}" if name in n["brier"].get(f, {}) else "-" for f in SERIES)

    out = f"NBA {n['date']}: {n['scored']} of {n['scheduled']} games scored."
    if n["scored"]:
        extra = [f"+{p} {three('+' + p)}" for p in PIECES if n["weights"].get(p)]
        off = [p for p in PIECES if p in n["weights"] and not n["weights"][p]]
        out += (f" Winner/spread/total Brier x100, us {three('ours')} vs Kalshi {three('kalshi')} (plain engine {three('plain')},"
                f" +who plays {three('who')}{''.join(', ' + e for e in extra)}{', ' + ', '.join(off) + ' at weight 0' if off else ''})."
                f" Margin error {n['error']['margin']['ours']:.1f} pts (plain {n['error']['margin']['plain']:.1f}),"
                f" total error {n['error']['total']['ours']:.1f} (plain {n['error']['total']['plain']:.1f}).")
    if n["plain_only"]:
        out += f" Priced without who plays: {', '.join(n['plain_only'])}."
    if n["no_market"]:
        out += f" No two-sided quote: {', '.join(n['no_market'])}."
    out += f" Missing: {'; '.join(n['missing'])}." if n["missing"] else " Missing: none."
    return out


def run(out: Path, games_by_day: dict, results: dict, archive: Path, variants, today: date, only: str = "") -> list:
    """Score every unwritten past night. -> the night records written now."""
    games_path, nights_path = Path(out) / "games.jsonl", Path(out) / "nights.jsonl"
    written = {(g["date"], g["away"], g["home"]): g for g in load_lines(games_path)}
    nights = {n["date"] for n in load_lines(nights_path)}
    first = min(nights) if nights else (today - timedelta(days=GRACE_DAYS)).isoformat()
    days = [only] if only else sorted(d for d in games_by_day if first <= d < today.isoformat())
    done = []
    for day in days:
        if day in nights or day not in games_by_day or day >= today.isoformat():
            continue
        late = (today - date.fromisoformat(day)).days >= GRACE_DAYS
        listed = {(a, h) for a, h, _t in games_by_day[day]}
        for d, away, home in sorted(results):           # played but not in the schedule file (a game added in season)
            if d == day and (away, home) not in listed and (d, away, home) not in written:
                rec = dict(date=d, away=away, home=home, missing="played but not in the schedule file (no tip time)")
                append(games_path, rec)
                written[(d, away, home)] = rec
        todo = [(a, h, tip) for a, h, tip in games_by_day[day] if (day, a, h) not in written]
        ready = [x for x in todo if (day, x[0], x[1]) in results]
        quotes = read_quotes(archive, {suffix(day, a, h): tip - LEAD for a, h, tip in ready}) if ready else {}
        waiting = False
        for away, home, tip in todo:
            key = (day, away, home)
            rec = dict(date=day, away=away, home=home, tip=tip.strftime("%Y-%m-%dT%H:%M:%SZ"))
            if key not in results:
                if not late:
                    waiting = True
                    continue
                rec["missing"] = "no final score"
            else:
                try:
                    p, v, meta = variants(day, away, home, tip - LEAD)
                    q = quotes.get(suffix(day, away, home)) or {}
                    if v is None:
                        rec["missing"] = meta["missing"]
                    elif not contracts(q, home):
                        rec["missing"] = "no two-sided Kalshi quote an hour before tip"
                    else:
                        rec.update(meta, **score_game(p, v, q, home, *results[key]))
                except Exception as e:  # noqa: BLE001 - one game may not take the night with it
                    rec["missing"] = f"error {type(e).__name__}: {str(e)[:120]}"
            append(games_path, rec)
            written[key] = rec
        if waiting:
            continue                                    # the night line is written once, when every game has one
        night = night_record(day, [g for k, g in sorted(written.items()) if k[0] == day])
        night["line"] = night_line(night)
        append(nights_path, night)
        done.append(night)
    return done


def peak_mb() -> float:
    kb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return round(kb / (1024 * 1024 if sys.platform == "darwin" else 1024), 1)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "exp_output" / "ENGINE_VS_KALSHI"))
    ap.add_argument("--draws-root", default=str(ROOT / "exp_output" / "BOARD_DRAWS"))
    ap.add_argument("--quote-root", default=str(ROOT / "exp_output" / "PRICE_ARCHIVE"))
    ap.add_argument("--box", default=str(ROOT / "data" / "raw" / "nba_props" / "box.json"))
    ap.add_argument("--schedule", default=str(ROOT / "data" / "reference" / "nba_schedule_2026_27.json"))
    ap.add_argument("--injury-cache", default=str(ROOT / "data" / "raw" / "nba_injury"))
    ap.add_argument("--date", default="", help="one ET date; default: every unwritten past night")
    a = ap.parse_args(argv)
    nights = run(Path(a.out), schedule(Path(a.schedule)), finals(Path(a.box)), Path(a.quote_root),
                 Saved(Path(a.draws_root), Path(a.injury_cache)), datetime.now(ET).date(), a.date)
    for n in nights:
        print(n["line"])
    print(json.dumps({"event": "NBA_ENGINE_VS_KALSHI", "nights": [n["date"] for n in nights], "peak_mb": peak_mb()}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
