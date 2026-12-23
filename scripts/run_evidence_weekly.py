"""W121.1: weekly evidence look entrypoint (cron + box task). Thin wrapper over decision_trees.evidence.weekly.main."""
import sys

if __name__ == "__main__":   # W175.3: one big job at a time; weekly and in no hurry, so it waits longer than the runners
    from prediction_market_bot.big_lock import acquire as _big_lock
    _big_lock("evidence_weekly", wait_s=1800)

from prediction_market_bot.decision_trees.evidence.weekly import main

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]) or 0)
