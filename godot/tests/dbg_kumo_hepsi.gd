extends Node
## KOY'deki BÜTÜN etkileşim noktaları, kişiler, köy olay yerleri ve pano görevlerinin adımları: üstünde durulan zemin var mı, yanına
## varılıyor mu. Ardından Kage'ye rapor akışı, takipçi bırakma, rehine bırakma, ev sofrası, süper zıplama ayarı
var main: Node
var pl

func w(t: float) -> void:
	await get_tree().create_timer(t).timeout

func foto(ad: String) -> void:
	await w(0.8)
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("res://../_tmp/liste30/%s.png" % ad)

func boy(q: Vector3) -> bool:   # insan burada durabilir mi (gövde boşluğu)
	var s := PhysicsShapeQueryParameters3D.new()
	var c := CapsuleShape3D.new()
	c.radius = 0.3
	c.height = 1.5
	s.shape = c
	s.collision_mask = 1
	s.transform = Transform3D(Basis.IDENTITY, q + Vector3.UP * 1.15)
	for h in pl.get_world_3d().direct_space_state.intersect_shape(s, 8):
		if not (h["collider"] is CharacterBody3D):
			return false
	return true

func zemin(q: Vector3) -> float:   # noktanın hemen altındaki gerçek yüzey
	var h = pl.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(q + Vector3.UP * 1.6, q + Vector3.DOWN * 6.0, 1))
	var g: float = Game.ground_height(q.x, q.z)
	return maxf(g if g < q.y + 1.6 else -1e9, float(h["position"].y) if not h.is_empty() else -1e9)

func varilir(p: Vector3, r: float) -> bool:
	for rr in [0.0, r * 0.5, r * 0.9]:
		for i in (1 if rr == 0.0 else 12):
			var q: Vector3 = p + Vector3(cos(TAU * i / 12.0), 0, sin(TAU * i / 12.0)) * rr
			var g: float = zemin(q)
			if absf(g - p.y) < 2.2 and boy(Vector3(q.x, g, q.z)):
				return true
	return false

