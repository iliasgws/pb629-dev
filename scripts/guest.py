#!/usr/bin/env python3
"""Run one shell command in the running PB629 guest over the serial socket."""

import socket
import sys
import time
from pathlib import Path

ROOT = Path.home() / "pocketbook-dev" / "eink-emulator"
SOCK = ROOT / "machines" / "pb629" / "pb629.serial.sock"


def main() -> int:
    if len(sys.argv) < 2:
        print("usage: guest.py 'shell command'", file=sys.stderr)
        return 2
    command = " ".join(sys.argv[1:])
    if not SOCK.exists():
        print(f"serial socket not found: {SOCK}", file=sys.stderr)
        print("Start the emulator with scripts/emu-start.sh first.", file=sys.stderr)
        return 1

    sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    sock.settimeout(0.4)
    try:
        sock.connect(str(SOCK))
    except OSError as error:
        print(f"cannot connect to guest: {error}", file=sys.stderr)
        return 1

    # Drop anything that is already buffered (boot messages, old prompt).
    sock.sendall(b"\n")
    time.sleep(0.3)
    try:
        while sock.recv(65536):
            pass
    except socket.timeout:
        pass

    sock.sendall(command.encode() + b"\n")
    output = bytearray()
    deadline = time.time() + 40
    sock.settimeout(0.5)
    while time.time() < deadline:
        try:
            chunk = sock.recv(65536)
            if not chunk:
                break
            output.extend(chunk)
            if b"~ # " in output:
                break
        except socket.timeout:
            continue
    sock.close()

    text = output.decode("utf-8", "replace")
    # Remove ANSI colour codes from the vendor shell.
    import re

    text = re.sub(r"\x1b\[[0-9;]*[A-Za-z]", "", text)
    print(text.rstrip())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
