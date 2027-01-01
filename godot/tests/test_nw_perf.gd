extends Node
## Yeni dünya FPS ayrıştırma: oyun yüklenir, oyuncu yeni Konoha'nın ortasında şehre bakar; önce kararlı FPS, sonra dünya
## düğümleri tek tek gizlenip FPS farkı ölçülür (hangi sistem pahalı). Satırlar "NP".
var main: Node
var vrid: RID


func _w(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _fps(tag: String, wait := 3.0) -> float:
	await _w(wait)
	var f := 0.0
	var g := 0.0
	var c := 0.0
	for k in 3:
		await _w(0.5)
		f += Engine.get_frames_per_second()
		g += RenderingServer.viewport_get_measured_render_time_gpu(vrid)
		c += RenderingServer.viewport_get_measured_render_time_cpu(vrid)
	print("NP %s FPS %.0f GPU %.1f CPU %.1f süreç %.0f fizik %.0f karakter %d nesne %d üçgen %d" % [tag, f / 3.0, g / 3.0, c / 3.0, Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0, Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0, get_tree().root.find_children("*", "CharacterBody3D", true, false).size(), Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME), int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME))])
	return f / 3.0


func _ready() -> void:
	await get_tree().process_frame
	vrid = get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(vrid, true)
	main.creator_state = {"slot": 95, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "top": Color(0.2, 0.32, 0.22), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.25)}
	main._start_new_game()
	await _w(5.0)
	while main.loading != null:
		await _w(0.5)
	Hud.close_dialog()
	for i in 10:
		if Interiors.inst.inside == "" and not Interiors.inst.busy:
			break
		if Interiors.inst.inside != "" and not Interiors.inst.busy:
			Interiors.inst.exit()
		await _w(1.5)
	var pl = main.player
	var KB = Game.konoha_bl
	var p := Vector3(KB.O.x + KB.WALL_C.x, 0, KB.O.z + KB.WALL_C.y + 300.0)
	p.y = Game.terrain_height(p.x, p.z) + 1.5
	pl.respawn(p)
	pl.yaw = 180.0
	await _fps("ısınma", 10.0)
	await _fps("taban", 6.0)
	get_viewport().get_texture().get_image().save_png("res://../_tmp/nw/perf_taban.png")
	var sun: DirectionalLight3D = null
	for n in get_tree().root.find_children("*", "DirectionalLight3D", true, false):
		if (n as DirectionalLight3D).visible:
			sun = n
	if sun:
		print("NP güneş gölge bölme %d mesafe %.0f" % [sun.directional_shadow_mode, sun.directional_shadow_max_distance])
		sun.shadow_enabled = false
		await _fps("gölge kapalı")
		sun.shadow_enabled = true
	# dünya düğümleri tek tek
	var tops: Array = []
	for n in get_tree().current_scene.get_children():
		if n is Node3D and (n as Node3D).visible and n != pl and not n is StaticBody3D:
			tops.append(n)
	var w0 := get_tree().current_scene.get_node_or_null("World")
	if w0:
		for ch in w0.get_children():
			if ch is Node3D and (ch as Node3D).visible and not ch is StaticBody3D:
				tops.append(ch)
	var base := await _fps("taban2", 2.0)
	# betik dökümü (_tmp/instr.py açıkken): kare başına ms
	Engine.set_meta("pf", {})
	var fr0 := Engine.get_process_frames()
	await _w(4.0)
	var nf := maxi(1, Engine.get_process_frames() - fr0)
	var pf: Dictionary = Engine.get_meta("pf")
	var ks := pf.keys()
	ks.sort_custom(func(a, b): return pf[a] > pf[b])
	for k in ks.slice(0, 25):
		print("NP betik %s %.2f ms/kare" % [k, pf[k] / 1000.0 / nf])
	# süreç dökümü: düğüm başına _process yok; ana sistemler duraklatılarak
	for nm in ["Actors", "actors"]:
		var a := get_tree().current_scene.get_node_or_null(nm)
		if a:
			a.process_mode = Node.PROCESS_MODE_DISABLED
			await _fps("aktörler durdu")
			a.process_mode = Node.PROCESS_MODE_INHERIT
	for n in tops:
		if not is_instance_valid(n) or n == pl or n is Camera3D or (n as Node).is_ancestor_of(pl):
			continue
		(n as Node3D).visible = false
		var f := await _fps("gizli " + String((n as Node).get_path()).substr(0, 90), 1.5)
		(n as Node3D).visible = true
		if f > base + 3.0:
			print("NP  >>> kazanç %.0f : %s" % [f - base, (n as Node).get_path()])
	print("NP bitti")
	get_tree().quit()
