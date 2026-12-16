#!/usr/bin/env python3
"""W155.5 (GG-2060): READ-ONLY. Is a MERGED change ACTIVE in the processes that should be running it?

A merge is not a deploy and a deploy is not an activation (W153.1 / W155.5). For #760 (W152.1: the NHL evening runner reads a
precomputed per-game filter file, no pandas) and #765 (W153.1: demo_cancel_sweeper `pending_cancels`, NBA live_v2 window table) this
prints, from the box's own files:

  1. box HEAD, and each change's commit (found by its "(#NNN)" / "#NNN" subject), whether it is an ancestor of HEAD, and the time the
     deploy tick first put a HEAD that contains it on the box (logs/vps_deploy_decisions.jsonl).
  2. CRONS (`run_nhl_shadow_staked.py`, `demo_cancel_sweeper.py`, `nba_engine.live_v2`): every run starts on the box's current checkout, so
     "the commit a run is on" is the box HEAD at its start. We list the last sightings in logs/mem_sample.log (it records only the top two
     processes per minute, so a small run can be invisible) with the HEAD at that time and the RSS seen.
  3. #760's file: exp_output/NHL_EVENTS/nhl_filters_precomputed.json exists, mtime, and whether `filter_supply._nhl_precomputed` accepts it NOW
     (the same call the runner makes: a hit means the runner takes the no-pandas path); NHL_PRECOMPUTE_FALLBACK lines in
     logs/nhl_shadow_cron.log since the deploy, by reason.
  4. #765's artifact: history_v2_window.parquet + stamp beside the NBA raw store, mtime.
  5. SERVICES: ActiveEnterTimestamp vs the deploy time (a service only runs the new code if it started after the deploy).

Streams logs (mem_sample.log is read line by line; the cron log is read from its last 2 MB). Peak well under 60 MB. No network, no
write, no order. Run on the box: `PYTHONPATH=src:. venv/bin/python scripts/activation_read.py`.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHANGES = {"#760": "W152.1 NHL runner reads the precomputed filter file", "#765": "W153.1 pending_cancels + live_v2 window table"}
CRONS = {"run_nhl_shadow_staked.py": "#760", "demo_cancel_sweeper.py": "#765", "nba_engine.live_v2": "#765"}
SERVICES = ("t4-mlb", "pmbot-web-dashboard")
PRE_FILE = Path("exp_output/NHL_EVENTS/nhl_filters_precomputed.json")
CRON_LOG = Path("logs/nhl_shadow_cron.log")
CRON_LOG_TAIL = 2_000_000
MAX_SIGHTINGS = 6


def _git(root: Path, *a: str) -> str:
    try:
        r = subprocess.run(["git", *a], cwd=root, capture_output=True, text=True, timeout=60)
        return r.stdout.strip() if r.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        return ""


def _ts(s: str) -> datetime | None:
    try:
        return datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    except (TypeError, ValueError):
        return None


def _iso(dt: datetime | None) -> str:
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ") if dt else "n/a"


def find_commit(root: Path, pr: str) -> tuple[str, str, str]:
    """(sha, committer-iso, subject) of the newest commit whose subject names `pr` as "(#NNN)" or "#NNN" (squash and merge commits)."""
    out = _git(root, "log", "-n", "1", "-E", "--grep", rf"(\(|Merge pull request ){re.escape(pr)}\b", "--format=%H|%cI|%s")
    if not out:
        return "", "", ""
    sha, ci, subj = out.split("|", 2)
    return sha, ci, subj[:110]


def load_decisions(path: Path) -> list[dict]:
    rows = []
    try:
        with path.open(encoding="utf-8", errors="replace") as fh:
            for ln in fh:
                try:
                    d = json.loads(ln)
                except ValueError:
                    continue
                if isinstance(d, dict) and d.get("ts") and d.get("after"):
                    rows.append(d)
    except OSError:
        pass
    rows.sort(key=lambda d: d["ts"])
    return rows


def deployed_at(root: Path, sha: str, decisions: list[dict]) -> tuple[datetime | None, str]:
    """First deploy decision whose `after` HEAD contains `sha` (ancestor test); (None, why) when none."""
    if not sha:
        return None, "commit not found in the box checkout (not pulled, or the subject does not name it)"
    for d in decisions:
        a = d["after"]
        if a == sha or subprocess.run(["git", "merge-base", "--is-ancestor", sha, a], cwd=root, capture_output=True).returncode == 0:
            return _ts(d["ts"]), f"{d.get('outcome', '?')} {a[:8]}"
    return None, "no deploy decision in logs/vps_deploy_decisions.jsonl contains it"


def head_at(decisions: list[dict], when: datetime) -> str:
    """The box HEAD at `when`: the `after` of the last deploy decision at or before it."""
    cur = ""
    for d in decisions:
        t = _ts(d["ts"])
        if t and t <= when and d.get("after"):
            cur = d["after"][:8]
    return cur or "?"


def sightings(log: Path, since: datetime | None) -> dict[str, list[tuple[datetime, float]]]:
    """Per watched process: (time, RSS MB) of each minute it was the top or second process in mem_sample.log, since `since`."""
    out: dict[str, list[tuple[datetime, float]]] = {k: [] for k in CRONS}
    try:
        with log.open(encoding="utf-8", errors="replace") as fh:
            for ln in fh:
                p = ln.split()
                if len(p) < 6:
                    continue
                t = _ts(p[0])
                if t is None or (since and t < since):
                    continue
                pairs = [(p[5], p[4])] + ([(p[7], p[6])] if len(p) >= 8 else [])
                for name, mb in pairs:
                    for key in CRONS:
                        if name.startswith(key):
                            try:
                                out[key].append((t, float(mb)))
                            except ValueError:
                                pass
    except OSError:
        pass
    return out


def fallback_counts(log: Path, since: datetime | None) -> dict[str, int]:
    """NHL_PRECOMPUTE_FALLBACK lines by reason in the last CRON_LOG_TAIL bytes of the cron log, since `since`."""
    counts: dict[str, int] = {}
    try:
        with log.open("rb") as fh:
            fh.seek(0, 2)
            fh.seek(max(0, fh.tell() - CRON_LOG_TAIL))
            for raw in fh:
                if b"NHL_PRECOMPUTE_FALLBACK" not in raw:
                    continue
                try:
                    d = json.loads(raw.decode("utf-8", errors="replace"))
                except ValueError:
                    continue
                t = _ts(d.get("ts", ""))
                if since and (t is None or t < since):
                    continue
                counts[d.get("reason", "?")] = counts.get(d.get("reason", "?"), 0) + 1
    except OSError:
        pass
    return counts


def file_state(p: Path) -> str:
    try:
        st = p.stat()
        return f"exists {st.st_size} B, modified {_iso(datetime.fromtimestamp(st.st_mtime, timezone.utc))}"
    except OSError:
        return "MISSING"


def precomputed_hit(root: Path) -> str:
    """Would the runner take the precomputed path right now? Calls the runner's own reader (filter_supply._nhl_precomputed)."""
    try:
        sys.path[:0] = [str(root / "src"), str(root)]
        from prediction_market_bot.decision_trees import filter_supply as fs
        store = str(root / PRE_FILE.parent)
        v = fs._nhl_precomputed(store)
        return ("ACCEPTED: stamp matches the store, the runner takes the no-pandas path" if v is not None else
                f"REJECTED: the runner falls back to pandas ({dict(fs.NHL_PRECOMPUTE_REASONS)})")
    except Exception as e:  # noqa: BLE001 - a read problem is itself the answer
        return f"could not run the reader: {type(e).__name__}: {e}"


