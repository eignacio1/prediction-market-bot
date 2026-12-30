#!/usr/bin/env python3
"""Server records to the PRIVATE repo, pulled by GitHub (GG-2197). NOT INSTALLED: deploy/server_backup/README.md, install name ``server_backup_install``.

On the server (the only thing the backup key can run; it reads, never writes, and ignores whatever command the caller typed):
  serve                                  one request on stdin: {"op":"list"} or {"op":"send"} plus one line per file

In the private repo's scheduled job:
  pull    --state DIR --work DIR         fetch what is new, upload it, download it again, compare every sha256, then record it
  test    --state DIR --work DIR         restore an order log and two other files from the uploads into an empty folder and compare
Anywhere with a gh login:
  restore REL --out NEWDIR [--state DIR] one file back
  alarm                                  age of the last complete backup and of the last good restore; exit 1 when either is late

What is copied is decided by scripts/ledger_copy.py: never secrets, symlinks or anything sealed (ledger_copy.is_sealed). What is held
back is counted in every run's log, sealed files with their folder names. A growing file costs only its new bytes:
the server proves the old part is unchanged (sha256) or sends the whole file again, and the earlier version stays in the uploads. Nothing is ever deleted.
The server is read only between 8 PM and 8 AM Pacific; both ends check the clock. Stdlib only.
"""
from __future__ import annotations

import argparse
import contextlib
import gzip
import hashlib
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tarfile
import tempfile
import time
import zlib
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ledger_copy as lc  # noqa: E402

REPO = "eignacio1/prediction-market-data"
FOLDER = "server_backup"                    # in the private repo: files.jsonl (what is held, where) and last_good.json
PACIFIC = ZoneInfo("America/Los_Angeles")
OPEN_H, CLOSE_H = 20, 8                     # 8 PM to 8 AM Pacific
STOP_MARGIN = timedelta(minutes=20)         # start no new batch this close to 8 AM
FRESH_H = 16                                # a complete backup newer than this: nothing to do (the second start of the night)
STALE_H, RESTORE_STALE_D = 48, 9            # daily job, weekly restore test
PACK_MAX = 1_800_000_000                    # one upload; GitHub's limit is under 2 GiB a file
BATCH_BYTES, BATCH_FILES = 3_000_000_000, 4000
MAX_SEGS = 30                               # then the whole file is sent again, so a restore never needs a year of uploads
CHUNK = 1 << 20
FIRST = ("logs/arm_orders/orders.jsonl", "logs/props_arm_orders/orders.jsonl")
SECRET_TEXT = re.compile(rb"PRIVATE KEY-----|\bgh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|\bAKIA[0-9A-Z]{16}\b")


class Failed(Exception):
    pass


def window_open(now: datetime | None = None, margin: timedelta = timedelta(0)) -> bool:
    t = (now or datetime.now(timezone.utc)).astimezone(PACIFIC)
    later = (t.astimezone(timezone.utc) + margin).astimezone(PACIFIC)
    return all(x.hour >= OPEN_H or x.hour < CLOSE_H for x in (t, later))


# --------------------------------------------------------------------------------------------------------------------------- the server
def serve(root: Path, inp, out, now: datetime | None = None) -> int:
    def line(d):
        out.write(json.dumps(d).encode() + b"\n")

    if not window_open(now):
        line({"error": "closed: the server is read only between 8 PM and 8 AM Pacific"})
        return 1
    try:
        op = json.loads(inp.readline(4096)).get("op")
    except (ValueError, AttributeError):
        op = None
    if op == "list":
        n, held, folders = 0, Counter(), Counter()
        for rel, kind, size, mtime_ns in lc.inventory(root):
            if kind == "copy":
                line({"rel": rel, "size": size, "mtime_ns": mtime_ns})
                n += 1
                continue
            held[kind] += 1
            if kind == "sealed":
                folders[os.path.dirname(rel)] += 1
        line({"end": n, "held": held, "sealed_folders": folders})
        return 0
    if op != "send":
        line({"error": "only list and send"})
        return 1
    while True:
        raw = inp.readline(65536)
        if not raw.strip():
            break
        send_one(root, json.loads(raw), out, line)
    line({"end": True})
    out.flush()
    return 0


