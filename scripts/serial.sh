#!/usr/bin/env bash
# Connect to the guest serial console. Type commands and press Enter.
# Leave with Ctrl-] (socat's escape) or close the terminal.
set -euo pipefail

SOCK="$HOME/pocketbook-dev/eink-emulator/machines/pb629/pb629.serial.sock"
if [ ! -S "$SOCK" ]; then
    echo "Serial socket not found. Start the emulator first." >&2
    exit 1
fi
exec socat - UNIX-CONNECT:"$SOCK"
