#!/usr/bin/env python3
"""One home for data that git does not hold, outside every working copy (Mac storage, operator 2026-12-29).

    python3 scripts/data_store.py path exp_output/NFL_EVENTS/raw/pbp     # where it is on this machine (scripts call find() / path())
    python3 scripts/data_store.py get  exp_output/NFL_EVENTS/raw/pbp     # fetch it from the private data repo, sha256 checked
    python3 scripts/data_store.py adopt <folder or file> <rel>           # COPY data in, sha256 checked; the source is not touched
    python3 scripts/data_store.py seed                                   # the same, for the five old folders code on main reads (safe to repeat)
    python3 scripts/data_store.py status | upload | make-room

Folder: PM-data beside the main project folder (MAC_DATA_DIR overrides).
    store/<rel>                          shared data, at the path it would have in the repo
    blocks/<copy>/files/<rel>            what a finished copy left behind, with MANIFEST.json, tracked_edits.patch, parked.bundle
    proof.jsonl                          one line per file that was uploaded, downloaded again and matched by sha256
Uploads go ONLY to the PRIVATE repo eignacio1/prediction-market-data, never to the bot repo (it is public), and stay off until the
file ``upload_on`` exists in the folder. A local file is removed only when its sha256 matches a proven upload. Capped at 3 GB: when it is
full and nothing is proven, new copies stop (scripts/copies.py). Stdlib only, Python 3.9 or later.
"""
from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ledger_copy import is_sealed  # noqa: E402  the one rule; server_backup.py uses the same

ROOT = Path(__file__).resolve().parents[1]
CAP_BYTES = 3_000_000_000
ASSET_MAX = 1_900_000_000            # a GitHub release file must be under 2 GiB
DATA_REPO = "eignacio1/prediction-market-data"
RELEASE = "session-leftovers"
SEALED = "SEALED-DO-NOT-OPEN-"
SECRET_TEXT = re.compile(rb"PRIVATE KEY-----|\bgh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|\bAKIA[0-9A-Z]{16}\b|\bsk-[A-Za-z0-9_-]{30,}")


# Data that lived only inside an old copy and that code on main reads (SW-12's review, section 3, plus two it missed). ``seed`` COPIES it here once.
SEED = [
    ("20261125T055606Z-w128-3-nfl-playlevel", "exp_output/NFL_EVENTS"),
    ("w800-mlb-board-draws", "12_EXPLORATORY/mlb_engine/w160_3/_cache"),
    ("20261222T224131Z-w171-5-nba-depth-pool", "12_EXPLORATORY/nba_depth_pool/data"),
    ("20261124T011322Z-w125-3-flb", "12_EXPLORATORY/edge_location/h5_flb/data"),
    ("20261219T045247Z-w165-4-big-lock", "12_EXPLORATORY/nba_props_shape/out"),
]


class Stop(Exception):
    pass


def main_folder(root: Path = ROOT) -> Path:
    r = subprocess.run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], cwd=root, capture_output=True, text=True)
    return Path(r.stdout.strip()).parent if r.returncode == 0 and r.stdout.strip() else root


def data_dir(main: Path | None = None) -> Path:
    return Path(os.environ.get("MAC_DATA_DIR") or (main or main_folder()).parent / "PM-data")


def stream_sha(f) -> str:
    h = hashlib.sha256()
    for b in iter(lambda: f.read(1 << 20), b""):
        h.update(b)
    return h.hexdigest()


def sha256(p: Path) -> str:
    if p.is_symlink():
        return hashlib.sha256(os.readlink(p).encode()).hexdigest()
    with p.open("rb") as f:
        return stream_sha(f)


def files_in(d: Path):
    """Every file and symlink under ``d``; links are never followed."""
    for dp, dirs, names in os.walk(d):
        for n in [x for x in dirs if os.path.islink(os.path.join(dp, x))]:
            dirs.remove(n)
            yield Path(dp) / n
        for n in names:
            yield Path(dp) / n


def used(data: Path) -> int:
    return sum(p.lstat().st_size for p in files_in(data)) if data.exists() else 0