def send_one(root: Path, want: dict, out, line) -> None:
    rel = str(want["rel"])
    try:
        p = lc.resolve(root, rel)
        end = min(int(want["size"]), p.stat().st_size)
        end = end if want.get("whole") else lc.snapshot_length(p, end)
        f = p.open("rb")
    except (SystemExit, OSError) as e:
        line({"rel": rel, "ok": False, "why": str(e)[:200]})
        return
    with f:
        start, whole, rows = int(want.get("from", 0)), hashlib.sha256(), 0
        if start:
            same = start <= end
            left = start if same else 0
            while left:
                b = f.read(min(CHUNK, left))
                if not b:
                    break
                whole.update(b)
                rows += b.count(b"\n")
                left -= len(b)
            if not same or left or whole.hexdigest() != want.get("prefix_sha256"):
                start, whole, rows = 0, hashlib.sha256(), 0         # rewritten: send all of it
            f.seek(start)
        line({"rel": rel, "ok": True, "from": start})
        z, seg, left, short = zlib.compressobj(6, zlib.DEFLATED, 31), hashlib.sha256(), end - start, False

        def push(b: bytes) -> None:
            if b:
                out.write(struct.pack(">I", len(b)) + b)

        while left:
            b = f.read(min(CHUNK, left))
            if not b:
                short = True                                        # truncated while it was read
                break
            whole.update(b)
            seg.update(b)
            rows += b.count(b"\n")
            left -= len(b)
            push(z.compress(b))
        push(z.flush())
        out.write(struct.pack(">I", 0))
        line({"rel": rel, "bytes": end, "sha256": whole.hexdigest(), "seg_sha256": seg.hexdigest(), "rows": rows if rel.endswith(".jsonl") else None, "short": short})


# ------------------------------------------------------------------------------------------------------------------- what is held, and where
class State:
    """files.jsonl: one line per file, newest version last. A version: {bytes, sha256, rows, size, mtime_ns, utc, segs: [[asset, member, from, to, sha256]]}."""

    def __init__(self, d: Path):
        self.d, self.files = d, {}
        p = d / "files.jsonl"
        if p.exists():
            for row in p.read_text().splitlines():  # ledger-read-ok: our own index, on GitHub's runner, never on the server
                r = json.loads(row)
                self.files[r["rel"]] = r["versions"]
        g = d / "last_good.json"
        self.good = json.loads(g.read_text()) if g.exists() else {}  # ledger-read-ok: one short record

    def save(self) -> None:
        self.d.mkdir(parents=True, exist_ok=True)
        for name, body in (("files.jsonl", "".join(json.dumps({"rel": r, "versions": v}, sort_keys=True) + "\n" for r, v in sorted(self.files.items()))),
                           ("last_good.json", json.dumps(self.good, indent=1, sort_keys=True) + "\n")):
            t = self.d / (name + ".part")
            t.write_text(body)
            os.replace(t, self.d / name)

    def ask(self, x: dict) -> dict | None:
        """The request line for one listed file, or None when nothing changed."""
        v = self.files.get(x["rel"], [None])[-1]
        q = {"rel": x["rel"], "size": x["size"], "from": 0}
        if v and (v["size"], v["mtime_ns"]) == (x["size"], x["mtime_ns"]):
            if v["bytes"] >= v["size"]:
                return None
            q["whole"] = True                                       # it ended in half a line last time and nobody has finished it: take it as it is
        if v and v["bytes"] and len(v["segs"]) < MAX_SEGS:
            q.update({"from": v["bytes"], "prefix_sha256": v["sha256"]})
        return q


class Releases:
    """Uploads on the private repo, one release a month. Tests use a folder instead."""

    def __init__(self, repo: str = REPO, folder: Path | None = None):
        self.repo, self.folder = repo, folder

    def gh(self, *a) -> subprocess.CompletedProcess:
        r = subprocess.run(["gh", *a, "-R", self.repo], capture_output=True, text=True, timeout=2400)
        return r

    @staticmethod
    def tag(asset: str) -> str:
        return "server-" + re.search(r"(\d{4})(\d{2})\d{2}T", asset).expand(r"\1-\2")

    def upload(self, p: Path) -> None:
        if self.folder:
            self.folder.mkdir(parents=True, exist_ok=True)
            if (self.folder / p.name).exists():
                raise Failed(f"{p.name} is already uploaded; uploads are never replaced")
            shutil.copyfile(p, self.folder / p.name)
            return
        t = self.tag(p.name)
        if self.gh("release", "view", t).returncode:
            r = self.gh("release", "create", t, "--title", t, "--notes", "Server records. Index: server_backup/files.jsonl. Restore: scripts/server_backup.py restore")
            if r.returncode:
                raise Failed(f"could not make release {t}: {r.stderr[-200:]}")
        r = self.gh("release", "upload", t, str(p))                 # no --clobber: an upload is never replaced
        if r.returncode:
            raise Failed(f"upload of {p.name} failed: {r.stderr[-200:]}")

    def download(self, asset: str, to: Path) -> Path:
        to.mkdir(parents=True, exist_ok=True)
        if self.folder:
            if not (self.folder / asset).exists():
                raise Failed(f"{asset} is missing from the uploads")
            shutil.copyfile(self.folder / asset, to / asset)
        else:
            r = self.gh("release", "download", self.tag(asset), "-p", asset, "-D", str(to), "--clobber")
            if r.returncode:
                raise Failed(f"could not download {asset}: {r.stderr[-200:]}")
        return to / asset


