#!/usr/bin/env python3
"""W170.2 add-on (c), box key `proof_scoreboard_read`: the PROOF pillar's P1-P3 as one table. READ-ONLY, stdout only.

One row per live, frozen or CONFIRM hypothesis in HYPOTHESIS_DOCTRINE.md Part II. The row list and status are read from the doctrine on every run.
Population start, n needed, next look and modal outcome come from FACTS below (copied from the pre-registrations, 2026-12-22) or, for the II.9 edge
map, from that table's own columns; "—" means this file does not carry it, so read the pre-registration.
n so far is counted only where a counter exists, and never reads a price or an outcome value: the desk scorer's paired games, or games with a
settled shadow row since the population start (an UPPER bound: not every game reaches the leaf or takes a position). Python 3.9-safe.
"""
from __future__ import annotations

import argparse
import hashlib
import re
import sys
from datetime import date, datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
DOCTRINE = REPO / "02_ARCHITECTURE_DESIGN" / "HYPOTHESIS_DOCTRINE.md"
LIVE = ("COLLECTING", "PRE-REGISTERED", "FROZEN", "CONFIRM", "LOOKING", "ACCRUING", "CODE-READY", "BUILT-OFF")
NA = "—"
NOMODAL = "none written in the pre-registration"

# id -> (population start, n needed, next look, pre-registered modal outcome)
FACTS = {
    "H-ROUTER-2": (NA, "e-process, no fixed n", "weekly", "NO_BET on essentially every forward row through NFL 2026-27"),
    "H-POOLED-1": ("2026-12-14", "587 games with a position", "first Tue on/after each of 5 look sizes", "no boundary crossed at any look (~6 in 10)"),
    "EXP-W117.1": ("2026-11-18", "100 resolved orders and 20 games, per arm and option", "at judged n (est. 2027-02-14)", NOMODAL),
    "EXP-W119.3": ("2026-11-18", "100 resolved orders and 20 games, per option", "at judged n (est. 2027-02-14)", NOMODAL),
    "H-EXEC-4": (NA, "see amendment", "after Look 3 (12-17: CONTINUE)", NA),
    "H-EXEC-5": ("not started (challenger OFF)", "2,108 orders/arm (fill rate); 15,462 fills/arm (net)", NA, NA),
    "H-DEPTH-NBA-S1..S5": ("2026-11-10", "238 games (best leaf, S2)", "est. 2027-05-22", NA),
    "H-DEPTH-NBA-S6": ("2026-12-04", "see PREREG (held-out bar)", "2027-01-15", "no leaf reaches the held-out bar in 2026-27"),
    "H-DEPTH-NBA-S7": ("not started (splits flag OFF)", "see PREREG", "2027-01-15 (leaf counts only)", "no leaf but possibly none_top_out reaches the bar in 2026-27"),
    "EXP-NBAMATCHUP-001": ("not started (flag OFF)", "238 games per leaf", "2027-03-01 (descriptive)", NA),
    "H-DEPTH-NHL-1": (NA, "~370 games", NA, NA),
    "H-INPLAY-NHL-1": ("12-04 (NHL in-play runner live)", "40 games and 300 priceable rows per cell", "at judged n", "model does not beat the market"),
    "EXP-NHLINPLAY-003": ("not started (built OFF)", "40 games and 300 FLOW rows", "at judged n", "FLOW indistinguishable from ARITH; neither beats mid net of cost"),
    "H-INPLAY-NFL-1": (NA, "40 games and 300 rows per cell", "2026-12-15 (est.)", "model does not beat the mid net of cost"),
    "EXP-NHLINPLAY-002": ("2026-12-05", "40 games and 300 priceable rows per cell", "at judged n", "does not beat the mid net of cost"),
    "EXP-NFLINPLAY-003": ("not started (switch OFF)", "40 games and 300 priceable rows per cell", "at judged n", "does not beat the mid net of cost"),
    "H-INPLAY-NFL-2": ("not started (code ready)", "40 games and 300 rows per cell", "at judged n", "does not beat the mid"),
    "EXP-NFLCOMBO-001": ("not started (writer not installed)", "250 rows per leaf from 40 games", "2027-11-16 at earliest", "coverage only, P~0.95"),
    "EXP-NFLCOMBO-002": ("not started (writer not installed)", "250 rows per leaf from 40 games", "2027-11-16 at earliest", "coverage only, P~0.95"),
    "EXP-NFLCOMBO-003": ("not started (writer not installed)", "250 rows per leaf from 40 games", "2027-11-16 at earliest", "coverage only, P~0.95"),
    "EXP-NBACOMBO-002": ("2026-12-04", "250 rows per leaf from 40 games", "at judged n", "coverage only, P~0.9"),
    "EXP-NBAMULTI-001": ("not started (flag OFF)", "250 rows per leaf from 40 slate-days", "at judged n", "coverage only, P~0.9"),
    "EXP-NBAPROPS-001": ("2026-11-20", NA, NA, NA),
    "H-PROPS-SHAPE-1": ("not started (built OFF 12-21)", "184 games", "at judged n", "fill rate well under half; E2 interval spans zero"),
    "H-DEPTH-PAM-4": ("2026-27 games after freeze", "see PREREG (n*)", "at n*", "SUPPORTED, small (gamma 0.4-0.7)"),
    "H-DEPTH-PAM-5": ("2026-11-28", "1,100 games", "end of 2026-27", "see PREREG section 6"),
    "H-DEPTH-PAM-6": ("2026-27 games after freeze", "219 QB-games per leaf (2,626 total)", "end of 2027 (descriptive)", NA),
    "H-DEPTH-PAM-7": ("2026-12-01", "1,717 side / 1,073 total games; 716 player-games per leaf", "not in 2026-27", "not yet judged through 2026-27"),
    "H-DEPTH-PAM-8": ("2026-11-30", "1,073 games per leaf", "not in 2026-27", "no leaf-arm earned"),
    "H-DEPTH-NFL-COV-1": ("2026-12-04", "1,073 totals / 1,717 sides per leaf", "not in 2026-27", "not yet judged through 2026-27"),
    "H-DEPTH-PAM-WR-1": ("2026-12-05", "1,073 team-games per leaf", "not in 2026-27", "not yet judged through 2026-27"),
    "H-DEPTH-ARCH-1": ("2026-12-01", "1,717 side / 1,073 total games; 716 player-games per leaf", "not in 2026-27", "not yet judged through 2026-27"),
    "H-DEPTH-NFL-1": (NA, NA, NA, NA),
    "EXP-NFLD1-001": ("not started (flag OFF)", "595 games per leaf", "end of 2027 regular season (descriptive)", NA),
    "EXP-POTEVID-001": ("not started (flag OFF)", "30 games, 5 winners per node", "at judged n", "0 families earn in 2026-27"),
    "EXP-036 / 037 / 038": ("2026-10-02", "per cell, see each PREREG", "at judged n", "SHADOW (interval spans zero) at first look"),
    "EXP-039 / 040": (NA, "040: 300 player-games", "at judged n", "040: net edge vs market negative to zero"),
    "EXP-041": ("2026-10-22", "500 games", "at judged n", "NOT DISTINGUISHABLE ~85%"),
    "EXP-042 / 043": ("2026-10-28", "per cell, see PROOF_CALENDAR.md", "at judged n", "042: regress to zero; 043: undecided"),
    "EXP-044 / 044b / 044c": ("2026-10-28", "300 / 1,200 games", "2027-01-31 descriptive; 2027-04-20 verdict", "UNDECIDED, then FAIL or UNDECIDED"),
    "EXP-045": (NA, "165 games", "2027-01-12", "NOT DISTINGUISHABLE ~85%"),
    "EXP-047": ("2026-11-10", "per family, see PREREG", "at judged n", "engine WORSE than market (~0.8 per family)"),
    "MLB-2027": ("2027 season", "10 held-out games per leaf", "weekly in season", NA),
    "EXP-MLBENGINE-SPLIT-2027": ("2027-03-01", "see PREREG", "2027-04-13 to 05-25; moneyline 06-15", "NOT DISTINGUISHABLE"),
    "EXP-038 (+W111.1 addendum)": ("2026-10-06", "150 games per cell, then 400", "at 150; second at 400 or 2027-01-31", "SHADOW (interval spans zero)"),
    "EXP-040": ("2026-10-12", "300 player-games", "at judged n", "net edge vs market negative to zero"),
    "EXP-043": ("2026-10-28", "H-B 7,535 games; H-A 284 and 61", "2027-01-31 (descriptive)", "H-B undecided; H-A FAIL or undecided"),
    "EXP-044b": ("2026-10-28", "300 full / 1,200 PASS games", "2027-01-31; verdict 2027-04-20", "undecided or FAIL vs market"),
    "EXP-044c": ("2026-10-30", "300 full / 1,200 PASS games", "2027-01-31; verdict 2027-04-20", "undecided or FAIL vs market"),
    "THIN-MARKET": ("2026-10-20", "400 strikes across 60 games", "at judged n", "no fill-adjusted edge (P~0.7)"),
    "BLEND-TEST": ("2026-11-06", "4 O'Brien-Fleming looks", "NBA window 2026-12-29 to 2027-02-15", "INCONCLUSIVE ~55%, NO MOVE ~30%, MOVE ~15%"),
    "EXP-MLBSIM-001": (NA, "held-out 2026 report", NA, "beats naive, trails market on moneyline"),
    "LEAF-KEY-FAV-FWD": ("2026-12-05", "15 position-games per leaf and arm", "at judged n", NA),
    "LEAF-MAP-V2-FWD": ("2026-12-04", "15 games per leaf", "at judged n", NA),
    "LEAF-MAP-V2-FWD / POT": ("2026-12-05", "15 games per leaf", "at judged n", NA),
    "DESK-WHEN": ("2026-12-23", "see the three H-DESK rows", "2027-01-05", "pass on price saving in each (see the three H-DESK rows)"),
    "H-DESK-LATE-1": ("2026-12-23", "77 / 153 / 229 games", "2027-01-05 (then 01-19, 01-26)", "pass at look 2 (~4 in 10); no pass ~2 in 10"),
    "H-DESK-MID-1": ("2026-12-23", "32 / 48 games", "2027-01-05 (then 01-19)", "pass at look 1 (~5 in 10); no pass ~2 in 10"),
    "H-DESK-LATE-MLB-1": ("2027 season", "170 games", "2027-04-27 (if logging restarts)", "pass at the one look (~8 in 10)"),
}

