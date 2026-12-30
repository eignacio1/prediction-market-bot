"""W183.4: every morning, settle the board ledger, check Kalshi's results against final scores, split each miss and write the lessons.

    PYTHONPATH=src python3 scripts/results_back.py                      # the job (server)
    PYTHONPATH=src python3 scripts/results_back.py --from-result FILE   # its printed lessons -> the committed files

The job writes ``exp_output/LESSONS/{game,information}.jsonl`` (rebuilt from the whole settled ledger, so a rerun is the same) and one line in
``runs.jsonl``; and
``night.jsonl`` (W185.5: what each arm made on each night, read only behind PM_FRESH_WORTH). A reader takes ``load_lessons(<that dir>)`` as well as the committed files. Exit 1 and an ALARM line when it wrote no lesson.
A sport whose settlements differ from the final scores on more than 2% of the checked contracts gets no lesson. No order, no size."""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts"), str(ROOT / "12_EXPLORATORY" / "results_back_183"), str(ROOT / "12_EXPLORATORY" / "exec_backfill")]

import attribution as A  # noqa: E402
from prediction_market_bot.decision_trees import one_machine as OM  # noqa: E402
from prediction_market_bot.decision_trees.arm_costs import fresh as FRESH  # noqa: E402
from prediction_market_bot.memory_guard import peak_rss_mb  # noqa: E402

OUT = ROOT / "exp_output" / "LESSONS"
COMMITTED = ROOT / "src" / "prediction_market_bot" / "decision_trees" / "lessons"
FILES = ("game", "information")
NHL_TO_KALSHI = {"TBL": "TB", "LAK": "LA", "NJD": "NJ", "SJS": "SJ"}
MAX_DIFFER = 0.02
ET_OFFSET = timedelta(hours=-5)      # the NHL and NBA season this covers is all EST


def nba_finals(path: Path) -> dict:
    import engine_vs_kalshi_nightly as EVK
    if not path.exists():
        return {}
    return {f"nba:{EVK.suffix(day, away, home)}": v for (day, away, home), v in EVK.finals(path).items()}


def nhl_finals(root: Path, since: str = "2026-12-01") -> dict:
    from prediction_market_bot.c1_signal_ingestion import nhl_ingest as N
    import engine_vs_kalshi_nightly as EVK
    out = {}
    for g in N.load_games(root) if (root / "boxscore").exists() else []:
        if g["game_date"] >= since:
            away, home = (NHL_TO_KALSHI.get(g[k], g[k]) for k in ("away", "home"))
            out[f"nhl:{EVK.suffix(g['game_date'], away, home)}"] = (g["home_score"] - g["away_score"], g["home_score"] + g["away_score"])
    return out


def slate_day(tip: datetime) -> str:
    return (tip + ET_OFFSET).strftime("%Y-%m-%d")


def analyse(rows, finals: dict, sealed=lambda r: False) -> dict:
    """Pure past its inputs: truth check, split, lessons, the last slate by link and what the earlier nights' lessons would have moved on it."""
    judged, counts = A.select(rows, sealed)
    truth = A.truth_check({r["ticker"]: float(r["outcome"]) for r in judged}, finals)
    bad = sorted(s for s, c in truth.items() if c["differ"] > MAX_DIFFER * c["checked"])
    records = [A.split(r, finals.get(r.get("game_key") or "")) for r in judged if r.get("sport") not in bad]
    lessons = A.all_lessons(records)
    days = sorted({slate_day(r["tip"]) for r in records if r["tip"]})
    week = []
    if days:
        start = (datetime.strptime(days[-1], "%Y-%m-%d") - timedelta(days=6)).strftime("%Y-%m-%d")
        week = [r for r in records if r["tip"] and slate_day(r["tip"]) >= start]
    moves, example = {}, None
    if len(days) >= 2:
        before = A.all_lessons([r for r in records if r["tip"] and slate_day(r["tip"]) < days[-1]])["game"]
        for r in (x for x in records if x["tip"] and slate_day(x["tip"]) == days[-1]):
            got = A.correct(r["p"], before, r["sport"], r["market"], r["band"], r["version"])
            if got is None:
                continue
            moves[f"{r['sport']} {r['market']} {r['band']}"] = (round(got["move"], 4), round(got["se"], 4), got["games"], "/".join(got["from"]))
            if example is None or abs(got["move"]) > abs(example["after"] - example["before"]):
                example = {"ticker": r["ticker"], "before": round(r["p"], 4), "after": round(got["p"], 4), "mid": r["mid"], "result": r["y"]}
    return {"counts": counts, "truth": truth, "sports_refused": bad, "links_all": A.by_link(records), "links_last_week": A.by_link(week),
            "last_day": days[-1] if days else None, "moves": moves, "example": example, "lessons": lessons}


