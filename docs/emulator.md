# Emulator

This page explains the parts of the emulator setup that you use each day.

## The reader window

`scripts/pb629-viewer.py` shows the live screen inside a PB629 body. The
viewer connects to QEMU's VNC display on `127.0.0.1:5901`.

| Button | Position | Key that the guest receives |
|---|---|---|
| Home | bottom left | Home |
| Previous | bottom centre left | Page Up |
| Next | bottom centre right | Page Down |
| Menu / On-Off | bottom right | Escape, mapped to the Back/Menu key |

Click the screen to send a touch. Drag on the screen to send a swipe. The
normal mouse pointer stays visible.

To use QEMU's own window, start the emulator with `--plain`.

## Start and stop

```sh
./scripts/emu-start.sh          # start, with the reader window
./scripts/emu-start.sh --plain  # start with QEMU's own window
./scripts/emu-stop.sh           # stop cleanly
```

If the emulator already runs, `emu-start.sh` only reopens the reader window.

## Serial console and logs

The emulator exposes the guest serial port as a socket. Two scripts use it:

- `scripts/serial.sh` opens an interactive root shell.
- `scripts/logs.sh` prints the serial log. Add `-f` to follow it.

The guest is a normal Linux system. You can copy files, list folders and read
the kernel log from the serial shell.

## Phone screen

The web screen shows the reader on a phone that is on the same local network.
Start it from the launch menu with **PocketBook Web Screen**, or run:

```sh
./scripts/emu-web-start.sh
```

The script prints the address, for example `http://192.168.1.30:8090/`.
Open that address in the phone browser.

The page has these controls:

- Tap the screen image to send a touch to the reader.
- Pinch the image to zoom the screen only, not the page.
- Use the top bar for Home, Previous, Next, Menu and Refresh.

The page has no login. Use it only on your local network.

The server is `scripts/emu-web.py`. It refreshes the picture about every 0.8
seconds. This rate is enough because E-Ink images do not change between taps.

## SD card

The emulator attaches a 2 GiB FAT32 microSD image to the PB629 SD slot. The
stock reader mounts it at `/mnt/ext2`.

The image is `sdcard.img` in this repository. Manage it with `scripts/sdcard.sh`:

```sh
./scripts/sdcard.sh status
./scripts/sdcard.sh list
./scripts/sdcard.sh put ~/Downloads/book.epub
./scripts/sdcard.sh get book.epub ~/Downloads
./scripts/sdcard.sh mkdir Books
./scripts/sdcard.sh remove old.txt
./scripts/sdcard.sh reset
```

The same actions are in the launch menu. Press **Super+Space**, then choose
**PocketBook SD Card**. The graphical manager can also stop the emulator.

**Stop the emulator before you change the card.** A write while QEMU runs can
corrupt the image. The scripts and the GUI refuse to change the card while the
emulator runs.

Settings:

| Variable | Effect |
|---|---|
| `PB629_SDCARD=/path/card.img` | Use another image file. |
| `PB629_SDCARD_SIZE=4G` | Size for a new or reset image. |
| `PB629_SD_INDEX=2` | Change the SD bus index, for testing. |

The PB629 SD slot uses an active-low card-detect line. The machine model drives
that line low when an image is attached. Without this, the stock kernel does not
detect the card.

## Book installation

The stock reader indexes its library at boot. To add a book, copy it to the
internal storage and restart the reader:

```sh
./scripts/put.py book.epub /mnt/ext1/Books/ReadyPlayerOne.epub
```

The copy runs over the serial console. The script checks the checksum.
