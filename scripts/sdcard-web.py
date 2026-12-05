#!/usr/bin/env python3
"""Phone-friendly web manager for the emulated PB629 microSD card."""

import html
import os
import subprocess
import tempfile
import urllib.parse
from email import policy
from email.parser import BytesParser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

DEV = os.path.expanduser("~/pocketbook-dev/pb629-dev")
IMAGE = os.environ.get("PB629_SDCARD", os.path.join(DEV, "sdcard.img"))
SPEC = f"{IMAGE}@@1048576"
PORT = int(os.environ.get("PB629_SDCARD_WEB_PORT", "8799"))
QMP = os.path.expanduser(
    "~/pocketbook-dev/eink-emulator/machines/pb629/pb629.qmp.sock"
)
EINK = os.path.expanduser("~/pocketbook-dev/eink-emulator")
STOP = os.path.join(DEV, "scripts", "emu-stop.sh")
_running_cache = {"value": False, "time": 0.0}


def run(args, timeout=20):
    try:
        result = subprocess.run(
            args, capture_output=True, text=True, timeout=timeout
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        return 1, "", str(error)
    return result.returncode, result.stdout, result.stderr


def emulator_running():
    import time

    now = time.time()
    if now - _running_cache["time"] < 2:
        return _running_cache["value"]
    running = False
    if os.path.exists(QMP):
        code, _, _ = run(
            [
                os.path.join(EINK, ".venv", "bin", "python"),
                os.path.join(EINK, "scripts", "eink-qmp.py"),
                "--machine",
                "pb629",
                "status",
            ],
            timeout=3,
        )
        running = code == 0
    _running_cache["value"] = running
    _running_cache["time"] = now
    return running


def card_names():
    code, out, err = run(["mdir", "-b", "-i", SPEC, "::/"])
    if code != 0:
        return None, err.strip() or "Cannot read the SD card image."
    names = []
    for line in out.splitlines():
        line = line.strip()
        if line.startswith("::/"):
            name = line[3:]
            if name and name not in (".", ".."):
                names.append(name)
    return names, ""


def safe_name(name):
    return bool(name) and "/" not in name.rstrip("/") and "\\" not in name and ".." not in name


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def send_page(self, message=""):
        names, error = card_names()
        running = emulator_running()
        if names is None:
            message = error
            names = []

        items = []
        for name in names:
            shown = html.escape(name)
            encoded = html.escape(urllib.parse.quote(name))
            if name.endswith("/"):
                action = ""
            else:
                action = f'<a class="button" href="/download?name={encoded}">Download</a>'
            items.append(
                f'<li><span class="name">{shown}</span><span class="actions">'
                f'{action}'
                f'<form method="post" action="/delete" class="inline">'
                f'<input type="hidden" name="name" value="{shown}">'
                f'<button type="submit">Delete</button></form></span></li>'
            )
        if not items:
            items.append('<li class="empty">The card is empty.</li>')

        warning = ""
        if running:
            warning = (
                '<div class="warning"><p>The emulator is running. '
                'Stop it before changing files.</p>'
                '<form method="post" action="/stop">'
                '<button type="submit">Stop emulator</button></form></div>'
            )
            upload = ""
        else:
            upload = (
                '<form method="post" action="/upload" enctype="multipart/form-data">'
                '<input type="file" name="file" required> '
                '<button type="submit">Upload</button></form>'
            )

        message_html = f'<p class="message">{html.escape(message)}</p>' if message else ""
        page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=5, user-scalable=yes">
<title>PocketBook SD Card</title>
<style>
body {{ font-family: sans-serif; margin: 1rem; line-height: 1.4; }}
h1 {{ font-size: 1.4rem; }}
ul {{ list-style: none; padding: 0; }}
li {{ padding: .7rem 0; border-bottom: 1px solid #ccc; }}
.name {{ display: block; word-break: break-all; margin-bottom: .5rem; }}
.actions {{ display: flex; gap: .5rem; flex-wrap: wrap; align-items: center; }}
.inline {{ display: inline; margin: 0; }}
button, .button {{ font-size: 1rem; padding: .6rem .8rem; }}
.warning {{ border: 2px solid #000; padding: .7rem; margin: 1rem 0; }}
.message {{ font-weight: bold; }}
.empty {{ color: #555; }}
</style>
</head>
<body>
<h1>PocketBook SD Card</h1>
{message_html}
{warning}
{upload}
<ul>{''.join(items)}</ul>
<p><a href="/">Refresh</a></p>
</body>
</html>"""
        data = page.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def redirect(self, message=""):
        target = "/"
        if message:
            target += "?msg=" + urllib.parse.quote(message)
        self.send_response(303)
        self.send_header("Location", target)
        self.end_headers()

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        query = urllib.parse.parse_qs(parsed.query)
        if parsed.path == "/download":
            self.download(query.get("name", [""])[0])
            return
        if parsed.path == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
            return
        self.send_page(query.get("msg", [""])[0])

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/stop":
            run([STOP], timeout=20)
            self.redirect("Emulator stopped.")
            return

        if emulator_running():
            self.redirect("Stop the emulator before changing the card.")
            return

        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length)

        if parsed.path == "/upload":
            content_type = self.headers.get("Content-Type", "")
            message = "Upload failed."
            try:
                raw = (
                    b"Content-Type: " + content_type.encode() +
                    b"\r\nMIME-Version: 1.0\r\n\r\n" + body
                )
                message_obj = BytesParser(policy=policy.default).parsebytes(raw)
                for part in message_obj.iter_parts():
                    filename = part.get_filename()
                    if not filename:
                        continue
                    filename = os.path.basename(filename.replace("\\", "/"))
                    payload = part.get_payload(decode=True) or b""
                    with tempfile.NamedTemporaryFile(delete=False) as tmp:
                        tmp.write(payload)
                        temp_path = tmp.name
                    try:
                        code, _, err = run(
                            ["mcopy", "-o", "-i", SPEC, temp_path, f"::/{filename}"]
                        )
                        message = f"Uploaded {filename}." if code == 0 else (
                            err.strip() or "Upload failed."
                        )
                    finally:
                        os.unlink(temp_path)
                    break
            except Exception as error:
                message = f"Upload failed: {error}"
            self.redirect(message)
            return

        if parsed.path == "/delete":
            form = urllib.parse.parse_qs(body.decode("utf-8", "replace"))
            name = form.get("name", [""])[0]
            if not safe_name(name):
                self.redirect("Invalid file name.")
                return
            command = "mdeltree" if name.endswith("/") else "mdel"
            code, _, err = run([command, "-i", SPEC, f"::/{name}"])
            self.redirect(
                f"Deleted {name}." if code == 0 else
                (err.strip() or "Delete failed.")
            )
            return

        self.redirect("Unknown action.")

    def download(self, name):
        if not safe_name(name) or name.endswith("/"):
            self.send_error(400, "Invalid file")
            return
        with tempfile.TemporaryDirectory() as tmpdir:
            code, _, err = run(["mcopy", "-o", "-i", SPEC, f"::/{name}", tmpdir + "/"])
            if code != 0:
                self.send_error(404, err.strip() or "File not found")
                return
            path = os.path.join(tmpdir, os.path.basename(name.rstrip("/")))
            if not os.path.isfile(path):
                matches = [p for p in os.listdir(tmpdir) if os.path.isfile(os.path.join(tmpdir, p))]
                if not matches:
                    self.send_error(404, "File not found")
                    return
                path = os.path.join(tmpdir, matches[0])
            with open(path, "rb") as handle:
                data = handle.read()
        self.send_response(200)
        self.send_header("Content-Type", "application/octet-stream")
        self.send_header(
            "Content-Disposition",
            f'attachment; filename="{os.path.basename(name)}"',
        )
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def main():
    server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    print(f"SD card web manager: http://192.168.1.30:{PORT}/")
    print("Stop with Ctrl-C.")
    server.serve_forever()


if __name__ == "__main__":
    main()
