extends "res://tests/dbg_dx11.gd"
## DirectX 11 kare süresi: aynı görüntüde ayarlar tek tek kapatılır, ortalama kare / CPU / GPU süresi yazılır.


func _fps(nm: String) -> void:
	await _w(1.0)
	var vp := get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(vp, true)
	var n := 0
	var c := 0.0
	var g := 0.0
	var pr := 0.0
	var t0 := Time.get_ticks_usec()
	while Time.get_ticks_usec() - t0 < 2500000:
		await get_tree().process_frame
		c += RenderingServer.viewport_get_measured_render_time_cpu(vp)
		g += RenderingServer.viewport_get_measured_render_time_gpu(vp)
		pr += Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0
		n += 1
	var ms := (Time.get_ticks_usec() - t0) / 1000.0 / n
	print("DX11 FPS %-14s %.1f fps | kare %.1f ms | cpu çizim %.1f | gpu %.1f | oyun %.1f | hazırlık %.1f | çizim %d üçgen %d" % [nm, 1000.0 / ms, ms, c / n, g / n, pr / n, RenderingServer.get_frame_setup_time_cpu(), int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)), int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME))])


func _shoot(nm: String) -> void:
	await _w(0.6)
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(out.path_join(nm + ".png"))
	print("DX11 görüntü ", nm)


func _ready() -> void:
	out = OS.get_environment("OUT")
	DirAccess.make_dir_recursive_absolute(out)
	Engine.max_fps = 0
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	await get_tree().process_frame
	main.creator_state = {"slot": 98, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.85, 0.3, 0.12), "top": Color(0.9, 0.45, 0.12), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.4, 0.9)}
	await main._start_new_game()
	await _w(3.0)
	Hud.close_dialog()
	await _fps("evde")
	await _shoot("ev")
	if Interiors.inst.inside != "":
		Interiors.inst.exit()
	WorldDay.auto = false
	var we = main.world.env
	var env: Environment = we.env
	we.time_of_day = 0.42
	we.weather = "açık"
	await _w(8.0)
	var root := get_viewport()
	print("DX11 ayar msaa=%d ssaa=%d ölçek=%.2f kip=%d ssao=%s boyut=%s" % [root.msaa_3d, root.screen_space_aa, root.scaling_3d_scale, root.scaling_3d_mode, env.ssao_enabled, root.get_visible_rect().size])
	await _fps("hepsi")
	await _shoot("orman")
	root.scaling_3d_scale = 0.5
	await _fps("yarı çöz")
	await _shoot("yari")
	root.scaling_3d_scale = 1.0
	if Game.dx11:
		Game.dx11_view.fxaa = false
		await _shoot("fxaasiz")
		Game.dx11_view.fxaa = true
	we.sun.shadow_enabled = false
	await _fps("gölgesiz")
	we.sun.shadow_enabled = true
	# zemin izleri: kan, yanık, su halkası, dev ayak izi
	var pl = main.player
	var vv = Game.village("konoha")
	var qq := Game.from_map(Vector2(float(vv["x"]) + float(vv["r"]) + 300.0, float(vv["y"])))
	qq.y = Game.ground_height(qq.x, qq.z) + 1.0
	pl.respawn(qq)
	await _w(4.0)
	pl.set_physics_process(false)
	var fw: Vector3 = -pl.global_basis.z
	var g := func(d: float, s: float) -> Vector3:
		var p: Vector3 = pl.global_position + fw * d + pl.global_basis.x * s
		p.y = Game.ground_height(p.x, p.z)
		return p
	FX.blood_pool(pl, 1.3)
	load("res://scripts/combat/elements.gd").call("scorch", g.call(-4.0, 3.0), 2.0) if load("res://scripts/combat/elements.gd").has_method("scorch") else null
	LazyFx.g("GiantSteps")._print_at(g.call(-8.0, 0.0), 30.0, 0.0, "foot", true)
	get_tree().call_group("x", "x")
	cam = Camera3D.new()
	main.add_child(cam)
	cam.global_position = pl.global_position + Vector3(0, 8, 0) + fw * 5.0
	cam.look_at(g.call(-4.0, 0.0), Vector3.UP)
	cam.current = true
	await _w(2.0)
	print("DX11 izler ", main.get_tree().root.find_children("*", "Decal", true, false).map(func(d): return [d.global_position, d.size, d.texture_albedo != null]))
	await _shoot("izler")
	cam.queue_free()
	get_tree().paused = true
	process_mode = Node.PROCESS_MODE_ALWAYS
	await _fps("duraklı")
	get_tree().quit()
