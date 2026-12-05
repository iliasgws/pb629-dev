# PocketBook Verse (PB629) development environment

This folder holds the emulator, the official SDK, and a verified native test app.

## Installed paths

| What | Path |
|---|---|
| Emulator project | `~/pocketbook-dev/eink-emulator` |
| Emulator instance | `~/pocketbook-dev/eink-emulator/machines/pb629` |
| Imported PB629 firmware | `~/pocketbook-dev/eink-emulator/firmware/pocketbook-629` |
| Official SDK 6.10 B288 | `~/pocketbook-dev/SDK-B288-6.10` |
| InkView headers and docs | `~/pocketbook-dev/libinkview` |
| Official InkView documentation | `~/pocketbook-dev/InkViewDoc` |
| Older official SDK repository | `~/pocketbook-dev/SDK_6.3.0` |
| This app and scripts | `~/pocketbook-dev/pb629-dev` |
| Built app in the emulator | `/mnt/ext1/applications/pb629-test.app` |
| App settings | `/mnt/ext1/applications/pb629-test/settings.json` |
| Installed book | `/mnt/ext1/Books/ReadyPlayerOne.epub` |
| Virtual microSD image | `~/pocketbook-dev/pb629-dev/sdcard.img` |
| SD card manager | `~/pocketbook-dev/pb629-dev/scripts/sdcard-gui.py` |

## Quick start

Start the emulator:

```sh
~/pocketbook-dev/pb629-dev/scripts/emu-start.sh
```

This opens a PB629 reader window. The live screen sits inside a dark body.
Home, Previous, Next and Power are at the bottom, in the same order as the
physical reader. Click the screen to tap. The normal mouse pointer stays
visible over the screen.

Use QEMU's own window instead:

```sh
~/pocketbook-dev/pb629-dev/scripts/emu-start.sh --plain
```

Stop it:

```sh
~/pocketbook-dev/pb629-dev/scripts/emu-stop.sh
```

Build the test app:

```sh
cd ~/pocketbook-dev/pb629-dev
make
```

Install it into the running emulator. The serial method works without Wi-Fi:

```sh
./scripts/install.sh --serial
```

Launch the first USER'S app:

```sh
./scripts/launch.sh
```

You can also open Apps on the reader and tap `@pb629-test`.

Read logs:

```sh
./scripts/logs.sh          # last 80 lines of the serial log
./scripts/logs.sh -f       # follow the serial log
./scripts/serial.sh        # interactive root shell
```

Export for physical hardware:

```sh
./scripts/export.sh
```

The export is written to `dist/` and uses the same full and partial refresh calls.

## Device and toolchain facts

- Model: PocketBook Verse PB629. Not Verse Lite (619) and not Verse Pro (634).
- SoC: Allwinner B288 (`sun8iw10p1`), two Cortex-A7 cores.
- Firmware imported: `sw_20260902_U629_6.11.2020_user.zip`.
- CPU architecture: ARMv7-A, VFPv3, NEON.
- ABI: 32-bit ARM EABI, soft-float calling convention (`-mfloat-abi=softfp`). The loader is `/lib/ld-linux.so.3`.
- SDK: official PocketBook 6.10 for B288. This is the newest public B288 SDK. Firmware 6.11 for B288 has no public SDK.
- Compiler: `arm-obreey-linux-gnueabi-clang` 15.0.3 from the SDK.
- Device glibc: 2.39. The SDK pins an older glibc at link time, so the app also runs on older firmware.
- Libraries used by the test app: `libinkview`, `libcurl`, libc and libm.

The exact compiler flags are in `Makefile`. The important ones are:

```text
-march=armv7-a -mtune=cortex-a7 -mfpu=neon -mfloat-abi=softfp -fsigned-char
```

## Test app features

The app is `src/main.c`. It uses native InkView calls.

| Feature | How it works | Status in the emulator |
|---|---|---|
| Text and graphics | `OpenFont`, `DrawTextRect`, `DrawRect`, `DrawLine`, `FillArea`, gray ramp | Tested |
| Touch input | `EVT_POINTERUP`, coordinates, touch map | Tested |
| Physical buttons | `EVT_KEYDOWN`, `IV_KEY_PREV`, `IV_KEY_NEXT`, `IV_KEY_HOME` | Tested with Next and Prev |
| Full E-Ink refresh | `FullUpdate` from the first frame and from the FULL REFRESH button | Tested repeatedly |
| Partial E-Ink refresh | `PartialUpdate` of the input and network regions | Tested after touch and HTTP |
| Filesystem | Reads and writes `/mnt/ext1/applications/pb629-test/settings.json` | Tested |
| Wi-Fi status | `QueryNetwork`, `GetNetState`, `getifaddrs` | Tested |
| HTTP and HTTPS | libcurl with the system CA bundle | Tested live: code 200, 577 and 429 bytes |
| JSON | `jsmn` parses the settings file and the HTTPS reply | Tested: `pb629-test` and `Yours Truly` |
| Persistent settings | Run, tap, key and refresh counters survive restart | Tested |
| Clean exit | `CloseApp` and `EVT_EXIT` save settings | Tested |

## Root cause of the 70-pixel offset

This was not a fault in the emulated display controller.

I compared three copies of the same screen:

