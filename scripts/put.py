#!/usr/bin/env python3
"""Copy a local file to the guest over the serial console using base64."""

import base64
import hashlib
import socket
import sys
import time
from pathlib import Path

ROOT = Path.home() / "pocketbook-dev" / "eink-emulator"
SOCK = ROOT / "machines" / "pb629" / "pb629.serial.sock"
CHUNK = 768


class Guest:
    def __init__(self) -> None:
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.sock.settimeout(0.5)
        self.sock.connect(str(SOCK))

    def drain(self) -> None:
        self.sock.sendall(b"\n")
        time.sleep(0.15)
        try:
            while self.sock.recv(65536):
                pass
        except socket.timeout:
            pass

    def run(self, command: str, timeout: float = 20.0) -> str:
        self.sock.sendall(command.encode() + b"\n")
        output = bytearray()
        deadline = time.time() + timeout
        while time.time() < deadline:
            try:
                chunk = self.sock.recv(65536)
                if not chunk:
                    break
                output.extend(chunk)
                if b"~ # " in output:
                    break
            except socket.timeout:
                continue
        return output.decode("utf-8", "replace")

    def close(self) -> None:
        self.sock.close()


def main() -> int:
    if len(sys.argv) != 3:
        print("usage: put.py LOCAL REMOTE", file=sys.stderr)
        return 2
    local = Path(sys.argv[1])
    remote = sys.argv[2]
    data = local.read_bytes()
    encoded = base64.b64encode(data).decode()
    temp = remote + ".b64"
    digest = hashlib.md5(data).hexdigest()

    if not SOCK.exists():
        print(f"serial socket not found: {SOCK}", file=sys.stderr)
        return 1

    guest = Guest()
    guest.drain()
    guest.run(f"rm -f {temp} {remote}")
    total = (len(encoded) + CHUNK - 1) // CHUNK
    for index in range(total):
        part = encoded[index * CHUNK : (index + 1) * CHUNK]
        guest.run(f"printf '%s' '{part}' >> {temp}")
        if (index + 1) % 20 == 0 or index + 1 == total:
            print(f"sent {index + 1}/{total} chunks", file=sys.stderr)
    guest.run(f"base64 -d {temp} > {remote}; rm -f {temp}; chmod 755 {remote}")
    result = guest.run(f"md5sum {remote}")
    guest.close()

    guest_sum = ""
    for word in result.split():
        if len(word) == 32 and all(c in "0123456789abcdef" for c in word):
            guest_sum = word
    if guest_sum != digest:
        print(f"checksum mismatch: host {digest}, guest {guest_sum or 'none'}", file=sys.stderr)
        return 1
    print(f"copied {local} to {remote} (md5 {digest})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
