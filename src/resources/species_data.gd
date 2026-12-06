extends Resource
class_name SpeciesData

@export var species_name: String = "Unknown"
@export var primary_type: String = "Normal"
@export var secondary_type: String = ""
@export var base_stats: Dictionary[String, int] = {
	"hp": 45,
	"attack": 49,
	"defense": 49,
	"special_attack": 65,
	"special_defense": 65,
	"speed": 45,
}
@export var learnable_moves: Array[MoveData] = []