ALL = ("NFL", "NBA", "NHL")
# id -> (sports, market types or None, since): the upper-bound games counter
COUNTERS = {
    "H-POOLED-1": (ALL, ("NFL_SPREAD", "NBA_SPREAD", "NHL_PUCK_LINE"), "2026-12-14"),
    "H-DEPTH-NBA-S1..S5": (("NBA",), None, "2026-11-10"),
    "H-DEPTH-NBA-S6": (("NBA",), None, "2026-12-04"),
    "H-DEPTH-PAM-5": (("NBA",), None, "2026-11-28"),
    "H-DEPTH-PAM-7": (("NBA",), None, "2026-12-01"),
    "H-DEPTH-PAM-8": (("NHL",), None, "2026-11-30"),
    "H-DEPTH-NFL-COV-1": (("NFL",), None, "2026-12-04"),
    "H-DEPTH-PAM-WR-1": (("NFL",), None, "2026-12-05"),
    "H-DEPTH-ARCH-1": (("NBA",), None, "2026-12-01"),
    "LEAF-KEY-FAV-FWD": (ALL, None, "2026-12-05"),
    "LEAF-MAP-V2-FWD": (ALL, None, "2026-12-04"),
    "EXP-041": (("NFL",), None, "2026-10-22"),
}
DESK = ("H-DESK-LATE-1", "H-DESK-MID-1", "H-DESK-LATE-MLB-1")
# W171.1: ids the doctrine lists twice (an II.9 edge-map row, or an umbrella row, beside the hypothesis's own row) -> the row(s) that carry it.
# The alias's dates and n are joined onto that row, never dropped.
MERGE = {
    "EXP-036 / 037 / 038": ("EXP-038 (+W111.1 addendum)",),
    "EXP-039 / 040": ("EXP-040",),
    "EXP-042 / 043": ("EXP-043",),
    "EXP-044 / 044b / 044c": ("EXP-044b", "EXP-044c"),
    "E05": ("EXP-045",),
    "E07": ("EXP-044b",),
    "E08": ("EXP-044c",),
}


