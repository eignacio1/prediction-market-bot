#!/usr/bin/env python3
"""W141.7: put API_SPORTS_KEY on the box from a hidden terminal prompt. Run by the operator as:  ! python3 scripts/apisports_key_install.py

The key is read with getpass (no echo, not in shell history, not in argv), sent to the box on ssh's stdin, and appended to
/opt/prediction-market-bot/.env keeping that file's owner and mode. It is never printed, logged or written locally. An existing
API_SPORTS_KEY line is replaced, not duplicated. Afterwards one authenticated /status call prints only the plan and requests used.
"""
import getpass, subprocess, sys

HOST = "prediction-market-vps"
REMOTE = r'''set -e
cd /opt/prediction-market-bot
umask 077
IFS= read -r K
case "$K" in ""|*[[:space:]]*) echo "bad key shape" >&2; exit 2;; esac
[ -f .env ] || { echo ".env missing" >&2; exit 3; }
git check-ignore -q .env || { echo ".env is not git-ignored" >&2; exit 4; }
cp -p .env .env.new
grep -v '^API_SPORTS_KEY=' .env > .env.new || true
printf 'API_SPORTS_KEY=%s\n' "$K" >> .env.new
cat .env.new > .env && rm -f .env.new
echo "installed: .env now has $(grep -c '^API_SPORTS_KEY=' .env) API_SPORTS_KEY line, mode $(stat -c %a .env)"
PYTHONPATH=src venv/bin/python - <<'PY'
from pathlib import Path
from prediction_market_bot.c1_signal_ingestion import nba_apisports as AP
c = AP.Client(AP.load_key(Path(".env"), {}), AP.Budget(Path("data/raw/nba_apisports/budget.json")))
print("status:", c.status())
PY'''

k = getpass.getpass("API-Sports key (hidden, not stored locally): ").strip()
if not k:
    sys.exit("empty")
r = subprocess.run(["ssh", HOST, REMOTE], input=k + "\n", text=True)
sys.exit(r.returncode)
