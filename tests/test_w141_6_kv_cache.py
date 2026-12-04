"""W141.6 (GG-2014): KeyedJsonl replaces the forward report's single-document cache. Old = dict loaded from / dumped to one JSON file;
new = offsets in memory, one line per write. Same lookups, same persisted content, a fraction of the memory."""
import json
import random
import sys
import tracemalloc
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import demo_fill_forward_report as rpt  # noqa: E402
from prediction_market_bot.kv_jsonl import KeyedJsonl  # noqa: E402


def _rec(i):
    return {"status": "executed", "fills": float(i % 3), "side": "yes", "price": 0.5, "settled": i % 2 == 0, "won": i % 4 == 0,
            "last_update": "2026-11-06T02:00:00Z", "wire_side": "yes", "intended_side": "yes", "n": i}


def test_matches_a_dict_over_random_operations(tmp_path):
    rng = random.Random(7)
    ref, kv = {}, KeyedJsonl(tmp_path / "c.jsonl")
    for step in range(600):
        k = "o%d" % rng.randrange(80)
        if rng.random() < 0.6:
            ref[k] = _rec(step)
            kv[k] = ref[k]
        assert kv.get(k) == ref.get(k) and (k in kv) == (k in ref) and len(kv) == len(ref)
    assert list(kv.items()) == list(ref.items())          # same values, same first-seen order
    kv.close()
    again = KeyedJsonl(tmp_path / "c.jsonl")                # reopen: the file alone reproduces it
    assert list(again.items()) == list(ref.items())


def test_legacy_single_document_is_migrated_once_and_left_alone(tmp_path):
    legacy = tmp_path / "c.json"
    old = {"a": _rec(1), "b": _rec(2)}
    legacy.write_text(json.dumps(old))
    kv = KeyedJsonl(tmp_path / "c.jsonl", legacy_json=legacy)
    assert dict(kv.items()) == old and list(kv.items()) == list(old.items())
    kv["c"] = _rec(3)
    kv.close()
    assert json.loads(legacy.read_text()) == old            # legacy untouched
    assert len(KeyedJsonl(tmp_path / "c.jsonl", legacy_json=legacy)) == 3   # keyed file wins once it exists


def test_corrupt_legacy_is_an_empty_cache_as_before(tmp_path):
    (tmp_path / "c.json").write_text("{not json")
    assert len(KeyedJsonl(tmp_path / "c.jsonl", legacy_json=tmp_path / "c.json")) == 0


def test_torn_last_line_is_skipped_and_does_not_swallow_the_next_write(tmp_path):
    p = tmp_path / "c.jsonl"
    kv = KeyedJsonl(p)
    kv["a"] = _rec(1)
    kv.close()
    with open(p, "ab") as fh:
        fh.write(b'{"k":"b","v":{"half')                    # killed mid-write
    kv = KeyedJsonl(p)
    assert "b" not in kv and kv.get("a") == _rec(1)
    kv["c"] = _rec(3)
    kv.close()
    again = KeyedJsonl(p)
    assert again.get("c") == _rec(3) and again.get("a") == _rec(1) and "b" not in again


def test_compact_keeps_values_and_order_and_shrinks_the_file(tmp_path):
    p = tmp_path / "c.jsonl"
    kv = KeyedJsonl(p)
    for r in range(5):
        for i in range(10):
            kv["o%d" % i] = _rec(r * 100 + i)
    kv._wfh.flush()
    before = p.stat().st_size
    want = list(kv.items())
    assert kv.dead_lines == 40 and kv.compact() is False     # under the dead-line floor: untouched
    assert kv.compact(force=True) is True
    assert list(kv.items()) == want and kv.dead_lines == 0 and p.stat().st_size < before
    kv["o3"] = _rec(999)                                     # still writable after compaction
    kv.close()
    assert KeyedJsonl(p).get("o3") == _rec(999)


class _Client:
    """Venue stand-in: order state depends on the order id, so old and new see the same answers."""
    def __init__(self):
        self.calls = 0

    def _get(self, path, authenticated=False):
        self.calls += 1
        if path.startswith("/portfolio"):
            n = int(path.rsplit("o", 1)[1])
            return True, {"order": {"status": "executed" if n % 3 else "canceled", "side": "yes", "action": "buy", "fill_count": n % 3,
                                    "yes_price": 60, "no_price": 40, "last_update_time": "2026-11-06T02:00:00Z"}}
        return True, {"market": {"result": "yes" if hash(path) % 2 == 0 else "no", "status": "finalized"}}


def test_lookup_fill_flow_is_identical_cold_and_after_n_runs(tmp_path):
    oids = ["o%d" % i for i in range(40)]
    sides = {o: ("yes" if int(o[1:]) % 2 else "no") for o in oids}
    legacy = tmp_path / "old.json"
    new_p = tmp_path / "new.jsonl"
    for run in range(4):                                     # run 0 is a cold start; later runs reuse what the earlier ones left
        ca, cb = _Client(), _Client()
        old = json.loads(legacy.read_text()) if legacy.exists() else {}      # the replaced code path, verbatim
        new = KeyedJsonl(new_p)
        got_old = [rpt.lookup_fill(ca, o, "T-" + o, old, sides[o]) for o in oids[: 10 * (run + 1)]]
        got_new = [rpt.lookup_fill(cb, o, "T-" + o, new, sides[o]) for o in oids[: 10 * (run + 1)]]
        legacy.write_text(json.dumps(old))
        new.compact()
        new.close()
        assert got_old == got_new and ca.calls == cb.calls                   # same answers, same venue calls
        assert dict(KeyedJsonl(new_p).items()) == json.loads(legacy.read_text())
    assert list(KeyedJsonl(new_p).items()) == list(json.loads(legacy.read_text()).items())


def test_rescore_cache_accepts_the_keyed_store(tmp_path):
    raw = {"a": {"side": "yes", "settled": True, "won": True}, "b": {"side": "no", "settled": False}}
    kv = KeyedJsonl(tmp_path / "c.jsonl")
    for k, v in raw.items():
        kv[k] = v
    want = rpt.rescore_cache(dict(raw), {"a": "no", "b": "no"})
    assert rpt.rescore_cache(kv, {"a": "no", "b": "no"}) == want


def test_peak_memory_is_a_fraction_of_the_single_document(tmp_path):
    legacy = tmp_path / "c.json"
    big = {"order-%06d" % i: _rec(i) for i in range(40000)}
    legacy.write_text(json.dumps(big))
    kv0 = KeyedJsonl(tmp_path / "c.jsonl", legacy_json=legacy)    # build the keyed file once (the migration run)
    kv0.close()
    del big

    tracemalloc.start()
    old = json.loads(legacy.read_text())
    n = sum(1 for k in old if (old[k] or {}).get("settled"))
    old_peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    del old

    tracemalloc.start()
    kv = KeyedJsonl(tmp_path / "c.jsonl")
    m = sum(1 for k in list(kv._off) if kv.get(k).get("settled"))
    new_peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    print("PEAKS old=%d new=%d ratio=%.3f" % (old_peak, new_peak, new_peak / old_peak))
    assert n == m
    assert new_peak < old_peak * 0.25, (old_peak, new_peak)
