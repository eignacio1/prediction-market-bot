"""W181.3: birth date, position and draft pick of every skater in the event store, from the public NHL API, 0.5 s apart. Only those fields are kept
(career totals on the same page would leak the future). Resumes where it stopped.

    python3 pull_bio.py STORE_DIR OUT.csv
"""
import csv
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import pandas as pd

URL = "https://api-web.nhle.com/v1/player/{}/landing"
FIELDS = ["player_id", "birth_date", "position", "draft_year", "draft_overall"]


def main(store: str, out: str) -> None:
    ids = set()
    for f in sorted(Path(store).glob("box_players_*.parquet")):
        b = pd.read_parquet(f, columns=["player_id", "group"])
        ids |= set(b[b["group"] != "goalies"].player_id.astype(int))
    out_p, done = Path(out), set()
    if out_p.exists():
        done = {int(r["player_id"]) for r in csv.DictReader(out_p.open())}
    todo, failed = sorted(ids - done), []
    with out_p.open("a", newline="") as fh:
        w = csv.DictWriter(fh, FIELDS)
        if not done:
            w.writeheader()
        for i, pid in enumerate(todo):
            try:
                req = urllib.request.Request(URL.format(pid), headers={"User-Agent": "research-client"})
                d = json.load(urllib.request.urlopen(req, timeout=20))
                dr = d.get("draftDetails") or {}
                w.writerow(dict(player_id=pid, birth_date=d.get("birthDate"), position=d.get("position"),
                                draft_year=dr.get("year"), draft_overall=dr.get("overallPick")))
                fh.flush()
            except (urllib.error.URLError, TimeoutError, ValueError) as e:
                failed.append((pid, str(e)))
                if len(failed) > 20 and len(failed) > i / 2:
                    break
            time.sleep(0.5)
    print(len(ids), "skaters;", len(todo) - len(failed), "fetched;", len(failed), "failed", failed[:3])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
