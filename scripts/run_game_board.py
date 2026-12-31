"""W190.1: open a game and list every trade we could make on it (12_EXPLORATORY/board_arms_190/SPEC.md).

The newest row per (ticker, band) of each game, before and during it, gets the game's answer (``game_path.decide``, switch on for this call only;
the row is not changed), then ``game_board.build`` once a game. One record a line with its arms inside, written only when a price, a fact or a
side changed. Reads rows and saved games; no order, no ledger write, no result read. Off unless ``PM_GAME_BOARD`` is set, or ``--dry``.

  run_game_board.py --dry                                   # the server's newest rows; writes nothing
  run_game_board.py --quotes prices_D.jsonl --band T2 --draws-root DIR --out DIR [--replay] [--game SUFFIX]
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import importlib.util
import json
import os
import re
import resource
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from prediction_market_bot.board_draws import legs as L  # noqa: E402
from prediction_market_bot.board_draws import store  # noqa: E402
from prediction_market_bot.c5_execution import market_type_registry as REG  # noqa: E402
from prediction_market_bot.decision_trees import game_board as B  # noqa: E402
from prediction_market_bot.decision_trees import game_path as GP  # noqa: E402
from prediction_market_bot.decision_trees import line_answers as LA  # noqa: E402
from prediction_market_bot.io_jsonl import open_jsonl  # noqa: E402

SPORTS = ("nba", "nfl", "nhl")
OUT = ROOT / "data" / "shadow" / "game_board"
ROW_DIRS = ("exp_output", "data", "05_RESEARCH_EXPERIMENTS", "12_EXPLORATORY")   # where today's writers keep rows (push_test.server_read)
RECORDER = {"moneyline", "spread", "game_total"}                                 # the NBA in-play recorder: no sport prefix, no band
SAME = ("band", "game", "ticker", "cell", "facts_as_of", "facts", "clock", "quote_ts")     # one a line
ARM = ("arm", "side", "how", "view", "entry", "fee", "ours", "edge", "can", "why_not", "note", "worth", "fills")


# --- rows ---------------------------------------------------------------------------------------------------------------------------------

def map_recorder(row: dict):
    """The recorder's row as a board row (a copy). None for a part of a game: the registry has no cell for it."""
    if str(row.get("segment") or "full") != "full" or row.get("status") == "post":
        return None
    return {**row, "market_type": f"{row.get('sport')}_{row['market_type']}".upper(), "band": "T3" if row.get("status") == "pre" else "T4"}


def ledger_rows(root: Path, hours: float, tail_mb: float, skipped: Counter) -> tuple:
    """({(ticker, band): newest row}, {(ticker, band): the mid before it}) from the end of every row file written in the last ``hours``."""
    since = time.time() - hours * 3600
    newest, prev = {}, {}
    for top in ROW_DIRS:
        for path in sorted((root / top).rglob("*.jsonl")):
            if path.stat().st_mtime < since or "game_board" in path.parts or "PRICE_ARCHIVE" in path.parts:
                continue
            with open(path, "rb") as fh:  # ledger-read-ok: the tail only, one line at a time
                start = max(0, path.stat().st_size - int(tail_mb * 1e6))
                fh.seek(start)
                if start:
                    fh.readline()
                for raw in fh:
                    if b'"market_ticker"' not in raw or (b'"yes_ask"' not in raw and b'"legs"' not in raw):
                        continue
                    try:
                        row = json.loads(raw)
                        ts = str(row.get("ts_utc") or row.get("ts") or "")
                        if ts and datetime.fromisoformat(ts.replace("Z", "+00:00")).timestamp() < since:
                            continue
                        if str(row.get("market_type")) in RECORDER:
                            row = map_recorder(row)
                            if row is None:
                                skipped["recorder part of a game: no registry cell"] += 1
                                continue
                        if not row.get("market_type") or not row.get("band") or str(row["market_type"]).lower().split("_")[0] not in SPORTS:
                            continue
                        key = (row["market_ticker"], str(row["band"]))
                    except (ValueError, KeyError, TypeError, AttributeError):
                        skipped["unreadable row"] += 1
                        continue
                    old = newest.get(key)
                    if old and str(old.get("ts_utc") or old.get("ts") or "") > ts:
                        continue
                    if old:
                        m = _mid(old)
                        if m is not None:
                            prev[key] = m
                    newest[key] = row
    return newest, prev


