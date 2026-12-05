#!/usr/bin/env python3
"""Phone web view of the PB629 screen with image-only pinch zoom."""

import os
import subprocess
import tempfile
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

DEV = os.path.expanduser("~/pocketbook-dev/pb629-dev")
EINK = os.path.expanduser("~/pocketbook-dev/eink-emulator")
QMP = os.path.join(EINK, "machines/pb629/pb629.qmp.sock")
QMP_PY = os.path.join(EINK, "scripts/eink-qmp.py")
PORT = int(os.environ.get("PB629_WEB_PORT", "8090"))
W = 758
H = 1024


def run(args, timeout=10):
    try:
        result = subprocess.run(
            args, capture_output=True, text=True, timeout=timeout
        )
    except (OSError, subprocess.TimeoutExpired):
        return 1, "", ""
    return result.returncode, result.stdout, result.stderr


def screen_png():
    if not os.path.exists(QMP):
        return None
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
        path = tmp.name
    try:
        code, _, _ = run(
            [
                os.path.join(EINK, ".venv", "bin", "python"),
                QMP_PY,
                "--machine",
                "pb629",
                "screendump",
                path,
            ],
            timeout=5,
        )
        if code != 0:
            return None
        with open(path, "rb") as handle:
            return handle.read()
    finally:
        try:
            os.unlink(path)
        except OSError:
            pass


def tap(x, y):
    x = max(0, min(W - 1, int(x)))
    y = max(0, min(H - 1, int(y)))
    run(
        [
            os.path.join(EINK, ".venv", "bin", "python"),
            QMP_PY,
            "--machine",
            "pb629",
            "tap",
            "--size",
            str(W),
            str(H),
            "--hold",
            "0.05",
            str(x),
            str(y),
        ],
        timeout=5,
    )


def key(name):
    run(
        [
            os.path.join(EINK, ".venv", "bin", "python"),
            QMP_PY,
            "--machine",
            "pb629",
            "hmp",
            f"sendkey {name}",
        ],
        timeout=5,
    )


PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no">
<title>PocketBook Verse</title>
<style>
  html, body { margin: 0; height: 100%; background: #111; color: #eee;
               font-family: sans-serif; overflow: hidden; }
  body { display: flex; flex-direction: column; }
  #bar { flex: 0 0 auto; display: flex; gap: .4rem; padding: .4rem;
         background: #1b2027; flex-wrap: wrap; align-items: center; }
  #bar button { font-size: 1rem; padding: .5rem .7rem; }
  #status { margin-left: auto; font-size: .8rem; color: #bbb; }
  #viewport { flex: 1 1 auto; position: relative; overflow: hidden;
              background: #000; touch-action: none; }
  #screen { position: absolute; top: 0; left: 0; display: block;
            transform-origin: 0 0; background: #fff; }
  #hint { flex: 0 0 auto; padding: .4rem; font-size: .8rem; color: #aaa;
          background: #111; }
</style>
</head>
<body>
<div id="bar">
  <button onclick="sendKey('home')">Home</button>
  <button onclick="sendKey('pgup')">Prev</button>
  <button onclick="sendKey('pgdn')">Next</button>
  <button onclick="sendKey('esc')">Menu</button>
  <button onclick="zoomBy(1.25)">+</button>
  <button onclick="zoomBy(0.8)">-</button>
  <button onclick="fit()">Fit</button>
  <span id="status">Live</span>
</div>
<div id="viewport"><img id="screen" src="/frame.png" alt="PocketBook screen"></div>
<div id="hint">Tap the screen to touch the reader. Pinch the screen to zoom only the screen.</div>
<script>
const img = document.getElementById('screen');
const viewport = document.getElementById('viewport');
const status = document.getElementById('status');
const IMG_W = 758;
const IMG_H = 1024;
let fitScale = 1;
let zoom = 1;
let tx = 0;
let ty = 0;
let fitted = false;
let pinching = false;
let pinchStartDist = 0;
let pinchStartZoom = 1;
let pinchStartMid = { x: 0, y: 0 };
let pinchStartTx = 0;
let pinchStartTy = 0;
let suppress = false;
let touchStart = null;

function apply() {
  const scale = fitScale * zoom;
  const scaledW = IMG_W * scale;
  const scaledH = IMG_H * scale;
  if (scaledW <= viewport.clientWidth) {
    tx = (viewport.clientWidth - scaledW) / 2;
  } else {
    tx = Math.min(0, Math.max(viewport.clientWidth - scaledW, tx));
  }
  if (scaledH <= viewport.clientHeight) {
    ty = (viewport.clientHeight - scaledH) / 2;
  } else {
    ty = Math.min(0, Math.max(viewport.clientHeight - scaledH, ty));
  }
  img.style.transform = `translate(${tx}px, ${ty}px) scale(${scale})`;
  status.textContent = 'Live · ' + Math.round(zoom * 100) + '%';
}

function fit() {
  zoom = 1;
  fitScale = Math.min(viewport.clientWidth / IMG_W,
                      viewport.clientHeight / IMG_H);
  tx = (viewport.clientWidth - IMG_W * fitScale) / 2;
  ty = (viewport.clientHeight - IMG_H * fitScale) / 2;
  apply();
}

