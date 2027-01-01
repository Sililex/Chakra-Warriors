extends Node
## Aile hikâyesi köprü görevi: eski kayıttaki yersiz adım düzelir, dört göz çakılır, konuşma adımına geçer. Ayrıca bütün köylerde yer var mı
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _cek(n: String, k: Vector3, h: Vector3) -> void:
	var c := Camera3D.new()
	add_child(c)
	c.fov = 60
	c.global_position = k
	c.look_at(h)
	c.make_current()
	Hud.root.visible = false
	await _w(0.6)
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg("../_tmp/gorev/oyun_%s.jpg" % n, 0.9)
	Hud.root.visible = true
	c.queue_free()
	main.player.cam.make_current()
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "element": "raiton", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.25, 0.4), "pants": Color(0.1, 0.1, 0.12), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.1, 0.1, 0.1)}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	await _w(2.0)
	Hud.close_dialog()
	var pl = main.player
	for v in Game.world_info["villages"]:
		var t0 := Time.get_ticks_msec()
		var k: Array = Missions.kopru_yeri(String(v["id"]))
		print("SO yer %-8s %s uzak=%d sure=%d ms" % [v["id"], k, Vector2(k[0], k[1]).distance_to(Vector2(v["x"], v["y"])) if k.size() else -1, Time.get_ticks_msec() - t0])
	# takılı kayıt: site yok, sayaç 2/... kalmış
	var at = Missions._spot("konoha", 120, 420)
	var npc: Dictionary = Missions._npc("kopru_t", "Köprücü Usta", "elder", "konoha")
	Missions.accept({"title": "Babanın Tuttuğu Köprü", "rank": "D", "village": "konoha", "giver": "Komşu Mektubu", "brief": "x", "steps": [{"kind": "points", "at": at, "n": 0, "n0": 4, "spread": 12, "work": "plank", "label": "[F] Tahta getir ve çak", "text": "Köprünün kırık korkuluklarını onar (4)."}, {"kind": "talk", "at": at, "npc": npc, "text": "Ustayla konuş", "say": "Sağ ol."}]})
	await _w(1.0)
	var m: Dictionary = Missions.active()
	print("SO adim %s" % [m["steps"][0]])
	var W = MissionWork.I()
	var d: Dictionary = W.job_d
	pl.global_position = (d["npc_at"] as Vector3) + Vector3.UP * 1.5
	for i in 60:
		await _w(0.25)
		if pl.grounded and i > 20: break
	var r: Node3D = d["root"]
	await _cek("once", r.to_global(Vector3(-14, 6, 17)), r.to_global(Vector3(0, 0, 0)))
	await _cek("yakin", r.to_global(Vector3(-15.5, 2.6, 0.4)), r.to_global(Vector3(0, 0.4, 0.6)))
	var n := 0
	while int(m["step"]) == 0 and n < 6:
		var L: Array = Interact.items.filter(func(q): return q.get("work", "") == "plank")
		print("SO nokta=%d ilerleme=%s oyuncu y=%.2f" % [L.size(), Missions.st.get("n", -1), pl.global_position.y])
		if L.is_empty(): break
		pl.global_position = L[0]["pos"] + Vector3.UP * 0.3
		await _w(0.6)
		var T := Time.get_ticks_msec()
		if n == 1: get_tree().create_timer(3.4).timeout.connect(func(): get_viewport().get_texture().get_image().save_jpg("../_tmp/gorev/oyun_tasi.jpg", 0.9))
		W.run(L[0])
		while W.busy_run and Time.get_ticks_msec() - T < 25000: await _w(0.2)
		await _w(0.8)
		print("SO cakildi %d sure=%.1f" % [n, (Time.get_ticks_msec() - T) / 1000.0])
		n += 1
	await _cek("sonra", r.to_global(Vector3(-14, 6, 17)), r.to_global(Vector3(0, 0, 0)))
	print("SO adim=%d hedef uzak=%.1f" % [int(m["step"]), Missions.target_marker.distance_to(r.global_position)])
	print("SO BITTI")
	get_tree().quit()
