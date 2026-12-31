"""W111.2 (B-077, DOCTRINE.md §1b, operator D-05): user-facing labels must not use
verdict words about a pattern that lost to the market. A losing pattern is
"fade arm closed (routed)", never "ruled out" / "no edge" / "loses to the market".

Allowlist: the registry enum tokens (RULED_OUT, ruled_out, NO EFFECT NET keys) contain
underscores or are status keys, not display text, and frozen result files are not scanned.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILES = [
    "04_EXECUTION/visual_dashboard/body.html",
    "04_EXECUTION/visual_dashboard/script.js",
    "scripts/web_dashboard.py",
    ".claude/commands/vision.md",
    ".claude/commands/status.md",
]
BANNED = re.compile(
    r"\bno edge\b|ruled out|disproven|not mispriced|loses? to the market|\bHARMFUL\b|can.?t beat the market",
    re.IGNORECASE,
)


def test_no_banned_verdict_words_in_user_facing_labels():
    hits = []
    for rel in FILES:
        for i, line in enumerate((ROOT / rel).read_text(encoding="utf-8").splitlines(), 1):
            if BANNED.search(line) and "does the model beat the market" not in line:
                hits.append(f"{rel}:{i}: {line.strip()[:120]}")
    assert not hits, "banned verdict words (DOCTRINE §1b):\n" + "\n".join(hits)


# W212 (Earl 12-30 21:04 and 21:23 PT): phrases that shrink "one game, every line, every arm, each at its own price and time".
SOURCES = ["CLAUDE.md", "02_ARCHITECTURE_DESIGN/DOCTRINE.md", "04_EXECUTION/ACTIVE_QUEUE.md", "04_EXECUTION/WINDOW_RULES.md",
           "04_EXECUTION/AUDITOR_BRIEF.md", "04_EXECUTION/WAVE_BLOCKS/COMMON_RULES.md", ".claude/commands/vision.md",
           ".claude/commands/strategic-handoff.md"]
SOURCES += [str(p.relative_to(ROOT)) for p in (ROOT / "src/prediction_market_bot/decision_trees/game_path").glob("*.py")]
DILUTED = re.compile(r"(pric\w+|prices?) (everything|every line|every bet|the whole board) the same way|one shared test|\b(one|single|same) price (for|throughout|across)", re.I)
ALLOWED = re.compile(r"dilution|\bnever\b", re.I)          # his own quote, or the rule against it


def diluted(text: str) -> list:
    return [x.strip()[:140] for x in text.splitlines() if DILUTED.search(x) and not ALLOWED.search(x)]


def test_no_diluted_vision_in_the_files_blocks_are_written_from():
    hits = {f: diluted((ROOT / f).read_text(encoding="utf-8")) for f in SOURCES if (ROOT / f).exists()}
    assert not {f: h for f, h in hits.items() if h}, hits


def test_the_check_fires_on_the_line_earl_caught():
    assert diluted("one game that prices everything the same way, the whole board it opens")
    assert diluted("the next wave builds one shared test") and not diluted("each line keeps its own price")
