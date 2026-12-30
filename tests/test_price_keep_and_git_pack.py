"""GG-2198: the two parts of the Mac that had no cap. Made-up files and throwaway repos only."""
import gzip
import os
import shutil
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import git_pack  # noqa: E402
import price_keep as pk  # noqa: E402

TODAY = date(2026, 12, 30)


def day(i, kind="prices"):
    return f"{kind}_{TODAY - timedelta(days=i)}.jsonl"


def fill(d, n=30, server=True):
    """The server's shape: days over 14 old are .gz, newer ones plain."""
    d.mkdir(parents=True, exist_ok=True)
    for i in range(n):
        for k in ("prices", "depth"):
            body = f'{{"d": {i}, "k": "{k}"}}\n' * 400
            if i > 14:
                with gzip.open(d / (day(i, k) + ".gz"), "wt") as f:
                    f.write(body)
            else:
                (d / day(i, k)).write_text(body)
    (d / "README.txt").write_text("x")


def everything(d):
    out = {}
    for p in d.iterdir():
        if p.name.startswith(("prices", "depth")):
            out[p.name.replace(".gz", "")] = gzip.open(p, "rb").read() if p.name.endswith(".gz") else p.read_bytes()
    return out


@pytest.mark.skipif(not shutil.which("rsync"), reason="no rsync")
def test_three_weeks_of_syncs_and_trims_lose_no_day_and_stay_small(tmp_path):
    srv, mac = tmp_path / "srv", tmp_path / "mac"
    fill(srv)
    mac.mkdir()

    def sync(today):
        subprocess.run(["rsync", "-a", *pk.rsync_args(mac, today), f"{srv}/", f"{mac}/"], check=True)
        return pk.trim(mac, today)
    assert sync(TODAY)[2] == []
    assert everything(mac) == everything(srv)
    assert sorted(p.name for p in mac.glob("*.jsonl")) == sorted(day(i, k) for i in range(4) for k in ("prices", "depth"))
    n = len(list(mac.iterdir()))
    sync(TODAY)                                                     # a second sync brings nothing back
    assert len(list(mac.iterdir())) == n and pk.missing_days(mac, TODAY) == []


@pytest.mark.skipif(not shutil.which("rsync"), reason="no rsync")
def test_a_mac_asleep_for_nine_days_gets_the_days_it_missed(tmp_path):
    srv, mac = tmp_path / "srv", tmp_path / "mac"
    fill(srv)
    mac.mkdir()
    for p in srv.iterdir():
        if p.name.replace(".gz", "") <= day(9).replace("prices", p.name.split("_")[0]):
            shutil.copy2(p, mac)
    (mac / day(9)).write_text('{"d": 9, "k": "prices"}\n')         # half a day, then the lid was closed
    subprocess.run(["rsync", "-a", *pk.rsync_args(mac, TODAY), f"{srv}/", f"{mac}/"], check=True)
    pk.trim(mac, TODAY)
    assert everything(mac) == everything(srv)


def test_a_twin_that_differs_is_kept(tmp_path):
    (tmp_path / day(20)).write_text("a\n")
    with gzip.open(tmp_path / (day(20) + ".gz"), "wt") as f:
        f.write("b\n")
    n, _, bad = pk.trim(tmp_path, TODAY)
    assert n == 0 and "something else" in bad[0] and (tmp_path / day(20)).read_text() == "a\n"


def test_other_files_and_recent_days_are_never_touched(tmp_path):
    for name in (day(0), day(3), "prices_notes.jsonl", "settle.jsonl"):
        (tmp_path / name).write_text("x\n")
    assert pk.trim(tmp_path, TODAY)[0] == 0


def test_off_means_no_change_to_the_sync(tmp_path, monkeypatch, capsys):
    main = tmp_path / "main"
    fill(main / "exp_output/PRICE_ARCHIVE")
    monkeypatch.setattr(pk.ds, "main_folder", lambda *a: main)
    monkeypatch.setattr(pk.ds, "data_dir", lambda *a: tmp_path / "PM-data")
    before = everything(main / "exp_output/PRICE_ARCHIVE")
    assert pk.main(["args"]) == 0 and capsys.readouterr().out == ""
    assert pk.main(["trim"]) == 0 and "OFF" in capsys.readouterr().out and everything(main / "exp_output/PRICE_ARCHIVE") == before
    import server_backup
    monkeypatch.setattr(server_backup, "alarm", lambda: 1)
    assert pk.main(["on"]) == 1 and not (tmp_path / "PM-data/price_keep_on").exists()


# ------------------------------------------------------------------------------------------------------------------------------ git
def g(d, *a):
    env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}
    return subprocess.run(["git", "-c", "gc.auto=0", *a], cwd=d, check=True, capture_output=True, text=True, env=env).stdout.strip()


@pytest.fixture()
def store(tmp_path):
    """The Mac's shape: loose files, copies with commits only their own log knows, a stash, a removed copy whose commits nothing names."""
    r = tmp_path / "main"
    r.mkdir()
    g(r, "init", "-q", "-b", "main")
    for i in range(20):
        (r / f"f{i % 4}").write_text(f"{i}\n" * 300)
        g(r, "add", ".")
        g(r, "commit", "-qm", str(i))
    ids = {}
    for name in ("live", "gone"):
        w = tmp_path / name
        g(r, "worktree", "add", "-q", "-b", name, str(w))
        (w / "only").write_text(name)
        g(w, "add", ".")
        g(w, "commit", "-qm", "first try")
        ids[name] = g(w, "rev-parse", "HEAD")
        (w / "only").write_text(name + "2")
        g(w, "commit", "-qa", "--amend", "-m", "second try")
        (w / "staged").write_text("staged " + name)
        g(w, "add", "staged")
        ids[name + "-staged"] = g(w, "rev-parse", ":staged")
    (r / "f0").write_text("stashed")
    g(r, "stash")
    ids["stash"] = g(r, "rev-parse", "stash@{0}")
    shutil.rmtree(tmp_path / "gone")
    g(r, "worktree", "prune")                                       # a throwaway repo made by this test
    (r / ".git/objects/maintenance.lock").write_text("")
    return r, ids


def test_packing_loses_no_object_named_or_not(store, capsys):
    r, ids = store
    before = git_pack.objects(r)
    assert git_pack.main(["--repo", str(r), "--pack"]) == 0, capsys.readouterr().out
    out = capsys.readouterr().out
    assert git_pack.objects(r) == before and "is still there; connections: OK" in out
    for name, x in ids.items():
        g(r, "cat-file", "-e", x)
    assert (r / ".git/objects/maintenance.lock").exists()
    n = git_pack.store_mb(r / ".git")[0]
    assert 0 < n < len(before) / 3                                  # only the unnamed ones are still loose


def test_without_pack_nothing_changes_and_a_busy_store_is_left_alone(store, capsys):
    r, _ = store
    n = git_pack.store_mb(r / ".git")
    assert git_pack.main(["--repo", str(r)]) == 0 and git_pack.store_mb(r / ".git") == n
    (r / ".git/index.lock").write_text("")
    assert git_pack.main(["--repo", str(r), "--pack"]) == 1 and git_pack.store_mb(r / ".git") == n


def test_the_dangerous_commands_are_not_in_it():
    code = (ROOT / "scripts/git_pack.py").read_text().split('"""', 2)[2]
    for word in ('"gc"', '"prune"', '"-a"', '"-A"', '"--force"', "prune-packed", "unlink", '"maintenance"'):
        assert word not in code
