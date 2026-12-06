extends Resource
class_name CreatureInstance

@export var species_data: SpeciesData
@export_range(1, 100, 1) var level: int = 5
@export var current_hp: int = 1
@export var moves: Array[MoveData] = []
@export var stat_stages: Dictionary[String, int] = {
	"attack": 0,
	"defense": 0,
	"special_attack": 0,
	"special_defense": 0,
	"speed": 0,
	"accuracy": 0,
	"evasion": 0,
}


func initialize() -> void:
	if species_data != null:
		current_hp = get_battle_stat("hp")
		if moves.is_empty():
			moves.assign(species_data.learnable_moves.slice(0, 4))


func get_battle_stat(stat_name: String) -> int:
	if species_data == null:
		return 1
	var base_stat: int = species_data.base_stats.get(stat_name, 1)
	var stat_value: int = floori(((2.0 * base_stat + 31.0) * level / 100.0) + 5.0)
	if stat_name == "hp":
		return floori(((2.0 * base_stat + 31.0) * level / 100.0) + level + 10.0)
	var stage: int = clampi(stat_stages.get(stat_name, 0), -6, 6)
	var stage_multiplier: float = (2.0 + stage) / 2.0 if stage >= 0 else 2.0 / (2.0 - stage)
	return maxi(1, floori(stat_value * stage_multiplier))


func change_stat_stage(stat_name: String, amount: int) -> void:
	if stat_name not in stat_stages:
		return
	stat_stages[stat_name] = clampi(stat_stages[stat_name] + amount, -6, 6)


func is_fainted() -> bool:
	return current_hp <= 0
