"""GG-2199: last season's game-line suffix N was "over N.5", this season's is "over N-0.5". A replay that reads both the same way is a point off."""
from prediction_market_bot.board_draws import legs as L


def test_last_season_is_one_point_higher_and_this_season_is_untouched():
    line = lambda t: L.parse_ticker(t).line
    assert line("KXNFLSPREAD-25SEP07PITNYJ-PIT2") == 3.0 and not L.settles_yes(L.parse_ticker("KXNFLSPREAD-25SEP07PITNYJ-PIT2"), 2)   # won by 2, settled NO
    assert line("KXNBATOTAL-26MAR01ATLDET-230") == 231.0 and line("KXNBATEAMTOTAL-26MAR01ATLDET-DET110") == 111.0
    assert line("KXNFLSPREAD-26DEC27PITNYJ-PIT2") == 2.0 and line("KXNBATOTAL-26DEC26CHAATL-230") == 230.0
    assert line("KXNBAPTS-26MAR01ATLDET-DETCCUNNINGHAM2-25") == 25.0            # player lines are "25+" in both seasons
    assert line("KXNHLTOTAL-26MAR01NJBUF-6") == 6.0                              # hockey's old numbering was not read
