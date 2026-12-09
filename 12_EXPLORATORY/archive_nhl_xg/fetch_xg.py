"""W152.3: pull Muse's MoneyPuck game-by-game NHL team chunks at a PINNED archive SHA and reduce them to a small per-team-game table.

Source: eignacio1/sports-intel-archive, `L3-split/nhl/splits/C-<id>[-<situation>].claims.jsonl`, chunks the QUEUE lists as "moneypuck team
game-level" (one chunk = one team-season, five situations). Read-only through the GitHub API (git trees API for the listing, contents API per
file, raw media type). Never a clone, never a write to the archive. Each downloaded file is verified against its git blob SHA from the tree
before it is parsed, then deleted: only the reduced table is kept.
MoneyPuck data: free for non-commercial use, credit MoneyPuck.com (research use here; credited in RESULT.md).

usage (GH_TOKEN set; nothing but the outputs below is written): python3 -I fetch_xg.py table <season e.g. 2025-26>   -> xg_team_games_<season>.csv.gz + SOURCES_<season>.json
       python3 -I fetch_xg.py coverage                                     -> coverage.json (listing for all seasons; one chunk per season parsed)
"""
from __future__ import annotations

import collections
import csv
import gzip
import hashlib
import json
import os
import re
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from _fence import safe_out  # noqa: E402

REPO = "eignacio1/sports-intel-archive"
PIN = "feab5346af580ae17496c4a6e9a62b2bb75bca74"  # archive HEAD when this block ran (2026-12-08T05:00Z)
FOLDER = "L3-split/nhl/splits/"
SITUATIONS = ("all", "5on5")
METRICS = ("goalsFor", "goalsAgainst", "xGoalsFor", "xGoalsAgainst", "highDangerxGoalsFor", "highDangerxGoalsAgainst",
           "shotAttemptsFor", "shotAttemptsAgainst", "iceTime")
CLAIM = re.compile(r"game (\d+) vs ([\w.]+) \((HOME|AWAY), (\d{8})\), situation=(\w+)")
QUEUE_ROW = re.compile(r"\| C-(\d+) \| NHL \| moneypuck team game-level \| Team=([\w.]+) \| (\S+) \|")


def _token() -> str:
    tok = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not tok:
        raise SystemExit("set GH_TOKEN (read access to the archive); nothing is written without it")
    return tok


