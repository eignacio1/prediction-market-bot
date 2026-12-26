"""Rolling backlog (operator 2026-10-30): one reader, grouped in the file's order, bad input is an error not a blank."""
import json
import pathlib
import subprocess
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import rolling_backlog as rb  # noqa: E402


def _t(i, status, order, **kw):
    return {"id": i, "order": order, "status": status, "title": f"title {i}", **kw}


def _write(root, d):
    f = root / rb.SRC
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(d if isinstance(d, str) else json.dumps(d))


def _doc(tickets):
    return {"as_of": "2026-10-30T00:00Z", "ranking": ["a", "b"], "statuses": {"NOW": "in the wave"}, "tickets": tickets}


def test_real_file_validates():
    d = rb.load(ROOT)
    assert d["ok"], d.get("error")
    assert len(d["tickets"]) >= 1


def test_grouping_and_order_on_a_fixture(tmp_path):
    _write(tmp_path, _doc([
        _t("X-3", "LATER", 3), _t("X-1", "NOW", 1), _t("X-5", "DONE", 5),
        _t("X-2", "NOW", 2), _t("X-4", "PARKED", 4), _t("X-6", "NEXT", 6),
    ]))
    d = rb.load(tmp_path)
    assert d["ok"]
    assert [g for g, _ in d["groups"]] == ["NOW", "NEXT", "LATER", "PARKED", "DONE"]
    by = {g: [t["id"] for t in ts] for g, ts in d["groups"]}
    assert by == {"NOW": ["X-1", "X-2"], "NEXT": ["X-6"], "LATER": ["X-3"], "PARKED": ["X-4"], "DONE": ["X-5"]}


@pytest.mark.parametrize("bad", [
    "{not json",
    "[]",
    {"as_of": "x", "ranking": [], "tickets": []},
    {"ranking": [], "tickets": [{"id": "a", "order": 1, "status": "NOW", "title": "t"}]},
])
def test_malformed_file_is_ok_false(tmp_path, bad):
    _write(tmp_path, bad)
    d = rb.load(tmp_path)
    assert d["ok"] is False and d["error"]


def test_missing_file_is_ok_false(tmp_path):
    d = rb.load(tmp_path)
    assert d["ok"] is False and "FileNotFoundError" in d["error"]


def test_duplicate_id_order_and_bad_status_rejected(tmp_path):
    for tickets in (
        [_t("A", "NOW", 1), _t("A", "NOW", 2)],
        [_t("A", "NOW", 1), _t("B", "NOW", 1)],
        [_t("A", "SOON", 1)],
        [_t("A", "NOW", "1")],
    ):
        _write(tmp_path, _doc(tickets))
        assert rb.load(tmp_path)["ok"] is False


def test_markdown_render_greys_done_and_keeps_order(tmp_path):
    _write(tmp_path, _doc([_t("X-1", "DONE", 1, why="w"), _t("X-2", "NOW", 2)]))
    md = rb.render_md(rb.load(tmp_path))
    assert md.index("## NOW") < md.index("## DONE")
    assert "~~title X-1~~" in md and "**why:** w" in md


def test_committed_markdown_matches_the_json():
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "rolling_backlog.py"), "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr


# ---- subjects (operator 12-25 11:45 PT: "XXX is done, confirm receipt and set up next wave ... the running backlog so far has been mute")
def _s(id_, status, order, needs=(), **kw):
    return dict(id=id_, status=status, order=order, area="NBA", pillar="DEPTH", subject=f"subject {id_}", today="1", exit="e", needs=list(needs), then="t", **kw)


def _with(tmp_path, subs, closed=5, queue="## ✅ Wave 5, closed\n"):
    d = _doc([_t("A", "LATER", 1)])
    d.update(subjects=subs, closed_wave=closed)
    _write(tmp_path, d)
    (tmp_path / rb.QUEUE).write_text(queue, encoding="utf-8")
    return rb.load(tmp_path)


def test_draw_gives_what_can_start_and_names_what_blocks_the_rest(tmp_path):
    d = _with(tmp_path, [_s("S-1", "DONE", 1, result="r"), _s("S-2", "NEXT", 3, ["S-1"]), _s("S-3", "NEXT", 2, ["S-2"]), _s("S-4", "NOW", 4)])
    ready, waiting = rb.draw(d)
    assert [x["id"] for x in ready] == ["S-2"] and [(x["id"], m) for x, m in waiting] == [("S-3", ["S-2"])]


def test_backlog_behind_the_queue_or_thin_is_said(tmp_path):
    many = [_s(f"S-{i}", "NEXT", i) for i in range(1, 8)]
    assert rb.behind(_with(tmp_path, many), tmp_path) == []
    assert "stopped at Wave 4" in rb.behind(_with(tmp_path, many, closed=4), tmp_path)[0]
    assert "still marked running" in rb.behind(_with(tmp_path, many + [_s("S-5.1", "NOW", 9)]), tmp_path)[0]
    assert "only 2 subjects" in rb.behind(_with(tmp_path, many[:2]), tmp_path)[0]


def test_a_subject_needs_a_number_a_known_dependency_and_a_result_when_done(tmp_path):
    assert _with(tmp_path, [_s("S-1", "NEXT", 1, ["S-9"])])["ok"] is False
    assert _with(tmp_path, [_s("S-1", "DONE", 1)])["ok"] is False
    assert _with(tmp_path, [dict(_s("S-1", "NEXT", 1), today="")])["ok"] is False


def test_joining_work_is_done_only_when_the_code_shows_it():
    from scripts import rolling_backlog as rb
    x = dict(id="S-21", status="DONE", joins=True, moves="cells 9999")
    assert "not finished" in rb.not_moved({"subjects": [x]})[0]
    assert "does not exist" in rb.not_moved({"subjects": [dict(x, moves="test tests/nope.py")]})[0]
    assert rb.not_moved({"subjects": [dict(x, moves="cells 0")]}) == []


def test_the_freeze_draws_only_joining_work():
    from scripts import rolling_backlog as rb
    a = dict(id="S-1", status="NEXT", order=1, needs=[])
    ready, waiting = rb.draw({"build_freeze": {"on": True}, "subjects": [a, dict(a, id="S-2", order=2, joins=True)]})
    assert [x["id"] for x in ready] == ["S-2"] and waiting[0][0]["id"] == "S-1"
