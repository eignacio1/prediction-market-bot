"""Checks for the two rules a wrong sign or wrong bound would break: the queue bounds and the quote age."""
import score

BOARD = {"start": 100000, "series": "KXNHLFIRSTGOAL", "event": "E",
         "lines": [{"v": 0.0, "c": [[92800, "0.08", "0.10", 0]],
                    "p": [(95000, 0.10, 30, "yes"), (95001, 0.11, 7, "yes"), (95002, 0.12, 50, "no"), (100001, 0.5, 9, "yes")]}]}


def test_queue_bounds_count_only_yes_takers_after_post_and_before_start():
    assert score.rest(BOARD, 2) == [(0.10, 0.0, 7, 37)]


def test_stale_and_missing_quotes():
    assert score.quote([[0, "0.1", "0.2", 0]], 6 * 3600 + 1) == (None, None, None)
    assert score.quote([[0, "0.0000", "1.0000", 0]], 60) == (None, None, 0)
