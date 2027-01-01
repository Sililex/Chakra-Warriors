extends Node
## ANBU görevleri gerçek yerlerde: klan mahallesinde gece toplantısı, klanın habercisi, yabancı köyün Kage binasına sızma. V=iwa
var main: Node

func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout

func _foto(ad: String) -> void:
	for i in 3: await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	im.resize(1600, 900)
	im.save_jpg("res://../_tmp/berber/ag_%s.jpg" % ad, 0.88)

func _kam(at: Vector3, bak: Vector3, ad: String) -> void:
	var cm := Camera3D.new()
	main.add_child(cm)
	cm.fov = 62.0
	cm.global_position = at
	cm.look_at(bak)
	cm.current = true
	await _w(0.4)
	await _foto(ad)
	cm.queue_free()
	main.player.cam.current = true

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().create_timer(float(OS.get_environment("SURE")) if OS.has_environment("SURE") else 170.0, true, false, true).timeout.connect(func(): print("AG bekci: sure doldu"); get_tree().quit())
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "suiton", "village": "konoha", "hair_style": "kısa", "hair": Color(0.3, 0.3, 0.36), "top": Color(0.4, 0.45, 0.4), "height": 1.0, "build": 1.0}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null:
		await _w(0.3)
	await _w(6.0)
	Hud.close_dialog()
	if Interiors.inst and Interiors.inst.inside != "":
		await Interiors.inst.exit()
	var pl = main.player
	Game.profile["rank"] = 4
	Game.profile["flags"]["story_done"] = true
	Game.profile["active_mission"] = {}
	pl.set("max_hp", 90000.0)
	pl.set("hp", 90000.0)
	Game.world.env.time_of_day = 0.9
	var AG = LazyFx.g("AnbuGizli")
	var CP = LazyFx.g("ClanPolitics")
	var CI = LazyFx.g("ClanIssues")
	var vid := Progress.home()
	# 1) klan mahallesi
	for c in CP.clans_of(vid).slice(0, 2):
		var r: Dictionary = CP.rec(vid, c)
		r["rel"] = -45
		r["plot"] = 1
		r["plot_at"] = Aging.clock() + 9999.0
		var m: Dictionary = AG.gozetim_gorevi(vid, c)
		Missions.accept(m)
		await _w(0.6)
		var hd := Game.from_map(Vector2(m["steps"][0]["at"][0], m["steps"][0]["at"][1]))
		pl.respawn(hd + Vector3.UP * 0.6)
		await _w(4.0)
		var A = AG.I()
		print("AG mahalle ", c, " adim ", Missions.active().get("step"), " tur ", A.tur, " kisi ", A.kisiler.size(), " orta ", A.orta, " zemin ", snappedf(Game.ground_height(A.orta.x, A.orta.z), 0.01), " kapi ", LazyFx.g("ClanFolk").clan_doors(vid, c).slice(0, 1), " saat ", snappedf(Game.world.env.time_of_day, 0.01))
		if A.tur != "kulak":
			continue
		var yer: Vector3 = Missions.open_ground(A.orta + Vector3(-8.0, 0, 3.0), 3.0)
		pl.respawn(yer + Vector3.UP * 0.2)
		pl.set("lay_low", true)
		await _w(5.0)
		await _kam(A.orta + Vector3(3.2, 1.9, 4.2), A.orta + Vector3(-0.6, 0.8, 0), "toplanti_" + String(c))
		await _foto("dinle_" + String(c))
		print("AG dinleme soz ", A.soz_i, "/", A.sozler.size(), " fark ", snappedf(A.fark, 0.01), " uzak ", snappedf(pl.global_position.distance_to(A.orta), 0.1))
		pl.set("lay_low", false)
		Missions.abandon()
		Hud.close_dialog()
		await _w(0.5)
	# 2) kendi klanının habercisi ve klan başını uyarma
	var kc: String = CP.clans_of(vid)[0]
	Game.profile["clan"] = kc
	var kr: Dictionary = CP.rec(vid, kc)
	kr["rel"] = -20
	kr["watch"] = true
	kr["plot"] = 0
	kr["soru_at"] = 0.0
	AG._t = 0.0
	AG.tick(1.0)
	var t := 0.0
	while t < 14.0 and not Hud.dialog_open():
		await _w(0.5)
		t += 0.5
	print("AG haberci sn ", t, " konusma ", Hud.last_dialog, " secenek ", (Hud.last_options as Array).map(func(x): return x["label"]), " soz ", LazyFx.g("ClanLead").say(kc))
	await _foto("haberci")
	if Hud.dialog_open() and (Hud.last_options as Array).size() > 0:
		var cb: Callable = Hud.last_options[0]["cb"]
		Hud.close_dialog()
		cb.call()
	await _w(0.6)
	print("AG haberci sonrasi soz ", LazyFx.g("ClanLead").say(kc), " gozetim ", kr.get("watch"), " suphe ", Game.profile.get("anbu_suphe", 0))
	Hud.close_dialog()
	Game.profile["clan"] = "none"
	# 3) yabancı köyde sızma
	for f in OS.get_environment("V").split(",", false):
		var v: Dictionary = Game.village(f)
		pl.respawn(Game.from_map(Vector2(v["x"], v["y"])) + Vector3.UP * 3.0)
		var rec: Dictionary = Game.world.find_child("VillageStream", true, false).request(f)
		var t0 := Time.get_ticks_msec()
		while not bool(rec.get("done", false)) and Time.get_ticks_msec() - t0 < 60000:
			await _w(0.5)
		Game.world.env.time_of_day = 0.9
		var m: Dictionary = AG.sizma_gorevi(vid, f)
		Missions.accept(m)
		await _w(0.6)
		pl.respawn(Game.from_map(Vector2(m["steps"][0]["at"][0], m["steps"][0]["at"][1])) + Vector3.UP * 0.8)
		await _w(3.0)
		var A = AG.I()
		var kp = CI.office_pos(f)
		print("AG sizma ", f, " adim ", Missions.active().get("step"), " tur ", A.tur, " makam ", kp, " orta ", A.orta)
		if A.tur != "sizma":
			continue
		for g in Missions.st["guards"]:
			print("AG nobetci uzak ", snappedf(g.global_position.distance_to(A.orta), 0.1), " y ", snappedf(g.global_position.y, 0.1), " zemin ", snappedf(Game.ground_height(g.global_position.x, g.global_position.z), 0.1), " kiyafet ", g.arch.get("name", "?"))
		var it: Dictionary = {}
		for x in Interact.items:
			if String(x.get("room", "")) in ["kage", "hokage"] and (it.is_empty() or (x["pos"] as Vector3).distance_to(A.orta) < (it["pos"] as Vector3).distance_to(A.orta)):
				it = x
		print("AG kapi ", it.get("label", "-"), " oda ", it.get("room", "-"), " vid ", it.get("vid", "-"), " makama uzak ", snappedf((it["pos"] as Vector3).distance_to(A.orta), 0.1) if not it.is_empty() else -1.0)
		var y: Vector3 = Missions.open_ground(A.orta + Vector3(16, 0, 16), 10.0)
		pl.set("lay_low", true)
		pl.respawn(y + Vector3.UP * 0.4)
		await _w(4.0)
		var g0: Vector3 = Missions.st["guards"][0].global_position
		await _kam(y + Vector3(0, 6, 0), g0 + Vector3.UP * 1.0, "sizma_%s_dis" % f)
		print("AG disarida tespit ", snappedf(float(Missions.st["detect"]), 0.01), " alarm ", Missions.st["alarm"])
		await Interiors.inst.enter(it)
		await _w(1.5)
		print("AG icerde ", Interiors.inst.inside, " evre ", A.evre, " kisi ", Interiors.inst.npcs.size(), " belge ", A.belge.get("pos", null), " isler ", Interiors.inst.items.map(func(x): return x.get("label", x.get("kind"))))
		Interiors.inst._teleport(Interiors.inst.office_stand + Vector3(-0.9, 0.05, -0.2), 0.0)
		await _w(0.5)
		await _foto("sizma_%s_oda" % f)
		A.f(A.belge)
		await _w(0.4)
		var o: Array = Hud.last_options
		if o.size() > 1:   # belgeyi al: hızlı
			var cb2: Callable = o[1]["cb"]
			Hud.close_dialog()
			cb2.call()
		await _w(1.0)
		print("AG alindi evre ", A.evre, " yazi ", Missions.active().get("desc", ""))
		await Interiors.inst.exit()
		await _w(1.0)
		var s0 = Missions.active().get("step")
		pl.respawn(Game.from_map(Vector2(m["steps"][0]["at"][0], m["steps"][0]["at"][1])) + Vector3.UP * 0.8)
		await _w(3.0)
		print("AG cikis adim ", s0, " -> ", Missions.active().get("step"), " tur ", A.tur, " alarm ", Missions.active().get("flags", {}))
		pl.set("lay_low", false)
		Missions.abandon()
		Hud.close_dialog()
	print("AG bitti")
	get_tree().quit()