def row_sports(text):
    """The sports a row's id / claim / locus name; a row naming none is every in-season sport's."""
    return tuple(sorted(set(re.findall(r"\b(NFL|NBA|NHL|MLB)", text)))) or tuple(sorted(ALL))


def parse(text):
    """Every row of Part II with a status column, as {id, status, n, next}."""
    part = text[text.index("\n## Part II"):text.index("\n## Part III")]
    header, out = None, []
    for line in part.splitlines():
        if not line.startswith("|"):
            header = None
            continue
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", line)[1:-1]]
        if header is None:
            header = [c.lower() for c in cells]
            continue
        if set("".join(cells)) <= set("-: ") or "status" not in header:
            continue
        d = dict(zip(header, cells))
        out.append({"id": cells[0].replace("*", ""), "status": d.get("status", "").replace("*", ""), "n": d.get("n", ""), "next": d.get("next look", ""),
                    "text": " | ".join(cells[:3]).replace("*", "")})
    return out


def is_live(status):
    return status.startswith(LIVE)


def live_rows(rows):
    """Live rows, one per hypothesis: a "<id> prereg" row, a repeated id or a MERGE alias is the same hypothesis ("also" holds the aliases)."""
    seen, out = set(), []
    for r in rows:
        key = r["id"][:-len(" prereg")] if r["id"].endswith(" prereg") else r["id"]
        if is_live(r["status"]) and key not in seen:
            seen.add(key)
            out.append(dict(r, id=key, also=[]))
    by_id = {r["id"]: r for r in out}
    merged = set()
    for alias, targets in MERGE.items():
        if alias in by_id and all(t in by_id for t in targets):    # never drop an alias whose own row is not listed
            for t in targets:
                by_id[t]["also"].append(by_id[alias])
            merged.add(alias)
    return [r for r in out if r["id"] not in merged]


