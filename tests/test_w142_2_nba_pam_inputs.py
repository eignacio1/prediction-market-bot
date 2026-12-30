"""W142.2 (GG-2046, GG-2047, GG-2048): the NBA rotation provider for the PAM / archive splits, the archive snapshot fix, and the props-runner switch loader.

The store is a SYNTHETIC ``players_2027.json`` (real player names from the vendored PAM name map and archive table, made-up teams and minutes);
the PAM engine and the archive vendor table are the REAL repo files, so "known" means the real engines classified the rotation.
Pinned here: the point-in-time cutoff, the rotation rule, the flag gate (the store is never touched with the flags off), one-match prop
resolution, the known share over a fixed set of rows, the archive ``overall`` category surviving a one-day scrape gap, the switches changing no
order, and the props runner loading only the three logging keys."""
import ast
import datetime as dt
import json
import os
import re
from pathlib import Path
from types import SimpleNamespace

import pytest

from prediction_market_bot.decision_trees import archive_splits as asp
from prediction_market_bot.decision_trees import filter_supply as fsup
from prediction_market_bot.decision_trees import nba_pam_inputs as npi
from prediction_market_bot.decision_trees import pam_splits as ps
from prediction_market_bot.decision_trees import shadow_route as sr
from prediction_market_bot.decision_trees.logging_switches import LOGGING_KEYS, load_logging_switches
from prediction_market_bot.decision_trees.shadow_route import router_fields
from tests.test_w141_1_filter_leaves_switch import ROWS as W141_ROWS, SERIES as W141_SERIES, _Venue, venue  # noqa: F401 - venue is a fixture
from prediction_market_bot.decision_trees import arm_orders as ao

REPO = Path(__file__).resolve().parents[1]
FLAGS = ("PM_FILTER_LEAVES", "PM_PAM_SPLITS", "PM_ARCHIVE_SPLITS")
NYK = ["anthony edwards", "bam adebayo", "alperen sengun", "andrew wiggins", "alex caruso", "aaron nesmith", "ajay mitchell", "al horford",
       "aaron holiday", "andre drummond", "anthony black", "ayo dosunmu"]
BOS = ["austin reaves", "anthony davis", "alex sarr", "aaron gordon", "aaron wiggins", "brook lopez", "bobby portis", "bilal coulibaly",
       "brandin podziemski", "bogdan bogdanovic", "bruce brown", "bennedict mathurin"]
DISPLAY = lambda n: " ".join(w.capitalize() for w in n.split())   # noqa: E731 - "Anthony Edwards"
T0 = dt.datetime(2026, 11, 20, 0, 0, tzinfo=dt.timezone.utc)


def _game_rows(gid, team_a, names_a, team_b, names_b, base=0, dnp=None):
    rows = []
    for team, names, home in ((team_a, names_a, True), (team_b, names_b, False)):
        for i, n in enumerate(names):
            pid = f"{team}{i}"
            out = bool(dnp and (team, i) in dnp)
            rows.append({"player_id": pid, "name": DISPLAY(n), "team": team, "home": home, "minutes": 0.0 if out else max(34.0 - 2.5 * i, 3.0),
                         "points": 5.0, "fga": 4.0, "dnp": out})
    return rows


def build_store(directory: Path, n_games=12, extra_games=None, cold=False):
    """12 NYK-BOS games 11-20 .. 12-01 at 00:00 UTC + (optionally) a game given as (gid, start_iso, rows). cold: only 2 games."""
    games = {}
    for k in range(2 if cold else n_games):
        games[f"g{k}"] = {"fetched_at_utc": "x", "start_time_utc": (T0 + dt.timedelta(days=k)).isoformat(),
                          "rows": _game_rows(f"g{k}", "NYK", NYK, "BOS", BOS, dnp={("NYK", 1)} if k % 3 == 0 else None)}
    for gid, start, rows in extra_games or ():
        games[gid] = {"fetched_at_utc": "x", "start_time_utc": start, "rows": rows}
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "players_2027.json").write_text(json.dumps({"season": 2027, "games": games}))
    return str(directory)


def row(series, suffix="1", ts="2026-12-05T18:00:00+00:00", sport="NBA", ev_tail="-26DEC05NYKBOS", ticker=None):
    ev = series + ev_tail
    return {"sport": sport, "market_type": "X", "band": "T2", "event_ticker": ev, "market_ticker": ticker or f"{ev}-{suffix}", "ts_utc": ts,
            "horizon_hours_to_start": 4.0, "half_spread": 0.02, "p_yes": 0.5, "yes_bid": 0.48, "yes_ask": 0.52, "mid": 0.5}


