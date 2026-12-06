# Copilot Instructions

- Use strictly typed GDScript for all Godot scripts; give variables, parameters, and return values explicit types.
- Keep layers separate: `scripts/battle/` must not depend on UI or networking, and AI prediction paths must not mutate RNG state.
- Do not hand-write `.uid` files. Let Godot generate resource UIDs when needed.
- Do not add Nintendo-owned assets, including graphics, audio, fonts, or other game content.