# ---------------------------------------------------------------------------------------------------------------- where is it
def places(rel: str, root: Path, main: Path, data: Path, evidence_first: bool = False) -> list:
    out = [root / rel, data / "store" / rel, main / rel]
    out.insert(0 if evidence_first else 3, Path.home() / "PredictionMarketEvidence/data" / rel)
    blocks = data / "blocks"
    if blocks.is_dir():
        done = sorted((b for b in blocks.iterdir() if b.is_dir()), key=lambda b: b.stat().st_mtime, reverse=True)
        out += [f / rel for b in done for f in sorted(b.glob("files*"), reverse=True)]
    return out


def find(rel: str, root: Path = ROOT, main: Path | None = None, data: Path | None = None,
         evidence_first: bool = False) -> Path | None:
    """This copy, the data folder, the main folder, the evidence copy, then what finished copies left. None = not on this machine."""
    main = main or main_folder(root)
    return next((p for p in places(rel, root, main, data or data_dir(main), evidence_first) if p.exists()), None)


def path(rel: str, root: Path = ROOT, evidence_first: bool = False) -> Path:
    """For scripts: the place it is, or the place it belongs (so the error names one folder, never an old copy). ``evidence_first`` keeps a script
    that has always read ~/PredictionMarketEvidence on the same files while that copy exists (the main folder can hold a newer version)."""
    main = main_folder(root)
    return find(rel, root, main, evidence_first=evidence_first) or data_dir(main) / "store" / rel


def gh(*args, **kw) -> subprocess.CompletedProcess:
    return subprocess.run([os.environ.get("COPIES_GH", "gh"), *args], capture_output=True, timeout=kw.pop("timeout", 1800), **kw)


def remote_manifests(data: Path, fetch: bool = True) -> list:
    """The private repo's manifests (cached a day). SEALED ones are skipped: they are never opened."""
    cache = data / ".manifests"
    old = not cache.exists() or datetime.now().timestamp() - cache.stat().st_mtime > 86400
    if fetch and old:
        r = gh("api", f"repos/{DATA_REPO}/contents/manifests", "--jq", ".[].name", timeout=30)
        if r.returncode == 0:
            cache.mkdir(parents=True, exist_ok=True)
            for n in r.stdout.decode().split():
                if n.endswith(".manifest.json") and not n.startswith(SEALED):
                    b = gh("api", f"repos/{DATA_REPO}/contents/manifests/{n}", "-H", "Accept: application/vnd.github.raw", timeout=60)
                    if b.returncode == 0:
                        (cache / n).write_bytes(b.stdout)
            os.utime(cache)
    out = []
    for p in sorted(cache.glob("*.manifest.json")) if cache.exists() else []:
        try:
            out.append(json.loads(p.read_text()))  # ledger-read-ok: an upload manifest on a developer machine, never on the server
        except ValueError:
            continue
    return out


def on_github(rel: str, data: Path, fetch: bool = True) -> list:
    """[(release, asset, file entry)] for a file or everything under a folder."""
    rel = rel.rstrip("/")
    pat = re.compile(rf"(^|/){re.escape(rel)}(/|$)")
    return [(m["release"], m["asset"], f) for m in remote_manifests(data, fetch) for f in m.get("files", [])
            if pat.search(f["path"]) and not is_sealed(f["path"])]


def get(rel: str, data: Path) -> Path:
    rel, hits = rel.rstrip("/"), on_github(rel, data)
    if not hits:
        raise Stop(f"{rel} is not in the private repo's manifests")
    need = sum(h[2]["size"] for h in hits)
    if used(data) + need > CAP_BYTES:
        raise Stop(f"{rel} needs {need / 1e9:.2f} GB and the data folder would pass its {CAP_BYTES / 1e9:.0f} GB cap: make-room first")
    for release, asset in sorted({(r, a) for r, a, _ in hits}):
        with tempfile.TemporaryDirectory(dir=data) as t:
            r = gh("release", "download", release, "-R", DATA_REPO, "-p", asset, "-D", t)
            if r.returncode:
                raise Stop(f"could not download {asset}: {r.stderr.decode()[-200:]}")
            want = {f["path"]: f for rr, a, f in hits if (rr, a) == (release, asset)}
            with tarfile.open(Path(t) / asset) as tar:
                for m in tar:
                    f = want.get(m.name[2:] if m.name.startswith("./") else m.name)
                    if not f or not m.isfile():
                        continue
                    at = f["path"].index(rel) if not f["path"].startswith(rel) else 0
                    dest = data / "store" / f["path"][at:]
                    if ".." in dest.relative_to(data).parts or dest.exists():
                        continue
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    part = dest.with_name(dest.name + ".part")
                    with part.open("wb") as o:
                        shutil.copyfileobj(tar.extractfile(m), o)
                    if sha256(part) != f["sha256"]:
                        part.unlink()
                        raise Stop(f"{f['path']} arrived with the wrong sha256; not kept")
                    os.replace(part, dest)
    return data / "store" / rel


