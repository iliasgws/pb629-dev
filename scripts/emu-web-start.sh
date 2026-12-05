#!/usr/bin/env bash
# Start the emulator and the phone web screen.
set -euo pipefail

DEV="$HOME/pocketbook-dev/pb629-dev"
ROOT="$HOME/pocketbook-dev/eink-emulator"
QMP="$ROOT/machines/pb629/pb629.qmp.sock"

if ! { [ -S "$QMP" ] && "$ROOT/.venv/bin/python" \
    "$ROOT/scripts/eink-qmp.py" --machine pb629 status >/dev/null 2>&1; }; then
    "$DEV/scripts/emu-start.sh" >/dev/null 2>&1 || true
    sleep 2
fi

if ! ss -ltn | grep -q ':8090 '; then
    setsid -f python3 "$DEV/scripts/emu-web.py" </dev/null \
        >>"$DEV/logs/emu-web.log" 2>&1
    sleep 1
fi

IP="$(ip -4 route get 1.1.1.1 2>/dev/null | awk '{print $7; exit}')"
IP="${IP:-$(hostname -i 2>/dev/null | awk '{print $1}')}"
echo "PocketBook web screen: http://${IP}:8090/"
echo "Open this on your phone. Tap the screen to touch the reader."
echo "Pinch to zoom the page."
