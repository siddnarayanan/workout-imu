#!/bin/bash
# Syncs lib/, main.py (and config.py if present) to the board, then starts
# main.py and attaches the REPL so you see live print output.
# Usage: tools/deploy.sh [serial-port]
set -e

cd "$(dirname "$0")/.."

PORT="${1:-/dev/cu.usbmodem31201}"

EXTRA=()
if [ -f config.py ]; then
  EXTRA=(+ fs cp config.py :)
else
  echo "warning: config.py not found; Wi-Fi/NTP will be skipped (see config.example.py)" >&2
fi

mpremote connect "$PORT" \
  fs cp -r lib : \
  + fs cp main.py : \
  "${EXTRA[@]}" \
  + exec --no-follow "import main" \
  + repl