def file_sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda: f.read(CHUNK), b""):
            h.update(b)
    return h.hexdigest()


# ----------------------------------------------------------------------------------------------------------------------------- the job
def ask_server(cmd: list, lines: list):
    """Start the server side, hand it the request, return the process. The request goes through a file, so a long one cannot block."""
    req = tempfile.TemporaryFile()
    req.write(b"".join(json.dumps(x).encode() + b"\n" for x in lines))
    req.seek(0)
    return subprocess.Popen(cmd, stdin=req, stdout=subprocess.PIPE)


def exactly(f, n: int) -> bytes:
    b = f.read(n)
    if len(b) != n:
        raise Failed("the connection ended early")
    return b


def listing(cmd: list) -> tuple:
    """(files to back up, what the server held back). The sealed rule is applied here again, so an older reader on the server cannot get past it."""
    p = ask_server(cmd, [{"op": "list"}])
    rows = [json.loads(x) for x in p.stdout]
    p.wait()
    if not rows or "error" in rows[-1] or rows[-1].get("end") != len(rows) - 1:
        raise Failed(f"the server's list is not complete: {rows[-1] if rows else 'no answer'}")
    end = rows.pop()
    held, folders = Counter(end.get("held")), Counter(end.get("sealed_folders"))
    for x in rows:
        if lc.is_sealed(x["rel"]):
            held["sealed"] += 1
            folders[os.path.dirname(x["rel"])] += 1
    return [x for x in rows if not lc.is_sealed(x["rel"])], {"reported": "held" in end, "held": dict(held), "sealed_folders": dict(folders)}


def say_held(h: dict) -> None:
    """Counts and folder names only, never a sealed file's name or a byte of it."""
    print(f"HELD BACK, sealed: {h['held'].get('sealed', 0)} files in {len(h['sealed_folders'])} folder(s)")
    for d, n in sorted(h["sealed_folders"].items()):
        print(f"  {n:6d}  {d}/")
    print("not copied, other reasons: " + (", ".join(f"{k} {n}" for k, n in sorted(h["held"].items()) if k != "sealed") or "none"))
    if not h["reported"]:
        print("  the reader on the server is older and did not say what it held back: only the files counted above are known")


def receive(p, d: Path, n: int) -> dict:
    """One file's answer into ``d``; the segment is unpacked and checked as it arrives."""
    head = json.loads(p.stdout.readline() or b'{"error": "the connection ended early"}')
    if "error" in head:
        raise Failed(head["error"])
    if not head["ok"]:
        return head
    part, sha, size, dz, tail, secret = d / f"{n:05d}.gz", hashlib.sha256(), 0, zlib.decompressobj(31), b"", False
    with part.open("wb") as f:
        while True:
            k = struct.unpack(">I", exactly(p.stdout, 4))[0]
            if not k:
                break
            if k > 4 * CHUNK:
                raise Failed("bad frame")
            b = exactly(p.stdout, k)
            f.write(b)
            u = dz.decompress(b)
            sha.update(u)
            size += len(u)
            secret = secret or bool(SECRET_TEXT.search(tail + u))
            tail = u[-200:]
    end = json.loads(p.stdout.readline())
    if end["short"]:
        part.unlink()
        return {"rel": head["rel"], "ok": False, "why": "it got shorter while it was read; tried again next time"}
    if not dz.eof or sha.hexdigest() != end["seg_sha256"] or size != end["bytes"] - head["from"]:
        raise Failed(f"{head['rel']} arrived damaged")
    if secret:
        part.unlink()
        return {"rel": head["rel"], "ok": False, "why": "HELD: looks like it holds a key"}
    return {**end, "ok": True, "from": head["from"], "part": part, "size": size}


