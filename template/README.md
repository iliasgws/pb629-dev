# PB629 app template

Use this folder to start a new native app for the PocketBook Verse.

1. Copy this folder to a new name.
2. Change `APP := hello` in the `Makefile`.
3. Put your code in `main.c`.
4. Run `make`.
5. Run `../scripts/install.sh --serial apps/hello.app`.
6. Open **Apps** on the reader and tap the app.

The `Makefile` has the correct ARM flags and libraries. To build for a
physical reader, use `../scripts/export.sh` on the main project, or copy the
built `.app` file to the reader yourself. See `../docs/hardware.md`.
