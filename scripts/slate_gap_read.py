#!/usr/bin/env python3
"""READ-ONLY (W144.2 / GG-2031): why an archive game has no arm-order event, counted per game, per sport x family, by cause.

Three sets per (sport, family), games keyed by the date-coded game key (KXNBASPREAD-26NOV12LALBOS-LAL5 -> 26NOV12LALBOS):
  A  archive   PRICE_ARCHIVE prices_<day>.jsonl: games whose date is in [--from, --to]
  S  shadow    a row for the game in any band ledger of that family (NBA/NFL: exp_output/PREGAME_SHADOW, NHL: data/shadow/nhl)
  O  router    logs/arm_orders/orders.jsonl: >= 1 event (arm_order / arm_would_order / arm_skip) for the game

Every game in A without an O event gets exactly one cause, first match wins, and the causes sum to |A - O|:
  before_router_log     game date is before the first day the arm-order log has an event (the router path, W112.3, merged 11-11;
                        the log cannot hold a game that finished before it existed). A window artifact, not a lost game.
  shadow_row_no_arm_event   S has the game, O does not, game date is inside the log's life: shadow wrote it, arm_orders.act never logged it
  no_shadow_<named>     S lacks the game and the game date falls in a named outage (--outage NAME=YYYY-MM-DD..YYYY-MM-DD)
  no_shadow_unknown     S lacks the game, no named outage covers its date
`unknown` is a bucket on purpose. Run logs (logs/*pregame_shadow*.log, `skipped: {...}` lines) are summed per day by reason when
present, so a skip count sits beside each date; without them the table says so. Streams every file one line at a time; writes
nothing but stdout. Python 3.9-safe (the box).

  python3 scripts/slate_gap_read.py [--root DIR] [--from 2026-11-06] [--to 2026-12-03] [--list]
"""
from __future__ import annotations

import argparse
import ast
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Set, Tuple

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "scripts"))

from prediction_market_bot import io_jsonl  # noqa: E402
import arm_funnel_read as af  # noqa: E402

FAMILIES = {  # series -> (sport, family, ledger market type)
    "KXNBAGAME": ("NBA", "moneyline", "MONEYLINE"), "KXNBASPREAD": ("NBA", "spread", "SPREAD"),
    "KXNBATOTAL": ("NBA", "total", "GAME_TOTAL"), "KXNBATEAMTOTAL": ("NBA", "team_total", "TEAM_TOTAL"),
    "KXNHLGAME": ("NHL", "moneyline", "MONEYLINE"), "KXNHLSPREAD": ("NHL", "spread", "PUCK_LINE"),
    "KXNHLTOTAL": ("NHL", "total", "GAME_TOTAL"),
    "KXNFLGAME": ("NFL", "moneyline", "MONEYLINE"), "KXNFLSPREAD": ("NFL", "spread", "SPREAD"),
    "KXNFLTOTAL": ("NFL", "total", "GAME_TOTAL"), "KXNFLTEAMTOTAL": ("NFL", "team_total", "TEAM_TOTAL"),
}
BANDS = ("T1", "T2", "T3")
# Outages named in the open gaps; dates are the box's own (GG-2033 / GG-2014). Overridable with --outage.
DEFAULT_OUTAGES = {"espn_403": (date(2026, 12, 2), date(2026, 12, 4)), "oom_kills": (date(2026, 11, 26), date(2026, 11, 29))}
_EVENT = re.compile(r'"event_ticker":\s*"([^"]+)"')


def ledger_paths(root: Path, sport: str, mtype: str) -> List[Path]:
    if sport == "NHL":
        base, stem = root / "data" / "shadow" / "nhl", "NHL_%s_%s"
    else:
        base, stem = root / "exp_output" / "PREGAME_SHADOW", sport + "_" + sport + "_%s_%s"
    return [base / (stem % (mtype, b) + ".jsonl") for b in BANDS]


def shadow_games(root: Path) -> Dict[Tuple[str, str], Set[str]]:
    """Games with >= 1 row in any band ledger, per (sport, family). Regex on the line, no json parse: the ledgers are the large files."""
    out: Dict[Tuple[str, str], Set[str]] = defaultdict(set)
    for sport, fam, mt in sorted(set(FAMILIES.values())):
        for p in ledger_paths(root, sport, mt):
            try:
                with io_jsonl.open_jsonl(p) as fh:
                    for line in fh:
                        m = _EVENT.search(line)
                        if m:
                            out[(sport, fam)].add(af.game_key(m.group(1)))
            except OSError:
                continue
    return out


def router_games(log: Path) -> Tuple[Dict[Tuple[str, str], Set[str]], Optional[str]]:
    out: Dict[Tuple[str, str], Set[str]] = defaultdict(set)
    first = None
    for r in af.stream_rows(log):
        ts = r.get("ts")
        if ts and (first is None or ts < first):
            first = ts
        et = str(r.get("event_ticker") or "")
        sf = FAMILIES.get(et.split("-")[0])
        if sf:
            out[(sf[0], sf[1])].add(af.game_key(et))
    return out, first


