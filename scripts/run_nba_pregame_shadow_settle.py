"""EXP-038 / W58.2: NBA pregame shadow SETTLEMENT JOIN. Outcome join only -- computes NO Brier, log-loss or
E_net statistic. First row per (market_ticker, band) of exp_output/PREGAME_SHADOW/NBA_*_T[123].jsonl is joined
to the ESPN final score and appended (idempotently) to settled/<same name>. No order, no position, no sizing.

  PYTHONPATH=src:. python3 scripts/run_nba_pregame_shadow_settle.py
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from prediction_market_bot.c1_signal_ingestion import nba_ingest as N  # noqa: E402
from prediction_market_bot.c1_signal_ingestion.nba_pregame_features import et_date, _dt  # noqa: E402
from prediction_market_bot.pregame_shadow.nba_forecaster import parse_market_ticker  # noqa: E402
from prediction_market_bot.pregame_shadow.kalshi_results import ResultCache, classify  # noqa: E402
from prediction_market_bot.pregame_shadow.nba_settlement import join_row_kalshi, typed_join  # noqa: E402
from prediction_market_bot.pregame_shadow.settle_result import FINAL, LOOKUP_FAILED  # noqa: E402

SEASONS = (2026, 2027)


def finals_index(raw: Path) -> dict:
    out = {}
    for s in SEASONS:
        for g in N.completed_regular(N.load_season(s, raw)):
            key = (et_date(_dt(g["start_time_utc"])).isoformat(), frozenset((g["home"], g["away"])))
            out[key] = (g["home"], g["away"], float(g["home_score"]), float(g["away_score"]))
    return out


def _have_keys(out_path: Path) -> set:
    """(market_ticker, band) already in the settled file. Streamed: the file only grows (W137.4)."""
    have: set = set()
    if out_path.exists():
        with out_path.open() as fh:
            for x in fh:
                if x.strip():
                    j = json.loads(x)
                    have.add((j["market_ticker"], j["band"]))
    return have


def _first_rows(path: Path, have: set) -> list:
    """The rows `first_row_per_market` would return for the not-yet-settled markets, in the same order, without holding the
    file. One streaming pass; per (market_ticker, band) only the earliest ts_utc survives (a tie keeps the earlier line, as
    the stable sort did) and only as its raw line, parsed again once the winners are known (W137.4: peak = one line + winners)."""
    best: dict = {}                              # key -> (ts_utc, line number, raw line)
    with path.open() as fh:
        for n, line in enumerate(fh):
            if not line.strip():
                continue
            r = json.loads(line)
            k = (r["market_ticker"], r["band"])
            if k in have:
                continue
            cur = best.get(k)
            if cur is None or r["ts_utc"] < cur[0]:
                best[k] = (r["ts_utc"], n, line)
    return [json.loads(v[2]) for v in sorted(best.values(), key=lambda v: (v[0], v[1]))]


def fallback_enabled(environ=None) -> bool:
    """W146.5: PM_NBA_SETTLE_KALSHI_FALLBACK=on (pre-committed OFF; the window turns it on in deploy/demo_fill.env)."""
    return (os.environ if environ is None else environ).get("PM_NBA_SETTLE_KALSHI_FALLBACK", "").lower() in ("on", "1", "true")


def settle(ledger_dir: Path, finals: dict, clim: dict, alarms: "list | None" = None, now=None,
           kalshi: "ResultCache | None" = None, fallback: bool = False, dry_run: bool = False,
           stats: "dict | None" = None) -> dict:
    """Finals first. A row whose game has no final past its settle window (LOOKUP_FAILED) settles from Kalshi's market
    ``result`` only when ``fallback`` and ``kalshi`` are given; ``dry_run`` counts what would be appended and writes nothing.
    ``stats`` collects fallback counts: kalshi_settled, kalshi_unresolved, kalshi_void_or_other, kalshi_capped."""
    out_dir = ledger_dir / "settled"
    counts: dict[str, int] = {}
    st = stats if stats is not None else {}
    for k in ("kalshi_settled", "kalshi_unresolved", "kalshi_void_or_other", "kalshi_capped"):
        st.setdefault(k, 0)
    for path in sorted(ledger_dir.glob("NBA_*_T[123].jsonl")):
        out_path = out_dir / path.name
        have = _have_keys(out_path)
        new = []
        for r in _first_rows(path, have):
            p = parse_market_ticker(r["market_ticker"])
            if p is None:                      # GG-751: unparseable is an alarm, not a silent skip
                if alarms is not None:
                    alarms.append({"cell": path.stem, "market_ticker": r["market_ticker"], "reason": "unparseable_ticker"})
                continue
            fin = finals.get((p["game_date"], frozenset((p["home"], p["away"]))))
            res = typed_join(r, p["game_date"], fin, clim, now)
            if res.status == FINAL:
                new.append({**res.outcome, "settle_source": "finals"})
            elif res.status == LOOKUP_FAILED:
                j = None
                if fallback and kalshi is not None:
                    m = kalshi.get(r["market_ticker"])
                    y = classify(m)
                    if y is not None:
                        j = join_row_kalshi(r, y, clim)
                    if j is None:
                        if m.get("_capped"):
                            st["kalshi_capped"] += 1
                        elif m.get("result"):
                            st["kalshi_void_or_other"] += 1
                        else:
                            st["kalshi_unresolved"] += 1
                if j is not None:
                    st["kalshi_settled"] += 1
                    new.append(j)
                elif alarms is not None:
                    alarms.append({"cell": path.stem, "market_ticker": r["market_ticker"], "reason": res.reason})
        if new and not dry_run:
            out_dir.mkdir(parents=True, exist_ok=True)
            with out_path.open("a") as fh:
                for j in new:
                    fh.write(json.dumps(j) + "\n")
        counts[path.stem] = len(new)
    return counts


def alarm_lines(alarms: list, full: bool = False, examples: int = 3) -> list:
    """W143.5 / GG-2049: the cron appended one ALARM line per unsettled row, every day, forever (825k lines, 123 MB, ~5 MB/day, 99.99% of
    logs/nba_pregame_shadow_settle.log), the same standing failures re-printed daily. Default is one line per (cell, reason) with the
    count and the first few tickers; ``--list-alarms`` prints every failing market. Nothing is dropped from the exit code (3 when any)."""
    if full:
        return ["ALARM LOOKUP_FAILED: " + json.dumps(al) for al in alarms]
    groups: dict = {}
    for al in alarms:
        groups.setdefault((al["cell"], al["reason"]), []).append(al["market_ticker"])
    return ["ALARM LOOKUP_FAILED: " + json.dumps({"cell": c, "reason": why, "n": len(t), "examples": t[:examples]})
            for (c, why), t in sorted(groups.items())]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default=str(ROOT / "data" / "raw" / "nba"))
    ap.add_argument("--ledger-dir", default=str(ROOT / "exp_output" / "PREGAME_SHADOW"))
    ap.add_argument("--model", default=str(ROOT / "models" / "nba_pregame_v1.json"))
    ap.add_argument("--list-alarms", action="store_true", help="print every failing market (default: one summary line per cell and reason)")
    ap.add_argument("--dry-run", action="store_true",
                    help="W146.5: count what the Kalshi fallback WOULD settle (switch ignored), append nothing")
    ap.add_argument("--max-calls", type=int, default=1500, help="W146.5: per-run cap on live Kalshi calls (cache hits are free)")
    a = ap.parse_args(argv)
    from prediction_market_bot.decision_trees.logging_switches import load_logging_switches
    load_logging_switches()                      # W146.5: PM_NBA_SETTLE_KALSHI_FALLBACK from deploy/demo_fill.env (this cron does not source it)
    clim = json.loads(Path(a.model).read_text())["climatology"]  # ledger-read-ok: model json, a few KB
    alarms: list = []
    use_fb = a.dry_run or fallback_enabled()
    kalshi = ResultCache(max_calls=a.max_calls) if use_fb else None
    stats: dict = {}
    print("settled_new:", settle(Path(a.ledger_dir), finals_index(Path(a.raw)), clim, alarms, kalshi=kalshi,
                                 fallback=use_fb, dry_run=a.dry_run, stats=stats))
    if use_fb:
        print("kalshi_fallback:", json.dumps({"mode": "dry_run" if a.dry_run else "on", **stats,
                                              "live_calls": kalshi.calls, "cache_hits": kalshi.hits}))
    for line in alarm_lines(alarms, a.list_alarms):
        print(line, file=sys.stderr)
    return 3 if alarms else 0


if __name__ == "__main__":
    sys.exit(main())
