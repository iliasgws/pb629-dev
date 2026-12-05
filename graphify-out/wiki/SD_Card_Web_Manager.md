# SD Card Web Manager

> 34 nodes · cohesion 0.10

## Key Concepts

- **sdcard-web.py** (16 connections) — `scripts/sdcard-web.py`
- **emu-web.py** (13 connections) — `scripts/emu-web.py`
- **Handler** (8 connections) — `scripts/sdcard-web.py`
- **run()** (6 connections) — `scripts/sdcard-web.py`
- **Handler** (5 connections) — `scripts/emu-web.py`
- **run()** (5 connections) — `scripts/emu-web.py`
- **screen_png()** (5 connections) — `scripts/emu-web.py`
- **.do_POST()** (5 connections) — `scripts/sdcard-web.py`
- **os** (4 connections)
- **emulator_running()** (4 connections) — `scripts/sdcard-web.py`
- **.download()** (4 connections) — `scripts/sdcard-web.py`
- **.send_page()** (4 connections) — `scripts/sdcard-web.py`
- **.do_POST()** (3 connections) — `scripts/emu-web.py`
- **key()** (3 connections) — `scripts/emu-web.py`
- **tap()** (3 connections) — `scripts/emu-web.py`
- **card_names()** (3 connections) — `scripts/sdcard-web.py`
- **.do_GET()** (3 connections) — `scripts/sdcard-web.py`
- **safe_name()** (3 connections) — `scripts/sdcard-web.py`
- **tempfile** (3 connections)
- **http_server** (2 connections)
- **.do_GET()** (2 connections) — `scripts/emu-web.py`
- **.redirect()** (2 connections) — `scripts/sdcard-web.py`
- **urllib_parse** (2 connections)
- **email** (1 connections)
- **email_parser** (1 connections)
- *... and 9 more nodes in this community*

## Relationships

- [PB629 Viewer Window](PB629_Viewer_Window.md) (5 shared connections)
- [PB629 App Development Docs](PB629_App_Development_Docs.md) (2 shared connections)

## Source Files

- `scripts/emu-web.py`
- `scripts/sdcard-web.py`

## Audit Trail

- EXTRACTED: 63 (100%)
- INFERRED: 0 (0%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [index](index.md) to navigate.*