def _join(values):
    """Distinct non-empty values, in order, so a merged row keeps every date and n."""
    out = []
    for v in values:
        if v and v != NA and v not in out:
            out.append(v)
    return " / ".join(out) or NA


def row_facts(row, n_by_id):
    """(population start, n so far, n needed, next look, modal outcome) of a live row and its aliases."""
    cols = []
    for r in [row] + row.get("also", []):
        start, need, nxt, mod = FACTS.get(r["id"], (NA, NA, NA, NA))
        n = n_by_id.get(r["id"]) or r["n"] or NA
        if n.startswith("judged n"):   # II.9 sometimes writes the bar in its n column
            need, n = (need if need != NA else n), NA
        cols.append((start, n, need, r["next"] if r["next"] not in ("", NA) else nxt, mod))
    return tuple(_join(c) for c in zip(*cols))


def game_index(shadow, nhl=None):
    """(sport, market_type, game hash, start date) of every settled shadow row. `y` is tested for presence only."""
    from prediction_market_bot import io_jsonl
    from prediction_market_bot.timeparse import parse_ts
    settled = Path(shadow) / "settled"
    out = set()
    files = {str(p) for p in io_jsonl.ledger_files(settled, "*.jsonl")} | {str(p) for p in io_jsonl.jsonl_files(settled, "*.jsonl")}
    sys.path.insert(0, str(REPO / "scripts"))
    from forward_counts_read import nhl_settled_rows
    streams = [io_jsonl.iter_ledger_rows(f) for f in sorted(files)] + ([nhl_settled_rows(nhl)] if nhl else [])
    for rows in streams:
        for r in rows:
            t = parse_ts(r.get("start_time_utc"))
            ev = r.get("event_ticker")
            if t is None or r.get("y") is None or not ev or r.get("sport") not in ALL:
                continue
            g = hashlib.blake2b((ev.split("-", 1)[1] if "-" in ev else ev).encode(), digest_size=8).digest()
            out.add((r["sport"], r.get("market_type"), g, t.date().isoformat()))
    return out


