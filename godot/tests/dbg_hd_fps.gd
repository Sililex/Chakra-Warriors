extends Node
## Kenar yumuşatma değişikliğinin yükü: Konoha içinde (kalabalık) ve üst üste büyük jutsularla; SMAA kapalı / açık art arda
var main: Node


func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout


func _olc(ad: String, sn: float, idler: Array = [], hedef: Node3D = null) -> void:
	var rid := get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(rid, true)
	var t := 0.0
	var n := 0
	var g := 0.0
	var enk := 0.0
	var k := 0
	var son := 0.0
	while t < sn:
		await get_tree().process_frame
		var dt := get_process_delta_time()
		t += dt
		n += 1
		g += RenderingServer.viewport_get_measured_render_time_gpu(rid)
		enk = maxf(enk, dt)
		if not idler.is_empty() and t - son > 0.7:
			son = t
			main.player.chakra = 99999.0
			Jutsu.execute(main.player, idler[k % idler.size()], hedef)
			k += 1
	print("HD %-28s FPS %.1f  ekran kartı %.1f  en uzun %.0f" % [ad, n / t, g / n, enk * 1000.0])


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.15, 0.2, 0.35), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	main._start_new_game()
	var pl: Node3D = main.player
	await _w(1.5)
	Hud.close_dialog()
	for q0 in 60:   # oyun yeni karakteri evine sokar: o bitsin, sonra çık
		if main.loading == null and Interiors.inst.inside != "" and not Interiors.inst.busy:
			break
		await _w(0.25)
	await _w(1.0)
	if Interiors.inst.inside != "":
		Interiors.inst.abort()
	await _w(1.0)
	Hud.close_dialog()
	WorldDay.auto = false
	Game.world.env.time_of_day = 0.42
	var kv = Game.village("konoha")
	var v: Vector3 = Game.from_map(Vector2(float(kv["x"]), float(kv["y"])))
	pl.respawn(Vector3(v.x, Game.ground_height(v.x, v.z) + 1.0, v.z))
	await _w(20.0)
	Hud.close_dialog()
	print("HD icerde='%s' yer %s" % [Interiors.inst.inside, pl.global_position])
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	var vp := get_viewport()
	print("HD ayar msaa=%d ssaa=%d köylü=%d" % [vp.msaa_3d, vp.screen_space_aa, get_tree().get_nodes_in_group("fighters").size()])
	var d: Node3D = LazyFx.g("TrainingDummy").new()
	d.max_hp = 1e9
	d.hp = 1e9
	get_tree().current_scene.add_child(d)
	var dp := pl.global_position + Vector3(0, 0, -11)
	d.global_position = Vector3(dp.x, Game.ground_height(dp.x, dp.z), dp.z)
	pl.combat.face_to(d)
	var J := ["uchiha_kaenjin", "suiton_suiryuudan", "katon_karyuu", "mokuton_daijurin_no_jutsu", "satetsu_shigure", "raiton_kangekiha"]
	for tur in 2:
		for m in [0, 2]:
			vp.screen_space_aa = m
			await _w(1.0)
			await _olc("köy sakin smaa=%d" % m, 6.0)
	await get_viewport().get_tree().process_frame
	get_viewport().get_texture().get_image().save_jpg("D:/Naruto 3D Game/_tmp/hdk/koy.jpg", 0.9)
	await _olc("ısınma", 6.0, J, d)
	for tur in 2:
		for m in [0, 2]:
			vp.screen_space_aa = m
			await _olc("köy + jutsular smaa=%d" % m, 9.0, J, d)
	get_viewport().get_texture().get_image().save_jpg("D:/Naruto 3D Game/_tmp/hdk/koy2.jpg", 0.9)
	print("HD bitti")
	get_tree().quit()
