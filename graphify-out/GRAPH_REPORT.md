# Graph Report - pb629-dev  (2026-12-05)

## Corpus Check
- cluster-only mode — file stats not available

## Summary
- 194 nodes · 363 edges · 19 communities (10 shown, 9 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 7 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `587973aa`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Community 0
- Community 1
- Community 2
- Community 3
- Community 4
- Community 5
- Community 6
- Community 7
- Community 8
- Community 9
- Community 10
- Community 11
- Community 12
- Community 13
- Community 14
- Community 15
- Community 16
- Community 17
- Community 18

## God Nodes (most connected - your core abstractions)
1. `CardWindow` - 12 edges
2. `draw_all()` - 12 edges
3. `jsmntok_t` - 12 edges
4. `handle_touch()` - 10 edges
5. `jsmn_parser` - 9 edges
6. `ReaderWindow` - 9 edges
7. `main_handler()` - 9 edges
8. `copy_text()` - 9 edges
9. `Handler` - 8 edges
10. `text_line()` - 8 edges

## Surprising Connections (you probably didn't know these)
- `network_worker()` --calls--> `jsmn_init()`  [INFERRED]
  src/main.c → src/jsmn.h
- `settings_load()` --calls--> `jsmn_init()`  [INFERRED]
  src/main.c → src/jsmn.h
- `network_worker()` --calls--> `jsmn_parse()`  [INFERRED]
  src/main.c → src/jsmn.h
- `settings_load()` --calls--> `jsmn_parse()`  [INFERRED]
  src/main.c → src/jsmn.h
- `find_key()` --references--> `jsmntok_t`  [EXTRACTED]
  src/main.c → src/jsmn.h

## Import Cycles
- None detected.

## Communities (19 total, 9 thin omitted)

### Community 0 - "Community 0"
Cohesion: 0.10
Nodes (25): best_ip(), draw_actions(), draw_all(), draw_book_icon(), draw_graphics_area(), draw_header(), draw_input_area(), draw_network_area() (+17 more)

### Community 1 - "Community 1"
Cohesion: 0.15
Nodes (28): jsmn_alloc_token(), jsmn_fill_token(), jsmn_init(), jsmn_parse(), jsmn_parse_primitive(), jsmn_parse_string(), jsmn_parser, pos (+20 more)

### Community 2 - "Community 2"
Cohesion: 0.19
Nodes (5): card_names(), emulator_running(), Handler, run(), safe_name()

### Community 3 - "Community 3"
Cohesion: 0.30
Nodes (5): card_names(), CardWindow, emulator_running(), main(), run()

### Community 4 - "Community 4"
Cohesion: 0.20
Nodes (3): main(), Guest, main()

### Community 5 - "Community 5"
Cohesion: 0.19
Nodes (5): Handler, key(), run(), screen_png(), tap()

### Community 7 - "Community 7"
Cohesion: 0.52
Nodes (6): create_card(), emulator_running(), require_image(), require_stopped(), sdcard.sh script, usage()

### Community 8 - "Community 8"
Cohesion: 0.80
Nodes (4): emulator_running(), ensure_stopped(), pause(), sdcard-menu.sh script

### Community 9 - "Community 9"
Cohesion: 0.67
Nodes (3): emu-start.sh script, start_viewer(), XDG_RUNTIME_DIR

### Community 10 - "Community 10"
Cohesion: 0.50
Nodes (4): jsmnerr, JSMN_ERROR_INVAL, JSMN_ERROR_NOMEM, JSMN_ERROR_PART

## Knowledge Gaps
- **11 isolated node(s):** `pos`, `toknext`, `toksuper`, `end`, `size` (+6 more)
  These have ≤1 connection - possible missing edges. (Counts symbols only; 56 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **9 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **What connects `pos`, `toknext`, `toksuper` to the rest of the system?**
  _11 weakly-connected nodes found - possible missing edges._
- **Should `Community 0` be split into smaller, more focused modules?**
  _Cohesion score 0.09523809523809523 - nodes in this community are weakly interconnected._
- **Should `Community 1` be split into smaller, more focused modules?**
  _Cohesion score 0.14942528735632185 - nodes in this community are weakly interconnected._