def push_state(state: State, note: str, commit: bool) -> None:
    state.save()
    if not commit:
        return
    g = ["git", "-C", str(state.d)]
    subprocess.run([*g, "add", "files.jsonl", "last_good.json"], check=True)
    if subprocess.run([*g, "diff", "--cached", "--quiet"]).returncode:
        subprocess.run([*g, "commit", "-q", "-m", note], check=True)
    for i in range(4):
        if subprocess.run([*g, "push", "-q"]).returncode == 0:
            return
        subprocess.run([*g, "pull", "-q", "--rebase"])
        time.sleep(3 * i)
    raise Failed("the uploads are safe but the index could not be pushed; the next run sends these files again")


def ship(got: list, store: Releases, state: State, work: Path, asked: dict, now: datetime, n: int, commit: bool) -> int:
    """Pack, upload, download again, compare, and only then record. Returns the upload's size."""
    segs = [g for g in got if g["size"]]
    asset, bytes_up = f"server-{now.strftime('%Y%m%dT%H%M%SZ')}-part{n:02d}.tar", 0
    if segs:
        pack = work / asset
        with tarfile.open(pack, "w") as t:
            for g in segs:
                t.add(g["part"], arcname=g["part"].name)
        bytes_up = pack.stat().st_size
        want = file_sha(pack)
        store.upload(pack)
        pack.unlink()
        back = store.download(asset, work / "proof")
        try:
            if file_sha(back) != want:
                raise Failed(f"{asset} came back different; nothing recorded")
        finally:
            back.unlink()
    for g in got:
        q = asked[g["rel"]]
        old = state.files.get(g["rel"], [])
        ver = {"bytes": g["bytes"], "sha256": g["sha256"], "rows": g["rows"], "size": q["size"], "mtime_ns": q["mtime_ns"], "utc": now.isoformat(timespec="seconds"),
               "segs": [[asset, g["part"].name, g["from"], g["bytes"], g["seg_sha256"]]] if g["size"] else []}
        if g["from"]:
            ver["segs"] = old[-1]["segs"] + ver["segs"]
            state.files[g["rel"]] = old[:-1] + [ver]
        elif old and old[-1]["sha256"] == g["sha256"]:              # sent whole, same content: keep one line, the shorter chain
            state.files[g["rel"]] = old[:-1] + [ver]
        else:
            state.files[g["rel"]] = old + [ver]
        g["part"].unlink(missing_ok=True)
    push_state(state, f"Server backup: {len(got)} files, {bytes_up / 1e6:.0f} MB", commit)
    return bytes_up


