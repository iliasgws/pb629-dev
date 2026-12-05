# Graph Report - pb629-dev  (2026-12-05)

## Corpus Check
- 33 files · ~22,184 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 7 file(s) not represented in the graph (top: (none) 4, .desktop 3)

## Summary
- 329 nodes · 698 edges · 12 communities
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 24 edges (avg confidence: 0.83)
- Token cost: 10,908 input · 28,978 output

## Graph Freshness
- Built from commit: `fca467e4`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- PB629 App Development Docs
- Network Drawing App Core
- SD Card Web Manager
- JSON Parser Library
- E-Ink Network UI
- PB629 Viewer Window
- Guest Shell Command Runner
- t3reader/main.c
- t3reader/jsmn.h
- SD Card Image Script
- SD Card Menu Script
- t3reader

## God Nodes (most connected - your core abstractions)
1. `Agent guide: pb629-dev` - 28 edges
2. `copy_text()` - 18 edges
3. `App development guide` - 17 edges
4. `PocketBook Verse (PB629) development kit` - 17 edges
5. `Troubleshooting (docs)` - 13 edges
6. `CardWindow` - 12 edges
7. `draw_all()` - 12 edges
8. `jsmntok_t` - 12 edges
9. `fetch_relay_envs()` - 10 edges
10. `connect_now()` - 10 edges

## Surprising Connections (you probably didn't know these)
- `main()` --references--> `InkView native API`  [INFERRED]
  AGENTS.md → docs/app-development.md
- `ARM soft-float ABI (-mfloat-abi=softfp)` --conceptually_related_to--> `Makefile`  [EXTRACTED]
  docs/app-development.md → AGENTS.md
- `App development guide` --references--> `Makefile`  [EXTRACTED]
  docs/app-development.md → AGENTS.md
- `App development guide` --references--> `template/ starter project`  [EXTRACTED]
  docs/app-development.md → AGENTS.md
- `Agent guide: pb629-dev` --references--> `PocketBook Verse (PB629) device`  [EXTRACTED]
  AGENTS.md → docs/app-development.md

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **SD card image lifecycle in the emulator** — docs_emulator__ref__scripts_sdcard, sdcard_img, docs_emulator_pb629_machine, scripts_emu_stop [EXTRACTED 0.90]
- **E-Ink 70-pixel panel offset fix** — panel_offset_issue, setpaneltype_panel_disabled, src_main, full_update, inkview [EXTRACTED 0.95]
- **Emulator control and guest interaction scripts** — scripts_emu_start, scripts_emu_stop, scripts_install, scripts_launch, scripts_logs, scripts_qmp, scripts_guest, scripts_put [EXTRACTED 0.95]
- **Recommended validation loop** — makefile, scripts_emu_start, scripts_install, scripts_launch, scripts_logs, scripts_qmp, agents__ref__src_main [EXTRACTED 0.95]
- **App install and launch flow inside the guest** — docs_getting_started__ref__scripts_install, scripts_launch, apps_pb629_test_app, scripts_serial, scripts_logs [INFERRED 0.80]
- **Daily emulator control and observation workflow** — scripts_emu_start, scripts_emu_stop, docs_emulator__ref__scripts_pb629_viewer, scripts_serial, scripts_logs, scripts_emu_web_start [INFERRED 0.85]

## Communities (12 total, 0 thin omitted)

### Community 0 - "PB629 App Development Docs"
Cohesion: 0.06
Nodes (53): Agent guide: pb629-dev, src/main.c test app, Allwinner B288 SoC, apps/pb629-test.app, ARM soft-float ABI (-mfloat-abi=softfp), App development guide, Emulator (docs), emu-web.py (web screen server) (+45 more)

### Community 1 - "Network Drawing App Core"
Cohesion: 0.12
Nodes (23): src/jsmn.h JSON parser, best_ip(), draw_actions(), draw_all(), draw_book_icon(), draw_graphics_area(), draw_header(), draw_input_area() (+15 more)

### Community 2 - "SD Card Web Manager"
Cohesion: 0.10
Nodes (10): Handler, key(), run(), screen_png(), tap(), card_names(), emulator_running(), Handler (+2 more)

### Community 3 - "JSON Parser Library"
Cohesion: 0.12
Nodes (33): jsmn_alloc_token(), jsmn_fill_token(), jsmn_init(), jsmn_parse(), jsmn_parse_primitive(), jsmn_parse_string(), jsmn_parser, pos (+25 more)

### Community 4 - "E-Ink Network UI"
Cohesion: 0.09
Nodes (15): draw_all(), draw_network_area(), full_refresh(), main(), main_handler(), network_worker(), partial_refresh_input(), settings_load() (+7 more)

### Community 5 - "PB629 Viewer Window"
Cohesion: 0.14
Nodes (7): main(), ReaderWindow, card_names(), CardWindow, emulator_running(), main(), run()

### Community 6 - "Guest Shell Command Runner"
Cohesion: 0.20
Nodes (3): main(), Guest, main()

### Community 7 - "t3reader/main.c"
Cohesion: 0.13
Nodes (41): check_session(), config_defaults(), config_load(), config_save(), connect_now(), copy_text(), decode_percent(), device_poll() (+33 more)

### Community 8 - "t3reader/jsmn.h"
Cohesion: 0.16
Nodes (21): jsmn_alloc_token(), jsmn_fill_token(), jsmn_init(), jsmn_parse(), jsmn_parse_primitive(), jsmn_parse_string(), jsmn_parser, pos (+13 more)

### Community 9 - "SD Card Image Script"
Cohesion: 0.52
Nodes (6): create_card(), emulator_running(), require_image(), require_stopped(), sdcard.sh script, usage()

### Community 10 - "SD Card Menu Script"
Cohesion: 0.80
Nodes (4): emulator_running(), ensure_stopped(), pause(), sdcard-menu.sh script

### Community 11 - "t3reader"
Cohesion: 0.22
Nodes (8): Build, Emulator note, Install in the emulator, Pair, t3reader, Through a public Nginx route, What it does not do yet, What it does now

## Knowledge Gaps
- **29 isolated node(s):** `XDG_RUNTIME_DIR`, `pos`, `toknext`, `toksuper`, `JSMN_ERROR_INVAL` (+24 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 72 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Agent guide: pb629-dev` connect `PB629 App Development Docs` to `SD Card Web Manager`, `PB629 Viewer Window`, `Guest Shell Command Runner`, `SD Card Image Script`, `SD Card Menu Script`?**
  _High betweenness centrality (0.443) - this node is a cross-community bridge._
- **What connects `XDG_RUNTIME_DIR`, `pos`, `toknext` to the rest of the system?**
  _29 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `PB629 App Development Docs` be split into smaller, more focused modules?**
  _Cohesion score 0.05817028027498678 - nodes in this community are weakly interconnected._
- **Why does `App development guide` connect `PB629 App Development Docs` to `Network Drawing App Core`, `E-Ink Network UI`?**
  _High betweenness centrality (0.210) - this node is a cross-community bridge._
- **Should `Network Drawing App Core` be split into smaller, more focused modules?**
  _Cohesion score 0.11711711711711711 - nodes in this community are weakly interconnected._
- **Why does `PocketBook Verse (PB629) development kit` connect `PB629 App Development Docs` to `Network Drawing App Core`?**
  _High betweenness centrality (0.151) - this node is a cross-community bridge._
- **Should `SD Card Web Manager` be split into smaller, more focused modules?**
  _Cohesion score 0.10084033613445378 - nodes in this community are weakly interconnected._