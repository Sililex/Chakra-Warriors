extends "res://tests/dbg_fps_uc.gd"
## Ana caddede üçgen / kart süresi kimin: kişiler, köy yapıları, bitki sırayla gizlenir; kişilerde ağ başına üçgen dökümü


func _u() -> float:
	return snappedf(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1e6, 0.01)


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.85, 0.3, 0.12), "top": Color(0.9, 0.45, 0.12), "eye": Color(0.2, 0.4, 0.9), "skin": Color(0.96, 0.8, 0.66)}
	await main._start_new_game()
	await get_tree().create_timer(2.0).timeout
	Hud.close_dialog()
	if Interiors.inst and Interiors.inst.inside != "":
		Interiors.inst.exit()
		await get_tree().create_timer(2.0).timeout
	Game.perf_uncap = true
	Cheats.weather = "clear"
	main.world.env.time_of_day = 0.45
	var at: Vector3 = Missions.open_ground(Game.konoha_bl.O + Vector3(0, 0, 330), 6.0)
	at.y = Game.terrain_height(at.x, at.z) + 1.0
	main.player.respawn(at)
	main.player.yaw = 0.0
	await get_tree().create_timer(6.0).timeout
	print("KIM hepsi ", await _olc(1.2), " üçgen ", _u())
	var gun: DirectionalLight3D = null
	for dl in main.find_children("*", "DirectionalLight3D", true, false):
		if dl.visible and dl.shadow_enabled:
			gun = dl
	if gun:
		gun.shadow_enabled = false
		print("KIM güneş gölgesi kapalı ", await _olc(1.2), " üçgen ", _u())
		gun.shadow_enabled = true
	var cam := get_viewport().get_camera_3d()
	var M := main.find_children("*", "CharacterModel", true, false).filter(func(q): return q.is_visible_in_tree())
	var D := {}
	for m in M:
		for mi in m.find_children("*", "MeshInstance3D", true, false):
			if not mi.is_visible_in_tree() or mi.mesh == null:
				continue
			var n := 0
			for s in mi.mesh.get_surface_count():
				if mi.mesh is ArrayMesh:
					n += maxi(mi.mesh.surface_get_array_index_len(s), 0) / 3
			var d: float = cam.global_position.distance_to(m.global_position)
			var k: String = "%s <%d m" % [mi.name if not String(mi.name).begins_with("@") else "adsız", 15 if d < 15 else (40 if d < 40 else 999)]
			var e: Array = D.get(k, [0, 0])
			D[k] = [e[0] + 1, e[1] + n]
	var ks := D.keys()
	ks.sort_custom(func(a, b): return D[a][1] > D[b][1])
	print("KIM kişi ", M.size(), " | ", ", ".join(ks.slice(0, 14).map(func(q): return "%s: %d ağ %.2f M" % [q, D[q][0], D[q][1] / 1e6])))
	for m in M:
		m.visible = false
	print("KIM kişisiz ", await _olc(1.2), " üçgen ", _u())
	for g in [["yapı/köy", "KonohaBL*"], ["manzara", "*anzara*"], ["kalabalık", "*alabalik*"]]:
		var L := main.find_children(g[1], "Node3D", true, false).filter(func(q): return q.is_visible_in_tree())
		for q in L:
			q.visible = false
		print("KIM ", g[0], " da yok (", L.size(), ") ", await _olc(1.0), " üçgen ", _u())
	get_tree().quit()
