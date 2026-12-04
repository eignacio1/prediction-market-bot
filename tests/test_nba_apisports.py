"""W141.7: API-NBA ingest. Mocked HTTP only; no key, no network."""
import io
import json
from datetime import date, datetime, timezone

import pytest

from prediction_market_bot.c1_signal_ingestion import nba_apisports as AP
from prediction_market_bot.c1_signal_ingestion import nba_ingest as N
from prediction_market_bot.c1_signal_ingestion import nba_player_ingest as P
from prediction_market_bot.pregame_shadow.nba_engine_props_forecaster import parse_box

NOW = datetime(2026, 12, 4, 7, 0, tzinfo=timezone.utc)
FAKE_KEY = "test-key-not-real"


class Resp:
    def __init__(self, body, headers=None):
        self._b, self.headers = json.dumps(body).encode(), headers or {}

    def read(self):
        return self._b

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def game(i, home="LAL", away="BOS", start="2026-12-03T00:30:00.000Z", status="Finished", hp=110, ap=100):
    return {"id": i, "date": {"start": start}, "status": {"long": status, "short": 3 if status == "Finished" else 1}, "stage": 2, "league": "standard",
            "teams": {"home": {"code": home}, "visitors": {"code": away}}, "scores": {"home": {"points": hp}, "visitors": {"points": ap}}}


def line(pid, first, last, team, mn, pts, reb, ast, tpm, fga=10):
    return {"player": {"id": pid, "firstname": first, "lastname": last}, "team": {"code": team}, "min": mn, "points": pts, "totReb": reb,
            "assists": ast, "tpm": tpm, "tpa": tpm + 2, "fgm": 5, "fga": fga}


STATS = [line(1, "LeBron", "James", "LAL", "35", 28, 8, 9, 3), line(2, "Jayson", "Tatum", "BOS", "36", 31, 9, 4, 5),
         line(3, "Bench", "Guy", "BOS", "0", 0, 0, 0, 0, 0), line(4, "Nikola", "Jokić", "LAL", "20:30", 10, 5, 5, 1)]


def make_opener(routes, calls):
    def opener(req, timeout=0):
        calls.append(req)
        url = req.full_url
        for frag, body in routes.items():
            if frag in url:
                return Resp(body, {"x-ratelimit-requests-remaining": "90"}) if body is not None else Resp({"errors": {}, "response": []})
        raise AssertionError("unmocked " + url)
    return opener


def client(tmp_path, routes, calls=None):
    calls = [] if calls is None else calls
    b = AP.Budget(tmp_path / "b.json", now=lambda: NOW)
    return AP.Client(FAKE_KEY, b, opener=make_opener(routes, calls), sleep=lambda s: None, min_gap_s=0), calls


def routes_ok():
    return {"/games?date=2026-12-03": {"errors": [], "response": [game(900), game(901, "NYK", "GSW", status="Scheduled")]},
            "/games?date=": {"errors": [], "response": []},
            "/players/statistics?game=900": {"errors": [], "response": STATS}}


# ---- budget ---------------------------------------------------------------
def test_budget_soft_and_hard_caps(tmp_path):
    b = AP.Budget(tmp_path / "b.json", now=lambda: NOW)
    for _ in range(AP.SOFT_CAP):
        b.spend("x")
    with pytest.raises(AP.BudgetExhausted):
        b.spend("x")                                   # routine work stops at 60
    for _ in range(AP.HARD_CAP - AP.SOFT_CAP):
        b.spend("y", routine=False)
    with pytest.raises(AP.BudgetExhausted):
        b.spend("z", routine=False)                    # nothing goes past 90
    assert b.used() == AP.HARD_CAP


def test_budget_resets_on_new_utc_day_and_server_count_wins(tmp_path):
    t = [NOW]
    b = AP.Budget(tmp_path / "b.json", now=lambda: t[0])
    b.spend("a")
    b.sync_remaining(70)
    assert b.used() == 30
    t[0] = datetime(2026, 12, 5, 0, 0, 1, tzinfo=timezone.utc)
    assert b.used() == 0


