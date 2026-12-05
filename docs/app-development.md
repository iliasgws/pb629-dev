# App development

This page explains how to build, install and change a native app for the
PocketBook Verse.

## Device facts

| Item | Value |
|---|---|
| Model | PocketBook Verse, PB629 |
| SoC | Allwinner B288 (`sun8iw10p1`), two Cortex-A7 cores |
| CPU | ARMv7-A with VFPv3 and NEON |
| ABI | 32-bit ARM EABI, soft-float calling convention |
| Loader | `/lib/ld-linux.so.3` |
| SDK | PocketBook 6.10 for B288 |
| Compiler | `arm-obreey-linux-gnueabi-clang` 15.0.3 |
| Device glibc | 2.39 |

The SDK pins an older glibc at link time. The app therefore also runs on older
firmware.

## Build flags

The `Makefile` sets the important flags:

```text
-march=armv7-a -mtune=cortex-a7 -mfpu=neon -mfloat-abi=softfp -fsigned-char
```

`-mfloat-abi=softfp` matches the device ABI. Do not change it to `hard`.

The SDK path has a default. To use another copy, pass `SDK`:

```sh
make SDK=/path/to/SDK-B288-6.10
```

## Build and check

```sh
make          # build apps/pb629-test.app
make check    # print file type, ARM flags and needed libraries
make strip    # remove symbols from the built app
make clean    # delete build output
```

The test app links `libinkview`, `libcurl`, `libpthread` and `libm`.

## Install into the emulator

Two methods exist. Both verify the copy:

```sh
./scripts/install.sh           # try HTTP first, then serial
./scripts/install.sh --serial  # serial only, no Wi-Fi needed
```

The app goes to `/mnt/ext1/applications/`. The stock reader shows it in
**Apps** after a file-manager refresh. A restart always refreshes it.

To open the app without tapping, run `./scripts/launch.sh`. That script
assumes the app is first in the Apps list.

## The test app

`src/main.c` is a complete example. It does these things:

| Feature | InkView calls | Status |
|---|---|---|
| Text and graphics | `OpenFont`, `DrawTextRect`, `DrawRect`, `DrawLine`, `FillArea` | Tested |
| Touch input | `EVT_POINTERUP`, touch coordinates | Tested |
| Physical buttons | `EVT_KEYDOWN`, `IV_KEY_PREV`, `IV_KEY_NEXT`, `IV_KEY_HOME` | Tested |
| Full refresh | `FullUpdate` | Tested |
| Partial refresh | `PartialUpdate` on two regions | Tested |
| Filesystem | Reads and writes a settings file | Tested |
| Wi-Fi status | `QueryNetwork`, `GetNetState`, `getifaddrs` | Tested |
| HTTP and HTTPS | `libcurl` with the system CA bundle | Tested live |
| JSON | `jsmn` parser | Tested |
| Settings | Counters survive a restart | Tested |
| Clean exit | `CloseApp`, `EVT_EXIT` | Tested |

The app writes its settings to
`/mnt/ext1/applications/pb629-test/settings.json`.

## The 70-pixel display offset

A first drawing can appear 70 pixels too low. This is not an emulator fault.

The stock InkView library reserves a status panel at the top of the screen.
On the PB629, this panel is 70 pixels high. The first full update uses the
full-screen path. Later updates apply the panel offset. This is the documented
`PANEL_NO_FB_OFFSET` behaviour.

I compared three copies of the same screen and they were byte-for-byte equal:

1. The emulator's internal panel buffer.
2. The guest's EPDC index buffer.
3. The guest's real framebuffer at `0x5d401000`.

The emulator showed exactly what the stock software wrote. The cause was the
panel offset, not the display model.

The fix is one call before the first draw:

```c
SetPanelType(PANEL_DISABLED);
```

The stock Calculator calls `SetPanelType` and does not show the offset.
`PANEL_DISABLED` keeps the full 758 x 1024 screen and also works on real
hardware.

## Start your own app

The `template/` folder is a small project:

1. Copy `template/` to a new folder.
2. Change `APP := hello` in its `Makefile`.
3. Put your code in `main.c`.
4. Run `make`.
5. Run `../scripts/install.sh --serial apps/hello.app`.

The template includes the correct compiler flags and library list.

## Screen and input model

The screen is 758 x 1024 pixels. Use the InkView drawing calls. The app draws
into a buffer. `FullUpdate` and `PartialUpdate` send the buffer to the panel.

The reader sends touch and key events to the app as `iv_events`. Handle
`EVT_POINTERUP` for a tap. Handle `EVT_KEYDOWN` for the physical buttons.
Handle `EVT_EXIT` to save state and close.

## Refresh rules

E-Ink panels are slow. Use `PartialUpdate` for small changes, such as a tap
marker or a status line. Use `FullUpdate` for a full page change. A full update
flashes the panel. A partial update is faster but can leave ghosting.