func _ready() -> void:
	var koy := OS.get_environment("KOY")
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": koy, "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "top": Color(0.2, 0.32, 0.22), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.15, 0.1)}
	main._start_new_game()
	await w(4.0)
	while main.loading != null:
		await w(0.5)
	await w(5.0)
	pl = Game.player
	Hud.close_dialog()
	var I = Interiors.inst
	var h = HomeLife.cur
	if is_instance_valid(h):
		print("SO ev %s W %.2f D %.2f sofra %s kisi %d" % [I.inside, h.W, h.D, h._table(), h.folk.size()])
		h._lay_table()
		for z in I.room.find_children("*", "CharacterBody3D", true, false) + [pl]:
			var qz: Vector3 = z.global_position - I.origin
			print("SO   evde %s x %.2f y %.2f d %.2f duzen %s" % [z.get("display"), qz.x, qz.y, -qz.z, h.st.get(z, {}) if h.st.has(z) else "-"])
		var cam := Camera3D.new()
		main.add_child(cam)
		cam.fov = 70.0
		cam.global_position = I.L(2.9, 2.2, 2.2)
		cam.look_at(I.L(0.0, 0.3, 4.6))
		cam.make_current()
		await foto("ev_" + koy)
		cam.queue_free()
	await I.exit()
	await w(6.0)
	var v: Dictionary = Game.village(koy)
	var mer: Vector3 = Game.from_map(Vector2(v["x"], v["y"]))
	var R: float = 650.0 if koy == "kumo" else float(v["r"])
	var n := 0
	var kotu := 0
	for it in Interact.items:
		if not (it is Dictionary) or it.get("interior", false) or not it.get("pos") is Vector3:
			continue
		var p: Vector3 = it["pos"]
		if Vector2(p.x - mer.x, p.z - mer.z).length() > R:
			continue
		n += 1
		if not varilir(p, float(it.get("r", 2.5))):
			kotu += 1
			print("SO KOTU nokta %s/%s '%s' %s zemin %.1f" % [it.get("kind"), it.get("room", ""), String(it.get("label", it.get("text", ""))).left(40), (p - mer).round(), zemin(p) - p.y])
	print("SO noktalar %d, kotu %d" % [n, kotu])
	n = 0; kotu = 0
	for d in get_tree().get_nodes_in_group("talkers") + get_tree().get_nodes_in_group("fighters"):
		if not (d is Node3D) or d == pl or not d.visible or Vector2(d.global_position.x - mer.x, d.global_position.z - mer.z).length() > R or d.global_position.y > mer.y + 900.0:
			continue
		n += 1
		var p2: Vector3 = d.global_position
		if absf(zemin(p2) - p2.y) > 2.5 or not varilir(p2, 1.5):
			kotu += 1
			print("SO KOTU kisi %s '%s' %s zemin %.1f" % [d.get_script().resource_path.get_file(), str(d.get("display")).left(24), (p2 - mer).round(), zemin(p2) - p2.y])
	print("SO kisiler %d, kotu %d" % [n, kotu])
	n = 0; kotu = 0
	for s in load("res://scripts/world/village_life.gd").sites.get(koy, []):
		if s.get("pos") is Vector3:
			n += 1
			if not varilir(s["pos"], 3.0):
				kotu += 1
				print("SO KOTU olay yeri %s %s" % [s.get("type"), (s["pos"] - mer).round()])
	print("SO olay yerleri %d, kotu %d" % [n, kotu])
	# pano görevleri: köy içine düşen bütün adımlar
	n = 0; kotu = 0
	for lv in [1, 40, 120]:
		Game.profile["level"] = lv
		for k in 5:
			for m in Missions.board_missions(koy, true):
				for s in m.get("steps", []):
					if not s.has("at"):
						continue
					var q: Vector3 = Missions._w(s["at"])
					if Vector2(q.x - mer.x, q.z - mer.z).length() > R:
						continue
					n += 1
					if not varilir(q, maxf(3.0, float(s.get("r", 3.0)) * 0.6)):
						kotu += 1
						print("SO KOTU gorev '%s' adim '%s' %s" % [String(m["title"]).left(30), String(s.get("text", "")).left(40), (q - mer).round()])
						print("SO    at %s zemin %.1f _w %.1f gercek %.1f bos %s" % [s["at"], Game.ground_height(q.x, q.z), q.y, zemin(q + Vector3.UP * 0.0), boy(q)])
						var hh = pl.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(q.x, mer.y + 200.0, q.z), Vector3(q.x, mer.y - 200.0, q.z), 1))
						if not hh.is_empty():
							print("SO    ustten %.1f %s" % [hh["position"].y, hh["collider"].get_path()])
			await get_tree().process_frame
	Game.profile["level"] = 1
	print("SO gorev adimlari %d, kotu %d" % [n, kotu])
	# Kage'ye rapor: hedef nerede, varınca bitiyor mu
	var gm := {"id": "deneme1", "type": "quest", "count": 1, "village": koy, "rank": "C", "title": "Deneme", "step": 0, "steps": [{"kind": "goto", "at": [v["x"], v["y"]], "r": 18.0, "name": "Kage Kulesi", "text": "Kage'ye rapor ver."}]}
	Game.profile["active_mission"] = gm
	Missions._setup(gm)
	await w(1.5)
	var tm: Vector3 = Missions._goto_yeri(gm["steps"][0])
	print("SO sabah antrenmani ", Game.profile.get("waypoint"), " koy ", mer, " varilir ", varilir(LazyFx.g("Exams").find_point(["training"]) if false else Exams.find_point(["training"]), 3.0))
	Game.profile.erase("waypoint")
	Game.profile["track"] = ""
	print("SO rapor hedefi %s varilir %s" % [(tm - mer).round(), varilir(tm, 3.0)])
	pl.respawn(tm + Vector3(0, 0.3, 0))
	await w(2.5)
	print("SO rapor bitti %s, oyuncu hedefe %.1f m" % [Missions.active().is_empty(), pl.global_position.distance_to(tm)])
	for cc in pl.find_children("*", "Camera3D", true, false):
		cc.make_current()
	await foto("rapor_" + koy)
	# makamda rapor
	var g2 := gm.duplicate(true)
	g2["id"] = "deneme2"; g2["step"] = 0
	Hud.close_dialog()
	pl.respawn(Missions.open_ground(pl.global_position + Vector3(60, 0, 0), 30.0))
	Game.profile["active_mission"] = g2
	Missions._setup(g2)
	await w(1.0)
	var once: bool = Missions.active().is_empty()
	I.enter(LazyFx.g("KageSummit").host_door(koy))
	await w(6.0)
	print("SO makamda rapor: once bitti %s, icerde (%s) bitti %s" % [once, I.inside, Missions.active().is_empty()])
	Hud.close_dialog()
	await I.exit()
	await w(3.0)
	# takip eden kişi görev bırakılınca
	var g3 := {"id": "deneme3", "type": "quest", "count": 1, "village": koy, "rank": "C", "title": "Deneme", "step": 0, "steps": [{"kind": "goto", "at": [v["x"] + 3000, v["y"]], "r": 8.0, "name": "Uzak", "text": "x", "followers": true}]}
	Game.profile["active_mission"] = g3
	Missions._setup(g3)
	var nn = Missions._make_npc(Missions._npc("rehine", "Deneme Rehine", "hostage"), pl.global_position + Vector3(3, 0, 0))
	nn.mode = "follow"
	await w(1.0)
	Missions.abandon()
	await w(1.0)
	print("SO takipci birakinca kip ", nn.mode if is_instance_valid(nn) else "yok")
	await w(16.0)
	print("SO takipci 17 sn sonra ", ("gorunur %s, %.0f m" % [nn.visible, nn.global_position.distance_to(pl.global_position)]) if is_instance_valid(nn) else "yok")
	# kaçırılan rehine yolda bırakılır
	var K = LazyFx.g("Kidnap")
	K._take({"name": "Deneme Tutsak", "look": {}, "vid": "", "ninja": false, "level": 5}, pl.global_position + Vector3(2, 0, 0))
	await w(3.0)
	var kn = K.node
	kn.talk()
	await w(0.3)
	print("SO rehine secenekleri ", Hud.last_options.map(func(o): return o["label"]))
	Hud.last_options[0]["cb"].call()
	await w(1.0)
	Hud.close_dialog()
	await w(16.0)
	print("SO rehine birakildi: tasinan bos %s, kisi %s, isaret %s" % [(K.D()["carry"] as Dictionary).is_empty(), "duruyor" if is_instance_valid(kn) else "gitti", Game.profile.get("waypoint")])
	# süper zıplama ayarı
	var MA = LazyFx.g("Mastery")
	for a in [true, false]:
		Game.settings["super_zipla"] = a
		print("SO super zipla ayari %s -> acik %s" % [a, pl._uzun_acik()])
	Game.settings["super_zipla"] = true
	for q in [5.0, 7.0, 10.0, 13.0, 16.0, 30.0]:
		var ff := {"id": "x", "name": "x", "kin": "kardeş", "rank": 2, "pupil_lv": 11.0}
		Aging.set_years(ff, q)
		var F = LazyFx.g("Friends")
		F.all()["x"] = ff
		F.rutbe_onar()
		print("SO kardes yas %d -> %s dahi %s guc %d" % [int(q), F.rank_label(ff), F.dahi(ff), int(ff["pupil_lv"])])
	print("SO bitti")
	Game.delete_slot(96)
	Game.profile = {}
	get_tree().quit()
