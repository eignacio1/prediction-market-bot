"""W184.2: a second board price beside the first, behind PM_BOARD_SECOND_PRICE (default OFF). No network, no box inputs."""
from __future__ import annotations

import json
import os
import sys
import types
from dataclasses import replace
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests"), str(ROOT / "scripts"), str(ROOT / "src")]

import run_board_engines as R  # noqa: E402

from prediction_market_bot.board_draws import store  # noqa: E402
from prediction_market_bot.board_draws.price import GameDraws  # noqa: E402
from prediction_market_bot.decision_trees import line_answers as LA  # noqa: E402

AS_OF = "2026-12-28T11:00:00Z"


class Fake:
    """Stands in for subprocess.run; every step succeeds and the call is kept."""

    def __init__(self, fail=()):
        self.calls, self.fail = [], set(fail)

    def __call__(self, cmd, **kw):
        i = cmd.index("--child")
        step, args = cmd[i + 1], cmd[i + 3:]
        self.calls.append((step, args, kw["env"]))
        lines = []
        if step.startswith("produce"):
            lines.append({"event": "BOARD_DRAWS_PRODUCE", "as_of": AS_OF, "written": 2, "games": 2, "slate_dates": ["26DEC28"], "skipped": {}})
        if step.startswith("challenge"):
            with open(args[args.index("--out") + 1], "a") as f:
                f.write(json.dumps({"ts": "2026-12-28T11:01:00Z"}) + "\n")
            lines.append({"event": "BOARD_CHALLENGER_RUN", "rows": 4, "engine_priced": 4, "anchored": 2})
        lines.append({"event": "BOARD_ENGINES_PEAK", "peak_mb": 100.0})
        return types.SimpleNamespace(returncode=1 if step in self.fail else 0, stdout="\n".join(map(json.dumps, lines)) + "\n", stderr="")


def _go(tmp_path, monkeypatch, capsys, switch, **kw):
    monkeypatch.setenv(R.SECOND_SWITCH, switch or "off")     # an explicit value beats any default step_env may carry
    fake = Fake(**kw)
    R.main(["--log", str(tmp_path / "RUNS.jsonl"), "--draws-root", str(tmp_path / "d"), "--ledger", str(tmp_path / "l.jsonl"),
            "--second-root", str(tmp_path / "d2"), "--second-ledger", str(tmp_path / "l2.jsonl")], runner=fake)
    return fake, json.loads(capsys.readouterr().out.strip().splitlines()[-1])


def test_a_list_turns_on_only_those_sports_and_the_default_is_none(tmp_path, monkeypatch, capsys):
    fake, summary = _go(tmp_path, monkeypatch, capsys, "nhl")
    assert list(summary["second"]) == ["nhl"] and sum(s.endswith("2") for s, _, _ in fake.calls) == 2
    monkeypatch.delenv(R.SECOND_SWITCH, raising=False)
    assert R.second_sports({R.SECOND_SWITCH: "nhl, nfl"}, ["nba", "nfl", "nhl"]) == ["nfl", "nhl"] and R.second_sports(R.step_env({}), ["nba"]) == []
    assert R.second_sports({R.SECOND_SWITCH: "on"}, ["nba", "nfl"]) == ["nba", "nfl"] and R.second_sports({}, ["nba"]) == []


def test_off_runs_no_second_pass_and_passes_no_bundle_switch(tmp_path, monkeypatch, capsys):
    fake, summary = _go(tmp_path, monkeypatch, capsys, None)
    assert not [s for s, _, _ in fake.calls if s.endswith("2")] and "second" not in summary
    assert all("--switches" not in args and "--save-markets" not in args and "--markets" not in args for _, args, _ in fake.calls)
    assert not any("PM_NBA_TOTAL_V2" in env or "PM_NHL_ENDGAME" in env for _, _, env in fake.calls if "PM_NBA_TOTAL_V2" not in os.environ)


