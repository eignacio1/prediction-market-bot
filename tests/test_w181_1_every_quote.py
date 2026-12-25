"""W181.1 step 5: a prop quote gets a price or a written reason. Accented names, no report yet, a traded player."""
from datetime import datetime, timezone

from prediction_market_bot.pregame_shadow import nba_engine_props_v2_forecaster as V2

TIP = datetime(2027, 1, 10, 3, 0, tzinfo=timezone.utc)
AS_OF = datetime(2027, 1, 9, 23, 0, tzinfo=timezone.utc)
KEYS = ["minutes", "fieldGoalsMade-fieldGoalsAttempted", "threePointFieldGoalsMade-threePointFieldGoalsAttempted",
        "freeThrowsMade-freeThrowsAttempted", "points", "rebounds", "assists", "turnovers"]
DEN = ["Nikola Jokić", "Jamal Murray", "Aaron Gordon", "Michael Porter", "Christian Braun", "Peyton Watson",
       "Julian Strawther", "Zeke Nnaji"]
UTA = ["Lauri Markkanen", "Keyonte George", "Walker Kessler", "Isaiah Collier", "Ace Bailey", "Kyle Filipowski",
       "Cody Williams", "Brice Sensabaugh"]


def _side(tri, names):
    athletes = [dict(athlete=dict(displayName=n), didNotPlay=False,
                     stats=[str(34 - 3 * i), "6-14", "2-5", "3-4", str(20 - i), "7", "5", "2"]) for i, n in enumerate(names)]
    return dict(team=dict(abbreviation=tri), statistics=[dict(keys=KEYS, athletes=athletes)])


def _box(extra=()):
    """Six DEN at UTA games; ``extra`` = (team, names) rows for a third team, to hold a player before his trade."""
    raw = {}
    for g in range(6):
        date = f"2027-01-0{g + 1}"
        raw[str(g)] = dict(date=date, box=dict(players=[_side("DEN", DEN), _side("UTA", UTA)]),
                           hdr=["DEN:away:110", "UTA:home:105"])
        if extra:
            raw[f"x{g}"] = dict(date=date, box=dict(players=[_side(extra[0], extra[1]), _side("SAS", UTA)]),
                                hdr=[f"{extra[0]}:away:100", "SAS:home:101"])
    return raw


def _live(raw, official=None):
    tips = {("2027-01-10", frozenset(("DEN", "UTA"))): TIP}
    return V2.NBAEnginePropsV2(raw, tips, lambda _rec, _as_of: (official, {}))


def _ticker(code):
    return f"KXNBAPTS-27JAN10DENUTA-{code}-15"


def test_an_accented_name_is_matched():
    x = _live(_box(), official={}).explain(_ticker("DENNJOKIC15"), AS_OF)
    assert x is not None and x["player"] == "Nikola Jokić" and x["no_report"] is False


def test_no_report_prices_from_the_season_and_the_row_says_so():
    live = _live(_box())
    f = live.forecast(_ticker("DENJMURRAY27"), AS_OF)
    assert f is not None and f.reasons is None and live.skips == {}
    assert live.row_note(_ticker("DENJMURRAY27")) == {"report_state": V2.NO_REPORT}
    told = _live(_box(), official={})
    assert told.forecast(_ticker("DENJMURRAY27"), AS_OF) is not None and told.row_note(_ticker("DENJMURRAY27")) == {}


def test_a_traded_player_is_priced_from_his_old_team_rows():
    live = _live(_box(extra=("NYK", ["Karl Traded", "B One", "C Two", "D Three", "E Four", "F Five", "G Six", "H Seven"])),
                 official={})
    x = live.explain(_ticker("DENKTRADED9"), AS_OF)
    assert x is not None and x["new_to_team"] is True and x["games"] == 6


def test_every_unpriced_quote_has_a_reason():
    live = _live(_box(), official={"Jamal Murray": "Out"})
    cases = {"KXNBAPTS-nonsense": "format", _ticker("DENZNOBODY1"): "no box row",
             _ticker("DENJMURRAY27"): "not expected to play"}
    for t, why in cases.items():
        assert live.explain(t, AS_OF) is None and why in live.skips[t], (t, live.skips.get(t))


def test_punctuated_names_are_matched():
    for shown, initial, surname in (("Karl-Anthony Towns", "K", "TOWNS"), ("De'Aaron Fox", "D", "FOX"),
                                    ("P.J. Washington", "P", "WASHINGTON"), ("Kel'el Ware", "K", "WARE"),
                                    ("Luka Dončić", "L", "DONCIC"), ("Gary Trent Jr.", "G", "TRENT")):
        assert V2._named(shown, {"initial": initial, "surname": surname}), shown
