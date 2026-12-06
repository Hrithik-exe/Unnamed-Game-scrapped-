# Godot 4.7 GDScript guidelines

- Use GDScript only; do not add C# or external asset dependencies.
- Type every variable, parameter, and return value. Use `:=` when a local's type is clear from its initializer and an explicit type when it is not.
- Use `@export` for editor-configurable resource and scene properties, and `@onready` for nodes fetched from the scene tree.
- Name signals with past-tense or event-oriented names such as `battle_started`; emit through `EventBus` for cross-system communication.
- Check nullable resources and array indices before use, clamp stats and stage modifiers to their documented bounds, and validate external data before loading it.
- Keep `.tscn` files valid Godot 4 text scenes and use built-in shapes and controls for placeholders.
