extends Node
## Klan ekranı: yetiştirilecek üyeyi seçme (◀ ▶), seçilen kişi yükselir, ücret kasadan, mevsim sınırı, kimse yoksa neden yazar
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _foto(ad: String) -> void:
	Menus.ninja_menu(main, "clan")
	await _w(0.8)
	await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image(); im.resize(960, 540); im.save_png("D:/Naruto 3D Game/_tmp/yetistir_%s.png" % ad)
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "nara", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "eye": Color(0.2, 0.2, 0.2), "rank": 3}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	await _w(2.0)
	Hud.close_dialog()
	Game.profile["rank"] = 3; Game.profile["age"] = 25
	var CL = LazyFx.g("ClanLead")
	var CF = LazyFx.g("ClanFolk")
	CL.become("konoha", "nara"); CL.say_add("nara", 60)
	var l: Dictionary = CL.lead()
	l["cash"] = 20000
	var ad: Array = CL.raisable("konoha", "nara")
	print("SO bas ", CL.is_head(), " bosta ", CL.ninjas_free("konoha", "nara").size(), " aday ", ad.map(func(x): return [CF.pname(x[0], "nara"), int(CF.years(x[0])), x[0]["r"], x[2]]))
	if ad.size() < 2:   # iki aday kur
		for p in CL.ninjas_free("konoha", "nara").slice(0, 3): p["r"] = 1; p["b"] = Aging.aclock() - 16.0 * Aging.YEAR
		ad = CL.raisable("konoha", "nara")
		print("SO kurulan aday ", ad.size())
	await _foto("a")
	var son: Dictionary = ad[-1][0]
	CL._yetis = String(son["id"])
	await _foto("b")
	var ilk: Dictionary = ad[0][0]
	var r0 := int(son["r"]); var r1 := int(ilk["r"])
	print("SO sonuc ", CL.raise("konoha", "nara", String(son["id"])), " secilen ", r0, "->", son["r"], " ilk ", r1, "->", ilk["r"], " kasa ", l["cash"])
	print("SO ikinci ", CL.raise("konoha", "nara", String(ilk["id"])))
	await _foto("c")
	l["raise_at"] = 0.0
	for p in CL.ninjas_free("konoha", "nara"): p["b"] = Aging.aclock() - 12.0 * Aging.YEAR; p["r"] = 1
	print("SO neden ", CL.raise_state("konoha", "nara"))
	print("SO bitti")
	Game.delete_slot(96); Game.profile = {}
	get_tree().quit()