@pytest.fixture
def store(tmp_path):
    npi._STATE.clear()
    return build_store(tmp_path / "nba")


# ---------------------------------------------------------------------------------------------------------------- helpers agree with the originals
def test_ticker_helpers_agree_with_the_forecaster_they_copy():
    from prediction_market_bot.pregame_shadow import nba_player_points_forecaster as src
    assert npi._PLAYER.pattern == src._PLAYER.pattern
    for n in ("Anthony Edwards", "Jaren Jackson Jr.", "Nikola Jokić", "Gary Trent Jr", "P.J. Washington", "Karl-Anthony Towns", "Ronald Holland II"):
        assert npi._initial(n) == src._initial(n) and npi._norm_surname(n) == src._norm_surname(n)


def test_store_season_label_is_the_end_year():
    assert npi.season_file_label("2026-12-05T18:00:00Z") == 2027       # players_2027.json = 2026-27
    assert npi.season_file_label("2027-03-01T00:00:00Z") == 2027
    assert npi.season_file_label("2026-10-22T00:00:00Z") == 2027


# ---------------------------------------------------------------------------------------------------------------- rotation rule
def test_rotation_is_top_ten_by_mean_minutes_with_absences_counted_as_zero(store):
    by = npi._load(store, 2027)
    rot = npi.rotation(by, "NYK", fsup.parse_ts("2026-12-05T18:00:00+00:00"))
    assert len(rot) == npi.TOP_ROT
    # last 10 games = g2..g11; NYK1 sat out games where k % 3 == 0 -> g3, g6, g9: 3 of 10 -> 7/10 of 31.5 min
    d = {pid: m for pid, _n, m in rot}
    assert d["NYK0"] == pytest.approx(34.0) and d["NYK1"] == pytest.approx(31.5 * 7 / 10)
    assert [pid for pid, _n, _m in rot] == sorted(d, key=lambda p: (-d[p], p))     # ranked by mean minutes, ties by id
    assert "NYK11" not in d                                                        # 12th man falls off the top 10


def test_previous_games_are_strictly_before_the_row_and_finished(tmp_path):
    npi._STATE.clear()
    late = _game_rows("late", "NYK", NYK, "BOS", BOS)
    for r in late:
        r["minutes"] = 48.0                                                       # would dominate every mean if it leaked in
    ts = fsup.parse_ts("2026-12-05T18:00:00+00:00")
    st = build_store(tmp_path / "a", extra_games=[("in_progress", (ts - dt.timedelta(hours=3)).isoformat(), late),
                                                  ("own_game", (ts + dt.timedelta(hours=3)).isoformat(), late)])
    by = npi._load(st, 2027)
    assert not any(g[0] > ts - dt.timedelta(hours=npi.FINISHED_AFTER_H) for g in npi._previous(by, "NYK", ts))     # 3 h old: not finished then; own game: not yet
    assert npi.rotation(by, "NYK", ts)[0][2] == pytest.approx(34.0)
    npi._STATE.clear()
    st2 = build_store(tmp_path / "b", extra_games=[("done", (ts - dt.timedelta(hours=5)).isoformat(), late)])
    assert npi.rotation(npi._load(st2, 2027), "NYK", ts)[0][2] > 34.0              # a game that started 5 h before the row WAS known


def test_a_team_with_too_few_previous_games_has_no_rotation_and_unknown_leaves(tmp_path):
    npi._STATE.clear()
    st = build_store(tmp_path / "cold", cold=True)
    assert npi.rotation(npi._load(st, 2027), "NYK", fsup.parse_ts("2026-12-05T18:00:00+00:00")) is None
    out = npi.nba_pam_inputs(row("KXNBATOTAL"), store=st, engine=True)
    assert out == {"home": None, "away": None, "player": None, "opp": None}
    leaves = ps.load_pit("NBA").candidates("NBA", "KXNBATOTAL", dt.date(2026, 12, 5), out)
    assert leaves == {"pam_lineup_mix@total": "unknown"}


