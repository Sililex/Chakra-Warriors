extends Node
## Kan sistemi çekimi (test bahçesi): darbe, kesik, duvar, göl
var main: Node
const D := "../_tmp/kan/"
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _cek(ad: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(D + ad + ".png")
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.15, 0.2, 0.35), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	await main._start_new_game()
	get_tree().create_timer(95.0).timeout.connect(func(): get_tree().quit())
	await _w(2.0)
	Hud.close_dialog()
	var pl = main.player
	if Interiors.inst.inside != "":
		await Interiors.inst.exit()
	WorldDay.auto = false
	Game.world.env.time_of_day = 0.42
	var at: Vector3 = Game.TEST_BAHCE
	at.y = Game.ground_height(at.x, at.z) + 0.1
	pl.respawn(at)
	await _w(2.0)
	Hud.close_dialog()
	Hud.visible = false
	pl.set_physics_process(false)
	pl.global_position = at
	pl.rotation.y = 0.0
	Game.profile["age"] = 24
	pl.rebuild_model()
	var cam := Camera3D.new()
	cam.fov = 42.0
	main.add_child(cam)
	cam.make_current()
	pl.set_physics_process(true)
	await _w(3.0)
	var Z = LazyFx.g("KageZincir")
	var WR = LazyFx.g("WorldRelations")
	var home := Progress.home()
	Kage._raid_t = 99999.0
	print("KAN dunya hazir ", WorldPeople.data().get("init", false), " ev ", home, " yas ", Kage.GREAT.map(func(v): return "%s %.0f" % [v, Z.kage_yasi(v)]))
	# 1) sebep yokken hicbir sey olmaz
	WR.D()["war"].clear()
	Z.D()["iz"] = []
	for v in Kage.GREAT:
		for x in Kage.GREAT:
			if v != x: WR.D()["pairs"][WR.key(v, x)] = -50
	var ad0 := Kage.GREAT.map(func(v): return Kage.kage_name(v))
	var bos := 0
	for i in 200:
		if Z.baskin_turu(home) != "": bos += 1
	print("KAN hesapsiz 200 bakista baskin ", bos)
	# 2) iz -> yiginak -> baskin
	Z.iz("catisma", home, "kumo")
	print("KAN iz sonrasi 1. bakis '", Z.baskin_turu(home), "' yigin ", Z.D()["yigin"], " 2. bakis '", Z.baskin_turu(home), "' yeni hesap ", Z.hesap(home, "kumo"))
	# 3) araya girme: antlasma yiginagi cozer
	Z.D()["son_baskin"] = -99999.0
	Z.iz("catisma", home, "iwa")
	Z.baskin_turu(home)
	WR.set_treaty(home, "iwa", "saldirmazlik")
	print("KAN antlasma sonrasi '", Z.baskin_turu(home), "' yigin ", Z.D()["yigin"])
	# 4) zirve hesabi
	print("KAN zirve ", LazyFx.g("KageSummit").agenda("konoha").map(func(m): return LazyFx.g("KageSummit").title(m)))
	for kabul in [false, true]:
		Z.iz("casus", "suna", "kiri")
		var it := {"t": "hesap", "a": "kiri", "b": "suna", "by": "kiri", "ne": "casus"}
		print("KAN hesap ", kabul, ": ", LazyFx.g("KageSummit")._apply("konoha", it, {"kiri": true, "suna": kabul, "konoha": true}), " | acik kaldi ", not Z.hesap("kiri", "suna").is_empty(), " iliski ", WR.rel("kiri", "suna"))
	# 5) emeklilik
	Z.D()["surec"] = {}
	Z.D()["kyas"]["suna"] = {"ad": Kage.kage_name("suna"), "yas": 70.0, "t": Aging.clock()}
	Z.tur()
	var e0 := Kage.kage_name("suna")
	print("KAN emekli surec ", Z.D()["surec"].get("suna", {}).get("ne", "-"), " ad degismedi ", e0 == Kage.kage_name("suna"))
	if Z.D()["surec"].has("suna"): Z.D()["surec"]["suna"]["t"] = 0.0
	Z.tur()
	print("KAN ", e0, " -> ", Kage.kage_name("suna"), " yas ", Z.kage_yasi("suna"))
	# 6) suikast, oyuncusuz
	var kim: Array = WR._people("kumo", 2)
	kim.sort_custom(func(p, q): return float(p["level"]) > float(q["level"]))
	print("KAN kumo jonin ", kim.size())
	if not kim.is_empty():
		for guc in [90, 400]:
			var kk: Array = WR._people("kumo", 2)
			if kk.is_empty(): break
			kk[0]["level"] = guc
			Z.D()["surec"] = {}
			Z._basla("kiri", "suikast", 0.0, {"x": "kumo", "kim": String(kk[0]["id"])})
			var k0 := Kage.kage_name("kiri")
			Z._ilerle("kiri", Z.D()["surec"]["kiri"], false)
			print("KAN suikast guc ", guc, " suikastci sag ", WorldPeople.alive(kk[0]), " kage degisti ", k0 != Kage.kage_name("kiri"), " savas ", WR.at_war("kiri", "kumo"), " hesap ", Z.hesap("kiri", "kumo").get("ne", "-"))
	# 7) makam olaylari 60 gun
	Game.profile["rank"] = 6
	WR.D()["war"].clear()
	Z.D()["iz"] = []
	for v in Kage.GREAT:
		if v != home: WR.D()["pairs"][WR.key(v, home)] = 15
	var k: Dictionary = Kage.st()
	k["events"] = []
	var gunluk := []
	for g in 60:
		k["day"] = int(k["day"]) + 1
		Z._gecen = 100.0
		Z._yag = 60.0 if g in [20, 21] else 0.0
		Z.gun(k)
		if (k["events"] as Array).size() < 3 and int(k["day"]) - int(k.get("ev_day", -99)) >= 3 and Kage._gen_event():
			k["ev_day"] = int(k["day"])
			var ev: Dictionary = k["events"][-1]
			gunluk.append("%d:%s%s" % [g, ev["type"], "/" + String(ev.get("k", "")) if ev.has("k") else ""])
			if String(ev["type"]) == "baskin": Kage._savunma_sonucu({"sav": "baskin"}, true)
			if gunluk.size() <= 3: print("KAN metin ", ev["text"])
			k["events"] = []
	print("KAN 60 gun ", gunluk)
	await _w(1.0)
	get_tree().quit()
