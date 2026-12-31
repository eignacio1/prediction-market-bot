"""W188.1: late news moves both prices. The first price's late pass is unchanged; with PM_BOARD_SECOND_PRICE on, the second is redone from the
same news cut, priced off the same quote list at the same row time, and its failure never touches the first. No network."""
import json
import os
import sys
import types
from datetime import datetime, timezone
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import run_board_engines as E  # noqa: E402
import run_nhl_late_reprice as H  # noqa: E402
from prediction_market_bot.board_draws import store  # noqa: E402
from prediction_market_bot.nhl_engine import frozen as F  # noqa: E402
from tests import test_w177_1_who_plays as N  # noqa: E402
from tests.test_w160_4a_nhl_player_layer import FIT, _row  # noqa: E402

LATE_NHL_NOW = "2026-12-19T22:30:00+00:00"
HKEY = "nhl:26DEC19NYRTOR"


def _arg(cmd, flag):
    return cmd[cmd.index(flag) + 1] if flag in cmd else None


class Server:
    """Stands in for the step processes: the pricing child runs the real reprice under the child's own environment; quotes and the challenger
    write what the real ones would (a row a game, stamped --now or the clock)."""

    def __init__(self, sport, child, fail=()):
        self.sport, self.child, self.fail, self.calls = sport, child, fail, []

    def __call__(self, cmd, **kw):
        step, script, args = cmd[cmd.index("--child") + 1], cmd[cmd.index("--child") + 2], cmd[cmd.index("--child") + 3:]
        self.calls.append((step, Path(script).name, args, dict(kw["env"])))
        if step in self.fail:
            return types.SimpleNamespace(returncode=137, stdout="", stderr="Killed")
        out = {"event": "BOARD_STEP"}
        if step.startswith("produce"):
            keep = dict(os.environ)
            os.environ.clear()
            os.environ.update(kw["env"])
            try:
                out["games"] = self.child(_arg(args, "--draws-root"), _arg(args, "--now"))
            finally:
                os.environ.clear()
                os.environ.update(keep)
        elif step.startswith("challenge"):
            view = Path(_arg(args, "--draws-root"), self.sport)
            games = sorted(p.stem for p in view.glob("*.npz"))
            ts = _arg(args, "--now") or "2026-12-19T22:30:05+00:00"
            if _arg(args, "--save-markets"):
                Path(_arg(args, "--save-markets")).write_text(json.dumps(games))
            if _arg(args, "--markets"):
                assert json.loads(Path(_arg(args, "--markets")).read_text()) == games      # the first's own list, still on disk
            out_path = Path(_arg(args, "--out"))
            with out_path.open("a") as fh:
                fh.writelines(json.dumps({"ts": ts, "game": g}) + "\n" for g in games)
            out["rows"] = len(games)
        return types.SimpleNamespace(returncode=0, stdout=json.dumps(out) + "\n", stderr="")


def rows(path):
    return [json.loads(x) for x in Path(path).read_text().splitlines()] if Path(path).exists() else []


def paths(tmp_path):
    a = types.SimpleNamespace(first=tmp_path / "draws", second=tmp_path / "draws2", led=tmp_path / "first.jsonl", led2=tmp_path / "second.jsonl")
    a.args = ["--draws-root", str(a.first), "--second-root", str(a.second), "--ledger", str(a.led), "--second-ledger", str(a.led2),
              "--quote-root", str(tmp_path / "quotes")]
    return a


# ---- hockey: a goalie changes -------------------------------------------------------------------------------------------------------
def hockey_root(root: Path, seed: int):
    """One game's draws and saved inputs, priced with no goalie named. ``seed`` stands for a second price built differently."""
    rec = {"game_key": HKEY, "away": "NYR", "home": "TOR", "tip": "2099-01-01T00:00:00+00:00", "as_of": "2026-12-19T14:30:00+00:00",
           "features_as_of": "2026-12-19T12:00:00+00:00", "row": {k: float(v) for k, v in _row().iloc[0].items()}, "n": 20000, "seed": seed,
           "gsax_by_goalie": {"Good Goalie": 0.9, "Bad Goalie": -0.9}, "period_shares": [0.3, 0.33, 0.37], "period_shares_source": "test",
           "fit_id": "test-fit", "snapshot_key": "TOR-NYR-2026-12-19", "joint_version": "base", "season": 20262027, "seasons": [20262027],
           "team_ids": {"home": 10, "away": 3}, "store_root": str(root), "switches": {}, "goalies": [None, None], "pending": False}
    g = H.rebuild(rec, [], H._t(rec["as_of"]), types.SimpleNamespace(fit=FIT))
    store.save(str(root), g)
    (root / "nhl" / "26DEC19NYRTOR.inputs.json").write_text(json.dumps(rec))


def muse(tmp_path):
    d = tmp_path / "muse"
    d.mkdir()
    (d / "goalies-2026-12-19.jsonl").write_text(json.dumps(
        {"game_id": "TOR-NYR-2026-12-19", "home_goalie": "Bad Goalie", "away_goalie": "Good Goalie", "home_confirmed": True,
         "away_confirmed": True, "snapshot_at_utc": "2026-12-19T22:00:00Z"}) + "\n")
    return d