def adopt(src: Path, rel: str, data: Path) -> int:
    """Copy (never move) into store/<rel>; an existing different file is never replaced."""
    src, n = src.resolve(), 0
    todo = [(p, p.relative_to(src).as_posix()) for p in files_in(src)] if src.is_dir() else [(src, "")]
    need = sum(p.lstat().st_size for p, _ in todo)
    if used(data) + need > CAP_BYTES:
        raise Stop(f"{need / 1e9:.2f} GB would take the data folder past its {CAP_BYTES / 1e9:.0f} GB cap")
    for p, sub in todo:
        dest = data / "store" / rel / sub if sub else data / "store" / rel
        if dest.exists():
            if sha256(dest) != sha256(p):
                raise Stop(f"{dest} exists and differs from {p}; nothing replaced")
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        part = dest.with_name(dest.name + ".part")
        shutil.copy2(p, part, follow_symlinks=False)
        if sha256(part) != sha256(p):
            part.unlink()
            raise Stop(f"{p}: the copy does not match")
        os.replace(part, dest)
        n += 1
    return n


# ------------------------------------------------------------------------------------------------------------- upload and prove
class GitHub:
    """The private data repo. Tests pass a stand-in with the same two methods."""

    def put(self, p: Path) -> None:
        r = gh("api", f"repos/{DATA_REPO}", "--jq", ".private")
        if r.returncode or r.stdout.decode().strip() != "true":
            raise Stop(f"{DATA_REPO} could not be confirmed private: nothing uploaded")
        if gh("release", "view", RELEASE, "-R", DATA_REPO).returncode:
            gh("release", "create", RELEASE, "-R", DATA_REPO, "-t", RELEASE, "-n", "What finished working copies left behind (scripts/data_store.py)")
        r = gh("release", "upload", RELEASE, str(p), "-R", DATA_REPO)
        if r.returncode:
            raise Stop(f"upload of {p.name} failed: {r.stderr.decode()[-200:]}")

    def fetch(self, name: str, to: Path) -> Path:
        r = gh("release", "download", RELEASE, "-R", DATA_REPO, "-p", name, "-D", str(to))
        if r.returncode:
            raise Stop(f"could not download {name} to prove it: {r.stderr.decode()[-200:]}")
        return to / name


def proven(data: Path) -> dict:
    p, out = data / "proof.jsonl", {}
    if p.exists():
        for line in p.read_text().splitlines():  # ledger-read-ok: our own upload receipts on a developer machine
            r = json.loads(line)
            out[r["path"]] = r["sha256"]
    return out


def holds_secret(p: Path, rel: str) -> bool:
    sys.path.insert(0, str(ROOT / "scripts"))
    from ledger_copy import classify
    if classify(rel) == "secret":
        return True
    if p.is_symlink():
        return False
    tail = b""
    with p.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            if SECRET_TEXT.search(tail + b):
                return True
            tail = b[-200:]
    return False