function zoomBy(factor, cx = viewport.clientWidth / 2,
                cy = viewport.clientHeight / 2) {
  const oldScale = fitScale * zoom;
  const newZoom = Math.min(8, Math.max(1, zoom * factor));
  const ratio = (fitScale * newZoom) / oldScale;
  tx = cx - (cx - tx) * ratio;
  ty = cy - (cy - ty) * ratio;
  zoom = newZoom;
  apply();
}

function refresh() {
  if (pinching) return;
  img.src = '/frame.png?t=' + Date.now();
}
setInterval(refresh, 800);

function remotePoint(clientX, clientY) {
  const r = img.getBoundingClientRect();
  return {
    x: Math.round((clientX - r.left) * IMG_W / r.width),
    y: Math.round((clientY - r.top) * IMG_H / r.height),
  };
}

function sendTap(clientX, clientY) {
  const p = remotePoint(clientX, clientY);
  if (p.x < 0 || p.y < 0 || p.x >= IMG_W || p.y >= IMG_H) return;
  fetch('/tap', {
    method: 'POST',
    headers: {'Content-Type': 'application/x-www-form-urlencoded'},
    body: 'x=' + p.x + '&y=' + p.y,
  }).then(() => setTimeout(refresh, 250));
}

function sendKey(k) {
  fetch('/key', {
    method: 'POST',
    headers: {'Content-Type': 'application/x-www-form-urlencoded'},
    body: 'key=' + encodeURIComponent(k),
  }).then(() => setTimeout(refresh, 250));
}

function dist(a, b) {
  return Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY) || 1;
}
function mid(a, b) {
  return { x: (a.clientX + b.clientX) / 2,
           y: (a.clientY + b.clientY) / 2 };
}

viewport.addEventListener('touchstart', (event) => {
  event.preventDefault();
  event.stopPropagation();
  if (suppress) return;
  if (event.touches.length >= 2) {
    pinching = true;
    touchStart = null;
    const [a, b] = event.touches;
    pinchStartDist = dist(a, b);
    pinchStartZoom = zoom;
    pinchStartMid = mid(a, b);
    pinchStartTx = tx;
    pinchStartTy = ty;
  } else if (event.touches.length === 1) {
    const t = event.touches[0];
    touchStart = { x: t.clientX, y: t.clientY, time: Date.now() };
  }
}, { passive: false });

viewport.addEventListener('touchmove', (event) => {
  event.preventDefault();
  event.stopPropagation();
  if (suppress) return;
  if (pinching && event.touches.length >= 2) {
    const [a, b] = event.touches;
    const factor = dist(a, b) / pinchStartDist;
    const center = mid(a, b);
    const newZoom = Math.min(8, Math.max(1, pinchStartZoom * factor));
    const ratio = newZoom / pinchStartZoom;
    zoom = newZoom;
    tx = center.x - (pinchStartMid.x - pinchStartTx) * ratio;
    ty = center.y - (pinchStartMid.y - pinchStartTy) * ratio;
    apply();
  }
}, { passive: false });

function endTouch(event) {
  event.preventDefault();
  event.stopPropagation();
  if (event.touches.length === 0) {
    suppress = false;
    if (pinching) {
      pinching = false;
      return;
    }
    if (touchStart && event.changedTouches.length === 1) {
      const t = event.changedTouches[0];
      const moved = Math.hypot(t.clientX - touchStart.x,
                               t.clientY - touchStart.y);
      const elapsed = Date.now() - touchStart.time;
      if (moved < 12 && elapsed < 600) sendTap(t.clientX, t.clientY);
    }
    touchStart = null;
  } else if (pinching) {
    pinching = false;
    suppress = true;
  }
}
viewport.addEventListener('touchend', endTouch, { passive: false });
viewport.addEventListener('touchcancel', endTouch, { passive: false });

img.addEventListener('load', () => {
  if (!fitted && img.naturalWidth) {
    fitted = true;
    fit();
  } else {
    status.textContent = 'Live · ' + Math.round(zoom * 100) + '%';
  }
});
img.addEventListener('click', (event) => {
  sendTap(event.clientX, event.clientY);
});
window.addEventListener('resize', () => { if (fitted) fit(); });
</script>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def do_GET(self):
        path = urllib.parse.urlparse(self.path).path
        if path == "/frame.png":
            data = screen_png()
            if data is None:
                self.send_error(503, "Emulator screen unavailable")
                return
            self.send_response(200)
            self.send_header("Content-Type", "image/png")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        if path == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
            return
        data = PAGE.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        path = urllib.parse.urlparse(self.path).path
        length = int(self.headers.get("Content-Length", "0"))
        form = urllib.parse.parse_qs(self.rfile.read(length).decode())
        if path == "/tap":
            try:
                tap(form.get("x", ["0"])[0], form.get("y", ["0"])[0])
            except ValueError:
                pass
        elif path == "/key":
            key(form.get("key", ["home"])[0])
        self.send_response(204)
        self.end_headers()


def main():
    server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    print(f"PocketBook web screen: http://192.168.1.30:{PORT}/")
    server.serve_forever()


if __name__ == "__main__":
    main()
