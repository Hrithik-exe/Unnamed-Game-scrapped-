extends Control
class_name BattleHud

@onready var message_label: Label = %MessageLabel
@onready var player_label: Label = %PlayerLabel
@onready var enemy_label: Label = %EnemyLabel
@onready var player_hp: ProgressBar = %PlayerHP
@onready var enemy_hp: ProgressBar = %EnemyHP
@onready var move_buttons: HBoxContainer = %MoveButtons
@onready var leave_button: Button = %LeaveButton

var _battle_manager: BattleManager
var _displayed_player_index: int = -1


func _ready() -> void:
	visible = false
	_battle_manager = BattleManager.new()
	add_child(_battle_manager)
	_battle_manager.battle_updated.connect(_on_battle_updated)
	EventBus.battle_started.connect(_on_battle_started)
	EventBus.battle_ended.connect(_on_battle_ended)
	leave_button.pressed.connect(_on_leave_pressed)


func begin_battle(player_team: Array[CreatureInstance], enemy_team: Array[CreatureInstance]) -> void:
	_battle_manager.start_battle(player_team, enemy_team)


func _on_battle_started(player_team: Array[CreatureInstance], enemy_team: Array[CreatureInstance]) -> void:
	visible = true
	_displayed_player_index = 0
	_build_move_buttons(player_team[0])
	_update_creature_labels(player_team[0], enemy_team[0])
	message_label.text = "A wild encounter!"


func _build_move_buttons(creature: CreatureInstance) -> void:
	for child: Node in move_buttons.get_children():
		child.queue_free()
	for index: int in range(creature.moves.size()):
		var button: Button = Button.new()
		button.text = creature.moves[index].move_name
		button.pressed.connect(_battle_manager.choose_move.bind(index))
		move_buttons.add_child(button)


func _update_creature_labels(player: CreatureInstance, enemy: CreatureInstance) -> void:
	player_label.text = "%s  Lv.%d" % [player.species_data.species_name, player.level]
	enemy_label.text = "%s  Lv.%d" % [enemy.species_data.species_name, enemy.level]
	player_hp.max_value = player.get_battle_stat("hp")
	player_hp.value = player.current_hp
	enemy_hp.max_value = enemy.get_battle_stat("hp")
	enemy_hp.value = enemy.current_hp


func _on_battle_updated(message: String) -> void:
	message_label.text = message
	if not _battle_manager.player_team.is_empty() and not _battle_manager.enemy_team.is_empty():
		if _displayed_player_index != _battle_manager._player_index and _battle_manager._player_index >= 0:
			_displayed_player_index = _battle_manager._player_index
			_build_move_buttons(_battle_manager.player_team[_displayed_player_index])
		_update_creature_labels(
			_battle_manager.player_team[maxi(0, _battle_manager._player_index)],
			_battle_manager.enemy_team[maxi(0, _battle_manager._enemy_index)]
		)


func _on_battle_ended(_player_won: bool) -> void:
	for child: Node in move_buttons.get_children():
		child.queue_free()


func _on_leave_pressed() -> void:
	if _battle_manager.state in [BattleManager.BattleState.VICTORY, BattleManager.BattleState.DEFEAT]:
		visible = false
