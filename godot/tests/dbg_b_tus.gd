extends Node
## B tuşuna gerçekten basarak dönüşüm: saç kalıyor mu, kademe artıyor mu, basılı tutunca kapanıyor mu; düşman jinchūriki de. TEST_ALANI=1
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _b(sn: float) -> void:
	for b in [true, false]:
		var e := InputEventKey.new()
		e.keycode = KEY_B; e.physical_keycode = KEY_B; e.pressed = b
		Input.parse_input_event(e)
		await _w(sn if b else 0.1)
func _sac(m) -> String:
	var ad := []
	var gor := 0
	for n in (m as Node).find_children("*", "MeshInstance3D", true, false):
		var s := String(n.name).to_lower()
		if s.contains("hair") or s.contains("sac"):
			ad.append(n.name)
			if n.is_visible_in_tree(): gor += 1
	return "%d/%d" % [gor, ad.size()]
func _foto(ad: String, k: Node3D) -> void:
	var cam := Camera3D.new()
	main.add_child(cam)
	cam.fov = 32
	var h: Vector3 = k.global_position + Vector3(0, 1.3, 0)
	cam.global_position = h + (k.model.global_transform.basis.z as Vector3).normalized().rotated(Vector3.UP, 0.5) * 3.2 + Vector3(0, 0.2, 0)
	cam.look_at(h)
	cam.current = true
	await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg("D:/Naruto 3D Game/_tmp/tokumu/btus_%s.jpg" % ad, 0.88)
	cam.queue_free()
	Game.player.cam.current = true
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "uzumaki", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.75, 0.2, 0.12)}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	await _w(1.5)
	Hud.close_dialog()
	var pr: Dictionary = Game.profile
	var pl = Game.player
	pr["rank"] = 4
	pr["level"] = 130
	pr["mastery"] = {"ninjutsu": 180.0, "taijutsu": 180.0, "kenjutsu": 180.0, "chakra": 180.0, "dayaniklilik": 180.0}   # Güç ustalıktan okunur
	var cn := OS.get_environment("CANAVAR") if OS.get_environment("CANAVAR") != "" else "kurama"
	pr["jinchuriki"] = cn
	var bb: Dictionary = TailedBeasts.beasts().get_or_add(cn, {})
	bb["trust"] = 90.0
	bb["unbound"] = true
	pl.max_chakra = 5000.0; pl.chakra = 5000.0
	var md = pl.combat.modes
	for sec in OS.get_environment("SEC").split(","):
		pr["mode_sel"] = sec
		print("BT %s öncesi saç %s, kilit: %s, seçili %s" % [sec, _sac(pl.model), LazyFx.g("Modes").lock_reason(sec), LazyFx.g("Modes").selected()])
		for i in (int(OS.get_environment("BASIS")) if OS.get_environment("BASIS") != "" else 3):
			pl.chakra = 5000.0
			await _b(0.08)
			await _w(1.6)
			print("BT %s basış %d: saç %s pelerin %s hız x%.2f vuruş x%.2f diyalog %s" % [sec, i + 1, _sac(pl.model), md.cloak.level, Buffs.mod("speed"), Buffs.mod("melee"), Hud.dialog_open()])
			Hud.close_dialog()
		await _foto(sec, pl)
		if md.cloak.level != 6:   # beden yakından: ön, arka, yan
			Hud.show_game_hud(false)
			var kb := Camera3D.new(); add_child(kb); kb.current = true; kb.fov = 40.0
			var yn := 0
			for q in [pl.face_dir(), -pl.face_dir(), pl.face_dir().cross(Vector3.UP)]:
				kb.global_position = pl.global_position + q * 3.2 + Vector3.UP * 1.3
				kb.look_at(pl.global_position + Vector3.UP * 0.85)
				await _w(0.5)
				for i2 in 2: await RenderingServer.frame_post_draw
				var im := get_viewport().get_texture().get_image()
				im = im.get_region(Rect2i(im.get_width() / 2 - im.get_height() * 35 / 100, 0, im.get_height() * 70 / 100, im.get_height()))
				im.save_jpg("D:/Naruto 3D Game/_tmp/tokumu/mod_%s_%s_%d.jpg" % [cn, sec, yn], 0.9)
				yn += 1
			kb.current = false; pl.cam.current = true
			Hud.show_game_hud(true)
		if md.cloak.level == 6:   # canavar bedeni dışarıdan: gerçekten orada mı, oyuncunun kendi kamerası ne görüyor
			var kam := Camera3D.new(); add_child(kam); kam.current = true; kam.far = 4000.0
			for q in [[Vector3(60, 34, 60), "yan"], [Vector3(0, 30, -90), "on"]]:
				kam.global_position = pl.global_position + q[0]
				kam.look_at(pl.global_position + Vector3.UP * 14.0)
				await _w(0.8)
				for i2 in 2: await RenderingServer.frame_post_draw
				var im := get_viewport().get_texture().get_image()
				im.resize(1600, 900); im.save_jpg("D:/Naruto 3D Game/_tmp/tokumu/dev_%s_%s_%s.jpg" % [cn, sec, q[1]], 0.88)
			kam.current = false; pl.cam.current = true
			pl.yaw += 120.0; pl.pitch = -12.0
			await _w(1.2)
			for i3 in 2: await RenderingServer.frame_post_draw
			var im2 := get_viewport().get_texture().get_image()
			im2.resize(1600, 900); im2.save_jpg("D:/Naruto 3D Game/_tmp/tokumu/dev_%s_%s_oyuncu.jpg" % [cn, sec], 0.88)
			print("BT canavar boy ", pl.model.scale, " kamera uzaklık ", pl.cam.global_position.distance_to(pl.global_position), " konum ", pl.global_position)
		await _b(1.4)
		await _w(1.5)
		Hud.close_dialog()
		print("BT %s kapandı: saç %s pelerin %s hız x%.2f vuruş x%.2f" % [sec, _sac(pl.model), md.cloak.level, Buffs.mod("speed"), Buffs.mod("melee")])
	print("BT BITTI")
	get_tree().quit()
