extends Node
## "Kurbağanın Gözü" (Kurbağa Bilgesi sınavı): tapınak, kayıp kurbağalar ve avcı ini kayada / suda / yamaçta mı; N deneme
var main: Node
var LP
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _cek(ad: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("D:/Naruto 3D Game/_tmp/liste30/%s.png" % ad)
func _git(q: Vector3) -> void:
	q.y = Game.ground_height(q.x, q.z) + 0.4
	main.player.respawn(q)
	main.player.hp = main.player.max_hp
func _durum(q: Vector3) -> String:
	var sp = main.world.get_world_3d().direct_space_state
	var gh: float = Game.ground_height(q.x, q.z)
	var h: Array = []
	if Game.water_level(q.x, q.z, gh) > gh + 0.25: h.append("SU")
	if load("res://scripts/world/parsel.gd").engel(q.x, q.z): h.append("KAYA/AGAC-verisi")
	var up = sp.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(q.x, gh + 60, q.z), Vector3(q.x, gh + 0.2, q.z), 1))
	if not up.is_empty() and float(up["position"].y) > gh + 1.0: h.append("USTU-KATI(%.1f %s)" % [up["position"].y - gh, up["collider"].name])
	var eg := maxf(absf(Game.terrain_height(q.x + 3, q.z) - Game.terrain_height(q.x - 3, q.z)), absf(Game.terrain_height(q.x, q.z + 3) - Game.terrain_height(q.x, q.z - 3)))
	if eg > 4.5: h.append("YAMAC(%.1f)" % eg)
	if q.y < gh - 0.6 or q.y > gh + 3.0: h.append("YUKSEKLIK(%.1f)" % (q.y - gh))
	return "temiz" if h.is_empty() else ",".join(h)
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.2, 0.2, 0.3), "bottom": Color(0.1, 0.15, 0.3), "skin": Color(0.9, 0.75, 0.6), "eye": Color(0.2, 0.2, 0.2), "age": "adult"}
	main._start_new_game()
	await _w(6.0)
	while main.loading != null:
		await _w(0.5)
	Hud.close_dialog()
	for i in 30:
		if Interiors.inst and Interiors.inst.inside != "" and not Interiors.inst.busy: break
		await _w(0.2)
	Interiors.inst.abort()
	await _w(1.0)
	main.world.env.time_of_day = 0.42
	LP = LegendPaths
	Game.profile["level"] = 60
	var at: Array = LP.lairs["gama"]
	var t0: Vector3 = Game.from_map(Vector2(at[0], at[1]))
	_git(t0)
	await _w(9.0)
	t0.y = Game.ground_height(t0.x, t0.z)
	print("SO TAPINAK harita=%s durum=%s oyuncu=%s" % [at, _durum(t0), _durum(main.player.global_position)])
	await _cek("kg_tapinak")
	var kot := 0; var ink := 0; var ni := 0
	for tur in 10:
		seed(100 + tur * 7)
		Missions.accept(LP._quest("gama", "trial", ""))
		var c: Vector3 = Missions.target_marker
		_git(c)
		await _w(3.5)
		var ps: Array = []
		for it in Interact.items:
			if it.has("qkey"): ps.append(it["pos"])
		for n in Missions.step_nodes:
			if is_instance_valid(n) and n is Pickup: ps.append(n.global_position)
		var ds: Array = ps.map(func(q): return _durum(q))
		var k: Array = ds.filter(func(d): return d != "temiz")
		kot += k.size(); ni += ps.size()
		if tur == 0: await _cek("kg_kurbaga")
		var m = Missions.active()
		m["step"] = 1
		Missions._begin_step()
		var u: Vector3 = Missions.target_marker
		_git(u + Vector3(0, 0, 14))
		await _w(3.5)
		var ag = Interact.items.filter(func(i): return String(i.get("room", "")).begins_with("lair") and (i["pos"] as Vector3).distance_to(u) < 40.0)
		var d1 := "GIRIS YOK"
		if not ag.is_empty():
			var o: Vector3 = ag[0]["out"]
			var yon: Vector3 = (o - u); yon.y = 0; yon = yon.normalized()
			var l: Array = []
			for mt in [3.0, 6.0, 10.0]:   # kapının önündeki yol
				var qq: Vector3 = u + yon * mt
				qq.y = Game.ground_height(qq.x, qq.z)
				var dd := _durum(qq)
				if dd != "temiz": l.append("%dm:%s" % [int(mt), dd])
			var fark: float = Game.ground_height(u.x + yon.x * 8, u.z + yon.z * 8) - Game.ground_height(u.x, u.z)
			if absf(fark) > 3.0: l.append("ONU %.1f m" % fark)
			var mrk := _durum(u)
			if "SU" in mrk or "veri" in mrk or "YAMAC" in mrk: l.append("merkez:" + mrk)
			d1 = "temiz" if l.is_empty() else " ".join(l)
		if d1 != "temiz": ink += 1
		print("SO TUR %d uzaklik=%.0f kurbaga=%d kotu=%s | in giris=%s | in merkezi=%s | tapinaga %.0f m" % [tur, main.player.global_position.distance_to(u), ps.size(), k, d1, _durum(u), u.distance_to(t0)])
		if tur < 2 or d1 != "temiz":
			var cam := Camera3D.new()
			main.add_child(cam)
			cam.global_position = u + Vector3(9, 9, 22)
			cam.look_at(u + Vector3.UP * 2)
			cam.current = true
			await _w(0.5)
			await _cek("kg_in_%d" % tur)
			main.player.cam.current = true
			cam.queue_free()
		Missions.fail("deneme")
		await _w(0.3)
	print("SO TOPLAM kurbaga=%d kotu=%d | in=10 kotu=%d" % [ni, kot, ink])
	Game.delete_slot(96); Game.profile = {}
	get_tree().quit()
