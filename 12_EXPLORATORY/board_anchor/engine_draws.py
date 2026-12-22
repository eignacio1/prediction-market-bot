"""W162.1: the ENGINE draws for acceptance.py (``--draws engine``): the W161.3 producers read at decision = tip - 1 h, point in time.

NHL  ``producers.produce_nhl`` over ``NhlBoxSource`` (frozen fit + upcoming-game row + Muse goalies, W163.5); pass ``source=`` to share one loaded store.
NBA  ``producers.produce_nba`` over ``NbaBoxSource`` (engine v4 means + the props C2 rosters); NFL ``producers.produce_nfl`` over ``NflBoxSource``
     (the T1 v3 challenger's weather / matchup book / library, main spread and total read from the PRICE_ARCHIVE at the decision time).
``make(sport, joint_version)`` returns ``fn(game) -> GameDraws | None``; ``fn.skips`` is a Counter of reasons. A producer that cannot build a game
(no roster for an old date, no ladder) is a COUNTED SKIP, never a stand-in: the engine table covers fewer games and says so.
Needs board_draws.producers / box_sources (PR #803) on main. Box-only: the stores are not in a cloud checkout.
"""
import os
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def make(sport, joint_version="base", *, archive_dir=None, n_draws=None, source=None):
    from prediction_market_bot.board_draws import box_sources as BS, producers as PR
    arch = archive_dir or str(ROOT / "exp_output" / "PRICE_ARCHIVE")
    source = source or BS.build_source(sport, raw=str(ROOT / "exp_output" / "NBA_EVENTS" / "raw"), props_raw=str(ROOT / "data" / "raw" / "nba_props"), archive_dir=arch)
    skips = Counter()

    def fn(gm):
        try:
            game = PR.parse_game(sport, gm["suffix"], PR.utc(gm["tip"]))
            return PR.produce(game, gm["decision"], joint_version=joint_version, source=source, n_draws=n_draws)
        except PR.ProducerSkip as e:
            skips[getattr(e, "reason", None) or type(e).__name__] += 1
            return None

    fn.skips = skips
    return fn
