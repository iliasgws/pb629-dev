#!/usr/bin/env bash
# Start the PocketBook Verse (PB629) emulator.
#
# Default: QEMU with VNC plus a PB629 reader window with the physical
#          bottom buttons.
# --plain: QEMU's own GTK window.
set -euo pipefail

ROOT="$HOME/pocketbook-dev/eink-emulator"
DEV="$HOME/pocketbook-dev/pb629-dev"
QMP="$ROOT/machines/pb629/pb629.qmp.sock"
PIDFILE="$DEV/run.pid"
VIEWER_PIDFILE="$DEV/viewer.pid"
LOG="$DEV/logs/emulator.log"
VIEWER_LOG="$DEV/logs/viewer.log"

MODE="viewer"
if [ "${1:-}" = "--plain" ]; then
    MODE="plain"
fi

mkdir -p "$DEV/logs"

# The agent shell has no display variables. Use the logged-in Omarchy session.
if [ -z "${DISPLAY:-}" ] && [ -S /tmp/.X11-unix/X0 ]; then
    export DISPLAY=:0
fi
if [ -z "${WAYLAND_DISPLAY:-}" ] && [ -S /run/user/$(id -u)/wayland-1 ]; then
    export WAYLAND_DISPLAY=wayland-1
fi
export XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-/run/user/$(id -u)}"

start_viewer() {
    if [ -f "$VIEWER_PIDFILE" ]; then
        kill "$(cat "$VIEWER_PIDFILE")" 2>/dev/null || true
        rm -f "$VIEWER_PIDFILE"
    fi
    nohup python3 "$DEV/scripts/pb629-viewer.py" >"$VIEWER_LOG" 2>&1 &
    echo $! >"$VIEWER_PIDFILE"
}

if [ -S "$QMP" ] && "$ROOT/.venv/bin/python" "$ROOT/scripts/eink-qmp.py" \
    --machine pb629 status >/dev/null 2>&1; then
    if [ "$MODE" = "viewer" ]; then
        start_viewer
        echo "The emulator is already running. Reader window reopened."
    else
        echo "The PB629 emulator is already running."
    fi
    exit 0
fi

# Remove a stale socket from an unclean shutdown.
rm -f "$QMP" "$ROOT/machines/pb629/pb629.serial.sock"

"$DEV/scripts/sdcard.sh" create >/dev/null

DISPLAY_ARGS=()
QEMU_RAW=(--)
if [ "$MODE" = "viewer" ]; then
    QEMU_DATA="$ROOT/qemu/build/qemu-bundle/usr/local/share/qemu"
    # The QEMU build bundle can contain broken keymap links. VNC needs one.
    if [ ! -r "$QEMU_DATA/keymaps/en-us" ]; then
        mkdir -p "$QEMU_DATA/keymaps"
        cp -r "$ROOT/qemu/pc-bios/keymaps/." "$QEMU_DATA/keymaps/"
    fi
    DISPLAY_ARGS=(--vnc 127.0.0.1:1)
    QEMU_RAW+=(-L "$QEMU_DATA")
fi
QEMU_RAW+=(-drive "if=sd,index=${PB629_SD_INDEX:-0},file=$DEV/sdcard.img,format=raw")

cd "$ROOT"
nohup .venv/bin/eink run pb629 "${DISPLAY_ARGS[@]}" \
    --serial-socket --qmp-socket "${QEMU_RAW[@]}" >"$LOG" 2>&1 &
echo $! >"$PIDFILE"

for _ in $(seq 1 50); do
    if [ -S "$QMP" ]; then
        break
    fi
    sleep 0.2
done

if [ ! -S "$QMP" ]; then
    echo "The emulator did not start. Read $LOG" >&2
    exit 1
fi

if [ "$MODE" = "viewer" ]; then
    start_viewer
    echo "PB629 reader window opened. Buttons are at the bottom."
else
    echo "PB629 emulator started with QEMU's own window."
fi

echo "Serial log: $ROOT/machines/pb629/pb629.serial.log"
