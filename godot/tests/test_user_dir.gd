extends Node
## Kayıt klasörünün adı ve eski klasörden devralınan kayıtlar
func _ready() -> void:
	print("KLASOR ", OS.get_user_data_dir(), " | kayıt ", DirAccess.get_files_at("user://saves").size(), " | dil ", Game.settings.get("lang"), " | yer ", Game.save_dir())
	get_tree().quit()
