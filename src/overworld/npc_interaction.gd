extends Area2D
class_name NpcInteraction

@export_multiline var dialogue: String = "The tall grass is full of surprises!"

var _player_nearby: bool = false


func _process(_delta: float) -> void:
	if _player_nearby and Input.is_action_just_pressed("interact"):
		EventBus.dialogue_requested.emit(dialogue)


func _on_body_entered(body: Node2D) -> void:
	if body is PlayerController:
		_player_nearby = true


func _on_body_exited(body: Node2D) -> void:
	if body is PlayerController:
		_player_nearby = false
