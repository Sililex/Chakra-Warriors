extends Node
## Kuchiyose salonları: VID=konoha,kumo ... ; kapı binaya bitişik mi, eski kutu kalmış mı, girilebiliyor mu + iki görüntü
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _ready() -> void:
	await get_tree().process_frame
	var vs := OS.get_environment("VID").split(",")
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "skin": Color(0.95, 0.8, 0.7), "village": vs[0], "element": "katon", "hair_style": "s1"}
	main._start_new_game()
	var pl = main.player
	for _i in 60:
		if not main.get("loading"): break
		await _w(0.5)
	Hud.close_dialog()
	while Interiors.inst.busy: await _w(0.2)
	if Interiors.inst.inside != "": await Interiors.inst.exit()
	pl.set("god", true)
	pl.set_physics_process(false)
	Hud.visible = false
	pl.visible = false
	var cam := Camera3D.new()
	cam.fov = 65.0
	cam.far = 3000.0
	add_child(cam)
	cam.current = true
	for vid in vs:
		var v = Game.village(vid)
		var c0: Vector3 = Game.from_map(Vector2(float(v["x"]), float(v["y"])))
		pl.global_position = Vector3(c0.x, Game.ground_height(c0.x, c0.z) + 1.0, c0.z)
		var it = null
		var t0 := Time.get_ticks_msec()
		var son := Vector3.INF
		var sabit := 0
		while Time.get_ticks_msec() - t0 < 30000 and sabit < 6:   # köy kurulup kapı yerine oturana dek
			await _w(0.5)
			var a: Array = Interact.items.filter(func(q): return String(q.get("room", "")) == "contract_hall" and String(q.get("vid", "")) == vid)
			it = a[0] if a.size() > 0 else null
			if it != null:
				sabit = sabit + 1 if it["pos"] == son and Time.get_ticks_msec() - t0 > 6000 else 0
				son = it["pos"]
		if it == null:
			print("SO SORUN %s kapı yok" % vid)
			continue
		main.world.env.time_of_day = 0.42
		var ss = pl.get_world_3d().direct_space_state
		var p: Vector3 = it["pos"]
		pl.global_position = p + Vector3.UP
		await _w(1.2)
		for _i in 20:   # çarpışma yüklensin
			if not ss.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3.UP * 30.0 + (((it["bina"] as Vector3) - p) * 1.0 if it.has("bina") else Vector3.ZERO), p + Vector3.DOWN * 3.0)).is_empty(): break
			await _w(0.4)
		await _w(1.5)
		# en yakın duvar yönü = bina; karşısı = ön
		var en := 9e9
		var yon := Vector3.FORWARD
		for k in 24:
			var d := Vector3(sin(k * TAU / 24.0), 0, cos(k * TAU / 24.0))
			var h: Dictionary = ss.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3.UP * 1.6, p + Vector3.UP * 1.6 + d * 12.0))
			if not h.is_empty() and p.distance_to(h["position"]) < en:
				en = p.distance_to(h["position"])
				yon = d
		if it.has("bina"):
			yon = ((it["bina"] as Vector3) - p) * Vector3(1, 0, 1)
			yon = yon.normalized() if yon.length() > 0.1 else -yon
		var a2: Vector3 = p + Vector3.UP * 1.6
		var bos := 0.0
		for g in [1.0, 2.0, 3.0, 4.0]:
			if ss.intersect_ray(PhysicsRayQueryParameters3D.create(a2, a2 - yon * g)).is_empty(): bos = g
		print("SO %s %s kapı=%s duvar=%.1f m ön açık=%.0f m bina=%s" % ["TAMAM" if en < 5.0 and bos >= 3.0 else "SORUN", vid, Vector3i(p - c0), en, bos, it.has("bina")])
		for s in [0, 1]:
			var yan := yon.cross(Vector3.UP)
			var kp: Vector3 = p - yon * (17.0 if s == 0 else 24.0) + yan * (5.0 if s == 0 else -9.0)
			var kh: Dictionary = ss.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3.UP * 5.0, kp + Vector3.UP * 5.0))
			if not kh.is_empty() and s == 0: kp = p.lerp(Vector3(kh["position"].x, p.y, kh["position"].z), 0.9)
			cam.global_position = Vector3(kp.x, maxf(p.y, Game.ground_height(kp.x, kp.z)) + (4.0 if s == 0 else 15.0), kp.z)
			cam.look_at(p + yon * 4.0 + Vector3.UP * 4.0)
			await _w(0.9)
			get_viewport().get_texture().get_image().save_png("res://../_tmp/kuchi/oyun_%s_%d.png" % [vid, s])
		if OS.get_environment("GIR") != "":
			pl.set_physics_process(true)
			Interiors.inst.enter(it)
			for _i in 30:
				await _w(0.4)
				if Interiors.inst.inside == "contract_hall" and not Interiors.inst.busy: break
			print("SO %s %s içeri girildi: %s" % ["TAMAM" if Interiors.inst.inside == "contract_hall" else "SORUN", vid, Interiors.inst.inside])
			await Interiors.inst.exit()
			pl.set_physics_process(false)
			cam.current = true
	print("SO BITTI")
	get_tree().quit()
