#!/usr/bin/env python3
"""READ-ONLY (W120.2): count the box's shadow rows that carry candidate-map arms (router v2, +nba_depth, nhl_v2) beside v1.

Per sport and per candidate: rows carrying the candidate, its arm mix, ERROR count, the map versions / SHAs seen, and how many
of those rows' v1 arm equals the candidate's arm. Also the sport's total rows in the window. Writes nothing: stdout only."""
from __future__ import annotations

import argparse
import json
import os
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "src"))
import arm_orders_read as aor  # noqa: E402
from prediction_market_bot.decision_trees.candidate_arm import is_legacy, reader_arm, split_overrode  # noqa: E402


def files(repo: Path = REPO):
    base = Path(os.environ.get("PM_SHADOW_DIR", str(repo / "exp_output" / "PREGAME_SHADOW")))
    return sorted(base.glob("*.jsonl")) + sorted((repo / "data" / "shadow" / "nhl").glob("*_T[123].jsonl"))


def rows(since: datetime, repo: Path = REPO):
    for f in files(repo):
        try:
            fh = f.open("r", encoding="utf-8", errors="ignore")
        except OSError:
            continue
        with fh:
            for line in fh:
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                ts = aor.parse_ts(r.get("ts_utc")) if isinstance(r, dict) else None
                if ts is not None and ts >= since:
                    yield r


def count(it) -> dict:
    tot: Counter = Counter()
    d: dict = defaultdict(lambda: {"rows": 0, "arms": Counter(), "errors": 0, "same_as_v1": 0, "legacy_rows": 0, "split_overrode": 0, "excluded": Counter(), "versions": set(), "shas": set()})
    for r in it:
        sp = str(r.get("sport") or "?").upper()
        tot[sp] += 1
        c = r.get("router_candidates")
        if not isinstance(c, dict):
            continue
        v1 = (r.get("router") or {}).get("arm")
        for name, rec in c.items():
            x = d[(sp, name)]
            x["rows"] += 1
            # W147.2 / W149.3 (GG-2057): the candidate's own arm. A legacy nba_depth / nba_props row's own arm is unknown (excluded and
            # counted, never rescored); another legacy row's arm is the frozen artifact's for its leaf id (what the frozen scorer reads).
            arm, status = reader_arm(name, rec)
            x["legacy_rows"] += is_legacy(rec)
            if arm is None:
                x["excluded"][status] += 1
            else:
                x["arms"][arm] += 1
                x["errors"] += arm == "ERROR"
                x["same_as_v1"] += arm == v1
            x["split_overrode"] += bool(split_overrode(rec))
            x["versions"].add(rec.get("map_version"))
            x["shas"].add((rec.get("map_sha256") or "")[:12])
    return {"rows_in_window": dict(tot),
            "candidates": {f"{sp}|{n}": {"rows": x["rows"], "arms": dict(x["arms"]), "errors": x["errors"],
                                         "same_as_v1": x["same_as_v1"], "legacy_rows_arm_may_be_split_override": x["legacy_rows"], "rows_excluded_own_arm_unknown": dict(x["excluded"]),
                                         "rows_split_overrode_post_arm": x["split_overrode"], "map_versions": sorted(map(str, x["versions"])),
                                         "sha12": sorted(x["shas"])} for (sp, n), x in sorted(d.items())}}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--hours", type=float, default=72)
    a = ap.parse_args()
    now = datetime.now(timezone.utc)
    out = count(rows(now - timedelta(hours=a.hours)))
    out.update(read_utc=now.strftime("%Y-%m-%dT%H:%M:%SZ"), window_hours=a.hours)
    print(json.dumps(out, indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