def service_start(name: str) -> str:
    try:
        r = subprocess.run(["systemctl", "show", name, "-p", "ActiveEnterTimestamp,ActiveState", "--value"], capture_output=True, text=True, timeout=20)
        return " / ".join(x for x in r.stdout.strip().splitlines() if x) or "n/a"
    except (OSError, subprocess.SubprocessError):
        return "n/a (systemctl unavailable)"


def window_store(root: Path) -> Path | None:
    for cand in sorted((root / "exp_output").glob("**/history_v2_window.parquet")):
        return cand
    return None


def main(root: Path = ROOT) -> int:
    head = _git(root, "log", "-1", "--format=%h %cI %s")
    print(f"box HEAD {head[:140] or 'n/a (not a git checkout)'}")
    decisions = load_decisions(root / "logs" / "vps_deploy_decisions.jsonl")
    dep: dict[str, datetime | None] = {}
    for pr, what in CHANGES.items():
        sha, ci, subj = find_commit(root, pr)
        when, how = deployed_at(root, sha, decisions)
        dep[pr] = when
        print(f"\n{pr} ({what}): commit {sha[:8] or 'NOT FOUND'} {ci} {subj}")
        print(f"  first on the box via deploy tick: {_iso(when)} ({how})")
    print("\nCRON RUNS (each run starts on the box's HEAD at its start; mem_sample.log sees only the top-2 processes per minute):")
    for key, pr in CRONS.items():
        since = dep.get(pr)
        seen = sightings(root / "logs" / "mem_sample.log", since)[key]
        print(f"- {key} (change {pr}, deployed {_iso(since)}): {len(seen)} minute-sightings since deploy")
        for t, mb in seen[-MAX_SIGHTINGS:]:
            print(f"    {_iso(t)}  RSS {mb:.0f} MB  box HEAD then {head_at(decisions, t)}")
        if since and not seen:
            print("    none since the deploy: a run is either not visible in the top-2 or has not run (read the cron log, not this)")
    s760 = dep.get("#760")
    print(f"\n#760 precomputed filter file {PRE_FILE}: {file_state(root / PRE_FILE)}")
    print(f"  runner's own reader says: {precomputed_hit(root)}")
    fb = fallback_counts(root / CRON_LOG, s760)
    print(f"  NHL_PRECOMPUTE_FALLBACK lines in the last {CRON_LOG_TAIL // 1000} KB of {CRON_LOG} since the deploy: {fb or 'none'}")
    w = window_store(root)
    print(f"\n#765 live_v2 window table: {file_state(w) if w else 'history_v2_window.parquet MISSING under exp_output/ (live_v2 has not run on the new code, or cannot write)'}")
    newest = max((d for d in dep.values() if d), default=None)
    print(f"\nSERVICES (a service runs the new code only if it started after the deploy, {_iso(newest)}):")
    for svc in SERVICES:
        print(f"- {svc}: {service_start(svc)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
