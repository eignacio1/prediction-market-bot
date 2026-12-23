"""Aggregation web (operator 2026-10-21): ASSET_REGISTRY.toml (muse_group assets) validates, the builder injects it, nothing green."""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import build_visual_dashboard_html as bvd  # noqa: E402

WEB = ROOT / "02_ARCHITECTURE_DESIGN" / "ASSET_REGISTRY.toml"
OLD = ROOT / "02_ARCHITECTURE_DESIGN" / "QUAL_ARCHIVE" / "MUSE_WEB.json"


def test_source_file_validates():
    d = bvd.muse_web()
    assert d["ok"], d.get("error")
    assert d["sports"] == ["NFL", "NBA", "MLB", "NHL"]
    for sp in d["spokes"]:
        assert len(sp["states"]) == len(d["rings"])
        assert set(sp["states"]) <= set(bvd.MUSE_WEB_STATES)


def test_bad_state_is_rejected_not_drawn(tmp_path, monkeypatch):
    txt = WEB.read_text()
    assert '"built"' in txt
    fake = tmp_path / "02_ARCHITECTURE_DESIGN"
    fake.mkdir(parents=True)
    (fake / "ASSET_REGISTRY.toml").write_text(txt.replace('"built"', '"done"', 1))
    monkeypatch.setattr(bvd, "ROOT", tmp_path)
    assert bvd.muse_web()["ok"] is False


# Notes corrected since the move, old text -> new text. A note changes here on purpose or the test fails.
AMENDED = {  # W172.6 (2026-12-23): the fee table was rebuilt from Kalshi; the old one is kept for pinned scorers
    "R-068 is in the bot's code: quant/kalshi_fees.json - every net is after the exact fee":
        "R-068 is in the bot's code: quant/kalshi_fees_w92.json (pinned scorers); current fees come from Kalshi's endpoint",
}


def test_registry_web_matches_the_superseded_json():
    """The move was lossless: same 39 spokes, same states and notes as the history file."""
    old = json.loads(OLD.read_text())
    new = bvd.muse_web()
    assert new["ok"], new.get("error")
    key = lambda sp: (sp["sport"], sp["name"])
    assert sorted(map(key, new["spokes"])) == sorted(map(key, old["spokes"]))
    by = {key(sp): sp for sp in new["spokes"]}
    for sp in old["spokes"]:
        n = by[key(sp)]
        assert n["states"] == sp["states"] and n["tickets"] == sp["tickets"] and n["taxonomy"] == sp.get("taxonomy")
        assert n["notes"] == [AMENDED.get(x, x) for x in sp.get("notes", [""] * len(old["rings"]))]
    assert new["rings"] == old["rings"] and new["about"] == old["about"]


def test_build_injects_the_web(tmp_path):
    out = tmp_path / "vd.html"
    bvd.build(out)
    html = out.read_text()
    assert 'id="museweb"' in html and "function museWeb()" in html
    assert "__MUSEWEB__" not in html


def test_web_never_uses_green():
    # green is reserved for a cell that WINS (W82.2)
    vd = ROOT / "04_EXECUTION" / "visual_dashboard"
    css = (vd / "head.html").read_text()
    js = (vd / "script.js").read_text()
    web_css = css[css.index("AGGREGATION WEB"):css.index("@media print{")]
    web_js = js[js.index("function museWeb()"):]
    web_js = web_js[:web_js.index("\n}\n")]
    for tok in ("--good", "--s3"):  # --s3 is the palette's green series
        assert tok not in web_css and tok not in web_js


def test_pam_taxonomies_and_tickets_reach_the_graph():
    d = bvd.muse_web()
    assert set(d["taxonomy"]) == {"nfl", "nba", "mlb", "nhl"}
    nfl = {g["id"] for g in d["taxonomy"]["nfl"]["groups"]}
    # OL and DL stay per position (operator 2026-10-21 08:01 PT)
    assert {"LT", "LG", "C", "RG", "RT", "EDGE", "DT3", "NT", "DE5"} <= nfl
    for t in ("R-018", "R-024", "R-028"):
        assert d["tickets"][t]["title"]
