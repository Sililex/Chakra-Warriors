extends Node
## Köylerin talim sahaları gerçek dünyada: kuruldu mu, zemin düz mü, üç kukla yerinde mi, etkileşim var mı, kuklaya vurulunca can düşüyor mu; görüntü.
## V=kusa,oto,... KARE=2 (köy başına görüntü sayısı)
var main: Node

func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout

func _foto(ad: String, k: Vector3, h: Vector3) -> void:
	var c := Camera3D.new()
	add_child(c)
	c.fov = 62.0
	c.far = 6000.0
	c.look_at_from_position(k, h)
	c.make_current()
	await _w(0.7)
	for i in 3:
		await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	im.resize(1280, 720)
	im.save_jpg("res://../_tmp/tokumu/talim_%s.jpg" % ad, 0.9)
	c.queue_free()

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "suiton", "village": "konoha", "hair_style": "kısa", "hair": Color(0.3, 0.3, 0.36), "top": Color(0.4, 0.42, 0.46), "skin": Color(0.95, 0.8, 0.68), "eye": Color(0.4, 0.5, 0.6)}
	main._start_new_game()
	await _w(1.0)
	while main.loading != null:
		await _w(0.3)
	await _w(3.0)
	Hud.close_dialog()
	if Interiors.inst and Interiors.inst.inside != "":
		await Interiors.inst.exit()
	Game.world.env.time_of_day = 0.42
	var pl = main.player
	Hud.visible = false
	for vid in OS.get_environment("V").split(",", false):
		var v: Dictionary = Game.village(vid)
		pl.respawn(Game.from_map(Vector2(v["x"], v["y"])) + Vector3.UP * 3.0)
		var rec: Dictionary = Game.world.find_child("VillageStream", true, false).request(vid)
		var t0 := Time.get_ticks_msec()
		while not bool(rec.get("done", false)) and Time.get_ticks_msec() - t0 < 60000:
			await _w(0.4)
		var o: Vector3 = Exams.find_point(["training"], vid)
		var etk: Dictionary = {}
		for it in Interact.items:
			if String(it.get("kind", "")) == "training" and (it["pos"] as Vector3).distance_to(o) < 30.0:
				etk = it
		var m := o - Vector3(0, 0, 12.0)   # etkileşim noktası sahanın 12 m önünde
		m.y = Game.terrain_height(m.x, m.z)
		pl.respawn(m + Vector3(2.0, 0.6, 14.0))
		await _w(1.5)
		var en := 99.0
		var ust := -99.0
		for i in 24:
			for r in [8.0, 15.0, 20.0]:
				var y := Game.terrain_height(m.x + sin(i * TAU / 24.0) * r, m.z + cos(i * TAU / 24.0) * r) - m.y
				en = minf(en, y)
				ust = maxf(ust, y)
		var ku: Array = []
		for n in get_tree().get_nodes_in_group("fighters"):
			if n is TrainingDummy and n.global_position.distance_to(m) < 24.0:
				ku.append(n)
		var can := "-"
		if not ku.is_empty():
			var a: float = ku[0].hp
			ku[0].take_hit({"damage": 20.0, "dmg": 20.0, "from": pl, "src": pl, "dir": Vector3.FORWARD, "pos": ku[0].global_position})
			await _w(0.2)
			can = "%.0f→%.0f" % [a, ku[0].hp]
		print("TL %s kuruldu %s (%d ms) nokta %s etkileşim %s kukla %d %s can %s zemin farkı %.2f..%.2f" % [vid, rec.get("done", false), Time.get_ticks_msec() - t0, o.round(), not etk.is_empty(), ku.size(), ku.map(func(k): return (k.global_position - m).snapped(Vector3.ONE * 0.1)), can, en, ust])
		await _foto(vid + "_on", m + Vector3(-6.0, 7.5, 30.0), m + Vector3(0, 1.5, -3.0))
		if OS.get_environment("KARE") != "1":
			await _foto(vid + "_ust", m + Vector3(38.0, 30.0, 34.0), m + Vector3(0, 0, -2.0))
	print("TL BITTI")
	get_tree().quit()
