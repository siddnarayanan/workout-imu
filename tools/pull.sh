#!/bin/bash
# Copies new recordings from the board into recordings/ on this computer.
# Files already copied are skipped, and nothing is deleted from the board.
# This interrupts the running program, so stop and save any recording first.
# Usage: tools/pull.sh [serial-port]
set -e

cd "$(dirname "$0")/.."

PORT="${1:-auto}"
mkdir -p recordings

LISTING="$(mpremote connect "$PORT" fs ls :recordings)"
FILES="$(echo "$LISTING" | awk '$2 ~ /\.csv$/ {print $2}')"

COPIED=0
for f in $FILES; do
  [ -e "recordings/$f" ] && continue
  # Copy under a temporary name so an interrupted copy is retried next time.
  mpremote connect "$PORT" fs cp ":recordings/$f" "recordings/$f.part"
  mv "recordings/$f.part" "recordings/$f"
  COPIED=$((COPIED + 1))
done
echo "Copied $COPIED new recording(s) to recordings/"

# Restart the board so main.py runs again.
mpremote connect "$PORT" reset
