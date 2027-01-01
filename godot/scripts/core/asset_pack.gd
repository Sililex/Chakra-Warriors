extends Node
## FORK: mounts upstream_assets.pck (models / textures / data the public source does not contain, made by tools/asset_pack.py) under
## the project. First autoload, so it is there before any other script loads something. replace_files = false: our own files always win.

const NAME := "upstream_assets.pck"


func _init() -> void:
	var p := ProjectSettings.globalize_path("res://").path_join("../upstream_assets").path_join(NAME).simplify_path() if OS.has_feature("editor") \
		else OS.get_executable_path().get_base_dir().path_join(NAME)
	if not FileAccess.file_exists(p) or not ProjectSettings.load_resource_pack(p, false):
		push_error("Missing game data: %s (python tools/asset_pack.py <upstream version tag>)" % p)
