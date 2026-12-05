#!/usr/bin/env bash
# Tail the emulator serial log. Use -f to follow it.
set -euo pipefail

LOG="$HOME/pocketbook-dev/eink-emulator/machines/pb629/pb629.serial.log"
if [ ! -f "$LOG" ]; then
    echo "Serial log not found. Start the emulator first." >&2
    exit 1
fi
if [ "${1:-}" = "-f" ]; then
    exec tail -f "$LOG"
fi
tail -n 80 "$LOG"
