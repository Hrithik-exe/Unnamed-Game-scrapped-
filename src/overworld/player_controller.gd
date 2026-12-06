extends CharacterBody2D
class_name PlayerController

@export var tile_size: int = 16
@export var move_speed: float = 96.0

var _target_position: Vector2
var _moving: bool = false
var _facing: Vector2 = Vector2.DOWN


func _ready() -> void:
	global_position = global_position.snapped(Vector2(tile_size, tile_size))
	_target_position = global_position


func _physics_process(delta: float) -> void:
	if not _moving:
		_read_movement_input()
		return
	var direction: Vector2 = (_target_position - global_position).normalized()
	velocity = direction * move_speed
	move_and_slide()
	if global_position.distance_to(_target_position) <= move_speed * delta:
		global_position = _target_position
		velocity = Vector2.ZERO
		_moving = false


func _read_movement_input() -> void:
	var direction: Vector2 = Vector2.ZERO
	if Input.is_action_just_pressed("move_up"):
		direction = Vector2.UP
	elif Input.is_action_just_pressed("move_down"):
		direction = Vector2.DOWN
	elif Input.is_action_just_pressed("move_left"):
		direction = Vector2.LEFT
	elif Input.is_action_just_pressed("move_right"):
		direction = Vector2.RIGHT
	if direction == Vector2.ZERO:
		return
	_facing = direction
	var destination: Vector2 = global_position + direction * tile_size
	var query: PhysicsRayQueryParameters2D = PhysicsRayQueryParameters2D.create(global_position, destination, collision_mask)
	query.exclude = [get_rid()]
	var hit: Dictionary = get_world_2d().direct_space_state.intersect_ray(query)
	if hit.is_empty():
		_target_position = destination
		_moving = true