def _mid(row: dict):
    bid, ask = row.get("yes_bid"), row.get("yes_ask")
    return None if bid is None or ask is None else (float(bid) + float(ask)) / 2


def quote_row(q: dict, band: str, ts: str):
    """One price-archive quote as a board row, or None when its series has no registry market."""
    series = str(q.get("series_ticker") or q.get("ticker", "").split("-")[0])
    market = REG._MARKET_TYPE_BY_SERIES_TICKER.get(series)
    sport = None if market is None else market.value.split("_")[0]
    if sport not in SPORTS or not re.match(r"\d\d[A-Z]{3}\d\d", (q.get("ticker", "").split("-") + [""])[1]):
        return None
    return {"sport": sport.upper(), "market_type": market.value.upper(), "band": band, "market_ticker": q["ticker"],
            "event_ticker": q.get("event_ticker"), "series_ticker": series, "yes_bid": _num(q.get("yes_bid")),
            "yes_ask": _num(q.get("yes_ask")), "ts_utc": ts}


def _num(x):
    return None if x in (None, "") else float(x)


def ladder_views(rows: list) -> dict:
    """{ticker: what the game's OTHER lines, quoted within 90 minutes before it, say this line's YES is worth}. Winner, spread and totals only."""
    mids = {r["market_ticker"]: (str(r.get("ts_utc") or r.get("ts") or ""), _mid(r)) for r in rows
            if r.get("yes_bid") is not None and r.get("yes_ask") is not None and 0 < r["yes_bid"] <= r["yes_ask"] < 1}
    out = {}
    for t, (ts, mid) in mids.items():
        others = {u: m for u, (then, m) in mids.items() if LA._age_ok(then, ts)}
        gap = LA.ladder_gap_of(t, mid, others)
        if gap is not None and 0 < mid - gap < 1:
            out[t] = round(mid - gap, 6)
    return out


def quote_passes(paths: list, band: str, game: str = "", until: str = ""):
    """Each price snapshot in file order as ({(ticker, band): row}, {(ticker, band): that ticker's mid at its earlier snapshot},
    {ticker: a note when that earlier price is over 2 h old})."""
    seen, now, run = {}, {}, None

    def done():
        prev, notes = {}, {}
        for k, r in now.items():
            if k in seen:
                mid, ts = seen[k]
                prev[k] = mid
                age = (_time(r["ts_utc"]) - _time(ts)).total_seconds() / 3600
                if age > 2:
                    notes[k[0]] = f"earlier price is {age:.0f} h old, not the previous row"
        seen.update({k: (_mid(r), r["ts_utc"]) for k, r in now.items()})
        return now, prev, notes

    for path in paths:
        with open_jsonl(path) as fh:  # ledger-read-ok: streamed, one snapshot and one mid a ticker held
            for line in fh:
                if '"KXN' not in line or (game and game not in line):
                    continue
                q = json.loads(line)
                ts = q.get("run_ts") or ""
                if until and ts > until:
                    continue
                if ts != run:
                    if now:
                        yield done()
                    now, run = {}, ts
                row = quote_row(q, band, ts)
                if row:
                    now[(row["market_ticker"], band)] = row
    if now:
        yield done()


def newest_of(passes, hours: float) -> list:
    """Every line's newest price over all snapshots (a snapshot can be partial), as one pass like ``ledger_rows``. [] when there is none."""
    newest, prev, notes, last = {}, {}, {}, ""
    for now, before, note in passes:
        for k, r in now.items():
            newest[k] = r
            prev.pop(k, None)
            notes.pop(k[0], None)
            last = max(last, r["ts_utc"])
        prev.update(before)
        notes.update(note)
    if not newest:
        return []
    keep = {k: r for k, r in newest.items() if (_time(last) - _time(r["ts_utc"])).total_seconds() <= hours * 3600}
    return [(keep, {k: v for k, v in prev.items() if k in keep}, notes)]


def _time(text: str) -> datetime:
    return datetime.fromisoformat(str(text).replace("Z", "+00:00"))


# --- one pass -----------------------------------------------------------------------------------------------------------------------------

def game_of(row: dict) -> str:
    t = str(row["market_ticker"])
    return str(row.get("game") or (t.split("-")[1] if "-" in t else t))


def stages_env() -> dict:
    """The frame's stages that are in the code today: a stage not written yet is left out, not reported once a line."""
    on = [s for s in B.STAGES if importlib.util.find_spec(f"{B.__name__}.{s}")]
    return {B.SWITCH: ",".join(on)}


