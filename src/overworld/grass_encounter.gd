extends Area2D
class_name GrassEncounter

@export_range(0.0, 1.0, 0.05) var encounter_chance: float = 0.2
@export var encounter_cooldown: float = 2.0

var _cooldown: float = 0.0


func _process(delta: float) -> void:
	_cooldown = maxf(0.0, _cooldown - delta)


func _on_body_entered(body: Node2D) -> void:
	if not body is PlayerController or _cooldown > 0.0:
		return
	if randf() <= encounter_chance:
		_cooldown = encounter_cooldown
		EventBus.wild_encounter_requested.emit()