def test_no_store_file_is_an_explicit_unknown_not_an_error(tmp_path):
    npi._STATE.clear()
    out = npi.nba_pam_inputs(row("KXNBASPREAD"), store=str(tmp_path / "nowhere"), engine=True)
    assert out == {"home": None, "away": None, "player": None, "opp": None}
    assert npi.nba_archive_inputs(row("KXNBASPREAD"), store=str(tmp_path / "nowhere"), engine=True) == {"home": None, "away": None, "opp": None}


def test_a_later_game_in_the_store_cannot_move_an_earlier_rows_inputs(tmp_path):
    npi._STATE.clear()
    st = build_store(tmp_path / "base")
    base = npi.nba_pam_inputs(row("KXNBATOTAL"), store=st, engine=True)
    npi._STATE.clear()
    future = _game_rows("f", "NYK", NYK, "BOS", BOS)
    for r in future:
        r["minutes"] = 48.0 if r["player_id"] == "NYK11" else 1.0
    st2 = build_store(tmp_path / "fut", extra_games=[("future", "2026-12-06T00:00:00+00:00", future)])
    assert npi.nba_pam_inputs(row("KXNBATOTAL"), store=st2, engine=True) == base


# ---------------------------------------------------------------------------------------------------------------- flag gate and scope
def test_flags_off_the_store_is_never_touched(monkeypatch, store):
    for f in FLAGS:
        monkeypatch.delenv(f, raising=False)
    monkeypatch.setattr(npi, "_load", lambda *a, **k: pytest.fail("store read with the flags off"))
    assert npi.nba_pam_inputs(row("KXNBATOTAL"), store=store) is None
    assert npi.nba_archive_inputs(row("KXNBATOTAL"), store=store) is None
    sup = fsup.FilterSupply(pam_inputs=fsup._default_pam_inputs, archive_inputs=fsup._default_archive_inputs, pam=ps.PamSplits([]), archive=asp.ArchiveSplits([]))
    assert "pam_lineup_mix@total" not in (sup.for_row(row("KXNBATOTAL"))[0] or {})        # off: no candidate leaf is even added


def test_other_sports_and_unregistered_series_get_nothing(monkeypatch, store):
    monkeypatch.setattr(npi, "_load", lambda *a, **k: pytest.fail("store read for a row with no NBA cell"))
    assert npi.nba_pam_inputs(row("KXNHLTOTAL", sport="NHL", ev_tail="-26DEC05BOSTOR"), store=store, engine=True) is None
    assert npi.nba_pam_inputs(row("KXNBAMVP"), store=store, engine=True) is None
    assert npi.nba_archive_inputs(row("KXNBAMVP"), store=store, engine=True) is None
    assert fsup._default_pam_inputs({"sport": "MLB", "event_ticker": "KXMLBGAME-26DEC05NYYBOS", "ts_utc": "2026-12-05T18:00:00+00:00"}) is None


# ---------------------------------------------------------------------------------------------------------------- props: one player, one match
def test_prop_player_resolves_to_exactly_one_player_and_opp_is_the_other_team(store):
    npi._STATE.clear()
    t = "KXNBAPTS-26DEC05NYKBOS-NYKAEDWARDS5-25"                                   # Anthony Edwards, on the fixture's NYK
    out = npi.nba_pam_inputs(row("KXNBAPTS", ticker=t), store=store, engine=True)
    nm = json.loads((REPO / "qualitative_data/pam_pit/nba/name_map.json").read_text())
    assert out["player"] == nm["anthony edwards"]
    assert out["opp"] == out["home"]                                               # NYK is the AWAY team in NYKBOS (away = first code): the opposing lineup is BOS = "home"
    arch = npi.nba_archive_inputs(row("KXNBAPTS", ticker=t), store=store, engine=True)
    assert arch["opp"] == arch["home"] and arch["opp"] and all(n in map(DISPLAY, BOS) for n, _m in arch["opp"])
    # two players sharing initial + surname on the same team -> None, never a guess
    npi._STATE.clear()
    twin = _game_rows("tw", "NYK", NYK + ["alex edwards"], "BOS", BOS)
    st = build_store(Path(store).parent / "twin", extra_games=[("tw", "2026-12-01T00:00:00+00:00", twin)])
    assert npi.nba_pam_inputs(row("KXNBAPTS", ticker=t), store=st, engine=True)["player"] is None
    # a player the team has not used this season (trade) -> None
    npi._STATE.clear()
    assert npi.nba_pam_inputs(row("KXNBAPTS", ticker="KXNBAPTS-26DEC05NYKBOS-NYKZNOBODY9-25"), store=store, engine=True)["player"] is None


