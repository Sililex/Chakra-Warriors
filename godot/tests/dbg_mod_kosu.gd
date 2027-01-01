extends Node
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _tus(b: bool) -> void:
	for c in Keys.binds.get("dash", []):
		if c > 0:
			var e := InputEventKey.new()
			e.physical_keycode = c
			e.pressed = b
			Input.parse_input_event(e)
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.15, 0.2, 0.35), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	get_tree().create_timer(75.0).timeout.connect(func(): print("KAN sure doldu"); get_tree().quit())
	await main._start_new_game()
	await _w(1.0)
	while main.loading != null:
		await _w(0.3)
	Hud.close_dialog()
	var pl = main.player
	Game.profile["jinchuriki"] = "matatabi"
	LazyFx.g("Gear").grant(Game.profile, "katana", "sag_el")
	LazyFx.g("Gear").apply_look(Game.profile)
	pl.rebuild_model()
	await _w(0.5)
	var cl = pl.combat.modes.cloak
	cl.set_level(1)
	await _w(1.5)
	var cam := Camera3D.new()
	cam.fov = 40
	main.add_child(cam)
	for d in [["baris", false, false, 1], ["baris_shift", true, false, 1], ["savas_shift", true, false, 1], ["silah_shift", true, true, 1], ["iki", false, false, 5], ["iki_shift", true, false, 5]]:
		if cl.level != d[3]:
			cl.set_level(d[3]); await _w(1.5)
		pl.respawn(Vector3(pl.global_position.x, pl.global_position.y + 0.3, pl.global_position.z))
		pl.model.set_drawn(d[2], true)
		Game.profile["weapon_drawn"] = d[2]
		Input.action_press("forward")
		if d[1]: _tus(true)
		var bas := Time.get_ticks_msec()
		var ims := []
		while ims.size() < 8:
			if d[0].begins_with("savas") or d[0].begins_with("silah"): pl.yakin_until = Game.now() + 3.0
			else: pl.yakin_until = 0.0
			var f: Vector3 = pl.face_dir()
			cam.global_position = pl.global_position + f.cross(Vector3.UP) * 4.6 + Vector3.UP * 1.3 + f * 0.8 + pl.velocity * 0.016
			cam.look_at(pl.global_position + Vector3.UP * 0.85)
			cam.current = true
			await RenderingServer.frame_post_draw
			if Time.get_ticks_msec() - bas > 1100 + ims.size() * 70:
				var im := get_viewport().get_texture().get_image()
				ims.append(im.get_region(Rect2i(im.get_width() / 2 - 300, im.get_height() / 2 - 330, 600, 700)))
				ims[-1].resize(300, 350)
		var s := Image.create(2400, 350, false, ims[0].get_format())
		for i in 8: s.blit_rect(ims[i], Rect2i(0, 0, 300, 350), Vector2i(i * 300, 0))
		s.save_png("D:/Naruto 3D Game/_tmp/kan/kosu_%s.png" % d[0])
		var ov = pl.model.overlay
		print("KAN ", d[0], " hiz %.1f" % Vector2(pl.velocity.x, pl.velocity.z).length(), " klip ", pl.model.current, " durus ", ov.fstance_id, " fst ", ov.weights.get("fstance"), " ninja ", ov.weights.get("ninja_run"), " hizkat ", ov.fst_hiz, " fight ", pl.model.fight_on, " fstyle ", pl.model.fstyle)
		Input.action_release("forward"); _tus(false)
		await _w(0.4)
	get_tree().quit()
