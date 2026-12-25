"""W180.5: one game, every listed skater: today's chance, the usage layer's, Kalshi's mid, and what moved it.

    python3 sheet.py STORE OUT.md [EVENT_SUFFIX]       # default: the latest quoted game before 2026-11-01
"""
import gzip
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
from prediction_market_bot.board_draws import box_sources as BS, legs as L, price as PR, producers as P  # noqa: E402
from prediction_market_bot.nhl_engine import player_layer_v1 as PL, player_usage_nhl as U  # noqa: E402

QUOTES = ROOT / "12_EXPLORATORY/nhl_props_shape/out/collected_nhl_props.jsonl.gz"


def main(store: str, out: str, suffix: str = "") -> None:
    src = BS.NhlBoxSource(store_root=store, muse_dir=str(ROOT / "qualitative_data/archive_vendor/snapshots/live/nhl"))
    games = sorted((json.loads(x) for x in gzip.open(QUOTES, "rt")), key=lambda r: r["tip"])
    games = [r for r in games if r["tip"] < "2026-11-01" and r["families"].get("KXNHLPTS", {}).get("quotes")]
    rec = next((r for r in games if r["suffix"] == suffix), games[-1])
    game = P.parse_game("nhl", rec["suffix"])
    game = P.Game("nhl", game.event, game.away, game.home, src.tip_for(game))
    as_of = datetime.strptime(rec["decision"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    seen = {}
    real = U.apply

    def spy(root, seasons, box, sides, league, season):
        res = real(root, seasons, box, sides, league, season)
        seen.update(before=sides, after=res[0], box=box)
        return res

    U.apply = spy
    draws = {}
    for name, flag in (("old", "0"), ("new", "1")):
        os.environ["PM_NHL_PLAYER_DRAWS"], os.environ[U.USAGE_FLAG] = "1", flag
        draws[name] = P.produce(game, as_of, source=src)
    _box, names = PL.read_store(store, src._rows.seasons, as_of)
    sched = src._sched(game)
    mids = {}
    for fam in ("KXNHLGOAL", "KXNHLPTS"):
        for q in rec["families"].get(fam, {}).get("quotes", []):
            if q["bid"] and q["ask"] and 0 < q["bid"] <= q["ask"] < 1:
                leg = L.parse_ticker(q["ticker"])
                p = {k: PR.price_leg(d, leg)["p"] for k, d in draws.items()}
                mids[q["ticker"]] = (fam, leg, p, (q["bid"] + q["ask"]) / 2)
    lines = [f"# One game: {rec['suffix']} (priced {rec['decision']}, Kalshi = bid/ask midpoint at that time)\n",
             "Ice share = the skater's share of the team's listed even-strength (EV) or power-play (PP) time, old → new. Old PP share is ice time "
             "squared among the top 12; new is read from shifts of games already played. The new chance also uses the skater's position (forward or defence) "
             "as the fallback rate. Linemates are not used (RESULT_W180_5.md).\n",
             "Why the numbers move: defencemen's goal chances fall (they are now shrunk toward the defence's rate, not the league's); forwards on a recent "
             "power-play unit rise with their PP share, and players off it fall.\n"]
    for side, team_key in (("away", "away_team_id"), ("home", "home_team_id")):
        before, after = seen["before"][side][0], seen["after"][side][0]
        group = dict(zip(seen["box"].player_id.astype(int), seen["box"]["group"]))
        label = lambda pid: " ".join(names.get(pid, ("", str(pid))))
        lines.append(f"\n## {side}: {getattr(game, side)}\n\n| skater | pos | EV share | PP share | 1+ goal old / new / Kalshi | 1+ point old / new / Kalshi | 2+ points old / new / Kalshi |\n|---|---|---|---|---|---|---|")
        rows = []
        for b, a in zip(before, after):
            pid = int(b.pid)
            cells = {}
            for t, (fam, leg, p, mid) in mids.items():
                if leg.side != side or leg.player not in PL.kalshi_codes(*names.get(pid, ("", ""))):
                    continue
                cells[(fam, int(leg.line))] = f"{p['old']:.3f} / {p['new']:.3f} / {mid:.3f}" if p["old"] is not None and p["new"] is not None else "—"
            rows.append((a.ev_share, f"| {label(pid)} | {'D' if group.get(pid) == 'defense' else 'F'} | {b.ev_share:.3f} → {a.ev_share:.3f} | {b.pp_share:.3f} → {a.pp_share:.3f} | "
                         f"{cells.get(('KXNHLGOAL', 1), '—')} | {cells.get(('KXNHLPTS', 1), '—')} | {cells.get(('KXNHLPTS', 2), '—')} |"))
        lines += [r for _s, r in sorted(rows, reverse=True)]
    safe_out(Path(out).resolve()).write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main(*sys.argv[1:])
