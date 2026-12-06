# AI Handoff Log

## DONE

- Initialized the Phase 0 Godot project skeleton and documentation structure.
- Added the main scene and directory smoke test.
- Added Phase 1 Pokémon Showdown data generation and validation scripts.
- Added a pinned, ignored local downloader for read-only pokeemerald-expansion AI references.

## OPEN

- Decide the three co-op rules listed in `DECISIONS.md` before Phase 4.
- Run the smoke test in an environment with Godot 4.x installed.
- Run the data generator and validator in a network-enabled environment; this session could not resolve the public data hosts.

## NEXT

- Review the generated data before beginning battle-core implementation.

## DECISIONS

- Follow the locked decisions and layer boundaries in `DECISIONS.md`.
- Current state: Phases 0 and 1 data tooling are initialized; battle, AI, networking, and gameplay UI systems are not implemented.

## Phase 1 commands

Run from the repository root with Python 3:

```sh
python tools/build_game_data.py
python tools/validate_data.py
python tools/fetch_ai_refs.py
```

The scripts use only Python's standard library. The generator reads Pokémon
Showdown's public text data; AI source references are downloaded locally under
ignored `refs/` and are for read-only research. Port logic only; do not copy
source lines or assets.
