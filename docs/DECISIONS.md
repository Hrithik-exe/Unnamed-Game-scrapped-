# Architectural Decisions

## Locked decisions

- **Engine and language:** Godot 4.x with GDScript; no C#.
- **Battle core:** a headless `RefCounted` implementation, driven by seeded RNG and exposing battle outcomes through an event stream.
- **AI:** prediction reads a battle snapshot and does not mutate battle state or RNG.
- **Multiplayer:** host-authoritative ENet sessions.
- **Assets:** no Nintendo-owned assets.

## Reference versions to pin

Pin exact commits or releases before implementation and record them here.

- [`Skeli789/Complete-Fire-Red-Upgrade`](https://github.com/Skeli789/Complete-Fire-Red-Upgrade): **TBD**
- [`rh-hideout/pokeemerald-expansion`](https://github.com/rh-hideout/pokeemerald-expansion): **TBD**

## Co-op rules to decide before Phase 4

- What happens if all three selected creatures of one player faint?
- Can a player switch in a creature from their bench while their partner remains active?
- Are duplicate species allowed across either player's roster or active selections?
