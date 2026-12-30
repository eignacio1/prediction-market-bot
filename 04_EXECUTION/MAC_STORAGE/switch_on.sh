#!/bin/bash
# Mac storage switch-on, 2026-12-30 (audit window's script, reviewed by SW-12). Stops at the first problem. Deletes only the throwaway copy it makes itself.
# Turns nothing on that uploads. Does not touch any w185 or w186 copy, the July lock file, or any existing scratch.
set -euo pipefail
MAIN="${MAIN:-$HOME/Documents/Claude/Projects/Prediction Markets}"
OUT="${OUT:-$HOME/Documents/Claude/Projects/mac_storage_block_$(date +%Y%m%d_%H%M).txt}"
exec > >(tee "$OUT") 2>&1
trap 'echo "STOPPED at line $LINENO. Nothing after this line ran. Report: $OUT"' ERR
stop() { echo "STOP: $1"; echo "Report: $OUT"; trap - ERR; exit 1; }
G() { git -c gc.auto=0 -c maintenance.auto=false "$@"; }
free_gb() { df -k "$HOME" | awk 'NR==2 {printf "%d", $4*1024/1e9}'; }
cd "$MAIN"

echo "== 0. Facts only the Mac can give (read-only)"
echo "free: $(free_gb) GB"; [ "$(free_gb)" -ge 13 ] || stop "under 13 GB free"
tmutil listlocalsnapshots / 2>&1 || true
sysctl vm.swapusage 2>&1 || true
du -sh "$HOME/PMBackup" "$HOME/PMOffloadTmp" 2>/dev/null || true
echo "-- snapshot deletions logged between 9:50 PM and 11:20 PM on 12-29"
/usr/bin/log show --start "2026-12-29 21:50:00" --end "2026-12-29 23:20:00" --style compact \
  --predicate 'eventMessage CONTAINS[c] "snapshot" AND (eventMessage CONTAINS[c] "delet" OR eventMessage CONTAINS[c] "thin" OR eventMessage CONTAINS[c] "purge")' 2>&1 | tail -25 || true
G count-objects -vH
ls -la .git/objects/maintenance.lock 2>&1 || true

echo "== 1. Main folder to origin/main, fast-forward only"
[ "$(G branch --show-current)" = main ] || stop "the main folder is not on branch main"
[ -z "$(G status --porcelain --untracked-files=no)" ] || stop "the main folder has uncommitted edits"
G fetch --quiet origin main
G merge --ff-only --quiet origin/main
G log -1 --format='now at %h %cI %s'
[ -f scripts/copies.py ] && [ -f scripts/data_store.py ] || stop "the storage scripts did not arrive"

echo "== 2. Seed the data folder (copies only)"
${SEED:-python3 scripts/data_store.py seed}
python3 scripts/data_store.py status
DATA="$(dirname "$MAIN")/PM-data"
[ ! -e "$DATA/upload_on" ] || stop "uploads are on; they must stay off"
echo "free: $(free_gb) GB"; [ "$(free_gb)" -ge 13 ] || stop "under 13 GB free"

