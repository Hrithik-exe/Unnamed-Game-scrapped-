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
- [`rh-hideout/pokeemerald-expansion`](https://github.com/rh-hideout/pokeemerald-expansion): **d1d730cc978c7bc8b537b7bb8657aeee17353b1a**

## Co-op rules to decide before Phase 4

- What happens if all three selected creatures of one player faint?
- Can a player switch in a creature from their bench while their partner remains active?
- Are duplicate species allowed across either player's roster or active selections?

<!-- POKEEMERALD-EXPANSION-REFERENCE:START -->
## Pinned AI reference snapshot

- Repository: [`rh-hideout/pokeemerald-expansion`](https://github.com/rh-hideout/pokeemerald-expansion)
- Commit: [`d1d730cc978c7bc8b537b7bb8657aeee17353b1a`](https://github.com/rh-hideout/pokeemerald-expansion/commit/d1d730cc978c7bc8b537b7bb8657aeee17353b1a)
- Licensing: Reference files are local, read-only research material. Port behavior and ideas only; do not copy source lines or assets. No Nintendo-owned assets are included.

| File | Size (bytes) |
| --- | ---: |
| `src/battle_ai_main.c` | 300880 |
| `src/battle_ai_util.c` | 243171 |
| `src/battle_ai_switch.c` | 132222 |
| `include/constants/battle_ai.h` | 7406 |
| `include/battle_ai_main.h` | 3397 |
| `docs/tutorials/ai_flags.md` | 21954 |

- [`src/battle_ai_main.c`](https://github.com/rh-hideout/pokeemerald-expansion/blob/d1d730cc978c7bc8b537b7bb8657aeee17353b1a/src/battle_ai_main.c)
- [`src/battle_ai_util.c`](https://github.com/rh-hideout/pokeemerald-expansion/blob/d1d730cc978c7bc8b537b7bb8657aeee17353b1a/src/battle_ai_util.c)
- [`src/battle_ai_switch.c`](https://github.com/rh-hideout/pokeemerald-expansion/blob/d1d730cc978c7bc8b537b7bb8657aeee17353b1a/src/battle_ai_switch.c)
- [`include/constants/battle_ai.h`](https://github.com/rh-hideout/pokeemerald-expansion/blob/d1d730cc978c7bc8b537b7bb8657aeee17353b1a/include/constants/battle_ai.h)
- [`include/battle_ai_main.h`](https://github.com/rh-hideout/pokeemerald-expansion/blob/d1d730cc978c7bc8b537b7bb8657aeee17353b1a/include/battle_ai_main.h)
- [`docs/tutorials/ai_flags.md`](https://github.com/rh-hideout/pokeemerald-expansion/blob/d1d730cc978c7bc8b537b7bb8657aeee17353b1a/docs/tutorials/ai_flags.md)
<!-- POKEEMERALD-EXPANSION-REFERENCE:END -->
