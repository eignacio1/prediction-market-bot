"""W186.3 step 6: 185.4's 12-28 replay, the switches as deployed against the same plus PM_NBA_SETTLED_FORM. Dry: no order, no key.
python slate.py <185.4 worktree> <185.4 replay folder (markets.json, quotes/)>.  Rows under _raw/replay; prints no market price."""
from __future__ import annotations

import collections
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "src"), str(HERE.parent)]
import run_board_engines as R  # noqa: E402
from _fence import safe_out  # noqa: E402

AS_OF, GAMES = "2026-12-28T23:55:00Z", "26DEC28CLEBOS,26DEC28GSWPHX,26DEC28MINDEN,26DEC28NOPTOR"
ARMS = ("tries", "settled")


def run(src: Path, replay: Path, out: Path) -> None:
    os.environ.pop("PM_BOARD_SECOND_PRICE", None)
    env = R.step_env(dict(os.environ))
    env.update(PM_BOARD_LOW_MEM="on", PM_NBA_NO_REPORT_PRICE="on", PM_NBA_TOTAL_V2="on", PM_NBA_PACE_FOLLOW="on", PM_NBA_TRIES="on")
    for arm in ARMS:
        env["PM_NBA_SETTLED_FORM"] = "on" if arm == "settled" else ""
        d = out / arm
        for step, script, args in (
                ("produce", "board_draws_produce.py",
                 ["--sport", "nba", "--next-slate", "--part-slate", "--root", str(d / "draws"), "--archive-dir", str(replay / "quotes"),
                  "--as-of", AS_OF, "--games", GAMES, "--switches", arm, "--nba-raw", str(src / "exp_output" / "NBA_EVENTS" / "raw"),
                  "--props-raw", str(src / "data" / "raw" / "nba_props")]),
                ("challenge", "run_board_challenger.py",
                 ["--board", "--sport", "nba", "--draws-root", str(d / "draws"), "--quote-root", str(replay / "quotes"),
                  "--out", str(d / "rows.jsonl"), "--now", AS_OF, "--markets", str(replay / "markets.json")])):
            rec = R.run_step("nba", step, str(ROOT / "scripts" / script), args, env)
            print(json.dumps({"arm": arm, "step": step, "status": rec["status"], "peak_mb": rec["peak_mb"], "seconds": rec["seconds"],
                              "err": rec.get("stderr_tail")}), flush=True)


def load(p: Path) -> dict:
    with open(p) as f:  # ledger-read-ok: this replay's own bounded output
        return {r["ticker"]: r for r in map(json.loads, f)}


def read(out: Path) -> None:
    old, new = (load(out / a / "rows.jsonl") for a in ARMS)
    assert old.keys() == new.keys()
    side = lambda r: ((r.get("candidate_arms") or {}).get("model") or {}).get("side")  # noqa: E731
    series, moved, arms, flips, people = collections.Counter(), collections.Counter(), collections.Counter(), collections.Counter(), {}
    for t, a in old.items():
        b, s = new[t], t.split("-")[0]
        series[s] += 1
        p, q = a.get("engine_p"), b.get("engine_p")
        if p is not None and q is not None and abs(p - q) >= 0.001:
            moved[s] += 1
            people.setdefault(t.split("-")[2], []).append((abs(p - q), t, p, q))
        arms[(s, a.get("arm"), b.get("arm"))] += 1
        flips[s] += side(a) != side(b)
    print(f"rows {len(old)}; moved 0.1c or more {sum(moved.values())}; arm changed {sum(n for (_s, x, y), n in arms.items() if x != y)}; "
          f"model side of the market changed {sum(flips.values())}")
    for s in sorted(series):
        print(f"  {s:22} rows {series[s]:4} moved {moved[s]:4} side changed {flips[s]:3} arms "
              + str({f"{x}>{y}": n for (z, x, y), n in arms.items() if z == s}))
    # A player row's candidate side comes from prop_shape_p, not engine_p (challenger.prop_decision): split real changes from equality noise.
    shape_moved, real, noise = collections.Counter(), collections.Counter(), collections.Counter()
    for t, a in old.items():
        b, s = new[t], t.split("-")[0]
        p, q = a.get("prop_shape_p"), b.get("prop_shape_p")
        d = 0.0 if p is None or q is None else abs(q - p)
        if d >= 1e-9:
            shape_moved[f"{s}:{a.get('prop_shape')}"] += 1
        if side(a) != side(b):
            (real if d >= 1e-9 or p is None else noise)[s] += 1
    dual = sum((a.get("dual") or {}).get("engine") != (new[t].get("dual") or {}).get("engine") for t, a in old.items())
    print(f"routed prop price (prop_shape_p) moved: {dict(shape_moved)}; side changes with a moved price {dict(real)}; "
          f"side changes with an unchanged price (price equals mid to float noise) {dict(noise)}; engine route changed {dual}")
    print("Jokic points, routed price before -> after: " + "  ".join(
        f"{t.rsplit('-', 1)[1]}+ {a['prop_shape_p']:.3f}>{new[t]['prop_shape_p']:.3f}" for t, a in old.items()
        if t.startswith("KXNBAPTS-") and "NJOKIC" in t and a.get("prop_shape_p") is not None))
    pts = {k: [r for r in v if r[1].startswith("KXNBAPTS-")] for k, v in people.items() if not k.isdigit()}
    rank = sorted((k for k in pts if pts[k]), key=lambda k: -sum(r[0] for r in pts[k]) / len(pts[k]))
    jokic = next(k for k in rank if "JOKIC" in k)
    print("\nengine price (engine_p), points rungs before -> after (ten biggest movers by mean change, Jokic first)")
    for k in [jokic] + [k for k in rank if k != jokic][:10]:
        rows = sorted(pts[k], key=lambda r: int(r[1].rsplit("-", 1)[1]))
        print(f"  {k:16} mean change {100 * sum(r[0] for r in rows) / len(rows):4.1f}c  "
              + "  ".join(f"{r[1].rsplit('-', 1)[1]}+ {r[2]:.3f}>{r[3]:.3f}" for r in rows))


if __name__ == "__main__":
    out = safe_out(HERE / "_raw" / "replay")
    if len(sys.argv) > 2:
        run(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), out)
    read(out)
