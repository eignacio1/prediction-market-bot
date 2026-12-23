"""W163.4: the shared big-job lock, and the combo's forecaster-after-fetch order."""
import json
import re
import subprocess
import sys
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCK_SRC = str(ROOT / "src")


def _run(code, lock, env_extra=None):
    import os
    env = {**os.environ, "PM_BIG_LOCK_PATH": str(lock), "PYTHONPATH": LOCK_SRC, **(env_extra or {})}
    return subprocess.run([sys.executable, "-c", textwrap.dedent(code)], capture_output=True, text=True, env=env)


def test_second_process_waits_for_the_first_then_runs(tmp_path):
    lock = tmp_path / "l"
    holder = subprocess.Popen([sys.executable, "-c", "import time;from prediction_market_bot.big_lock import acquire;acquire('a');time.sleep(2)"],
                              env={"PM_BIG_LOCK_PATH": str(lock), "PYTHONPATH": LOCK_SRC, "PATH": "/usr/bin:/bin"})
    import time; time.sleep(0.7)
    r = _run("from prediction_market_bot.big_lock import acquire; print(acquire('b', wait_s=20, poll_s=0.2))", lock)
    holder.wait()
    assert r.stdout.strip() == "waited" and "BIG_LOCK_WAITED" in r.stderr


def test_timeout_runs_anyway_and_says_so(tmp_path):
    lock = tmp_path / "l"
    holder = subprocess.Popen([sys.executable, "-c", "import time;from prediction_market_bot.big_lock import acquire;acquire('a');time.sleep(3)"],
                              env={"PM_BIG_LOCK_PATH": str(lock), "PYTHONPATH": LOCK_SRC, "PATH": "/usr/bin:/bin"})
    import time; time.sleep(0.7)
    r = _run("from prediction_market_bot.big_lock import acquire; print(acquire('b', wait_s=0.6, poll_s=0.2))", lock)
    holder.wait()
    assert r.stdout.strip() == "timeout"
    assert json.loads(r.stderr.strip().splitlines()[-1])["event"] == "BIG_LOCK_TIMEOUT"


def test_off_switch(tmp_path):
    assert _run("from prediction_market_bot.big_lock import acquire; print(acquire('x'))", tmp_path / "l", {"PM_BIG_LOCK": "off"}).stdout.strip() == "off"


def test_big_jobs_take_the_lock_before_their_heavy_imports():
    """The guard sits right after `from __future__`, so a waiting process has imported nothing heavy yet."""
    for f in ("scripts/nba_combo_shadow.py", "scripts/run_nba_engine_props_shadow.py", "scripts/run_nhl_shadow_staked.py",
              "scripts/run_pregame_shadow.py", "src/prediction_market_bot/run_pregame.py",
              "scripts/run_ride_board.py", "scripts/run_nba_player_points_shadow.py", "scripts/run_nba_pregame_shadow.py",
              "scripts/thin_market_depth_capture.py"):
        s = (ROOT / f).read_text()
        fut = s.index("from __future__ import annotations")
        assert 0 < s.index("_big_lock(") - fut < 400, f
        assert not re.search(r"^(import|from)\s+(numpy|pandas|scipy|sklearn)", s[:fut + 400], re.M), f


def test_combo_builds_the_forecaster_after_the_page_fetch():
    s = (ROOT / "scripts" / "nba_combo_shadow.py").read_text()
    main = s[s.index("def main("):s.index("def _run_multigame")]
    assert main.index("fetch_open_combos(") < main.index("make_forecaster(raw, now)") < main.index("price_by_game(combos")


def test_w165_4_timeout_with_no_room_keeps_waiting_then_takes_the_lock(tmp_path):
    """Memory short at the timeout: the waiter does not start beside the holder; it gets the lock when the holder lets go."""
    lock = tmp_path / "l"
    holder = subprocess.Popen([sys.executable, "-c", "import time;from prediction_market_bot.big_lock import acquire;acquire('a');time.sleep(2)"],
                              env={"PM_BIG_LOCK_PATH": str(lock), "PYTHONPATH": LOCK_SRC, "PATH": "/usr/bin:/bin"})
    import time; time.sleep(0.5)
    code = ("import prediction_market_bot.big_lock as b; b._mem_available_mb = lambda: 100.0; "
            "print(b.acquire('b', wait_s=0.6, poll_s=0.2, extra_wait_s=30))")
    r = _run(code, lock)
    holder.wait()
    assert r.stdout.strip() == "waited" and "BIG_LOCK_TIMEOUT" not in r.stderr


def test_w165_4_no_room_gives_up_after_the_extra_wait_and_runs_anyway(tmp_path):
    lock = tmp_path / "l"
    holder = subprocess.Popen([sys.executable, "-c", "import time;from prediction_market_bot.big_lock import acquire;acquire('a');time.sleep(3)"],
                              env={"PM_BIG_LOCK_PATH": str(lock), "PYTHONPATH": LOCK_SRC, "PATH": "/usr/bin:/bin"})
    import time; time.sleep(0.5)
    code = ("import prediction_market_bot.big_lock as b; b._mem_available_mb = lambda: 100.0; "
            "print(b.acquire('b', wait_s=0.4, poll_s=0.1, extra_wait_s=0.6))")
    r = _run(code, lock)
    holder.wait()
    assert r.stdout.strip() == "timeout"
    ev = json.loads(r.stderr.strip().splitlines()[-1])
    assert ev["event"] == "BIG_LOCK_TIMEOUT" and ev["mem_available_mb"] == 100


def test_w165_4_room_at_the_timeout_runs_at_once(tmp_path):
    lock = tmp_path / "l"
    holder = subprocess.Popen([sys.executable, "-c", "import time;from prediction_market_bot.big_lock import acquire;acquire('a');time.sleep(3)"],
                              env={"PM_BIG_LOCK_PATH": str(lock), "PYTHONPATH": LOCK_SRC, "PATH": "/usr/bin:/bin"})
    import time; time.sleep(0.5)
    code = ("import prediction_market_bot.big_lock as b; b._mem_available_mb = lambda: 900.0; "
            "print(b.acquire('b', wait_s=0.4, poll_s=0.1, extra_wait_s=30))")
    r = _run(code, lock)
    holder.wait()
    assert r.stdout.strip() == "timeout"
    assert json.loads(r.stderr.strip().splitlines()[-1])["waited_s"] < 2.0   # did not sit out the extra wait
