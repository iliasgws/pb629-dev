#!/usr/bin/env bash
# Build an app, copy it into the running emulator, and verify its checksum.
#
# Usage: scripts/install.sh [apps/pb629-test.app] [--serial]
#   --serial  skip HTTP and copy over the serial console (works without Wi-Fi)
set -euo pipefail

DEV="$(cd "$(dirname "$0")/.." && pwd)"
MODE="http"
APP=""
for arg in "$@"; do
    case "$arg" in
        --serial) MODE="serial" ;;
        *) APP="$arg" ;;
    esac
done
APP="${APP:-$DEV/apps/pb629-test.app}"
NAME="$(basename "$APP")"
PORT=8765
REMOTE="/mnt/ext1/applications/$NAME"

if [ ! -f "$APP" ]; then
    echo "App not found: $APP" >&2
    echo "Run make first." >&2
    exit 1
fi

if ! file "$APP" | grep -q 'ELF 32-bit.*ARM'; then
    echo "Not an ARM 32-bit ELF file: $APP" >&2
    exit 1
fi

if ! "$DEV/scripts/guest.py" "true" >/dev/null 2>&1; then
    echo "The emulator is not running. Start it with scripts/emu-start.sh." >&2
    exit 1
fi

HOST_SUM="$(md5sum "$APP" | awk '{print $1}')"

if [ "$MODE" = "http" ]; then
    DIR="$(dirname "$APP")"
    python3 -m http.server "$PORT" --bind 127.0.0.1 --directory "$DIR" \
        >"$DEV/logs/http-install.log" 2>&1 &
    SERVER=$!
    trap 'kill $SERVER 2>/dev/null || true' EXIT
    sleep 0.7

    echo "Copying $NAME over the emulated network ..."
    "$DEV/scripts/guest.py" \
        "rm -f $REMOTE; wget -q -O $REMOTE http://10.0.2.2:$PORT/$NAME; chmod 755 $REMOTE" \
        >/dev/null 2>&1 || true
    GUEST_SUM="$("$DEV/scripts/guest.py" "md5sum $REMOTE" 2>/dev/null \
        | grep -oE '[0-9a-f]{32}' | tail -1 || true)"
    kill "$SERVER" 2>/dev/null || true
    trap - EXIT

    if [ "$HOST_SUM" = "$GUEST_SUM" ]; then
        echo "Installed $REMOTE over HTTP (md5 $HOST_SUM)."
        echo "Open Apps on the reader and tap the app."
        exit 0
    fi
    echo "Network copy failed (Wi-Fi may be off). Falling back to serial."
fi

python3 "$DEV/scripts/put.py" "$APP" "$REMOTE"
echo "Installed $REMOTE over serial (md5 $HOST_SUM)."
echo "Open Apps on the reader and tap the app."