def test_on_adds_a_second_pass_after_every_first_pass(tmp_path, monkeypatch, capsys):
    fake, summary = _go(tmp_path, monkeypatch, capsys, "on")
    steps = [s for s, _, _ in fake.calls]
    assert max(i for i, s in enumerate(steps) if s in ("produce", "challenge")) < steps.index("produce2")
    assert summary["second"] == {"nfl": "ok", "nba": "ok", "nhl": "ok"}
    saved = [args[args.index("--save-markets") + 1] for s, args, _ in fake.calls if s == "challenge"]
    read = [args[args.index("--markets") + 1] for s, args, _ in fake.calls if s == "challenge2"]
    assert read == saved and len(set(saved)) == 3                            # each sport's second price reads its own first pass's market list
    for step, args, env in fake.calls:
        if step not in ("produce2", "challenge2"):
            assert "--switches" not in args
            continue
        sport = args[args.index("--sport") + 1]
        named = args[args.index("--switches") + 1]
        want = R.second_env({}, sport)[0]                                    # the runner read the file
        assert want and all(env[k] == v for k, v in want.items()) and all(f"{k}={v}" in named for k, v in want.items())
        assert not [k for k in want if k.startswith("PM_") and not k.startswith(("PM_BOARD_", f"PM_{sport.upper()}_"))]
        if step == "produce2":
            assert args[args.index("--root") + 1] == str(tmp_path / "d2") and args[args.index("--as-of") + 1] == AS_OF
        else:
            assert args[args.index("--out") + 1] == str(tmp_path / "l2.jsonl")
            assert args[args.index("--now") + 1] == "2026-12-28T11:01:00Z"
    assert len((tmp_path / "l.jsonl").read_text().splitlines()) == 3


def test_a_failed_second_pass_leaves_the_first_result(tmp_path, monkeypatch, capsys):
    _, summary = _go(tmp_path, monkeypatch, capsys, "on", fail=("produce2",))
    assert set(summary["sports"].values()) == {"ok"} and set(summary["second"].values()) == {"failed"}


def test_env_wins_over_the_file_so_one_line_turns_a_switch_back(tmp_path):
    f = tmp_path / "b.env"
    f.write_text("# c\nPM_NBA_TOTAL_V2=on   # why\nPM_NHL_ENDGAME=on\n")
    env, named = R.second_env({"PM_NBA_TOTAL_V2": "off"}, "nba", f)
    assert env == {"PM_NBA_TOTAL_V2": "off"} and named == ""


def test_the_file_holds_only_values_its_readers_accept():
    lines = R.switch_lines()
    assert lines["PM_NHL_PLAYER_DRAWS"] == lines["PM_NHL_PLAYER_USAGE"] == "1"       # these two readers compare with "1"
    assert lines["PM_NHL_ENDGAME"] == "on"


def _game(n=50):
    z = np.arange(n)
    return GameDraws(z, z, {}, {}, 1, "m", "nba", "26DEC28AAABBB", AS_OF, {})


def test_choices_read_the_second_price_only_when_on_and_not_stale(tmp_path, monkeypatch):
    monkeypatch.setattr(LA, "DRAWS", tmp_path / "d")
    monkeypatch.setattr(LA, "SECOND_DRAWS", tmp_path / "d2")
    g = _game()
    first = Path(store.save(str(tmp_path / "d"), g))
    second = Path(store.save(str(tmp_path / "d2"), replace(g, inputs_stamp={"bundle_switches": "A=on"}, n=None)))
    key = "nba:26DEC28AAABBB"
    monkeypatch.delenv(LA.LEAD_SWITCH, raising=False)
    assert LA._default_root(key) == LA.DRAWS
    monkeypatch.setenv(R.SECOND_SWITCH, "on")
    assert LA._default_root(key) == LA.DRAWS                                 # W188.1: running the second price alone changes no choice
    monkeypatch.setenv(LA.LEAD_SWITCH, "on")
    assert LA._default_root(key) == LA.SECOND_DRAWS
    monkeypatch.setenv(LA.LEAD_SWITCH, "nhl,nfl")
    assert LA._default_root(key) == LA.DRAWS                                 # a list without this sport
    monkeypatch.setenv(LA.LEAD_SWITCH, "nba,nhl")
    assert LA._default_root(key) == LA.SECOND_DRAWS
    assert store.load(str(LA._default_root(key)), key).inputs_stamp["bundle_switches"] == "A=on"
    os.utime(second, (first.stat().st_mtime - 60,) * 2)                      # yesterday's second price never stands in for today's
    assert LA._default_root(key) == LA.DRAWS


