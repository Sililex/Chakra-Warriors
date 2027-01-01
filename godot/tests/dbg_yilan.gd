extends Node
## 2026-12-27: yılan ini: oda, kapılar, usta
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _ok(ad: String, iyi: bool, ek := "") -> void:
	print("INI %s %s %s" % ["GECTI" if iyi else "KALDI", ad, ek])
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.2, 0.15, 0.1), "eye": Color(0.2, 0.15, 0.1), "skin": Color(0.96, 0.8, 0.66), "top": Color(0.2, 0.32, 0.22), "bottom": Color(0.15, 0.15, 0.17), "pants": Color(0.15, 0.15, 0.17), "age": "adult"}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	await _w(2.0)
	Hud.close_dialog()
	if Interiors.inst.inside != "": await Interiors.inst.exit()
	await _w(3.0)
	Hud.close_dialog()
	var pl = Game.player
	if OS.get_environment("BOLUM") == "yeni":   # yalnız laboratuvar, döşeme, dağdaki giriş
		var s0: Dictionary = LegendPaths.st_of("yilan")
		s0["s"] = LegendPaths.JOINED
		s0["sahip"] = true
		s0["guven"] = 100
		var pp: Vector3 = pl.global_position
		await Interiors.inst.enter({"pos": pp, "out": pp, "room": "snake_lab", "kind": "enter", "path": "yilan"})
		await _w(0.8)
		await _lab(pl, Interiors.inst, pp)
		await _dis(pl)
		print("INI BITTI")
		Game.delete_slot(96)
		Game.profile = {}
		get_tree().quit()
		return
	# keşif: gözcü yakın çatıda belirir, konuşunca bölge işaretlenir
	var N = LegendPaths.node()
	LegendPaths.st_of("yilan")["s"] = LegendPaths.UNKNOWN
	Game.profile["active_mission"] = {}
	for k in 12:
		N._gozcu_tick(100)
		if is_instance_valid(N._gozcu): break
		await _w(0.2)
	var gz: Node3D = N._gozcu
	_ok("gozcu_catida", is_instance_valid(gz), "" if gz == null else "yukseklik %.1f uzaklik %.0f" % [gz.global_position.y - Game.terrain_height(gz.global_position.x, gz.global_position.z), gz.global_position.distance_to(pl.global_position)])
	if is_instance_valid(gz):
		_ok("gozcuyle_konusulur", Interact.items.has(N._gozcu_it))
		var c0 := Camera3D.new()
		add_child(c0)
		var yn: Vector3 = ((pl.global_position - gz.global_position) * Vector3(1, 0, 1)).normalized()
		c0.global_position = gz.global_position + yn * 5.0 + Vector3.UP * 1.6
		c0.look_at(gz.global_position + Vector3.UP)
		c0.make_current()
		await _w(0.6)
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg("res://../_tmp/yilan_ini/oyun/gozcu.jpg", 0.92)
		c0.queue_free()
		N._gozcu_sil()
		_ok("gozcu_gider", N._gozcu == null and not Interact.items.any(func(x): return x.get("gozcu", false)))
	# güven: iş al, bitir, başarısız ol, eski kayıt
	var LP = LegendPaths
	var st: Dictionary = LP.st_of("yilan")
	st["s"] = LP.JOINED
	var sira: Array = LP.PATHS["yilan"]["order"]
	_ok("guven_sifir", LP.guven("yilan") == 0 and LP.guven_gerek("yilan", sira[0]) == 0 and LP.guven_gerek("yilan", sira[-1]) == 100)
	for tur in LP.GUVEN_IS:
		var once: int = LP.guven("yilan")
		var q: Dictionary = LP._quest("yilan", tur, "")
		q["guven"] = LP.GUVEN_IS[tur]
		LP.node().quest_done(q, true)
		_ok("guven_%s" % tur, (q.get("steps", []) as Array).size() == 2 and LP.guven("yilan") == once + int(LP.GUVEN_IS[tur]), "%s -> %d" % [q.get("title", "?"), LP.guven("yilan")])
	LP.node().quest_done({"path": "yilan", "guven": 6}, false)
	_ok("basarisiz_is_3_duser", LP.guven("yilan") == 21, str(LP.guven("yilan")))
	LP._is_ver("yilan")
	await _w(0.5)
	var ak: Dictionary = Missions.active()
	_ok("is_gorev_olarak_gelir", int(ak.get("guven", 0)) == 6, "%s" % ak.get("title", "yok"))
	Hud.close_dialog()
	st.erase("guven")
	var ogr: Array = Game.profile["learned"]
	ogr.append(sira[4])
	_ok("eski_kayit_yolunu_korur", LP.guven("yilan") == LP.guven_gerek("yilan", sira[4]), str(LP.guven("yilan")))
	ogr.erase(sira[4])
	var I = Interiors.inst
	var Y = LazyFx.g("YilanIni")
	var p0: Vector3 = pl.global_position
	var t0 := Time.get_ticks_msec()
	await I.enter({"pos": p0, "out": p0, "room": "snake_lab", "kind": "enter", "path": "yilan"})
	print("INI acilis %d ms" % (Time.get_ticks_msec() - t0))
	await _w(1.0)
	_ok("oda_acildi", I.inside == "snake_lab")
	_ok("zeminde", pl.is_on_floor(), "y %.2f" % (pl.global_position.y - I.origin.y))
	var usta := ""
	for n in I.npcs:
		usta += String(n.display_override).replace("\n", " / ") + " "
	_ok("usta_yerinde", usta.contains("Kuchinawa Sesshin"), usta)
	var turler := []
	for a in I.items:
		turler.append(a["kind"])
	_ok("cikis_ve_konusma", "exit" in turler and "path_mentor" in turler, str(turler))
	# bütün geçitlerde kapsül: iki oda arası engelsiz mi, zemin var mı
	var sp = pl.get_world_3d().direct_space_state
	for y in Y.YOL:
		var a: Array = Y.ODA[y[0]]
		var b: Array = Y.ODA[y[1]]
		var A := Vector2(a[0], a[1])
		var d := Vector2(b[0], b[1]) - A
		var boy := d.length()
		d /= boy
		var engel := 0
		var bosluk := 0
		var t := float(a[2]) * 0.6
		while t < boy - float(b[2]) * 0.6:
			var q := A + d * t + Vector2(-d.y, d.x) * 1.1 * sin(t / boy * TAU)
			var w: Vector3 = I.L(q.x, 0.0, q.y - Y.KAY)
			var c := CapsuleShape3D.new()
			c.radius = 0.4
			c.height = 1.7
			var pq := PhysicsShapeQueryParameters3D.new()
			pq.shape = c
			pq.transform = Transform3D(Basis(), w + Vector3.UP * 1.15)
			pq.exclude = [pl.get_rid()]
			if not sp.intersect_shape(pq, 1).is_empty(): engel += 1
			if sp.intersect_ray(PhysicsRayQueryParameters3D.create(w + Vector3.UP, w + Vector3.DOWN * 0.6)).is_empty(): bosluk += 1
			t += 0.4
		_ok("gecit_%s_%s" % [y[0], y[1]], engel == 0 and bosluk == 0, "engel %d bosluk %d" % [engel, bosluk])
	var sk := false
	for n in I.npcs:
		if n.model and n.model.has_meta("yi_sakal"): sk = true
	_ok("ustanin_sakali", sk)
	var ys: Node = null
	for n in I.room.get_children():
		if n.get_script() and String(n.get_script().resource_path).ends_with("ini_yilanlari.gd"): ys = n
	_ok("yilanlar_var", ys != null and ys._y.size() == 7)
	if ys:
		pl.global_position = ys.global_position + Vector3(0.3, 0.1, 0.3)
		var c0h: float = pl.hp
		for k in 32:
			await _w(0.25)
			if pl.hp < c0h: break
		_ok("yilan_isirir", pl.hp < c0h and pl.has_status("poison"), "can %.0f -> %.0f" % [c0h, pl.hp])
		pl.global_position = I.L(0, 0.1, 4.0)
		pl.statuses.erase("poison")
	Hud.visible = false
	var cam := Camera3D.new()
	add_child(cam)
	cam.fov = 70.0
	for k in [["kuyu", Vector3(1.5, 1.8, 5.2), Vector3(-2, 5.0, 14)], ["kavsak", Vector3(0, 2.2, 21.8), Vector3(0, 2.4, 32)], ["tabak", Vector3(15.6, 2.3, 30.5), Vector3(25, 1.7, 35)],
			["sarnic", Vector3(0.6, 1.5, 44.2), Vector3(0, 0.1, 48.2)], ["dogru_mum", Vector3(1.6, 2.0, 27.2), Vector3(6.4, 1.8, 29.2)], ["yanlis_mum", Vector3(-1.6, 2.0, 27.0), Vector3(-6.4, 1.8, 28.2)],
			["atolye", Vector3(3.0, 2.8, 62.4), Vector3(3, 2.8, 76)], ["usta", Vector3(3.35, 1.95, 73.6), Vector3(3.0, 1.75, 75.0)]]:
		cam.global_position = I.L(k[1].x, k[1].y, k[1].z - Y.KAY)
		cam.look_at(I.L(k[2].x, k[2].y, k[2].z - Y.KAY))
		cam.make_current()
		await _w(0.5)
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg("res://../_tmp/yilan_ini/oyun/%s.jpg" % k[0], 0.92)
	var n0 := Engine.get_frames_drawn()
	await _w(3.0)
	print("INI fps %.0f" % ((Engine.get_frames_drawn() - n0) / 3.0))
	cam.queue_free()
	Hud.visible = true
	await I.exit()
	_ok("cikis_calisir", I.inside == "")
	# son dikiş: usta doğar, deri değiştirir, yenilince in oyuncunun olur
	Game.profile["active_mission"] = {}
	st["guven"] = 100
	pl.max_hp = 99999.0
	pl.hp = 99999.0
	LP.lairs["yilan"] = [Game.to_map(pl.global_position).x, Game.to_map(pl.global_position).y]
	LP._son_dikis()
	var ust: Node = null
	for k in 40:
		await _w(0.25)
		for e in Missions.step_nodes:
			if is_instance_valid(e) and e is Enemy and e.has_meta("soyun"): ust = e
		if ust: break
	_ok("son_dikis_usta_dogar", ust != null, "" if ust == null else "%s Guc %d can %d teknik %s" % [ust.arch.get("name", "?"), int(ust.level), int(ust.max_hp), str(ust.arch.get("jutsu", []))])
	if ust:
		_ok("kendi_gorunusu", (ust.look as Dictionary).get("hair_style", "") == "kel" and ust.display_name == "Kuchinawa Sesshin" and String(ust.arch.get("clan", "none")) in ["", "none"], "%s / %s / %s" % [ust.display_name, ust.look.get("hair_style", "?"), ust.arch.get("clan", "-")])
		var yab := (ust.arch["jutsu"] as Array).filter(func(x): return not x in sira)
		_ok("yalniz_yolun_teknikleri", yab.is_empty() and (ust.arch["jutsu"] as Array).size() >= 3, str(ust.arch["jutsu"]))
		ust.hp = ust.max_hp * 0.3
		await _w(0.25)
		_ok("deri_degistirir", ust.hp > ust.max_hp * 0.5 and int(ust.get_meta("soyun")) == 1, "can %%%d" % int(100.0 * ust.hp / ust.max_hp))
		var yon: Vector3 = (pl.global_position - ust.global_position) * Vector3(1, 0, 1)
		yon = yon.normalized() if yon.length() > 0.1 else Vector3.BACK
		var c2 := Camera3D.new()
		add_child(c2)
		c2.fov = 55.0
		c2.global_position = ust.global_position + yon * 4.0 + Vector3.UP * 1.9
		c2.look_at(ust.global_position + Vector3.UP * 1.1)
		c2.make_current()
		Hud.close_dialog()
		Hud.visible = false
		await RenderingServer.frame_post_draw
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg("res://../_tmp/yilan_ini/oyun/soyunma.jpg", 0.92)
		Hud.visible = true
		c2.queue_free()
		ust.set_meta("soyun", 0)
		ust.die({"attacker": pl, "kind": "light"})
		for k in 24:
			await _w(0.25)
			if LP.sahip(): break
		_ok("in_senin_olur", LP.sahip())
		Hud.close_dialog()
		await I.enter({"pos": p0, "out": p0, "room": "snake_lab", "kind": "enter", "path": "yilan"})
		var t2 := []
		for a2 in I.items: t2.append(a2["kind"])
		_ok("sahipken_yatak_ve_notlar", "bed" in t2 and "path_mentor" in t2 and I.npcs.is_empty(), str(t2))
		await I.exit()
	st["sahip"] = false
	LP.yuzunu_al({"hair_style": "diken", "gender": "f"}, "Eski")
	_ok("ironman_yuzu_gecer", LP.usta()["look"]["hair_style"] == "diken" and not LP.son_dikiste())
	print("INI BITTI")
	Game.delete_slot(96)
	Game.profile = {}
	get_tree().quit()


