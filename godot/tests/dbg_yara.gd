extends Node
## Yara izi + kıyafet yırtığı: yüzde / kolda / bacakta görünüş, darbeyle oluşma, ayarla kapanma, NPC, süre. Görüntü _tmp/yara/g/
var main: Node
var cam: Camera3D
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _foto(cm: Node3D, ad: String, yuz: bool, yon := Vector3(0.25, 0.05, -1)) -> void:
	var sk: Skeleton3D = cm.skel
	var tg: Vector3 = (sk.global_transform * sk.get_bone_global_pose(sk.find_bone("Head" if yuz else "Hips"))).origin + Vector3(0, 0.07 if yuz else 0.05, 0)
	cam.global_position = tg + cm.global_transform.basis * yon.normalized() * (0.75 if yuz else 3.0)
	cam.look_at(tg); cam.current = true
	for i in 10: await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	var h := im.get_height()
	im = im.get_region(Rect2i(im.get_width() / 2 - h / 2, 0, h, h)); im.resize(560, 560)
	im.save_png("D:/Naruto 3D Game/_tmp/yara/g/%s.png" % ad)
func _ready() -> void:
	DirAccess.make_dir_recursive_absolute("D:/Naruto 3D Game/_tmp/yara/g")
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "kısa", "hair": Color(0.1, 0.1, 0.1), "rank": 2}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	await _w(1.5)
	Hud.close_dialog(); Hud.visible = false; WorldDay.auto = false
	Game.world.env.time_of_day = 0.45
	cam = Camera3D.new(); add_child(cam); cam.fov = 30
	var pl = main.player
	var Y = LazyFx.g("Yara")
	Game.profile["age"] = 22; pl.rebuild_model(); await _w(0.6)
	pl.set_physics_process(false)
	Game.profile["yaralar"] = [{"z": "goz_r", "k": 1, "a": 0.1, "b": 0.5, "s": 1}, {"z": "yanak_l", "k": 2, "a": 0.2, "b": 0.5, "s": 2}, {"z": "burun", "k": 4, "a": 0.1, "b": 0.5, "s": 3}, {"z": "onkol_l", "k": 1, "a": 0.3, "b": 0.5, "s": 3}, {"z": "onkol_r", "k": 3, "a": 0.3, "b": 0.5, "s": 3}]
	var t0 := Time.get_ticks_usec()
	Y.uygula(pl.model)
	print("YR iz ms ", (Time.get_ticks_usec() - t0) / 1000.0, " set ", pl.model.look.get("set_id"))
	await _foto(pl.model, "a_yuz", true)
	await _foto(pl.model, "b_yuz_yan", true, Vector3(-0.8, 0.0, -0.7))
	# gerçek darbelerle yırtık
	var e := Enemy.new(); e.setup(Enemy.archetype("rogue", 1)); main.add_child(e)
	e.global_position = pl.global_position + Vector3(0, 0, -6); e.set_physics_process(false)
	pl.max_hp = 1000.0
	for i in 40:
		pl.hp = 1000.0
		Y.vuruldu(pl, {"dmg": 200.0, "melee": i % 2 == 0, "element": "katon" if i % 2 else "", "yara_tur": 2 if i % 2 else 1}, 200.0)
	print("YR oyuncu yirtik ", (Y.yirtiklar(pl.model, true) as Array).map(func(x): return "%s:%d" % [x["z"], x["k"]]))
	await _foto(pl.model, "c_beden", false)
	await _foto(pl.model, "d_beden_arka", false, Vector3(0.3, 0.1, 1))
	e.max_hp = 1000.0
	t0 = Time.get_ticks_usec()
	for i in 30: Y.vuruldu(e, {"yara_tur": 1 + i % 2}, 200.0)
	print("YR dusman yirtik ", (e.model.look.get("yirtik", []) as Array).size(), " ms ", (Time.get_ticks_usec() - t0) / 1000.0, " set ", e.model.look.get("set_id"))
	await _foto(e.model, "e_dusman", false)
	Game.settings["yara_izi"] = false; Game.settings["yirtilma"] = false; Y.hepsi()
	await _foto(pl.model, "f_kapali_yuz", true)
	await _foto(pl.model, "g_kapali", false)
	Game.settings["yara_izi"] = true; Game.settings["yirtilma"] = true
	pl.rebuild_model(); await _w(0.5)
	await _foto(pl.model, "h_yeniden", false)
	Y.onar(); await _w(0.1)
	print("YR onarim sonrasi ", (Y.yirtiklar(pl.model, true) as Array).size())
	var ol := []; Y.hastane(ol); print("YR hastane ", ol.map(func(o): return o["label"]))
	Game.profile["ryo"] = 99999; Y._sil(true); print("YR iz kaldi ", Game.profile["yaralar"].size(), " ryo ", Game.profile["ryo"])
	var n := 0
	for i in 400:
		var lk := {}
		if not Y.iz_ekle(lk, {"yara_tur": 1}).is_empty(): n += 1
	print("YR 400 yenilgide iz ", n, "\nYR bitti")
	Game.delete_slot(96); Game.profile = {}
	get_tree().quit()
