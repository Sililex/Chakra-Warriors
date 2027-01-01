extends Node
## Bina içi FPS (sınırsız, 2560x1440): sokak ile Konoha'nın her tür odası; en yavaş odada neyin yediği (gizleyerek).
var main: Node
func _w(t: float) -> void: await get_tree().create_timer(t, true, false, true).timeout
func _olc(sn := 1.5) -> Array:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	await get_tree().process_frame
	var L := []
	var t0 := Time.get_ticks_usec()
	var s := t0
	while Time.get_ticks_usec() - t0 < sn * 1e6:
		await get_tree().process_frame
		var n := Time.get_ticks_usec()
		L.append((n - s) / 1000.0)
		s = n
	var top := 0.0
	for x in L: top += x
	L.sort()
	return [int(1000.0 * L.size() / top), int(1000.0 / L[int(L.size() * 0.98)])]
func _bilgi() -> String:
	var rv := get_viewport().get_viewport_rid()
	return "KART %.1f HAZIRLIK %.1f isleme %.1f fizik %.1f cizim %d ucgen %.2fM isik %d" % [RenderingServer.viewport_get_measured_render_time_gpu(rv), RenderingServer.viewport_get_measured_render_time_cpu(rv) + RenderingServer.get_frame_setup_time_cpu(), Performance.get_monitor(Performance.TIME_PROCESS) * 1000, Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000, Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1e6, Interiors.inst.room.find_children("*", "Light3D", true, false).size() if Interiors.inst.room else 0]
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.3, 0.2, 0.12), "top": Color(0.15, 0.2, 0.33), "top2": Color(0.15, 0.15, 0.17), "pants": Color(0.15, 0.15, 0.17), "top_style": "ceket", "pants_style": "ninja", "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.25, 0.45, 0.8)}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	Hud.close_dialog()
	Engine.max_fps = 0
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Game.perf_uncap = true
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	await _w(5.0)
	var I = Interiors.inst
	print("IF pencere ", get_viewport().size, " oda ", I.inside, " fps ", await _olc(), " ", _bilgi())
	for i in 40:
		if I.inside == "" and not I.busy: break
		if not I.busy: I.exit()
		await _w(0.3)
	await _w(4.0)
	print("IF sokak fps ", await _olc(), " ", _bilgi())
	var gor := {}
	var kot := [999, null]
	for it in Interact.items.duplicate():
		var od := String(it.get("room", ""))
		if od == "" or it.get("interior", false) or gor.has(od) or not od in ["home_player", "academy"]: continue
		if Vector2(it["pos"].x - main.player.global_position.x, it["pos"].z - main.player.global_position.z).length() > 1600.0: continue
		gor[od] = true
		main.player.global_position = it.get("out", it["pos"]) + Vector3(0, 0.5, 0)
		await I.enter(it)
		await _w(2.0)
		if I.inside == "": continue
		var r := await _olc()
		for k in 3: await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg("res://../_tmp/if_%s_%s.jpg" % [od, "eski" if OS.get_environment("IF_ESKI") != "" else "yeni"], 0.9)
		print("IF oda %s fps %s golgeli %d %s" % [od, r, I.room.find_children("*", "Light3D", true, false).filter(func(l): return l.shadow_enabled).size(), _bilgi()])
		for ad in []:
			var geri := []
			if ad == "gunes_golge":
				for l in get_tree().root.find_children("*", "DirectionalLight3D", true, false):
					if l.shadow_enabled: geri.append([l, "shadow_enabled", true]); l.shadow_enabled = false
			elif ad == "lamba_golge":
				for l in I.room.find_children("*", "Light3D", true, false):
					if l.shadow_enabled: geri.append([l, "shadow_enabled", true]); l.shadow_enabled = false
			elif ad == "oda_agi":
				for l in I.room.find_children("*", "MeshInstance3D", true, false):
					if l.visible: geri.append([l, "visible", true]); l.visible = false
			else:
				for c in get_tree().root.find_children("*", "CharacterModel", true, false):
					if ad == "kisiler":
						if c.visible: geri.append([c, "visible", true]); c.visible = false
					else:
						for g in c.find_children("*", "GeometryInstance3D", true, false):
							if g.cast_shadow != 0: geri.append([g, "cast_shadow", g.cast_shadow]); g.cast_shadow = 0
			await _w(0.5)
			print("IF   yok: ", ad, " ", geri.size(), " ", await _olc(0.6), " ", _bilgi())
			for g in geri:
				if is_instance_valid(g[0]): g[0].set(g[1], g[2])
		if r[0] < kot[0]: kot = [r[0], it]
		await I.exit()
		await _w(0.4)
	print("IF BITTI")
	get_tree().quit()
	return
	main.player.global_position = kot[1].get("out", kot[1]["pos"]) + Vector3(0, 0.5, 0)
	await I.enter(kot[1])
	await _w(2.0)
	print("IF EN YAVAS ", kot[1]["room"], " ", await _olc(1.0))
	_dok()
	for ad in ["dunya", "isik", "golge", "kisiler", "hud"]:
		var geri := []
		match ad:
			"dunya":
				if Game.world.visible: Game.world.visible = false; geri.append([Game.world, "visible", true])
			"isik":
				for l in I.room.find_children("*", "Light3D", true, false):
					if l.visible: l.visible = false; geri.append([l, "visible", true])
			"golge":
				for l in get_tree().root.find_children("*", "Light3D", true, false):
					if l.shadow_enabled: l.shadow_enabled = false; geri.append([l, "shadow_enabled", true])
			"kisiler":
				for c in get_tree().root.find_children("*", "CharacterModel", true, false):
					if c.visible: c.visible = false; geri.append([c, "visible", true])
			"hud": Hud.show_game_hud(false)
		await _w(0.4)
		print("IF   gizli ", ad, " ", await _olc(1.0), " ", _bilgi())
		for g in geri:
			if is_instance_valid(g[0]): g[0].set(g[1], g[2])
		if ad == "hud": Hud.show_game_hud(true)
	print("IF BITTI")
	get_tree().quit()

func _dok() -> void:
	## kamerada olabilecek ağlar: üçgeni kaynağa göre topla (oda / kişiler / dünya)
	var T := {}
	var isk := {}
	for g in get_tree().root.find_children("*", "GeometryInstance3D", true, false):
		if not g.is_visible_in_tree(): continue
		var c := get_viewport().get_camera_3d()
		if g.global_position.distance_to(c.global_position) > 60.0: continue
		var m: Mesh = g.mesh if g is MeshInstance3D else (g.multimesh.mesh if g is MultiMeshInstance3D and g.multimesh else null)
		if m == null: continue
		var u := 0
		for i in m.get_surface_count():
			u += (m.surface_get_array_index_len(i) if m is ArrayMesh and m.surface_get_array_index_len(i) > 0 else (m.surface_get_array_len(i) if m is ArrayMesh else 100)) / 3
		if g is MultiMeshInstance3D: u *= g.multimesh.instance_count
		var q: Node = g
		var kim := "diger"
		while q != null:
			if q is CharacterModel: kim = "kisi " + str(q.get_parent().name).left(14) + str(q.get_instance_id() % 1000); break
			if q == Interiors.inst.room: kim = "oda " + String(g.name).left(22); break
			q = q.get_parent()
		if not T.has(kim): T[kim] = [0, 0]
		T[kim][0] += u; T[kim][1] += 1
	var K := T.keys()
	K.sort_custom(func(a, b): return T[a][0] > T[b][0])
	for k in K.slice(0, 14): print("IF     ", k, " ucgen ", T[k][0], " parca ", T[k][1])
