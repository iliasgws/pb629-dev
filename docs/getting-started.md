# Getting started

This guide takes you from a clean computer to a running app on the emulated
reader.

## 1. Check the required folders

The scripts use fixed paths. Check that each folder exists:

| Folder | Content |
|---|---|
| `~/pocketbook-dev/eink-emulator` | The emulator engine. |
| `~/pocketbook-dev/SDK-B288-6.10` | PocketBook SDK 6.10 B288. |
| `~/pocketbook-dev/pb629-dev` | This repository. |

The emulator must have the `pb629` machine and the imported PB629 firmware.
The firmware folder is `~/pocketbook-dev/eink-emulator/firmware/pocketbook-629`.

If a folder has another name, edit the `ROOT` and `DEV` variables at the top
of the scripts in `scripts/`.

## 2. Check the host tools

Install these tools before the first run:

- `qemu`, the machine emulator.
- `mtools`, to read and write the virtual SD card.
- `socat`, to open the serial console.
- `python3`, for the viewer and the web screen.
- `sfdisk`, to create the SD card image.

On Arch Linux, run:

```sh
sudo pacman -S qemu-full mtools socat python sfdisk
```

## 3. Start the emulator

Run this command from the repository:

```sh
./scripts/emu-start.sh
```

The script starts QEMU. It then opens a reader window. The bottom of the
window has four buttons, in the same order as the real device.

The first start is slow. The emulator boots the stock firmware. Wait for the
Home screen.

If you want QEMU's own window instead, run:

```sh
./scripts/emu-start.sh --plain
```

Stop the emulator safely with:

```sh
./scripts/emu-stop.sh
```

The stop script asks the guest to flush its disks first. Do not close the
window by hand when you can use the script.

## 4. Build the test app

Run:

```sh
make
```

The build writes `apps/pb629-test.app`. The output is a 32-bit ARM program.

To check the binary after the build, run:

```sh
make check
```

The command prints the file type, the ARM architecture flags, and the shared
libraries that the app needs.

## 5. Install the app

Use the serial method. It needs no Wi-Fi:

```sh
./scripts/install.sh --serial
```

The script copies the app to `/mnt/ext1/applications/pb629-test.app` and
compares the MD5 checksum on both sides.

The default method uses HTTP over the emulated network first:

```sh
./scripts/install.sh
```

If the network copy fails, the script falls back to the serial method.

## 6. Open the app

On the reader, open **Apps** and tap `@pb629-test`. You can also run:

```sh
./scripts/launch.sh
```

The launch script taps the menu for you. It assumes the app is first in the
list. If the list is different, tap **Apps** yourself.

## 7. Read the logs

| Command | Result |
|---|---|
| `./scripts/logs.sh` | The last 80 lines of the guest serial log. |
| `./scripts/logs.sh -f` | Live output. Stop with Ctrl-C. |
| `./scripts/serial.sh` | An interactive root shell in the guest. |
| `./scripts/serial.sh` | Leave the shell with Ctrl-]. |

The log files are under
`~/pocketbook-dev/eink-emulator/machines/pb629/`.

## Daily command summary

```sh
./scripts/emu-start.sh        # start the reader window
make                          # build the app
./scripts/install.sh --serial # copy the app into the guest
./scripts/launch.sh           # open the app
./scripts/logs.sh -f          # follow the log
./scripts/emu-stop.sh         # stop the emulator
```

## Next steps

- Read [Emulator](emulator.md) to use the phone screen and the SD card.
- Read [App development](app-development.md) to change the app.
- Read [Hardware](hardware.md) to test on a real reader.
