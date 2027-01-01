extends Node
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _ready() -> void:
	await get_tree().process_frame
	main.shot_dir = "D:/Naruto 3D Game/_tmp/liste30"
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "skin": Color(0.95, 0.8, 0.7), "village": "kiri", "element": "suiton", "hair_style": "s1"}
	main._start_new_game()
	var pl = main.player
	pl.respawn(Game.TEST_BAHCE)
	await _w(3.0)
	Hud.close_dialog()
	var pr = Game.profile
	pr["level"] = 150
	var G = LazyFx.g("Gear")
	var g = {"id": "goz_ketsuryugan", "uid": 7771, "lvl": 1, "origin": "nakil", "xp": 200.0, "c1": "cc0d14", "c2": "cc0d14"}
	pr["gear"].append(g)
	pr["equip"]["sag_goz"] = 7771
	var ks := func(): return pr["learned"].filter(func(j): return Eyes.KETSU_USTALIK.has(j))
	for l in [1, 2, 3]:
		g["lvl"] = l
		Progress.clan_unlocks(true)
		print("SO ustalik %d: %d teknik %s" % [l, ks.call().size(), ks.call()])
	print("SO bakujin acik mi ", "bakujin_no_jutsu" in pr["learned"])
	g["lvl"] = 2
	Progress.clan_unlocks(false)
	print("SO geri 2: ", ks.call().size())
	LazyFx.g("Gear").apply_look(pr)
	pl.max_chakra = 900.0
	pl.rebuild_model()
	Hud.close_dialog()
	await _w(1.0)
	pl.chakra = 900.0
	pr["slots"][0] = "tessui_dan"
	pl.combat._slot_at(0)
	await _w(0.3)
	print("SO goz kapali: chakra %.0f eylem=%s" % [pl.chakra, pl.combat.action])
	var ey = pl.combat.modes.eyes
	pr["flags"]["dojutsu_uyandi"] = true
	print("SO tur ", ey._kind("sag"), " ", ey._raw_kind("sag"), " bekleme ", Game.ui_open, " ", Hud.dialog_open())
	Hud.close_dialog()
	ey.toggle()
	await _w(1.5)
	await _w(1.0)
	pl.chakra = pl.max_chakra
	if not pr.has("mastery"): pr["mastery"] = {}
	for mk in ["ninjutsu", "kekkei", "genjutsu", "doton"]: pr["mastery"][mk] = 90.0
	pl.chakra = pl.max_chakra
	var once: float = pl.chakra
	print("SO goz acik mi ", ey.active, " eylem=", pl.combat.action, " bekleme=", pl.combat.busy())
	pl.combat._slot_at(0)
	var izle := []
	var dus := once
	for k in 40:
		await get_tree().process_frame
		dus = minf(dus, pl.chakra)
		if pl.combat.action != "" and not pl.combat.action in izle: izle.append(pl.combat.action)
		await _w(0.03)
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("D:/Naruto 3D Game/_tmp/liste30/ketsu_atis.png")
	print("SO ileti: ", Hud.msg_lbl.text, " | ust: ", LazyFx.g("Mastery").cast_check(Game.profile, Data.jutsu["tessui_dan"]), " | tedarik: ", LazyFx.g("CanonRules").block(pl, "tessui_dan"), " | klan: ", LazyFx.g("ClanMech").cast_block("tessui_dan", Data.jutsu["tessui_dan"]))
	print("SO %s goz acik atis: eylemler=%s chakra %.0f -> %.0f" % ["TAMAM" if dus < once - 10.0 else "SORUN", izle, once, dus])
	g["origin"] = "nakil"
	pr["equip"].erase("sag_goz")
	Progress.clan_unlocks(false)
	print("SO goz cikinca: ", ks.call().size())
	print("SO BITTI")
	get_tree().quit()
