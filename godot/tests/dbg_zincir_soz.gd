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
	var S = LazyFx.g("ZincirSoz")
	var id := String(Friends.all().keys().filter(func(k): return not Friends.all()[k].get("child", false))[0])
	var f: Dictionary = Friends.all()[id]
	Friends._ensure_persona(f)
	f["bond"] = 40
	for ne in S.DERT:
		for c in (S.DERT[ne]["c"] as Array).size():
			for k in S.DERT: f.erase("zb_" + k)
			f["zb_" + ne] = 0.7
			f["dert_t"] = 0.0
			var o: Array = S.secenek(id)
			if o.is_empty():
				print("KAN SECENEK YOK ", ne); continue
			o[0]["cb"].call()
			if ne == "kacis" and c == 0:
				await _w(0.6)
				await RenderingServer.frame_post_draw
				get_viewport().get_texture().get_image().save_png("../_tmp/zincir_soz.png")
			var b0 := int(f["bond"])
			var cb: Array = []
			S._konus(id, ne)
			_bas(String(S.DERT[ne]["c"][c][0]))
			await get_tree().process_frame
			print("KAN ", ne, " cevap ", c, " -> ", f.get("zb_" + ne), " bag ", b0, ">", f["bond"])
			Hud.close_dialog()
	# olay seçimi: 4000 tur, sebepsiz / sebepli
	var say := {}
	for i in 4000:
		var k := LazyFx.g("YasamOlay").dost_kosul(id) as Dictionary
		k["son"] = 5000.0
		var e: Dictionary = LazyFx.g("YasamOlay").sec(LazyFx.g("YasamOlay").dost(), k)
		say[String(e.get("ad", "-"))] = int(say.get(String(e.get("ad", "-")), 0)) + 1
	print("KAN olaylar ", say)
	Game.profile["zincir"] = {"zb_canavar_av": 0.8, "zb_kacak": 0.7}
	LazyFx.g("ClanPolitics").rec("konoha", "uchiha")["plot"] = 1
	LazyFx.g("KageZincir").D()["yigin"] = {"v": "iwa", "home": "konoha"}
	var d := {}
	for i in 60: d[S.koy_sozu("konoha")] = 1
	for x in d: print("KAN koylu ", Lang.t(String(x)))
	for ne in ["cikma", "kacis"]: print("KAN neden ", S.neden(f, ne))
	for i in 3:
		LazyFx.g("ClanFolk")._year("konoha", "nara")
	print("KAN nara ", LazyFx.g("ClanFolk").members("konoha", "nara").size())
	get_tree().quit()
func _bas(ad: String) -> void:
	var l: Array = []
	_dugme(Hud, l)
	for b in l:
		if Lang.t(ad) in b.text or ad in b.text:
			b.pressed.emit()
			return
	print("KAN dugme yok ", ad, l.map(func(b): return b.text))
func _dugme(n: Node, l: Array) -> void:
	if n is Button: l.append(n)
	for c in n.get_children(): _dugme(c, l)
