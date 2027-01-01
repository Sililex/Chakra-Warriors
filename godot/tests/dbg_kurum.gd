extends Node
## Köy kurumları (2026-12-21): VIDS=kiri,iwa,... her köyde akademi + hastane + Kage kapısı: dışarıdan görüntü (kapıya bakan kamera),
## gir -> içeriden görüntü -> çık -> yerde mi, yürüyebiliyor mu. Sonra köyün bütün öteki kapıları için gir / çık denetimi (görüntüsüz).
## Görüntüler _tmp/vadi/kurum/<köy>_<oda>_{dis,ic}.png
var main: Node


func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout


func _shot(ad: String) -> void:
	await _w(1.2)
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://../_tmp/vadi/kurum"))
	get_viewport().get_texture().get_image().save_png("res://../_tmp/vadi/kurum/%s.png" % ad)


func _gir_cik(pl, it: Dictionary) -> Array:
	pl.global_position = it["pos"] + Vector3.UP * 0.3
	pl.velocity = Vector3.ZERO
	await _w(0.4)
	Interiors.inst.enter(it)
	await _w(2.2)
	var inside: String = Interiors.inst.inside
	return [inside]


func _cikis(pl) -> Array:
	Interiors.inst.exit()
	await _w(1.8)
	var p0: Vector3 = pl.global_position
	var gh: float = Game.ground_height(p0.x, p0.z)
	var moved := 0.0
	for dir in [0.0, 90.0, 180.0, 270.0]:
		pl.yaw = dir
		Input.action_press("forward")
		await _w(0.5)
		Input.action_release("forward")
		moved = maxf(moved, pl.global_position.distance_to(p0))
		pl.global_position = p0
		pl.velocity = Vector3.ZERO
		await _w(0.1)
	return [moved > 1.5 and pl.global_position.y > gh - 0.5, moved, p0]


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2), "age": "adult"}
	main._start_new_game()
	while main.get("loading") != null:
		await _w(0.5)
	Hud.close_dialog()
	Game.world.env.time_of_day = 0.42
	for i in 10:   # yeni oyun evin içinde başlar: önce dışarı
		if Interiors.inst.inside == "" and not Interiors.inst.busy:
			break
		if not Interiors.inst.busy:
			Interiors.inst.exit()
		await _w(1.5)
	var vids: PackedStringArray = OS.get_environment("VIDS").split(",", false)
	var pl = main.player
	var cam := Camera3D.new()
	cam.far = 4000.0
	cam.fov = 62.0
	get_tree().current_scene.add_child(cam)
	for vid in vids:
		await main.fast_travel(vid)
		await _w(6.0)
		var doors = Interact.items.filter(func(it): return String(it.get("kind", "")) == "enter" and LazyFx.g("VillageFall").vid_at(it["pos"], 1.2) == vid)
		print("KURUM %s kapi=%d" % [vid, doors.size()])
		var bad := 0
		for it in doors:
			var room := String(it.get("room", ""))
			var onemli := room in ["academy", "hospital"] or room.ends_with("kage") or room == "leader"
			if onemli:   # dışarıdan: kapının 26 m önünden binaya bak
				var p: Vector3 = it["pos"]
				var o: Vector3 = (it["out"] as Vector3) if it.get("out") is Vector3 else p + Vector3(0, 0, 1)
				var d := Vector3(o.x - p.x, 0, o.z - p.z)
				d = d.normalized() if d.length() > 0.1 else Vector3(0, 0, 1)
				pl.global_position = p + Vector3.UP * 0.3
				await _w(2.5)
				cam.global_position = p + d * 26.0 + Vector3.UP * 9.0
				cam.look_at(p + Vector3.UP * 5.0)
				cam.make_current()
				Hud.visible = false
				await _shot("%s_%s_dis" % [vid, room])
				cam.clear_current()
				if pl.has_node("CamPivot") or pl.get("cam") != null:
					var pc = pl.get("cam")
					if pc is Camera3D:
						(pc as Camera3D).make_current()
				Hud.visible = true
			await _gir_cik(pl, it)
			var inside: String = Interiors.inst.inside
			if onemli and inside != "":
				Hud.visible = false
				await _shot("%s_%s_ic" % [vid, room])
				Hud.visible = true
			var r: Array = await _cikis(pl)
			if not r[0] or inside == "":
				bad += 1
			print("KURUM %s %s oda=%s cikis=%s hareket=%.1f %s" % ["OK " if r[0] and inside != "" else "TAKILDI", vid, inside, str((r[2] as Vector3).snapped(Vector3.ONE * 0.1)), r[1], String(it.get("label", "")).substr(0, 40)])
		print("KURUM %s bitti takilan=%d / %d" % [vid, bad, doors.size()])
	print("KURUM_BITTI")
	get_tree().quit()