def upload(data: Path, remote=None) -> dict:
    """Pack, upload, download again, compare every file, then write the receipts. A failure leaves every local file where it is."""
    if not (data / "upload_on").exists():
        return {"off": True, "proven": 0, "held": [], "failed": []}
    remote, done, out = remote or GitHub(), proven(data), {"off": False, "proven": 0, "held": [], "failed": []}
    for block in sorted(x for x in (data / "blocks").glob("*") if x.is_dir()):
        todo = {}
        for p in files_in(block):
            rel = p.relative_to(data).as_posix()
            s = sha256(p)
            if done.get(rel) == s:
                continue
            if holds_secret(p, p.relative_to(block).as_posix()):
                out["held"].append(rel)
                continue
            todo.setdefault(SEALED if is_sealed(rel) else "", []).append((rel, p, s, p.lstat().st_size))
        for seal, rows in todo.items():
            name = f"{seal}{block.name}-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')}.tar.gz"
            try:
                with tempfile.TemporaryDirectory(dir=data) as t:
                    pack = Path(t) / name
                    with tarfile.open(pack, "w:gz", compresslevel=6) as tar:
                        for rel, p, _, _ in rows:
                            tar.add(p, arcname=rel, recursive=False)
                    if pack.stat().st_size > ASSET_MAX:
                        raise Stop(f"{name} is over GitHub's 2 GiB file limit")
                    remote.put(pack)
                    pack.unlink()
                    back, seen = remote.fetch(name, Path(tempfile.mkdtemp(dir=t))), {}
                    with tarfile.open(back) as tar:
                        for m in tar:
                            seen[m.name] = hashlib.sha256(m.linkname.encode()).hexdigest() if m.issym() else stream_sha(tar.extractfile(m))
                bad = [rel for rel, _, s, _ in rows if seen.get(rel) != s]
                if bad:
                    raise Stop(f"{name}: {len(bad)} file(s) came back different, first {bad[0]}")
            except (Stop, OSError, tarfile.TarError, subprocess.TimeoutExpired) as e:
                out["failed"].append(f"{block.name}: {e}")
                continue
            with (data / "proof.jsonl").open("a") as f:
                for rel, _, s, size in rows:
                    f.write(json.dumps({"path": rel, "sha256": s, "size": size, "release": RELEASE, "asset": name}) + "\n")
            out["proven"] += len(rows)
    return out


def upload_once(data: Path, remote=None) -> dict:
    """One uploader at a time; the result is kept for the next launch to report."""
    with open(data / ".upload.lock", "a+") as f:
        try:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            return {"off": False, "proven": 0, "held": [], "failed": ["another upload is running"]}
        out = upload(data, remote)
        (data / "last_upload.json").write_text(json.dumps({**out, "utc": datetime.now(timezone.utc).isoformat()}))
        return out


def last_upload(data: Path) -> dict:
    p = data / "last_upload.json"
    return json.loads(p.read_text()) if p.exists() else {}  # ledger-read-ok: the last upload's result on a developer machine


def make_room(data: Path, need: int = 0) -> int:
    """Remove local leftovers that are proven on GitHub, oldest copy first, until ``need`` more bytes fit. The manifest stays."""
    done, freed = proven(data), 0
    for block in sorted((x for x in (data / "blocks").glob("*") if x.is_dir()), key=lambda b: b.stat().st_mtime):
        if used(data) + need <= CAP_BYTES:
            break
        for p in list(files_in(block)):
            if p.name != "MANIFEST.json" and done.get(p.relative_to(data).as_posix()) == sha256(p):
                freed += p.lstat().st_size
                p.unlink()
    return freed


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=("path", "get", "adopt", "seed", "status", "upload", "make-room"))
    ap.add_argument("args", nargs="*")
    a = ap.parse_args(argv)
    data = data_dir()
    try:
        if a.cmd == "path":
            print(path(a.args[0]))
        elif a.cmd == "get":
            data.mkdir(parents=True, exist_ok=True)
            print(get(a.args[0], data))
        elif a.cmd == "adopt":
            print(f"copied {adopt(Path(a.args[0]), a.args[1], data)} file(s) into {data / 'store' / a.args[1]}; the source is untouched")
        elif a.cmd == "seed":
            top, missing = main_folder().parent / "PM-worktrees", []
            for copy, rel in SEED:
                if (top / copy / rel).exists():
                    print(f"copied {adopt(top / copy / rel, rel, data)} new file(s): {rel}")
                else:
                    missing.append(f"{copy}/{rel}")
            print("\n".join([f"MISSING, not copied: {x}" for x in missing] + [f"data folder: {used(data) / 1e9:.2f} of {CAP_BYTES / 1e9:.0f} GB. Every source is untouched."]))
            return 1 if missing else 0
        elif a.cmd == "status":
            n = used(data)
            print(f"{data}: {n / 1e9:.2f} of {CAP_BYTES / 1e9:.0f} GB, uploads {'ON' if (data / 'upload_on').exists() else 'OFF'}, {len(proven(data))} files proven")
        elif a.cmd == "upload":
            r = upload_once(data)
            print(json.dumps(r, indent=1))
            return 1 if r["failed"] else 0
        else:
            print(f"freed {make_room(data) / 1e6:.0f} MB")
    except Stop as e:
        print(f"STOP: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