def test_every_saved_game_of_the_second_pass_names_its_switches(tmp_path):
    import board_draws_produce as BDP
    from test_w168_1_board_engines import AS_OF as WHEN, TIP, NflSource

    from prediction_market_bot.board_draws import producers as P

    game = P.parse_game("nfl", "26DEC20ATLMIN", TIP)
    for root, switches in (("first", ""), ("second", "PM_NFL_TEAM_FOLLOW=on")):
        old, BDP.slate = BDP.slate, lambda *a, **k: [game]
        try:
            out = BDP.run("nfl", WHEN, [], NflSource(), str(tmp_path / root), n_draws=500, switches=switches)
        finally:
            BDP.slate = old
        assert out["written"] == 1, out
    first, second = (store.load(str(tmp_path / r), "nfl:26DEC20ATLMIN") for r in ("first", "second"))
    assert "bundle_switches" not in first.inputs_stamp and second.inputs_stamp["bundle_switches"] == "PM_NFL_TEAM_FOLLOW=on"
    assert np.array_equal(first.home, second.home) and first.n == second.n == 500


def test_every_row_of_the_second_pass_names_its_switches(tmp_path, monkeypatch):
    import run_board_challenger as RBC
    from test_w160_1_board_challenger import EV_SUF, C, _draws, _row

    b = _draws()
    store.save(str(tmp_path), GameDraws(b.home, b.away, b.players, {}, 3, "m", "nba", EV_SUF, AS_OF, {}))
    ledger = tmp_path / "rows.jsonl"
    ledger.write_text("\n".join(json.dumps(_row(f"KXNBATOTAL-{EV_SUF}-{k}")) for k in (220, 230)) + "\n")
    monkeypatch.setenv(C.SWITCH, "on")
    args = ["--rows", str(ledger), "--draws-root", str(tmp_path), "--no-anchor", "--now", AS_OF]
    for name, extra in (("a", []), ("b", ["--switches", "PM_NBA_TOTAL_V2=on"])):
        assert RBC.main(args + ["--out", str(tmp_path / name)] + extra) == 0
    a, b2 = ([json.loads(x) for x in (tmp_path / n).read_text().splitlines()] for n in ("a", "b"))
    assert len(a) == len(b2) == 2 and all("bundle_switches" not in r for r in a)
    assert [r.pop("bundle_switches") for r in b2] == ["PM_NBA_TOTAL_V2=on"] * 2 and b2 == a


def test_hockey_players_leave_the_endgame_team_draws_alone(tmp_path, monkeypatch):
    import test_w174_5_nhl_player_box as box
    from test_w160_4_nhl_board_draws import AS_OF as WHEN, FEAT_AS_OF, FIT, _row

    from prediction_market_bot.nhl_engine import board_draws_v1 as BD, player_layer_v1 as PL

    monkeypatch.setenv(BD.ENDGAME_FLAG, "on")
    monkeypatch.setattr(PL, "pp_share_from_row", lambda row, side: 0.2)
    d = BD.emit_game_draws(FIT, _row(), game_id="g", as_of=WHEN, features_as_of=FEAT_AS_OF, n=20000, seed=5, rates=(3.2, 2.8))
    box._store(tmp_path)
    out = box._layer(tmp_path, env={PL.PLAYER_FLAG: "1"})(d)   # usage needs shift files: run on real games below
    assert out.players and out.model_id == BD.ENDGAME_MODEL_ID
    assert np.array_equal(out.home, d.home) and np.array_equal(out.away, d.away)
    for side in ("home", "away"):
        goals_by_players = sum(v for (s, _p, stat), v in out.players.items() if s == side and stat == "goals")
        assert (goals_by_players <= getattr(d, side)).all()
