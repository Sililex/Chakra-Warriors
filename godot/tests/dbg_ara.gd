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
	var G = LazyFx.g("Gear")
	var t0 := 0
	for id in G.SETS:
		G.grant(Game.profile, id)
	print("KAN kiyafet ", Game.profile["gear"].size())
	for dil in ["en", "tr"]:
		Lang.apply(dil)
		t0 = Time.get_ticks_msec()
		Menus.ninja_menu(main, "wardrobe")
		print("KAN sayfa ms ", Time.get_ticks_msec() - t0)
		await _w(0.6)
		var le: LineEdit = Hud.dialog_layer.find_child("EsyaAra", true, false)
		for q in ["uchiha", "uchhia", "kırmızı", "red", "efsane", "legendary", "zzzz", ""]:
			t0 = Time.get_ticks_usec()
			le.text = q
			le.text_changed.emit(q)
			var us := Time.get_ticks_usec() - t0
			var ad := []
			for b in Hud.dialog_layer.find_children("*", "Button", true, false):
				if b.is_visible_in_tree() and b.tooltip_text != "" and b.get_parent() is HFlowContainer: ad.append(b.tooltip_text.split("\n")[0])
			print("KAN ", dil, " '", q, "' ", ad.size(), " ", ad.slice(0, 4), " ms %.1f" % (us / 1000.0))
		if dil == "en":
			le.text = "uchiha"
			le.text_changed.emit("uchiha")
			await _w(0.5)
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png("../_tmp/kan/ara.png")
			Menus.ninja_menu(main, "wardrobe")
			await _w(0.4)
			print("KAN yeniden kurulunca yazi '", (Hud.dialog_layer.find_child("EsyaAra", true, false) as LineEdit).text, "'")
	Lang.apply("en")
	Menus._inv_filter = "all"
	Menus.ninja_menu(main, "inv")
	await _w(0.3)
	var l2: LineEdit = Hud.dialog_layer.find_child("EsyaAra", true, false)
	l2.text = "kunai"
	l2.text_changed.emit("kunai")
	await _w(0.6)
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("../_tmp/kan/ara_inv.png")
	Hud.gear_shop("Terzi", G.SETS.keys().slice(0, 30))
	await _w(0.5)
	var l3: LineEdit = Hud.dialog_layer.find_child("EsyaAra", true, false)
	print("KAN dukkanda arama kutusu ", l3 != null)
	if l3 != null:
		l3.text = "uchiha"
		l3.text_changed.emit("uchiha")
		await _w(0.5)
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("../_tmp/kan/ara_dukkan.png")
	get_tree().quit()
