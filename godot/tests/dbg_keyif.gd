extends Node
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "eye": Color(0.3, 0.2, 0.1), "top": Color(0.15, 0.2, 0.35), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.68)}
	await main._start_new_game()
	await _w(2.0)
	Hud.close_dialog()
	if Interiors.inst.inside != "":
		await Interiors.inst.exit()
	WorldDay.auto = false
	Lang.apply("en")
	var B = TailedBeasts.BijuBag
	var pl = main.player
	var duz: Vector3 = Game.TEST_BAHCE
	duz.y = Game.ground_height(duz.x, duz.z)
	var zirve: Vector3 = B.zirve_bul(duz)
	var ev: Dictionary = {}
	for id in B.HUY:
		TailedBeasts.make_jinchuriki(id, true)
		if TailedBeasts.player_jinchuriki() != id: TailedBeasts.set_active(id)
		var s := []
		for d in [["gunduz kir", 0.45, duz, false, true], ["gece kir", 0.02, duz, false, true], ["su", 0.45, duz, true, true], ["zirve", 0.45, zirve, false, true], ["havada", 0.45, duz, false, false]]:
			Game.world.env.time_of_day = d[1]
			pl.on_water = d[3]
			pl.grounded = d[4]
			if B.seviyor(id, d[2], true): s.append(d[0])
		B.kayit(id)["trust"] = 30.0
		B.kayit(id)["don"] = {}
		var b0: float = B.bedel(id)
		B.keyiflen(id, 100.0)
		var g1: float = B.deger(id)
		B.olay("zorla", 1.0, id)
		print("KAN ", id, " sever ", s, " guven 30>%.2f zorla alinca >%.2f bedel %.2f>%.2f" % [g1, B.deger(id), b0, B.bedel(id)], " | etkin ", TailedBeasts.player_jinchuriki() == id)
	for i in 5: B.olay("yikim", 1.0, "shukaku")
	print("KAN koy keyfi savassiz ", B.HUY.keys().map(func(i): return "%s %.2f" % [i, B.koy_keyfi(i, TailedBeasts.HOME_VILLAGE.get(i, "konoha"))]))
	for v in ["kiri", "suna", "iwa"]: LazyFx.g("WorldRelations").declare_war(v, "kumo")
	print("KAN koy keyfi savasta ", B.HUY.keys().map(func(i): return "%s %.2f" % [i, B.koy_keyfi(i, TailedBeasts.HOME_VILLAGE.get(i, "konoha"))]))
	var l: Array = TailedBeasts.LAIRS.keys().filter(func(i): return not TailedBeasts.host_of(i).is_empty())
	if not l.is_empty(): print("KAN en kuskun ", TailedBeasts._en_kuskun(l), " pay ", TailedBeasts._kopma_payi(l))
	TailedBeasts.set_active("isobu")
	Hud.close_dialog()
	Menus.ninja_menu(main, "beasts")
	await _w(1.0)
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("../_tmp/kan/keyif.png")
	get_tree().quit()
