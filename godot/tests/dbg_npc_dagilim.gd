extends Node
## Köylüler sokaklara düzgün dağılıyor mu. KOY=konoha,kiri: her köyde birbirinden uzak 3 sokak noktasına gidilir, 9 sn sonra ölçülür:
## kişi, sokağa uzaklık, en kalabalık 12 m, dolu 40 m'lik kare sayısı, suda / yapı içinde kalan. FOTO=1: her noktadan görüntü.
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout

func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.2, 0.2, 0.25), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.15, 0.1)}
	main._start_new_game()
	await _w(4.0)
	while main.loading != null:
		await _w(0.5)
	Hud.close_dialog()
	Game.world.env.time_of_day = 0.45
	var vl = null
	for n in get_tree().root.find_children("*", "Node", true, false):
		if n.get_script() != null and String(n.get_script().resource_path).ends_with("village_life.gd"):
			vl = n
	if vl == null:
		print("ND köy hayatı düğümü yok")
		get_tree().quit()
		return
	await _w(3.0)   # yeni oyun evin içinde başlar (yükleme bittikten biraz sonra girer)
	if vl.interiors.inside != "":
		vl.interiors.abort()
		await _w(0.5)
	print("ND içeride: '%s'" % vl.interiors.inside)
	for id in OS.get_environment("KOY").split(",", false):
		var v: Dictionary = {}
		for q in Game.world_info["villages"]:
			if String(q["id"]) == id:
				v = q
		var c := Vector3(float(v["x"]), 0, -float(v["y"]))
		main.player.respawn(Vector3(c.x, Game.terrain_height(c.x, c.z) + 1.0, c.z))
		await _w(3.0)
		var st: Array = vl._streets(v)
		var sec: Array = []
		for k in 3:   # birbirine en uzak noktalar
			var en = null
			var ed := -1.0
			for q in st:
				var d := 1e9 if sec.is_empty() else INF
				for s in sec:
					d = minf(d, (s as Vector3).distance_to(q))
				if sec.is_empty():
					d = 1e4 - q.distance_to(c)
				if q.distance_to(c) < float(v["r"]) * 0.75 and d > ed:
					ed = d
					en = q
			if en != null:
				sec.append(en)
		print("ND %s sokak noktası %d içeride '%s' oyuncu %s" % [id, st.size(), vl.interiors.inside, main.player.global_position])
		for k in sec.size():
			main.player.respawn((sec[k] as Vector3) + Vector3(0, 1.0, 0))
			await _w(9.0)
			var p: Vector3 = main.player.global_position
			var kisi: Array = []
			for n in get_tree().get_nodes_in_group("talkers"):
				if n is Villager and n.visible and not n.get("interior") and n.global_position.distance_to(p) < 170.0:
					kisi.append(n)
			var uz: Array = []
			var sik := 0
			var kare := {}
			var su := 0
			var ici := 0
			for n in kisi:
				var g: Vector3 = n.global_position
				var e := 1e9
				for q in st:
					e = minf(e, Vector2(q.x - g.x, q.z - g.z).length())
				uz.append(e)
				var y := 0
				for m in kisi:
					if m.global_position.distance_to(g) < 12.0:
						y += 1
				sik = maxi(sik, y)
				kare[Vector2i(floori(g.x / 40.0), floori(g.z / 40.0))] = true
				if g.y < 0.2:
					su += 1
				var ry := PhysicsRayQueryParameters3D.create(g + Vector3(0, 60, 0), g + Vector3(0, 2.4, 0), 1)
				if not get_viewport().world_3d.direct_space_state.intersect_ray(ry).is_empty():
					ici += 1
			uz.sort()
			print("ND %s %d: kişi %d dolu kare %d en kalabalık 12 m %d | sokağa uzaklık orta %.0f en çok %.0f | suda %d çatı altında %d | FPS %d" % [id, k, kisi.size(), kare.size(), sik, uz[uz.size() / 2] if uz.size() else -1.0, uz[-1] if uz.size() else -1.0, su, ici, Engine.get_frames_per_second()])
			if OS.get_environment("FOTO") != "":
				get_viewport().get_texture().get_image().save_jpg("res://../_tmp/discord23/npc_%s_%d.jpg" % [id, k], 0.85)
	print("ND bitti")
	get_tree().quit()
