extends Node
## Yeni Konoha seti: görüntü + FPS, sonra yıkım. K2V: virgüllü görünüm dizini; K2R=1: yıkım da
var main: Node
var cam: Camera3D


func _w(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _shot(tag: String, a: Vector3, b: Vector3) -> void:
	var KB = Game.konoha_bl
	main.player.global_position = KB.O + Vector3(a.x, KB.h(a.x, a.z) + 0.5, a.z)
	cam.global_position = KB.O + a
	cam.look_at(KB.O + b)
	cam.make_current()
	await _w(2.5)
	var f := 0.0
	var mn := 999.0
	for k in 6:
		await _w(0.4)
		f += Engine.get_frames_per_second()
		mn = minf(mn, Engine.get_frames_per_second())
	print("K2 %s FPS %.0f (en az %.0f) nesne %d çizim %d üçgen %.1fM vram %d MB" % [tag, f / 6.0, mn, Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1e6, Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576])
	get_viewport().get_texture().get_image().save_png("res://../_tmp/konoha2/o_%s.png" % tag)


func _m(tag: String) -> void:
	await _w(1.2)
	var t := Time.get_ticks_usec()
	var n := Engine.get_frames_drawn()
	var gpu := 0.0
	var cpu := 0.0
	for k in 8:
		await _w(0.2)
		gpu += RenderingServer.viewport_get_measured_render_time_gpu(get_viewport().get_viewport_rid())
		cpu += RenderingServer.viewport_get_measured_render_time_cpu(get_viewport().get_viewport_rid())
	var ms := (Time.get_ticks_usec() - t) / 1000.0 / maxi(1, Engine.get_frames_drawn() - n)
	print("OLC %s kare %.1f ms gpu %.1f cpuçizim %.1f işlem %.1f fizik %.1f | nesne %d çizim %d üçgen %.1fM" % [tag, ms, gpu / 8.0, cpu / 8.0, Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0, Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0, Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1e6])


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 95, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "top": Color(0.2, 0.32, 0.22), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.25)}
	var t0 := Time.get_ticks_msec()
	main._start_new_game()
	await _w(5.0)
	while main.loading != null:
		await _w(0.5)
	print("K2 yükleme sn ", (Time.get_ticks_msec() - t0) / 1000.0)
	Hud.close_dialog()
	for i in 10:
		if Interiors.inst.inside == "" and not Interiors.inst.busy:
			break
		if Interiors.inst.inside != "" and not Interiors.inst.busy:
			Interiors.inst.exit()
		await _w(1.5)
	Cheats.weather = "açık"
	Hud.visible = false
	main.player.set_physics_process(false)
	main.player.visible = false
	if Game.world and Game.world.env:
		Game.world.env.time_of_day = 0.42
	cam = Camera3D.new()
	cam.far = 4000.0
	cam.fov = 60.0
	get_tree().current_scene.add_child(cam)
	var KB = Game.konoha_bl
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	var tc: Vector2 = KB.talim_c
	var T := Vector3(tc.x, 6.0, tc.y)
	var G := {"k2ev": [], "k2esya": [], "mm_ortu": [], "mm_agac": [], "mm_bordur": [], "mm_diger": [], "flora": [], "eski": [], "arazi": []}
	for g in KB._body_root.find_children("*", "GeometryInstance3D", true, false):
		var t: Node = g
		while t != KB._body_root and not t.has_meta("kb_nm") and t.get_parent() != KB._body_root:
			t = t.get_parent()
		var nm := String(t.get_meta("kb_nm", t.name))
		if g is MultiMeshInstance3D:
			var mn := String(g.multimesh.mesh.resource_name).to_lower() if g.multimesh and g.multimesh.mesh else ""
			if String(g.name).begins_with("K2Y"):
				G["k2esya" if "esya" in String(g.name) else "k2ev"].append(g)
			elif mn.begins_with("gc_"):
				G["mm_ortu"].append(g)
			elif "kerb" in mn:
				G["mm_bordur"].append(g)
			elif g.multimesh and g.multimesh.mesh and g.get_aabb().size.y > 4.0:
				G["mm_agac"].append(g)
			else:
				G["mm_diger"].append(g)
		elif nm.begins_with("flora"):
			G["flora"].append(g)
		elif nm.begins_with("k2"):
			G["k2ev"].append(g)
		elif g.get_aabb().size.x > 300.0:
			G["arazi"].append(g)
		else:
			G["eski"].append(g)
	for k in G:
		print("OLC grup ", k, " ", G[k].size())
	var sun: Array = get_tree().current_scene.find_children("*", "DirectionalLight3D", true, false) + get_tree().root.find_children("*", "DirectionalLight3D", true, false)
	for v in [["avlu", T + Vector3(10, 8, 24), T + Vector3(0, 0, -2)], ["cadde", Vector3(0, 10, 560), Vector3(0, 8, 300)]]:
		main.player.global_position = KB.O + Vector3(v[1].x, KB.h(v[1].x, v[1].z) + 0.5, v[1].z)
		cam.global_position = KB.O + v[1]
		cam.look_at(KB.O + v[2])
		cam.make_current()
		await _w(5.0)
		await _m(v[0] + " HEPSİ")
		var sh := []
		for l in sun:
			sh.append(l.shadow_enabled)
			l.shadow_enabled = false
		await _m(v[0] + " -gölge")
		for i in sun.size():
			sun[i].shadow_enabled = sh[i]
		for k in G:
			for g in G[k]:
				if g.visible:
					g.visible = false
				else:
					g.set_meta("gizli0", true)
			await _m(v[0] + " -" + k)
			for g in G[k]:
				if not g.has_meta("gizli0"):
					g.visible = true
		get_tree().paused = true
		process_mode = Node.PROCESS_MODE_ALWAYS
		await _m(v[0] + " -oyun işlemi (duraklat)")
		get_tree().paused = false
		get_viewport().scaling_3d_scale = 0.5
		await _m(v[0] + " yarım çözünürlük")
		get_viewport().scaling_3d_scale = 1.0
	print("OLC bitti")
	get_tree().quit()