echo "== 3. Launcher and retire step, on one throwaway copy"
LOG="$(mktemp)"
scripts/new_session_worktree.sh storage-proof | tee "$LOG"
WT="$(sed -n 's/^    path   : //p' "$LOG" | head -1)"
case "$WT" in *-storage-proof) ;; *) stop "could not read the throwaway's path" ;; esac
[ -d "$WT" ] || stop "the throwaway was not made"
du -sh "$WT"
python3 scripts/copies.py status
mkdir -p "$WT/logs"; echo '{"proof": 1}' > "$WT/logs/storage_proof.jsonl"
G -C "$WT" check-ignore -q logs/storage_proof.jsonl || stop "the test file is not an ignored file"
WANT="$(shasum -a 256 "$WT/logs/storage_proof.jsonl" | cut -d' ' -f1)"
echo "-- the open-file check: False when nobody is in it, True when somebody is"
python3 - "$WT" <<'PY'
import subprocess, sys, time
from pathlib import Path
sys.path.insert(0, "scripts")
import copies
wt = Path(sys.argv[1]); t = time.time(); free = copies.open_in(wt); s = time.time() - t
p = subprocess.Popen(["sleep", "90"], cwd=wt); time.sleep(1); held = copies.open_in(wt); p.terminate(); p.wait()
print(f"nobody inside: {free} | somebody inside: {held} | {s:.1f} s")
sys.exit(0 if (free, held) == (False, True) else 1)
PY
python3 scripts/copies.py retire "$WT"
[ ! -e "$WT" ] || stop "the throwaway is still there"
SAVED="$DATA/blocks/$(basename "$WT")/files/logs/storage_proof.jsonl"
[ "$(shasum -a 256 "$SAVED" | cut -d' ' -f1)" = "$WANT" ] || stop "the test file was not saved intact"
echo "PROVEN: made, saved, removed."
python3 scripts/copies.py size

echo "== 4. What fills ~/.claude/tmp (read-only: names, sizes and dates; no file is opened)"
python3 - <<'PY'
import collections, os, time
from pathlib import Path
root = Path.home() / ".claude/tmp"; now = time.time()
CACHE = {"__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache", ".hypothesis", "node_modules", ".venv", "venv", "site-packages", ".cache", ".git"}
files, seen = [], set()
for d, ds, fs in os.walk(root):
    ds[:] = [x for x in ds if not os.path.islink(os.path.join(d, x))]
    for f in fs:
        p = os.path.join(d, f)
        try: s = os.lstat(p)
        except OSError: continue
        if s.st_nlink > 1 and (s.st_dev, s.st_ino) in seen: continue
        seen.add((s.st_dev, s.st_ino)); files.append((s.st_blocks * 512, s.st_mtime, os.path.relpath(p, root)))
def show(title, key, n=40):
    c = collections.defaultdict(lambda: [0, 0, 0.0])
    for s, m, p in files:
        a = c[key(s, m, p)]; a[0] += s; a[1] += 1; a[2] = max(a[2], m)
    print(f"-- {title}")
    for k, (s, k2, m) in sorted(c.items(), key=lambda x: -x[1][0])[:n]:
        print(f"{s/1e9:8.3f} GB {k2:8d} files  last {time.strftime('%m-%d %H:%M', time.localtime(m))}  {k}")
part = lambda p: Path(p).parts
is_cache = lambda p: bool(CACHE & set(part(p)[:-1]))
age = lambda m: next((n for d, n in ((1, "under 1 day"), (3, "1-3 days"), (7, "3-7 days"), (14, "7-14 days"), (30, "14-30 days")) if now - m < d * 86400), "over 30 days")
print(f"total {sum(f[0] for f in files)/1e9:.2f} GB, {len(files)} files")
show("by session (first three folders)", lambda s, m, p: "/".join(part(p)[:3]))
show("by top folder inside a session", lambda s, m, p: "/".join(part(p)[2:5]))
show("by age", lambda s, m, p: age(m))
show("by file type", lambda s, m, p: os.path.splitext(p)[1] or "(none)", 25)
show("cache or not", lambda s, m, p: "cache, environment or git store" if is_cache(p) else "NOT a cache")
print("-- 30 largest files that are not a cache")
for s, m, p in sorted((f for f in files if not is_cache(f[2])), reverse=True)[:30]: print(f"{s/1e6:9.1f} MB  {time.strftime('%m-%d', time.localtime(m))}  {p}")
print("-- git folders inside scratch (each may hold commits)")
gits = sorted({p[:p.index('/.git')] for _, _, p in files if "/.git/" in p or p.endswith("/.git")})
print(len(gits)); [print("  ", g) for g in gits[:80]]
PY
echo "free: $(free_gb) GB"
echo "ALL STEPS DONE. Report: $OUT"