# ---- client / key ---------------------------------------------------------
def test_key_header_only_never_in_url_or_error(tmp_path):
    c, calls = client(tmp_path, {"/games": {"errors": {"token": "Error/Missing application key"}, "response": []}})
    with pytest.raises(AP.ApiSportsError) as e:
        c.get("/games", {"date": "2026-12-03"})
    assert FAKE_KEY not in str(e.value) and FAKE_KEY not in calls[0].full_url
    assert calls[0].get_header("X-apisports-key") == FAKE_KEY


def test_http_error_message_has_no_key(tmp_path):
    import urllib.error

    def opener(req, timeout=0):
        raise urllib.error.HTTPError(req.full_url, 429, "x", {}, io.BytesIO(b""))
    c = AP.Client(FAKE_KEY, AP.Budget(tmp_path / "b.json", now=lambda: NOW), opener=opener, sleep=lambda s: None, min_gap_s=0)
    with pytest.raises(AP.ApiSportsError) as e:
        c.get("/games")
    assert "429" in str(e.value) and FAKE_KEY not in str(e.value)
    assert c.budget.used() == 1                        # a 429 is not retried and is counted


def test_load_key_env_then_dotenv_never_default(tmp_path):
    f = tmp_path / ".env"
    f.write_text("A=1\nAPI_SPORTS_KEY=from-file\n")
    assert AP.load_key(f, {"API_SPORTS_KEY": "from-env"}) == "from-env"
    assert AP.load_key(f, {}) == "from-file"
    with pytest.raises(AP.NoKey):
        AP.load_key(tmp_path / "none", {})


def test_status_prints_only_plan_and_usage(tmp_path):
    body = {"errors": [], "response": {"account": {"firstname": "X", "email": "x@y"}, "subscription": {"plan": "Free", "active": True},
                                        "requests": {"current": 3, "limit_day": 100}}}
    c, _ = client(tmp_path, {"/status": body})
    s = c.status()
    assert s == {"plan": "Free", "active": True, "requests_today": 3, "limit_day": 100}


# ---- parsing + maps -------------------------------------------------------
def test_parse_game_maps_codes_and_skips_non_nba():
    g = AP.parse_game(game(1, "PHO", "BKN", start="2026-12-03T02:00:00.000Z"))
    assert (g["home"], g["away"], g["et_date"], g["final"]) == ("PHX", "BKN", "2026-12-02", True)    # 02:00Z is the previous ET evening
    assert AP.parse_game(game(2, "LAL", "XYZ")) is None


def test_unmapped_code_in_stat_line_raises():
    with pytest.raises(AP.ApiSportsError):
        AP.parse_stat_lines([line(1, "A", "B", "ZZZ", "10", 1, 1, 1, 0)])


def test_missing_field_raises_not_defaults():
    bad = line(1, "A", "B", "LAL", "10", 1, 1, 1, 0)
    del bad["totReb"]
    with pytest.raises(AP.ApiSportsError):
        AP.parse_stat_lines([bad])


def test_norm_name_accents_suffix_hyphen():
    assert AP.norm_name("Nikola Jokić") == AP.norm_name("Nikola Jokic")
    assert AP.norm_name("Gary Trent Jr.") == AP.norm_name("Gary Trent")
    assert AP.norm_name("Shai Gilgeous-Alexander") == AP.norm_name("Shai Gilgeous Alexander")


def test_minutes_formats():
    assert AP._minutes("35") == 35 and AP._minutes("20:30") == 20.5 and AP._minutes(None) == 0 and AP._minutes("") == 0


def test_id_mapping_existing_else_new_ap_id_never_guessed():
    idx = AP.NameIndex()
    idx.add_id("LeBron James", "1966")
    idx.add_id("Twin Name", "1"); idx.add_id("Twin Name", "2")        # ambiguous -> not guessed
    assert idx.id_for("LeBron James", 7) == "1966"
    assert idx.id_for("Twin Name", 9) == "ap:9"
    assert idx.id_for("Rookie Nobody", 11) == "ap:11"


# ---- the conversion the engines read --------------------------------------
def espn_summary(lines_by_team):
    """A hand-built ESPN-shaped summary, the shape parse_summary / parse_box were written against."""
    keys = AP.KEYS
    pl = []
    for code, rows in lines_by_team.items():
        pl.append({"team": {"abbreviation": code}, "statistics": [{"keys": keys, "athletes": [
            {"athlete": {"id": str(i), "displayName": n, "jersey": ""}, "stats": st, "didNotPlay": not st} for i, n, st in rows]}]})
    return {"boxscore": {"players": pl}}


