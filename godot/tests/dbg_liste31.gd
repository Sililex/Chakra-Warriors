extends Node
## 2026-12-30 gece listesi: takım düzeni, Akatsuki lideri, dil paketi, dükkân, boss çubuğu
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func so(ad: String, ok: bool, ek := "") -> void:
	print("SO %s %s %s" % ["TAMAM" if ok else "SORUN", ad, ek])
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "skin": Color(0.95, 0.8, 0.7), "village": "konoha", "element": "katon", "hair_style": "s1"}
	main._start_new_game()
	var pl = main.player
	for _i in 60:
		if not main.get("loading"): break
		await _w(0.5)
	Hud.close_dialog()
	while Interiors.inst.busy: await _w(0.2)
	if Interiors.inst.inside != "": await Interiors.inst.exit()
	Game.profile["level"] = 60
	# --- dükkân
	var st: Array = LazyFx.g("Gear").shop_stock("w", "konoha")
	so("dukkan temel silah", st.slice(0, 4) == ["kunai", "tanto", "wakizashi", "katana"], str(st.slice(0, 6)))
	# --- dil paketi
	var LG = LazyFx.g("Lang")
	LG.apply("en")
	var yol: String = LG.sablon_yaz()
	var j = JSON.parse_string(FileAccess.get_file_as_string(yol))
	so("sablon", j is Dictionary and j.size() > 5000, "%s %d" % [yol, j.size() if j is Dictionary else -1])
	var pk := {"_name": "Deneme"}
	for q in j:
		if not String(q).begins_with("_"): pk[q] = "ZZ " + String(q)
	pk["Settings"] = "Réglages"
	for q in j:
		if "%s" in String(q):
			pk[q] = "bozuk"
			break
	var kl: String = yol.get_base_dir()
	var f := FileAccess.open(kl.path_join("zz.json"), FileAccess.WRITE)
	f.store_string(JSON.stringify(pk))
	f.close()
	var t0 := Time.get_ticks_msec()
	LG.apply("zz")
	so("paket secildi", "zz" in LG.kodlar() and LG.adi("zz") == "Deneme" and LG.is_en(), "%d ms hatali=%d" % [Time.get_ticks_msec() - t0, LG.hatali.size()])
	so("yazi", LG.t("Ayarlar") == "Réglages", LG.t("Ayarlar") + " | " + LG.t("Takım düzeni"))
	so("yer tutucu", LG.t("%s takımına katıldı!") .begins_with("ZZ"), LG.t("%s takımına katıldı!"))
	DirAccess.remove_absolute(kl.path_join("zz.json"))
	LG.apply("tr")
	so("turkceye doner", LG.t("Ayarlar") == "Ayarlar" and not LG.is_en())
	# --- takım
	var ids := []
	for k in 3:
		var id: String = Friends.add_person(["Aoi", "Ren", "Sora"][k], {"gender": "m", "hair_style": "s1"}, 2, "ninja", "konoha", pl.global_position + Vector3(3 + k, 0, 3))
		Friends.all()[id]["party"] = true
		ids.append(id)
	await _w(5.0)
	var ns: Array = get_tree().get_nodes_in_group("fighters").filter(func(n): return n != pl and n.has_meta("teammate"))
	so("takim sahnede", ns.size() >= 2, str(ns.size()))
	var ss = pl.get_world_3d().direct_space_state
	for q in 24:   # önü açık yön
		pl.facing = q * TAU / 24.0
		await get_tree().physics_frame
		var a0: Vector3 = pl.global_position + Vector3.UP
		var bos := true
		for yy in [-5.0, 0.0, 5.0]:
			var rq := PhysicsRayQueryParameters3D.create(a0, a0 + pl.face_dir() * 14.0 + pl.face_dir().cross(Vector3.UP) * yy)
			rq.exclude = [pl.get_rid()] + ns.map(func(n): return n.get_rid())
			if not ss.intersect_ray(rq).is_empty(): bos = false
		if bos:
			print("SO acik yon ", q)
			break
	var TD = LazyFx.g("TakimDuzen")
	for d in ["savunma", "hucum", "yakin", "taklit"]:
		TD.sec(d)
		await _w(4.0)
		var on: Vector3 = pl.face_dir()
		var yan: Vector3 = on.cross(Vector3.UP)
		var o := []
		for n in ns:
			var v: Vector3 = n.global_position - pl.global_position
			o.append("on=%.1f yan=%.1f" % [v.dot(on), v.dot(yan)])
		print("SO duzen %s %s" % [d, o])
	pl.lay_low = true
	await _w(1.5)
	so("sinme", ns.all(func(n): return n.has_meta("takim_gizli")), str(ns.map(func(n): return n.state)))
	pl.lay_low = false
	Buffs.add("henge", 25.0, {"stealth": 1.0})
	await _w(1.2)
	so("henge", ns.all(func(n): return n.get_node_or_null("Disguise") != null and not n.model.visible))
	Buffs.remove("henge")
	await _w(1.2)
	so("henge biter", ns.all(func(n): return n.get_node_or_null("Disguise") == null and n.model.visible))
	# --- düşman: savunmada uzaktakine gitmez, hücumda gider
	var e = Enemy.new()
	e.setup(WorldPeople.arch_of(WorldPeople.all().values().filter(func(q): return WorldPeople.alive(q) and int(q["level"]) < 60)[0]))
	main.add_child(e)
	e.global_position = pl.global_position + pl.face_dir() * 32.0 + Vector3.UP * 2
	e.team = "enemy"
	e.max_hp = 1e6
	e.hp = 1e6
	e.set_physics_process(false)
	TD.sec("savunma")
	await _w(3.0)
	so("savunma uzaga gitmez", ns.all(func(n): return n.target != e))
	TD.sec("hucum")
	await _w(4.0)
	so("hucum uzaga gider", ns.any(func(n): return n.target == e), str(ns.map(func(n): return n.state)))
	Hud.boss_bar(e)
	await _w(0.4)
	var acik: bool = Hud.boss_box.visible
	e.hp = 0
	e.die({"attacker": pl})
	await _w(1.5)
	so("boss cubugu", acik and not Hud.boss_box.visible)
	print("SO BITTI")
	get_tree().quit()
