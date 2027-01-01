extends Node
## Oyuncu listesi 63-79 denetimi. TEST_ALANI=1, IS=goz,b,harita,kukla,dalis -> _tmp/tokumu/li_*.jpg, "LI ..." satırları
var main: Node
const D := "D:/Naruto 3D Game/_tmp/tokumu/li_%s.jpg"
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _b(sn: float, k := KEY_B) -> void:
	for b in [true, false]:
		var e := InputEventKey.new()
		e.keycode = k; e.physical_keycode = k; e.pressed = b
		Input.parse_input_event(e)
		await _w(sn if b else 0.1)
func _tik() -> void:
	for b in [true, false]:
		var e := InputEventMouseButton.new()
		e.button_index = MOUSE_BUTTON_LEFT; e.pressed = b
		Input.parse_input_event(e)
		await _w(0.03)
func _ekran(ad: String, kes := Rect2i()) -> void:
	for i in 2: await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	if kes.size.x > 0: im = im.get_region(kes)
	if im.get_width() > 1700: im.resize(1600, 900)
	im.save_jpg(D % ad, 0.9)
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	var isler := OS.get_environment("IS").split(",")
	if "goz" in isler:
		await _goz()
	if isler.size() == 1 and isler[0] == "goz":
		print("LI BITTI"); get_tree().quit(); return
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "uzumaki", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.75, 0.2, 0.12), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.25, 0.45, 0.8)}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	await _w(1.5)
	Hud.close_dialog()
	if "b" in isler: await _btus()
	if "harita" in isler: await _harita()
	if "dalis" in isler: await _dalis()
	if "kukla" in isler: await _kukla()
	print("LI BITTI")
	get_tree().quit()
func _goz() -> void:
	var vp := SubViewport.new()
	vp.own_world_3d = true; vp.size = Vector2i(900, 360); vp.msaa_3d = Viewport.MSAA_4X
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(vp)
	var we := WorldEnvironment.new(); var en := Environment.new()
	en.background_mode = Environment.BG_COLOR; en.background_color = Color(0.45, 0.55, 0.62)
	en.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; en.ambient_light_color = Color(0.85, 0.86, 0.9); en.ambient_light_energy = 0.8
	we.environment = en; vp.add_child(we)
	var li := DirectionalLight3D.new(); li.rotation_degrees = Vector3(-35, 200, 0); vp.add_child(li)
	var cam := Camera3D.new(); vp.add_child(cam); cam.projection = Camera3D.PROJECTION_ORTHOGONAL; cam.size = 0.05; cam.current = true
	var top := Image.create(900 * 2, 360 * 6, false, Image.FORMAT_RGB8)
	var sat := 0
	for g in ["m", "f"]:
		for ir in [{}, {"eyeIrisScaleXMag": 0.6, "eyeIrisScaleYMag": 0.6}, {"eyeIrisScaleXShrink": 0.5, "eyeIrisScaleYShrink": 0.5}]:
			var m := CharacterModel.new()
			vp.add_child(m)
			var lk := {"gender": g, "hair_style": "kel", "eye_art": 0, "hair": Color(0.08, 0.08, 0.1), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.1, 0.35, 0.95), "village": "konoha", "age": "adult"}
			lk["vr"] = load("res://scripts/actors/vroid_face.gd").random_vr("7", g)
			lk = CharacterModel.default_look().merged(lk, true)
			if not ir.is_empty():
				var vr: Dictionary = (lk["vr"] as Dictionary).duplicate(true) if lk.get("vr") is Dictionary else {}
				var s: Dictionary = vr.get("s", {}); s.merge(ir, true); vr["s"] = s; lk["vr"] = vr
			m.setup(lk)
			await _w(1.2)
			if m.get_meta("face_ctl", null) != null: m.get_meta("face_ctl").set_process(false)
			var hc: Vector3 = m.global_transform * m._head_center()
			cam.global_position = hc + Vector3(0.0, 0.03, -1.0); cam.look_at(hc + Vector3(0, 0.03, 0), Vector3.UP); m.process_mode = Node.PROCESS_MODE_DISABLED
			var gc: Vector3 = (m.eye_mat.get_shader_parameter("eye_c_r") + m.eye_mat.get_shader_parameter("eye_c_l")) * 0.5
			var g2: Vector3 = m.face_mi.global_transform * gc
			cam.global_position = g2 + m.face_mi.global_transform.basis.z.normalized() * 0.6; cam.look_at(g2, Vector3.UP)
			for k in 2:
				m.set_dojutsu_eyes(k, 3, k, 3)
				await _w(0.25)
				for i in 2: await RenderingServer.frame_post_draw
				var im := vp.get_texture().get_image(); im.convert(Image.FORMAT_RGB8)
				top.blit_rect(im, Rect2i(0, 0, 900, 360), Vector2i(900 * k, 360 * sat))
			var ia: Array = m.face_mi.mesh.surface_get_arrays(0)
			for si in m.face_mi.mesh.get_surface_count():
				if m.face_mi.get_surface_override_material(si) == m.eye_mat: ia = m.face_mi.mesh.surface_get_arrays(si)
			var ur := Rect2(ia[Mesh.ARRAY_TEX_UV][0], Vector2.ZERO)
			for u in ia[Mesh.ARRAY_TEX_UV]:
				if (u.x < 0.5) == (ia[Mesh.ARRAY_TEX_UV][0].x < 0.5): ur = ur.expand(u)
			print("LI uv ", ur)
			print("LI goz %s %s r3=%s r2=%s vr=%s" % [g, ir.keys(), m.eye_mat.get_shader_parameter("iris_r3"), m.eye_mat.get_shader_parameter("iris_r2"), m.sclera_mat != m.eye_mat])
			sat += 1
			m.queue_free()
			await _w(0.1)
	top.save_jpg(D % "goz", 0.93)
	vp.queue_free()
