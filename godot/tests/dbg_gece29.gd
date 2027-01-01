extends Node
## 2026-12-29 gece: yeni düzeltmeler. 2026-12-27 akşam listesi: Akatsuki istihbaratı, ilhaklı köyün ayrılması, evliyken randevu, altıncı zirve koltuğu,
## Kage geliştirmelerinin yeri, eski kayıttaki yapıların taşınması, sinmeden sessiz suikast olmaması. BOL=mantik|zirve|harita
var main: Node
func _w(t: float) -> void: await get_tree().create_timer(t).timeout
func _foto(ad: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("../_tmp/g29_%s.png" % ad)
func _bekle() -> void:
	for i in 60:
		await _w(0.25)
		if not Interiors.inst.busy: break
	await _w(0.8)
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	var bol := OS.get_environment("BOL")
	var kv := {"mantik": "konoha", "zirve": "shimo", "harita": "kumo"}.get(bol, "konoha") as String
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": kv, "hair_style": "diken", "hair": Color(0.3, 0.2, 0.12), "top": Color(0.15, 0.2, 0.33), "top2": Color(0.15, 0.15, 0.17), "pants": Color(0.15, 0.15, 0.17), "top_style": "ceket", "pants_style": "ninja", "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.25, 0.45, 0.8)}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	Hud.close_dialog()
	if Interiors.inst.inside != "":
		Interiors.inst.exit()
		await _bekle()
	Game.profile["rank"] = 6
	print("AK kage ", Kage.is_kage(), " koy ", Progress.home())
	await call("_" + (bol if bol != "" else "mantik"))
	print("AK BITTI")
	get_tree().quit()


func _mantik() -> void:
	var pl = main.player
	var e: Enemy = ClanWorld.spawn_enemy("uchiha", 40, pl.global_position + Vector3(6, 0.3, 0))
	await _w(1.0)
	var EA = load("res://scripts/actors/enemy_arts.gd")
	e.chakra = e.max_chakra
	EA._susanoo(e)
	await _w(3.0)
	print("AK susanoo acildi ", e.has_meta("ea_susanoo"), " koruma ", e.arch.get("guard"))
	e.chakra = e.max_chakra * 0.03
	for i in 120:
		await _w(0.25)
		EA.tick(e, 0.25)
		if not e.has_meta("ea_susanoo"): break
	print("AK susanoo bitti ", not e.has_meta("ea_susanoo"), " koruma ", e.arch.get("guard"), " chakra ", int(e.chakra))
	e.chakra = e.max_chakra
	EA._susanoo(e)
	await _w(0.5)
	print("AK hemen yeniden acmaz ", not e.has_meta("ea_susanoo"))
	e.set_meta("q", true)
	Missions.yola_geldi(e)
	await _w(7.0)
	print("AK izanami hedefi sahneden cikti ", not is_instance_valid(e))
	if not Game.profile.has("mastery"): Game.profile["mastery"] = {}
	Game.profile["mastery"]["ninjutsu"] = 45.0
	var M = load("res://scripts/core/mastery.gd")
	print("AK yeni doga bekliyor ", M.el_bekliyor(Game.profile), " dogalar ", Game.profile.get("elements"))

