"""W162.4: demo_book_funnel_read on fixtures. Counts only; nothing touches a venue."""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import box_tasks  # noqa: E402
import demo_book_funnel_read as dbf  # noqa: E402

T0 = datetime(2026, 12, 17, 5, 0, tzinfo=timezone.utc)


def ts(day, hh, mm=0):
    return f"2026-12-{day:02d}T{hh:02d}:{mm:02d}:00Z"


def order(oid, t, ok=True, src="demo"):
    r = {"event": "arm_order", "ok": ok, "order_id": oid, "ts": t, "ticker": "KXNBAGAME-26DEC17AAABBB-AAA", "stake_usd": 5.0, "price_yes": 0.55}
    if src:
        r["book_at_submit"] = {"yes_bid": 0.5, "yes_ask": 0.6, "book_source": src}
    return r


def skip(reason, t, meta_demo=True):
    return {"event": "arm_skip", "reason": reason, "ts": t, **({"meta": {"book_source": "demo"}} if meta_demo else {})}


def write(p, rows):
    p.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    return p


class Venue:
    def __init__(self, fills):
        self.fills, self.calls = fills, []

    def __call__(self, path, params=None, authenticated=True):
        self.calls.append((path, authenticated, dict(params or {})))
        assert path == "/portfolio/fills" and authenticated
        i = int((params or {}).get("cursor") or 0)
        return True, {"fills": self.fills[i:i + 2], "cursor": str(i + 2) if i + 2 < len(self.fills) else ""}


def fill(oid, taker, t=None):
    return {"order_id": oid, "is_taker": taker, "created_time": t or ts(17, 20), "count_fp": "5.00", "yes_price_dollars": "0.55", "settled": "SECRET", "won": True}


def test_classify_and_flip_and_nights(tmp_path):
    g = write(tmp_path / "g.jsonl", [
        order("p0", ts(16, 20), src=None),                                   # production-priced, before the flip: not in the population
        skip("size_zero:x", ts(17, 6), meta_demo=False),                     # unrelated skip
        order("a", ts(17, 6)), order("b", ts(17, 7)), order("c", ts(17, 23), ok=False),   # night 12-17 (04Z-04Z)
        skip("demo_book_empty", ts(17, 8)), skip("demo_book_empty", ts(17, 9)), skip("demo_book_read_failed", ts(17, 10)),
        order("d", ts(18, 2)),                                               # 02Z on 12-18 is still the night of 12-17
        order("e", ts(18, 5)),                                               # 05Z on 12-18: night of 12-18
    ])
    pr = write(tmp_path / "p.jsonl", [order("q", ts(17, 7)), skip("placement:demo_book_empty", ts(17, 7, 5)), skip("placement:other", ts(17, 7, 6))])
    res = dbf.run({"game_arms": g, "props": pr}, None, None, 1.0, now=T0)
    assert res["flip_derived_utc"] == "2026-12-17T06:00:00Z"
    n = {r["night"]: r for r in res["per_night"]}
    assert n["2026-12-17"]["orders"] == 4 and n["2026-12-17"]["refused"] == 1                  # a b d + q ; c refused
    assert n["2026-12-17"][dbf.EMPTY] == 3 and n["2026-12-17"][dbf.FAILED] == 1               # 2 game + 1 props empty
    assert n["2026-12-18"]["orders"] == 1
    assert res["fills_pull"]["error"] == "no demo client"


def test_fills_join_counts_only_our_demo_orders_and_no_outcome_field_survives(tmp_path):
    g = write(tmp_path / "g.jsonl", [order("a", ts(17, 6)), order("b", ts(17, 7)), order("c", ts(18, 5))])
    pr = tmp_path / "none.jsonl"
    v = Venue([fill("a", False), fill("a", True), fill("zzz", True), fill("b", True), fill("c", False, ts(18, 6))])
    res = dbf.run({"game_arms": g, "props": pr}, v, None, 5.0, now=T0, clock=lambda: 0.0)
    n = {r["night"]: r for r in res["per_night"]}
    assert (n["2026-12-17"]["filled_orders"], n["2026-12-17"]["fill_rows"], n["2026-12-17"]["taker_rows"]) == (2, 3, 2)   # zzz is not ours
    assert n["2026-12-17"]["taker_share"] == 0.667 and n["2026-12-17"]["fills_per_order"] == 1.0
    assert (n["2026-12-18"]["filled_orders"], n["2026-12-18"]["taker_share"]) == (1, 0.0)
    assert res["fills_pull"]["complete"] and res["fills_pull"]["pages"] == 3
    out = dbf.render(res)
    assert "SECRET" not in out and "won" not in out.split("DBF_JSON")[1].replace("flip", "") and "0.55" not in out
    assert all(c[1] for c in v.calls) and all(c[0] == "/portfolio/fills" for c in v.calls)    # authenticated demo GETs only


def test_since_overrides_the_flip_and_an_empty_log_says_so(tmp_path):
    g = write(tmp_path / "g.jsonl", [order("a", ts(17, 6)), order("b", ts(18, 6))])
    res = dbf.run({"game_arms": g, "props": tmp_path / "x"}, None, datetime(2026, 12, 18, 0, 0, tzinfo=timezone.utc), 1.0, now=T0)
    assert [r["night"] for r in res["per_night"]] == ["2026-12-18"]
    empty = dbf.run({"game_arms": tmp_path / "no", "props": tmp_path / "no2"}, None, None, 1.0, now=T0)
    assert empty["per_night"] == [] and "has not reached" in dbf.render(empty)


def test_box_key_is_read_only_and_registered():
    cmd = box_tasks.TASKS["demo_book_funnel_read"]
    assert "scripts/demo_book_funnel_read.py" in cmd and "install" not in cmd and ">>" not in cmd and ">" not in cmd.replace("->", "")
    assert "MemoryMax" in cmd
