extends Node
class_name BattleManager

const FALLBACK_MOVE: MoveData = preload("res://data/moves/tackle.tres")

signal battle_updated(message: String)

enum BattleState { INACTIVE, PLAYER_TURN, RESOLVING, VICTORY, DEFEAT }

var state: BattleState = BattleState.INACTIVE
var player_team: Array[CreatureInstance] = []
var enemy_team: Array[CreatureInstance] = []
var type_chart: TypeChart
var _player_index: int = 0
var _enemy_index: int = 0
var _turn_queue: Array[Dictionary] = []


func _ready() -> void:
	type_chart = TypeChart.load_json("res://data/type_chart.json")


func start_battle(player_party: Array[CreatureInstance], opponents: Array[CreatureInstance]) -> void:
	if (
		type_chart == null
		or player_party.is_empty()
		or opponents.is_empty()
		or player_party.size() > 6
		or opponents.size() > 6
	):
		return
	player_team = player_party.duplicate()
	enemy_team = opponents.duplicate()
	for creature: CreatureInstance in player_team + enemy_team:
		if creature == null or creature.species_data == null:
			return
		if creature.moves.is_empty():
			creature.moves.append(FALLBACK_MOVE)
	_player_index = _first_living(player_team)
	_enemy_index = _first_living(enemy_team)
	if _player_index < 0 or _enemy_index < 0:
		return
	state = BattleState.PLAYER_TURN
	EventBus.battle_started.emit(player_team, enemy_team)
	battle_updated.emit("A wild %s appeared!" % enemy_team[_enemy_index].species_data.species_name)


func choose_move(move_index: int) -> void:
	if state != BattleState.PLAYER_TURN:
		return
	var player: CreatureInstance = player_team[_player_index]
	var enemy: CreatureInstance = enemy_team[_enemy_index]
	if move_index < 0 or move_index >= player.moves.size():
		return
	state = BattleState.RESOLVING
	var player_move: MoveData = player.moves[move_index]
	var enemy_move: MoveData = enemy.moves[0]
	_turn_queue = [
		{"attacker": player, "defender": enemy, "move": player_move},
		{"attacker": enemy, "defender": player, "move": enemy_move},
	]
	if enemy.get_battle_stat("speed") > player.get_battle_stat("speed"):
		_turn_queue.reverse()
	for action: Dictionary in _turn_queue:
		var attacker: CreatureInstance = action["attacker"]
		var defender: CreatureInstance = action["defender"]
		var move: MoveData = action["move"]
		if not attacker.is_fainted() and not defender.is_fainted():
			_apply_move(attacker, defender, move)
	_finish_turn()


func _apply_move(attacker: CreatureInstance, defender: CreatureInstance, move: MoveData) -> void:
	var accuracy_stage: int = clampi(
		attacker.stat_stages.get("accuracy", 0) - defender.stat_stages.get("evasion", 0),
		-6,
		6
	)
	var accuracy_multiplier: float = (3.0 + accuracy_stage) / 3.0 if accuracy_stage >= 0 else 3.0 / (3.0 - accuracy_stage)
	var adjusted_accuracy: float = move.accuracy * accuracy_multiplier
	if randf_range(0.0, 100.0) >= adjusted_accuracy:
		battle_updated.emit("%s used %s, but missed!" % [attacker.species_data.species_name, move.move_name])
		return
	var damage: int = move.calculate_damage(attacker, defender, type_chart, randf_range(0.85, 1.0))
	defender.current_hp = maxi(0, defender.current_hp - damage)
	battle_updated.emit("%s used %s for %d damage." % [attacker.species_data.species_name, move.move_name, damage])


func _finish_turn() -> void:
	if enemy_team[_enemy_index].is_fainted():
		_enemy_index = _first_living(enemy_team)
		if _enemy_index < 0:
			state = BattleState.VICTORY
			battle_updated.emit("You won the battle!")
			EventBus.battle_ended.emit(true)
			return
	if player_team[_player_index].is_fainted():
		_player_index = _first_living(player_team)
		if _player_index < 0:
			state = BattleState.DEFEAT
			battle_updated.emit("Your party has been defeated.")
			EventBus.battle_ended.emit(false)
			return
	state = BattleState.PLAYER_TURN
	battle_updated.emit("Choose a move.")


func _first_living(team: Array[CreatureInstance]) -> int:
	for index: int in range(team.size()):
		if not team[index].is_fainted():
			return index
	return -1
