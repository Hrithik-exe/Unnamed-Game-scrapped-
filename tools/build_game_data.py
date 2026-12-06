#!/usr/bin/env python3
"""Build deterministic game data from Pokémon Showdown's public text data."""

from __future__ import annotations

import json
import re
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
POKEDEX_URL = "https://play.pokemonshowdown.com/data/pokedex.json"
MOVES_URL = "https://play.pokemonshowdown.com/data/moves.json"
ABILITIES_URL = "https://play.pokemonshowdown.com/data/abilities.js"
ITEMS_URL = "https://play.pokemonshowdown.com/data/items.js"
LEARNSETS_URL = "https://play.pokemonshowdown.com/data/learnsets.json"
TYPE_CHART_URL = "https://play.pokemonshowdown.com/data/typechart.js"
TYPE_CHART_FALLBACK_URL = (
    "https://raw.githubusercontent.com/smogon/pokemon-showdown/master/data/typechart.ts"
)
TYPE_NAMES = (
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
)

PROTECT_MOVES = {
    "banefulbunker",
    "burningbulwark",
    "craftyshield",
    "detect",
    "kingsshield",
    "matblock",
    "obstruct",
    "protect",
    "quickguard",
    "silktrap",
    "spikyshield",
    "wideguard",
}
REDIRECTION_MOVES = {"followme", "ragepowder", "spotlight"}
RECOVERY_MOVES = {
    "milkdrink",
    "moonlight",
    "morningsun",
    "recover",
    "roost",
    "shoreup",
    "slackoff",
    "softboiled",
    "strengthsap",
    "synthesis",
}
SETUP_MOVES = {
    "agility",
    "bellydrum",
    "calmmind",
    "curse",
    "dragondance",
    "geomancy",
    "nastyplot",
    "quiverdance",
    "shellsmash",
    "swordsdance",
}


def fetch_text(url: str) -> str:
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "Pokemon-Unnamed-data-builder/1.0"},
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            return response.read().decode("utf-8")
    except urllib.error.HTTPError as error:
        print(f"HTTP request failed for {url}: {error}")
        raise


def fetch_json(url: str) -> dict[str, Any]:
    value: Any = json.loads(fetch_text(url))
    if not isinstance(value, dict):
        raise ValueError(f"{url} did not contain a JSON object")
    return value


def parse_js_export(source: str, export_name: str, url: str) -> dict[str, Any]:
    source = re.sub(
        rf"^\s*exports\.{re.escape(export_name)}\s*=\s*",
        "",
        source,
        count=1,
    ).strip()
    source = re.sub(r";\s*$", "", source)
    source = re.sub(
        r"(?m)([{,]\s*)([A-Za-z_$][A-Za-z0-9_$]*)(\s*:)",
        r'\1"\2"\3',
        source,
    )
    source = re.sub(r",(\s*[}\]])", r"\1", source)
    value: Any = json.loads(source)
    if not isinstance(value, dict):
        raise ValueError(f"{url} did not contain a {export_name} object")
    return value


def fetch_js_export(url: str, export_name: str) -> dict[str, Any]:
    return parse_js_export(fetch_text(url), export_name, url)


def to_id(value: str) -> str:
    return re.sub(r"[^a-z0-9]", "", value.lower())


def write_json(filename: str, value: Any) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    path = DATA_DIR / filename
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def parse_type_chart(source: str) -> dict[str, dict[str, float]]:
    """Parse Showdown's damageTaken maps into attacker-by-defender multipliers."""
    defending_chart: dict[str, dict[str, int]] = {}
    type_names_by_id = {name.lower(): name for name in TYPE_NAMES}
    type_pattern = re.compile(r"(?m)^\s{1,4}([A-Za-z]+):\s*\{")
    for match in type_pattern.finditer(source):
        defending_type = type_names_by_id.get(match.group(1).lower())
        if defending_type is None:
            continue
        start = match.end()
        depth = 1
        index = start
        while index < len(source) and depth:
            if source[index] == "{":
                depth += 1
            elif source[index] == "}":
                depth -= 1
            index += 1
        block = source[start:index]
        damage_match = re.search(
            r"damageTaken:\s*\{([^}]*)\}", block, flags=re.DOTALL
        )
        if damage_match is None:
            continue
        values = {
            type_names_by_id[entry.group(1).lower()]: int(entry.group(2))
            for entry in re.finditer(
                r"([A-Za-z]+):\s*([0-3])\b", damage_match.group(1)
            )
            if entry.group(1).lower() in type_names_by_id
        }
        defending_chart[defending_type] = values

    missing = sorted(set(TYPE_NAMES) - set(defending_chart))
    if missing:
        raise ValueError(
            "Could not parse type chart entries for: " + ", ".join(missing)
        )

    taken_to_multiplier = {0: 1.0, 1: 2.0, 2: 0.5, 3: 0.0}
    return {
        attacking_type: {
            defending_type: taken_to_multiplier[
                defending_chart[defending_type].get(attacking_type, 0)
            ]
            for defending_type in TYPE_NAMES
        }
        for attacking_type in TYPE_NAMES
    }


