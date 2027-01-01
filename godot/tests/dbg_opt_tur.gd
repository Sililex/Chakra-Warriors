extends "res://tests/dbg_fps_uc.gd"
## Optimizasyon turu: sınırsız FPS, 2560x1440, oyundaki gerçek yerler. YER=ad,ad (boş: hepsi). Her yerde ort FPS, en kötü %5, betik / çizim / kart payı

func _yer(ad: String, vid: String, kay: Vector3, yaw: float, sn := 5.0) -> void:
	var pl = main.player
	if vid != "":
		var v: Dictionary = Game.village(vid)
		var c := Game.from_map(Vector2(v["x"], v["y"]))
		pl.respawn(c + Vector3.UP * 3.0)
		if vid != "konoha":
			var vs = Game.world.find_child("VillageStream", true, false)
			var rec: Dictionary = vs.request(vid)
			var t0 := Time.get_ticks_msec()
			while not bool(rec.get("done", false)) and Time.get_ticks_msec() - t0 < 60000:
				await get_tree().create_timer(0.5).timeout
		kay += c
	var at: Vector3 = Missions.open_ground(kay, 8.0)
	at.y = Game.ground_height(at.x, at.z) + 0.6
	pl.respawn(at)
	pl.yaw = yaw
	main.world.env.time_of_day = 0.45
	await get_tree().create_timer(sn).timeout
	Hud.close_dialog()
	var L := []
	for i in 4:   # dört yöne bakış
		pl.yaw = yaw + 90.0 * i
		await get_tree().create_timer(0.5).timeout
		var o: Array = await _olc(1.4)
		L.append("%d/%d %s üçgen %.1f çizim %d" % [o[0], o[1], o[2], Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1e6, Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)])
	print("OPT ", ad, " | ", " | ".join(L), " | npc ", get_tree().get_nodes_in_group("npc").size())
	if OS.get_environment("PF") != "":
		await pf_yaz(ad)
	get_viewport().get_texture().get_image().save_jpg("D:/Naruto 3D Game/_tmp/opt/%s.jpg" % ad, 0.85)


func _ready() -> void:
	get_tree().create_timer(float(OS.get_environment("SURE")) if OS.has_environment("SURE") else 400.0, true, false, true).timeout.connect(func(): print("OPT bekci"); get_tree().quit())
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.85, 0.3, 0.12), "eye": Color(0.3, 0.5, 0.8), "top": Color(0.9, 0.45, 0.1), "height": 1.0, "build": 1.0}
	main._start_new_game()
	await get_tree().create_timer(2.0).timeout
	while main.loading != null:
		await get_tree().create_timer(0.3).timeout
	await get_tree().create_timer(6.0).timeout
	Hud.close_dialog()
	if Interiors.inst and Interiors.inst.inside != "":
		await Interiors.inst.exit()
	Cheats.weather = "clear"
	Game.perf_uncap = true
	Engine.max_fps = 0
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	var O: Vector3 = Game.konoha_bl.O
	var ist := OS.get_environment("YER").split(",", false)
	for q in [["konoha_cadde", "", O + Vector3(0, 0, 330), 0.0], ["konoha_kapi_disi", "", O + Vector3(0, 0, 1050), 180.0], ["orman", "", O + Vector3(900, 0, 1700), 0.0], ["antrenman", "", Exams.find_point(["training"]), 0.0],
			["kumo", "kumo", Vector3.ZERO, 0.0], ["kiri", "kiri", Vector3.ZERO, 0.0], ["suna", "suna", Vector3.ZERO, 0.0], ["iwa", "iwa", Vector3.ZERO, 0.0], ["ame", "ame", Vector3.ZERO, 0.0], ["oto", "oto", Vector3.ZERO, 0.0], ["yu", "yu", Vector3.ZERO, 0.0]]:
		if not ist.is_empty() and not q[0] in ist:
			continue
		await _yer(q[0], q[1], q[2], q[3])
	if ist.is_empty() or "dovus" in ist:   # kapı dışında 10 kişilik dövüş
		var at: Vector3 = Missions.open_ground(O + Vector3(60, 0, 1100), 10.0)
		main.player.respawn(at + Vector3.UP * 0.5)
		main.player.set("max_hp", 1e7)
		main.player.set("hp", 1e7)
		for i in 10:
			var e := Enemy.new()
			var a = Enemy.archetype("rogue" if i % 2 == 0 else "bandit", i)
			a["respawn"] = false
			a["hp"] = 1e6
			e.setup(a)
			get_tree().current_scene.add_child(e)
			e.global_position = Missions.open_ground(at + Vector3(cos(i * 0.63), 0, sin(i * 0.63)) * 7.0, 4.0)
			e.target = main.player
		await get_tree().create_timer(6.0).timeout
		for k in 3:
			print("OPT dovus10 ", await _olc(4.0), " çizim ", Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
		if OS.get_environment("PF") != "":
			await pf_yaz("dovus10")
	print("OPT bitti")
	get_tree().quit()
