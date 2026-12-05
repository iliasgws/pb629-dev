#!/usr/bin/env bash
# Launch the first app under USER'S in the reader's Apps screen.
# This assumes one development app. You can always tap Apps yourself.
set -euo pipefail

DEV="$(cd "$(dirname "$0")/.." && pwd)"
ROOT="$HOME/pocketbook-dev/eink-emulator"
QMP="$ROOT/.venv/bin/python"
Q="$ROOT/scripts/eink-qmp.py"

if ! "$DEV/scripts/guest.py" "true" >/dev/null 2>&1; then
    echo "The emulator is not running. Start it with scripts/emu-start.sh." >&2
    exit 1
fi

tap() {
    "$QMP" "$Q" --machine pb629 tap --size 758 1024 --hold 0.2 "$1" "$2" >/dev/null
    sleep 1.2
}

"$QMP" "$Q" --machine pb629 hmp 'sendkey home' >/dev/null
sleep 2
tap 678 940
sleep 1
"$QMP" "$Q" --machine pb629 hmp 'sendkey pgdn' >/dev/null
sleep 1
tap 84 930
echo "Launched the first USER'S app. If the list differs, tap Apps and choose the app."
