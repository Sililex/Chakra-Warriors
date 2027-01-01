extends Node
## Kage oyuncu cenazede (liste 55/56): ulak metni, ikinci Kage yok, konuşma seçenekleri, tören sonu. Köy yüklenir. DIL=en
var main: Node
var FI: Node
var no := 0
var kot := 0
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, false).timeout
func _ol(ad: String, iyi: bool, ek = "") -> void:
	if not iyi: kot += 1
	print("CZ %s %s %s" % ["OK " if iyi else "KÖTÜ", ad, str(ek)])
func _foto(ad: String) -> void:
	await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	im.resize(1600, 900)
	im.save_jpg(ProjectSettings.globalize_path("res://").path_join("../_tmp/kayit/cenaze_%02d_%s.jpg" % [no, ad]), 0.88)
	no += 1
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	if OS.get_environment("DIL") != "":
		Game.settings["lang"] = OS.get_environment("DIL"); LazyFx.g("Lang").apply(OS.get_environment("DIL"))
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1)}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	await _w(3.0)
	Hud.close_dialog()
	var pr: Dictionary = Game.profile
	pr["rank"] = 6
	pr["level"] = 220
	var pl = Game.player
	Cheats.weather = "açık"
	Game.world.env.time_of_day = 0.42
	pl.rebuild_model()
	FI = LazyFx.g("Friends").inst()
	_ol("oyuncu Konoha'nın Kage'si", LazyFx.g("ClanPolitics").player_kage_of("konoha"))
	if Interiors.inst.inside != "": await Interiors.inst.exit()
	# evden çık, köy kurulsun
	var gp: Vector3 = LazyFx.g("Graveyard").pos_of("konoha")
	pl.respawn(gp + Vector3(0, 1.0, 9.0))
	var t0 := Time.get_ticks_msec()
	while not FI.graves.has("konoha") and Time.get_ticks_msec() - t0 < 90000:
		if Hud.dialog_open(): Hud.close_dialog()
		await _w(0.5)
	_ol("mezarlık kuruldu", FI.graves.has("konoha"), "%d sn" % ((Time.get_ticks_msec() - t0) / 1000))
	gp = LazyFx.g("Graveyard").pos_of("konoha")
	pl.respawn(gp + LazyFx.g("Graveyard").toren("konoha", Vector3(0, 1.0, 8.5)))
	await _w(2.0)
	if Hud.dialog_open(): Hud.close_dialog()
	var id: String = Friends.add_person("Tomo Hayashi", {"gender": "m", "hair_style": "diken"}, 2, "jonin", "konoha", gp)
	var f: Dictionary = Friends.all()[id]
	f["bond"] = 30
	var kopya: Dictionary = f.duplicate(true)   # eski kayıttan kalma ikiz
	kopya["status"] = "öldü"
	Friends.all()["f9999"] = kopya
	f["status"] = "öldü"
	for i in 60:
		if Hud.dialog_open() and "Tomo" in str(Hud.last_dialog): break
		await _w(0.25)
	print("CZ ulak: ", Hud.last_dialog)
	_ol("ulak konuşmayı senden bekler", "Tomo" in str(Hud.last_dialog) and not Kage.kage_name("konoha") in str(Hud.last_dialog), Kage.kage_name("konoha"))
	await _foto("ulak")
	if Hud.dialog_open():
		Hud.last_options[0]["cb"].call()
		Hud.close_dialog()
	for i in 60:
		if not FI.funeral.is_empty(): break
		await _w(0.25)
	_ol("tören başladı", not FI.funeral.is_empty())
	var ad: Array = FI.funeral.get("people", []).map(func(v): return String(v.display_override))
	_ol("ikinci Kage yok", not Kage.kage_name("konoha") in ad, ad)
	# törenin çevresinde başka önder gövdesi var mı
	var on: Array = main.find_children("*", "CharacterBody3D", true, false).filter(func(n): return n != pl and n.global_position.distance_to(gp) < 60.0 and (n.has_meta("kage_of") or Kage.kage_name("konoha") in str(n.get("display_override"))))
	_ol("çevrede önder kopyası yok", on.is_empty(), on)
	await _w(3.0)
	await _foto("toren")
	for i in 60:
		if Hud.dialog_open() and Hud.last_options.size() == 3: break
		await _w(0.25)
	print("CZ söz: ", Hud.last_dialog, " | ", Hud.last_options.map(func(o): return o["label"]))
	_ol("üç söz seçeneği", Hud.dialog_open() and Hud.last_options.size() == 3)
	await _foto("soz")
	if Hud.last_options.size() == 3:
		Hud.last_options[1]["cb"].call()
		Hud.close_dialog()
	_ol("söz kayda geçti", bool(f.get("kage_sozu", false)))
	await _w(1.0)
	for i in 140:
		if FI.funeral.is_empty() or Hud.dialog_open(): break
		await _w(0.25)
	print("CZ son: ", Hud.last_dialog)
	await _foto("son")
	Hud.close_dialog()   # seçmeden kapat (Esc): tören yine bitmeli
	await _w(3.0)
	_ol("gömüldü", bool(f.get("buried", false)))
	# aynı kişinin ikinci cenazesi olmasın (Discord ler.png)
	var nn: int = Friends.all().size()
	var y1: String = Friends.add_person("Rin Asano", {"gender": "f", "hair_style": "uzun"}, 1, "jonin", "konoha", gp)
	var y2: String = Friends.add_person("Rin Asano", {"gender": "f", "hair_style": "uzun"}, 1, "jonin", "konoha", gp)
	_ol("aynı kişi tek kayıt", y1 == y2 and Friends.all().size() == nn + 1)
	var ikinci := false
	for i in 72:
		if not FI.funeral.is_empty() or (Hud.dialog_open() and "Tomo" in str(Hud.last_dialog)): ikinci = true
		elif Hud.dialog_open(): Hud.close_dialog()
		await _w(0.25)
	_ol("ikinci cenaze / veda sorulmadı", not ikinci, kopya.get("buried", false))
	# balıkçı iskelesi su kenarında
	var su = Missions._place("water", "konoha")
	print("CZ su yeri ", su)
	if su != null:
		var w: Vector3 = Missions._w(su) if not su is Vector3 else su
		pl.respawn(w + Vector3(0, 2, 0))
		await _w(5.0)
		var r: Node3D = Missions._build_site("dock", w)
		var ms: Array = r.find_children("*", "MeshInstance3D", true, false)
		var ku := AABB()
		for i in ms.size(): ku = (ms[i].global_transform * ms[i].get_aabb()) if i == 0 else ku.merge(ms[i].global_transform * ms[i].get_aabb())
		_ol("iskele kuruldu", ms.size() > 0, [ku, "su ", Game.water_level(ku.get_center().x, ku.get_center().z)])
		var cam := Camera3D.new()
		main.add_child(cam)
		for q in 2:
			cam.global_position = ku.get_center() + Vector3([13.0, -11.0][q], 7.0, [9.0, 12.0][q])
			cam.look_at(ku.get_center())
			cam.make_current()
			await _w(1.0)
			await _foto("iskele%d" % q)
	print("CZ BITTI kötü=%d" % kot)
	get_tree().quit()