def skip_counts_by_day(log_dir: Path) -> Dict[str, Counter]:
    """Per UTC day, summed `skipped:` reasons from the runner logs (reason only, cell prefix dropped). {} when no log is present."""
    out: Dict[str, Counter] = defaultdict(Counter)
    for p in sorted(log_dir.glob("*pregame_shadow*.log")):
        day = None
        try:
            with open(p, "r", errors="replace") as fh:
                for line in fh:
                    m = re.match(r"run_id=(\d{4})(\d{2})(\d{2})T", line)
                    if m:
                        day = "%s-%s-%s" % m.groups()
                    elif line.startswith("skipped:") and day:
                        try:
                            d = ast.literal_eval(line.split(":", 1)[1].strip())
                        except (ValueError, SyntaxError):
                            continue
                        for k, v in d.items():
                            out[day][k.split(":", 1)[-1]] += int(v)
        except OSError:
            continue
    return out


def classify(g: str, in_shadow: bool, log_first_day: Optional[date], outages: Dict[str, Tuple[date, date]]) -> str:
    d = af.game_date(g)
    gd = d.date() if d else None
    if log_first_day is not None and gd is not None and gd < log_first_day:
        return "before_router_log"
    if in_shadow:
        return "shadow_row_no_arm_event"
    if gd is not None:
        for name, (a, b) in outages.items():
            if a <= gd <= b:
                return "no_shadow_" + name
    return "no_shadow_unknown"


def build(root: Path, d0: date, d1: date, outages: Dict[str, Tuple[date, date]]) -> dict:
    A: Dict[Tuple[str, str], Set[str]] = defaultdict(set)
    day = d0
    from datetime import timedelta
    while day <= d1:
        f = root / "exp_output" / "PRICE_ARCHIVE" / ("prices_%s.jsonl" % day.isoformat())
        try:
            fh = io_jsonl.open_jsonl(f)
        except OSError:
            day += timedelta(days=1)
            continue
        with fh:
            for line in fh:
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                sf = FAMILIES.get(str(r.get("series_ticker") or ""))
                if not sf:
                    continue
                g = af.game_key(r.get("event_ticker") or r.get("ticker"))
                gdt = af.game_date(g)
                if gdt and d0 <= gdt.date() <= d1:
                    A[(sf[0], sf[1])].add(g)
        day += timedelta(days=1)
    S = shadow_games(root)
    O, first_ts = router_games(root / "logs" / "arm_orders" / "orders.jsonl")
    first_day = datetime.strptime(first_ts[:10], "%Y-%m-%d").date() if first_ts else None
    rows, missing = {}, {}
    for k in sorted(A):
        c: Counter = Counter()
        lst = []
        for g in sorted(A[k], key=lambda x: (af.game_date(x) or datetime.max.replace(tzinfo=timezone.utc), x)):
            if g in O[k]:
                continue
            cause = classify(g, g in S[k], first_day, outages)
            c[cause] += 1
            lst.append((g, cause))
        rows[k] = {"archive": len(A[k]), "shadow": len(A[k] & S[k]), "router": len(A[k] & O[k]), "gap": sum(c.values()), "causes": dict(c)}
        assert rows[k]["gap"] == len(A[k] - O[k])
        missing[k] = lst
    return {"rows": rows, "missing": missing, "first_router_ts": first_ts, "skips": skip_counts_by_day(root / "logs")}


def render(res: dict, d0: date, d1: date, show_list: bool) -> str:
    out = ["# slate_gap_read: games in the archive with no arm-order event, %s .. %s" % (d0, d1),
           "first arm-order event in the log: %s" % res["first_router_ts"], ""]
    causes = sorted({c for r in res["rows"].values() for c in r["causes"]})
    out.append("| sport / family | archive | shadow row | router event | gap | " + " | ".join(causes) + " |")
    out.append("|" + "---|" * (5 + len(causes)))
    for (sp, fam), r in res["rows"].items():
        out.append("| %s %s | %d | %d | %d | %d | %s |" % (sp, fam, r["archive"], r["shadow"], r["router"], r["gap"],
                                                         " | ".join(str(r["causes"].get(c, 0)) for c in causes)))
    if not res["skips"]:
        out.append("\nrun logs: none found under logs/ (skip reasons per day not available on this machine).")
    else:
        tot: Counter = Counter()
        for c in res["skips"].values():
            tot.update(c)
        out.append("\nrunner skip reasons, all days, all cells: " + json.dumps(dict(tot.most_common(10))))
    if show_list:
        out.append("\n## games without an arm-order event")
        for k, lst in res["missing"].items():
            for g, c in lst:
                out.append("%s %s  %s  %s" % (k[0], k[1], g, c))
    return "\n".join(out)


def parse_outage(s: str) -> Tuple[str, Tuple[date, date]]:
    name, rng = s.split("=", 1)
    a, b = rng.split("..", 1)
    return name, (date.fromisoformat(a), date.fromisoformat(b))


def main(argv: Optional[Iterable[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--root", default=str(REPO), help="repo root or an evidence copy of it (data/, exp_output/, logs/)")
    ap.add_argument("--from", dest="d0", default="2026-11-06")
    ap.add_argument("--to", dest="d1", default=datetime.now(timezone.utc).date().isoformat())
    ap.add_argument("--outage", action="append", default=[], help="NAME=YYYY-MM-DD..YYYY-MM-DD (replaces the defaults when given)")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args(list(argv) if argv is not None else None)
    outages = dict(parse_outage(s) for s in a.outage) if a.outage else dict(DEFAULT_OUTAGES)
    d0, d1 = date.fromisoformat(a.d0), date.fromisoformat(a.d1)
    print(render(build(Path(a.root), d0, d1, outages), d0, d1, a.list))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
