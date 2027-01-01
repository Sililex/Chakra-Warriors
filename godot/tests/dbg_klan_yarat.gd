extends Node
## Yeni 5 klan: yaratıcı listesinde mi, köyünde halkı var mı, oyuna başlayınca teknikleri geliyor mu. V=köy  K=klan
var main: Node
var Y := {"shimo": "kosetsu", "oto": "hibiki", "ame": "amadoku", "yu": "yuzen", "tani": "kazetsuna"}

func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout

func _foto(ad: String) -> void:
	for i in 3: await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	im.resize(1600, 900)
	im.save_jpg("D:/Naruto 3D Game/_tmp/tokumu/kl_%s.jpg" % ad, 0.9)

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	Menus._ctab = "kimlik"
	main.start_creator(96)
	await _w(1.5)
	for v in Y:
		main.creator_state["village"] = v
		main.creator_state["clan"] = Y[v]
		main._update_preview()
		Menus.creator(main, main.creator_state, main._update_preview, main._start_new_game)
		await _w(1.3)
		await _foto("yarat_" + v)
		var tx := []
		for l in main.find_children("*", "Label", true, false):
			if l.is_visible_in_tree(): tx.append(l.text)
		var ad: String = Data.clans[Y[v]]["name"]
		print("KY ", v, " secili kalan ", main.creator_state["clan"], " ekranda ", tx.any(func(x): return x == ad), " teknik ", ClanWorld.clan_jutsu_ids(Y[v]).size())
	var v0 := OS.get_environment("V") if OS.has_environment("V") else "oto"
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": Y[v0], "element": "doton", "village": v0, "hair_style": "kısa"}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	await _w(3.0)
	Hud.close_dialog()
	if Interiors.inst != null and Interiors.inst.inside != "": await Interiors.inst.exit()
	await _w(12.0)
	print("KY basladi klan ", Game.profile["clan"], " koy ", Progress.home(), " bilinen ", Game.profile["learned"])
	print("KY dunya kisileri ", WorldPeople.all().values().filter(func(p): return String(p["clan"]) == Y[v0]).map(func(p): return [p["name"], p["village"], p["level"], p["rank"]]))
	var R: Array = ClanWorld.residents(v0).filter(func(r): return String(r.get("clan")) == Y[v0] or String(r.get("display")).begins_with(Data.clans[Y[v0]]["name"]))
	print("KY sokakta ", R.size(), " ", R.slice(0, 5).map(func(r): return r.get("display")))
	if not R.is_empty():
		var r: Node3D = R[0]
		var pl = Game.player
		pl.global_position = r.global_position + r.global_basis.z.normalized() * 3.2 + Vector3.UP * 0.3
		var d: Vector3 = r.global_position - pl.global_position
		pl.facing = atan2(-d.x, -d.z)
		pl.yaw = rad_to_deg(pl.facing)
		await _w(2.0)
		await _foto("halk_" + v0)
	print("KY BITTI")
	get_tree().quit()
