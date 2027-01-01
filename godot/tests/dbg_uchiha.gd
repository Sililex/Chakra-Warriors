extends Node
## Uchiha mahallesi: her kapıdan ışın geçiyor mu (neye çarpıyor), kapıların ve mahallenin görüntüsü. BAKE_ANY= (taze köy)
var main: Node
var cam: Camera3D
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _foto(ad: String, a: Vector3, b: Vector3) -> void:
	cam.global_position = a; cam.look_at(b); cam.current = true
	await _w(0.35)
	await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	im.resize(1280, 720); im.save_jpg("D:/Naruto 3D Game/_tmp/tokumu/uch_%s.jpg" % ad, 0.88)
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "uchiha", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12)}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	await _w(1.0)
	Hud.close_dialog()
	if Interiors.inst.inside != "": await Interiors.inst.exit()
	Hud.visible = false
	cam = Camera3D.new(); cam.far = 6000.0; get_tree().current_scene.add_child(cam)
	var KB = load("res://scripts/world/konoha_bl.gd")
	var kb = null
	for n in get_tree().root.find_children("*", "Node", true, false):
		if n.get_script() == KB: kb = n; break
	if kb == null: kb = KB
	var O: Vector3 = kb.O
	var pl = Game.player
	if OS.get_environment("SUR") != "":
		await _sur(kb, O, pl)
	if OS.get_environment("SUR") == "yalniz":
		print("UC BITTI"); get_tree().quit(); return
	var yer: Array = []
	for c in kb.BR:
		var z := float(c[0])
		if z > kb.UZ0 + 10.0 and z < kb.UZ1 - 10.0:
			yer.append(["bati%d" % int(z), Vector2(kb.river_x(z) + kb.UW, z), Vector2(1, 0)])
	yer.append(["guney", Vector2(kb.river_x(kb.UZ1) + 116.5, kb.UZ1), Vector2(0, -1)])
	var sp := pl.get_world_3d().direct_space_state as PhysicsDirectSpaceState3D
	for y in yer:
		var c: Vector2 = y[1]; var d: Vector2 = y[2]
		var g := Vector3(O.x + c.x, 0, O.z + c.y)
		pl.global_position = Vector3(g.x + d.x * 6.0, Game.ground_height(g.x + d.x * 6.0, g.z + d.y * 6.0) + 0.5, g.z + d.y * 6.0)
		Interiors.inst._prev[pl.get_instance_id()] = pl.global_position; Interiors.inst._safe[pl.get_instance_id()] = pl.global_position
		await _w(2.2)
		var gy := Game.ground_height(g.x, g.z)
		for yan: float in [-2.5, -1.2, 0.0, 1.2, 2.5]:
			var l: Vector3 = Vector3(-d.y, 0, d.x) * yan
			for hy: float in [0.6, 1.4]:
				var a: Vector3 = Vector3(g.x - d.x * 9.0, gy + hy, g.z - d.y * 9.0) + l
				var b: Vector3 = Vector3(g.x + d.x * 9.0, gy + hy, g.z + d.y * 9.0) + l
				var q := PhysicsRayQueryParameters3D.create(a, b, 1); q.exclude = [pl.get_rid()]
				var h := sp.intersect_ray(q)
				if not h.is_empty(): print("UC %s yan %.1f yük %.1f ÇARPTI %.1f m: %s / %s" % [y[0], yan, hy, a.distance_to(h["position"]), h["collider"].name, h["collider"].get_parent().name])
				elif hy < 1.0: print("UC %s yan %.1f açık" % [y[0], yan])
		await _foto(y[0] + "_dis", Vector3(g.x - d.x * 15.0, gy + 3.2, g.z - d.y * 15.0), g + Vector3(0, gy + 1.8, 0))
		await _foto(y[0] + "_ic", Vector3(g.x + d.x * 15.0, gy + 3.2, g.z + d.y * 15.0), g + Vector3(0, gy + 1.8, 0))
		await _foto(y[0] + "_ust", Vector3(g.x + d.x * 22.0 + 6.0, gy + 26.0, g.z + d.y * 22.0 + 6.0), g + Vector3(0, gy, 0))
	for i in 5:
		var z := lerpf(kb.UZ0 + 40.0, kb.UZ1 - 40.0, i / 4.0)
		var x: float = kb.river_x(z) + 118.0
		var g := Vector3(O.x + x, Game.ground_height(O.x + x, O.z + z), O.z + z)
		pl.global_position = g + Vector3(0, 0.5, 0)
		Interiors.inst._prev[pl.get_instance_id()] = pl.global_position; Interiors.inst._safe[pl.get_instance_id()] = pl.global_position
		await _w(1.2)
		await _foto("kus%d" % i, g + Vector3(-70, 75, 70), g)
	print("UC BITTI")
	Game.delete_slot(96)
	get_tree().quit()
