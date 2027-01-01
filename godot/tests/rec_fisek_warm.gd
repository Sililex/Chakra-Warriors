extends "res://tests/rec_shader_warm.gd"
## Havai fişek boyalarını menüdeki ön hazırlık listesine ekler (var olanlar korunur); TEST_ALANI=1
func _ready() -> void:
	var d = JSON.parse_string(FileAccess.get_file_as_string(ShaderWarm.DATA))
	items = d["items"]
	var once := items.size()
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "suiton", "village": "konoha", "hair_style": "kısa", "rank": 1}
	main._start_new_game()
	await get_tree().create_timer(2.0).timeout
	while main.loading != null:
		await get_tree().create_timer(0.3).timeout
	await get_tree().create_timer(3.0).timeout
	Hud.close_dialog()
	get_tree().node_added.connect(_on_added)
	for t in ["kure", "sogut", "halka", "citir", "arma"]:
		load("res://scripts/world/havai_fisek.gd").at(get_tree().current_scene, main.player.global_position + Vector3(0, 0, -40), 50.0, t, Color.ORANGE, Color.WHITE, "konoha")
		await get_tree().create_timer(3.0).timeout
	_save()
	var yol := []
	for k in items:
		if String(items[k].get("p", "")).contains("fisek"): yol.append(items[k])
	print("SW fisek once ", once, " simdi ", items.size(), " ", yol)
	get_tree().quit()
