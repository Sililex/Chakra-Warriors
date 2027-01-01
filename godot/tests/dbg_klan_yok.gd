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
	var ks: Array = WorldPeople.all().values().filter(func(p): return String(p["village"]) == "kiri" and WorldPeople.alive(p) and int(p["rank"]) >= 1)
	var p: Dictionary = ks[0]
	var q: Dictionary = ks[1]
	p["clan"] = "kamizuru"
	q["clan"] = "hyuga"
	print("KAN kamizuru iwa ", WorldPeople.clan_alive("kamizuru", "iwa"), " kiri ", WorldPeople.clan_alive("kamizuru", "kiri"))
	var kam := 0
	var hyu := 0
	var n := 0
	for i in 60:
		var wp: Array = WorldDay.war_party("kiri", 9, true, "konoha")
		n += wp.size()
		kam += int(p in wp)
		hyu += int(q in wp)
	print("KAN 60 baskin kisi ", n, " kamizuru giden ", kam, " hyuga (hedefte klani var) giden ", hyu)
	WorldPeople._die(p, "test")
	print("KAN kiri'deki oldu: yok sayildi mi kiri ", WorldPeople.clan_extinct("kamizuru", "kiri"), " iwa ", WorldPeople.clan_extinct("kamizuru", "iwa"), " iwa'da yasayan ", WorldPeople.clan_alive("kamizuru", "iwa"))
	await _w(0.5)
	# dunya: 80 tur, her tur TURN sn
	var WR = LazyFx.g("WorldRelations")
	var say := {}
	print("KAN bas yasayan ", WorldPeople.all().values().filter(func(p): return WorldPeople.alive(p)).size())
	var son := ""
	for i in 80:
		_ileri(WR.TURN)
		var w0: Array = WR.D()["war"].keys()
		WR.turn()
		LazyFx.g("KageZincir").tur()
		var s := String(WR.D().get("son_ikili", ""))
		var ad := ""
		for k in WR.D().get("adim", {}):
			if absf(float(WR.D()["adim"][k]) - Aging.clock()) < 0.5: ad = String(k)
		var w1: Array = WR.D()["war"].keys()
		var ek := ""
		for k in w1:
			if not k in w0: ek += " SAVAS " + String(k)
		for k in w0:
			if not k in w1: ek += " BARIS " + String(k)
		if ad != "": say[ad.get_slice(":", 1)] = int(say.get(ad.get_slice(":", 1), 0)) + 1
		if ek != "": say[ek.strip_edges().get_slice(" ", 0)] = int(say.get(ek.strip_edges().get_slice(" ", 0), 0)) + 1
		son += "%d %s%s | " % [i, ad, ek]
	print("KAN tur ", son)
	print("KAN sayim ", say)
	print("KAN sonuc ", WR.D()["pairs"], " pact ", WR.D()["pact"], " savas ", WR.D()["war"].keys())
	print("KAN kageler ", Kage.GREAT.map(func(v): return "%s n%d yas%.0f" % [Kage.kage_name(v), int(Kage.reign(v).get("gen", 0)), LazyFx.g("KageZincir").kage_yasi(v)]), " yasayan ninja ", WorldPeople.all().values().filter(func(p): return WorldPeople.alive(p)).size())
	await _w(0.5)
	get_tree().quit()

func _ileri(sn: float) -> void:
	Game.profile["clock"] = Aging.clock() + sn