# ---------------------------------------------------------------------------------------------------------------- known share (fixture)
def _supply(store_dir):
    return fsup.FilterSupply(pam_inputs=lambda r: npi.nba_pam_inputs(r, store=store_dir), archive_inputs=lambda r: npi.nba_archive_inputs(r, store=store_dir),
                             nba_table_=None)


KNOWN_ROWS = [row("KXNBASPREAD"), row("KXNBAGAME"), row("KXNBATOTAL"), row("KXNBATEAMTOTAL"),
              row("KXNBAPTS", ticker="KXNBAPTS-26DEC05NYKBOS-NYKAEDWARDS5-25"), row("KXNBAREB", ticker="KXNBAREB-26DEC05NYKBOS-BOSZNOBODY3-8"),
              row("KXNBAAST", ticker="KXNBAAST-26DEC05NYKBOS-BOSAREAVES15-6")]


def _is_known(v):
    return "unknown" not in str(v).replace(">", "|").split("|")


def test_known_share_of_nba_rows_on_the_real_engines(monkeypatch, store):
    monkeypatch.setenv("PM_PAM_SPLITS", "on"); monkeypatch.setenv("PM_ARCHIVE_SPLITS", "on"); monkeypatch.setenv("PM_FILTER_LEAVES", "on")
    sup, rows_known, names, per_row = _supply(store), 0, {}, []
    for r in KNOWN_ROWS:
        flt, _note = sup.for_row(r)
        leaves = fsup.candidate_leaves(flt)
        per_row.append((r["market_ticker"], leaves))
        for k, v in leaves.items():
            names.setdefault(k, []).append(_is_known(v))
        rows_known += all(_is_known(v) for v in leaves.values()) and bool(leaves)
    # the six archive + three PAM filter names all appear and all carry a REAL leaf on at least the rows whose inputs the fixture supplies
    assert set(names) == {"pam_lineup_mix@side", "pam_lineup_mix@total", "pam_player_x_opp@player", "arch_def_overall@side", "arch_def_overall@total",
                          "arch_def_overall@player", "arch_def_rim@side", "arch_def_rim@total", "arch_def_rim@player"}
    # KXNBAREB: the fixture has no 'Z. Nobody' on NYK/BOS: its player-keyed PAM leaf is "<unknown>|<known>" -> a counted unknown, not a guess
    reb = dict(per_row)["KXNBAREB-26DEC05NYKBOS-BOSZNOBODY3-8"]
    assert not _is_known(reb["pam_player_x_opp@player"]) and _is_known(reb["arch_def_overall@player"]) and _is_known(reb["arch_def_rim@player"])
    assert rows_known == 6 and len(KNOWN_ROWS) == 7        # every row but the unresolvable prop player carries only known candidate leaves
    leaf_total = sum(len(v) for v in names.values())
    leaf_known = sum(sum(v) for v in names.values())
    assert (leaf_known, leaf_total) == (20, 21)


def test_without_the_provider_every_leaf_is_unknown_the_gg_2046_baseline(monkeypatch, store):
    monkeypatch.setenv("PM_PAM_SPLITS", "on"); monkeypatch.setenv("PM_ARCHIVE_SPLITS", "on")
    sup = fsup.FilterSupply()
    leaves = fsup.candidate_leaves(sup.for_row(row("KXNBATOTAL"))[0])
    assert leaves and not any(_is_known(v) for v in leaves.values())


# ---------------------------------------------------------------------------------------------------------------- GG-2048: archive 'overall' scrape-date gap
def _arch_row(name, cat, sd, diff=-6.0, gp=60, dfga=10.0, asof="2026-06-30"):
    return {"player": name, "cat": cat, "diff_pct": diff, "gp": gp, "dfga": dfga, "asof": asof, "source_date": sd}