def board(newest: dict, prev: dict, draws_root=None, now: str = "", prev_note=None):
    """Yields (game, sport, build result) once a game. One saved game is held at a time."""
    games = defaultdict(list)
    for key, row in newest.items():
        games[(str(row.get("sport") or row["market_type"].split("_")[0]).upper(), game_of(row))].append((key, row))
    env = stages_env()
    for (sport, game), rows in sorted(games.items()):
        key = f"{sport.lower()}:{game}"
        ctx = {"sport": sport, "game_key": key, "prev_mid": {}, "now": now or None, "draws_root": draws_root}
        saved = store.load(str(draws_root), key) if draws_root else None
        out = {"strings": [], "notes": [], "stages": []}
        by_band = defaultdict(list)
        for (ticker, band), row in rows:
            by_band[band].append((ticker, row))
        for band, its in sorted(by_band.items()):                    # prev_mid is by ticker: one band at a time
            ctx["prev_mid"] = {t: r.get("prev_mid", prev.get((t, band))) for t, r in its if r.get("prev_mid", prev.get((t, band))) is not None}
            ctx["prev_mid_note"] = prev_note
            pairs, ladder = [], ladder_views([r for _, r in its])
            for ticker, row in sorted(its, key=lambda x: x[0]):
                dctx = {"prev_mid": ctx["prev_mid"].get(ticker), "draws_root": draws_root}
                if draws_root:                                       # players read a held game; lines load it themselves
                    dctx["draws"] = saved
                asked = {**row, "sport": row.get("sport") or sport}
                decision = None if row.get("legs") else GP.decide(asked, dctx, env={GP.SWITCH: "on"}).get(GP.KEY)
                if ticker in ladder and not row.get("legs"):         # our own game is added by the arms from ``our_p``
                    decision = {**(decision or {"no_price": "no game model answers this market at this band"}), "views": {"ladder": ladder[ticker]}}
                elif decision is None and not row.get("legs"):
                    decision = {"no_price": "no game model answers this market at this band"}
                pairs.append((row, decision))
            got = B.build(pairs, ctx, env)
            out["strings"] += got.get("strings", [])
            out["notes"] += got.get("notes", [])
            out["stages"] = got.get("stages", out["stages"])
        yield game, sport, out


# --- the compact file ---------------------------------------------------------------------------------------------------------------------

def sid_of(s: dict) -> str:
    return f"{s['ticker']}|{s['band']}|{s['arm']}|{s['side']}|{s['how']}|{s['view']}"


def pack(strings: list) -> list:
    """One record a line: what the line shares once, then each arm's own fields. ``unpack`` gives the strings back exactly."""
    lines = defaultdict(list)
    for s in strings:
        lines[(s["ticker"], s["band"])].append(s)
    out = []
    for group in lines.values():
        first = group[0]
        shared = {k: first[k] for k in SAME if all(s[k] == first[k] for s in group)}
        arms = []
        for s in group:
            extra = {k: v for k, v in s.items() if k not in shared and k not in ARM and not (k == "sid" and v == sid_of(s))}
            arms.append([s[k] for k in ARM] + ([extra] if extra else []))
        out.append({**shared, "a": arms})
    return out


def unpack(record: dict) -> list:
    shared = {k: v for k, v in record.items() if k != "a"}
    out = []
    for values in record["a"]:
        s = {**shared, **dict(zip(ARM, values))}
        s.update(values[len(ARM)] if len(values) > len(ARM) else {})
        s.setdefault("sid", sid_of(s))
        out.append(s)
    return out


def read_board(path: Path):
    """Yields the newest strings of every line in one day's file, one line's text held until it is unpacked."""
    latest = {}
    with open_jsonl(path) as fh:  # ledger-read-ok: our own compact file, one record a line
        for line in fh:
            r = json.loads(line)
            latest[(r.get("ticker"), r.get("band"))] = line
    for line in latest.values():
        yield from unpack(json.loads(line))


def signature(record: dict) -> str:
    """Changes with a price, a fact or a side. Not with the clock time, and not with how old a saved game has grown."""
    arms = [[re.sub(r"[\d.]+ h old", "h old", v) if isinstance(v, str) else v for v in a] for a in record["a"]]
    return hashlib.sha1(json.dumps([arms, record.get("facts")], sort_keys=True, default=str).encode()).hexdigest()[:16]