1. The emulator's internal panel buffer.
2. The guest's EPDC index buffer.
3. The guest's real framebuffer at `0x5d401000`.

They were byte-for-byte identical. The emulator was displaying exactly what
the stock software wrote.

The stock InkView library reserves a status panel at the top of the screen.
On PB629 this panel is 70 pixels high. The first full update used the
full-screen path, but later updates applied the panel offset. This is the
documented `PANEL_NO_FB_OFFSET` behaviour.

The fix is one standard InkView call before the first draw:

```c
SetPanelType(PANEL_DISABLED);
```

The stock Calculator calls `SetPanelType` and did not show the offset. The
test application now calls it too. The `PANEL_DISABLED` value keeps the full
758 x 1024 screen and works on physical hardware.

The temporary restart workaround was removed. The test app now updates in one
process.

## Remaining limits

These are real and should not be hidden:

1. **Wi-Fi can report stale manager state.** The link can be up while
   `QueryNetwork` reports only `0x0002`. The app also checks the IPv4 address.
2. **Audio, USB data transfer, the AXP227 PMIC power/Menu key and cover
   sensing are not emulated.** The stock Key Mapping entry "Menu -> On/Off"
   therefore has no effect in the emulator. The bottom-right reader button
   sends the Back/Menu key code that the keypad model can generate.
3. **The emulator does not model the electrical e-ink waveform.** It models
   the image and the update path, not the exact flash or ghosting of the panel.
4. **Physical hardware was not available here.** The app is compiled for the
   correct ABI, but real touch, suspend, Wi-Fi radio and waveform behaviour
   must be tested on the device.

## Reader window

`scripts/pb629-viewer.py` connects to QEMU's VNC display on `127.0.0.1:5901`.
It shows the screen inside a PB629-style body.

| Button | Position | Sends |
|---|---|---|
| Home | bottom left | Home key |
| Previous | bottom centre left | Page Up |
| Next | bottom centre right | Page Down |
| Menu / On-Off | bottom right | Escape (the guest receives the Back/Menu key code) |

The viewer uses the local mouse cursor over the screen. Clicks and drags go to
the emulated touchscreen. The QEMU VNC server needs its keymap files. The start
script copies them from `qemu/pc-bios/keymaps` if the build bundle has broken
links.

## Phone screen

Open this address on a phone that is on the same Wi-Fi network:

```text
http://192.168.1.30:8090/
```

The page shows the live PocketBook screen. It refreshes the picture about every
0.8 seconds. E-ink is static, so this is enough for reading and menus.

- Tap the screen to send a touch to the reader.
- Pinch the screen image to zoom only the screen, not the page.
- The top bar has Home, Prev, Next, Menu and Refresh buttons.
- The page has no login. Use it only on your local network.

Start it from the launch menu with **PocketBook Web Screen**, or run:

```sh
~/pocketbook-dev/pb629-dev/scripts/emu-web-start.sh
```

The page and server are in [emu-web.py](/home/ili/pocketbook-dev/pb629-dev/scripts/emu-web.py).
The start script is [emu-web-start.sh](/home/ili/pocketbook-dev/pb629-dev/scripts/emu-web-start.sh).

## SD card

The emulator attaches a 2 GiB FAT32 microSD image to the PB629 SD slot. The
stock reader mounts it at `/mnt/ext2` as `/dev/user_extp1`.

The card image is `~/pocketbook-dev/pb629-dev/sdcard.img`. Manage it with:

```sh
cd ~/pocketbook-dev/pb629-dev
./scripts/sdcard.sh status
./scripts/sdcard.sh list
./scripts/sdcard.sh put ~/Downloads/book.epub
./scripts/sdcard.sh get book.epub ~/Downloads
./scripts/sdcard.sh mkdir Books
./scripts/sdcard.sh remove old.txt
./scripts/sdcard.sh reset
```

The same actions are in the launch menu. Press **Super+Space**, then choose
**PocketBook SD Card**. The plain GUI lists the card. It has Add file, Save
selected, Delete selected and Refresh buttons. It can also stop the emulator
when you need to change the card.

Stop the emulator before you change the card from the host. The manager asks
before it stops QEMU. Changing the image while QEMU is running can corrupt it.

The PB629 SD slot uses an active-low card-detect line. The machine model now
drives that line low when a card image is attached. Without this, the stock
kernel did not detect the card.

Use another image with `PB629_SDCARD=/path/to/card.img`. Use another size with
`PB629_SDCARD_SIZE=4G` when you create or reset the card. The SD bus index can
be changed with `PB629_SD_INDEX=2` for testing.

## Book installation

The EPUB was copied over the serial console and verified by MD5:

```sh
scripts/put.py book.epub /mnt/ext1/Books/ReadyPlayerOne.epub
```

The stock Home screen showed the cover after a restart. PocketBook indexes the
library at boot.

## Physical hardware

The hardware export is an ARM ELF `.app` file. Copy it to the `applications`
folder of the reader's internal storage. Open Apps and tap it.

Do not flash or replace the stock firmware. The app only adds files under
`/mnt/ext1`.

Physical hardware was not available here. Compilation and ABI checks pass, and
the app runs in the emulator, but real touch, panel waveforms, suspend and
Wi-Fi radio behaviour must be tested on the device.
