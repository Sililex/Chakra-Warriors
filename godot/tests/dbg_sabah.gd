extends Node
## Gerçek köyde: öğrencinin sabah dersi, geninin sabah çağrısı, panolardaki sefer ilanları. V=kontrol edilecek köyler
var main: Node

func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout

func _foto(ad: String) -> void:
	for i in 3: await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	im.resize(1280, 720)
	im.save_jpg("res://../_tmp/berber/sabah_%s.jpg" % ad, 0.88)

func _dugmeler(n: Node) -> Array:
	return n.find_children("*", "Button", true, false).filter(func(b): return b.is_visible_in_tree() and not b.is_queued_for_deletion())

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().create_timer(170.0, true, false, true).timeout.connect(func(): print("SABAH bekci: sure doldu"); get_tree().quit())
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "suiton", "village": "konoha", "hair_style": "kısa", "hair": Color(0.3, 0.3, 0.36), "top": Color(0.4, 0.42, 0.46), "skin": Color(0.95, 0.8, 0.68), "eye": Color(0.4, 0.5, 0.6)}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null:
		await _w(0.3)
	await _w(6.0)
	Hud.close_dialog()
	if Interiors.inst and Interiors.inst.inside != "":
		await Interiors.inst.exit()
	Cheats.weather = "açık"
	var pl = main.player
	var TA = LazyFx.g("TakimAntrenman")
	Game.profile["active_mission"] = {}
	# 1) panolar: her köyde sefer ilanı çıkıyor mu, yeri karada mı
	for r in [1, 2, 3]:
		Game.profile["rank"] = r
		var oz := {}
		for v in Game.world_info["villages"]:
			var vid := String(v["id"])
			var say := 0
			for k in 12:
				for m in Missions.board_missions(vid, true):
					if int(m.get("sefer", 0)) > 0: say += 1
			oz[vid] = say
		print("SABAH pano rutbe ", r, " (12 yenilemede sefer ilanı) ", oz)
	var kotu := []
	for v in Game.world_info["villages"]:
		for tur in ["talim", "harita", "iz", "derin"]:
			var m: Dictionary = Missions._q_sefer(String(v["id"]), tur)
			var a: Array = m["steps"][1]["at"]
			var p: Vector3 = Game.from_map(Vector2(float(a[0]), float(a[1])))
			var uz := Vector2(float(a[0]) - float(v["x"]), float(a[1]) - float(v["y"])).length() - float(v["r"])
			var su: bool = Game.water_level(p.x, p.z) > Game.terrain_height(p.x, p.z) + 0.3
			if su or uz < 100.0:
				kotu.append([v["id"], tur, snappedf(uz, 1), su])
	print("SABAH kamp yeri suda / köyün içinde olanlar ", kotu)
	# 2) öğrenci: sabah dersi
	Game.profile["rank"] = 0
	Game.profile["flags"]["academy_passed"] = false
	var kay: Dictionary = TA.kayit()
	kay["konu"] = "ders"
	kay["konu_gun"] = kay["gun"]
	kay["son"] = 0
	kay["soy"] = 0
	kay["tod"] = 0.27
	Game.profile.erase("waypoint")
	Game.world.env.time_of_day = 0.27
	await _w(2.5)
	print("SABAH öğrenci çağrı ", int(kay["soy"]) == int(kay["gun"]), " işaret ", Game.profile.get("waypoint"), " köyde ", TA._koyde(), " sessiz ", Missions.quiet(), " gün ", kay)
	for s in [1, 4]:
		Progress.set_story(s)
		Progress._academy()
		await _w(0.4)
		print("SABAH akademi hikaye ", s, " seçenekler ", Hud.dlg_opts() if Hud.has_method("dlg_opts") else TA.ders_secenek().map(func(x): return x["label"]))
		Hud.close_dialog()
	Progress.set_story(1)
	var xp0 = Game.profile.get("xp", 0)
	TA.ders_secenek()[0]["cb"].call()
	await _w(3.0)
	await _foto("ders")
	var n := 0
	while TA.I().aktif == "ders" and n < 12:
		var L := _dugmeler(get_tree().root).filter(func(b): return String(b.text).begins_with("A)"))
		if L.is_empty(): break
		L[0].pressed.emit()
		n += 1
		await _w(0.35)
	await _w(0.6)
	print("SABAH ders bitti ", TA.I().aktif == "", " soru ", n, " sayı ", kay["sayi"], " seçenek kaldı mı ", TA.ders_secenek().size(), " durmuş ", Game.paused, " pencere ", Hud.dialog_open(), " işaret ", Game.profile.has("waypoint"))
	Hud.close_dialog()
	# 3) genin: antrenman alanında hoca ve takım
	Game.profile["rank"] = 1
	Game.profile["flags"]["academy_passed"] = true
	LazyFx.g("GeninSquad").ensure_formed()
	kay["gun"] = int(kay["gun"]) + 1
	kay["konu"] = "takim"
	kay["konu_gun"] = kay["gun"]
	await _w(2.0)
	var w = Game.profile.get("waypoint")
	print("SABAH genin çağrı ", int(kay["soy"]) == int(kay["gun"]), " işaret ", w)
	if w is Array:
		pl.respawn(Vector3(w[0], w[1], w[2]) + Vector3(0, 1.0, 9.0))
		await _w(3.0)
		var T = TA.I()
		print("SABAH alanda hoca ", T.hoca != null, " arkadaş ", T.esler.size(), " nokta ", T.nokta.get("label"), " uzaklık ", snappedf(pl.global_position.distance_to(T._yer), 0.1))
		if T.hoca != null:
			var cam := Camera3D.new()
			main.add_child(cam)
			var h: Vector3 = T.hoca.global_position
			cam.global_position = h + Vector3(4.0, 2.0, 6.0)
			cam.look_at(h + Vector3.UP * 1.0)
			cam.current = true
			await _w(0.5)
			await _foto("genin")
			cam.queue_free()
			pl.cam.current = true
			T.isle({})
			await _w(0.4)
			await _foto("konusma")
			Hud.close_dialog()
	print("SABAH bitti")
	get_tree().quit()
