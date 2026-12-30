"""W185.1 step 5: one night of resting orders as ONE position. Every order is taken as filled (the worst case), one contract each, over the
2025-26 nights (seen data). Usage, from the repo root:  python3.11 12_EXPLORATORY/resting_forward_185/night_risk.py <NBA_PROPS_W182_1/raw>"""
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))
from power import JUDGED, orders  # noqa: E402
from prediction_market_bot.c4_risk_engine import slate_exposure as S  # noqa: E402


def bets(night: list) -> list:
    return [{"ticker": o["ticker"], "side": "no", "price_yes": round(1 - o["price"], 4), "stake_usd": o["price"]} for o in night]


def main(raw: Path) -> None:
    every = list(orders(raw))
    for name, stats in (("points+threes (judged)", JUDGED), ("all four stats", ("points", "threes", "rebounds", "assists"))):
        nights = defaultdict(list)
        for o in every:
            if o["stat"] in stats:
                nights[o["date"]].append(o)
        reps = {d: S.report(bets(x)) for d, x in nights.items()}
        tail = max(reps, key=lambda d: reps[d]["expected_shortfall_1pct_usd"])
        big = max(nights, key=lambda d: len(nights[d]))
        print(f"{name}: nights {len(nights)}, most contracts a night {len(nights[big])} ({big})")
        for label, d in (("largest worst-1% night", tail), ("largest night", big)):
            r = reps[d]
            print(f"   {label} {d}: {r['n_bets']} contracts, paid ${r['staked_usd']:.2f} (most it can lose), worst 1% ${r['expected_shortfall_1pct_usd']:.2f}, "
                  f"1-in-100 ${r['loss_1_in_100_usd']:.2f} (independent ${r['loss_1_in_100_independent_usd']:.2f}), acts like {r['effective_bets']:.0f} bets, unmodelled {r['n_unmodelled']}")
        print(f"   worst night that happened ${min(sum(o['worth'] for o in x) for x in nights.values()):.2f}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
