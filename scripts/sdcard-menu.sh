#!/usr/bin/env bash
# Terminal manager for the virtual PB629 microSD card.
set -euo pipefail

DEV="$(cd "$(dirname "$0")/.." && pwd)"
CARD="$DEV/scripts/sdcard.sh"
STOP="$DEV/scripts/emu-stop.sh"
QMP="$HOME/pocketbook-dev/eink-emulator/machines/pb629/pb629.qmp.sock"
EMU_PY="$HOME/pocketbook-dev/eink-emulator/.venv/bin/python"
QMP_PY="$HOME/pocketbook-dev/eink-emulator/scripts/eink-qmp.py"

emulator_running() {
    [ -S "$QMP" ] && "$EMU_PY" "$QMP_PY" --machine pb629 status >/dev/null 2>&1
}

ensure_stopped() {
    if emulator_running; then
        if gum confirm "The emulator is running. Stop it now to change the SD card?"; then
            "$STOP" >/dev/null
        else
            return 1
        fi
    fi
    return 0
}

pause() {
    gum confirm "Back to menu" >/dev/null || true
}

while true; do
    clear
    echo "PocketBook Verse (PB629) - SD card"
    echo
    if emulator_running; then
        echo "Emulator: running"
    else
        echo "Emulator: stopped"
    fi
    "$CARD" status 2>/dev/null | head -4 || true
    echo
    choice=$(gum choose \
        --header "SD card action" \
        "List files" \
        "Import a file" \
        "Export a file" \
        "Create a folder" \
        "Delete an item" \
        "Reset the card" \
        "Stop the emulator" \
        "Quit") || exit 0

    case "$choice" in
        "List files")
            clear
            "$CARD" list || true
            pause
            ;;
        "Import a file")
            ensure_stopped || { pause; continue; }
            file=$(gum file --file --header "Choose a file to copy to the SD card" "$HOME") || true
            if [ -n "${file:-}" ]; then
                "$CARD" put "$file"
                pause
            fi
            ;;
        "Export a file")
            ensure_stopped || { pause; continue; }
            name=$( { "$CARD" names || true; } | gum choose \
                --header "Choose an item to copy to the host") || true
            if [ -n "${name:-}" ]; then
                dest=$(gum input --prompt "Destination folder: " \
                    --value "$HOME/Downloads") || true
                if [ -n "${dest:-}" ]; then
                    "$CARD" get "$name" "$dest"
                    pause
                fi
            fi
            ;;
        "Create a folder")
            ensure_stopped || { pause; continue; }
            name=$(gum input --prompt "Folder name: ") || true
            if [ -n "${name:-}" ]; then
                "$CARD" mkdir "$name"
                pause
            fi
            ;;
        "Delete an item")
            ensure_stopped || { pause; continue; }
            name=$( { "$CARD" names || true; } | gum choose \
                --header "Choose an item to delete") || true
            if [ -n "${name:-}" ] && gum confirm "Delete $name?"; then
                "$CARD" remove "$name"
                pause
            fi
            ;;
        "Reset the card")
            ensure_stopped || { pause; continue; }
            if gum confirm "Erase every file on the SD card?"; then
                "$CARD" reset
                pause
            fi
            ;;
        "Stop the emulator")
            "$STOP" || true
            pause
            ;;
        "Quit"|"")
            exit 0
            ;;
    esac
done
