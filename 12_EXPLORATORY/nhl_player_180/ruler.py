"""W180.5: distance from our chance to Kalshi's mid on the quoted games, today's layer against the usage layer, through the real producer.
Quotes after 2026-11-01 measure distance to Kalshi only; results are joined for games before that date.

    python3 ruler.py STORE OUT.pkl
"""
import gzip
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
from prediction_market_bot.board_draws import box_sources as BS, legs as L, price as PR, producers as P  # noqa: E402
from prediction_market_bot.nhl_engine.player_usage_nhl import USAGE_FLAG  # noqa: E402

QUOTES = ROOT / "12_EXPLORATORY/nhl_props_shape/out/collected_nhl_props.jsonl.gz"
BEFORE = "2026-11-01"
FAMS = ("KXNHLGOAL", "KXNHLPTS")


def main(store: str, out: str) -> None:
    src = BS.NhlBoxSource(store_root=store, muse_dir=str(ROOT / "qualitative_data/archive_vendor/snapshots/live/nhl"))
    games = sorted((json.loads(x) for x in gzip.open(QUOTES, "rt")), key=lambda r: r["tip"])
    rows, skipped = [], []
    for rec in games:
        if not any(rec["families"].get(f, {}).get("quotes") for f in FAMS):
            continue
        game = P.parse_game("nhl", rec["suffix"])
        game = P.Game("nhl", game.event, game.away, game.home, src.tip_for(game))
        as_of = datetime.strptime(rec["decision"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        draws = {}
        for name, flag in (("base", "0"), ("new", "1")):
            os.environ["PM_NHL_PLAYER_DRAWS"], os.environ[USAGE_FLAG] = "1", flag
            draws[name] = P.produce(game, as_of, source=src)
        layer = {k: d.inputs_stamp.get("player_layer", {}) for k, d in draws.items()}
        if any("skipped" in x for x in layer.values()):
            skipped.append((rec["suffix"], {k: x.get("skipped") for k, x in layer.items()}))
            continue
        for fam in FAMS:
            for q in rec["families"].get(fam, {}).get("quotes", []):
                if not (q["bid"] and q["ask"] and 0 < q["bid"] <= q["ask"] < 1):
                    continue
                leg = L.parse_ticker(q["ticker"])
                p = {k: PR.price_leg(d, leg)["p"] for k, d in draws.items()}
                if p["base"] is None or p["new"] is None:
                    continue
                before = rec["tip"] < BEFORE
                yes = int(q["result"] == "yes") if before and q.get("result") in ("yes", "no") else None
                rows.append(dict(game=rec["suffix"], tip=rec["tip"], fam=fam, ticker=q["ticker"], mid=(q["bid"] + q["ask"]) / 2,
                                 base=p["base"], new=p["new"], yes=yes, before=before))
        print(rec["suffix"], flush=True)
    pd.DataFrame(rows).to_pickle(safe_out(Path(out)))
    print("skipped", len(skipped), skipped[:5])


def summary(df: pd.DataFrame) -> str:
    lines = ["| family | games before 11-01? | quotes | games | mean abs distance to mid, base → new (cents) | lean (ours − mid), base → new (cents) | happened | mid | base | new |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for fam in FAMS:
        for label, d in (("before", df[(df.fam == fam) & df.before]), ("after", df[(df.fam == fam) & ~df.before]), ("all", df[df.fam == fam])):
            if d.empty:
                continue
            res = d[d.yes.notna()]
            paid = f"{res.yes.mean():.4f} | {res.mid.mean():.4f} | {res.base.mean():.4f} | {res.new.mean():.4f}" if label == "before" else "— | — | — | —"
            lines.append(f"| {fam} | {label} | {len(d)} | {d.game.nunique()} | {100 * (d.base - d.mid).abs().mean():.3f} → {100 * (d.new - d.mid).abs().mean():.3f} | "
                         f"{100 * (d.base - d.mid).mean():+.3f} → {100 * (d.new - d.mid).mean():+.3f} | {paid} |")
    return "\n".join(lines)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
    print(summary(pd.read_pickle(sys.argv[2])))
