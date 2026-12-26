"""Grade Muse's quarterback rows against who really started (play-by-play, see build_rows.py). Never shown to Muse.

Usage: python grade.py games.csv true_starters.csv part-a.jsonl [more.jsonl ...] [--second second-read.jsonl]
Exit 1 = look before using. No code can catch an invented date: the window also opens the page for 10 dated rows a season (printed below)."""
import argparse
import json
import random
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
VERDICTS = ("CONFIRMED", "CLAIM_WRONG", "NOT_FOUND", "NOT_REACHED")
NICK = {"phillipwalker": "pjwalker", "mitchtrubisky": "mitchelltrubisky", "joshdobbs": "joshuadobbs"}
RESULT = re.compile(r"\b\d{1,2}\s*[-\u2013]\s*\d{1,2}\b|\b(beat|beats|lose|loss|win|rout)\b", re.I)


def norm(s):
    k = re.sub(r"\(.*?\)", "", str(s).lower())
    k = re.sub(r"[^a-z]", "", re.sub(r"\b(jr|sr|ii|iii|iv)\b\.?", "", k))
    return NICK.get(k, k)


def read(files):
    return [json.loads(x) for f in files for x in Path(f).read_text().splitlines() if x.strip()]


def grade(games, true, files, second=None):
    want = pd.read_csv(HERE / "MUSE_QB_ROWS.csv").set_index("id")
    a = starts(games, true).set_index(["season", "week", "team"])
    rows, bad, look = read(files), [], []
    n = dict(rows=0, real=0, real_dated=0, false=0, false_confirmed=0, false_caught=0, real_denied=0, wrong_name=0, not_reached=0)
    ids = [r.get("id") for r in rows]
    bad += [f"{i}: twice" for i in {i for i in ids if ids.count(i) > 1}]
    got = want.loc[[i for i in set(ids) if i in want.index]]
    parts = {(p, s if p != "A" else 0) for p, s in zip(got.part, got.season)}
    bad += [f"{i}: missing" for i, w in want.iterrows() if (w.part, w.season if w.part != "A" else 0) in parts and i not in ids]
    for r in rows:
        i = r.get("id")
        if i not in want.index or set(KEYS) - set(r):
            bad.append(f"{i}: unknown id or missing keys {sorted(set(KEYS) - set(r))}")
            continue
        w, v = want.loc[i], r["verdict"]
        truth = a.loc[(w.season, w.week, w.team)].qb
        real = norm(truth) == norm(w.qb_claimed)
        n["rows"] += 1
        n["real" if real else "false"] += 1
        n["not_reached"] += v == "NOT_REACHED"
        if v not in VERDICTS or r["reason"] not in REASONS:
            bad.append(f"{i}: verdict or reason not on the list")
        if v == "CONFIRMED" and not real:
            n["false_confirmed"] += 1
            bad.append(f"{i}: confirmed a start that never happened")
        if v == "CONFIRMED" and norm(r["who_started"]) != norm(w.qb_claimed):
            bad.append(f"{i}: confirmed but names another man")
        if v == "CLAIM_WRONG":
            n["real_denied" if real else "false_caught"] += 1
            if real:
                bad.append(f"{i}: denied a start that happened")
            if r["who_started"] and norm(r["who_started"]) != norm(truth):
                n["wrong_name"] += 1
                bad.append(f"{i}: names {r['who_started']}, not the man who started")
        if v in ("CONFIRMED", "CLAIM_WRONG") and not r["quote"]:
            bad.append(f"{i}: {v} with no quote")
        d = str(r["first_date"]) if r["first_date"] else None
        if d:
            n["real_dated"] += real
            look.append(i)
            if v != "CONFIRMED" or not r["page_url"] or r["date_basis"] not in ("body_text", "citation_date", "search_result"):
                bad.append(f"{i}: a date needs a confirmed start, a page and a basis")
            if not re.fullmatch(r"\d{4}-\d\d-\d\d", d) or not w.team_last_game_date <= d <= w.game_date:
                bad.append(f"{i}: {d} is not between the last game {w.team_last_game_date} and this one {w.game_date}")
            if bool(r["same_day"]) != (d == w.game_date):
                bad.append(f"{i}: same_day does not match")
            if r["date_basis"] == "citation_date" and r["cite_date"] != d and not r["dates_conflict"]:
                bad.append(f"{i}: the date is not the footnote's date")
            if RESULT.search(str(r["quote"])):
                bad.append(f"{i}: the quote reads like a result")
        if len(str(r["quote"] or "").split()) > 25:
            bad.append(f"{i}: quote over 25 words")
        if r["page_url"] and r["date_basis"] != "search_result" and not re.match(r"https://en\.(m\.)?wikipedia\.org/", str(r["page_url"])):
            bad.append(f"{i}: page is not Wikipedia")
    print(json.dumps({k: int(x) for k, x in n.items()}))
    low = 1.0
    if second:
        one, two = {r["id"]: r for r in rows}, {r["id"]: r for r in read([second])}
        both = [i for i in two if i in one and (one[i]["first_date"] or two[i]["first_date"])]
        same = [i for i in both if (one[i]["verdict"], one[i]["first_date"]) == (two[i]["verdict"], two[i]["first_date"])]
        low = len(same) / max(len(both), 1)
        print(f"second read agrees on {len(same)} of {len(both)} dated rows; differs: {sorted(set(both) - set(same))}")
    for b in bad:
        print("BAD", b)
    random.Random(len(look)).shuffle(look)
    print("open by hand:", sorted(look[:10]))
    return 1 if bad or not rows or low < .9 else 0


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("games")
    p.add_argument("true")
    p.add_argument("files", nargs="+")
    p.add_argument("--second")
    z = p.parse_args()
    sys.exit(grade(z.games, z.true, z.files, z.second))
