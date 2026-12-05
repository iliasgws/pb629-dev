# Troubleshooting

This page lists the known limits and the common problems.

## Known limits

These limits are real. Do not hide them.

1. **Wi-Fi state can be stale.** The link can be up while `QueryNetwork`
   reports only `0x0002`. The app also checks the IPv4 address to work around
   this.
2. **Some hardware is not emulated.** Audio, USB data transfer, the AXP227
   power and Menu key, and cover sensing are missing. The stock Key Mapping
   entry "Menu -> On/Off" therefore has no effect in the emulator.
3. **The E-Ink waveform is not modelled.** The emulator models the image and
   the update path. It does not model the exact flash or ghosting.
4. **Physical hardware was not tested.** See [Hardware](hardware.md).

## The emulator does not start

Check the log:

```sh
cat ~/pocketbook-dev/pb629-dev/logs/emulator.log
```

Common causes:

- The `eink-emulator` folder is missing or has moved. Fix `ROOT` in the scripts.
- The PB629 firmware is not imported.
- The `qemu` package is missing.
- There is no graphical session. The reader window needs a display.

If a stale control socket remains after a crash, the start script removes it.
If the problem continues, stop the emulator and start it again.

## The app does not appear in Apps

1. Check that the install script succeeded. It prints the remote path and the
   MD5 checksum.
2. Restart the emulator. The file manager refreshes the list at boot.
3. Open **Apps** again, or run `./scripts/launch.sh`.

## The app shows the screen 70 pixels too low

Add this call before the first draw:

```c
SetPanelType(PANEL_DISABLED);
```

Read [App development](app-development.md#the-70-pixel-display-offset) for the
full explanation.

## The install fails

The script tries HTTP first, then the serial console.

- If Wi-Fi is off, use `./scripts/install.sh --serial`.
- If both methods fail, check that the emulator runs:
  `./scripts/emu-stop.sh` then `./scripts/emu-start.sh`.
- Check the log: `cat logs/http-install.log`.

## The phone screen does not open

1. Start it with `./scripts/emu-web-start.sh`.
2. Use the address that the script prints.
3. Check that the phone and the computer are on the same network.
4. Check the port: `ss -ltn | grep 8090`.
5. The page has no login. A firewall may block the port.

If the picture is slow, wait. The page refreshes about every 0.8 seconds.

## The SD card is not detected

1. Stop the emulator before you change the card.
2. Check the image: `./scripts/sdcard.sh status`.
3. Create a new image: `./scripts/sdcard.sh reset`.
4. Start the emulator again. It mounts the card at `/mnt/ext2`.

## The SD card looks corrupted

Do not write to the image while QEMU runs. Stop the emulator first. If the
image is already damaged, save your files with `sdcard.sh get` where possible,
then use `sdcard.sh reset` to make a new card.

## The serial console does not open

The socket exists only while the emulator runs. Start the emulator, then run
`./scripts/serial.sh`. Leave the shell with Ctrl-].

## Buttons do nothing

Use the reader window buttons, not the keyboard. The window maps its buttons
to guest keys. The Menu / On-Off button sends the Back/Menu key code, because
the keypad model cannot generate the real power key.

## Getting help

When you report a problem, include:

- The output of `./scripts/logs.sh`.
- The emulator log from `logs/emulator.log`.
- The exact command that failed.
