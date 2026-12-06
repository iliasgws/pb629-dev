# Agent guide: pb629-dev

Read this file before you explore. Then use the graph. Read raw source only
for the lines that the graph points to.

## What this project is

A PocketBook Verse (PB629) development kit. It holds one native C app, host
scripts for a QEMU emulator, and the docs. The app is `src/main.c`. The target
is one device: PocketBook Verse, model PB629. Do not add support for other
models unless the user asks.

## Golden commands

Run these from the repository root.

```sh
make                      # build apps/pb629-test.app
make check                # show file type, ARM flags, needed libraries
./scripts/emu-start.sh    # start the emulator and reader window
./scripts/install.sh --serial   # copy the app into the running guest
./scripts/launch.sh       # open the app in the guest
./scripts/logs.sh -f      # follow the guest serial log
./scripts/emu-stop.sh     # stop the emulator
./scripts/export.sh       # build a stripped app in dist/ for real hardware
```

There is no unit-test suite. Validate a change with this loop:

1. `make`
2. `make check`
3. Start the emulator.
4. `./scripts/install.sh --serial`
5. `./scripts/launch.sh`
6. Read `./scripts/logs.sh`
7. Take a screen copy: `./scripts/qmp.sh screendump /tmp/pb.png`

## Orientation: use the graph first

`graphify-out/graph.json` holds 252 nodes and 496 edges. It covers `src/`,
`scripts/` and the `docs/` pages. The code part comes from the syntax tree,
so it is exact. The doc part is semantic, so treat its links as hints.

```sh
graphify query "how does a touch event reach a redraw"
graphify explain "settings_save()"
graphify path "main_handler()" "settings_save()"
graphify god-nodes
```

Useful seed queries for this project:

| Question | Graph command |
|---|---|
| How is a tap handled? | `graphify explain "handle_touch()"` |
| How are settings stored? | `graphify explain "settings_save()"` |
| How does the network worker run? | `graphify explain "network_worker()"` |
| What draws the screen? | `graphify explain "draw_all()"` |
| How do scripts reach the guest? | `graphify explain "guest.py"` |
| Where is a topic explained in the docs? | `graphify query "panel offset"` |
| What must not break? | `graphify query "invariants"` |

Rules:

- Run `graphify query` before your first search or source read.
- Do not open all of `src/main.c`. Locate the symbol, then read only that
  line range. The map below gives the ranges.
- After you change code, run `graphify update .` (AST only, no cost).
- After you change docs, refresh the semantic part:

  ```sh
  OPENAI_API_KEY=... graphify extract . --backend opencode-go
  ```

  This uses the OpenCode Go endpoint. The provider settings live in
  `~/.graphify/providers.json`. It costs about 1.5 cents for this corpus.
  Skip it for a small text edit. The doc links are hints, not facts.
- If line numbers drift, trust the graph over this file and regenerate it.
- Read `graphify-out/wiki/index.md` for broad navigation.

## Source map: src/main.c (806 lines)

| Lines | Content | Read it when |
|---|---|---|
| 1-25 | Includes and header comment | Rarely |
| 27-34 | `APP_NAME`, `APP_DIR`, `SETTINGS`, `CA_BUNDLE`, JSON limits | Path or constant changes |
| 36-50 | `settings_t` struct | Adding a saved field |
| 52-70 | Global state, fonts, touch point, network states | Shared-state changes |
| 72-104 | `min_int`, `copy_text`, `json_escape` | Small string helpers |
| 106-207 | jsmn-based JSON readers: `find_key`, `json_int`, `json_string`, `find_path`, `json_path_string` | Changing JSON parsing |
| 209-300 | `settings_defaults`, `settings_load`, `settings_save` | Settings changes |
| 302-340 | `best_ip`, `wifi_connected` | Network status changes |
| 342-380 | `curl_write`, `fetch_url` | HTTP or HTTPS changes |
| 382-412 | `network_worker` thread | Network flow changes |
| 414-444 | `run_network_now` | Starting a fetch |
| 446-459 | Layout constants (`*_Y`, `*_H`) | Moving or resizing a box |
| 461-668 | Drawing: `text_line`, `section_box`, `draw_book_icon`, `draw_refresh_counts`, `draw_input_area`, `draw_storage_area`, `draw_network_area`, `draw_graphics_area`, `draw_actions`, `draw_header`, `draw_all` | Visual changes |
| 670-687 | `full_refresh`, `partial_refresh_input` | Refresh behaviour |
| 689-715 | `key_name` | Key mapping |
| 717-749 | `inside`, `handle_touch` | Tap targets and actions |
| 751-797 | `main_handler` (all InkView events) | Event behaviour |
| 798-806 | `main` (init, `InkViewMain`) | Startup |

Startup order inside `main_handler`:

- `EVT_INIT`: `SetPanelType(PANEL_DISABLED)`, fonts, settings load, run count.
- `EVT_SHOW`: `draw_all()` then `FullUpdate()`.
- `EVT_POINTERUP`: `handle_touch()`.
- `EVT_KEYDOWN`: save key, redraw input area, full refresh.
- `EVT_EXIT`: save settings, close fonts.

## Script map