def counts(index, desk):
    """n so far by hypothesis id."""
    out = {}
    for hid, (sports, types, since) in COUNTERS.items():
        games = {(s, g) for s, m, g, d in index if s in sports and (types is None or m in types) and d >= since}
        out[hid] = "<=%d games" % len(games)
    out.update(desk)
    return out


def due(next_look, today):
    """Flag a next-look date that has passed."""
    m = re.search(r"\d{4}-\d{2}-\d{2}", next_look)
    passed = m and "epoch" not in next_look and date.fromisoformat(m.group()) < today
    return next_look + " **date passed**" if passed else next_look


def render(rows, n_by_id, today, note=""):
    live = live_rows(rows)
    body, dated, modal, counted = [], 0, 0, 0
    for r in live:
        start, n, need, nxt, mod = row_facts(r, n_by_id)
        rid = r["id"] + (" (also %s)" % ", ".join(a["id"] for a in r["also"]) if r["also"] else "")
        counted += n != NA
        dated += bool(re.search(r"\d{4}-\d{2}-\d{2}", nxt))
        modal += mod not in (NA, NOMODAL)
        body.append("| " + " | ".join(str(c).replace("|", "/") for c in (rid, r["status"].split(" (")[0].split(";")[0].split(":")[0][:24], start, n, need, due(nxt, today), mod)) + " |")
    other = {}
    for r in rows:
        if not is_live(r["status"]):
            word = re.match(r"[A-Z_\-]+(?: SUPPORTED)?", r["status"])
            word = word.group() if word else "other"
            other[word] = other.get(word, 0) + 1
    head = ["# PROOF scoreboard, %s" % today.isoformat(),
            "%d live / frozen / CONFIRM hypotheses. With an n so far: %d. With a next-look date: %d. With a modal outcome: %d." % (len(live), counted, dated, modal),
            "`<=N games` is an upper bound (games with a settled row since the start). `—` = not carried here; read the pre-registration. Cell-level P1/P2: scripts/distance_to_optimum.py.",
            note, "",
            "| ID | status | population start | n so far | n needed | next look | pre-registered modal outcome |", "|" + "---|" * 7]
    tail = ["", "Not listed (Part II rows not live): " + ", ".join("%s %d" % kv for kv in sorted(other.items(), key=lambda kv: -kv[1])) + "."]
    return "\n".join([h for i, h in enumerate(head) if h or i != 3] + body + tail)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--shadow", type=Path, default=REPO / "exp_output" / "PREGAME_SHADOW")
    ap.add_argument("--nhl", type=Path, default=REPO / "data" / "shadow" / "nhl")   # NHL settles beside its own ledger (GG-2169)
    ap.add_argument("--today", type=date.fromisoformat, default=None)
    a = ap.parse_args(argv)
    today = a.today or datetime.now(timezone.utc).date()
    note, desk, index = "", {}, set()
    if (a.shadow / "settled").is_dir():
        index = game_index(a.shadow, a.nhl)
        sys.path.insert(0, str(REPO / "scripts"))
        import desk_confirm_read   # sets its own sys.path for the desk scorer
        tests = desk_confirm_read.forward(a.shadow)["tests"]
        desk = {h: "%s games" % tests[h]["games"] for h in DESK if h in tests}
        n_by_id = counts(index, desk)
    else:
        note, n_by_id = "**No shadow ledgers here: n so far is not counted. Run the box key proof_scoreboard_read.**", {}
    print(render(parse(DOCTRINE.read_text()), n_by_id, today, note))  # ledger-read-ok: the doctrine markdown, not a ledger
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
