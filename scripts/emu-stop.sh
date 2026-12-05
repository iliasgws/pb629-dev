#!/usr/bin/env bash
# Stop the PB629 emulator and close its reader window.
set -euo pipefail

ROOT="$HOME/pocketbook-dev/eink-emulator"
DEV="$HOME/pocketbook-dev/pb629-dev"
QMP="$ROOT/machines/pb629/pb629.qmp.sock"
PIDFILE="$DEV/run.pid"
VIEWER_PIDFILE="$DEV/viewer.pid"

stop_viewer() {
    if [ -f "$VIEWER_PIDFILE" ]; then
        kill "$(cat "$VIEWER_PIDFILE")" 2>/dev/null || true
        rm -f "$VIEWER_PIDFILE"
    fi
}

if [ ! -S "$QMP" ]; then
    stop_viewer
    rm -f "$PIDFILE"
    echo "The PB629 emulator is not running."
    exit 0
fi

# Ask the guest to flush its disk. Never let a busy console hang the stop.
timeout 3 "$DEV/scripts/guest.py" "sync" >/dev/null 2>&1 || true

# Ask QEMU to quit. The timeout protects against a stale control socket.
timeout 5 "$ROOT/.venv/bin/python" "$ROOT/scripts/eink-qmp.py" \
    --machine pb629 quit >/dev/null 2>&1 || true

# Wait for the process itself, not for repeated QMP connections.
if [ -f "$PIDFILE" ]; then
    PID="$(cat "$PIDFILE")"
    for _ in $(seq 1 25); do
        if ! kill -0 "$PID" 2>/dev/null; then
            break
        fi
        sleep 0.2
    done
    if kill -0 "$PID" 2>/dev/null; then
        kill "$PID" 2>/dev/null || true
        sleep 0.5
    fi
    if kill -0 "$PID" 2>/dev/null; then
        kill -9 "$PID" 2>/dev/null || true
    fi
    rm -f "$PIDFILE"
fi

stop_viewer
echo "PB629 emulator stopped."