func _foto(ad: String, k: Vector3, b: Vector3, f := 60.0) -> void:
	var c := Camera3D.new()
	add_child(c)
	c.fov = f
	c.global_position = k
	c.look_at(b)
	c.make_current()
	Hud.visible = false
	await _w(0.35)
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg("res://../_tmp/yilan_ini/oyun/%s.jpg" % ad, 0.92)
	Hud.visible = true
	c.queue_free()


## laboratuvar + döşeme (in sahibi içerideyken çağrılır, dışarıda biter)
func _lab(pl, I, p0: Vector3) -> void:
	var Lb = LazyFx.g("IniLab")
	var EE = LazyFx.g("EvEsya")
	_ok("masa_etkilesimi", I.items.any(func(x): return x.get("lab", false)))
	# döşeme: defter açılır, eşya konur, engel çalışır, yeniden girince yerinde
	EE.ac()
	await _w(0.6)
	var ed = EE._inst
	_ok("ini_dose_acilir", is_instance_valid(ed) and ed.sinir.size.x > 10.0)
	if is_instance_valid(ed):
		Game.profile["ryo"] = 9000
		ed._al()
		var bos := 0
		var red := {}
		var yer := Vector2.INF
		for ix in 15:
			for iz in 15:
				ed.tas_e["x"] = 3.0 - 7.0 + ix
				ed.tas_e["d"] = 66.0 - 7.0 + iz
				ed.tas_e["y"] = ed._zemin(ed.tas_e["x"], ed.tas_e["d"])
				ed._yerles()
				var g: String = ed._engel()
				if g == "":
					bos += 1
					if yer == Vector2.INF or absf(ed.tas_e["x"] - 6.0) + absf(ed.tas_e["d"] - 63.0) < absf(yer.x - 6.0) + absf(yer.y - 63.0): yer = Vector2(ed.tas_e["x"], ed.tas_e["d"])
				else: red[g] = int(red.get(g, 0)) + 1
		_ok("dosenecek_yer_var", bos > 30, "%d uygun, red %s" % [bos, str(red)])
		await _w(0.2)
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg("res://../_tmp/yilan_ini/oyun/dose.jpg", 0.92)
		var kop: Dictionary = {"id": ed.tas_e["id"], "x": yer.x, "d": yer.y, "y": 0.0, "r": 0.0}
		ed._vazgec()
		ed._kapat()
		await _w(0.3)
		Game.profile["in_esya"] = [kop]
		_ok("ev_esyasi_ayri", not (Game.profile.get("ev_esya", []) as Array).has(kop))
	# ceset: gerçek düşman ölür, bedeni gönderilir
	await I.exit()
	await _w(0.5)
	var jid := ""
	for id in Data.items:
		if String(Data.items[id].get("kind", "")) == "scroll" and Progress.element_block(String(Data.items[id]["jutsu"])) == "" and not Data.items[id]["jutsu"] in Game.profile["learned"]:
			jid = String(Data.items[id]["jutsu"])
			break
	for tur in 2:
		var a: Dictionary = Enemy.archetype("bandit", tur)
		LazyFx.g("Stats").npc_ninja(a, 30, 1.0)
		a["jutsu"] = [jid]
		a["respawn"] = false
		var e := Enemy.new()
		e.setup(a)
		get_tree().current_scene.add_child(e)
		e.global_position = pl.global_position + Vector3(1.5, 0.2, 0.5)
		await _w(0.6)
		e.die({"attacker": pl, "kind": "light"})
		await _w(0.3)
		Hud.close_dialog()
		var h = Lb.hedef()
		if tur == 0: _ok("ceset_gonderilebilir", h == e, "teknik %s" % jid)
		if h: Lb.gonder(h)
		await _w(1.0)
	_ok("bedenler_kayitta", (Lb.kayit()["beden"] as Array).size() == 2)
	var kap := {}
	for x in Interact.items:
		if String(x.get("room", "")) == "snake_lab" and not x.get("interior", false): kap = x
	pl.global_position = kap["out"] + Vector3(0, 0.5, 0)
	await _w(4.0)
	await I.enter(kap)
	await _w(1.0)
	_ok("esya_yerinde", I.room.get_children().any(func(n): return n.has_meta("ev_esya")))
	_ok("bedenler_asili", Lb._askida.size() == 2)
	var M: Vector3 = I.L(23.0, 0.0, 31.2 - 4.0)
	pl.global_position = M + Vector3(0, 0.1, 1.3)
	Lb.ac()
	_ok("masa_penceresi", Hud.dialog_layer.get_child_count() > 0)
	Hud.close_dialog()
	pl.chakra = pl.max_chakra
	Lb.dene(Lb.kayit()["beden"][0], 1)
	await _w(2.2)
	await _foto("lab", M + Vector3(-2.2, 2.3, 2.2), M + Vector3(0.1, 0.9, 0))
	await _w(1.6)
	_ok("tutunca_parsomen", LazyFx.g("JutsuCalisma").parsomen(jid) != "" and pl.chakra < pl.max_chakra * 0.9, "chakra %%%d" % int(100 * pl.chakra / pl.max_chakra))
	await _foto("lab_oda", I.L(15.8, 2.3, 27.0), I.L(23.0, 1.3, 30.5), 72.0)
	Game.profile["inventory"].erase(LazyFx.g("JutsuCalisma").parsomen(jid))
	pl.chakra = pl.max_chakra
	Lb.dene(Lb.kayit()["beden"][0], 0)
	var dn: Node3D = null
	for k in 40:
		await _w(0.25)
		for n in get_tree().get_nodes_in_group("fighters"):
			if n.has_meta("ini_denek"): dn = n
		if dn: break
	_ok("tutmazsa_denek_kacar", dn != null and I.inside == "", "" if dn == null else "%s Guc %d uzaklik %.0f" % [dn.display_name, int(dn.level), dn.global_position.distance_to(pl.global_position)])
	if dn:
		var c0: float = pl.hp
		pl.max_hp = 99999.0
		pl.hp = 99999.0
		for k in 48:
			await _w(0.25)
			if pl.hp < 99990.0: break
		_ok("denek_saldirir", pl.hp < 99998.0, "can kaybi %.0f" % (99999.0 - pl.hp))
		var yn: Vector3 = ((pl.global_position - dn.global_position) * Vector3(1, 0, 1)).normalized()
		await _foto("denek", dn.global_position + yn * 3.2 + Vector3.UP * 1.6, dn.global_position + Vector3.UP, 50.0)
		print("INI denek durum %s hedef %s uzaklik %.1f oyuncu %s" % [dn.state, dn.get("target"), dn.global_position.distance_to(pl.global_position), pl.global_position.round()])
		dn.die({"attacker": pl, "kind": "light"})
		await _w(0.2)
		_ok("denek_yeniden_toplanmaz", not dn.is_in_group("ini_ceset"))


