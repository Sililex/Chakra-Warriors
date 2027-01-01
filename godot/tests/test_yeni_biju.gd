extends Node
## Yapımcının Shukaku / Matatabi modelleri oyunda: hareketler, açılar, kare süresi. ID=shukaku|matatabi, TEST_ALANI=1
var main: Node

func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "hair_style": "diken", "hair": Color(0.3, 0.2, 0.12), "top": Color(0.9, 0.45, 0.12), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.25, 0.45, 0.8)}
	main._start_new_game()
	Hud.show_game_hud(false)
	Game.world.env.time_of_day = 0.45
	Game.world.env.weather_t = 9999.0
	Game.world.env.region_weather = "açık"
	var pl = main.player
	pl.respawn(Game.from_map(Vector2(-29952, 29696)))
	await get_tree().create_timer(3.0).timeout
	var id := OS.get_environment("ID")
	var b = TailedBeast.new()
	b.setup(id)
	get_tree().current_scene.add_child(b)
	var p: Vector3 = pl.global_position + Vector3(0, 0, -b.height * 0.9)
	p.y = Game.ground_height(p.x, p.z)
	b.global_position = p
	b.home = p
	b.set_physics_process(false)
	var cam := Camera3D.new()
	get_tree().current_scene.add_child(cam)
	cam.far = 4000.0
	cam.current = true
	print("YB ", id, " boy ", b.height, " kuyruk ", b.rig.tails.size(), " hareket ", b.rig.bl_ap.get_animation_list().size())
	var bak := func(yaw: float, dist: float, h: float) -> void:
		cam.global_position = p + Vector3(sin(yaw), 0, cos(yaw)) * b.height * dist + Vector3.UP * b.height * h
		cam.look_at(p + Vector3.UP * b.height * 0.5)
	var on: float = b.rig.global_rotation.y + PI
	if OS.get_environment("ADIM") != "":   # koşu / yürüyüş döngüsünün altı karesi
		bak.call(on + 1.1, 1.8, 0.45)
		for r2 in [1.0, 0.0]:
			b.rig.move_speed = 1.0
			b.rig.run_target = r2
			b.rig.run = r2
			await get_tree().create_timer(0.7).timeout
			for k in 6:
				await main.shot("yk_%s_%s%d" % [id, "kos" if r2 > 0.5 else "yuru", k])
				await get_tree().create_timer(0.2 if r2 > 0.5 else 0.36).timeout
		get_tree().quit()
		return
	if OS.get_environment("AGIZ") != "":   # ağız açıkken önden / çaprazdan yakın
		for q in [[0.0, "on"], [0.6, "capraz"]]:
			b.rig.play_action("breath", 1.8)
			await get_tree().create_timer(0.85).timeout
			var ag: Vector3 = b.rig.mouth_pos()
			cam.global_position = ag + Vector3(sin(on + q[0]), 0.05, cos(on + q[0])) * b.height * 0.5
			cam.look_at(ag)
			await main.shot("ya_%s_%s" % [id, q[1]])
			await get_tree().create_timer(1.3).timeout
	if OS.get_environment("POZ") != "":   # yalnız istenen hareketler, yakından iki açı
		for a in OS.get_environment("POZ").split(","):
			for q in [[1.2, "a"], [2.2, "b"]]:
				bak.call(on + q[0], 1.7, 0.35)
				b.rig.play_action(a, 1.4)
				await get_tree().create_timer(0.8).timeout
				await main.shot("yp_%s_%s_%s" % [id, a, q[1]])
				await get_tree().create_timer(0.9).timeout
		get_tree().quit()
		return
	var i := 0
	for v in [[0.0, 1.9], [0.7, 1.9], [PI * 0.5, 2.1], [PI, 2.1]]:
		bak.call(on + v[0], v[1], 0.6)
		await get_tree().create_timer(0.5).timeout
		await main.shot("yb_%s_0aci%d" % [id, i])
		i += 1
	bak.call(on + 0.9, 2.0, 0.55)
	var ds := []
	var last := Time.get_ticks_usec()
	for k in 200:
		await get_tree().process_frame
		var now := Time.get_ticks_usec()
		ds.append((now - last) / 1000.0)
		last = now
	ds.sort()
	print("YB FPS kare p50=%.1f p99=%.1f ms" % [ds[100], ds[197]])
	for run in [0.0, 1.0]:
		b.rig.move_speed = 1.0
		b.rig.run_target = run
		for k in 3:
			await get_tree().create_timer(0.55).timeout
			await main.shot("yb_%s_1%s%d" % [id, "kos" if run > 0.5 else "yuru", k])
	b.rig.move_speed = 0.0
	b.rig.run_target = 0.0
	await get_tree().create_timer(0.8).timeout
	for a in ["roar", "swipe_l", "bijudama", "slam", "tail", "breath", "leap", "kneel"]:
		b.rig.play_action(a, 1.4)
		await get_tree().create_timer(0.7).timeout
		await main.shot("yb_%s_2%s" % [id, a])
		await get_tree().create_timer(0.9).timeout
	Game.world.env.time_of_day = 0.0
	await get_tree().create_timer(1.0).timeout
	await main.shot("yb_%s_3gece" % id)
	print("YB BITTI")
	get_tree().quit()
