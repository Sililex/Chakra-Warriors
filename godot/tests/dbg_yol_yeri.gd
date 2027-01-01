extends Node
## Yol karşılaşması kayanın içinde doğuyor mu + takım arkadaşı haritalarda görünüyor mu
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _cek(ad: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("../_tmp/" + ad + ".png")
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "village": "iwa", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "eye": Color(0.3, 0.2, 0.1), "top": Color(0.15, 0.2, 0.35), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.68)}
	await main._start_new_game()
	await _w(2.0)
	Hud.close_dialog()
	var pl = main.player
	if Interiors.inst.inside != "":
		await Interiors.inst.exit()
	await _w(3.0)
	var ids: Array = Friends.all().keys().filter(func(k): return not Friends.all()[k].get("child", false) and String(Friends.all()[k].get("status", "")) == "")
	for id in ids.slice(0, 2):
		print("KAN parti ", id, " ", Friends.set_party(id, true))
	await _w(5.0)
	print("KAN takim ", Friends.takim_yerleri())
	await _cek("takim_hud")
	var mv = load("res://scripts/ui/map_view.gd").new()
	mv.size = Vector2(1500, 900)
	mv.position = Vector2(200, 80)
	Hud.add_child(mv)
	await _w(1.0)
	mv.git(pl.global_position, 1.5)
	await _w(3.0)
	await _cek("takim_harita")
	mv.queue_free()
	var WE = _bul(main, "world_encounters.gd")
	if WE == null: WE = _bul(get_tree().root, "world_encounters.gd")
	var sp = pl.get_world_3d().direct_space_state
	var v = Game.village("iwa")
	var c := Vector2(float(v["x"]), -float(v["y"]))
	pl.set_physics_process(false)
	var n := 0; var kotu := 0; var eski := 0; var eski_n := 0; var ms := 0
	for yon in 4:
		var y := c + Vector2.from_angle(TAU * yon / 4.0 + 0.4) * float(v["r"]) * 1.35
		pl.global_position = Vector3(y.x, Game.ground_height(y.x, y.y) + 1.0, y.y)
		await _w(5.0)
		for i in 30:
			var a := randf() * TAU   # eski seçim: yalnız yükseklik
			var e: Vector3 = pl.global_position + Vector3(sin(a), 0, cos(a)) * randf_range(260.0, 420.0)
			if Game.terrain_height(e.x, e.z) > -0.5:
				eski_n += 1
				eski += int(_icinde(e, sp))
			var t := Time.get_ticks_usec()
			var q: Vector3 = WE._world_spot(pl.global_position)
			ms = maxi(ms, int((Time.get_ticks_usec() - t) / 1000.0))
			n += 1
			if _icinde(q, sp):
				kotu += 1
				print("KAN KOTU ", q)
			await get_tree().process_frame
	print("KAN yeni ", kotu, "/", n, " eski ", eski, "/", eski_n, " en uzun ms ", ms)
	get_tree().quit()
func _icinde(q: Vector3, sp) -> bool:
	var g: float = Game.ground_height(q.x, q.z)
	var r := PhysicsRayQueryParameters3D.create(Vector3(q.x, g + 0.6, q.z), Vector3(q.x, g + 700.0, q.z), 1)
	r.hit_back_faces = true
	var h: Dictionary = sp.intersect_ray(r)
	return not h.is_empty() and not (h["collider"] is CharacterBody3D)
func _bul(n: Node, f: String) -> Node:
	var sc = n.get_script()
	if sc != null and String(sc.resource_path).ends_with(f):
		return n
	for c in n.get_children():
		var r = _bul(c, f)
		if r != null:
			return r
	return null
