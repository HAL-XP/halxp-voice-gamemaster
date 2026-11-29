#!/usr/bin/env sh
# Starts the table. Open the address it prints, on this computer or on a phone on the same wifi.
cd "$(dirname "$0")" && exec python3 -m server.app
