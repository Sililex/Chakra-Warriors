extends Node
## Element tekniği çekimi (Suiton / Raiton / Fūton): tekniği oyunun kendi dünyasında gerçek atışla (begin_cast) yollar, belirli anlarda
## görüntü alır ve atış süresince kare sürelerini ölçer (ilk atış takılması).
## IDS=suiton_suiryuudan,...  ELM=suiton  KAM=oyuncu,yan  ANLAR=0.4,0.9,1.5  UZ=16  SN=3.0  CIK=../_tmp/suiton/oyun  SAAT=0.42
var main: Node
var pl: Node3D
var d: Node3D


func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout


func _e(k: String, v: String) -> String:
	return OS.get_environment(k) if OS.get_environment(k) != "" else v


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": _e("ELM", "suiton"), "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.15, 0.2, 0.35), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	var SW = load("res://scripts/combat/shader_warm.gd")
	SW.start(main)   # menüdeki ön derleme: oyuncu oyuna girmeden biter
	while SW.busy():
		await get_tree().process_frame
	await main._start_new_game()
	await _w(2.0)
	Hud.close_dialog()
	pl = main.player
	if Interiors.inst and Interiors.inst.inside != "":
		await Interiors.inst.exit()
	WorldDay.auto = false
	Game.world.env.time_of_day = float(_e("SAAT", "0.42"))
	var at: Vector3 = Missions.open_ground(pl.global_position + Vector3(0, 0, float(_e("OFFZ", "700"))), 80.0)
	at.y = Game.ground_height(at.x, at.z) + 0.3
	pl.respawn(at)
	await _w(4.0)
	Hud.close_dialog()
	Hud.show_game_hud(false)
	var cik := _e("CIK", "../_tmp/suiton/oyun")
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://").path_join(cik))
	Game.profile["mastery"] = {}
	for k in Mastery.KEYS:
		Game.profile["mastery"][k] = 60.0
	Mastery.refresh_level(Game.profile)
	pl.max_chakra = 9999.0
	var gc := get_viewport().get_camera_3d()   # oyunun kamerası: "oyuncu" çekiminde geri döner
	var cam := Camera3D.new()
	cam.fov = 55.0
	main.add_child(cam)
	var fw := Vector3(0, 0, -1)
	var anlar: Array = Array(_e("ANLAR", "0.4,0.9,1.5").split(",")).map(func(x): return float(x))
	if OS.get_environment("PROBE") != "":   # ilk kullanım maliyetini parçala: yükleme / kare ayıklama / ilk çizim
		var KA = load("res://scripts/combat/fx/katon_alev.gd")
		for id in _e("IDS", "suiton_suiryuudan").split(","):
			KA.hazirla(id)
			await _w(2.5)
			var t0 := Time.get_ticks_usec()
			var parts: Array = KA.veri(id).keys().filter(func(k): return k != "kor")
			for ad in parts:
				KA.kareler(id, ad)
			print("KC probe %s kareler %.0f ms" % [id, (Time.get_ticks_usec() - t0) / 1000.0])
			var t1a := Time.get_ticks_usec()
			for ad in parts:
				KA.boya(id, ad)
			var t1 := Time.get_ticks_usec()
			print("KC probe %s boya %.0f ms" % [id, (t1 - t1a) / 1000.0])
			var ns: Array = []
			for ad in parts:
				var dz = KA.kur(id, ad)
				KA.koy(self, dz, pl.global_position + Vector3(0, 1.5, -8), Vector3.FORWARD)
				ns.append(dz)
			var t2 := Time.get_ticks_usec()
			await get_tree().process_frame
			var t3 := Time.get_ticks_usec()
			await get_tree().process_frame
			var t4 := Time.get_ticks_usec()
			print("KC probe %s kareler %.0f ms kur %.0f ms ilk kare %.0f ms ikinci %.0f ms" % [id, (t1 - t0) / 1000.0, (t2 - t1) / 1000.0, (t3 - t2) / 1000.0, (t4 - t3) / 1000.0])
			for n in ns:
				n.queue_free()
			await _w(0.5)
		get_tree().quit()
		return
	if _e("ADIM", "") != "":   # arka plan yüklemesinin her adımı ayrı: istek → bitiş → alma süresi + sonraki 6 karenin en uzunu
		var KA = load("res://scripts/combat/fx/katon_alev.gd")
		for id in _e("IDS", "suiton_suiryuudan").split(","):
			var yl: Array = [KA.yol(id)]
			for e in ["_iz_kor.png", "_iz.png"]:
				if ResourceLoader.exists(KA.dizin(id) + id + e):
					yl.append(KA.dizin(id) + id + e)
			for y in yl:
				for q in 30:
					await get_tree().process_frame
				var r0 := Time.get_ticks_usec()
				ResourceLoader.load_threaded_request(y)
				var en0 := 0.0
				var s := Time.get_ticks_usec()
				while ResourceLoader.load_threaded_get_status(y) == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
					await get_tree().process_frame
					var n := Time.get_ticks_usec()
					en0 = maxf(en0, (n - s) / 1000.0)
					s = n
				var g0 := Time.get_ticks_usec()
				var r = ResourceLoader.load_threaded_get(y)
				var g1 := Time.get_ticks_usec()
				var en := 0.0
				s = g1
				for q in 6:
					await get_tree().process_frame
					var n := Time.get_ticks_usec()
					en = maxf(en, (n - s) / 1000.0)
					s = n
				print("KC adim %s yukleme %.0f ms (en uzun kare %.0f) alma %.1f ms sonraki en uzun %.0f ms" % [y.get_file(), (g0 - r0) / 1000.0, en0, (g1 - g0) / 1000.0, en])
				if y.ends_with(".glb"):
					KA._ps[id] = r
			for ad in KA.veri(id):
				if ad == "kor":
					continue
				for q in 20:
					await get_tree().process_frame
				var ka := ResourceLoader.has_cached(KA._golge(id, ad))
				var c0 := Time.get_ticks_usec()
				var sh: Shader = load(KA._golge(id, ad))
				var c1 := Time.get_ticks_usec()
				var mm := ShaderMaterial.new()
				mm.shader = sh
				var c2 := Time.get_ticks_usec()
				mm.set_shader_parameter("dil_boy", 0.1)
				var c3 := Time.get_ticks_usec()
				print("KC adim parca onbellekte=%s yukle %.1f malzeme %.1f deger %.1f ms" % [ka, (c1 - c0) / 1000.0, (c2 - c1) / 1000.0, (c3 - c2) / 1000.0])
				var b0 := Time.get_ticks_usec()
				KA.boya(id, ad)
				var b1 := Time.get_ticks_usec()
				var en := 0.0
				var s := b1
				for q in 6:
					await get_tree().process_frame
					var n := Time.get_ticks_usec()
					en = maxf(en, (n - s) / 1000.0)
					s = n
				print("KC adim boya %s/%s %.1f ms sonraki en uzun %.0f ms" % [id, ad, (b1 - b0) / 1000.0, en])
		get_tree().quit()
		return
	if _e("CUBUK", "") != "":   # çubuğa koy: oyuncunun çubuktaki teknikleri gibi arka planda önceden yüklensin
		Game.profile["slots"] = Array(_e("IDS", "").split(",")).slice(0, 9) if _e("BOSCUBUK", "") == "" else []
		if _e("ONBOYA", "") != "":   # yükleme ekranındaki adım (main._settle_world): çubuğun boyaları önceden
			var o0 := Time.get_ticks_usec()
			load("res://scripts/combat/fx/katon_alev.gd").cubuk_boya(Game.profile["slots"])
			print("KC yukleme ekrani boya %.0f ms" % ((Time.get_ticks_usec() - o0) / 1000.0))
			await get_tree().process_frame
		var yl: Array = []   # arka plan yüklemesi sırasında kare süreleri (çubuk zamanlayıcısı 4 sn)
		var ys := Time.get_ticks_usec()
		var y0 := ys
		var KAy = load("res://scripts/combat/fx/katon_alev.gd")
		var son_y := ""
		while Time.get_ticks_usec() - y0 < float(_e("YSN", "9")) * 1e6:
			await get_tree().process_frame
			var yn := Time.get_ticks_usec()
			if String(KAy._su_an) != son_y:
				son_y = String(KAy._su_an)
				print("KC yukleniyor '%s' t=%.2f" % [son_y, (yn - y0) / 1e6])
			yl.append((yn - ys) / 1000.0)
			if (yn - ys) / 1000.0 > 40.0:
				print("KC yukleme uzun kare %.0f ms t=%.2f" % [(yn - ys) / 1000.0, (yn - y0) / 1e6])
			ys = yn
		yl.sort()
		print("KC yukleme sirasi kare %d ort %.1f ms en uzun %.1f ms p99 %.1f" % [yl.size(), float(_e("YSN", "9")) * 1000.0 / yl.size(), yl[-1], yl[int(yl.size() * 0.99)]])
	if _e("VURPROBE", "") != "":   # ilk isabet donmasını parçala: her adım ayrı, arada 40 kare; çağrı süresi + sonraki 3 karenin en uzunu
		var vd = LazyFx.g("TrainingDummy").new()
		vd.max_hp = 1e9
		vd.hp = 1e9
		get_tree().current_scene.add_child(vd)
		var vp := at + fw * 6.0
		vd.global_position = Vector3(vp.x, Game.ground_height(vp.x, vp.z), vp.z)
		var adimlar := {
			"yazi": func(): Combat.damage_number(vd.global_position + Vector3.UP * 2.3, 12.0),
			"durus": func(): Combat.landed({"attacker": pl}, vd),
			"kukla": func(): vd.take_hit({"dmg": 3.0, "attacker": pl, "dir": fw, "kind": "light"}),
			"dunya": func(): WorldDamage.impact(vd.global_position, 1.5, {"dmg": 3.0, "element": _e("ELM", "suiton"), "kind": "light"}),
			"kure": func(): Combat.hit_sphere(pl, vd.global_position + Vector3.UP, 1.5, {"dmg": 3.0, "element": _e("ELM", "suiton"), "kind": "light", "hitstop": 0.03}),
			"iz": func(): load("res://scripts/combat/fx/katon_alev.gd").iz(self, "mizufusen_no_jutsu", vd.global_position + Vector3(3, 0, 0), Vector2.ONE * 5.0, 3.0),
			"iz2": func(): load("res://scripts/combat/fx/katon_alev.gd").iz(self, "ukojizai_no_jutsu", vd.global_position + Vector3(-3, 0, 0), Vector2.ONE * 5.0, 3.0),
			"kor": func(): load("res://scripts/combat/fx/katon_alev.gd").kor_at(self, "mizufusen_no_jutsu", vd.global_position + Vector3.UP, 24, 0.8, {"yon": Vector3.UP, "ac": 80.0}),
			"korkutu": func(): load("res://scripts/combat/fx/katon_alev.gd").kor_at(self, "ukojizai_no_jutsu", vd.global_position + Vector3.UP * 4.0, 24, 0.8, {"kutu": Vector3(3, 0.5, 3), "yon": Vector3.DOWN}),
			"ses": func(): Sfx.play("water", vd.global_position, 1.3),
		}
		for ad in _e("VURPROBE", "yazi,durus,kukla,dunya,kure").split(","):
			for q in 40:
				await get_tree().process_frame
			var a0 := Time.get_ticks_usec()
			adimlar[ad].call()
			var a1 := Time.get_ticks_usec()
			var en := 0.0
			var s := a1
			for q in 3:
				await get_tree().process_frame
				var n := Time.get_ticks_usec()
				en = maxf(en, (n - s) / 1000.0)
				s = n
			print("KC vur %s cagri %.1f ms sonraki kare en uzun %.1f ms" % [ad, (a1 - a0) / 1000.0, en])
		vd.queue_free()
	for id in _e("IDS", "suiton_suiryuudan").split(","):
		if not id in Game.profile["learned"]:
			Game.profile["learned"].append(id)
		for kam in _e("KAM", "oyuncu,yan").split(","):
			pl.respawn(at)
			pl.facing = 0.0
			pl.yaw = 0.0
			pl.chakra = pl.max_chakra
			d = LazyFx.g("TrainingDummy").new()
			d.max_hp = 1e9
			d.hp = 1e9
			get_tree().current_scene.add_child(d)
			var dp := at + fw * float(_e("UZ", "16"))
			d.global_position = Vector3(dp.x, Game.ground_height(dp.x, dp.z), dp.z)
			pl.combat.lock_target = d
			pl.combat.cooldowns.clear()
			await _w(0.8)
			Hud.close_dialog()
			if kam == "oyuncu":
				gc.make_current()
			else:
				cam.make_current()
			var hp0: float = d.hp
			var bos: Array = []
			var sb := Time.get_ticks_usec()
			for q in 90:   # atış öncesi boşta kare süreleri (taban)
				await get_tree().process_frame
				var nb := Time.get_ticks_usec()
				bos.append((nb - sb) / 1000.0)
				sb = nb
			bos.sort()
			print("KC bosta %s ort %.1f ms en uzun %.1f ms" % [id, bos.reduce(func(a, b): return a + b, 0.0) / bos.size(), bos[-1]])
			if _e("BUFF", "") != "":   # şartlı teknik (ör. Sennin Modu: BUFF=sage)
				Buffs.add(_e("BUFF", ""), 30.0, {})
			var r = pl.combat.begin_cast(id)
			var l: Array = []
			var t := 0.0
			var son := Time.get_ticks_usec()
			var ai := 0
			var fot := false
			while t < float(_e("SN", "3.0")):
				var p0: Vector3 = pl.global_position
				var dm := (d.global_position - p0).length()
				match kam:
					"yan":
						cam.global_position = p0 + fw * dm * 0.5 + Vector3(dm * 1.05, 4.0, 2.0)
						cam.look_at(p0 + fw * dm * 0.5 + Vector3.UP * 3.0)
					"on":
						cam.global_position = d.global_position + Vector3(5.0, 3.0, -9.0)
						cam.look_at(p0 + fw * dm * 0.5 + Vector3.UP * 2.5)
				await get_tree().process_frame
				var n := Time.get_ticks_usec()
				if fot:   # görüntü kaydının kendi süresi ölçüme girmesin
					fot = false
					son = n
					t += get_process_delta_time()
					continue
				l.append((n - son) / 1000.0)
				if (n - son) / 1000.0 > 120.0:
					print("KC uzun kare %.0f ms t=%.2f" % [(n - son) / 1000.0, t])
				son = n
				t += get_process_delta_time()
				if ai < anlar.size() and t >= float(anlar[ai]):
					var im := get_viewport().get_texture().get_image()
					im.resize(1280, int(1280.0 * im.get_height() / im.get_width()), Image.INTERPOLATE_BILINEAR)
					im.save_png(ProjectSettings.globalize_path("res://").path_join(cik).path_join("%s_%s_%d.png" % [id, kam, ai]))
					ai += 1
					fot = true
			var en := 0.0
			for x in l:
				en = maxf(en, x)
			var sl := l.duplicate()
			sl.sort()
			print("KC %s kam %s atis=%s hasar=%.0f kare %d ort %.1f ms en uzun %.1f ms p99 %.1f" % [id, kam, str(r), hp0 - d.hp, l.size(), t * 1000.0 / maxf(1, l.size()), en, sl[int(sl.size() * 0.99)]])
			d.queue_free()
			await _w(1.0)
	print("KC bitti")
	get_tree().quit()
