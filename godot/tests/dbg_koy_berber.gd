extends Node
## Berberler gerçek köylerde: kapı + tabela görüntüsü, kapıdan girip odanın kurulması. V=konoha,suna,...
var main: Node

func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout

func _foto(ad: String) -> void:
	for i in 3: await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	im.resize(1280, 720)
	im.save_jpg("res://../_tmp/berber/koy_%s.jpg" % ad, 0.88)

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().create_timer(float(OS.get_environment("SURE")) if OS.has_environment("SURE") else 150.0, true, false, true).timeout.connect(func(): print("KOY bekci: sure doldu"); get_tree().quit())
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "suiton", "village": "konoha", "hair_style": "kısa", "hair": Color(0.3, 0.3, 0.36), "top": Color(0.4, 0.42, 0.46), "skin": Color(0.95, 0.8, 0.68), "eye": Color(0.4, 0.5, 0.6)}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null:
		await _w(0.3)
	await _w(6.0)   # evde uyanma sahnesi bitsin
	Hud.close_dialog()
	if Interiors.inst and Interiors.inst.inside != "":
		await Interiors.inst.exit()
	Game.profile["active_mission"] = {}
	Game.world.env.time_of_day = 0.42
	var pl = main.player
	var hep := []
	for it in Interact.items:
		if String(it.get("room", "")) == "berber":
			hep.append(it)
	var sy := {}
	for it in Interact.items:
		var kk := "%s/%s" % [it.get("vid", it.get("_koy", "-")), it.get("room", it.get("kind", "?"))]
		sy[kk] = int(sy.get(kk, 0)) + 1
	print("KOY DOKUM ", Interact.items.size(), " ", sy)
	var KL = load("res://scripts/world/konoha_bl_link.gd")
	var bs := {}
	for nk in KL._bld: bs[nk] = KL._bld[nk].size()
	print("KOY BLD ", bs, " dolu ev ", KL._home_used.size())
	print("KOY berber kapilari ", hep.size(), " ", hep.map(func(x): return x.get("vid", "?")))
	for vid in OS.get_environment("V").split(",", false):
		var v: Dictionary = Game.village(vid)
		print("KOY ", vid, " basla durmus ", get_tree().paused, " pencere ", Game.ui_open, " oyuncu ", pl.global_position)
		if vid != "konoha":
			pl.respawn(Game.from_map(Vector2(v["x"], v["y"])) + Vector3.UP * 3.0)
			var rec: Dictionary = Game.world.find_child("VillageStream", true, false).request(vid)
			var t0 := Time.get_ticks_msec()
			while not bool(rec.get("done", false)) and Time.get_ticks_msec() - t0 < 60000:
				await _w(0.5)
			print("KOY ", vid, " kuruldu ", rec.get("done", false), " ", Time.get_ticks_msec() - t0, " ms")
		var it: Dictionary = {}
		for k in 6:
			for x in Interact.items:
				if String(x.get("room", "")) == "berber" and Game.to_map(x["pos"]).distance_to(Vector2(v["x"], v["y"])) < float(v["r"]) * 1.2:
					it = x
			if not it.is_empty():
				break
			if k == 0:
				pl.respawn(Game.from_map(Vector2(v["x"], v["y"])) + Vector3.UP * 3.0)
			await _w(0.5)
		if it.is_empty():
			print("KOY ", vid, " BERBER YOK")
			continue
		var p: Vector3 = it["pos"]
		pl.respawn(p + Vector3.UP * 0.6)
		await _w(4.0)
		var tb: Node3D = null
		for n in get_tree().current_scene.find_children("k2_berber_tabela*", "Node3D", true, false):
			if tb == null or n.global_position.distance_to(p) < tb.global_position.distance_to(p):
				tb = n
		print("KOY ", vid, " kapi ", p, " zemin ", snappedf(Game.ground_height(p.x, p.z), 0.01), " tabela ", tb.global_position.distance_to(p) if tb else -1.0, " oyuncu ", pl.global_position)
		var on: Vector3 = tb.global_transform.basis * Vector3(0, 0, 1) if tb else Vector3(0, 0, 1)
		on.y = 0.0
		on = on.normalized()
		var cam := Camera3D.new()
		main.add_child(cam)
		cam.fov = 60.0
		var c := p + on * 11.0 + on.cross(Vector3.UP) * 3.5
		cam.global_position = Vector3(c.x, maxf(p.y, Game.ground_height(c.x, c.z)) + 2.6, c.z)
		cam.look_at(p + Vector3.UP * 1.6)
		cam.current = true
		Hud.visible = false
		await _w(0.6)
		await _foto(vid)
		cam.queue_free()
		pl.cam.current = true
		Hud.visible = true
		await Interiors.inst.enter(it)
		await _w(0.7)
		var odalar := []
		for n in Interiors.inst.find_children("*", "Node3D", true, false):
			if String(n.scene_file_path).contains("k2_int_"): odalar.append(String(n.scene_file_path).get_file())
		print("KOY ", vid, " iceri ", Interiors.inst.inside, " kisi ", Interiors.inst.npcs.size(), " model ", odalar)
		if vid == OS.get_environment("V").split(",")[0]:
			await _foto(vid + "_ic")
		await Interiors.inst.exit()
		await _w(0.5)
		print("KOY ", vid, " cikis kapidan ", snappedf(pl.global_position.distance_to(p), 0.1))
	print("KOY bitti")
	get_tree().quit()