def fetch_type_chart() -> dict[str, dict[str, float]]:
    try:
        chart = fetch_js_export(TYPE_CHART_URL, "BattleTypeChart")
        return type_chart_from_data(chart)
    except (OSError, ValueError):
        return parse_type_chart(fetch_text(TYPE_CHART_FALLBACK_URL))


def type_chart_from_data(
    chart: dict[str, Any],
) -> dict[str, dict[str, float]]:
    type_names_by_id = {name.lower(): name for name in TYPE_NAMES}
    defending_chart: dict[str, dict[str, int]] = {}
    for source_type, entry in chart.items():
        defending_type = type_names_by_id.get(source_type.lower())
        if defending_type is None or not isinstance(entry, dict):
            continue
        damage_taken = entry.get("damageTaken", {})
        if not isinstance(damage_taken, dict):
            continue
        defending_chart[defending_type] = {
            type_names_by_id[source_attacker.lower()]: int(value)
            for source_attacker, value in damage_taken.items()
            if source_attacker.lower() in type_names_by_id
            and isinstance(value, int)
            and value in {0, 1, 2, 3}
        }

    missing = sorted(set(TYPE_NAMES) - set(defending_chart))
    if missing:
        raise ValueError(
            "Could not parse type chart entries for: " + ", ".join(missing)
        )

    taken_to_multiplier = {0: 1.0, 1: 2.0, 2: 0.5, 3: 0.0}
    return {
        attacking_type: {
            defending_type: taken_to_multiplier[
                defending_chart[defending_type].get(attacking_type, 0)
            ]
            for defending_type in TYPE_NAMES
        }
        for attacking_type in TYPE_NAMES
    }


def normalize_species(source: dict[str, Any]) -> dict[str, dict[str, Any]]:
    normalized: dict[str, dict[str, Any]] = {}
    stat_names = {
        "hp": "hp",
        "atk": "atk",
        "def": "def",
        "spa": "spa",
        "spd": "spd",
        "spe": "spe",
    }
    for source_id, entry in source.items():
        if not isinstance(entry, dict) or not entry.get("name"):
            continue
        species_id = to_id(source_id)
        stats = entry.get("baseStats") or {}
        abilities = entry.get("abilities") or {}
        normalized[species_id] = {
            "abilities": {
                slot: to_id(name)
                for slot, name in sorted(abilities.items())
                if slot in {"0", "1", "H"} and isinstance(name, str)
            },
            "base_species": entry.get("baseSpecies", entry["name"]),
            "base_stats": {
                key: int(stats.get(source_key, 0))
                for key, source_key in stat_names.items()
            },
            "battle_only": entry.get("battleOnly"),
            "forme": entry.get("forme"),
            "is_mega": bool(entry.get("isMega", False)),
            "name": entry["name"],
            "required_item": to_id(entry["requiredItem"])
            if isinstance(entry.get("requiredItem"), str)
            else None,
            "required_move": to_id(entry["requiredMove"])
            if isinstance(entry.get("requiredMove"), str)
            else None,
            "types": list(entry.get("types", [])),
            "weight_kg": float(entry.get("weightkg", 0)),
        }
    return dict(sorted(normalized.items()))


def collect_effect_ids(move: dict[str, Any]) -> list[str]:
    effect_ids: set[str] = set()
    secondaries = move.get("secondaries") or []
    for effect in [move, *secondaries]:
        for field in ("status", "volatileStatus"):
            value = effect.get(field)
            if isinstance(value, str) and value:
                effect_ids.add(to_id(value))
    return sorted(effect_ids)


def normalize_moves(source: dict[str, Any]) -> dict[str, dict[str, Any]]:
    normalized: dict[str, dict[str, Any]] = {}
    for source_id, move in source.items():
        if not isinstance(move, dict) or not move.get("name"):
            continue
        move_id = to_id(source_id)
        category = move.get("category", "Status")
        flags = move.get("flags") or {}
        boosts = move.get("boosts") or {}
        secondaries = move.get("secondaries") or []
        target = move.get("target", "normal")
        power = move.get("basePower", 0)
        accuracy = move.get("accuracy", True)
        pp = move.get("pp", 0)
        normalized[move_id] = {
            "accuracy": accuracy if accuracy is True else float(accuracy or 0),
            "ai_flags": {
                "is_hazard": bool(move.get("sideCondition")),
                "is_protect": move_id in PROTECT_MOVES,
                "is_recovery": bool(move.get("heal"))
                or bool(move.get("drain"))
                or move_id in RECOVERY_MOVES,
                "is_redirection": move_id in REDIRECTION_MOVES,
                "is_setup": move_id in SETUP_MOVES
                or any(
                    isinstance(value, (int, float)) and value > 0
                    for boost_set in [boosts]
                    + [
                        secondary.get("boosts") or {}
                        for secondary in secondaries
                    ]
                    for value in boost_set.values()
                ),
                "is_spread": target in {"allAdjacent", "allAdjacentFoes", "all"},
            },
            "base_power": int(power or 0),
            "category": category,
            "flags": {
                flag: bool(flags.get(flag, 0))
                for flag in (
                    "contact",
                    "protect",
                    "sound",
                    "punch",
                    "bite",
                    "pulse",
                    "bullet",
                    "wind",
                    "slicing",
                )
            },
            "name": move["name"],
            "priority": int(move.get("priority", 0)),
            "pp": int(pp or 0),
            "secondary_effects": collect_effect_ids(move),
            "target": target,
            "type": move.get("type", "Normal"),
        }
    return dict(sorted(normalized.items()))


