# PocketBook Verse (PB629) development kit

This repository holds a working PocketBook Verse emulator setup and a native
test app. You can build an app, run it on the emulator, test touch and network
code, and export the same app for a physical reader.

The project targets one device: **PocketBook Verse, model PB629**. It does not
target the Verse Lite (619) or the Verse Pro (634).

## What is in this repository

| Path | What it does |
|---|---|
| `src/main.c` | The test app. It uses native InkView calls. |
| `src/jsmn.h` | A small JSON parser. The app reads settings and HTTP replies with it. |
| `Makefile` | Builds the test app for ARM. |
| `scripts/` | Start scripts, install scripts, and the web screen server. |
| `template/` | A small starting project for your own app. |
| `docs/` | The detailed guides. |

The emulator engine, the stock firmware and the official SDK are not in this
repository. They are large. The scripts expect them in fixed paths. See
[Requirements](#requirements).

## The T3 Code reader app

The native T3 Code reader app moved to its own repository:

**https://github.com/iliasgws/pb629-t3reader**

It is also registered as the T3 project **PB629 T3 Reader** on this server.
Use this repository for the emulator, the SDK and the install scripts. Use the
new repository for the reader app.

## Requirements

You need a Linux computer with these items:

1. The `eink-emulator` project, installed at `~/pocketbook-dev/eink-emulator`.
2. The PocketBook SDK 6.10 B288, installed at `~/pocketbook-dev/SDK-B288-6.10`.
3. `qemu`, `mtools`, `socat`, `python3` and `sfdisk` on the computer.
4. A graphical desktop session. The reader window needs a display.

The scripts use absolute paths that start with `~/pocketbook-dev/`. Keep this
repository at `~/pocketbook-dev/pb629-dev`, or change the paths at the top of
each script.

## Quick start

1. Start the emulator. A reader window opens:

   ```sh
   ./scripts/emu-start.sh
   ```

2. Build the test app:

   ```sh
   make
   ```

3. Install the app into the running emulator:

   ```sh
   ./scripts/install.sh --serial
   ```

4. Open **Apps** on the reader and tap `@pb629-test`.

To stop the emulator, run:

```sh
./scripts/emu-stop.sh
```

For the full first run, read [docs/getting-started.md](docs/getting-started.md).

## Documentation

| Guide | Content |
|---|---|
| [Getting started](docs/getting-started.md) | Install, first run, and the daily commands. |
| [Emulator](docs/emulator.md) | Reader window, phone screen, serial console and SD card. |
| [App development](docs/app-development.md) | Build flags, install methods, the test app and the panel fix. |
| [Hardware](docs/hardware.md) | Export the app and copy it to a real reader. |
| [Troubleshooting](docs/troubleshooting.md) | Known limits and common problems. |

## Status

The app is tested in the emulator. These features work: drawing, touch, the
physical buttons, full and partial E-Ink refresh, the filesystem, Wi-Fi status
queries, HTTP and HTTPS, JSON parsing, and persistent settings.

Physical hardware was not available during development. The app compiles for
the correct ARM ABI, but real touch, suspend, Wi-Fi radio and panel waveform
behaviour must be tested on the device. Read
[Troubleshooting](docs/troubleshooting.md) before you rely on the export.

## For agents and contributors

The file [AGENTS.md](AGENTS.md) is the working guide. It has a source map with
line ranges, change recipes and the rules that must not break.

The repository also holds a code knowledge graph in `graphify-out/`. Query it
before you search the source:

```sh
graphify query "how does a touch event reach a redraw"
graphify explain "settings_save()"
```

After a code change, refresh the graph with `graphify update .`.

## License

This project has no license file yet. Treat it as private until one is added.
The bundled `src/jsmn.h` is a third-party file with its own license terms.
