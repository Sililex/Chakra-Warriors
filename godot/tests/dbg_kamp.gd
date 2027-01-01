extends Node
## Yaban kampı uçtan uca (TEST_ALANI=1): dal topla, ateş, çadır, av, et, pişir, ye, uyu (baskın + sabah), kaydet / yeniden kur.
var main: Node

func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout

func _is(K, ad: String) -> bool:
	for it in K.noktalar:
		if String(it["is"]) == ad:
			K.isle(it)
			var g := 0
			await get_tree().process_frame
			while MissionWork.I().busy_run and g < 1500:
				await get_tree().process_frame
				g += 1
			print("KAMP is ", ad, " kare ", g)
			return true
	print("KAMP is ", ad, " YOK")
	return false

var cam: Camera3D
func _foto(ad: String, o: Vector3, b: Vector3) -> void:
	cam.current = true
	cam.global_position = o
	cam.look_at(b)
	for i in 3: await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	im.resize(1280, 720)
	im.save_jpg("res://../_tmp/klan5/kamp_%s.jpg" % ad, 0.88)

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "suiton", "village": "konoha", "hair_style": "kısa", "hair": Color(0.3, 0.3, 0.36), "top": Color(0.4, 0.42, 0.46), "skin": Color(0.95, 0.8, 0.68), "eye": Color(0.4, 0.5, 0.6)}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null:
		await _w(0.3)
	Hud.close_dialog()
	if Interiors.inst and Interiors.inst.inside != "":
		await Interiors.inst.exit()
	Game.world.env.time_of_day = 0.7
	Cheats.weather = "açık"
	var pl = main.player
	pl.respawn(Game.TEST_BAHCE + Vector3(0, 1, 0))
	await _w(1.5)
	cam = Camera3D.new()
	main.add_child(cam)
	Hud.show_game_hud(false)
	MissionWork.test_auto = true
	Game.profile["inventory"]["kamp_takimi"] = 1
	Game.profile["survival"] = {"kamp": float(OS.get_environment("KAMP_XP")) if OS.get_environment("KAMP_XP") != "" else 0.0, "av": 31.0}
	var K = LazyFx.g("Kamp").I()
	main.use_item("kamp_takimi")
	await _w(0.5)
	print("KAMP kuruldu ", not Game.profile.get("kamp", {}).is_empty(), " nokta ", K.noktalar.map(func(x): return x["is"]), " av ", K.avlar.size())
	var at: Vector3 = K._yer()
	await _foto("0_yer", at + Vector3(5, 2.6, 6), at + Vector3(0, 0.5, -1))
	for i in 3:
		await _is(K, "dal")
	print("KAMP dal ", K.odun(), " yazi ", K.noktalar.map(func(x): return x["label"]))
	K._is(K._ates_yak)
	await _w(1.6)
	await _foto("1_cakmak", at + Vector3(2.2, 1.2, 2.4), at + Vector3(0, 0.6, 0))
	while MissionWork.I().busy_run: await get_tree().process_frame
	K._is(K._cadir_isi)
	await _w(3.2)
	await _foto("2_cadir_kurulum", at + Vector3(4.6, 2.2, 2.4), at + Vector3(0, 0.7, -3))
	while MissionWork.I().busy_run: await get_tree().process_frame
	await _foto("3_kamp", at + Vector3(4.8, 2.4, 4.6), at + Vector3(0, 0.7, -2))
	await _is(K, "iz")
	var p = K.avlar[0] if not K.avlar.is_empty() else null
	if p != null:
		p.global_position = pl.global_position + Vector3(2, 0, 2)
		await _w(0.3)
		p.take_hit({"dmg": 999.0, "attacker": pl, "dir": Vector3.FORWARD})
		await _w(1.2)
		print("KAMP av oldu ", p.dead, " tur ", p.kind)
		await _is(K, "et")
	print("KAMP et ", Game.profile["inventory"].get("cig_et", 0))
	for i in 3:
		if int(Game.profile["inventory"].get("cig_et", 0)) > 0:
			K._is(K._pisir)
			if i == 0:
				await _w(2.0)
				await _foto("4_pisir", at + Vector3(2.0, 1.3, 2.2), at + Vector3(0, 0.6, 0))
			while MissionWork.I().busy_run: await get_tree().process_frame
	print("KAMP izgara ", Game.profile["inventory"].get("izgara", 0))
	pl.hp = pl.max_hp * 0.4
	var c0: float = pl.hp
	K._is(K._ye)
	while MissionWork.I().busy_run: await get_tree().process_frame
	print("KAMP yemek can ", int(pl.hp - c0), " tok ", Buffs.has("tok"))
	Game.world.env.time_of_day = 0.9
	await _foto("5_gece", at + Vector3(4.8, 2.0, 4.6), at + Vector3(0, 0.7, -2))
	Game.profile["kamp"]["sefer"] = "x"
	K.set("_t", 999.0)
	K._is(K._uyu)
	while MissionWork.I().busy_run: await get_tree().process_frame
	var dom: Array = K.avlar.filter(func(x): return is_instance_valid(x) and not x.dead and x.kind == "domuz")
	print("KAMP baskin saat ", Game.world.env.time_of_day, " domuz ", dom.size())
	await _w(0.5)
	await _foto("6_baskin", at + Vector3(6, 4.0, 8), at)
	for d in dom:
		d.take_hit({"dmg": 9999.0, "attacker": pl, "dir": Vector3.FORWARD})
	await _w(1.0)
	K._is(K._uyu)
	while MissionWork.I().busy_run: await get_tree().process_frame
	print("KAMP sabah saat ", Game.world.env.time_of_day, " can ", int(pl.hp / pl.max_hp * 100.0), " gece ", Game.profile["kamp"]["gece"], " beceri ", Game.profile["survival"])
	print("KAMP ogrenilen ", Game.profile["learned"].filter(func(x): return String(x).begins_with("hayatta_")))
	K._sok()
	K._insa()
	await _w(0.3)
	print("KAMP yeniden kuruldu cadir ", is_instance_valid(K.cadir_dugum), " nokta ", K.noktalar.size())
	K.topla(true)
	await _w(0.3)
	print("KAMP toplandi ", Game.profile.get("kamp", {}).is_empty(), " nokta ", K.noktalar.size())
	print("KAMP bitti")
	get_tree().quit()
