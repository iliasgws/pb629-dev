#!/usr/bin/env bash
# Manage the virtual PB629 microSD card image with mtools.
set -euo pipefail

DEV="$(cd "$(dirname "$0")/.." && pwd)"
IMAGE="${PB629_SDCARD:-$DEV/sdcard.img}"
OFFSET_BYTES=1048576
IMAGE_SPEC="$IMAGE@@$OFFSET_BYTES"
QMP="$HOME/pocketbook-dev/eink-emulator/machines/pb629/pb629.qmp.sock"
SIZE="${PB629_SDCARD_SIZE:-2G}"

usage() {
    cat <<EOF
Usage: sdcard.sh COMMAND [ARG...]

Commands:
  create              Create the card image if it does not exist
  status              Show image file and free space
  list                List files on the card
  names               Print one item name per line
  put FILE...         Copy files or folders to the card
  get NAME [DEST]     Copy one item from the card to the host
  mkdir NAME          Create a folder on the card
  remove NAME         Delete a file or folder from the card
  reset               Erase the card and create a new empty filesystem

Set PB629_SDCARD to use another image. Default: $IMAGE
EOF
}

emulator_running() {
    [ -S "$QMP" ] && "$HOME/pocketbook-dev/eink-emulator/.venv/bin/python" \
        "$HOME/pocketbook-dev/eink-emulator/scripts/eink-qmp.py" \
        --machine pb629 status >/dev/null 2>&1
}

require_stopped() {
    if emulator_running; then
        echo "The emulator is running. Stop it before changing the SD card:" >&2
        echo "  $DEV/scripts/emu-stop.sh" >&2
        exit 1
    fi
}

require_image() {
    if [ ! -f "$IMAGE" ]; then
        echo "No SD card image at $IMAGE" >&2
        echo "Create one with: $0 create" >&2
        exit 1
    fi
}

create_card() {
    if [ -f "$IMAGE" ]; then
        echo "SD card already exists: $IMAGE"
        return 0
    fi
    truncate -s "$SIZE" "$IMAGE"
    printf 'label: dos\nstart=2048, type=c\n' | sfdisk "$IMAGE" >/dev/null
    mkfs.vfat -F 32 -n PB629SD --offset=2048 "$IMAGE" >/dev/null
    echo "Created $IMAGE ($SIZE, FAT32 partition, label PB629SD)."
}

case "${1:-}" in
    create)
        create_card
        ;;
    status)
        if [ ! -f "$IMAGE" ]; then
            echo "No SD card image at $IMAGE"
            exit 0
        fi
        ls -lh "$IMAGE"
        mdir -i "$IMAGE_SPEC" ::/ 2>/dev/null | tail -20
        ;;
    list)
        require_image
        mdir -i "$IMAGE_SPEC" ::/
        ;;
    names)
        require_image
        mdir -b -i "$IMAGE_SPEC" ::/ | sed 's|^::/||'
        ;;
    put)
        shift
        require_stopped
        require_image
        if [ "$#" -eq 0 ]; then
            echo "Usage: $0 put FILE..." >&2
            exit 1
        fi
        mcopy -s -o -i "$IMAGE_SPEC" "$@" ::/
        echo "Copied $# item(s) to the card."
        ;;
    get)
        shift
        require_stopped
        require_image
        NAME="${1:-}"
        DEST="${2:-$PWD}"
        if [ -z "$NAME" ]; then
            echo "Usage: $0 get NAME [DEST]" >&2
            exit 1
        fi
        mcopy -s -o -i "$IMAGE_SPEC" "::/$NAME" "$DEST"
        echo "Copied $NAME to $DEST."
        ;;
    mkdir)
        shift
        require_stopped
        require_image
        NAME="${1:-}"
        [ -n "$NAME" ] || { echo "Usage: $0 mkdir NAME" >&2; exit 1; }
        mmd -i "$IMAGE_SPEC" "::/$NAME"
        echo "Created folder $NAME."
        ;;
    remove)
        shift
        require_stopped
        require_image
        NAME="${1:-}"
        [ -n "$NAME" ] || { echo "Usage: $0 remove NAME" >&2; exit 1; }
        mdel -i "$IMAGE_SPEC" "::/$NAME"
        echo "Removed $NAME."
        ;;
    reset)
        require_stopped
        rm -f "$IMAGE"
        create_card
        ;;
    ""|-h|--help|help)
        usage
        ;;
    *)
        echo "Unknown command: $1" >&2
        usage >&2
        exit 2
        ;;
esac
