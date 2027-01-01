extends Node
## Yeni dünya köy turu: her köy akışla kurulur (VillageStream.request), Blender kiti yerleşir; oyuncu köy kenarından merkeze
## bakar + Kage kapısının önünden görüntü. Satırlar "NV", görüntü _tmp/nw/v_<köy>_*.png. NV_ONLY=suna,kiri: yalnız bunlar.
var main: Node


func _w(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _shot(nm: String) -> void:
	get_viewport().get_texture().get_image().save_png("res://../_tmp/nw/%s.png" % nm)


func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://../_tmp/nw"))
	await get_tree().process_frame
	main.creator_state = {"slot": 95, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "top": Color(0.2, 0.32, 0.22), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.25)}
	main._start_new_game()
	await _w(5.0)
	while main.loading != null:
		await _w(0.5)
	Hud.close_dialog()
	for i in 10:
		if Interiors.inst.inside == "" and not Interiors.inst.busy:
			break
		if Interiors.inst.inside != "" and not Interiors.inst.busy:
			Interiors.inst.exit()
		await _w(1.5)
	var pl = main.player
	var vs = Game.find_named(Game.world, "VillageStream")
	var only := OS.get_environment("NV_ONLY")
	for v in Game.world_info["villages"]:
		var id := String(v["id"])
		if id == "konoha" or (only != "" and not id in only.split(",")):
			continue
		var c := Game.from_map(Vector2(float(v["x"]), float(v["y"])))
		var r := float(v["r"])
		var edge := Vector3(c.x, 0, c.z + r * 0.85)
		edge.y = Game.terrain_height(edge.x, edge.z) + 1.5
		pl.respawn(edge)
		pl.yaw = 0.0
		var rec: Dictionary = vs.request(id)
		var t0 := Time.get_ticks_msec()
		while not rec.get("done", false) and Time.get_ticks_msec() - t0 < 120000:
			await _w(0.5)
		await _w(4.0)
		pl.respawn(Vector3(edge.x, Game.terrain_height(edge.x, edge.z) + 1.5, edge.z))
		pl.yaw = 0.0
		await _w(3.0)
		print("NV %s kuruldu %d ms, FPS %d, oyuncu yerde %s" % [id, Time.get_ticks_msec() - t0, Engine.get_frames_per_second(), pl.is_on_floor()])
		_shot("v_%s_kenar" % id)
		if OS.get_environment("NV_TOP") != "":
			# yukarıdan plan görüntüsü (köy dizilişi): ayrı kamera, eğik ve dik
			var cam := Camera3D.new()
			cam.far = 6000.0
			add_child(cam)
			for k in 3:
				var hh: float = [160.0, 45.0, 8.0][k]
				var back: float = [260.0, 90.0, 55.0][k]
				cam.global_position = Vector3(c.x, Game.terrain_height(c.x, c.z) + hh, c.z + back)
				cam.look_at(Vector3(c.x, Game.terrain_height(c.x, c.z), c.z), Vector3.UP)
				cam.make_current()
				await _w(3.0)
				_shot("v_%s_ust%d" % [id, k])
			cam.queue_free()
			await _w(0.5)
		for it in Interact.items:
			if String(it.get("kind", "")) == "enter" and String(it.get("room", "")) in ["kage", "hokage", "home_player"]:
				var p: Vector3 = it["pos"]
				if Vector2(p.x, p.z).distance_to(Vector2(c.x, c.z)) < r * 1.6 + 80.0:
					var o: Vector3 = it.get("out", p + Vector3(0, 0, 6))
					var d := Vector3(o.x - p.x, 0, o.z - p.z).normalized()
					var at := p + d * 9.0
					at.y = Game.terrain_height(at.x, at.z) + 1.5
					pl.respawn(at)
					pl.yaw = rad_to_deg(atan2(d.x, d.z))
					await _w(2.5)
					_shot("v_%s_%s" % [id, String(it.get("room", ""))])
					print("NV %s kapı %s %s yerde %s" % [id, it.get("room", ""), p, pl.is_on_floor()])
		pl.respawn(Vector3(0, Game.terrain_height(0, 0) + 2.0, 0) + Vector3(0, 0, 0))
		await _w(1.5)
		vs.unload(id)
		await _w(1.0)
	print("NV bitti")
	get_tree().quit()
