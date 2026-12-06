# AI Project Brief

## Project

Build a battle-first, two-player co-op creature-collector RPG in Godot 4.x with GDScript and Python 3 data/test tooling. Each player owns a six-creature roster, chooses three, and cooperates in 2v2 double battles against AI. Create original content; do not use Nintendo-owned assets.

## Architecture layers

Implement in order, preserving one-way dependencies:

1. **Data** — generated game data and Python tooling.
2. **Battle core** — deterministic, headless rules and event production.
3. **AI** — decisions derived from read-only battle snapshots.
4. **Session/Net** — host-authoritative ENet multiplayer.
5. **Presentation** — screens, menus, and battle presentation.
6. **Overworld** — maps, co-op puzzles, and save flow.

## `BattleEngine` public API contract

The battle core is a headless `RefCounted` system. Its public contract should provide:

- `start_battle(initial_state, seed)` to initialize a battle and its deterministic RNG.
- `submit_action(action)` to accept a validated participant action.
- `step()` to resolve the next battle step and return the resulting ordered events.
- `get_snapshot()` to return a read-only view suitable for AI prediction and presentation.

Define concrete typed state, action, snapshot, and event types in the battle implementation phase. Keep the engine independent of scenes, UI, and networking; callers consume its event stream rather than reaching into its internals. AI prediction must not mutate the engine, snapshot, or RNG state.

## Working rules

- Use strict static typing in GDScript and explicit types for variables, parameters, and return values.
- Keep battle, AI, networking, presentation, and world responsibilities in their respective `scripts/` layers.
- Keep battle resolution headless and deterministic for a given initial state, action sequence, and seed.
- Use Python 3 for data and test tooling; do not add C#.
- Do not hand-write `.uid` files or add Nintendo-owned assets.
- Record decisions and handoffs in `docs/`; keep tests runnable headlessly where practical.

## Current state

Phase 0 is initialized: project configuration, an empty main scene, directory smoke test, documentation, and placeholder directories are present. No data scraper, battle math, AI rules, or gameplay screens have been implemented. The smoke test still needs to be run with Godot 4.x.
