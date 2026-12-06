extends Node2D

const STARTER: SpeciesData = preload("res://data/species/fernling.tres")
const WILD_SPECIES: Array[SpeciesData] = [
	preload("res://data/species/embercub.tres"),
	preload("res://data/species/tidepup.tres"),
]
const TACKLE: MoveData = preload("res://data/moves/tackle.tres")
const LEAF_BURST: MoveData = preload("res://data/moves/leaf_burst.tres")
const VINE_WHIP: MoveData = preload("res://data/moves/vine_whip.tres")
const EMBER: MoveData = preload("res://data/moves/ember.tres")
const FLAME_CHARGE: MoveData = preload("res://data/moves/flame_charge.tres")
const WATER_PULSE: MoveData = preload("res://data/moves/water_pulse.tres")

@onready var player: PlayerController = $Player
@onready var battle_hud: BattleHud = $BattleHUD
@onready var dialogue_label: Label = $CanvasLayer/DialogueLabel


func _ready() -> void:
	randomize()
	var starter: CreatureInstance = CreatureInstance.new()
	starter.species_data = STARTER
	starter.level = 5
	starter.moves = [TACKLE, LEAF_BURST, VINE_WHIP]
	starter.initialize()
	GameState.add_creature(starter)
	EventBus.wild_encounter_requested.connect(_on_wild_encounter_requested)
	EventBus.dialogue_requested.connect(_on_dialogue_requested)
	EventBus.battle_ended.connect(_on_battle_ended)
	dialogue_label.visible = false


func _on_wild_encounter_requested() -> void:
	if battle_hud.visible or GameState.party.is_empty():
		return
	player.set_physics_process(false)
	var wild: CreatureInstance = CreatureInstance.new()
	wild.species_data = WILD_SPECIES.pick_random()
	wild.level = 3
	wild.moves = [EMBER, FLAME_CHARGE] if wild.species_data.primary_type == "Fire" else [TACKLE, WATER_PULSE]
	wild.initialize()
	battle_hud._battle_manager.start_battle(GameState.party, [wild])


func _on_dialogue_requested(text: String) -> void:
	dialogue_label.text = text
	dialogue_label.visible = true
	await get_tree().create_timer(2.5).timeout
	dialogue_label.visible = false


func _on_battle_ended(_player_won: bool) -> void:
	if _player_won:
		player.global_position = Vector2(80, 144)
	player.set_physics_process(true)
