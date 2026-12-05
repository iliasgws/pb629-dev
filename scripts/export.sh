#!/usr/bin/env bash
# Build an app for physical hardware, strip it, and export it with a checksum.
set -euo pipefail

DEV="$(cd "$(dirname "$0")/.." && pwd)"
cd "$DEV"
make clean >/dev/null
make >/dev/null
mkdir -p dist
STAMP="$(date +%Y%m%d)"
OUT="dist/pb629-test-$STAMP.app"
cp apps/pb629-test.app "$OUT"
"$HOME/pocketbook-dev/SDK-B288-6.10/usr/bin/arm-obreey-linux-gnueabi-strip" --strip-all "$OUT"
sha256sum "$OUT" >"$OUT.sha256"
# Restore the emulator build so the next local run is ready.
make clean >/dev/null
make >/dev/null
echo
echo "Exported: $OUT"
cat "$OUT.sha256"
echo
echo "For a physical PocketBook Verse:"
echo "1. Connect the reader by USB."
echo "2. Open its internal storage and enter the applications folder."
echo "3. Copy the .app file into that folder."
echo "4. Eject the reader and open Apps on the device."
echo
echo "This file is built for PB629 with the 6.10 B288 SDK."
echo "Emulator tests do not prove that every physical feature works."
