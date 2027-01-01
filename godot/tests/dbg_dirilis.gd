extends Node
## Liste 81: dokuz canavar toplandı -> Kuchiyose: Gedō Mazō -> heykelin dibinde gerçek [F] -> On Kuyruk dirilir. TEST_ALANI=1
## TUR=heykel (oyuncu Akatsuki lideri, dokuzu heykelde) | emir (dokuzu Mangekyō ile emrinde) | eksik (sekiz tane: neden yazısı)
var main: Node

func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout

func _foto(ad: String) -> void:
	for i in 2: await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	im.resize(1600, 900)
	im.save_jpg("D:/Naruto 3D Game/_tmp/tokumu/dr_%s.jpg" % ad, 0.88)

func _f() -> void:
	for b in [true, false]:
		var e := InputEventAction.new()
		e.action = "interact"
		e.pressed = b
		Input.parse_input_event(e)
		await _w(0.1)

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "kısa", "rank": 3}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	await _w(1.5)
	Hud.close_dialog()
	var tur := OS.get_environment("TUR")
	var pl = main.player
	Game.profile["level"] = 300
	Game.profile["age_y"] = 25
	Game.profile["mastery"] = {"ninjutsu": 240.0, "taijutsu": 240.0, "kenjutsu": 240.0, "chakra": 240.0, "dayaniklilik": 240.0}
	LazyFx.g("Gear").grant(Game.profile, "goz_rinnegan", "sag_goz")
	LazyFx.g("Gear").grant(Game.profile, "goz_rinnegan", "sol_goz")
	for es in ["eye_r", "eye_l"]: Game.profile["look"][es] = {"kind": 6, "lvl": 3, "id": "goz_rinnegan", "origin": "uyanis"}
	if not "kuchiyose_gedo_mazo" in Game.profile["learned"]: Game.profile["learned"].append("kuchiyose_gedo_mazo")
	pl.max_hp = 9000.0; pl.hp = 9000.0; pl.max_chakra = 9000.0; pl.chakra = 9000.0
	var nine: Array = WorldJubi.NINE.duplicate()
	if tur == "eksik": nine.pop_back()
	for id in nine: TailedBeasts.beasts()[id]["state"] = "mazo" if tur == "heykel" else "ms"
	if tur == "heykel":
		var d: Dictionary = WorldAkatsuki.D()
		d["leader"] = "player"
		var sl := []; sl.resize(10); sl.fill(""); sl[0] = "player"
		d["slots"] = sl
		d["phase"] = "biju"
		WorldJubi.D()["mazo"] = nine.duplicate()
	else:
		Game.profile["beast_ms"] = nine.duplicate()
	print("DR %s: rinnegan %s toplanan %d dirilir mi %s neden '%s'" % [tur, Progress.has_eye("rinnegan"), WorldJubi.gathered().size(), WorldJubi.can_revive(), WorldJubi.revive_why()])
	pl.combat.modes.eyes.toggle()   # V: Rinnegan açık olmadan göz tekniği atılmaz
	await _w(2.5)
	print("DR göz açık=%s hazırda eylem='%s'" % [pl.combat.modes.eyes.active, pl.combat.action])
	pl.combat.begin_cast("kuchiyose_gedo_mazo")
	await _w(0.2)
	print("DR atış başladı='%s' bedel %.0f ustalık '%s' şart '%s'" % [pl.combat.action, pl.combat.jutsu_cost(Data.jutsu["kuchiyose_gedo_mazo"]), LazyFx.g("Mastery").cast_check(Game.profile, Data.jutsu["kuchiyose_gedo_mazo"]), LazyFx.g("CanonRules").block(pl, "kuchiyose_gedo_mazo")])
	var W = LazyFx.g("GedoWalker")
	var t := 0.0
	while t < 14.0 and (W.active == null or not is_instance_valid(W.active) or W.active.delay > 0.0):
		await _w(0.25); t += 0.25
	print("DR heykel %.1f sn sonra hazır=%s" % [t, W.active != null and is_instance_valid(W.active)])
	if W.active == null:
		get_tree().quit(); return
	await _w(1.0)
	await _foto(tur + "_1")
	var g: Node3D = W.active.g
	print("DR uzaklık %.0f m, F noktası %d" % [Vector2(pl.global_position.x - g.global_position.x, pl.global_position.z - g.global_position.z).length(), Interact.items.filter(func(it): return String(it.get("kind", "")) == "jubi_revive").size()])
	await _f()
	await _w(1.5)
	print("DR F sonrası: aşama=%s bindi=%s on kuyruk=%s afiş/yazı=%s" % [WorldJubi.stage(), pl.has_meta("gedo_ride"), WorldJubi.actor != null and is_instance_valid(WorldJubi.actor), String(Hud.last_dialog).left(80)])
	await _w(5.0)
	await _foto(tur + "_2")
	if WorldJubi.actor != null and is_instance_valid(WorldJubi.actor):
		var a = WorldJubi.actor
		print("DR on kuyruk %.0f m uzakta, emrinde=%s, zeminden %.1f m, can %.0f" % [a.global_position.distance_to(pl.global_position), a.ally_owner == pl, a.global_position.y - Game.ground_height(a.global_position.x, a.global_position.z), a.hp])
		print("DR heykel kalktı=%s canavar durumları %s" % [not is_instance_valid(g), WorldJubi.NINE.map(func(i): return TailedBeasts.beasts()[i]["state"])])
	print("DR BITTI")
	get_tree().quit()
