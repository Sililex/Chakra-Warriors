extends "res://tests/dbg_dx11.gd"
## DirectX 11 görüntü farkının kaynağı: aynı kamerada etkileri tek tek kapatır, ortalama / koyu piksel oranı yazar.


func _measure(nm: String) -> void:
	await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	im.resize(1280, 690, Image.INTERPOLATE_BILINEAR)
	im.save_jpg(out.path_join(nm + ".jpg"), 0.9)
	var s := Vector3.ZERO
	var dark := 0
	var n := 0
	for y in range(0, 690, 6):
		for x in range(0, 1280, 6):
			var c := im.get_pixel(x, y)
			s += Vector3(c.r, c.g, c.b)
			if c.get_luminance() < 0.03:
				dark += 1
			n += 1
	s /= n
	print("DX11 AB %-14s ort %.3f %.3f %.3f koyu %%%.1f" % [nm, s.x, s.y, s.z, dark * 100.0 / n])


func _ready() -> void:
	out = OS.get_environment("OUT")
	DirAccess.make_dir_recursive_absolute(out)
	await get_tree().process_frame
	main.creator_state = {"slot": 98, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.85, 0.3, 0.12), "top": Color(0.9, 0.45, 0.12), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.4, 0.9)}
	await main._start_new_game()
	await _w(3.0)
	Hud.close_dialog()
	if Interiors.inst.inside != "":
		Interiors.inst.exit()
		await _w(3.0)
	WorldDay.auto = false
	var we = main.world.env
	var env: Environment = we.env
	we.time_of_day = 0.42
	we.weather = "açık"
	Hud.show_game_hud(false)
	cam = Camera3D.new()
	cam.fov = 60.0
	cam.far = 6000.0
	main.add_child(cam)
	var pl = main.player
	var v = Game.village("konoha")
	var q := Game.from_map(Vector2(float(v["x"]) + float(v["r"]) + 300.0, float(v["y"])))
	q.y = Game.ground_height(q.x, q.z) + 1.0
	pl.respawn(q)
	await _w(5.0)
	cam.global_position = pl.global_position + Vector3(0.5, 1.5, 3.2)
	cam.look_at(pl.global_position + Vector3.UP, Vector3.UP)
	cam.current = true
	pl.set_physics_process(false)
	await _w(1.0)
	print("DX11 AB sun=%.2f amb=%.3f ayar sat=%.2f kon=%.2f exp=%.2f" % [we.sun.light_energy, env.ambient_light_energy, env.adjustment_saturation, env.adjustment_contrast, env.tonemap_exposure])
	we.set_process(false)
	await _measure("0_hepsi")
	we.sun.visible = false
	await _w(0.4)
	await _measure("gunessiz")
	env.fog_enabled = false
	await _w(0.4)
	await _measure("+pussuz")
	env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	await _w(0.4)
	await _measure("+yansimasiz")
	env.ambient_light_sky_contribution = 0.0
	await _w(0.4)
	await _measure("+goksuz")
	env.ambient_light_sky_contribution = 0.75
	env.ambient_light_energy = 0.0
	await _w(0.4)
	await _measure("ortamsiz")
	env.ambient_light_energy = 0.5
	await _w(0.4)
	await _measure("ortam .5")
	print("DX11 BİTTİ")
	get_tree().quit()
