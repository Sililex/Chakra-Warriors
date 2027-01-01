extends Node
## Örgüte adam alma: açık görev varken çağrılan rakip sığınağın önüne geliyor mu, içeride / yaralıyken neden söyleniyor mu, yenince
## ve para verince üye sığınakta görünüyor mu. Ayrıca mini harita kademeleri ve Ayarlar satırları (görüntü)
var main: Node
func w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func foto(ad: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("D:/Naruto 3D Game/_tmp/liste30/%s.png" % ad)
func gir() -> bool:
	for it in Interact.items:
		if String(it.get("room", "")) == "rogue_hideout" and not it.get("interior", false):
			await Interiors.inst.enter(it)
			return true
	return false
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 95, "name": "Test", "gender": "m", "clan": "nara", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	main._start_new_game()
	await w(3.0)
	while main.loading != null:
		await w(0.3)
	await w(4.0)
	Hud.close_dialog()
	var pl = Game.player
	for z in 3:
		Game.settings["mm_zoom"] = z
		await w(1.6)
		await foto("mm_%d" % z)
	Game.settings["mm_zoom"] = 0
	var ev := InputEventAction.new(); ev.action = "mm_zoom"; ev.pressed = true
	Input.parse_input_event(ev)
	await w(0.3)
	print("SO mini harita tusla ", Hud.mm_cap())
	Hud.mm_yakinlastir(); Hud.mm_yakinlastir()
	Game.settings["mm_zoom"] = 0
	Menus.settings(func(): pass)
	await w(0.8)
	await foto("ayar_genel")
	Menus.settings_cancel()
	if main.has_method("resume"): main.resume()
	await w(0.3)
	var PO = LazyFx.g("PlayerOrg")
	var AL = LazyFx.g("OrgAlim")
	Game.profile["level"] = 90
	PO._create("yohei", "")
	Hud.close_dialog()
	PO.D()["funds"] = 99999
	Orgs.flags()["infamy"] = 9000
	var c: Array = PO.candidates()
	print("SO adaylar ", c.map(func(p): return [p["name"], int(p["level"]), AL.sart(p)["tur"]]))
	Missions.accept(Missions.board_missions("konoha", true)[0])
	await w(0.5)
	Hud.close_dialog()
	print("SO acik gorev ", not Missions.active().is_empty(), " sessiz ", Missions.quiet())
	var P: Dictionary = {}
	for p in c:
		if P.is_empty() and int(p["level"]) < 250: P = p
	AL._kur(P, false)
	if Interiors.inst.inside != "": await Interiors.inst.exit()
	await w(1.0)
	print("SO disarida ", Interiors.inst.inside == "")
	var hp: Vector3 = Orgs.hideout_pos()
	pl.global_position = hp + Vector3(0, 1.0, 14)
	pl.max_hp = 1e6; pl.hp = 1e6
	await w(1.0)
	pl.global_position = Game.from_map(Vector2(hp.x, -hp.z - 14)) + Vector3.UP
	var cik := false
	for i in 40:
		if is_instance_valid(AL._e):
			cik = true
			break
		pl.hp = pl.max_hp
		await w(0.1)
	print("SO gorev acikken rakip geldi ", cik, " mesafe ", pl.global_position.distance_to(AL._e.global_position) if cik else -1.0)
	if cik:
		await foto("duel")
		AL._e.hp = AL._e.max_hp * 0.1
		await w(1.5)
		print("SO yenince uye ", P.get("porg", false), " sayi ", PO.members().size(), " isaret ", Game.profile.get("waypoint"))
		Hud.close_dialog()
	# yaralı + içeride
	for p in PO.candidates():
		if not p.get("porg", false) and not AL.sart(p)["tur"] in ["ad", "koy"]:
			P = p; break
	AL._kur(P, false)
	pl.hp = pl.max_hp * 0.3
	AL._soz_t = -99.0
	AL.tick()
	print("SO yarali neden: ", AL._engel(String(P["id"])), " rakip ", is_instance_valid(AL._e))
	pl.hp = pl.max_hp
	AL._temizle()
	AL.katil(P, 45, "x")
	Hud.close_dialog()
	await w(1.0)
	print("SO siginaga girdi ", await gir(), " ", Interiors.inst.inside)
	await w(2.0)
	print("SO iceride neden: ", AL._engel("yok"))
	var adlar := []
	for n in Interact.items:
		if String(n.get("act", n.get("kind", ""))) == "porg_uye" or n.has("pid"): adlar.append(n.get("label"))
	print("SO iceride uyeler ", adlar, " / uye ", PO.members().map(func(p): return p["name"]))
	await foto("siginak_ic")
	print("SO bitti")
	get_tree().quit()