| File | What it does | Key detail |
|---|---|---|
| `scripts/emu-start.sh` | Starts QEMU and the reader window | Hardcodes `$HOME/pocketbook-dev` paths. Creates the SD image first. |
| `scripts/emu-stop.sh` | Syncs the guest, then quits QEMU | Use it. Do not kill QEMU by hand. |
| `scripts/emu-web-start.sh` | Starts the emulator and the phone page | Prints the network URL. |
| `scripts/emu-web.py` | Phone page server | Port 8090, env `PB629_WEB_PORT`, 758x1024. |
| `scripts/pb629-viewer.py` | GTK reader window | VNC on `127.0.0.1:5901`, buttons at bottom. |
| `scripts/install.sh` | Copies the app into the guest | Tries HTTP, then serial. Checks MD5. |
| `scripts/export.sh` | Builds a stripped app in `dist/` | Writes a SHA-256 file. Rebuilds the emulator app. |
| `scripts/launch.sh` | Taps Apps and opens the first app | Assumes the app is first in the list. |
| `scripts/guest.py` | Runs one shell command over serial | Needs the emulator running. |
| `scripts/put.py` | Copies a file over serial (base64) | Used by install and book copy. |
| `scripts/serial.sh` | Interactive guest shell | Leave with Ctrl-]. |
| `scripts/logs.sh` | Serial log tail | `-f` to follow. |
| `scripts/qmp.sh` | QMP control (status, screendump) | Thin wrapper on eink-qmp. |
| `scripts/sdcard.sh` | SD card manager (CLI) | Refuses writes while QEMU runs. |
| `scripts/sdcard-gui.py` | GTK SD card manager | Calls `emu-stop.sh` before writes. |
| `scripts/sdcard-web.py` | Browser SD card manager | Port 8799. |
| `scripts/sdcard-menu.sh` | Terminal menu for the card | Uses `gum`. |
| `Makefile` | ARM build | SDK path, flags, `check` target. |
| `template/` | Starter app | Copy it for a new app. |

## Change recipes

**Change a label, box or button.**

1. Find the constants at `src/main.c:446-459`.
2. Find the matching `draw_*` function in the drawing block.
3. If a tap target moved, update `handle_touch` at `src/main.c:722`.
4. Run the validation loop.

**Add a saved setting.**

1. Add the field to `settings_t` (`src/main.c:36`).
2. Set a default in `settings_defaults` (`src/main.c:212`).
3. Read it in `settings_load` (`src/main.c:219`).
4. Write it in `settings_save` (`src/main.c:259`). Keep the JSON valid.
5. Show it with a `draw_*` function if needed.

**Change the network request or reply parsing.**

1. `fetch_url` (`src/main.c:354`) sets curl options.
2. `network_worker` (`src/main.c:382`) chooses the URLs and parses JSON.
3. `run_network_now` (`src/main.c:414`) starts the thread and sets state.
4. The UI reads the state in `draw_network_area` (`src/main.c:554`).

**Change an install or export step.**

1. Edit the script in `scripts/`.
2. Keep the MD5 or SHA-256 check. It catches a bad copy.
3. Update `docs/getting-started.md` or `docs/hardware.md` if the user-facing
   command changes.

**Add a document.**

1. Put it in `docs/`.
2. Add a row to the table in `README.md` and `docs/README.md`.
3. Use short sentences and define technical words.

## Invariants: do not break these

- Keep `-mfloat-abi=softfp` in the `Makefile`. The device ABI needs it.
- Keep `SetPanelType(PANEL_DISABLED)` in `EVT_INIT`. Without it, full updates
  move the image down by 70 pixels.
- Keep device paths under `/mnt/ext1`. The app adds no system files.
- Keep the HTTPS CA bundle path `/etc/ssl/certs/ca-certificates.crt`.
- Keep the settings file as valid JSON.
- Keep the target as PB629 only.
- Keep `sdcard.img`, `logs/`, `apps/`, `dist/`, `build/` and `*.pid` out of
  git. They are in `.gitignore`.
- Keep the scripts' `~/pocketbook-dev/...` layout, or change every script and
  the docs together.

## Preview the reader screen

Use the project skill in `.agents/skills/pb629-preview`. Run:

```sh
./.agents/skills/pb629-preview/scripts/preview.sh
```

It starts the emulator and the web screen if needed, takes a fresh screen copy,
and writes a house-style HTML preview in `~/pocketbook-dev/visuals/`. It prints
the HTML path, the screenshot path and the live address.

## Where the knowledge lives

| Question | Read |
|---|---|
| How do I run it? | `docs/getting-started.md` |
| How does the emulator work? | `docs/emulator.md` |
| How do I write an app? | `docs/app-development.md` |
| How do I ship to hardware? | `docs/hardware.md` |
| What is broken or limited? | `docs/troubleshooting.md` |
| What symbols call what? | `graphify-out/graph.json` |

## Documentation style

Write for a smart reader outside programming. Use short sentences. Use the
active voice. Define a technical word the first time. Put the result first.

## Known limits to keep in mind

- No physical device was available during development.
- Wi-Fi manager state can be stale. The code checks the IPv4 address too.
- Audio, USB data, the AXP227 power key and cover sensing are not emulated.
- The E-Ink waveform is not modelled.
