"""W156.1: the fixture whose 155.2 render is pinned byte for byte (tests/fixtures/w156_1_w155_2_render_golden.txt, captured from e5bc7ec BEFORE any 156.1 edit)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_w155_2_prod_counterfactual as t  # noqa: E402


def render_155_2(tmp_path):
    orders = [t.order_row("n1", t.TK_NBA, dt=0), t.order_row("n2", t.TK_NBA, dt=600, py=0.40), t.order_row("n3", t.TK_NBA, side="no", dt=1200, py=0.60, arm="RIDE"),
              t.order_row("f1", t.TK_NFL, sport="nfl")]
    fake = t.Prod({t.TK_NBA},
                  {t.TK_NBA: [t.trade(10, 49, count=25), t.trade(1210, 41, count=3, taker="yes")]},
                  {t.TK_NBA: [t.candle(30, 49, 51), t.candle(75, 52, 54), t.candle(690, 39, 41), t.candle(750, 41, 43), t.candle(1230, 39, 41), t.candle(1290, 38, 40)]})
    res = t.run(tmp_path, fake, orders, [("n1", 60), ("n2", 660), ("n3", 1260)])
    res["read_utc"] = "2026-12-10T06:00:00Z"
    return t.pc.render(res)
