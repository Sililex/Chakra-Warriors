extends Node
## Özel mekânlar: 14 usta ini, kale, mağara ağzı, sözleşme diyarları. L=ad,ad (boş: hepsi). ODA=köy:oda,köy:oda → oda içleri
var main: Node
func _w(s: float) -> void:
	await get_tree().create_timer(s).timeout

func _cek(ad: String) -> void:
	var f := 0.0
	for k in 4:
		await _w(0.4)
		f += Engine.get_frames_per_second()
	print("VADI %s FPS %.0f çizim %d üçgen %.1fM" % [ad, f / 4.0, Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1e6])
	get_viewport().get_texture().get_image().save_png("res://../_tmp/vadi/k_in_%s.png" % ad)

func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "top": Color(0.2, 0.32, 0.22), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.15, 0.1)}
	main._start_new_game()
	await _w(5.0)
	while main.loading != null:
		await _w(0.5)
	Hud.close_dialog()
	for i in 10:
		if Interiors.inst.inside == "" and not Interiors.inst.busy:
			break
		if not Interiors.inst.busy:
			Interiors.inst.exit()
		await _w(1.5)
	Cheats.weather = "açık"
	Hud.visible = false
	Game.world.env.time_of_day = 0.42
	var pl = main.player
	if OS.get_environment("ODA") != "":
		for q in OS.get_environment("ODA").split(","):
			var v: Dictionary = Game.village(q.get_slice(":", 0))
			var p := Vector3(float(v["x"]), 0, -float(v["y"]))
			p.y = Game.terrain_height(p.x, p.z) + 0.3
			pl.global_position = p
			await _w(0.5)
			var oda := q.get_slice(":", 1)
			var t0 := Time.get_ticks_msec()
			Interiors.inst.enter({"pos": p, "out": p, "room": oda, "kind": "enter", "vid": v["id"]})
			await _w(0.5)
			while Interiors.inst.busy:
				await get_tree().process_frame
			print("ODA %s %d ms" % [q, Time.get_ticks_msec() - t0])
			await _w(1.0)
			await _cek("%s_%s" % [oda, v["id"]])
			if OS.get_environment("UZUN") != "":
				await _w(20.0)
				await _cek("%s_%s_20sn" % [oda, v["id"]])
			Interiors.inst.exit()
			await _w(0.3)
			while Interiors.inst.busy:
				await get_tree().process_frame
		print("VADI bitti")
		get_tree().quit()
		return
	var yer := {}
	var LP = LegendPaths
	for pid in LP.lairs:
		var d: Array = LP.lairs[pid]
		yer[pid] = [Vector3(float(d[0]), 0, -float(d[1])), 36.0, 13.0]
	var HC = load("res://scripts/world/hozuki_castle.gd")
	yer["kale"] = [HC.pos(), 190.0, 60.0]
	yer["magara"] = [load("res://scripts/world/akatsuki_cave.gd").gate_pos(), 45.0, 14.0]
	for c in ["kurbağa", "yılan", "sümüklü"]:
		yer["diyar_" + c] = [load("res://scripts/world/contract_realms.gd").realm_pos(c), 70.0, 22.0]
	for lm in Game.world_info["landmarks"]:
		if String(lm["id"]) in ["valley_end", "forest_death"]:
			yer[String(lm["id"])] = [Vector2(float(lm["x"]), float(lm["y"])), 260.0 if lm["id"] == "valley_end" else 60.0, 90.0 if lm["id"] == "valley_end" else 8.0]
	var kv := Game.village("konoha")
	yer["konoha"] = [Vector2(float(kv["x"]), float(kv["y"])), 300.0, 70.0]
	var yv := Game.village("yu")
	yer["yu_kuzey"] = [Vector2(float(yv["x"]) - 45.0, float(yv["y"]) + 400.0), -75.0, 26.0]
	yer["konoha_bati"] = [Vector2(float(kv["x"]) - float(kv["r"]) - 250.0, float(kv["y"])), 60.0, 10.0]
	yer["konoha_dis"] = [Vector2(float(kv["x"]) + float(kv["r"]) + 250.0, float(kv["y"])), 60.0, 10.0]
	pl.set_physics_process(false)
	pl.visible = false
	var cam := Camera3D.new()
	cam.far = 4000.0
	cam.fov = 60.0
	get_tree().current_scene.add_child(cam)
	var L := OS.get_environment("L").split(",", false)
	for ad in yer:
		if not L.is_empty() and not L.has(ad):
			continue
		var c0: Vector3 = yer[ad][0] if yer[ad][0] is Vector3 else Vector3(yer[ad][0].x, 0, -yer[ad][0].y)
		c0.y = Game.terrain_height(c0.x, c0.z)
		print("YER %s %.0f,%.0f y %.1f" % [ad, c0.x, -c0.z, c0.y])
		var a := c0 + Vector3(float(yer[ad][1]) * 0.35, 0, float(yer[ad][1]) * (-1.0 if ad.begins_with("diyar") else 1.0))
		a.y = maxf(Game.terrain_height(a.x, a.z) + 3.0, c0.y + float(yer[ad][2]))
		pl.global_position = c0 + Vector3(0, 1.0, 12.0)
		cam.global_position = a
		cam.look_at(c0 + Vector3(0, 3.0, -8.0))
		cam.make_current()
		await _w(float(OS.get_environment("BEK")) if OS.get_environment("BEK") != "" else 14.0)
		await _cek(ad)
	print("VADI bitti")
	get_tree().quit()
