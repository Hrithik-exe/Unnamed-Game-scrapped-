#!/usr/bin/env python3
"""Validate generated game data and its cross-file references."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
TYPE_NAMES = {
    "Bug",
    "Dark",
    "Dragon",
    "Electric",
    "Fairy",
    "Fighting",
    "Fire",
    "Flying",
    "Ghost",
    "Grass",
    "Ground",
    "Ice",
    "Normal",
    "Poison",
    "Psychic",
    "Rock",
    "Steel",
    "Water",
}
MOVE_TYPES = TYPE_NAMES | {"Stellar"}
REQUIRED_FILES = (
    "type_chart.json",
    "species.json",
    "moves.json",
    "abilities.json",
    "items.json",
    "learnsets.json",
)
BASE_STAT_KEYS = {"hp", "atk", "def", "spa", "spd", "spe"}
CATEGORIES = {"Physical", "Special", "Status"}


def load_json(filename: str) -> Any:
    with (DATA_DIR / filename).open(encoding="utf-8") as source:
        return json.load(source)


def is_id(value: Any) -> bool:
    return isinstance(value, str) and bool(re.fullmatch(r"[a-z0-9]+", value))


def validate(data: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    for filename in REQUIRED_FILES:
        if filename not in data:
            errors.append(f"Missing required file: data/{filename}")

    if errors:
        return errors

    type_chart = data["type_chart.json"]
    if not isinstance(type_chart, dict) or set(type_chart) != TYPE_NAMES:
        errors.append("type_chart.json must contain exactly the 18 canonical types")
    else:
        for attacking_type in TYPE_NAMES:
            row = type_chart.get(attacking_type)
            if not isinstance(row, dict) or set(row) != TYPE_NAMES:
                errors.append(
                    f"type_chart.json row {attacking_type} must contain all 18 types"
                )
                continue
            for defending_type, multiplier in row.items():
                if (
                    isinstance(multiplier, bool)
                    or not isinstance(multiplier, (int, float))
                    or multiplier not in {0.0, 0.5, 1.0, 2.0}
                ):
                    errors.append(
                        f"Invalid effectiveness {attacking_type}/{defending_type}: "
                        f"{multiplier!r}"
                    )

    species = data["species.json"]
    if not isinstance(species, dict) or not species:
        errors.append("species.json must be a non-empty object")
        species = {}
    abilities = data["abilities.json"]
    if not isinstance(abilities, dict) or not abilities:
        errors.append("abilities.json must be a non-empty object")
        abilities = {}
    for species_id, entry in species.items():
        if not is_id(species_id):
            errors.append(f"Invalid species ID: {species_id!r}")
        if not isinstance(entry, dict) or not all(
            key in entry
            for key in (
                "name",
                "types",
                "base_stats",
                "abilities",
                "weight_kg",
                "is_mega",
                "forme",
                "base_species",
                "battle_only",
                "required_item",
                "required_move",
            )
        ):
            errors.append(f"Species {species_id} has an incomplete schema")
            continue
        if not isinstance(entry["name"], str) or not entry["name"]:
            errors.append(f"Species {species_id} has an invalid name")
        if (
            not isinstance(entry["types"], list)
            or not entry["types"]
            or any(
                not isinstance(value, str) or value not in TYPE_NAMES
                for value in entry["types"]
            )
        ):
            errors.append(f"Species {species_id} has invalid types")
        stats = entry["base_stats"]
        if (
            not isinstance(stats, dict)
            or set(stats) != BASE_STAT_KEYS
            or any(
                not isinstance(stats.get(key), int)
                or isinstance(stats.get(key), bool)
                or not 1 <= stats[key] <= 255
                for key in BASE_STAT_KEYS
            )
        ):
            errors.append(f"Species {species_id} has invalid base stats")
        species_abilities = entry["abilities"]
        if not isinstance(species_abilities, dict) or not set(
            species_abilities
        ).issubset({"0", "1", "H"}):
            errors.append(f"Species {species_id} has an invalid abilities map")
        elif any(
            not is_id(ability_id) or ability_id not in abilities
            for ability_id in species_abilities.values()
        ):
            errors.append(f"Species {species_id} references an unknown ability")
        if (
            not isinstance(entry["weight_kg"], (int, float))
            or isinstance(entry["weight_kg"], bool)
            or entry["weight_kg"] < 0
        ):
            errors.append(f"Species {species_id} has invalid weight")
        if not isinstance(entry["is_mega"], bool):
            errors.append(f"Species {species_id} has invalid Mega metadata")
        for field in ("required_item", "required_move"):
            if entry[field] is not None and not is_id(entry[field]):
                errors.append(f"Species {species_id} has invalid {field}")

    moves = data["moves.json"]
    if not isinstance(moves, dict) or not moves:
        errors.append("moves.json must be a non-empty object")
        moves = {}
    for move_id, entry in moves.items():
        if not is_id(move_id):
            errors.append(f"Invalid move ID: {move_id!r}")
        if not isinstance(entry, dict) or not all(
            key in entry
            for key in (
                "name",
                "type",
                "category",
                "base_power",
                "accuracy",
                "pp",
                "priority",
                "target",
                "secondary_effects",
                "flags",
                "ai_flags",
            )
        ):
            errors.append(f"Move {move_id} has an incomplete schema")
            continue
        if (
            not isinstance(entry["type"], str)
            or entry["type"] not in MOVE_TYPES
            or not isinstance(entry["category"], str)
            or entry["category"] not in CATEGORIES
        ):
            errors.append(f"Move {move_id} has an invalid type or category")
        if any(
            not isinstance(entry[field], int) or isinstance(entry[field], bool)
            for field in ("base_power", "pp", "priority")
        ):
            errors.append(f"Move {move_id} has invalid numeric fields")
        if not isinstance(entry["target"], str) or not entry["target"]:
            errors.append(f"Move {move_id} has an invalid target")
        if (
            not isinstance(entry["accuracy"], (int, float, bool))
            or entry["accuracy"] is False
            or (
                not isinstance(entry["accuracy"], bool)
                and not 0 <= entry["accuracy"] <= 100
            )
        ):
            errors.append(f"Move {move_id} has invalid accuracy")
        if not isinstance(entry["secondary_effects"], list) or any(
            not is_id(effect) for effect in entry["secondary_effects"]
        ):
            errors.append(f"Move {move_id} has invalid secondary effects")
        for field in ("flags", "ai_flags"):
            flags = entry[field]
            expected_keys = (
                {
                    "contact",
                    "protect",
                    "sound",
                    "punch",
                    "bite",
                    "pulse",
                    "bullet",
                    "wind",
                    "slicing",
                }
                if field == "flags"
                else {
                    "is_setup",
                    "is_recovery",
                    "is_hazard",
                    "is_protect",
                    "is_redirection",
                    "is_spread",
                }
            )
            if (
                not isinstance(flags, dict)
                or set(flags) != expected_keys
                or any(not isinstance(value, bool) for value in flags.values())
            ):
                errors.append(f"Move {move_id} has invalid {field}")

    for filename in ("abilities.json", "items.json"):
        table = data[filename]
        if not isinstance(table, dict):
            errors.append(f"{filename} must contain an object")
            continue
        for entry_id, entry in table.items():
            if not is_id(entry_id) or not isinstance(entry, dict):
                errors.append(f"{filename} has an invalid entry: {entry_id!r}")
                continue
            if not all(
                isinstance(entry.get(field), str)
                for field in ("name", "description")
            ):
                errors.append(f"{filename} entry {entry_id} has invalid text fields")
            if filename == "abilities.json" and not isinstance(
                entry.get("hook_categories"), list
            ):
                errors.append(f"Ability {entry_id} has invalid hook categories")
            if filename == "items.json":
                berry_flags = entry.get("berry_flags")
                if (
                    not isinstance(entry.get("fling_power"), int)
                    or isinstance(entry.get("fling_power"), bool)
                    or not isinstance(berry_flags, dict)
                    or set(berry_flags) != {"is_berry", "has_berry_effect"}
                    or any(
                        not isinstance(value, bool)
                        for value in berry_flags.values()
                    )
                    or (
                        entry.get("mega_stone_target") is not None
                        and not is_id(entry.get("mega_stone_target"))
                    )
                ):
                    errors.append(f"Item {entry_id} has an incomplete schema")

    learnsets = data["learnsets.json"]
    if not isinstance(learnsets, dict):
        errors.append("learnsets.json must contain an object")
        learnsets = {}
    for species_id, move_ids in learnsets.items():
        if not is_id(species_id) or not isinstance(move_ids, list):
            errors.append(f"Invalid learnset for species {species_id!r}")
            continue
        if species_id not in species:
            errors.append(f"Learnset references unknown species {species_id}")
        if any(not is_id(move_id) or move_id not in moves for move_id in move_ids):
            errors.append(f"Learnset {species_id} references an unknown move")

    return errors


def main() -> int:
    try:
        data = {filename: load_json(filename) for filename in REQUIRED_FILES}
    except (OSError, json.JSONDecodeError) as error:
        print(f"Data validation failed: {error}")
        return 1

    errors = validate(data)
    if errors:
        print("Data validation failed:")
        for error in errors:
            print(f"- {error}")
        return 1

    print(
        "Data validation passed: "
        f"{len(data['species.json'])} species, "
        f"{len(data['moves.json'])} moves, "
        f"{len(data['abilities.json'])} abilities, "
        f"{len(data['items.json'])} items, "
        f"{len(data['learnsets.json'])} learnsets."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
