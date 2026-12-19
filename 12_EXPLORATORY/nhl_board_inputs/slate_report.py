"""W163.5: per-game report of one NHL slate through the real producer: lam_h / lam_a, features_as_of, which Muse snapshot each game's goalie used, and
whether the named starter moved the rate. Usage: python3 slate_report.py <store_root> <muse_dir> <YYYY-MM-DD> <as_of_utc>   (read-only; writes nothing)"""
import sys
import time
from datetime import timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
import pandas as pd  # noqa: E402
from prediction_market_bot.board_draws import box_sources as BS, producers as PR  # noqa: E402
from prediction_market_bot.nhl_engine.frozen import KALSHI_TO_STORE  # noqa: E402

store, muse, day, as_of = sys.argv[1], sys.argv[2], sys.argv[3], PR.utc(sys.argv[4])
src = BS.NhlBoxSource(store_root=store, muse_dir=muse)
sched = src._load()[1].schedule
inv = {v: k for k, v in KALSHI_TO_STORE.items()}
d = pd.Timestamp(day)
t0 = time.time()
for _, m in sched[(sched["game_date_et"].astype(str) == day) & (sched["game_type"] == 2)].sort_values("start_time_utc").iterrows():
    ev = f"{d:%y}{BS.MON[d.month - 1]}{d:%d}{inv.get(m['away'], m['away'])}{inv.get(m['home'], m['home'])}"
    g = PR.parse_game("nhl", ev)
    g = PR.Game("nhl", g.event, g.away, g.home, src.tip_for(g))
    try:
        out = PR.produce(g, as_of, source=src, n_draws=4000)
    except PR.ProducerSkip as e:
        print(ev, "SKIP", e)
        continue
    s = out.inputs_stamp
    gl = s["goalie"]
    print(f"{ev:16s} lam {s['rates']['lam_h']:.3f}/{s['rates']['lam_a']:.3f} feat<= {s['game_features']['timestamp']} snapshot {gl['snapshot_at_utc']} "
          f"home={(gl['home'] or {}).get('name')} {gl['rate_source']['h']} | away={(gl['away'] or {}).get('name')} {gl['rate_source']['a']}")
print(f"{time.time() - t0:.1f}s")
