extends Node
## ülke karelerini gezer: _tmp/par_bak.json [[ad, kx, ky_yer, kz, bx, by_yer, bz], ...] (y: yerden yükseklik)
var main: Node
var cam: Camera3D


func _w(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "eye": Color(0.2, 0.15, 0.1), "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1)}
	main._start_new_game()
	await _w(5.0)
	while main.loading != null:
		await _w(0.5)
	Hud.close_dialog()
	for i in 10:
		if Interiors.inst.inside != "" and not Interiors.inst.busy:
			Interiors.inst.exit()
		await _w(1.0)
	Cheats.weather = "açık"
	Hud.visible = false
	main.player.set_physics_process(false)
	main.player.visible = false
	Game.world.env.time_of_day = 0.42
	cam = Camera3D.new()
	cam.far = 4000.0
	cam.fov = 60.0
	get_tree().current_scene.add_child(cam)
	for v in JSON.parse_string(FileAccess.get_file_as_string("res://../_tmp/par_bak.json")):
		var a := Vector3(v[1], maxf(0.0, Game.terrain_height(v[1], v[3])) + float(v[2]), v[3])
		var b := Vector3(v[4], maxf(0.0, Game.terrain_height(v[4], v[6])) + float(v[5]), v[6])
		main.player.global_position = Vector3(a.x, Game.terrain_height(a.x, a.z) + 0.5, a.z)
		cam.global_position = a
		cam.look_at(b)
		cam.make_current()
		await _w(22.0)
		var f := 0.0
		var en := 0.0
		for k in 60:
			await get_tree().process_frame
			en = maxf(en, get_process_delta_time())
		for k in 5:
			await _w(0.3)
			f += Engine.get_frames_per_second()
		print("PAR %s FPS %.0f enuzun %.0f ms çizim %d üçgen %.1fM vram %d" % [v[0], f / 5.0, en * 1000.0, Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1e6, Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0])
		get_viewport().get_texture().get_image().save_png("res://../_tmp/vadi/p_%s.png" % v[0])
	print("PAR bitti")
	get_tree().quit()