def pull(cmd: list, state: State, store: Releases, work: Path, commit: bool = False, now: datetime | None = None, clock=lambda: datetime.now(timezone.utc),
         pack_max: int = PACK_MAX) -> int:
    now = now or clock()
    last = state.good.get("last_complete_utc")
    if last and now - datetime.fromisoformat(last) < timedelta(hours=FRESH_H):
        print(f"nothing to do: complete at {last}")
        return 0
    if not window_open(now, STOP_MARGIN):
        print("REFUSED: outside 8 PM to 8 AM Pacific; nothing was read")
        return 1
    if state.files and not listing_ok(state):
        print("REFUSED: the index is damaged")
        return 1
    rows, kept_back = listing(cmd)
    say_held(kept_back)
    asked = {x["rel"]: {**x, "ask": state.ask(x)} for x in rows}
    todo = sorted((x for x in asked.values() if x["ask"]), key=lambda x: (x["rel"] not in FIRST, x["rel"]))
    print(f"{len(rows)} files on the server, {len(todo)} new or changed")
    skipped, up, n, done, late = [], 0, 0, 0, False
    d = work / "in"
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
    while todo and not late:
        batch, size = [], 0
        while todo and len(batch) < BATCH_FILES and (not batch or size + todo[0]["size"] <= BATCH_BYTES):
            size += todo[0]["size"]
            batch.append(todo.pop(0))
        p = ask_server(cmd, [{"op": "send"}] + [x["ask"] for x in batch])
        got, held = [], 0
        try:
            for i in range(len(batch)):
                g = receive(p, d, i)
                if not g["ok"]:
                    skipped.append((g["rel"], g["why"]))
                    continue
                w = g["part"].stat().st_size
                if w > pack_max:
                    raise Failed(f"{g['rel']} is over the size of one upload")
                if got and held + w > pack_max:
                    n += 1
                    up += ship(got, store, state, work, asked, now, n, commit)
                    done, got, held = done + len(got), [], 0
                got.append(g)
                held += w
            if got:
                n += 1
                up += ship(got, store, state, work, asked, now, n, commit)
                done += len(got)
        finally:
            p.stdout.close()
            p.kill() if p.poll() is None else None
            p.wait()
        late = bool(todo) and not window_open(clock(), STOP_MARGIN)
    gone = sorted(set(state.files) - set(asked))
    bad = [x for x in skipped if "not a plain file" not in x[1] and "No such file" not in x[1]]      # rotated away while we read: not a miss
    print(f"recorded {done} files, uploaded {up / 1e6:.1f} MB in {n} part(s), skipped {len(skipped)}, no longer on the server {len(gone)} (all kept here)")
    for rel, why in skipped:
        print(f"  SKIPPED {rel}: {why}")
    if late:
        print("STOPPED for the 8 AM line; the rest goes tonight")
    state.good.update({"last_run_utc": now.isoformat(timespec="seconds"), "files": len(state.files), "skipped": [x[0] for x in bad][:50],
                       "uploaded_bytes_total": state.good.get("uploaded_bytes_total", 0) + up, "gone_from_server": len(gone), "held_back": kept_back})
    if not late and not bad:
        state.good["last_complete_utc"] = now.isoformat(timespec="seconds")
    push_state(state, "Server backup: complete" if not late and not bad else "Server backup: NOT complete", commit)
    return 1 if late or bad else 0


def listing_ok(state: State) -> bool:
    return all(v and all(s[2] < s[3] for s in v[-1]["segs"]) and (not v[-1]["segs"] or v[-1]["segs"][-1][3] == v[-1]["bytes"]) for v in state.files.values())


def restore(rel: str, state: State, store: Releases, out: Path, cache: Path) -> dict:
    """One file from the uploads alone, into a folder that does not hold it yet."""
    if rel not in state.files:
        raise Failed(f"no backup of {rel}")
    v, target = state.files[rel][-1], out / rel
    if target.exists():
        raise Failed(f"{target} exists; a restore goes to a new folder")
    target.parent.mkdir(parents=True, exist_ok=True)
    whole, rows, at = hashlib.sha256(), 0, 0
    part = target.with_name(target.name + ".part")
    with part.open("wb") as o:
        for asset, member, a, b, sha in v["segs"]:
            if a != at:
                raise Failed(f"{rel}: a piece is missing between byte {at} and {a}")
            pack = cache / asset
            if not pack.exists():
                store.download(asset, cache)
            h = hashlib.sha256()
            with tarfile.open(pack) as t, gzip.open(t.extractfile(member)) as z:
                for x in iter(lambda: z.read(CHUNK), b""):
                    h.update(x)
                    whole.update(x)
                    rows += x.count(b"\n")
                    at += len(x)
                    o.write(x)
            if h.hexdigest() != sha or at != b:
                raise Failed(f"{rel}: piece {member} of {asset} does not match")
    if whole.hexdigest() != v["sha256"] or at != v["bytes"] or (v["rows"] is not None and rows != v["rows"]):
        raise Failed(f"{rel}: the restored file does not match what the server sent")
    os.replace(part, target)
    return {"rel": rel, "bytes": at, "rows": v["rows"], "sha256": v["sha256"], "pieces": len(v["segs"]), "path": str(target)}


