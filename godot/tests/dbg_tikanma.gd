extends Node
## Oyuncunun videosundaki durum (2026-12-23: kart %20 dolu, 25 FPS = tek çekirdek tıkalı): Konoha suru + çarşı, yağmur + akşam / açık + gündüz.
## SF_SLOT verilirse o kayıt (kopya) açılır. instr.py ekliyken kare başına en pahalı işler de yazılır.
var main: Node

func _w(s: float) -> void:
	await get_tree().create_timer(s).timeout

func _olc(ad: String) -> void:
	Engine.set_meta("pf", {})
	var vp := get_viewport().get_viewport_rid()
	var t0 := Time.get_ticks_usec()
	var n := 0
	var pr := 0.0
	var fz := 0.0
	var gpu := 0.0
	var cpu := 0.0
	var en := 0
	while Time.get_ticks_usec() - t0 < 4000000:
		var f0 := Time.get_ticks_usec()
		await get_tree().process_frame
		en = maxi(en, Time.get_ticks_usec() - f0)
		n += 1
		pr += Performance.get_monitor(Performance.TIME_PROCESS)
		fz += Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS)
		gpu += RenderingServer.viewport_get_measured_render_time_gpu(vp)
		cpu += RenderingServer.viewport_get_measured_render_time_cpu(vp)
	print("TIKANMA %-16s FPS %.0f | en uzun kare %.0f ms | betik %.1f fizik %.1f çizim hazırlığı %.1f kart %.1f ms | çizim %d düğüm %d savaşçı %d" % [ad, n / 4.0, en / 1000.0, pr * 1000.0 / n, fz * 1000.0 / n, cpu / n, gpu / n,
		int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)), int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT)), get_tree().get_nodes_in_group("fighters").size()])
	var pf: Dictionary = Engine.get_meta("pf")
	Engine.remove_meta("pf")
	var l := pf.keys()
	l.sort_custom(func(a, b): return pf[a] > pf[b])
	for k in l.slice(0, 12):
		print("   PAY %-28s %.2f ms/kare" % [k, pf[k] / 1000.0 / n])

func _ready() -> void:
	await get_tree().process_frame
	var sl := OS.get_environment("SF_SLOT")
	if sl != "":
		main.load_slot(int(sl))
	else:
		main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.15, 0.1, 0.1), "top": Color(0.2, 0.3, 0.5), "eye": Color(0.2, 0.2, 0.2), "skin": Color(0.96, 0.8, 0.66)}
		main._start_new_game()
	await _w(5.0)
	while main.loading != null:
		await _w(0.5)
	Hud.close_dialog()
	for i in 10:
		if Interiors.inst.inside == "" and not Interiors.inst.busy:
			break
		if not Interiors.inst.busy:
			Interiors.inst.exit()
		await _w(1.5)
	WorldDay.auto = false
	Engine.max_fps = 0
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	var kb = Game.konoha_bl
	var r: float = kb.WALL_R - 6.0
	for hava in [["yağmur", 0.77], ["açık", 0.42]]:
		Cheats.weather = hava[0]
		main.world.env.time_of_day = hava[1]
		for yer in [["sur", Vector2(sin(0.5), cos(0.5)) * r + kb.WALL_C], ["cadde", Vector2(0, 420)], ["çarşı", Vector2(-45, 563)]]:
			var p: Vector3 = kb.O + Vector3(yer[1].x, 0, yer[1].y)
			var e := PhysicsRayQueryParameters3D.create(p + Vector3(0, 80, 0), p - Vector3(0, 40, 0), 1)
			var o = main.player.get_world_3d().direct_space_state.intersect_ray(e)
			p.y = (o["position"].y if not o.is_empty() else Game.terrain_height(p.x, p.z)) + 1.0
			main.player.respawn(p)
			var d: Vector3 = kb.O - p
			main.player.yaw = rad_to_deg(atan2(-d.x, -d.z))
			await _w(7.0)
			await _olc("%s %s" % [yer[0], hava[0]])
			get_viewport().get_texture().get_image().save_jpg("res://../_tmp/tikanma_%s_%s.jpg" % [yer[0], hava[0]])
	print("TIKANMA bitti")
	get_tree().quit()