def ability_hook_categories(ability: dict[str, Any]) -> list[str]:
    text = " ".join(
        str(ability.get(field, ""))
        for field in ("shortDesc", "desc")
    ).lower()
    patterns = {
        "damage": r"\bdamage\b|\bpower\b|\battack\b",
        "healing": r"\bheal(?:s|ing)?\b|\brestore\b",
        "items": r"\bitem\b|\bberry\b",
        "status": r"\bstatus\b|\bpoison(?:ed)?\b|\bparaly",
        "switching": r"\bswitch(?:es|ing)?\b|\bpivot\b",
        "terrain": r"\bterrain\b",
        "turn_order": r"\bspeed\b|\bpriority\b",
        "weather": r"\bweather\b|\brain\b|\bsun\b|\bsandstorm\b|\bsnow\b",
    }
    return sorted(
        category
        for category, pattern in patterns.items()
        if re.search(pattern, text)
    )


def normalize_abilities(source: dict[str, Any]) -> dict[str, dict[str, Any]]:
    normalized: dict[str, dict[str, Any]] = {}
    for source_id, ability in source.items():
        if not isinstance(ability, dict) or not ability.get("name"):
            continue
        description = ability.get("shortDesc") or ability.get("desc") or ""
        normalized[to_id(source_id)] = {
            "description": re.sub(r"\s+", " ", description).strip(),
            "hook_categories": ability_hook_categories(ability),
            "name": ability["name"],
        }
    return dict(sorted(normalized.items()))


def item_is_battle_relevant(item: dict[str, Any]) -> bool:
    return any(
        key in item
        for key in (
            "berry",
            "fling",
            "megaStone",
            "zMove",
            "onPlate",
            "onDrive",
            "onMemory",
            "naturalGift",
        )
    )


def normalize_items(source: dict[str, Any]) -> dict[str, dict[str, Any]]:
    normalized: dict[str, dict[str, Any]] = {}
    for source_id, item in source.items():
        if (
            not isinstance(item, dict)
            or not item.get("name")
            or not item_is_battle_relevant(item)
        ):
            continue
        description = item.get("shortDesc") or item.get("desc") or ""
        fling = item.get("fling") or {}
        normalized[to_id(source_id)] = {
            "berry_flags": {
                "has_berry_effect": bool(item.get("berry")),
                "is_berry": bool(item.get("isBerry", False)),
            },
            "description": re.sub(r"\s+", " ", description).strip(),
            "fling_power": int(fling.get("basePower", 0) or 0),
            "mega_stone_target": to_id(item["megaStone"])
            if isinstance(item.get("megaStone"), str)
            else None,
            "name": item["name"],
        }
    return dict(sorted(normalized.items()))


def normalize_learnsets(
    source: dict[str, Any], valid_move_ids: set[str]
) -> dict[str, list[str]]:
    normalized: dict[str, list[str]] = {}
    for source_id, entry in source.items():
        if not isinstance(entry, dict):
            continue
        learnset = entry.get("learnset", {})
        if not isinstance(learnset, dict):
            continue
        species_id = to_id(source_id)
        normalized[species_id] = sorted(
            {
                to_id(move_id)
                for move_id, methods in learnset.items()
                if to_id(move_id) in valid_move_ids and methods
            }
        )
    return dict(sorted(normalized.items()))


def main() -> int:
    try:
        pokedex = fetch_json(POKEDEX_URL)
        moves_source = fetch_json(MOVES_URL)
        abilities_source = fetch_js_export(ABILITIES_URL, "BattleAbilities")
        items_source = fetch_js_export(ITEMS_URL, "BattleItems")
        learnsets_source = fetch_json(LEARNSETS_URL)
        type_chart = fetch_type_chart()

        species = normalize_species(pokedex)
        moves = normalize_moves(moves_source)
        abilities = normalize_abilities(abilities_source)
        items = normalize_items(items_source)
        learnsets = normalize_learnsets(learnsets_source, set(moves))

        write_json("type_chart.json", type_chart)
        write_json("species.json", species)
        write_json("moves.json", moves)
        write_json("abilities.json", abilities)
        write_json("items.json", items)
        write_json("learnsets.json", learnsets)
    except (OSError, ValueError, json.JSONDecodeError) as error:
        print(f"Data generation failed: {error}")
        return 1

    print(
        "Generated Showdown data: "
        f"{len(species)} species, {len(moves)} moves, "
        f"{len(abilities)} abilities, {len(items)} items, "
        f"{len(learnsets)} learnsets."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
