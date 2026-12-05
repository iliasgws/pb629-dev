# Hardware

This page explains how to put the app on a real PocketBook Verse.

## Build the export

Run:

```sh
./scripts/export.sh
```

The script does these steps:

1. Builds the app for ARM.
2. Copies it to `dist/pb629-test-YYYYMMDD.app`.
3. Removes symbols with `strip`.
4. Writes a SHA-256 checksum next to the file.
5. Rebuilds the normal emulator app.

The export is a 32-bit ARM ELF program. It is the same code that runs in the
emulator.

## Copy to the reader

1. Connect the reader to the computer with a USB cable.
2. Open the reader's internal storage on the computer.
3. Open the `applications` folder.
4. Copy the `.app` file into that folder.
5. Eject the reader safely.
6. On the reader, open **Apps** and tap the app.

The app only adds files under `/mnt/ext1`. Do not flash or replace the stock
firmware.

## Check the checksum

Compare the file on the reader with the `.sha256` file:

```sh
sha256sum dist/pb629-test-20261204.app
```

The two values must match. If they do not, copy the file again.

## What is not proven

Physical hardware was not available during development. The app compiles for
the correct ABI. It runs in the emulator. But these items must be tested on the
device:

- Real touch accuracy and pressure.
- Suspend and resume behaviour.
- The Wi-Fi radio and the real network state.
- The exact E-Ink waveform, flash and ghosting.
- The AXP227 power and Menu key, and cover sensing.

Treat the export as a test build, not as a finished product.

## Reverting

The app is a normal file. To remove it, delete the `.app` file and its settings
folder from the reader's internal storage. Nothing in the system firmware
changes.
