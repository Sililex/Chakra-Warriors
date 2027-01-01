extends Node
## Donmuş Vadi: seyahat listesinde var, ışınlanınca oraya iner, Kurama orada
var main: Node
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 98, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.25, 0.4), "pants": Color(0.1, 0.1, 0.12), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	await main._start_new_game()
	await get_tree().create_timer(1.5).timeout
	Hud.close_dialog()
	var U = LazyFx.g("Menus") if false else load("res://scripts/ui/menus.gd")
	var sv := VBoxContainer.new()
	add_child(sv)
	U._harita_seyahat(sv, main, 400.0)
	var dug: Button = null
	for b in sv.get_children():
		if b is Button and (b.text.contains("Donmuş Vadi") or b.text.to_lower().contains("frozen valley")):
			dug = b
	print("VADI %s listede dugme: %s" % ["OK" if dug else "HATA", dug.text if dug else "yok"])
	if dug:
		dug.pressed.emit()
	sv.visible = false
	Game.world.env.time_of_day = 0.45
	await get_tree().create_timer(9.0).timeout
	var pl = main.player
	var lair: Vector3 = Game.from_map(TailedBeasts.LAIRS["kurama"])
	var ku = TailedBeasts.spawned.get("kurama")
	print("VADI %s yer adi '%s', Kurama inine %.0f m, zeminden %.1f, Kurama dogdu=%s" % ["OK" if pl.global_position.distance_to(lair) < 900.0 else "HATA", Game.region_name(pl.global_position) if Game.has_method("region_name") else "?", pl.global_position.distance_to(lair), pl.global_position.y - Game.terrain_height(pl.global_position.x, pl.global_position.z), ku != null])
	var d: Vector3 = lair - pl.global_position
	pl.yaw = rad_to_deg(atan2(-d.x, -d.z))
	pl.pitch = 4.0
	await get_tree().create_timer(1.5).timeout
	get_viewport().get_texture().get_image().save_jpg(ProjectSettings.globalize_path("res://").path_join("../_tmp/vadi.jpg"), 0.9)
	print("VADI BITTI")
	get_tree().quit()
