#!/usr/bin/env python3
"""Power notes for committed look artifacts (W151.3, B-200, STEPBACK_W150_1 recommendation 3). Read-only on every look.

For each leaf / cell a look scored, write what its n could see: n, the sd used and where it came from, and
"this n can only show |net| >= X" (80% power, one-sided 0.05: X = (z_a + z_b) * sd / sqrt(n / deff), the convention of
STEPBACK_W150_1 / COMMON_RULES_W151 rule 4; sd 0.30 at n = 15 gives 0.19).

NO PEEKING. This script reads n (games or fills) and a spread only: an interval WIDTH (hi - lo) or a published sd, or the PREREG's
stated sd ceiling. It never reads, prints or stores a mean, a net, a t or a verdict, and it never edits a look, a PREREG, a scorer
or LOOKS.json. Notes go under 12_EXPLORATORY/edge_location/power_ledger/look_notes/ (never beside the artifact), through the
exploratory fence.

usage: look_power_note.py [--repo PATH] [--out-dir DIR]
"""
from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PL = "12_EXPLORATORY/edge_location/power_ledger"
sys.path.insert(0, str(REPO / PL))
import stepback_w150_1 as S  # noqa: E402  (Z_A, Z_B, Z90, S_CEIL: imported, never copied)

Z_SUM = S.Z_A + S.Z_B
NOTES_REL = PL + "/look_notes"
EXEC_DEFF = 2.0   # H-EXEC-4 PREREG s6: fills cluster by game, design factor 2 assumed

# (artifact, kind, what it is). `kind` picks the adapter. Every committed look file found is listed here or in NOT_COVERED.
INVENTORY = [
    ("12_EXPLORATORY/edge_location/exec_fills/look_1_result.json", "exec_look1", "H-EXEC-4 Look 1 (LOOK_1.md): forward fills per arm x series x hours cell"),
    ("12_EXPLORATORY/edge_location/exec_fills/look_1_obf.json", "exec_look1_obf", "H-EXEC-4 Look 1 (LOOK_1.md): named lead and all-fills pooled"),
    ("12_EXPLORATORY/retro_route/LEAF_MAP_FORWARD_LOOKS.json", "interval", "LEAF-MAP-FWD first looks, one entry per test"),
    ("12_EXPLORATORY/leaf_map_v2/LEAF_MAP_V2_FWD_LOOKS.json", "interval", "LEAF-MAP-V2-FWD recorded looks"),
    ("12_EXPLORATORY/leaf_key_fav/lookback_2026-12-05.json", "tree", "LEAF-KEY-FAV look-back (backward, held-out; not the forward test)"),
    ("12_EXPLORATORY/mlb_lookback/results.json", "tree", "MLB 2026 look-back through router v2 (backward)"),
    ("12_EXPLORATORY/20261009_nfl_first_look_expectations/results.json", "tree", "NFL first-look expectations, 2025 season (backward)"),
]
NOT_COVERED = [
    ("12_EXPLORATORY/edge_location/exec_fills/LOOK_1.md", "the prose of look_1_result.json / look_1_obf.json (covered through them)"),
    ("12_EXPLORATORY/nfl_first_look/results_W98_2.md .. results_W101_2.md", "markdown tables, no machine-readable n and spread"),
    ("12_EXPLORATORY/nfl_engine_forward/callers_kalshi_look_W94_2.json", "descriptive gap statistics, not a scored look (keys n_joined / gap_sd)"),
    ("12_EXPLORATORY/nfl_pam_wr_splits/lookback_results.json", "counts of team-sides per leaf, no outcome spread"),
    ("12_EXPLORATORY/nfl_coverage_splits/lookback_results.json", "row counts per leaf, no outcome spread"),
    ("src/prediction_market_bot/decision_trees/leaf_maps/mlb_2026_lookback.json", "a leaf map (an input to routing), not a look"),
]


# ---------------------------------------------------------------- arithmetic (pure, tested)
def mde(sd: float, n: float, deff: float = 1.0) -> float:
    """Smallest |net| per contract an n can show at 80% power, one-sided 0.05: (z_a + z_b) sd / sqrt(n / deff). NaN if undefined."""
    if not (sd and sd > 0 and n and n > 0 and deff and deff > 0):
        return float("nan")
    return Z_SUM * sd / math.sqrt(n / deff)


def sd_from_interval90(lo: float, hi: float, n: float) -> float:
    """Per-unit sd implied by a 90% two-sided interval on a mean of n units: half-width / z90 * sqrt(n). Reads the WIDTH only."""
    return ((hi - lo) / (2 * S.Z90)) * math.sqrt(n)


def sentence(n, mde_v, deff=1.0) -> str:
    return "this n can only show |net| >= %.2f (n = %s%s)" % (mde_v, _n(n), "" if deff == 1 else ", design factor %g" % deff)


