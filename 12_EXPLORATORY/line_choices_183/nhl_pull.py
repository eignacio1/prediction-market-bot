"""W183.2: re-pull NHL 2025-26 hourly prices for the three game markets with tree_refit_nhl/pull.py (its cache was not kept).

usage: nhl_pull.py <NHL_EVENTS dir>. Public history only; resumable; raw responses in ./cache (not in git)."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "tree_refit_nhl"))
import pull  # noqa: E402

pull.CACHE = HERE / "cache"
pull.SERIES = ("KXNHLTOTAL", "KXNHLSPREAD", "KXNHLGAME")   # goal markets are not game lines
pull.GAP, pull.CALL_CAP = 0.22, 9500                       # under 5 calls a second

if __name__ == "__main__":
    pull.main()
