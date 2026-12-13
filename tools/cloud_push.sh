#!/usr/bin/env bash
# Sends the family's table to the rented server, then installs it (docs/plan_cloud.html, step 5).
# Everything the table needs: the code, the data (sheets, campaigns, tables, the books' pack), the sounds and pictures,
# the secrets (.credentials), and the game journals; not the caches nor the tests (runtime/), nor git's history.
# Run again to send an update: the server's own sheets and campaigns are kept unless FULL=1 (first time, or the PC is the reference).
#   SERVER=root@1.2.3.4 DOMAIN=table.example.fr bash tools/cloud_push.sh
set -euo pipefail
SERVER="${SERVER:?SERVER=root@adresse}"
DOMAIN="${DOMAIN:?DOMAIN=nom.de.domaine}"
cd "$(dirname "$0")/.."
SSH=(ssh ${SSH_OPTS:-})          # SSH_OPTS: a port or a key (the test's container)
KEEP=()
if [ "${FULL:-0}" != "1" ]; then          # what the players changed online stays as it is online
  KEEP=(--exclude=./data/characters --exclude=./data/campaigns --exclude=./data/tables --exclude=./data/bastions --exclude=./data/voix_choix.json)
fi
# A game going on is never cut by an update (13 Dec 2026: one was, by a restart): refused unless FORCE=1
if [ "${FORCE:-0}" != "1" ]; then
  busy=$("${SSH[@]}" "$SERVER" 'for d in /opt/dnd/data/tables/*/; do id=$(basename "$d"); curl -s --max-time 5 "http://127.0.0.1:8443/t/$id/api/health" | grep -q "\"started\":true\|\"rassemblement\":\[" && echo "$id"; done; curl -s --max-time 5 http://127.0.0.1:8443/api/health | grep -q "\"started\":true" && echo "(table du serveur)"; true' 2>/dev/null || true)
  if [ -n "$busy" ]; then
    echo "une partie est en cours sur : $busy ; rien n'est envoyé (FORCE=1 pour passer outre)" >&2
    exit 3
  fi
fi
echo "envoi vers $SERVER..."
tar -czf - --exclude=./.git --exclude=./runtime --exclude=./.venv --exclude='*/__pycache__' --exclude=./audio_cache \
    --exclude=./.claude --exclude=./.beads --exclude=./.dolt --exclude=./data/essai "${KEEP[@]}" \
    . runtime/sessions runtime/sauvegardes 2>/dev/null \
  | "${SSH[@]}" "$SERVER" 'mkdir -p /opt/dnd && tar -xzf - -C /opt/dnd'
"${SSH[@]}" "$SERVER" "DOMAIN=$DOMAIN bash /opt/dnd/deploy/install.sh"
