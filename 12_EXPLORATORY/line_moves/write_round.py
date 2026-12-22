"""W170.4: write research_desk/rounds/<date>_DESK-MOVE.{json,md} from line_moves.py output.

  python3 12_EXPLORATORY/line_moves/write_round.py <run_all/rows.json> <run_spread04/rows.json>
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "research_desk" / "rounds" / "20261222_DESK-MOVE"


def label(r):
    return "entry cost (RIDE loses at this snapshot)" if r["candidate"] == "no_bet" else "not classed: own net < 0, news unknown"


def line(r):
    s = r["sure"]
    own = r["own_net"]
    return "| EXPLORATORY | %s | %s | %d | %d | %+.4f [%+.4f, %+.4f] | %+.4f [%+.4f, %+.4f] | %.2f | %s |" % (
        r["candidate"], r["cell"].replace("|", " / "), r["games"], r["n"], s["diff"], s["lo"], s["hi"], *own,
        r["median_spread"], label(r))


def main():
    full, tight = (json.loads(Path(p).read_text()) for p in sys.argv[1:3])
    head = ("| label | candidate | series / k ticks / window / hours to start | games | n | diff vs RIDE | own net "
            "| median spread | mechanism |\n|" + "---|" * 9)
    counts = []
    out = ["# EXPLORATORY — DESK-MOVE round, 2026-12-22 (W170.4)", "",
           "EXPLORATORY | replay, theoretical, never a verdict and never execution evidence (GG-527). $ per contract, taker, exact fee, "
           "held to settlement. Baseline RIDE = buy the favourite side of the same snapshot.",
           "EXPLORATORY | games starting on or after 2026-11-12T00:25Z are sealed and not computed. 95% game-clustered intervals."]
    for name, run in (("all spreads", full), ("spread <= 0.04", tight)):
        t = [r for r in run["rows"] if "bh_reject" in r.get("sure", {})]
        v = [r for r in t if r["survivor"]]
        n = {c: sum(r["candidate"] == c for r in v) for c in ("follow", "fade", "no_bet")}
        counts.append({"run": name, "tested": len(t), "survivors": len(v), **n})
        out.append("EXPLORATORY | %s: %d cells tested, BH q=0.10, %d survivors (follow %d, fade %d, no bet %d)."
                   % (name, len(t), len(v), n["follow"], n["fade"], n["no_bet"]))
    surv = sorted((r for r in full["rows"] if r.get("survivor")), key=lambda r: (r["candidate"] == "no_bet", -r["sure"]["diff"]))
    out += ["", "## EXPLORATORY survivors, all spreads (fade first, then no bet by size)", "", head] + [line(r) for r in surv]
    out += ["", "## EXPLORATORY survivors, spread <= 0.04", "", head]
    out += [line(r) for r in tight["rows"] if r.get("survivor")]
    pos = [r for r in full["rows"] if r["candidate"] in ("follow", "fade") and not r["cell"].startswith("ALL")
           and r["games"] >= 15 and r["own_net"][1] > 0]
    out += ["", "## EXPLORATORY follow / fade cells whose own net interval is above zero (none beats RIDE; not survivors)", "",
            head] + [line(r).replace(label(r), "not classed") for r in pos]
    out += ["", "All cells are in `%s.json`." % OUT.name]
    md = safe_out(OUT.with_suffix(".md"))
    md.write_text("\n".join(out) + "\n")
    js = safe_out(OUT.with_suffix(".json"))
    js.write_text(json.dumps({"label": full["label"], "counts": counts, "coverage": full["coverage"],
                                                    "cells": full["rows"]}))


if __name__ == "__main__":
    main()