def test_api_game_reads_identically_to_the_same_espn_game_in_both_parsers():
    g = AP.parse_game(game(900))
    lines = AP.parse_stat_lines(STATS)
    espn = espn_summary({"BOS": [(10, "Jayson Tatum", ["36", "5-10", "31", "9", "4", "5-7"]), (11, "Bench Guy", [])],
                         "LAL": [(12, "LeBron James", ["35", "5-10", "28", "8", "9", "3-5"]), (13, "Nikola Jokić", ["21", "5-10", "10", "5", "5", "1-3"])]})
    idx = AP.NameIndex()
    for t in espn["boxscore"]["players"]:
        for a in t["statistics"][0]["athletes"]:
            idx.add_display(t["team"]["abbreviation"], a["athlete"]["displayName"]); idx.add_id(a["athlete"]["displayName"], a["athlete"]["id"])
    api = AP.to_espn_summary(g, lines, idx)
    # players store parser
    key = lambda r: r["name"]
    pe = {key(r): r for r in P.parse_summary(espn, "LAL", "BOS")}
    pa = {key(r): r for r in P.parse_summary(api, "LAL", "BOS")}
    assert set(pe) == set(pa)
    for n in pe:
        for f in ("player_id", "team", "home", "minutes", "points", "dnp"):
            assert pe[n][f] == pa[n][f], (n, f)
    # props engine parser (20:30 rounds to 21 min like ESPN's integer minutes)
    ent = AP.box_entry(g, api, "2026-12-04T07:00:00+00:00")
    _, pl = parse_box({"x": ent})
    _, pl_e = parse_box({"x": {"date": g["et_date"], "box": espn["boxscore"], "hdr": ent["hdr"]}})
    assert {k: v[0][1] for k, v in pl.items()} == {k: v[0][1] for k, v in pl_e.items()}
    assert ent["hdr"] == ["LAL:home:110", "BOS:away:100"] and ent["source"] == "apisports" and ent["retrieved_utc"]


# ---- append-only stores ---------------------------------------------------
def espn_box_game():
    return {"date": "2026-12-01", "box": espn_summary({"BOS": [(10, "Jayson Tatum", ["36", "5-10", "31", "9", "4", "5-7"])],
                                                       "LAL": [(12, "LeBron James", ["35", "5-10", "28", "8", "9", "3-5"])]})["boxscore"],
            "hdr": ["LAL:home:99", "BOS:away:98"]}


def test_sync_and_append_box_is_append_only_and_deduped(tmp_path):
    raw = tmp_path / "nba_props"; raw.mkdir()
    box = {"401": espn_box_game(),
           "402": {**espn_box_game(), "date": "2026-12-02", "hdr": ["LAL:home:1", "BOS:away:2"]}}      # ESPN already has this one
    (raw / "box.json").write_text(json.dumps(box))
    before = json.loads((raw / "box.json").read_text())
    c, calls = client(tmp_path, routes_ok())
    rep = AP.run_sync(NOW, box_path=raw / "box.json", client=c, cache_root=tmp_path / "cache", since=date(2026, 12, 2))
    assert rep["box"]["added"] == [] and rep["sync"]["skipped_in_store"] == 1                 # no stat call for a stored game
    assert not any("players/statistics" in r.full_url for r in calls)
    # drop the ESPN copy: now it is added, with source + retrieved_utc, and the other entry is untouched
    del box["402"]
    (raw / "box.json").write_text(json.dumps(box))
    c, calls = client(tmp_path, routes_ok())
    rep = AP.run_sync(NOW, box_path=raw / "box.json", client=c, cache_root=tmp_path / "cache", since=date(2026, 12, 2))
    after = json.loads((raw / "box.json").read_text())
    assert rep["box"]["added"] == ["apisports:900"] and after["401"] == before["401"]
    e = after["apisports:900"]
    assert e["source"] == "apisports" and e["retrieved_utc"] and e["date"] == "2026-12-02"
    assert AP.append_box(raw / "box.json", AP.load_cache(tmp_path / "cache"))["added"] == []   # idempotent


