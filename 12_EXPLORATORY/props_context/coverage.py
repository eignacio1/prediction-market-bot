"""W175.5 coverage: share of rows with each leaf known, the unknown reasons, the ten most common name misses, and the Muse
availability leaf on the current Muse slates. Writes coverage.md and leaves.csv beside this file. No score is read for the slates."""
import datetime as dt
import json
import re
from collections import Counter
from zoneinfo import ZoneInfo

import pandas as pd

import data as D
from _fence import safe_out

PC = D.PC


def table(rows):
    out = ["| sport | season | rows | " + " | ".join(PC.LEAVES) + " |", "|---|---|---|" + "---|" * len(PC.LEAVES)]
    for (sport, season), p in rows.groupby(["sport", "season"]):
        out.append(f"| {sport} | {season} | {len(p)} | " + " | ".join(f"{(p[k] != 'unknown').mean():.0%}" for k in PC.LEAVES) + " |")
    return out


def nfl_slates():
    """One probe per team per game listed in the inactives files, decided five minutes before kickoff."""
    data = D.sport_data("nfl", backfill=False)
    ab = {"ARI": "Arizona Cardinals"}
    games = {}
    for f in sorted((D.LIVE / "nfl").glob("inactives-*.jsonl")):
        for line in f.read_text().splitlines():
            r = json.loads(line) if line.strip() else {}
            m = re.match(r"(\w+)@(\w+) (\d{4}-\d\d-\d\d) (\d\d:\d\d) (ET|PT)", str(r.get("game_id", "")))
            if m:
                zone = ZoneInfo("America/New_York" if m[5] == "ET" else "America/Los_Angeles")
                games[(m[1], m[2], m[3])] = dt.datetime.fromisoformat(f"{m[3]}T{m[4]}").replace(tzinfo=zone)
    got = []
    for (away, home, _), ko in sorted(games.items()):
        for team, opp in ((away, home), (home, away)):
            c = PC.props_context("probe", team, opp, ko, ko - dt.timedelta(minutes=5), data)
            got.append((ko.date().isoformat(), team, c["mate_out"], c["why"].get("mate_out")))
    return got


def nba_slates():
    """One probe per team per game in the lineup files, decided five minutes before tipoff."""
    data = PC.SportData("nba", muse_dir=D.LIVE / "nba")
    games = {}
    for _, r in PC._lineup_rows(str(data.muse_dir)):
        tip = PC._stamp(r.get("tipoff_utc"))
        if tip:
            games[(r["away_team"], r["home_team"], tip.date())] = tip
    got = []
    for (away, home, _), tip in sorted(games.items(), key=lambda x: x[1]):
        for team, opp in ((away, home), (home, away)):
            c = PC.props_context("probe", team, opp, tip, tip - dt.timedelta(minutes=5), data)
            got.append((tip.date().isoformat(), team, c["mate_out"], c["why"].get("mate_out")))
    return got


def main():
    rows = D.row_leaves()
    rows.to_csv(safe_out("props_context/leaves.csv"), index=False)
    out = ["# W175.5 coverage", "", "## Leaves known on rows.csv (decision = quote time)", ""] + table(rows)
    out += ["", "## Unknown reasons", "", "| sport | leaf | reason | rows |", "|---|---|---|---|"]
    n = Counter((r.sport, k, v) for r in rows.itertuples() for k, v in r.why.items())
    out += [f"| {s} | {k} | {v} | {c} |" for (s, k, v), c in sorted(n.items())]
    miss = Counter((r.sport, r.player, r.team, r.why["role"]) for r in rows.itertuples()
                   if r.why.get("role", "").startswith(("name_", "game_")))
    out += ["", f"## Name misses: {sum(miss.values())} rows, {len(miss)} players. Ten most common", "",
            "| sport | player | team | reason | rows |", "|---|---|---|---|---|"]
    out += [f"| {s} | {p} | {t} | {w} | {c} |" for (s, p, t, w), c in miss.most_common(10)]
    out += ["", "## Muse availability on the current slates (team-games; mate_out known)", "",
            "| sport | team-games | known | key_out | unknown reasons |", "|---|---|---|---|---|"]
    for sport, got in (("NFL", nfl_slates()), ("NBA", nba_slates())):
        known = [g for g in got if g[2] != "unknown"]
        why = Counter(g[3] for g in got if g[3])
        out.append(f"| {sport} | {len(got)} | {len(known)} ({len(known) / max(1, len(got)):.0%}) | "
                   f"{sum(g[2] == 'key_out' for g in known)} | {dict(why)} |")
    out.append("| NHL | - | 0 | 0 | no Muse skater availability file exists |")
    safe_out("props_context/coverage.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
