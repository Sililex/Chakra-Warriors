extends Node
## Göz / Susanoo açılışında donma ölçümü (TEST_ALANI=1). KLAN, GOZ=eşya kimliği, MS=tarz
var main: Node
var en := 0.0
var _son := 0

func _process(_d: float) -> void:
	var n := Time.get_ticks_usec()
	if _son > 0: en = maxf(en, (n - _son) / 1000.0)
	_son = n

func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout

func _olc(ad: String, f: Callable, sn := 3.0) -> void:
	var pr: Dictionary = Game.profile
	var l0: Array = (pr["learned"] as Array).duplicate()
	var g0: int = Game._save_gen
	var N = LazyFx.g("NotifyLog")
	var b0: int = N.entries.size()
	en = 0.0
	var t0 := Time.get_ticks_usec()
	f.call()
	var ms := (Time.get_ticks_usec() - t0) / 1000.0
	await _w(sn)
	var yeni: Array = (pr["learned"] as Array).filter(func(j): return not j in l0)
	var giden: Array = l0.filter(func(j): return not j in pr["learned"])
	print("GZ %s: çağrı %.0f ms, en uzun kare %.0f ms, kayıt %d, bildirim %d, yeni %d %s, giden %s" % [ad, ms, en, Game._save_gen - g0, N.entries.size() - b0, yeni.size(), str(yeni).left(160), str(giden).left(160)])
	print("GZ    bildirimler ", N.entries.slice(b0).map(func(e): return String(e["text"]).left(60) + ("x%d" % int(e["n"]) if int(e["n"]) > 1 else "")).slice(0, 8))

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	var kl := OS.get_environment("KLAN") if OS.has_environment("KLAN") else "uchiha"
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": kl, "element": "katon", "village": "konoha", "hair_style": "kısa", "rank": 3}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	await _w(3.0)
	Hud.close_dialog()
	var pr: Dictionary = Game.profile
	pr["rank"] = 3
	pr["level"] = 160
	for k in pr.get("mastery", {}): pr["mastery"][k] = 90.0
	for s in ["sag_goz", "sol_goz"]:
		LazyFx.g("Gear").grant(pr, OS.get_environment("GOZ") if OS.has_environment("GOZ") else "goz_ems", s)
	for g in pr["gear"]:
		if String(g.get("id", "")).begins_with("goz_"): g["lvl"] = 3
	(Susanoo.config(pr) as Dictionary)["mastery"] = 5000.0
	LazyFx.g("Gear").apply_look(pr)
	Game.player.rebuild_model()
	Game.player.apply_profile_stats()
	await _w(2.0)
	var e = Game.player.combat.modes.eyes
	print("GZ göz ", LazyFx.g("Gear").equipped(pr, "sag_goz").get("id"), " ms ", e.has_ms(), " susanoo kademe ", Susanoo.max_tier(pr), " tarz ", Eyes.ms_styles(pr), " kayıt boyu ", JSON.stringify(pr).length() / 1024, " KB")
	get_tree().create_timer(1.2).timeout.connect(func():
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg("D:/Naruto 3D Game/_tmp/tokumu/goz_afis.jpg"))
	for i in (1 if OS.has_environment("KISA") else 3):
		await _olc("%d göz aç" % (i + 1), func(): e.toggle())
		await _olc("%d mangekyo" % (i + 1), func(): e.open_ms())
		await _olc("%d susanoo" % (i + 1), func(): e._start_susanoo())
		await _olc("%d susanoo kapa" % (i + 1), func(): e._end_susanoo(), 1.0)
		await _olc("%d göz kapa" % (i + 1), func(): e.toggle(), 1.0)
	var t0 := Time.get_ticks_usec()
	Game.save_game()
	print("GZ tek kayıt %.0f ms" % ((Time.get_ticks_usec() - t0) / 1000.0))
	print("GZ BITTI")
	get_tree().quit()
