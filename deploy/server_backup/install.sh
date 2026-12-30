#!/bin/bash
# server_backup_install (GG-2197). Run on the operator's Mac, from the main project folder, ONLY after he says yes to that exact name.
#   deploy/server_backup/install.sh check       what is there now; changes nothing (the default)
#   deploy/server_backup/install.sh install     key + server line + workflow; safe to run again, it makes a new key and drops the old line
#   deploy/server_backup/install.sh uninstall   takes the server line, the key and the workflow away; every upload stays
# The private key is made here, goes straight into the private repo's secrets, and is removed from this Mac. It is never printed.
set -euo pipefail
REPO="${BACKUP_REPO:-eignacio1/prediction-market-data}"
SSH_HOST="${BACKUP_SSH:-prediction-market-vps}"
BOX="${BACKUP_BOX_ROOT:-/opt/prediction-market-bot}"
AUTH="${BACKUP_AUTH:-.ssh/authorized_keys}"
TAG="server-backup-readonly"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; ROOT="$(cd "$HERE/../.." && pwd)"
RUN="${BACKUP_RUN:-systemd-run --scope -q -p MemoryMax=150M -p MemorySwapMax=0 nice -n 15 ionice -c3 $BOX/venv/bin/python scripts/server_backup.py serve}"
die() { echo "STOP: $1" >&2; exit 1; }
on_server() { ssh -o BatchMode=yes "$SSH_HOST" "$@"; }

line_for() { printf 'restrict,command="cd %s && exec %s" %s %s\n' "$BOX" "$RUN" "$(cut -d' ' -f1,2 "$1")" "$TAG"; }

drop_line() { on_server "umask 077; f=$AUTH; [ -f \$f ] || exit 0; cp -p \$f \$f.before-server-backup; grep -v ' $TAG\$' \$f > \$f.new || true; [ -s \$f.new ] || { rm -f \$f.new; echo 'refusing: no other key would be left'; exit 1; }; cat \$f.new > \$f; rm -f \$f.new"; }

put() {  # one file into the private repo
  local sha; sha="$(gh api "repos/$REPO/contents/$2" --jq .sha 2>/dev/null || true)"; [[ "$sha" =~ ^[0-9a-f]{40}$ ]] || sha=""
  base64 < "$1" | tr -d '\n' > "$T/b64"
  python3 -c 'import json,sys; d={"message":sys.argv[2],"content":open(sys.argv[1]).read()}; s=sys.argv[3]; d.update({"sha":s} if s else {}); print(json.dumps(d))' "$T/b64" "Server backup: $2" "$sha" > "$T/body"
  gh api -X PUT "repos/$REPO/contents/$2" --input "$T/body" --jq .content.path
}

case "${1:-check}" in
check)
  [ "$(gh api "repos/$REPO" --jq .private)" = true ] && echo "private repo: yes" || die "$REPO is not private"
  gh auth status 2>&1 | grep -qi workflow && echo "gh login may write workflows: yes" || echo "gh login may write workflows: NO. Run: gh auth refresh -s workflow"
  echo "server line present: $(on_server "grep -c ' $TAG\$' $AUTH || true")"
  on_server "test -f $BOX/scripts/server_backup.py" && echo "reader on the server: yes" || echo "reader on the server: NO, merge the PR first"
  gh api "repos/$REPO/contents/.github/workflows/server_backup.yml" --jq .path 2>/dev/null | grep -q '^\.github' && echo "workflow: installed" || echo "workflow: not installed"
  python3 "$ROOT/scripts/server_backup.py" alarm || true ;;
install)
  [ "$(gh api "repos/$REPO" --jq .private)" = true ] || die "$REPO is not private"
  on_server "test -f $BOX/scripts/server_backup.py" || die "the reader is not on the server yet: merge the PR and wait for the server to update"
  T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
  ssh-keygen -q -t ed25519 -N '' -C "$TAG" -f "$T/key"
  ADDR="$(ssh -G "$SSH_HOST" | awk '$1=="hostname"{print $2}')"
  HOST_KEY="$ADDR $(on_server "cut -d' ' -f1,2 ${BACKUP_HOST_PUB:-/etc/ssh/ssh_host_ed25519_key.pub}")"      # read over the login this Mac already trusts, not scanned
  drop_line
  line_for "$T/key.pub" | on_server "cat >> $AUTH"
  gh secret set SERVER_BACKUP_KEY -R "$REPO" < "$T/key"
  gh variable set SERVER_BACKUP_HOST -R "$REPO" --body "$ADDR"
  gh variable set SERVER_BACKUP_HOST_KEY -R "$REPO" --body "$HOST_KEY"
  put "$ROOT/scripts/ledger_copy.py" server_backup/bin/ledger_copy.py
  put "$ROOT/scripts/server_backup.py" server_backup/bin/server_backup.py
  put "$HERE/server_backup.yml" .github/workflows/server_backup.yml
  echo "-- the new key can do one thing only:"
  ssh -o BatchMode=yes -o IdentitiesOnly=yes -i "$T/key" "$SSH_HOST" "id; cat /etc/passwd" < /dev/null | head -c 200 || true
  echo; echo "INSTALLED. First run: GitHub > prediction-market-data > Actions > Server backup > Run workflow, between 8 PM and 8 AM." ;;
uninstall)
  T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
  drop_line; gh secret delete SERVER_BACKUP_KEY -R "$REPO" || true
  S="$(gh api "repos/$REPO/contents/.github/workflows/server_backup.yml" --jq .sha 2>/dev/null || true)"
  [[ "$S" =~ ^[0-9a-f]{40}$ ]] && gh api -X DELETE "repos/$REPO/contents/.github/workflows/server_backup.yml" -f message="Server backup: off" -f sha="$S" --jq .commit.sha
  echo "OFF. Uploads and the index are untouched." ;;
*) die "check, install or uninstall" ;;
esac