def restore_test(state: State, store: Releases, work: Path, now: datetime | None = None, commit: bool = False) -> int:
    """An order log every time, plus two files that change from week to week."""
    now = now or datetime.now(timezone.utc)
    names = sorted(r for r, v in state.files.items() if v[-1]["bytes"])
    if not names:
        print("RESTORE FAILED: nothing is held")
        return 1
    k = int(now.timestamp() // 86400)
    pick = list(dict.fromkeys([r for r in FIRST[:1] if r in names] + [names[(k * 7919) % len(names)], names[(k * 104729 + 1) % len(names)]]))
    with tempfile.TemporaryDirectory(dir=work) as t:
        try:
            for rel in pick:
                r = restore(rel, state, store, Path(t) / "out", Path(t) / "cache")
                print(f"RESTORED {rel}: {r['bytes']} bytes, rows {r['rows']}, {r['pieces']} piece(s), sha256 {r['sha256'][:16]} matches the server's")
        except (Failed, OSError, tarfile.TarError, zlib.error, KeyError) as e:
            print(f"RESTORE FAILED: {e}")
            return 1
    state.good.update({"last_restore_utc": now.isoformat(timespec="seconds"), "last_restore_files": pick})
    push_state(state, "Server backup: restore test passed", commit)
    return 0


def judge(good: dict, now: datetime | None = None) -> tuple:
    """(ok, line). Judged on verified results, never on whether the job ran."""
    now = now or datetime.now(timezone.utc)

    def age(k):
        return (now - datetime.fromisoformat(good[k])).total_seconds() / 3600 if good.get(k) else None

    a, r, bad = age("last_complete_utc"), age("last_restore_utc"), []
    if a is None or a > STALE_H:
        bad.append(f"last complete backup {'never' if a is None else f'{a:.0f} h ago'} (limit {STALE_H} h)")
    if r is None or r > RESTORE_STALE_D * 24:
        bad.append(f"last good restore test {'never' if r is None else f'{r / 24:.1f} days ago'} (limit {RESTORE_STALE_D} days)")
    if good.get("skipped"):
        bad.append(f"{len(good['skipped'])} file(s) skipped, first {good['skipped'][0]}")
    if bad:
        return False, "ALARM server backup: " + "; ".join(bad)
    return True, f"OK server backup: complete {a:.0f} h ago, {good.get('files')} files, restore tested {r / 24:.1f} days ago"


def alarm() -> int:
    r = subprocess.run(["gh", "api", f"repos/{REPO}/contents/{FOLDER}/last_good.json", "-H", "Accept: application/vnd.github.raw"], capture_output=True, text=True, timeout=40)
    if r.returncode:
        print("NO SERVER BACKUP: not installed (waits for the operator's yes to server_backup_install), or GitHub could not be read" if "404" in r.stderr + r.stdout
              else f"ALARM server backup: GitHub could not be read ({r.stderr.strip()[-120:]})")
        return 1
    ok, text = judge(json.loads(r.stdout))
    print(text)
    return 0 if ok else 1


def main(argv: list | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("serve", "pull", "test", "restore", "alarm"):
        s = sub.add_parser(name)
        if name == "serve":
            s.add_argument("--root", type=Path, default=lc.ROOT)
        if name in ("pull", "test", "restore"):
            s.add_argument("--state", type=Path, required=name != "restore")
        if name in ("pull", "test"):
            s.add_argument("--work", type=Path, required=True)
            s.add_argument("--commit", action="store_true", help="commit and push the index after every proven upload")
        if name == "pull":
            s.add_argument("--host", required=True, help="ssh host; its key decides what runs there")
        if name == "restore":
            s.add_argument("rel")
            s.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    if a.cmd == "serve":
        with contextlib.suppress(OSError):
            os.nice(10)
        return serve(a.root, sys.stdin.buffer, sys.stdout.buffer)
    if a.cmd == "alarm":
        return alarm()
    store = Releases()
    try:
        if a.cmd == "restore":
            with tempfile.TemporaryDirectory() as t:
                d = a.state
                if d is None:
                    d = Path(t) / "state"
                    d.mkdir()
                    r = subprocess.run(["gh", "api", f"repos/{REPO}/contents/{FOLDER}/files.jsonl", "-H", "Accept: application/vnd.github.raw"], capture_output=True, timeout=120)
                    if r.returncode:
                        raise Failed("the index could not be read from the private repo")
                    (d / "files.jsonl").write_bytes(r.stdout)
                print(json.dumps(restore(a.rel, State(d), store, a.out, Path(t) / "cache")))
            return 0
        a.work.mkdir(parents=True, exist_ok=True)
        state = State(a.state)
        if a.cmd == "test":
            return restore_test(state, store, a.work, commit=a.commit)
        return pull(["ssh", "-T", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=yes", "-o", "ServerAliveInterval=30", a.host], state, store, a.work, commit=a.commit)
    except (Failed, subprocess.SubprocessError, OSError, ValueError, KeyError) as e:
        print(f"FAILED: {type(e).__name__}: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
