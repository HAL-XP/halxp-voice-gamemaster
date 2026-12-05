#!/usr/bin/env bash
# The table on a rented server (docs/plan_cloud.html), Ubuntu 24.04, run as root once the code is in /opt/dnd
# (tools/cloud_push.sh copies it from the PC). Idempotent: run it again after an update.
#   DOMAIN=table.example.fr bash /opt/dnd/deploy/install.sh
# What it does: a "dnd" user, Python and its libraries in a venv, ffmpeg, the claude program, Caddy (the real certificate,
# in front of the table), the dnd service that keeps the table running. Secrets stay in /opt/dnd/.credentials (copied
# from the PC, never in git) and /etc/dnd.env.
set -euo pipefail
DOMAIN="${DOMAIN:?DOMAIN=nom.de.domaine}"
APP=/opt/dnd
[ -f "$APP/server/app.py" ] || { echo "le code doit être dans $APP"; exit 1; }

export DEBIAN_FRONTEND=noninteractive
apt-get update -q
apt-get install -y -q python3 python3-venv ffmpeg curl ca-certificates debian-keyring debian-archive-keyring apt-transport-https gnupg rsync
if ! command -v caddy >/dev/null; then          # Caddy's own repository (https://caddyserver.com/docs/install#debian-ubuntu-raspbian)
  curl -1sLf https://dl.cloudsmith.io/public/caddy/stable/gpg.key | gpg --dearmor --yes -o /usr/share/keyrings/caddy-stable-archive-keyring.gpg
  curl -1sLf https://dl.cloudsmith.io/public/caddy/stable/debian.deb.txt > /etc/apt/sources.list.d/caddy-stable.list
  apt-get update -q && apt-get install -y -q caddy
fi

id dnd >/dev/null 2>&1 || useradd --system --create-home --home-dir /home/dnd --shell /bin/bash dnd
chown -R dnd:dnd "$APP"
sudo -u dnd python3 -m venv "$APP/.venv"
sudo -u dnd "$APP/.venv/bin/pip" install -q --upgrade pip
sudo -u dnd "$APP/.venv/bin/pip" install -q -r "$APP/deploy/requirements.txt"
if ! sudo -u dnd bash -lc 'command -v claude' >/dev/null; then          # the GM's program; its login is done once by hand (deploy/README in the plan)
  sudo -u dnd bash -lc 'curl -fsSL https://claude.ai/install.sh | bash' || echo "claude : installation à refaire à la main"
fi

[ -f /etc/dnd.env ] || install -m 640 -o root -g dnd "$APP/deploy/dnd.env" /etc/dnd.env
sed "s/{DOMAIN}/$DOMAIN/" "$APP/deploy/Caddyfile" > /etc/caddy/Caddyfile
install -m 644 "$APP/deploy/dnd.service" /etc/systemd/system/dnd.service

if [ -d /run/systemd/system ]; then
  systemctl daemon-reload
  systemctl enable --now dnd caddy
  systemctl restart dnd caddy
  echo "Table en ligne : https://$DOMAIN/"
else
  echo "pas de systemd (un conteneur de test) : démarrer à la main"
fi
