# PB629 Viewer Window

> 24 nodes · cohesion 0.20

## Key Concepts

- **sdcard-gui.py** (13 connections) — `scripts/sdcard-gui.py`
- **CardWindow** (12 connections) — `scripts/sdcard-gui.py`
- **.refresh()** (10 connections) — `scripts/sdcard-gui.py`
- **pb629-viewer.py** (8 connections) — `scripts/pb629-viewer.py`
- **run()** (8 connections) — `scripts/sdcard-gui.py`
- **.ensure_stopped()** (7 connections) — `scripts/sdcard-gui.py`
- **.message()** (7 connections) — `scripts/sdcard-gui.py`
- **.on_delete()** (6 connections) — `scripts/sdcard-gui.py`
- **subprocess** (6 connections)
- **.on_add()** (5 connections) — `scripts/sdcard-gui.py`
- **.on_save()** (5 connections) — `scripts/sdcard-gui.py`
- **emulator_running()** (5 connections) — `scripts/sdcard-gui.py`
- **.on_stop()** (4 connections) — `scripts/sdcard-gui.py`
- **.selected()** (4 connections) — `scripts/sdcard-gui.py`
- **main()** (3 connections) — `scripts/pb629-viewer.py`
- **card_names()** (3 connections) — `scripts/sdcard-gui.py`
- **gi** (2 connections)
- **gi_repository** (2 connections)
- **.__init__()** (2 connections) — `scripts/sdcard-gui.py`
- **.set_writable()** (2 connections) — `scripts/sdcard-gui.py`
- **main()** (2 connections) — `scripts/sdcard-gui.py`
- **signal** (2 connections)
- **PB629 reader window: live VNC screen with the physical bottom buttons.** (1 connections) — `scripts/pb629-viewer.py`
- **Plain GTK file manager for the emulated PB629 microSD card.** (1 connections) — `scripts/sdcard-gui.py`

## Relationships

- [SD Card Web Manager](SD_Card_Web_Manager.md) (5 shared connections)
- [PB629 App Development Docs](PB629_App_Development_Docs.md) (3 shared connections)
- [Reader Window Input](Reader_Window_Input.md) (2 shared connections)
- [PocketBook Emulator Setup](PocketBook_Emulator_Setup.md) (1 shared connections)
- [Guest Shell Command Runner](Guest_Shell_Command_Runner.md) (1 shared connections)

## Source Files

- `scripts/pb629-viewer.py`
- `scripts/sdcard-gui.py`

## Audit Trail

- EXTRACTED: 66 (100%)
- INFERRED: 0 (0%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [index](index.md) to navigate.*