## dağdaki giriş: gerçek yerinde model, zemine oturuş, kuyuya çıkan merdiven
func _dis(pl) -> void:
	var kap := {}
	for x in Interact.items:
		if String(x.get("room", "")) == "snake_lab" and not x.get("interior", false): kap = x
	_ok("dis_kapi_var", not kap.is_empty())
	if kap.is_empty(): return
	var o: Vector3 = kap["out"]
	pl.global_position = o + Vector3(0, 0.5, 0)
	pl.velocity = Vector3.ZERO
	await _w(5.0)
	Hud.close_dialog()
	var K: Vector3 = kap["pos"]
	var eg := []
	for q in [Vector2(0, 1), Vector2(-9, 12), Vector2(9, 12), Vector2(0, 22), Vector2(-11, 2), Vector2(11, 3), Vector2(0, -14)]:
		eg.append(snappedf(Game.terrain_height(K.x + q.x, K.z + 6.4 - q.y) - (K.y - 3.5), 0.1))
	print("INI dis zemin farklari ", eg)
	_ok("merdivenin_dibinde", absf(pl.global_position.y - Game.terrain_height(pl.global_position.x, pl.global_position.z)) < 1.2)
	var t := 0.0
	print("INI yurume ui %s kilit %.1f durdu %s kip %s yerde %s" % [Game.ui_open, pl.input_locked, Game.paused, pl.process_mode, pl.grounded])
	Input.action_press("forward")
	while t < 6.0 and ((pl.global_position - K) * Vector3(1, 0, 1)).length() > 1.0:   # merdivenden yürüyerek kuyunun ağzına
		var yo: Vector3 = K - pl.global_position
		pl.yaw = rad_to_deg(atan2(-yo.x, -yo.z))
		await _w(0.05)
		t += 0.05
	Input.action_release("forward")
	_ok("merdivenden_cikilir", pl.global_position.y > K.y - 1.6, "yukseklik %.1f / 3.5, yatay kalan %.1f" % [pl.global_position.y - K.y + 3.5, ((pl.global_position - K) * Vector3(1, 0, 1)).length()])
	await _foto("merdiven", pl.global_position + Vector3(4, 2.5, 4), pl.global_position + Vector3.UP)
	pl.global_position = o + Vector3(0, 0.3, 6)
	await _foto("dis_on", o + Vector3(-3, 3.4, 16), K + Vector3(0, 1.0, -5))
	await _foto("dis_yan", K + Vector3(-19, 7, 9), K + Vector3(0, 0, -5))
	await _foto("dis_ic", K + Vector3(0.8, 4.0, 3.4), K + Vector3(0, -2.6, -6), 65.0)