def write_changed(strings: list, seen: dict) -> tuple:
    """(records, their text) for the lines whose price, fact or side changed since ``seen`` {line: signature}, which is updated."""
    text = []
    for r in pack(strings):
        key, sig = f"{r['ticker']}|{r['band']}", signature(r)
        if seen.get(key) != sig:
            seen[key] = sig
            text.append(json.dumps(r, separators=(",", ":"), default=str) + "\n")
    return len(text), "".join(text)


def append_pass(path, text: str) -> int:
    """One pass as one gzip block on the end of the day's file. Returns its bytes on disk; ``path`` None counts without writing."""
    if not text:
        return 0
    data = gzip.compress(text.encode(), 6, mtime=0)
    if path is not None:
        with open(path, "ab") as fh:
            fh.write(data)
    return len(data)


# --- the page ----------------------------------------------------------------------------------------------------------------------------

def page(strings: list, title: str) -> str:
    """One game on a page: strings that can act over all strings, by market, arm and band, and why the rest cannot."""
    def table(head: str, key) -> list:
        n, ok = Counter(), Counter()
        for s in strings:
            n[(key(s), s["arm"])] += 1
            ok[(key(s), s["arm"])] += bool(s["can"])
        rows = [f"| {head} | " + " | ".join(B.ARMS) + " |", "|---" * (len(B.ARMS) + 1) + "|"]
        return rows + [f"| {k} | " + " | ".join(f"{ok[(k, a)]}/{n[(k, a)]}" for a in B.ARMS) + " |" for k in sorted({k for k, _ in n})]

    why = Counter((s["arm"], re.sub(r"[\d.]+ h old", "h old", s["why_not"])) for s in strings if not s["can"])
    notes = Counter((s["arm"], re.sub(r"[\d.]+ h old", "h old", part)) for s in strings if s["note"] for part in s["note"].split("; "))
    lines = len({(s["ticker"], s["band"]) for s in strings})
    out = [f"# {title}", "", f"{lines} lines, {len(strings)} strings, {sum(bool(s['can']) for s in strings)} can act. "
           "Each cell is strings that can act / strings. Counts, not results: nothing here is graded.", "",
           "Each arm has two ways in (take, rest). MODEL_FADE has one pair a view; a books price is not held for any line.", "",
           "## By market", ""] + table("market", lambda s: s["cell"].split("|")[0]) + ["", "## By band", ""] + table("band", lambda s: s["band"])
    out += ["", "## By way in", ""] + table("way", lambda s: "rest" if str(s["how"]).startswith("rest") else "take" if s["can"] else "no side")
    out += ["", "## Model arm, by view", ""] + table("view", lambda s: str(s["view"]) if s["arm"] == "MODEL_FADE" else "(other arms)")
    out += ["", "## Why a string cannot act", "", "| arm | strings | reason |", "|---|---|---|"]
    out += [f"| {a} | {n} | {r} |" for (a, r), n in sorted(why.items(), key=lambda x: (B.ARMS.index(x[0][0]), -x[1]))]
    out += ["", "## Notes carried on strings that can act", "", "| arm | strings | note |", "|---|---|---|"]
    out += [f"| {a} | {n} | {r} |" for (a, r), n in sorted(notes.items(), key=lambda x: (B.ARMS.index(x[0][0]), -x[1]))]
    ready = [t for t in sorted({s["ticker"] for s in strings})
             if {(s["arm"], str(s["how"]).split("@")[0]) for s in strings if s["ticker"] == t and s["can"]} >= {(a, w) for a in B.ARMS for w in B.WAYS}]
    if ready:
        out += ["", f"## One line, every trade: `{ready[0]}`", "", "| arm | view | side | how | pays | fee | ours | edge |", "|---|---|---|---|---|---|---|---|"]
        out += [f"| {s['arm']} | {s['view']} | {s['side']} | {s['how']} | {s['entry']} | {s['fee']} | {s['ours']} | {s['edge']} |"
                for s in strings if s["ticker"] == ready[0]]
    return "\n".join(out) + "\n"


def listing(s: dict) -> str:
    """One string as one text line."""
    head = f"{s['ticker']:<48} {s['band']:<8} {s['arm']:<11}"
    return head + (f" {s['side']:<3} {s['how']:<11} {str(s['view']):<8} fee {s['fee']} edge {s['edge']}" if s["can"] else f" no: {s['why_not']}")


