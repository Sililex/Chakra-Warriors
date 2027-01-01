extends Node
## Kage zirvesi baştan sona, oyun İngilizce: ekranda görünen her yazı toplanır, Türkçe kalan satır var mı (item 41) + kapanış (item 42)
var main: Node
var gor := {}
var rx := RegEx.new()

func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout

func _tara(n: Node, yer: String) -> void:
	for c in n.get_children():
		_tara(c, yer)
	var s := ""
	if (n is Label or n is Button) and n.is_visible_in_tree(): s = n.atr(n.text)
	elif n is RichTextLabel and n.is_visible_in_tree(): s = n.get_parsed_text()
	elif n is Label3D and n.is_visible_in_tree(): s = n.atr(n.text)
	if s.strip_edges().length() > 2 and not gor.has(s):
		gor[s] = yer

func _foto(ad: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg("D:/Naruto 3D Game/_tmp/tokumu/zr_%s.jpg" % ad, 0.88)

func _process(_dt: float) -> void:
	if OS.get_environment("TARA") != "0" and Engine.get_process_frames() % 12 == 0 and Interiors.inst != null and Interiors.inst.inside in ["zirve", "summit"]:
		_tara(get_tree().root, "salon")

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	Game.settings["lang"] = "en"
	LazyFx.g("Lang").apply("en")
	main.creator_state = {"slot": 96, "name": "Kenji", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "kısa", "rank": 3}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	await _w(3.0)
	Hud.close_dialog()
	var EV := OS.get_environment("EV") if OS.has_environment("EV") else "suna"
	var WR = LazyFx.g("WorldRelations")
	var KS = LazyFx.g("KageSummit")
	Game.profile["rank"] = 6
	Orgs.state()["hunt"] = true
	WR.D()["pairs"][WR.key("konoha", "iwa")] = -35
	WR.D()["pairs"][WR.key("konoha", "kumo")] = 45
	WR.D()["pairs"][WR.key("kiri", "suna")] = 30
	WR.D()["treaty"] = {}
	var c := {"host": EV, "items": KS.agenda(EV), "until": Aging.clock() + 999.0, "at": Aging.clock(), "arr": {}, "ann": {}}
	KS.D()["cur"] = c
	KS.tick(0.01)
	c = KS.cur()
	if c.is_empty():
		print("ZR zirve kurulamadı"); get_tree().quit(); return
	for v in KS.members():
		if v != "konoha": c["arr"][v] = Aging.clock() - 1.0; c["ann"][v] = true
	print("ZR ev sahibi %s madde %s" % [c["host"], (c["items"] as Array).map(func(x): return KS.title(x))])
	if Interiors.inst.inside != "": await Interiors.inst.exit()
	var yer: Vector3 = Game.player.global_position
	Interiors.inst.enter({"pos": yer, "out": yer, "room": "summit" if EV == "tetsu" else "zirve", "kind": "enter", "vid": EV})
	await _w(6.0)
	Hud.close_dialog()
	var kol: Array = Interact.items.filter(func(it): return String(it.get("kind", "")) == "summit_seat")
	print("ZR koltuk %d, Kage %d" % [kol.size(), get_tree().get_nodes_in_group("talkers").filter(func(n): return n.has_meta("summit_kage")).size()])
	if kol.is_empty(): get_tree().quit(); return
	Game.player.global_position = kol[0]["pos"] + Vector3(0, 0.1, 0)
	await _w(0.5)
	KS.open_meeting(Interiors.inst.room)
	var t := 0.0
	var i := 0
	while t < 170.0 and (not KS.live.is_empty() or t < 3.0):
		await _w(0.5)
		t += 0.5
		if Hud.dialog_open():
			await _w(1.2)
			t += 1.2
			if i < 7: await _foto("%d" % i); i += 1
			if not Hud.last_options.is_empty():
				var o: Dictionary = Hud.last_options[0]
				if i == 3 and Hud.last_options.size() > 1: o = Hud.last_options[1]
				Hud.close_dialog()
				o["cb"].call()
			await _w(0.5)
	print("ZR toplantı bitti %.0f sn, sürüyor=%s" % [t, KS.meeting_live()])
	for k in 5:
		await _w(1.6)
		await _foto("son%d" % k)
		if k == 2: Hud.close_dialog()
	print("ZR hareket kilidi %.1f, içeride=%s, oturan Kage %d" % [Game.player.input_locked, Interiors.inst.inside, get_tree().get_nodes_in_group("talkers").filter(func(n): return n.has_meta("summit_kage")).size()])
	rx.compile("[ğışĞİŞçöüÇÖÜ]|\\b(ile|için|bir|ve|mi|köy|savaş|zirve|evet|hayır|madde|gündem)\\b")
	for s in gor:
		var tm := rx.search(String(s).to_lower()) != null
		print("ZR%s %s" % [" !!TR" if tm else "", String(s).replace("\n", " | ").substr(0, 230)])
	print("ZR BITTI")
	Game.delete_slot(96); Game.profile = {}
	get_tree().quit()