def compact(lessons: dict) -> list:
    """Printable lines that ``--from-result`` rebuilds the files from (the result file is capped, so version names are sent once)."""
    names = sorted({r["name"] for rows in lessons.values() for r in rows})
    out = [f"LN {i} {n}" for i, n in enumerate(names)]
    ix = {n: i for i, n in enumerate(names)}
    for f, rows in sorted(lessons.items()):
        out += ["LR " + json.dumps([f, ix[r["name"]], r["sport"], r["market"], r["band"], r["value"], r["se"], r["games"], r["through"]],
                                   separators=(",", ":")) for r in rows]
    return out


def from_result(text: str) -> dict:
    names, out = {}, {f: [] for f in FILES}
    for line in text.splitlines():
        if line.startswith("LN "):
            _, i, n = line.split(" ", 2)
            names[int(i)] = n.strip()
        elif line.startswith("LR "):
            f, i, sport, market, band, value, se, games, through = json.loads(line[3:])
            out[f].append({"layer": f, "name": names[i], "sport": sport, "market": market, "band": band, "value": value, "se": se,
                           "games": games, "through": through, "source": A.SOURCE})
    return out


def write(lessons: dict, root: Path) -> int:
    root.mkdir(parents=True, exist_ok=True)
    n = 0
    for f in FILES:
        rows = lessons.get(f) or []
        if rows:  # an empty answer never wipes what stands
            tmp = root / f"{f}.jsonl.tmp"
            tmp.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows), encoding="utf-8")
            tmp.replace(root / f"{f}.jsonl")
            n += len(rows)
    return n


def night_rows(rows, refused=(), sealed=lambda r: False) -> list:
    """W185.5: one row per cell, price range, arm and night, for ``fresh.today``. A refused sport gets none."""
    cells = {k: v for s in ("nba", "nfl", "nhl") for k, v in ((OM.load_choices(s) or {}).get("cells") or {}).items()}
    got = FRESH.evidence(rows, {"cells": cells}, sealed, A.tip_of, slate_day)
    return [r for r in got if r["sport"].lower() not in refused]


def write_nights(rows: list, root: Path) -> int:
    if rows:  # an empty answer never wipes what stands
        root.mkdir(parents=True, exist_ok=True)
        tmp = root / "night.jsonl.tmp"
        tmp.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows), encoding="utf-8")
        tmp.replace(root / "night.jsonl")
    return len(rows)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--from-result", default="")
    ap.add_argument("--no-settle", action="store_true")
    ap.add_argument("--max-calls", type=int, default=3000)
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--box", default=str(ROOT / "data" / "raw" / "nba_props" / "box.json"))
    ap.add_argument("--nhl", default=str(ROOT / "data" / "raw" / "nhl"))
    a = ap.parse_args(argv)
    if a.from_result:
        n = write(from_result(Path(a.from_result).read_text(encoding="utf-8")), COMMITTED)  # ledger-read-ok: one box task result file, summary lines only
        print(f"wrote {n} lessons to {COMMITTED}")
        return 0 if n else 1

    import board_ledger_settle as S
    ledger = ROOT / S.C.LEDGER
    settled = {"skipped": True} if a.no_settle else S.run(ledger, S.ValueCache(max_calls=a.max_calls))
    res = analyse(S.rows_of(S.settled_path(ledger)), {**nba_finals(Path(a.box)), **nhl_finals(Path(a.nhl))}, S.is_sealed)
    total = S.counts(ledger)["total"] if ledger.exists() else {}      # the shape counts() returns; summing it crashed the first box run
    n = write(res["lessons"], Path(a.out))
    nights = write_nights(night_rows(S.rows_of(S.settled_path(ledger)), res["sports_refused"], S.is_sealed), Path(a.out))
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    head = {"ts": now, "settle": settled, "ledger": total, "lessons": n, "night_rows": nights, "judged": res["counts"], "peak_mb": peak_rss_mb()}
    Path(a.out).mkdir(parents=True, exist_ok=True)
    with (Path(a.out) / "runs.jsonl").open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(head, sort_keys=True) + "\n")
    print("RUN " + json.dumps(head, sort_keys=True))
    print("TRUTH (Kalshi vs final score, differ of checked; NFL has no score file and is not checked) " + json.dumps(res["truth"], sort_keys=True))
    if res["sports_refused"]:
        print(f"ALARM: no lesson for {res['sports_refused']}: settlements differ from final scores")
    for k in ("links_all", "links_last_week", "example"):
        print(k.upper() + " " + json.dumps(res[k], sort_keys=True))
    print(f"MOVES on {res['last_day']} from earlier nights' lessons: cell -> (move, se, games, lesson scope)")
    for k, v in sorted(res["moves"].items()):
        print(f"MOVE {k} {v}")
    print("\n".join(compact(res["lessons"])))
    if not n:
        print("ALARM: wrote no lesson")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