def test_overall_survives_a_one_day_scrape_gap_between_categories():
    eng = asp.ArchiveSplits([_arch_row("Stopper One", "overall", "2026-10-28"), _arch_row("Stopper One", "lt6", "2026-10-29")])
    assert eng.lineup_leaf([("Stopper One", 30)], "overall", "2026-12-05") == "tough"      # was "unknown": the 10-29 snapshot had no overall
    assert eng.lineup_leaf([("Stopper One", 30)], "lt6", "2026-12-05") == "tough"
    assert eng.lineup_leaf([("Stopper One", 30)], "overall", "2026-10-29") == "tough"
    assert eng.lineup_leaf([("Stopper One", 30)], "lt6", "2026-10-29") == "tough"
    # the PREREG rule is per ROW (source_date <= D): on 10-28 only `overall` exists; before 10-28 nothing does
    assert eng.lineup_leaf([("Stopper One", 30)], "overall", "2026-10-28") == "tough"
    assert eng.lineup_leaf([("Stopper One", 30)], "lt6", "2026-10-28") == "unknown"
    assert eng.lineup_leaf([("Stopper One", 30)], "overall", "2026-10-27") == "unknown"
    # asof is still strict, and a newer qualifying season hides the older one entirely
    assert eng.lineup_leaf([("Stopper One", 30)], "overall", "2026-06-30") == "unknown"
    two = asp.ArchiveSplits([_arch_row("Stopper One", "overall", "2026-10-28"), _arch_row("Stopper One", "overall", "2027-10-28", diff=6.0, asof="2027-06-30")])
    assert two.lineup_leaf([("Stopper One", 30)], "overall", "2027-12-01") == "soft"
    assert two.lineup_leaf([("Stopper One", 30)], "overall", "2027-08-01") == "tough"     # the 2027 season's rows are not scraped yet: the older one is the latest known


def test_vendored_table_has_overall_for_every_player_after_the_scrape():
    eng = asp.load_vendor()
    tbl = eng.table_as_of("2026-12-05")
    assert len(tbl) > 500 and all("overall" in v for v in tbl.values())


# ---------------------------------------------------------------------------------------------------------------- order-identical, flags off vs on
BASE_NBA = [r for r in W141_ROWS if r["sport"] == "NBA" and r["market_type"] != "NBA_PLAYER_POINTS"]
PROP = dict(W141_ROWS[-1], market_ticker="KXNBAPTS-26DEC05NYKBOS-NYKAEDWARDS5-25")


def _routed(r, on, monkeypatch, store_dir):
    for f in FLAGS:
        monkeypatch.setenv(f, "on") if on else monkeypatch.delenv(f, raising=False)
    monkeypatch.setenv("PM_NHL_DEPTH", "off"); monkeypatch.setenv("PM_CANDIDATE_ARMS", "on")
    npi._STATE.clear(); sr._SEEN.clear()
    flt, note = _supply(store_dir).for_row(r)
    series = r["market_ticker"].split("-", 1)[0]
    return {**r, **router_fields(r, series, prev_mid=r.get("prev_mid"), filters=flt, filters_note=note)}, flt


@pytest.mark.parametrize("r", BASE_NBA + [PROP], ids=lambda r: r["market_type"] + "-" + r["market_ticker"].rsplit("-", 1)[1])
def test_real_provider_flags_on_vs_off_router_block_and_order_identical(r, monkeypatch, venue, store):
    may_differ = {"filters_fired", "filters_n", "split_untested_n", "filter_leaves"}
    off, f_off = _routed(r, False, monkeypatch, store)
    on, f_on = _routed(r, True, monkeypatch, store)
    ro, rn = off["router"], on["router"]
    assert {k for k in set(ro) | set(rn) if ro.get(k) != rn.get(k)} <= may_differ
    for k in ("arm", "side", "branch", "leaf_id", "reason", "split_kept", "split_conflict", "arm_pre_split", "split_path"):
        assert ro[k] == rn[k], k
    assert off["router_candidates"] == on["router_candidates"]
    assert "filter_leaves" not in ro and rn["filter_leaves"] and any(_is_known(v) for v in rn["filter_leaves"].values())   # real leaves now, not all unknown
    orders = []
    for tag, flag in (("off", False), ("on", True)):
        routed, _ = _routed(r, flag, monkeypatch, store)
        client = _Venue()
        orders.append((ao.act(routed, client, log=venue.tmp / f"{tag}.jsonl"), client.calls))
    (r_off, c_off), (r_on, c_on) = orders
    assert c_off == c_on                                           # ticker, side, size_usd, mid_price, band, client order id
    for rec in (r_off, r_on):
        rec["split_path"].pop("filters_fired", None)
        rec.pop("submit_ts_utc", None)                             # a wall-clock stamp: the only field that can differ by a second between the two calls
    assert r_off == r_on


