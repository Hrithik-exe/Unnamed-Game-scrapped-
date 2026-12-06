extends Node

var party: Array[CreatureInstance] = []
var inventory: Dictionary[String, int] = {}


func add_creature(creature: CreatureInstance) -> void:
	if party.size() < 6:
		party.append(creature)


func add_item(item_id: String, amount: int = 1) -> void:
	if item_id.is_empty() or amount <= 0:
		return
	inventory[item_id] = inventory.get(item_id, 0) + amount
