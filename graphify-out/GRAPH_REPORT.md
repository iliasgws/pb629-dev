# Graph Report - pb629-dev  (2026-12-05)

## Corpus Check
- cluster-only mode — file stats not available

## Summary
- 252 nodes · 496 edges · 11 communities (10 shown, 1 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 24 edges (avg confidence: 0.83)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `5d0f1a40`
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
- PocketBook Emulator Setup
- Reader Window Input
- SD Card Image Script
- SD Card Menu Script

## God Nodes (most connected - your core abstractions)
1. `Agent guide: pb629-dev` - 28 edges
2. `App development guide` - 17 edges
3. `PocketBook Verse (PB629) development kit` - 17 edges
4. `Troubleshooting (docs)` - 13 edges
5. `CardWindow` - 12 edges
6. `draw_all()` - 12 edges
7. `jsmntok_t` - 12 edges
8. `handle_touch()` - 10 edges
9. `jsmn_parser` - 9 edges
10. `ReaderWindow` - 9 edges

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

## Communities (11 total, 1 thin omitted)

### Community 0 - "PB629 App Development Docs"
Cohesion: 0.08
Nodes (38): Agent guide: pb629-dev, src/main.c test app, Allwinner B288 SoC, apps/pb629-test.app, ARM soft-float ABI (-mfloat-abi=softfp), App development guide, Emulator (docs), put.py (+30 more)

### Community 1 - "Network Drawing App Core"
Cohesion: 0.12
Nodes (23): best_ip(), draw_actions(), draw_all(), draw_book_icon(), draw_graphics_area(), draw_header(), draw_input_area(), draw_network_area() (+15 more)

### Community 2 - "SD Card Web Manager"
Cohesion: 0.10
Nodes (10): Handler, key(), run(), screen_png(), tap(), card_names(), emulator_running(), Handler (+2 more)

### Community 3 - "JSON Parser Library"
Cohesion: 0.12
Nodes (32): jsmn_alloc_token(), jsmn_fill_token(), jsmn_init(), jsmn_parse(), jsmn_parse_primitive(), jsmn_parse_string(), jsmn_parser, pos (+24 more)

### Community 4 - "E-Ink Network UI"
Cohesion: 0.09
Nodes (17): draw_all(), draw_network_area(), full_refresh(), main(), main_handler(), network_worker(), partial_refresh_input(), settings_load() (+9 more)

### Community 5 - "PB629 Viewer Window"
Cohesion: 0.20
Nodes (6): main(), card_names(), CardWindow, emulator_running(), main(), run()

### Community 6 - "Guest Shell Command Runner"
Cohesion: 0.20
Nodes (3): main(), Guest, main()

### Community 7 - "PocketBook Emulator Setup"
Cohesion: 0.15
Nodes (14): emu-web.py (web screen server), pb629-viewer.py (reader window), sdcard.sh, PB629 QEMU machine model, PocketBook Web Screen (phone screen), QEMU, eink-emulator checkout (~/pocketbook-dev/eink-emulator), eink-emulator project (+6 more)

### Community 9 - "SD Card Image Script"
Cohesion: 0.52
Nodes (6): create_card(), emulator_running(), require_image(), require_stopped(), sdcard.sh script, usage()

### Community 10 - "SD Card Menu Script"
Cohesion: 0.80
Nodes (4): emulator_running(), ensure_stopped(), pause(), sdcard-menu.sh script

## Knowledge Gaps
- **19 isolated node(s):** `pos`, `toknext`, `toksuper`, `JSMN_ERROR_INVAL`, `JSMN_ERROR_NOMEM` (+14 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 63 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **1 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Agent guide: pb629-dev` connect `PB629 App Development Docs` to `SD Card Web Manager`, `PB629 Viewer Window`, `Guest Shell Command Runner`, `PocketBook Emulator Setup`, `SD Card Image Script`, `SD Card Menu Script`?**
  _High betweenness centrality (0.582) - this node is a cross-community bridge._
- **What connects `pos`, `toknext`, `toksuper` to the rest of the system?**
  _19 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `PB629 App Development Docs` be split into smaller, more focused modules?**
  _Cohesion score 0.08181818181818182 - nodes in this community are weakly interconnected._
- **Why does `App development guide` connect `PB629 App Development Docs` to `Network Drawing App Core`, `E-Ink Network UI`?**
  _High betweenness centrality (0.279) - this node is a cross-community bridge._
- **Should `Network Drawing App Core` be split into smaller, more focused modules?**
  _Cohesion score 0.11711711711711711 - nodes in this community are weakly interconnected._
- **Why does `PocketBook Verse (PB629) development kit` connect `PB629 App Development Docs` to `Network Drawing App Core`, `PocketBook Emulator Setup`?**
  _High betweenness centrality (0.231) - this node is a cross-community bridge._
- **Should `SD Card Web Manager` be split into smaller, more focused modules?**
  _Cohesion score 0.09982174688057041 - nodes in this community are weakly interconnected._