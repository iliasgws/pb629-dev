#!/usr/bin/env bash
# Send a control command to the running emulator's QMP socket.
# Examples: scripts/qmp.sh status
#           scripts/qmp.sh screendump /tmp/screen.png
set -euo pipefail

ROOT="$HOME/pocketbook-dev/eink-emulator"
exec "$ROOT/.venv/bin/python" "$ROOT/scripts/eink-qmp.py" \
    --machine pb629 "$@"
