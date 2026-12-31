"""W187.3: the four "POLLER ON" lines of muse_live_refresh.yml, flipped together (the window runs this; a test runs it on a copy).
  python3 scripts/muse_poller_on.py [PATH]      PATH defaults to the live workflow. A file already on is left as it is; anything else refuses."""
from __future__ import annotations

import sys
from pathlib import Path

WORKFLOW = Path(__file__).resolve().parents[1] / ".github" / "workflows" / "muse_live_refresh.yml"
EDITS = [
    ("""    - cron: '52 23 * * *'
    - cron: '37 4 * * *'
    # POLLER ON (1 of 4): delete the two crons above and use these, which only revive the chain
    # - cron: '7 8 * * *'
    # - cron: '7 14 * * *'
""", """    # POLLER ON (1 of 4): these only revive the chain
    - cron: '7 8 * * *'
    - cron: '7 14 * * *'
"""),
    ("""  # POLLER ON (2 of 4): lets a run start its successor
  # actions: write
""", """  actions: write   # POLLER ON (2 of 4): lets a run start its successor
"""),
    ("SCHEDULE_POLL: '0'   # POLLER ON (3 of 4): '10'", "SCHEDULE_POLL: '10'   # POLLER ON (3 of 4)"),
    ("timeout-minutes: 15   # POLLER ON (4 of 4): 360", "timeout-minutes: 360   # POLLER ON (4 of 4)"),
]


def turn_on(text: str) -> str:
    for old, new in EDITS:
        if text.count(old) == 0 and text.count(new) == 1:      # already on (the live file, since 12-30)
            continue
        if text.count(old) != 1:
            raise SystemExit(f"muse_poller_on: expected exactly one of {old.strip().splitlines()[0]!r}; nothing changed")
        text = text.replace(old, new)
    return text


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else WORKFLOW
    path.write_text(turn_on(path.read_text()))  # ledger-read-ok: one short workflow file
    print(f"poller on: {path}")