# --- run ----------------------------------------------------------------------------------------------------------------------------------

def peak_mb() -> float:
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1 << 20 if sys.platform == "darwin" else 1 << 10), 1)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", type=Path, default=ROOT)
    ap.add_argument("--hours", type=float, default=12.0)
    ap.add_argument("--tail-mb", type=float, default=20.0)
    ap.add_argument("--quotes", nargs="*", help="price snapshots instead of the writers' rows")
    ap.add_argument("--band", default="T2", help="the band snapshot quotes are read as")
    ap.add_argument("--replay", action="store_true", help="every snapshot as its own pass, not each line's newest price")
    ap.add_argument("--until", default="", help="leave out snapshots after this time")
    ap.add_argument("--draws-root", type=Path)
    ap.add_argument("--game", default="", help="one game's ticker suffix")
    ap.add_argument("--sport", default=",".join(SPORTS))
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--list", action="store_true", help="print every string (use with --game)")
    ap.add_argument("--page", type=Path, help="write the game as one page (use with --game)")
    ap.add_argument("--dry", action="store_true", help="count and measure; write nothing")
    a = ap.parse_args(argv)
    if not a.dry and not B.stages_on(os.environ):
        print("PM_GAME_BOARD is off: nothing to do")
        return 0
    sports = {s.strip().upper() for s in a.sport.split(",")}
    skipped: Counter = Counter()
    if a.quotes:
        passes = quote_passes(a.quotes, a.band, a.game, a.until)
        if not a.replay:
            passes = newest_of(passes, a.hours)
    else:
        passes = [(*ledger_rows(a.root, a.hours, a.tail_mb, skipped), None)]
    path = None
    if not a.dry:
        a.out.mkdir(parents=True, exist_ok=True)
    seen, day = {}, None
    n_pass = written = size = 0
    counts, can, why, notes = Counter(), Counter(), Counter(), []
    games = set()
    for newest, prev, note in passes:
        newest = {k: r for k, r in newest.items() if str(r.get("sport") or r["market_type"].split("_")[0]).upper() in sports
                  and (not a.game or game_of(r) == a.game)}
        if not newest:
            continue
        stamp = max(str(r.get("ts_utc")) for r in newest.values()) if a.quotes else datetime.now(timezone.utc).isoformat()
        if str(stamp)[:10] != day:                                   # each day's file stands alone
            day, seen = str(stamp)[:10], {}
            path = None if a.dry else a.out / f"board_{day.replace('-', '')}.jsonl.gz"
            state = None if a.dry else a.out / "state.json"
            if state is not None and state.exists():
                old = json.loads(state.read_text())  # ledger-read-ok: our own small state file
                seen = old["seen"] if old.get("day") == day else {}
        counts, can, why = Counter(), Counter(), Counter()           # the counts are the last pass's
        block: list = []
        for game, sport, out in board(newest, prev, a.draws_root, str(stamp), note):
            games.add((sport, game))
            notes += out["notes"][:3]
            for s in out["strings"]:
                counts[sport] += 1
                if s["can"]:
                    can[(sport, s["arm"])] += 1
                else:
                    why[(sport, s["arm"], re.sub(r"[\d.]+ h old", "h old", s["why_not"]))] += 1
            if a.list:
                print("\n".join(listing(s) for s in out["strings"]))
            if a.page:
                a.page.write_text(page(out["strings"], f"{sport} {game}, band {a.band}, prices to {str(stamp)[:16]}Z"))
            n, text = write_changed(out["strings"], seen)
            written += n
            block.append(text)
        size += append_pass(path, "".join(block))
        n_pass += 1
        if not a.dry:
            (a.out / "state.json").write_text(json.dumps({"day": day, "seen": seen}))
    for (sport, arm, reason), n in sorted(why.items(), key=lambda x: (x[0][0], x[0][1], -x[1])):
        if n >= 5:
            print(f"REFUSED|{sport}|{arm}|{n}|{reason[:110]}")
    print(json.dumps({"passes": n_pass, "games": len(games), "strings_last_pass": dict(counts),
                      "can_last_pass": {f"{s}|{arm}": n for (s, arm), n in sorted(can.items())}, "records": written, "bytes": size,
                      "skipped": dict(skipped), "notes": notes[:5], "peak_rss_mb": peak_mb(), "dry": a.dry}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