def api(path: str, raw: bool = False) -> bytes:
    """One GET on the GitHub API (contents API raw media type, or JSON). Held in memory: the largest chunk file is under 100 MB."""
    req = urllib.request.Request("https://api.github.com/" + path, headers={
        "Authorization": "Bearer " + _token(), "User-Agent": "research-client",
        "Accept": "application/vnd.github.raw" if raw else "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        return r.read()


def gh_raw(path: str) -> bytes:
    return api(f"repos/{REPO}/contents/{path}?ref={PIN}", raw=True)


def git_blob_sha(data: bytes) -> str:
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def listing():
    """(tree: {path: (size, blob_sha)} for the split folder, queue: {chunk id: (team, season)}) at the pinned SHA."""
    t = json.loads(api(f"repos/{REPO}/git/trees/{PIN}?recursive=1"))
    if t.get("truncated"):
        raise SystemExit("tree truncated: cannot list the archive safely")
    tree = {x["path"]: (x.get("size") or 0, x["sha"]) for x in t["tree"] if x["type"] == "blob" and x["path"].startswith(FOLDER)}
    queue = {}
    for line in gh_raw("QUEUE.md").decode().splitlines():
        m = QUEUE_ROW.match(line)
        if m:
            queue[int(m.group(1))] = (m.group(2), m.group(3))
    return tree, queue


def chunk_files(tree: dict, cid: int, want=SITUATIONS) -> list:
    """Files holding situations in `want` for a chunk: the per-situation files if split, else the single monolith."""
    mono = f"{FOLDER}C-{cid}.claims.jsonl"
    if mono in tree:
        return [mono]
    return [p for s in want for p in (f"{FOLDER}C-{cid}-{s}.claims.jsonl",) if p in tree]


def parse(data: bytes, team: str) -> dict:
    """{(game_id, situation): {date, ha, opp, team, <metric>: value}} for the wanted situations; every metric a number or the row is dropped."""
    out: dict = {}
    for line in data.decode().splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        m = CLAIM.search(r.get("claim", ""))
        if not m:
            raise ValueError(f"unparseable claim in chunk of {team}: {r.get('claim', '')[:80]}")
        gid, opp, ha, date, sit = m.groups()
        if sit not in SITUATIONS or r["team"] != team:
            continue
        name = r["metric"].split(" (")[0]
        if name not in METRICS:
            continue
        d = out.setdefault((gid, sit), {"game_id": gid, "date": date, "ha": ha, "opp": opp, "team": team, "situation": sit})
        d[name] = r["value"]
    return out


def table(season: str) -> None:
    tree, queue = listing()
    chunks = sorted(c for c, (_, s) in queue.items() if s == season)
    rows, sources = [], []
    for cid in chunks:
        team = queue[cid][0]
        for p in chunk_files(tree, cid):
            data = gh_raw(p)
            sha = git_blob_sha(data)
            ok = sha == tree[p][1] and len(data) == tree[p][0]
            sources.append({"chunk": cid, "team": team, "path": p, "bytes": tree[p][0], "git_blob_sha": tree[p][1], "verified": ok})
            if not ok:
                raise SystemExit(f"blob sha mismatch for {p}")
            got = parse(data, team)
            del data
            for k, d in got.items():
                if any(m not in d for m in METRICS):
                    raise SystemExit(f"missing metric in {p} {k}")
                rows.append(d)
            print(cid, team, len(got), flush=True)
    rows.sort(key=lambda d: (d["date"], d["game_id"], d["team"], d["situation"]))
    cols = ["game_id", "date", "team", "opp", "ha", "situation"] + list(METRICS)
    with gzip.open(safe_out(os.path.join(HERE, f"xg_team_games_{season}.csv.gz")), "wt", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(cols)
        for d in rows:
            w.writerow([d[c] for c in cols])
    json.dump({"archive": REPO, "pinned_sha": PIN, "season": season, "files": sources, "rows": len(rows)},
              open(safe_out(os.path.join(HERE, f"SOURCES_{season}.json")), "w"), indent=1)
    print("rows", len(rows))


def coverage() -> None:
    tree, queue = listing()
    seasons = collections.defaultdict(list)
    for cid, (team, s) in sorted(queue.items()):
        seasons[s].append((cid, team))
    out = {"pinned_sha": PIN, "seasons": {}}
    for s in sorted(seasons):
        cids = seasons[s]
        present = [(c, t) for c, t in cids if chunk_files(tree, c, SITUATIONS)]
        full = [(c, t) for c, t in cids if f"{FOLDER}C-{c}.claims.jsonl" in tree or all(f"{FOLDER}C-{c}-{x}.claims.jsonl" in tree for x in ("all", "5on4", "5on5", "4on5", "other"))]
        c0, t0 = present[0]
        files = chunk_files(tree, c0, ("all",))
        data = gh_raw(files[0])
        ok = git_blob_sha(data) == tree[files[0]][1]
        got = parse(data, t0)
        del data
        ds = sorted({d["date"] for d in got.values()})
        out["seasons"][s] = {"queue_chunks": len(cids), "chunks_with_files": len(present), "chunks_all_five_situations": len(full),
                             "teams": sorted(t for _, t in present), "sample_chunk": c0, "sample_team": t0, "sample_blob_verified": ok,
                             "sample_games": len({d["game_id"] for d in got.values()}), "sample_first_date": ds[0], "sample_last_date": ds[-1],
                             "sample_all_rows_have_date_and_game_id": all(d["date"] and d["game_id"] for d in got.values())}
        print(s, out["seasons"][s]["chunks_with_files"], out["seasons"][s]["sample_games"], ds[0], ds[-1], flush=True)
    json.dump(out, open(safe_out(os.path.join(HERE, "coverage.json")), "w"), indent=1)


if __name__ == "__main__":
    if sys.argv[1] == "table":
        table(sys.argv[2])
    else:
        coverage()
