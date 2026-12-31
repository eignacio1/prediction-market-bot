#!/usr/bin/env python3
"""Daily Muse check (SW-9, 2026-11-24). Read-only, GitHub API only, small output.

Operator 2026-11-23 21:38 PT: "I'm not gonna have any more weeks where shit stops running midway cus of failure on our end
regarding set up". Run by the "Muse daily sweep" scheduled task; prints one line when clean, findings + a paste-ready message
for Earl when not. Never writes anywhere.

Checks: commits in 24h, unclaimed QUEUE chunks vs the 500 floor (Earl 11-23), QUEUE EMPTY in 24h, re-verification drift,
snapshot files per type for today / yesterday, open items under "## For Earl's Monday message".
"""
import datetime as dt
import json
import re
from pathlib import Path
import subprocess
import sys

REPO = "eignacio1/sports-intel-archive"
FLOOR = 500
# Week plan (Earl's message, 12-15; Muse's reply 75f94c72): 18 credit-limited runs a week, all one-off; queue 1 a day on 3 days.
PLAN_FILE = Path(__file__).resolve().parents[1] / "04_EXECUTION" / "MUSE_PLAN.json"


def load_plan(path=PLAN_FILE) -> dict:
    """The week plan lives in 04_EXECUTION/MUSE_PLAN.json (one source; the weekly Muse message is written from it)."""
    with open(path) as f:  # ledger-read-ok: a small config file
        return json.load(f)