def test_append_players_writes_both_stores_marked_and_keeps_existing(tmp_path):
    raw = tmp_path / "nba"
    N.save_season({"season": 2027, "dates": {}, "games": {"401": {"game_id": "401", "start_time_utc": "2026-12-01T01:00Z", "season": 2027, "season_type": 2,
                                                              "state": "x", "completed": True, "neutral_site": False, "home": "LAL", "away": "BOS",
                                                              "home_score": 1, "away_score": 2}}}, raw)
    P.save_players({"season": 2027, "games": {"401": {"fetched_at_utc": "t", "start_time_utc": "2026-12-01T01:00Z", "rows": [
        {"player_id": "1966", "name": "LeBron James", "jersey": "", "team": "LAL", "home": True, "minutes": 30.0, "points": 20.0, "fga": 10.0, "dnp": False}]}}}, raw)
    snap = json.loads(P.players_path(2027, raw).read_text())["games"]["401"]
    c, _ = client(tmp_path, routes_ok())
    rep = AP.run_sync(NOW, season=2027, raw=raw, client=c, cache_root=tmp_path / "cache", since=date(2026, 12, 2))
    assert rep["players"]["added"] == ["apisports:900"]
    st = P.load_players(2027, raw)
    assert st["games"]["401"] == snap
    g = st["games"]["apisports:900"]
    assert g["source"] == "apisports" and all(r["source"] == "apisports" and r["retrieved_utc"] for r in g["rows"])
    lebron = [r for r in g["rows"] if r["name"] == "LeBron James"][0]
    assert lebron["player_id"] == "1966"                                  # ESPN id kept through the explicit name map
    sb = N.load_season(2027, raw)["games"]["apisports:900"]
    assert sb["source"] == "apisports" and sb["completed"] and sb["home"] == "LAL"
    assert any(r["dnp"] for r in g["rows"])                               # the 0-minute player is kept as DNP, not dropped


def test_budget_stop_reports_and_leaves_stores(tmp_path):
    raw = tmp_path / "nba_props"; raw.mkdir()
    (raw / "box.json").write_text(json.dumps({"401": espn_box_game()}))
    c, _ = client(tmp_path, routes_ok())
    for _ in range(AP.SOFT_CAP):
        c.budget.spend("pre")
    rep = AP.run_sync(NOW, box_path=raw / "box.json", client=c, cache_root=tmp_path / "cache", since=date(2026, 12, 2))
    assert "budget" in (rep["sync"]["stopped"] or "") and rep["box"]["added"] == []
    assert list(json.loads((raw / "box.json").read_text())) == ["401"]


def test_night_cost_is_well_under_budget(tmp_path):
    """A 14-game catch-up night: one listing per UTC date + one stat call per game."""
    games = [game(1000 + i, "LAL", "BOS", start="2026-12-03T00:30:00.000Z") for i in range(14)]
    routes = {"/games?date=": {"errors": [], "response": games}}
    for i in range(14):
        routes[f"/players/statistics?game={1000 + i}"] = {"errors": [], "response": STATS}
    c, calls = client(tmp_path, routes)
    AP.sync_cache(c, NOW, date(2026, 12, 2), date(2026, 12, 3), root=tmp_path / "cache")
    assert c.budget.used() <= AP.SOFT_CAP


# ---- switch ---------------------------------------------------------------
def test_source_default_is_espn_and_bad_value_raises():
    assert AP.source_selected({}) is False
    assert AP.source_selected({"PM_NBA_BOX_SOURCE": "apisports"}) is True
    with pytest.raises(AP.ApiSportsError):
        AP.source_selected({"PM_NBA_BOX_SOURCE": "nba"})


def test_plan_window_blocked_date_is_skipped_not_fatal(tmp_path):
    blocked = {"errors": {"plan": "Free plans do not have access to this date, try from 2026-12-03 to 2026-12-05."}, "response": []}
    routes = {"/games?date=2026-12-02": blocked, "/games?date=2026-12-03": {"errors": [], "response": [game(900)]},
              "/games?date=2026-12-04": {"errors": [], "response": []}, "/players/statistics?game=900": {"errors": [], "response": STATS}}
    c, _ = client(tmp_path, routes)
    rep = AP.sync_cache(c, NOW, date(2026, 12, 2), date(2026, 12, 3), root=tmp_path / "cache")
    assert rep["plan_blocked_dates"] == ["2026-12-02"] and rep["fetched_games"] == 1


