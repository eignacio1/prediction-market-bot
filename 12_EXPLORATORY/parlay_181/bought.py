"""W181.6 step 1: the pairs people buy, from traded parlays (legs and prices only; the result field is dropped on read)."""
from __future__ import annotations

import gzip
import itertools
import json
from collections import Counter
from pathlib import Path

from prediction_market_bot.board_draws import pairs as P
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "pot_of_gold" / "w169_1_public_combos.jsonl.gz"


def read():
    with gzip.open(SRC, "rt") as fh:
        next(fh)
        for line in fh:
            row = json.loads(line)
            row.pop("y", None)
            if 2 <= row["n_legs"] <= 4:
                yield row


def same_game(row) -> bool:
    return len({t.split("-")[1] for t, _ in row["legs"]}) == 1


def main() -> None:
    n = n_same = 0
    by_sport, raw, keys, lines = Counter(), Counter(), Counter(), {}
    for row in read():
        n += 1
        if not same_game(row):
            continue
        n_same += 1
        by_sport[row["sport"]] += 1
        parsed = [P.parse(t, s) for t, s in row["legs"]]
        for (a, (ta, _)), (b, (tb, _)) in itertools.combinations(zip(parsed, row["legs"]), 2):
            raw[" x ".join(sorted((ta.split("-")[0], tb.split("-")[0])))] += 1
            if not a[1] and not b[1]:
                k = P.pair_key(a[0], b[0])
                if k:
                    keys["|".join(k)] += 1
        for leg, prot in parsed:
            if leg.kind and not prot and not leg.period and leg.line is not None:
                lines.setdefault(f"{leg.sport}|{P.leg_type(leg)}", Counter())[int(leg.line)] += 1
    top = [[k, v] for k, v in keys.most_common() if not k.startswith("nhl")][:20]
    out = {"n_2_4": n, "n_same_game": n_same, "by_sport": by_sport, "series_pairs": dict(raw.most_common()),
           "pair_types": dict(keys.most_common()), "top20": top, "lines": {k: dict(sorted(v.items())) for k, v in sorted(lines.items())}}
    safe_out(HERE / "bought.json").write_text(json.dumps(out, indent=1) + "\n")
    print(n, n_same, dict(by_sport))
    for k, v in top:
        print(v, k)
    print(json.dumps(out["lines"]))


if __name__ == "__main__":
    main()
