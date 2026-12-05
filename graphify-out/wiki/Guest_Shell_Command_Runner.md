# Guest Shell Command Runner

> 17 nodes · cohesion 0.20

## Key Concepts

- **put.py** (10 connections) — `scripts/put.py`
- **guest.py** (7 connections) — `scripts/guest.py`
- **main()** (7 connections) — `scripts/put.py`
- **Guest** (6 connections) — `scripts/put.py`
- **main()** (3 connections) — `scripts/guest.py`
- **socket** (3 connections)
- **sys** (3 connections)
- **time** (3 connections)
- **base64** (2 connections)
- **hashlib** (2 connections)
- **pathlib** (2 connections)
- **.close()** (2 connections) — `scripts/put.py`
- **.drain()** (2 connections) — `scripts/put.py`
- **.run()** (2 connections) — `scripts/put.py`
- **Run one shell command in the running PB629 guest over the serial socket.** (1 connections) — `scripts/guest.py`
- **.__init__()** (1 connections) — `scripts/put.py`
- **Copy a local file to the guest over the serial console using base64.** (1 connections) — `scripts/put.py`

## Relationships

- [PB629 App Development Docs](PB629_App_Development_Docs.md) (2 shared connections)
- [PB629 Viewer Window](PB629_Viewer_Window.md) (1 shared connections)

## Source Files

- `scripts/guest.py`
- `scripts/put.py`

## Audit Trail

- EXTRACTED: 27 (90%)
- INFERRED: 3 (10%)
- AMBIGUOUS: 0 (0%)

---

*Part of the graphify knowledge wiki. See [index](index.md) to navigate.*