def test_rate_limit_reply_waits_a_minute_and_retries_and_every_attempt_counts(tmp_path):
    seq = [{"errors": {"rateLimit": "Too many requests. Your rate limit is 10 requests per minute."}, "response": []},
           {"errors": [], "response": [1]}]
    slept = []

    def opener(req, timeout=0):
        return Resp(seq.pop(0))
    c = AP.Client(FAKE_KEY, AP.Budget(tmp_path / "b.json", now=lambda: NOW), opener=opener, sleep=slept.append, min_gap_s=0)
    assert c.get("/x")["response"] == [1] and 62 in slept and c.budget.used() == 2


def test_pacing_keeps_calls_at_least_the_gap_apart(tmp_path):
    t, slept = [0.0], []

    def sleep(s):
        slept.append(s); t[0] += s
    c = AP.Client(FAKE_KEY, AP.Budget(tmp_path / "b.json", now=lambda: NOW), opener=make_opener({"/x": {"errors": [], "response": []}}, []),
                  sleep=sleep, min_gap_s=6.5, clock=lambda: t[0])
    for _ in range(3):
        c.get("/x")
    assert len(slept) == 2 and all(abs(x - 6.5) < 1e-9 for x in slept)


def test_name_resolution_initials_reversed_and_ambiguous():
    idx = AP.NameIndex()
    for team, n, pid in [("MIL", "Brayden Burries", "1"), ("CLE", "Mario Hezonja", "2"), ("CLE", "Jarrett Allen", "3"), ("CLE", "Jaylon Allen", "4")]:
        idx.add_display(team, n); idx.add_id(n, pid)
    assert idx.display_for("MIL", "B. Burries") == "Brayden Burries"          # initial + last
    assert idx.display_for("CLE", "Hezonja Mario") == "Mario Hezonja"         # reversed
    assert idx.display_for("CLE", "J. Allen") == "J. Allen"                  # two Allens on the team: not guessed
    assert idx.id_for("B. Burries", 99, "MIL") == "1" and idx.id_for("J. Allen", 98, "CLE") == "ap:98"
    assert idx.display_for("MIL", "Someone New") == "Someone New"


def test_name_resolution_hyphen_dropped_and_v_initial_not_a_suffix():
    idx = AP.NameIndex()
    for team, n in [("TOR", "Trayce Jackson-Davis"), ("PHI", "VJ Edgecombe"), ("MEM", "Olivier-Maxence Prosper")]:
        idx.add_display(team, n)
    assert idx.display_for("TOR", "Trayce JacksonDavis") == "Trayce Jackson-Davis"
    assert idx.display_for("PHI", "V. Edgecombe") == "VJ Edgecombe"
    assert idx.display_for("MEM", "OlivierMaxence Prosper") == "Olivier-Maxence Prosper"
    assert AP.norm_name("Gary Trent Jr.") == "gary trent" and AP.norm_name("Larry Nance III") == "larry nance"


def test_players_append_fills_a_game_the_scoreboard_holds_only_as_scheduled(tmp_path):
    raw = tmp_path / "nba"
    N.save_season({"season": 2027, "dates": {}, "games": {"555": {"game_id": "555", "start_time_utc": "2026-12-03T00:30:00.000Z", "season": 2027, "season_type": 2,
                   "state": "STATUS_SCHEDULED", "completed": False, "neutral_site": False, "home": "LAL", "away": "BOS", "home_score": None, "away_score": None}}}, raw)
    c, _ = client(tmp_path, routes_ok())
    rep = AP.run_sync(NOW, season=2027, raw=raw, client=c, cache_root=tmp_path / "cache", since=date(2026, 12, 2))
    assert rep["players"]["added"] == ["apisports:900"]
    assert N.load_season(2027, raw)["games"]["555"]["completed"] is False        # the ESPN record is not rewritten


def test_known_spelling_aliases():
    idx = AP.NameIndex()
    for team, n in [("MIL", "Jaime Jaquez Jr."), ("DET", "Ronald Holland II"), ("DET", "Elijah Harkless")]:
        idx.add_display(team, n)
    assert idx.display_for("MIL", "Jamie Jr. Jaquez") == "Jaime Jaquez Jr."
    assert idx.display_for("DET", "Ron II Holland") == "Ronald Holland II"
    assert idx.display_for("DET", "EJ Harkless") == "Elijah Harkless"
