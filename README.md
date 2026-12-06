# Pokemon-Unnamed

A battle-first, two-player co-op creature-collector RPG. Each player brings a roster of six and selects three; the partners fight together in 2v2 double battles against AI. The intended co-op feel is inspired by games such as *It Takes Two*, while building a distinct world and using no Nintendo-owned assets.

## Project structure

- `data/` — generated JSON data from Pokémon Showdown's public text data
- `tools/` — Python 3 data and test tooling (standard library only)
- `refs/` — ignored, local read-only AI source references
- `scripts/battle/` — headless battle core
- `scripts/ai/` — AI rules and profiles
- `scripts/net/` — session and ENet networking
- `scripts/ui/` — screens and menus
- `scripts/world/` — overworld map, co-op puzzles, and save
- `scenes/` — Godot text scenes
- `tests/` — headless tests and simulations
- `docs/` — project documentation and AI handoff logs

## Tech stack

- Godot 4.x with GDScript
- Python 3 for data and test tooling

## Smoke test

From the repository root, run:

```sh
godot --headless -s res://tests/smoke_test.gd
```

The test checks that the project’s core directories exist and exits with code `0` when they do.

## Phase 1 data and AI references

From the repository root, use Python 3 to generate and validate game data, then
optionally fetch the pinned local C-source references:

```sh
python tools/build_game_data.py
python tools/validate_data.py
python tools/fetch_ai_refs.py
```

The data generator fetches Pokémon Showdown's public text battle data and writes
sorted JSON files under `data/`. The reference downloader stores C/documentation
files under ignored `refs/`; these are read-only research references, not game
assets or source to copy.