func _sur(kb, O: Vector3, pl) -> void:
	var c: Vector2 = kb.WALL_C + Vector2(0, kb.WALL_R)
	var g := Vector3(O.x + c.x, 0, O.z + c.y)
	pl.global_position = Vector3(g.x + 3.0, Game.ground_height(g.x + 3.0, g.z + 30.0) + 0.5, g.z + 30.0)
	Interiors.inst._prev[pl.get_instance_id()] = pl.global_position; Interiors.inst._safe[pl.get_instance_id()] = pl.global_position
	await _w(3.0)
	var gy := Game.ground_height(g.x, g.z)
	var sp := pl.get_world_3d().direct_space_state as PhysicsDirectSpaceState3D
	for yan: float in [-7.0, -4.0, 0.0, 4.0, 7.0]:
		for hy: float in [0.7, 1.6, 4.0]:
			var q := PhysicsRayQueryParameters3D.create(Vector3(g.x + yan, gy + hy, g.z + 22.0), Vector3(g.x + yan, gy + hy, g.z - 22.0), 1); q.exclude = [pl.get_rid()]
			var h := sp.intersect_ray(q)
			print("UC kapı yan %.1f yük %.1f: %s" % [yan, hy, "açık" if h.is_empty() else "ÇARPTI %s %s" % [h["position"] - g, h["collider"].get_path()]])
	for z: float in [-26.0, -20.0, -17.0, -14.0, -10.0, 0.0, 10.0, 12.0, 14.0, 17.0, 20.0, 24.0, 28.0, 34.0]:   # basamaklı eşik zemine oturuyor mu
		var s := "UC zemin z %+.0f:" % z
		for x: float in [-13.0, -8.0, 0.0, 8.0, 13.0]:
			var q2 := PhysicsRayQueryParameters3D.create(Vector3(g.x + x, gy + 3.0, g.z + z), Vector3(g.x + x, gy - 8.0, g.z + z), 1); q2.exclude = [pl.get_rid()]
			var h2 := sp.intersect_ray(q2)
			s += "  %.2f/%.2f" % [(h2["position"].y - gy) if not h2.is_empty() else -99.0, Game.ground_height(g.x + x, g.z + z) - gy]
		print(s)
	for f in [["es_dis", Vector3(9, 5.5, 34), Vector3(0, 0.5, 8)], ["es_insan", Vector3(2, 1.8, 27), Vector3(0, 2.2, 0)], ["es_ic", Vector3(-8, 5.5, -32), Vector3(0, 0.5, -6)], ["es_yan", Vector3(26, 7, 17), Vector3(0, 0, 13)]]:
		await _foto("sur_" + f[0], g + Vector3(0, gy, 0) + f[1], g + Vector3(0, gy, 0) + f[2])
	if OS.get_environment("SUR") == "yalniz" and OS.get_environment("ESIK") == "1":
		return
	var ucu := acos(clampf((kb.CLIFF_Z - 6.0 - kb.WALL_C.y) / kb.WALL_R, -1.0, 1.0))
	var yon := func(a: float, r: float, y: float) -> Vector3: return Vector3(O.x + kb.WALL_C.x + sin(a) * r, gy + y, O.z + kb.WALL_C.y + cos(a) * r)
	for f in [["dogu", yon.call(0.10, 890.0, 26.0), yon.call(0.24, 800.0, 6.0)], ["bati", yon.call(-0.08, 900.0, 40.0), yon.call(-0.36, 800.0, 6.0)], ["yuksek", yon.call(0.0, 1130.0, 170.0), yon.call(0.0, 760.0, 0.0)],
			["uc_dogu", yon.call(ucu - 0.09, 880.0, 40.0), yon.call(ucu, 800.0, 12.0)], ["uc_bati", yon.call(-ucu + 0.09, 880.0, 40.0), yon.call(-ucu, 800.0, 12.0)], ["uc_ic", yon.call(ucu - 0.07, 700.0, 40.0), yon.call(ucu, 800.0, 8.0)]]:
		pl.global_position = Vector3(f[1].x, Game.ground_height(f[1].x, f[1].z) + 0.5, f[1].z)
		Interiors.inst._prev[pl.get_instance_id()] = pl.global_position; Interiors.inst._safe[pl.get_instance_id()] = pl.global_position
		await _w(1.6)
		await _foto("sur_" + String(f[0]), f[1], f[2])
	pl.global_position = Vector3(g.x + 3.0, Game.ground_height(g.x + 3.0, g.z + 30.0) + 0.5, g.z + 30.0)
	await _w(1.6)
	for f in [["hedef", Vector3(0, 27, 78), Vector3(0, 9, 0)], ["on", Vector3(0, 4, 52), Vector3(0, 11, 0)], ["insan", Vector3(5, 1.9, 24), Vector3(-1, 9, 0)], ["ic", Vector3(0, 5, -42), Vector3(0, 9, 0)], ["yan", Vector3(85, 16, 62), Vector3(45, 9, -4)], ["tepe", Vector3(120, 95, 150), Vector3(20, 0, -20)]]:
		await _foto("sur_" + f[0], g + Vector3(0, gy, 0) + f[1], g + Vector3(0, gy, 0) + f[2])