def _n(n) -> str:
    return str(int(n)) if float(n) == int(n) else "%g" % n


def row(label, n, sd, sd_src, unit, deff=1.0) -> dict:
    """One note row. sd 0 / missing / non-finite means no power can be stated, and the row says so instead of a number."""
    ok = bool(sd and sd > 0 and n and n > 0 and math.isfinite(sd))
    m = mde(sd, n, deff) if ok else None
    return {"label": label, "unit": unit, "n": n, "sd": (round(sd, 4) if ok else sd), "sd_source": sd_src, "deff": deff,
            "mde": (round(m, 4) if ok else None),
            "note": sentence(n, m, deff) if ok
            else "no power stated: spread is %s" % ("zero (degenerate interval)" if sd == 0 else "not available")}


# ---------------------------------------------------------------- adapters (n and spread only; never a mean)
def rows_exec_look1(path: Path) -> list[dict]:
    d = json.loads(path.read_text())  # ledger-read-ok: small committed look file
    return [row("%s %s %s%s" % (c["arm"], c["series"], c["bucket"], "" if c.get("judgeable") else " (below judged n)"), c["fills"],
                S.S_CEIL, "PREREG s6 row-net sd ceiling 0.5", "fills (%d games)" % c["games"], EXEC_DEFF) for c in d["forward"]]


def rows_exec_look1_obf(path: Path) -> list[dict]:
    d = json.loads(path.read_text())  # ledger-read-ok: small committed look file
    return [row(lab, d[k]["n"], S.S_CEIL, "PREREG s6 row-net sd ceiling 0.5", "fills (%d games)" % d[k]["games"], EXEC_DEFF)
            for lab, k in (("named lead (2-6 h, all arms)", "named_lead"), ("all fills pooled", "all_pooled"))]


def rows_interval(path: Path) -> list[dict]:
    """{looks: {key: {games | games_with_position, lo90, hi90}}}: sd from the published 90% interval width at that n."""
    d = json.loads(path.read_text())  # ledger-read-ok: small committed look file
    out = []
    for k, v in d.get("looks", {}).items():
        n = v.get("games_with_position") or v.get("games")
        if n and "lo90" in v and "hi90" in v:
            out.append(row(k, n, sd_from_interval90(v["lo90"], v["hi90"], n), "published 90% interval width x sqrt(n)", "games"))
    return out


def walk(o, path=""):
    """Every dict that carries (n | games | games_with_position) with (lo90, hi90) or with sd. Yields (path, n, sd, source, unit)."""
    if isinstance(o, dict):
        n = next((o[k] for k in ("n", "games_with_position", "games") if isinstance(o.get(k), (int, float))), None)
        if n:
            if isinstance(o.get("lo90"), (int, float)) and isinstance(o.get("hi90"), (int, float)):
                yield path, n, sd_from_interval90(o["lo90"], o["hi90"], n), "published 90% interval width x sqrt(n)", "games"
            elif isinstance(o.get("sd"), (int, float)) and "lo90" not in o:
                yield path, n, o["sd"], "published sd", "units"
        for k, v in o.items():
            if isinstance(v, (dict, list)):
                yield from walk(v, path + "/" + str(k) if path else str(k))
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from walk(v, "%s[%d]" % (path, i))


def rows_tree(path: Path) -> list[dict]:
    return [row(p or "(root)", n, sd, src, unit) for p, n, sd, src, unit in walk(json.loads(path.read_text()))]  # ledger-read-ok: small committed look file


ADAPTERS = {"exec_look1": rows_exec_look1, "exec_look1_obf": rows_exec_look1_obf, "interval": rows_interval, "tree": rows_tree}


# ---------------------------------------------------------------- rendering
def summary(rows: list[dict]) -> dict:
    ms = sorted(r["mde"] for r in rows if r["mde"] is not None)
    ns = sorted(r["n"] for r in rows)
    return {"entries": len(rows), "with_power": len(ms), "no_power": len(rows) - len(ms),
            "n_min": ns[0] if ns else None, "n_median": statistics.median(ns) if ns else None, "n_max": ns[-1] if ns else None,
            "mde_min": ms[0] if ms else None, "mde_median": round(statistics.median(ms), 4) if ms else None, "mde_max": ms[-1] if ms else None}


