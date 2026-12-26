"""Grade Muse's quarterback rows against who really started (nflverse games.csv). Never shown to Muse.

Usage: python grade.py games.csv part-a.jsonl [more.jsonl ...] [--second second-read.jsonl]
Exit 1 = do not use these rows. Checks: every id once, the claim judged right, no false claim confirmed, dates before kickoff, quotes short,
the page is Wikipedia unless the date came from a search result, and (with --second) how often a fresh second read gives the same date."""
import argparse
import json
import re
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build_rows import starts  # noqa: E402

KEYS = ("id", "verdict", "who_started", "first_date", "date_basis", "same_day", "reason", "quote", "cite_title", "cite_publisher", "cite_date",
        "page_url", "dates_conflict", "fetched_at_utc")
REASONS = {"injury", "illness", "benched", "returned", "rested", "suspended", "traded", "other", "not_stated"}


def norm(s):
    return re.sub(r"[^a-z]", "", re.sub(r"\b(jr|sr|ii|iii|iv)\b\.?", "", str(s).lower()))


def read(files):
    out = []
    for f in files:
        out += [json.loads(x) for x in Path(f).read_text().splitlines() if x.strip()]
    return out


def grade(games, files, second=None):
    want = pd.read_csv(HERE / "MUSE_QB_ROWS.csv").set_index("id")
    a = starts(games).set_index(["season", "week", "team"])
    rows, bad, n = read(files), [], dict(rows=0, dated=0, real=0, false=0, false_confirmed=0, real_called_wrong=0, wrong_name=0)
    ids = [r.get("id") for r in rows]
    bad += [f"{i}: twice" for i in {i for i in ids if ids.count(i) > 1}]
    for r in rows:
        i = r.get("id")
        if i not in want.index or set(KEYS) - set(r):
            bad.append(f"{i}: unknown id or missing keys {sorted(set(KEYS) - set(r))}")
            continue
        w = want.loc[i]
        truth = a.loc[(w.season, w.week, w.team)].qb
        real = norm(truth) == norm(w.qb_claimed)
        n["rows"] += 1
        n["real" if real else "false"] += 1
        if r["verdict"] not in ("CONFIRMED", "CLAIM_WRONG", "NOT_FOUND") or r["reason"] not in REASONS:
            bad.append(f"{i}: verdict or reason not on the list")
        if r["verdict"] == "CONFIRMED" and not real:
            n["false_confirmed"] += 1
            bad.append(f"{i}: confirmed a start that never happened")
        if r["verdict"] == "CLAIM_WRONG" and real:
            n["real_called_wrong"] += 1
            bad.append(f"{i}: denied a start that happened")
        if r["verdict"] == "CLAIM_WRONG" and r["who_started"] and norm(r["who_started"]) != norm(truth):
            n["wrong_name"] += 1
        d = r["first_date"]
        if d:
            n["dated"] += real
            if not re.fullmatch(r"\d{4}-\d\d-\d\d", d) or d > w.game_date:
                bad.append(f"{i}: first_date {d} is not on or before the game {w.game_date}")
            elif d < w.team_last_game_date:
                bad.append(f"{i}: first_date {d} is before the team's last game {w.team_last_game_date}: check by hand")
            if bool(r["same_day"]) != (d == w.game_date):
                bad.append(f"{i}: same_day does not match first_date")
            if r["verdict"] != "CONFIRMED" or not r["quote"]:
                bad.append(f"{i}: a date with no quote or no confirmed start")
        if len(str(r["quote"] or "").split()) > 25:
            bad.append(f"{i}: quote over 25 words")
        if r["page_url"] and r["date_basis"] != "search_result" and not str(r["page_url"]).startswith("https://en.wikipedia.org/"):
            bad.append(f"{i}: page is not Wikipedia")
    print(json.dumps(n))
    print(f"real starts with a date before kickoff: {n['dated']} of {n['real']}")
    if second:
        one, two = {r["id"]: r for r in rows}, {r["id"]: r for r in read([second])}
        both = [i for i in two if i in one]
        same = [i for i in both if (one[i]["verdict"], one[i]["first_date"]) == (two[i]["verdict"], two[i]["first_date"])]
        print(f"second read agrees on {len(same)} of {len(both)}; differs: {sorted(set(both) - set(same))}")
        if both and len(same) / len(both) < .9:
            bad.append("second read agrees on fewer than 9 in 10")
    for b in bad:
        print("BAD", b)
    return 1 if n["false_confirmed"] or n["rows"] == 0 or len(bad) > .05 * max(n["rows"], 1) else 0


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("games")
    p.add_argument("files", nargs="+")
    p.add_argument("--second")
    z = p.parse_args()
    sys.exit(grade(z.games, z.files, z.second))