func _guc() -> void:
	var pr: Dictionary = Game.profile
	pr["rank"] = 4; pr["level"] = 150
	pr["mastery"] = {"ninjutsu": 180.0, "taijutsu": 180.0, "kenjutsu": 180.0, "chakra": 180.0, "dayaniklilik": 180.0}
	Game.player.max_chakra = 5000.0; Game.player.chakra = 5000.0
func _btus() -> void:
	_guc()
	var md = Game.player.combat.modes
	for cn in ["kurama", "matatabi"]:
		Game.profile["jinchuriki"] = cn
		var bb: Dictionary = TailedBeasts.beasts().get_or_add(cn, {})
		bb["trust"] = 90.0; bb["unbound"] = true
		Game.profile["mode_sel"] = "biju_link"
		for adim in [["dokun", 0.08], ["dokun", 0.08], ["dokun", 0.08], ["dokun", 0.08], ["basili", 0.9], ["dokun", 0.08], ["basili", 0.9]]:
			Game.player.chakra = 5000.0
			await _b(adim[1])
			await _w(1.6)
			print("LI b %s %s: pelerin %s bag %s kademe %s | vurus x%.2f hiz x%.2f jutsu x%.2f erim x%.2f gorunur %s" % [cn, adim[0], md.cloak.level, md.cloak.get_meta("link", false), LazyFx.g("BijuModes").tier,
				Buffs.mod("melee"), Buffs.mod("speed"), Buffs.mod("jutsu"), Buffs.mod("reach"), Game.player.model.visible])
			Hud.close_dialog()
	Game.profile["jinchuriki"] = ""
func _harita() -> void:
	var pl = Game.player
	var wp: Vector3 = pl.global_position + Vector3(120, 0, -160)
	Game.profile["waypoint"] = [wp.x, wp.y, wp.z, "Kage Zirvesi"]
	Game.profile["track"] = "waypoint"
	pl.facing = 0.0; pl.yaw = 0.0   # kuzey
	await _w(0.6)
	print("LI harita isaret var=%s hedef=%s yön=%s" % [Missions.has_marker, Missions.target_marker, pl.face_dir()])
	var Mn = load("res://scripts/ui/menus.gd")
	Mn.region_map(main)
	await _w(1.2)
	await _ekran("harita")
	var h = null
	for n in get_tree().root.find_children("*", "Control", true, false):
		if n.get_script() != null and String(n.get_script().resource_path).ends_with("map_view.gd"): h = n
	if h != null:
		h.olcek = 0.25; h._hedef = 0.25; h.mer = Vector2(pl.global_position.x, pl.global_position.z); h.queue_redraw()
		await _w(0.6)
		await _ekran("harita_yakin")
	ExamUI._resume()
	await _w(0.5)
func _dalis() -> void:
	var pl = Game.player
	Hud.close_dialog()
	var e := TrainingDummy.new()
	get_tree().current_scene.add_child(e)
	e.global_position = pl.global_position + pl.face_dir() * 2.2
	await _w(0.5)
	for i in 6:
		var t0 := Time.get_ticks_msec()
		await _b(0.05, KEY_SPACE)
		await _w(0.18)
		await _tik()
		var hv := 0.0
		while (pl.combat.action != "" or not pl.grounded) and Time.get_ticks_msec() - t0 < 2500: await get_tree().process_frame
		print("LI dalis %d: üst üste %d, süre %d ms" % [i + 1, pl.combat._dalis_n, Time.get_ticks_msec() - t0])
func _kukla() -> void:
	var pl = Game.player
	var dm = TrainingDummy.new()
	get_tree().current_scene.add_child(dm)
	dm.global_position = pl.global_position + pl.face_dir() * 1.6
	await _w(0.8)
	pl.fight_until = 0.0
	for i in 5:
		await _tik(); await _w(0.35)
	print("LI kukla sonrası dövüş işareti: %s (şimdi %s)" % [pl.fight_until, Game.now()])