def render_note(rel: str, what: str, rows: list[dict]) -> str:
    sm = summary(rows)
    o = ["# Power note: %s" % rel, "",
         "*Generated by `scripts/look_power_note.py`. Reads n and a spread only; never a mean, net or verdict. Does not edit the look. "
         "Power = 80%%, one-sided 0.05: |net| >= %.3f x sd / sqrt(n / design factor).*" % Z_SUM, "",
         "**What it is.** %s." % what, ""]
    if not rows:
        return "\n".join(o + ["**No entries recorded in this artifact.** Nothing to note: every future entry in it is read with its own n and spread "
                              "when this script is re-run.", ""])
    o += ["**%d entries; %d with a stated power, %d without.** n ranges %s to %s (median %s)%s." % (
        sm["entries"], sm["with_power"], sm["no_power"], _n(sm["n_min"]), _n(sm["n_max"]), "%g" % sm["n_median"],
        ("; the smallest |net| these n can show runs %.2f to %.2f (median %.2f)" % (sm["mde_min"], sm["mde_max"], sm["mde_median"])) if sm["with_power"] else ""),
          "", "A look that reads \"continue\", \"earned\" or \"closed\" on one of these entries is reading it at that n: an |net| below its figure here "
          "is not distinguishable from zero by this entry alone, in either direction.", "",
          "| Entry | Unit | n | sd | sd from | Design factor | Smallest |net| | Note |", "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        o.append("| %s | %s | %s | %s | %s | %g | %s | %s |" % (r["label"].replace("|", "/"), r["unit"], _n(r["n"]),
                                                                  "n/a" if not r["sd"] else "%.4f" % r["sd"], r["sd_source"], r["deff"],
                                                                  "n/a" if r["mde"] is None else "%.3f" % r["mde"], r["note"]))
    return "\n".join(o + [""])


def stem(rel: str) -> str:
    return rel.replace("12_EXPLORATORY/", "").replace("/", "__").rsplit(".", 1)[0]


def build_all(repo: Path) -> dict:
    """{rel: {what, kind, rows, status}} for every inventory artifact that exists; a missing one is reported, never skipped silently."""
    out = {}
    for rel, kind, what in INVENTORY:
        p = repo / rel
        if not p.exists():
            out[rel] = {"what": what, "kind": kind, "rows": [], "status": "MISSING"}
            continue
        out[rel] = {"what": what, "kind": kind, "rows": ADAPTERS[kind](p), "status": "OK"}
    return out


def write_all(repo: Path, out_dir: Path | None = None) -> dict:
    """Writes one note per artifact plus INDEX.md / index.json. out_dir None = the fenced 12_EXPLORATORY/.../look_notes."""
    if out_dir is None:
        sys.path.insert(0, str(repo / "12_EXPLORATORY"))
        from _fence import safe_out
        mk = lambda name: safe_out("edge_location/power_ledger/look_notes/" + name)  # noqa: E731
    else:
        out_dir.mkdir(parents=True, exist_ok=True)
        mk = lambda name: out_dir / name  # noqa: E731
    res = build_all(repo)
    idx = []
    for rel, r in res.items():
        note = "%s_power.md" % stem(rel)
        if r["status"] == "OK":
            mk(note).write_text(render_note(rel, r["what"], r["rows"]))
        idx.append({"artifact": rel, "note": note if r["status"] == "OK" else None, "status": r["status"], **summary(r["rows"])})
    covered = [i for i in idx if i["note"] and i["entries"]]
    empty = [i for i in idx if i["note"] and not i["entries"]]
    mk("index.json").write_text(json.dumps({"covered": idx, "not_covered": [{"artifact": a, "why": w} for a, w in NOT_COVERED]}, indent=1))
    L = ["# Look power notes (index)", "",
         "*Generated by `scripts/look_power_note.py`. %d committed look artifacts carry a power note (%d entries in them, %d with a stated power); "
         "%d more is listed with no entries recorded yet.*" % (len(covered), sum(i["entries"] for i in covered), sum(i["with_power"] for i in covered), len(empty)), "",
         "| Artifact | Note | Entries | With power | n min..max | Smallest |net| min..max |", "|---|---|---|---|---|---|"]
    for i in idx:
        L.append("| `%s` | %s | %d | %d | %s | %s |" % (i["artifact"], ("`%s`" % i["note"]) if i["note"] else i["status"], i["entries"], i["with_power"],
                                                      "n/a" if i["n_min"] is None else "%s..%s" % (_n(i["n_min"]), _n(i["n_max"])),
                                                      "n/a" if i["mde_min"] is None else "%.2f..%.2f" % (i["mde_min"], i["mde_max"])))
    L += ["", "## Look files found and not covered", ""] + ["- `%s`: %s" % (a, w) for a, w in NOT_COVERED] + [""]
    mk("INDEX.md").write_text("\n".join(L))
    return {"artifacts": len(covered), "empty": len(empty), "entries": sum(i["entries"] for i in covered), "with_power": sum(i["with_power"] for i in covered)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--repo", default=str(REPO))
    ap.add_argument("--out-dir", default=None, help="tests only; default is the fenced look_notes directory")
    a = ap.parse_args(argv)
    r = write_all(Path(a.repo), Path(a.out_dir) if a.out_dir else None)
    print("look power notes: %(artifacts)d artifacts (+%(empty)d with no entries yet), %(entries)d entries, %(with_power)d with a stated power" % r)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
