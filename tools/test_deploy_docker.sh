#!/usr/bin/env bash
# deploy/install.sh on a blank Ubuntu 24.04 (a Docker container, docs/plan_cloud.html step 3): the code as tools/cloud_push.sh
# would send it (the tracked files), the install, then the table behind Caddy answers in https, its websocket included.
# Usage: bash tools/test_deploy_docker.sh   (needs Docker; removes its container at the end)
set -euo pipefail
export MSYS_NO_PATHCONV=1          # Git Bash on Windows would turn /opt/dnd into a Windows path
cd "$(dirname "$0")/.."
NAME=dnd-deploy-test
STAGE=runtime/deploy_stage          # the files as cloud_push.sh sends them, laid out here and copied whole (tar inside an emulated ARM container fails)
rm -rf "$STAGE"; mkdir -p "$STAGE"
{ git ls-files; ls deploy/*; } | sort -u | tar -cf - -T - | tar -xf - -C "$STAGE"
docker rm -f "$NAME" >/dev/null 2>&1 || true
docker run -d --name "$NAME" --platform "${PLATFORM:-linux/amd64}" ubuntu:24.04 sleep 3600 >/dev/null          # PLATFORM=linux/arm64: an ARM server (Hetzner CAX)
trap 'docker rm -f "$NAME" >/dev/null 2>&1; rm -rf "$STAGE"' EXIT
docker exec "$NAME" mkdir -p /opt/dnd
docker cp "$STAGE/." "$NAME":/opt/dnd
docker exec "$NAME" bash -c 'apt-get update -q >/dev/null && apt-get install -y -q sudo >/dev/null'
echo "--- install"
docker exec -e DOMAIN=localhost "$NAME" bash /opt/dnd/deploy/install.sh 2>&1 | tail -5
echo "--- start"
docker exec -d "$NAME" bash -c 'cd /opt/dnd && set -a && . /etc/dnd.env && set +a && export DND_TTS=off DND_ENGINE=script DND_LIGHTS_RELAY_TOKEN=essai-relais && sudo -E -u dnd /opt/dnd/.venv/bin/python -m server.app > /tmp/dnd.log 2>&1'
docker exec -d "$NAME" bash -c 'caddy run --config /etc/caddy/Caddyfile > /tmp/caddy.log 2>&1'
docker exec "$NAME" bash -c 'for i in $(seq 1 60); do curl -sk https://localhost/api/health >/dev/null && break; sleep 1; done
  echo "health: $(curl -sk https://localhost/api/health | head -c 160)"
  echo "page: $(curl -sk -o /dev/null -w "%{http_code}" https://localhost/)"
  /opt/dnd/.venv/bin/python - <<EOF
import asyncio, ssl, websockets
ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
async def go():
    try:
        async with websockets.connect("wss://localhost/lights-relay", ssl=ctx, additional_headers={"x-relay-token": "faux"}) as ws:
            print("relay: accepted (wrong)")
    except websockets.exceptions.InvalidStatus as e:
        print("relay with a wrong token: refused", e.response.status_code)
    async with websockets.connect("wss://localhost/lights-relay", ssl=ctx, additional_headers={"x-relay-token": "essai-relais"}) as ws:
        print("relay with the right token: accepted through Caddy (a websocket passes the proxy)")
    try:
        async with websockets.connect("wss://localhost/ws", ssl=ctx) as ws:
            print("ws without an account: accepted (wrong)")
    except websockets.exceptions.InvalidStatus as e:
        print("the table without an account: refused", e.response.status_code, "(Google accounts on)")
    import urllib.request
    try:
        urllib.request.urlopen(urllib.request.Request("https://localhost/api/characters"), context=ctx)
        print("characters without an account: shown (wrong)")
    except Exception as e:
        print("characters without an account: refused", getattr(e, "code", e))
asyncio.run(go())
EOF
  echo "claude: $(sudo -u dnd bash -lc "claude --version" 2>&1 | head -1)"
  tail -3 /tmp/dnd.log'
