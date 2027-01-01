extends Node
## Yeni dünya oyun içi deneme: yeni oyun (Konoha), yükleme, yeni Konoha'nın oyun noktaları, oyuncu zemini, yürüyüş, görüntüler.
## Satırlar "NW". Görüntü _tmp/nw/*.png
var main: Node


func _w(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _shot(nm: String) -> void:
	get_viewport().get_texture().get_image().save_png("res://../_tmp/nw/%s.png" % nm)


func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://../_tmp/nw"))
	await get_tree().process_frame
	var vid := OS.get_environment("NW_VILLAGE")
	if vid == "":
		vid = "konoha"
	main.creator_state = {"slot": 95, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": vid, "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "top": Color(0.2, 0.32, 0.22), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.25)}
	var t0 := Time.get_ticks_msec()
	main._start_new_game()
	await _w(5.0)
	while main.loading != null:
		await _w(0.5)
		if Time.get_ticks_msec() - t0 > 600000:
			print("NW yükleme 10 dk'yı aştı")
			break
	print("NW yüklendi ", (Time.get_ticks_msec() - t0) / 1000, " sn")
	Hud.close_dialog()
	for i in 10:
		if Interiors.inst.inside == "" and not Interiors.inst.busy:
			break
		if Interiors.inst.inside != "" and not Interiors.inst.busy:
			Interiors.inst.exit()
		await _w(1.5)
	await _w(3.0)
	var pl = main.player
	print("NW oyuncu ", pl.global_position, " zemin ", Game.terrain_height(pl.global_position.x, pl.global_position.z), " yerde ", pl.is_on_floor())
	_shot("0_baslangic")
	# Konoha noktaları
	var v := Game.village("konoha")
	var c := Game.from_map(Vector2(float(v["x"]), float(v["y"])))
	var kinds := {}
	for it in Interact.items:
		var p: Vector3 = it["pos"]
		if Vector2(p.x, p.z).distance_to(Vector2(c.x, c.z)) < 1300.0:
			var k := "%s/%s" % [it.get("kind", ""), it.get("room", "")]
			kinds[k] = kinds.get(k, 0) + 1
	print("NW konoha noktaları ", kinds)
	# önemli kapılar: yerde mi, binanın önünde mi
	for it in Interact.items:
		var room := String(it.get("room", ""))
		if room in ["academy", "hokage", "hospital", "home_player"]:
			var p2: Vector3 = it["pos"]
			print("NW kapı ", room, " ", p2, " zemin ", snappedf(Game.terrain_height(p2.x, p2.z), 0.01))
			pl.respawn(p2 + Vector3(0, 1.5, 0) + Vector3(0, 0, 6))
			await _w(2.5)
			_shot("kapi_" + room)
	# yürüyüş
	Input.action_press("forward")
	for k in 6:
		await _w(1.0)
		print("NW yürü ", pl.global_position, " yerde ", pl.is_on_floor())
	Input.action_release("forward")
	for k in 4:
		await _w(1.0)
		print("NW FPS ", Engine.get_frames_per_second(), " nesne ", Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME), " üçgen ", int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)), " bellek MB ", int(OS.get_static_memory_usage() / 1048576))
	# köy dışına bak: sur kapısından güneye
	var gate := Vector3(c.x, 0, c.z + 760.0)
	pl.respawn(Vector3(gate.x, Game.terrain_height(gate.x, gate.z) + 1.5, gate.z))
	pl.yaw = 0.0
	await _w(3.0)
	_shot("kapi_disi_kuzeye")
	pl.yaw = 180.0
	await _w(2.0)
	_shot("kapi_disi_guneye")
	print("NW bitti")
	get_tree().quit()
