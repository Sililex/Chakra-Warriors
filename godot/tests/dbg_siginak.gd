extends Node
## Kaçak sığınağı görüntü + ölçüm: KOY=konoha. Dışarıdan 5, içeriden 6 açı (_tmp/sinav/sg_oyun/), FPS, kapıdan gerçek giriş / çıkış.
var main: Node
var cam: Camera3D


func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout


func _cek(ad: String, k: Vector3, h: Vector3) -> void:
	cam.global_position = k
	cam.look_at(h)
	cam.make_current()
	await _w(1.6)
	var n0 := Engine.get_frames_drawn()
	var t0 := Time.get_ticks_usec()
	await _w(1.5)
	var fps := (Engine.get_frames_drawn() - n0) * 1e6 / float(Time.get_ticks_usec() - t0)
	await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	im.resize(1280, 720, Image.INTERPOLATE_BILINEAR)
	im.save_jpg("D:/Naruto 3D Game/_tmp/sinav/sg_oyun/%s.jpg" % ad, 0.88)
	print("SG %s fps=%.0f" % [ad, fps])


func _ready() -> void:
	DirAccess.make_dir_recursive_absolute("D:/Naruto 3D Game/_tmp/sinav/sg_oyun")
	await get_tree().process_frame
	var koy := OS.get_environment("KOY") if OS.get_environment("KOY") != "" else "konoha"
	main.creator_state = {"slot": 96, "name": "Kacak", "gender": "m", "clan": "none", "village": koy, "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1),
		"top": Color(0.2, 0.2, 0.25), "pants": Color(0.15, 0.15, 0.2), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	await main._start_new_game()
	while main.loading != null:
		await _w(0.3)
	await _w(2.0)
	Hud.close_dialog()
	if Interiors.inst and Interiors.inst.inside != "":
		await Interiors.inst.exit()
		await _w(1.0)
	WorldDay.auto = false
	main.world.env.time_of_day = 0.42
	Cheats.weather = "clear"
	Game.profile["level"] = 60
	var t1 := Time.get_ticks_msec()
	Orgs.flags()["rogue"] = true
	Orgs.flags()["rogue_from"] = koy
	var at := Orgs.hideout_pos()
	print("SG yer=%s seçim=%d ms köye=%d m" % [at.round(), Time.get_ticks_msec() - t1, int(Game.from_map(Vector2(Game.village(koy)["x"], Game.village(koy)["y"])).distance_to(at))])
	main.player.respawn(at + Vector3(0, 0.6, 14))
	await _w(1.0)
	Orgs._ensure_hideout()
	await _w(1.0)
	var t0 := Time.get_ticks_msec()
	while not load("res://scripts/world/parsel.gd").ben.hazir(260.0) and Time.get_ticks_msec() - t0 < 30000:
		await _w(0.3)
	await _w(2.0)
	Hud.close_dialog()
	cam = Camera3D.new()
	cam.fov = 62.0
	cam.far = 9000.0
	main.add_child(cam)
	Hud.visible = false
	var n: Node3D = Orgs._hideout_node
	if n == null:
		print("SG HATA sığınak kurulmadı")
		get_tree().quit()
		return
	var m := n.global_position
	var fz := n.global_transform.basis.z.normalized()
	var fx := n.global_transform.basis.x.normalized()
	main.player.respawn(m + fz * 5.0 + Vector3.UP * 0.6)
	for v in [["dis_on", fz * 27.0 + fx * -7.0 + Vector3.UP * 6.0, Vector3.UP * 8.0], ["dis_yakin", fz * 12.0 + fx * 2.5 + Vector3.UP * 2.4, Vector3.UP * 4.0],
		["dis_sag", fz * 14.0 + fx * 34.0 + Vector3.UP * 11.0, Vector3.UP * 8.0], ["dis_arka", fz * -44.0 + fx * 14.0 + Vector3.UP * 14.0, Vector3.UP * 8.0], ["dis_uzak", fz * 175.0 + fx * 30.0 + Vector3.UP * 26.0, Vector3.UP * 10.0]]:
		var k: Vector3 = m + v[1]
		k.y = maxf(k.y, Game.ground_height(k.x, k.z) + 1.8)
		await _cek(v[0], k, m + v[2])
	Hud.visible = true
	var y := Interact.nearest(main.player.global_position)
	print("SG kapı yazısı: ", y.get("label", "YOK"))
	Progress.interact(y)
	await _w(5.0)
	print("SG içeride: ", Interiors.inst.inside)
	Hud.visible = false
	var o: Vector3 = Interiors.inst.origin
	var L := func(x: float, yy: float, d: float) -> Vector3: return o + Vector3(x, yy, -d)
	for v in [["ic_giris", [0, 2.4, 8.6], [0, 4, 40]], ["ic_ates", [7.5, 3.2, 14.5], [-6, 2.6, 32]], ["ic_pazar", [-4.6, 2.2, 22.6], [-11, 1.3, 14.5]], ["ic_simsar", [0, 2.6, 37.5], [0, 4.4, 50]],
		["ic_ranza", [2.5, 2.4, 13], [13, 1.6, 22]], ["ic_geri", [3, 6.2, 43], [-2, 2, 10]]]:
		await _cek(v[0], L.call(v[1][0], v[1][1], v[1][2]), L.call(v[2][0], v[2][1], v[2][2]))
	print("SG etkileşim: ", Interact.items.filter(func(it): return it.get("interior", false)).map(func(it): return it["kind"]))
	await Interiors.inst.exit()
	await _w(1.0)
	print("SG dışarı çıkış: ", main.player.global_position.round(), " kapıya ", snappedf(main.player.global_position.distance_to(m), 0.1), " m")
	Game.delete_slot(96)
	Game.profile = {}
	get_tree().quit()
