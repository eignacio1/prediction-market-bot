"""W132.1 / GG-2014: combo fetch filters while paging (80,000 dicts were held to keep ~8) and still counts every combo."""
import io, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import nba_combo_shadow as S


def _m(t, ev):
    return {"ticker": t, "mve_selected_legs": [{"event_ticker": ev}]}


def test_keep_filters_while_paging_and_counts_all(monkeypatch):
    pages = [{"markets": [_m("a", "KXNBAGAME-26NOV28AAABBB"), _m("b", "KXNFLGAME-X"), {"ticker": "c"}], "cursor": "n"},
             {"markets": [_m("d", "KXNBAGAME-26NOV28CCCDDD")], "cursor": ""}]
    it = iter(pages)
    monkeypatch.setattr(S.urllib.request, "urlopen", lambda *a, **k: io.StringIO(json.dumps(next(it))))
    seen = {}
    out = S.fetch_open_combos(keep=S.same_game, seen=seen)
    assert [m["ticker"] for m in out] == ["a", "d"] and seen["fetched"] == 3   # "c" has no legs, not a combo


def test_page_size_is_small_and_coverage_unchanged(monkeypatch):
    """W134.1: 250 per page (peak memory) x 320 pages = the same 80,000 markets as 1000 x 80."""
    import urllib.parse
    seen_q = []
    monkeypatch.setattr(S.urllib.request, "urlopen", lambda req, **k: (seen_q.append(urllib.parse.parse_qs(urllib.parse.urlparse(req.full_url).query)), io.StringIO(json.dumps({"markets": [], "cursor": ""})))[1])
    S.fetch_open_combos()
    assert seen_q[0]["limit"] == ["250"] and S.PAGE_SIZE * 320 == 80000
