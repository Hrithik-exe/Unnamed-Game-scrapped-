extends SceneTree


func _initialize() -> void:
	var required_paths: Array[String] = [
		"res://data",
		"res://tools",
		"res://scripts/battle",
		"res://scripts/ai",
		"res://scripts/net",
		"res://scripts/ui",
		"res://scripts/world",
		"res://scenes",
		"res://tests",
		"res://docs",
	]

	for path: String in required_paths:
		if not DirAccess.dir_exists_absolute(ProjectSettings.globalize_path(path)):
			push_error("Required project directory is missing: %s" % path)
			quit(1)
			return

	print("SMOKE TEST PASSED")
	quit(0)