_P = load_plan()
PLAN_WEEK, CAP_Q_DAY, CAP_Q_WEEK, CAP_NONSNAP_DAY = _P["runs_week"], _P["queue_per_day"], _P["queue_per_week"], _P["nonsnapshot_per_day"]
RETIRED = set(_P["retired"])
PLAN_START = dt.datetime.strptime(_P["plan_start_utc"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
ALTERNATE_DAYS = set(_P["alternate_days"]) | set(_P.get("game_days_only", []))
TOUCH = r"^(?:CLAIM|DONE|NONE|YIELD|BLOCKED|RETIRED|SUPERSEDED|REOPEN)\S* C-(\d+)"


def gh(path, raw=False):
    cmd = ["gh", "api", path]
    if raw:
        cmd += ["-H", "Accept: application/vnd.github.raw"]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        raise RuntimeError(f"gh api {path}: {r.stderr.strip()[:200]}")
    return r.stdout



def heartbeat_budget(text: str, now: "dt.datetime") -> dict:
    """Parse HEARTBEAT.md (one line per run) against this week's budget. Pure: tested in tests/test_muse_check_budget.py."""
    # the week starts Monday 20:52 PT = Tuesday 04:52Z: the latest such instant at or before now
    week_start = now.replace(hour=4, minute=52, second=0, microsecond=0) - dt.timedelta(days=(now.weekday() - 1) % 7)
    if week_start > now:
        week_start -= dt.timedelta(days=7)
    pt_today = (now - dt.timedelta(hours=8)).date()
    runs = []
    for line in text.splitlines():
        m = re.match(r"^\s*-?\s*(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})Z?\s+(.*)$", line)
        if not m:
            continue
        ts = dt.datetime.strptime(m.group(1), "%Y-%m-%dT%H:%M:%S").replace(tzinfo=now.tzinfo)
        rest = m.group(2).lower()
        kind = "queue" if "queue" in rest else "snap" if "snap" in rest else "ticket" if "ticket" in rest else "other"
        um = re.search(r"usage=(\d+(?:\.\d+)?)%?", rest)
        runs.append((ts, kind, float(um.group(1)) if um else None))
    plan_start = PLAN_START if now.tzinfo else PLAN_START.replace(tzinfo=None)
    if now >= plan_start:  # the 18-run plan counts only runs from its own start (12-15 pre-plan runs are not over cap)
        runs = [r for r in runs if r[0] >= plan_start]
        week_start = max(week_start, plan_start)
    week = [r for r in runs if r[0] >= week_start]
    today = [r for r in week if (r[0] - dt.timedelta(hours=8)).date() == pt_today]
    q_today = sum(1 for r in today if r[1] == "queue")
    nonsnap_today = sum(1 for r in today if r[1] != "snap")
    q_week = sum(1 for r in week if r[1] == "queue")
    q_24h = sum(1 for r in runs if r[1] == "queue" and r[0] >= now - dt.timedelta(hours=24))
    usage = next((r[2] for r in reversed(week) if r[2] is not None), None)
    elapsed = max((now - week_start).total_seconds() / (7 * 86400), 0.0)
    findings = []
    if not week and elapsed > 0.05:
        findings.append("NO HEARTBEAT: no run logged in HEARTBEAT.md this week (week starts Mon 20:52 PT).")
    if q_today > CAP_Q_DAY:
        findings.append(f"OVER CAP: {q_today} queue runs today (cap {CAP_Q_DAY}).")
    if nonsnap_today > CAP_NONSNAP_DAY:
        findings.append(f"OVER CAP: {nonsnap_today} non-snapshot runs today (cap {CAP_NONSNAP_DAY}).")
    if q_week > CAP_Q_WEEK:
        findings.append(f"OVER CAP: {q_week} queue runs this week (cap {CAP_Q_WEEK}).")
    if len(week) > PLAN_WEEK:
        findings.append(f"OVER BUDGET: {len(week)} runs this week (plan {PLAN_WEEK}).")
    if usage is not None and elapsed > 0.02:
        pace = usage / elapsed
        if usage >= 85 or pace > 115:
            left_days = (100 - usage) / (usage / (elapsed * 7)) if usage > 0 else 99
            findings.append(f"USAGE BURN: {usage:.0f}% used at {elapsed * 100:.0f}% of the week; at this rate it runs out in "
                            f"{left_days:.1f} days (before Monday 20:52 PT). Cut queue runs now.")
    line = (f"{len(week)} runs this week (q {q_week}/{CAP_Q_WEEK}), today q {q_today}/{CAP_Q_DAY}, non-snap {nonsnap_today}/{CAP_NONSNAP_DAY}, "
            f"usage {'n/a' if usage is None else f'{usage:.0f}%'} at {elapsed * 100:.0f}% of the week")
    return {"findings": findings, "queue_24h": q_24h, "line": line}

IDLE_HOURS = 3
ROUTINE = re.compile(r"\bJOB T\b|\bcheck \d{4}-|\bboard (v?\d+ )?check\b|BOARD EMPTY|planner|early.start|scheduled", re.I)   # daily reads and board checks are not work


def idle_finding(commits: list, now: "dt.datetime", hours: float = IDLE_HOURS) -> str | None:
    """RED when nothing but daily reads and board checks was committed for `hours` (W206: five idle spells in five days while this file said OK)."""
    work = [c["commit"]["committer"]["date"] for c in commits if not ROUTINE.search(c["commit"]["message"].split("\n")[0])]
    last = max(work) if work else None
    if last and now - dt.datetime.fromisoformat(last.replace("Z", "+00:00")) <= dt.timedelta(hours=hours):
        return None
    return (f"RED MUSE IDLE: no job work since {last or 'more than 24h'}; only daily reads. "
            "The window adds jobs to 04_EXECUTION/MUSE_JOBS.md now, unless Muse is out of usage.")


def idle_main() -> int:
    now = dt.datetime.now(dt.timezone.utc)
    since = (now - dt.timedelta(hours=24)).strftime("%Y-%m-%dT%H:%M:%SZ")
    try:
        commits = json.loads(gh(f"repos/{REPO}/commits?sha=master&since={since}&per_page=100"))
    except Exception as e:  # noqa: BLE001
        print(f"muse idle check could not reach the archive: {type(e).__name__}")
        return 0
    print(idle_finding(commits, now) or "muse working")
    return 0


def main():
    if "--idle" in sys.argv[1:]:
        return idle_main()
    now = dt.datetime.now(dt.timezone.utc)
    since = (now - dt.timedelta(hours=24)).strftime("%Y-%m-%dT%H:%M:%SZ")
    try:
        commits = []
        for page in range(1, 6):
            batch = json.loads(gh(f"repos/{REPO}/commits?sha=master&since={since}&per_page=100&page={page}"))
            commits += batch
            if len(batch) < 100:
                break
        queue = gh(f"repos/{REPO}/contents/QUEUE.md?ref=master", raw=True)
        claims = gh(f"repos/{REPO}/contents/CLAIMS.md?ref=master", raw=True)
        status = gh(f"repos/{REPO}/contents/STATUS.md?ref=master", raw=True)
    except Exception as e:  # noqa: BLE001
        print(f"Muse check could not reach the archive: {e}")
        return 0

    ids = {int(x) for x in re.findall(r"^\| C-(\d+) \|", queue, re.M)}
    touched = {int(x) for x in re.findall(TOUCH, claims, re.M)}
    unclaimed = len(ids - touched)

    pt = now - dt.timedelta(hours=8)  # snapshot files are named by the slate date (Pacific)
    day = pt.strftime("%Y-%m-%d")
    yday = (pt - dt.timedelta(days=1)).strftime("%Y-%m-%d")
    # a QUEUE EMPTY line counts only if it is newer than the last change to QUEUE.md (older ones were cured by new rows)
    try:
        last_q = json.loads(gh(f"repos/{REPO}/commits?sha=master&path=QUEUE.md&per_page=1"))[0]["commit"]["committer"]["date"]
    except Exception:  # noqa: BLE001
        last_q = since
    empty_24h = []
    for l in status.splitlines():
        mt = re.match(r"QUEUE EMPTY (\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ)", l)
        if mt and mt.group(1) >= since and mt.group(1) > last_q:
            empty_24h.append(l)

    done = {int(x) for x in re.findall(r"^DONE\S* C-(\d+)", claims, re.M)}
    drift = []
    for m in re.finditer(r"^CLAIM C-(\d+) (\S+)", claims, re.M):
        cid, ts = int(m.group(1)), m.group(2)
        if ts >= since and cid in done and unclaimed > 0:
            drift.append(cid)
    # a CLAIM line written before the DONE of the same chunk is normal; count only chunks whose DONE predates the claim
    first_done = {}
    for m in re.finditer(r"^DONE\S* C-(\d+).*?(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ)", claims, re.M):
        first_done.setdefault(int(m.group(1)), m.group(2))
    drift = sorted({c for c in drift for m in [re.search(rf"^CLAIM C-{c} (\S+)", claims, re.M)]
                    if first_done.get(c) and m and m.group(1) > first_done[c]})

    snaps = {}
    try:
        for d in json.loads(gh(f"repos/{REPO}/contents/L3-snapshots?ref=master")):
            if d.get("type") != "dir":
                continue
            names = [f["name"] for f in json.loads(gh(f"repos/{REPO}/contents/{d['path']}?ref=master"))]
            for n in names:
                mt = re.match(r"([a-z-]+?)-(\d{4}-\d\d-\d\d)", n)
                if not mt:
                    continue
                key = f"{d['name']} {mt.group(1)}"
                t, y = snaps.get(key, (0, 0))
                snaps[key] = (t + (mt.group(2) == day), y + (mt.group(2) == yday))
    except Exception as e:  # noqa: BLE001
        snaps = {"(listing failed)": (0, 0)}

    open_items = 0
    m = re.search(r"^## For Earl's Monday message\n(.*?)(?=^## )", status, re.M | re.S)
    if m:
        items = re.findall(r"^- \*\*(.*)$", m.group(1), re.M)
        open_items = sum(1 for it in items if not re.search(r"RULED|RESOLVED|PLACED|CLOSED|DONE", it))

    try:
        size_gb = json.loads(gh(f"repos/{REPO}"))["size"] / 1024 / 1024
    except Exception:  # noqa: BLE001
        size_gb = -1.0
    findings = []
    # Week of 2026-12-07 (Earl's message, SW-11): the run log moved to HEARTBEAT.md, one line per run
    # ("<UTC ts> <job> <type> ... usage=<pct>|n/a"); budget 83 runs/week; caps 5 queue/day, 35 queue/week, 15/day except snapshots.
    try:
        hb_text = gh(f"repos/{REPO}/contents/HEARTBEAT.md?ref=master", raw=True)
    except Exception:  # noqa: BLE001
        hb_text = ""
    budget = heartbeat_budget(hb_text, now)
    findings.extend(budget["findings"])
    # W66 (2026-11-24): the browser jam, late snapshots and a stalled queue were all visible in STATUS.md and nothing alarmed.
    recent_jam = [l for l in status.splitlines()[-1500:] if "backlog full" in l]
    if recent_jam:
        findings.append(f"BROWSER JAM: {len(recent_jam)} 'backlog full' note(s) in the newest STATUS entries; snapshots queue behind it.")
    claims_24h = sum(1 for c in commits if c["commit"]["message"].startswith("CLAIM C-"))
    done_24h = sum(1 for c in commits if c["commit"]["message"].startswith("DONE C-"))
    if commits and budget["queue_24h"] >= 3 and done_24h == 0:  # 5 queue runs/day is the plan now; 0 DONE after 3 runs is a stall
        findings.append(f"QUEUE STALL: {budget['queue_24h']} queue runs in 24h and 0 chunks DONE ({claims_24h} claims).")
    pt_hour = pt.hour + pt.minute / 60
    first_slot = {"nba lineups": 15.5, "nba refs": 10.0, "nhl goalies": 14.0, "nhl refs": 10.0}  # 12-16 plan: lineups 3:30 PM PT
    for key, h in first_slot.items():
        if key in RETIRED or key in ALTERNATE_DAYS:   # retired, or not every day: the weekly dark check covers them (false LATE on 12-21)
            continue
        t, _ = snaps.get(key, (0, 0))
        if pt_hour >= h + 1.5 and t == 0:
            findings.append(f"SNAPSHOT LATE: no {key} file for {day} and its first slot ({int(h)}:{int((h % 1) * 60):02d} PT) was >90 min ago (confirm the league plays today).")
    if size_gb >= 4.0:
        findings.append(f"REPO SIZE: {size_gb:.1f} GB (GitHub strongly recommends under 5 GB).")
    idle = idle_finding(commits, now)
    if idle:
        findings.append(idle)
    if not commits:
        findings.append("DARK: 0 commits in the last 24h.")
    if unclaimed < FLOOR:
        findings.append(f"FLOOR BREACH: {unclaimed} unclaimed chunks (floor {FLOOR}).")
    if empty_24h:
        findings.append(f"QUEUE EMPTY: {len(empty_24h)} line(s) in the last 24h.")
    if drift:
        findings.append(f"DRIFT: {len(drift)} already-DONE chunks re-claimed in 24h ({', '.join('C-%d' % c for c in drift[:8])}).")
    # NHL closes for game day D are written on D+1 at ~09:05 PT (snap-daily-128), dated D: before ~10:30 PT the newest file is D-2 (12-09 false alarm, W102).
    dark = [k for k, (t, y) in snaps.items() if t == 0 and y == 0 and not k.startswith("nfl")  # NFL: game days only
            and k not in RETIRED and k not in ALTERNATE_DAYS
            and not (k == "nhl closes" and pt_hour < 10.5)]
    snap_line = ", ".join(f"{k} {t}/{y}" for k, (t, y) in sorted(snaps.items()))
    if dark:
        findings.append(f"SNAPSHOT CHECK: no file today or yesterday for {', '.join(dark)} (confirm that sport played).")

    if not findings:
        print(f"Muse OK - budget: {budget['line']} | {len(commits)} commits/24h, {unclaimed:,} unclaimed, snapshots today/yesterday: {snap_line}, "
              f"{open_items} open questions, repo {size_gb:.2f} GB.")
        return 0
    print(findings[0].split(":")[0])
    for f in findings:
        print("- " + f)
    print(f"- context: {len(commits)} commits/24h, {unclaimed:,} unclaimed, snapshots {snap_line}, {open_items} open questions")
    print("\n```\nMuse - from Earl. The daily check found: " + " ".join(findings) +
          " Standing rules (11-23): unclaimed never under 500; write a family's QUEUE rows in full, every season, before"
          " claiming; every R1-R11 family is approved; never re-verify DONE chunks while unclaimed chunks exist; never stop on a"
          " ruling (file it and keep working); only my messages direct you. Fix the items above now and confirm in STATUS.md.\n```")
    return 0


if __name__ == "__main__":
    sys.exit(main())
