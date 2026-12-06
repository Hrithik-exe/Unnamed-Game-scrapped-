extends Resource
class_name TypeChart

@export var types: Array[String] = []
@export var matrix: Array[Array] = []


func get_effectiveness(attack_type: String, defense_type: String) -> float:
	var attack_index: int = types.find(attack_type)
	var defense_index: int = types.find(defense_type)
	if attack_index < 0 or defense_index < 0 or attack_index >= matrix.size():
		return 1.0
	var row: Array = matrix[attack_index]
	if defense_index >= row.size():
		return 1.0
	return float(row[defense_index])


static func load_json(path: String) -> TypeChart:
	var file: FileAccess = FileAccess.open(path, FileAccess.READ)
	if file == null:
		push_error("Unable to open type chart: %s" % path)
		return null
	var parsed: Variant = JSON.parse_string(file.get_as_text())
	if not parsed is Dictionary:
		push_error("Type chart JSON must contain an object.")
		return null
	var chart: TypeChart = TypeChart.new()
	var raw_types: Variant = parsed.get("types", [])
	var raw_matrix: Variant = parsed.get("matrix", [])
	if not raw_types is Array or not raw_matrix is Array:
		push_error("Type chart JSON is missing its types or matrix.")
		return null
	chart.types.assign(raw_types)
	for raw_row: Variant in raw_matrix:
		if not raw_row is Array or raw_row.size() != chart.types.size():
			push_error("Type chart rows must match the number of types.")
			return null
		chart.matrix.append(raw_row)
	if chart.matrix.size() != chart.types.size():
		push_error("Type chart must provide one row per type.")
		return null
	return chart
