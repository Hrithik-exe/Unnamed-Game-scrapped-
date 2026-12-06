extends Resource
class_name MoveData

@export var move_name: String = "Tackle"
@export var move_type: String = "Normal"
@export_range(0, 250, 1) var power: int = 40
@export_range(0, 100, 1) var accuracy: int = 100
@export var category: String = "physical"


func calculate_damage(
	attacker: CreatureInstance,
	defender: CreatureInstance,
	type_chart: TypeChart,
	random_factor: float = 1.0
) -> int:
	if power <= 0 or attacker.current_hp <= 0 or defender.current_hp <= 0:
		return 0
	var attack_stat: String = "special_attack" if category == "special" else "attack"
	var defense_stat: String = "special_defense" if category == "special" else "defense"
	var attack_value: int = attacker.get_battle_stat(attack_stat)
	var defense_value: int = maxi(1, defender.get_battle_stat(defense_stat))
	var base_damage: float = (((2.0 * attacker.level / 5.0) + 2.0) * power * attack_value / defense_value) / 50.0 + 2.0
	var effectiveness: float = type_chart.get_effectiveness(move_type, defender.species_data.primary_type)
	if not defender.species_data.secondary_type.is_empty():
		effectiveness *= type_chart.get_effectiveness(move_type, defender.species_data.secondary_type)
	if effectiveness <= 0.0:
		return 0
	var stab: float = 1.5 if move_type == attacker.species_data.primary_type or move_type == attacker.species_data.secondary_type else 1.0
	return maxi(1, int(floor(base_damage * stab * effectiveness * clampf(random_factor, 0.0, 1.0))))