def run_hockey(tmp_path, monkeypatch, second, fail=()):
    monkeypatch.setenv(H.SWITCH, "on")
    if second:
        monkeypatch.setenv(E.SECOND_SWITCH, "on")
    else:
        monkeypatch.delenv(E.SECOND_SWITCH, raising=False)
    monkeypatch.setattr(F, "load_frozen", lambda *_a, **_k: types.SimpleNamespace(fit=FIT, fit_id="test-fit"))
    a = paths(tmp_path)
    hockey_root(a.first, seed=7)
    hockey_root(a.second, seed=1007)
    m = muse(tmp_path)
    server = Server("nhl", lambda root, now: H.reprice(root, H._t(now) if now else datetime.now(timezone.utc), str(m)), fail)
    code = H.main([*a.args, "--muse-dir", str(m), "--now", LATE_NHL_NOW], runner=server)
    return a, server, code


def home_win(root):
    g = store.load(str(root), HKEY)
    return float((g.home > g.away).mean())


def test_hockey_one_goalie_moves_both_prices(tmp_path, monkeypatch, capsys):
    a, server, code = run_hockey(tmp_path, monkeypatch, second=True)
    assert code == 0
    assert [c[0] for c in server.calls] == ["produce", "quotes", "challenge", "produce2", "challenge2"]
    before = tmp_path / "before"
    for root, seed in ((a.first, 7), (a.second, 1007)):
        hockey_root(before / str(seed), seed)
        assert home_win(root) < home_win(before / str(seed)) - 0.02          # the home side drew the bad goalie: both prices fall
    assert _arg(server.calls[0][2], "--now") == _arg(server.calls[3][2], "--now") == LATE_NHL_NOW
    first, second = rows(a.led), rows(a.led2)
    assert [r["ts"] for r in first] == [r["ts"] for r in second] and len(first) == 1    # one pair, one row time
    env2 = server.calls[3][3]
    assert env2["PM_NHL_ENDGAME"] == "on" and _arg(server.calls[4][2], "--switches")    # its own switches, from the switch file
    log = json.loads(capsys.readouterr().out.strip().splitlines()[-1])
    assert log["second"]["status"] == "ok" and log["second"]["rows"] == 1


def test_hockey_off_runs_what_it_ran_before(tmp_path, monkeypatch, capsys):
    a, server, code = run_hockey(tmp_path, monkeypatch, second=False)
    assert code == 0 and [c[0] for c in server.calls] == ["produce", "quotes", "challenge"]
    flat = [x for c in server.calls for x in c[2]]
    assert "--now" not in flat and "--save-markets" not in flat
    assert not rows(a.led2) and "second" not in json.loads(capsys.readouterr().out.strip().splitlines()[-1])


@pytest.mark.parametrize("fail", ["produce2", "challenge2"])
def test_a_second_price_that_does_not_fit_leaves_the_first(tmp_path, monkeypatch, capsys, fail):
    a, server, code = run_hockey(tmp_path, monkeypatch, second=True, fail=(fail,))
    log = json.loads(capsys.readouterr().out.strip().splitlines()[-1])
    assert code == 0 and log["rows"] == 1 and len(rows(a.led)) == 1 and not rows(a.led2)
    assert log["second"]["status"] == "failed:killed_memory_max"
    assert json.loads((a.first / "nhl" / "26DEC19NYRTOR.inputs.json").read_text())["pending"] is False


def test_the_second_runs_under_its_own_memory_caps(monkeypatch):
    monkeypatch.setattr(E.shutil, "which", lambda _n: "/usr/bin/systemd-run")
    for step, cap in (("produce2", "300M"), ("challenge2", "200M")):
        assert f"MemoryMax={cap}" in E.step_command(step, "s.py", [])


# ---- basketball: a star is ruled out ----------------------------------------------------------------------------------------------------
def test_basketball_one_report_moves_both_prices(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("PM_NBA_WHO_PLAYS", "on")
    monkeypatch.setenv(E.SECOND_SWITCH, "on")
    official = {}
    src = N._source(tmp_path, monkeypatch, official)
    a = paths(tmp_path)
    N._produce(src, a.first, N.MORNING)
    N._produce(src, a.second, N.MORNING)
    late = N._late()
    official["BOS Playera"] = "Out"
    monkeypatch.setattr(N.WP, "news", lambda rec, snaps, now: {"official": dict(official), "official_at": now,
                                                               "lineup": {"home": None, "away": None}, "lineup_at": None})
    old = {r: store.load(str(r), N.GAME.game_key) for r in (a.first, a.second)}
    server = Server("nba", lambda root, now: late.reprice(root, N.EVENING if now is None else datetime.fromisoformat(now), snaps=object()))
    assert late.main([*a.args, "--now", N.EVENING.isoformat()], runner=server) == 0
    assert [c[0] for c in server.calls] == ["produce", "quotes", "challenge", "produce2", "challenge2"]
    for r, was in old.items():
        new = store.load(str(r), N.GAME.game_key)
        assert new.home.mean() - new.away.mean() != was.home.mean() - was.away.mean()
        assert "bos playera" in str(new.inputs_stamp["who_out"])
    assert [x["ts"] for x in rows(a.led)] == [x["ts"] for x in rows(a.led2)] and len(rows(a.led2)) == 1
    assert server.calls[3][3]["PM_NBA_TOTAL_V2"] == "on" and server.calls[0][3].get("PM_NBA_TOTAL_V2") != "on"