# ---------------------------------------------------------------------------------------------------------------- GG-2047: props runner loads only the three keys
def test_logging_switches_load_only_the_three_keys_and_never_override(tmp_path):
    f = tmp_path / "demo_fill.env"
    f.write_text("# header\nARM_ORDERS=on\nARM_BOOK_CAPS=raised\nPM_FILTER_LEAVES=on\n#PM_PAM_SPLITS=on\nPM_ARCHIVE_SPLITS=on\nPM_NFL_ENGINE_V3=off\nPROPS_ARM_ORDERS=on\n")
    env = {"PM_ARCHIVE_SPLITS": "off"}                                           # explicit environment wins
    got = load_logging_switches(f, env)
    assert got == {"PM_FILTER_LEAVES": "on"} and env == {"PM_FILTER_LEAVES": "on", "PM_ARCHIVE_SPLITS": "off"}
    assert "PM_PAM_SPLITS" not in env                                            # commented = OFF
    assert not {k for k in env if k.startswith(("ARM_", "PROPS_ARM", "PM_NFL"))}
    assert load_logging_switches(tmp_path / "missing.env", {}) == {}             # a missing file sets nothing and raises nothing
    assert LOGGING_KEYS == FLAGS + ("PM_NBA_BOX_SOURCE", "PM_NFL_COVERAGE_SPLITS", "PM_SLATE_COVERAGE", "PM_MULTIGAME_COMBO", "PM_NFL_PAM_WR_SPLITS", "PM_NHL_INPLAY_FLOW", "PM_LEAF_MAP_NEXT", "PM_NBA_SETTLE_KALSHI_FALLBACK", "PM_NFL_V3_SPLITS", "PM_PROPS_CONTEXT", "PM_NBA_SHOT_MATCHUP", "PM_NBA_ROSTER_MOVED", "PM_PROPS_TONIGHT", "PM_NBA_PROPS_V2", "PM_NBA_NO_REPORT_PRICE", "PM_RESTING_ARM")   # W143.4 / W148.3: the box-score source rides the same loader


def test_shipped_demo_fill_env_parses_and_the_loader_never_returns_an_order_key():
    env: dict = {}
    got = load_logging_switches(REPO / "deploy" / "demo_fill.env", env)
    assert got == env == {"PM_NBA_BOX_SOURCE": "apisports", "PM_RESTING_ARM": "on"}   # split switches commented (OFF); box source 12-04; resting arm: operator 12-30


def test_props_runner_has_no_order_path_and_calls_the_loader():
    src = (REPO / "scripts" / "run_nba_engine_props_shadow.py").read_text()
    tree = ast.parse(src)
    calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and getattr(n.func, "id", getattr(n.func, "attr", "")) == "run_once"]
    assert len(calls) == 6                                                        # EXP-047 main + C1 + C2 + S + PAM5 + V2 (W180.1)
    for c in calls:
        kw = {k.arg: k.value for k in c.keywords}
        assert isinstance(kw.get("on_row"), ast.Constant) and kw["on_row"].value is None     # the order path stays None in every run
    code = "\n".join(ast.unparse(n) for n in tree.body[1:])               # body[0] is the module docstring
    assert not re.search(r"arm_orders|ARM_ORDERS|submit_order|ARM_BOOK_CAPS|ARM_PLACEMENT", code)   # nothing in the runner's CODE can order (comments / docstring excluded)
    assert "load_logging_switches()" in src and "demo_fill" not in code            # it asks the loader; it does not read the env file itself
    assert src.index("load_logging_switches()") < src.index("refresh(store, tips_path, now)")         # before any routing


def test_props_runner_env_load_leaves_order_keys_out_of_the_process(monkeypatch):
    monkeypatch.setattr(os, "environ", {k: v for k, v in os.environ.items() if k not in FLAGS + ("ARM_ORDERS", "ARM_BOOK_CAPS")})   # isolated copy
    live = REPO / "deploy" / "demo_fill.env"
    text = live.read_text()
    assert re.search(r"^ARM_ORDERS=", text, re.M) and re.search(r"^ARM_BOOK_CAPS=", text, re.M)   # the file DOES carry them: that is the leak the loader avoids
    load_logging_switches(live)
    assert os.environ.get("ARM_ORDERS") is None and os.environ.get("ARM_BOOK_CAPS") is None
