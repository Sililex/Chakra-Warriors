extends Node
## Kapı vadisi: görüntü + FPS. KV: virgüllü görünüm adları
var main: Node
var cam: Camera3D
const V := {   # köy merkezine göre yerel (x doğu, y zeminden, z güney)
	"kumo": {"resim": [Vector3(20, 205, 560), Vector3(12, 230, -70)], "tepe": [Vector3(100, 160, 440), Vector3(60, 150, 340)], "kus": [Vector3(-500, 420, 620), Vector3(0, 170, 0)], "merkez": [Vector3(-40, 215, 170), Vector3(10, 230, -60)]},
	"kiri": {"resim": [Vector3(-14, 46, 178), Vector3(2, 20, -60)], "meydan": [Vector3(6, 3.0, 78), Vector3(0, 14, -40)], "sokak": [Vector3(3, 2.4, 190), Vector3(0, 6, 120)], "kus": [Vector3(60, 300, 620), Vector3(0, 0, 0)], "mahalle": [Vector3(-300, 34, 190), Vector3(-200, 10, 60)], "yakin": [Vector3(14, 2.0, 104), Vector3(44, 5, 120)], "dis": [Vector3(0, 30, 760), Vector3(0, 20, 400)]},
	"iwa": {"resim": [Vector3(60, 44, 300), Vector3(-4, 34, -20)], "meydan": [Vector3(0, 3.0, 262), Vector3(0, 26, -30)], "yarik": [Vector3(130, 14, 180), Vector3(90, -8, 60)], "kus": [Vector3(80, 300, 640), Vector3(0, 0, 0)], "mahalle": [Vector3(270, 34, 160), Vector3(250, 8, -100)], "yakin": [Vector3(60, 2.2, 262), Vector3(20, 6, 290)], "dis": [Vector3(700, 40, 240), Vector3(500, 8, 190)]},
	"ame": {"resim": [Vector3(60, 34, 170), Vector3(-10, 34, -60)], "meydan": [Vector3(4, 2.4, 56), Vector3(0, 30, -30)], "sokak": [Vector3(3, 2.2, 250), Vector3(0, 14, 160)], "kus": [Vector3(60, 220, 520), Vector3(0, 10, 0)], "mahalle": [Vector3(-260, 30, 120), Vector3(-170, 22, 0)], "dis": [Vector3(0, 30, 720), Vector3(0, 30, 400)]},
	"kusa": {"resim": [Vector3(60, 30, 110), Vector3(0, 6, -50)], "meydan": [Vector3(6, 2.4, -22), Vector3(0, 9, -70)], "dere": [Vector3(-50, 10, 190), Vector3(-40, -4, 110)], "kus": [Vector3(60, 260, 480), Vector3(0, 0, 0)], "mahalle": [Vector3(200, 16, 110), Vector3(120, 4, 20)], "dis": [Vector3(-60, 8, 420), Vector3(0, 8, 200)]},
	"oto": {"resim": [Vector3(60, 34, 260), Vector3(-10, 30, -60)], "meydan": [Vector3(10, 2.4, 44), Vector3(4, 16, -30)], "gol": [Vector3(-60, 30, 170), Vector3(-190, 4, 30)], "kus": [Vector3(60, 260, 480), Vector3(0, 0, 0)], "mahalle": [Vector3(220, 20, 130), Vector3(110, 8, 60)], "dis": [Vector3(380, 20, 60), Vector3(120, 20, 0)]},
	"yu": {"resim": [Vector3(6, 26, 66), Vector3(0, 6, -120)], "meydan": [Vector3(10, 2.4, 24), Vector3(0, 12, -118)], "vadi": [Vector3(0, 12, -170), Vector3(-60, -6, -420)], "kus": [Vector3(60, 260, 480), Vector3(0, 0, 0)], "mahalle": [Vector3(-60, 14, 220), Vector3(-30, 6, 100)], "dis": [Vector3(220, 60, 330), Vector3(0, 0, 40)]},
	"taki": {"resim": [Vector3(-20, 14, 205), Vector3(0, 34, 20)], "meydan": [Vector3(14, 8, -232), Vector3(0, 22, -300)], "gol": [Vector3(150, 40, -190), Vector3(0, 20, 20)], "kus": [Vector3(60, 300, 520), Vector3(0, 0, 0)], "mahalle": [Vector3(-250, 24, 160), Vector3(-160, 8, 40)], "dis": [Vector3(300, 20, 60), Vector3(470, 40, 10)]},
	"nami": {"resim": [Vector3(50, 34, 150), Vector3(5, 14, 0)], "meydan": [Vector3(34, 14, 92), Vector3(8, 16, 10)], "kopru": [Vector3(-300, 26, 20), Vector3(-560, 4, -40)], "kus": [Vector3(60, 300, 520), Vector3(0, 0, 0)], "mahalle": [Vector3(-60, 18, -60), Vector3(0, 4, -130)], "dis": [Vector3(60, 10, 330), Vector3(-80, 4, 350)]},
	"tani": {"resim": [Vector3(-10, 34, 190), Vector3(20, 4, -60)], "meydan": [Vector3(106, 3, 22), Vector3(110, 14, -70)], "nehir": [Vector3(-10, 24, 120), Vector3(0, -6, -60)], "kus": [Vector3(60, 300, 520), Vector3(0, 0, 0)], "mahalle": [Vector3(-170, 30, 150), Vector3(-80, 8, 60)], "dis": [Vector3(190, 30, -200), Vector3(255, 34, -250)]},
	"uzushio": {"resim": [Vector3(60, 40, 170), Vector3(0, 20, -10)], "meydan": [Vector3(16, 3, 58), Vector3(0, 18, -13)], "kiyi": [Vector3(330, 12, 120), Vector3(120, 14, 0)], "kus": [Vector3(60, 360, 640), Vector3(0, 0, 0)], "mahalle": [Vector3(-160, 26, -60), Vector3(-60, 10, 20)], "dis": [Vector3(0, 60, 420), Vector3(0, 10, 0)]},
	"tetsu": {"resim": [Vector3(-40, 60, 330), Vector3(-20, 50, -400)], "meydan": [Vector3(10, 3, 160), Vector3(0, 40, -150)], "kale": [Vector3(0, 3, -66), Vector3(0, 30, -150)], "kus": [Vector3(60, 300, 560), Vector3(0, 0, 0)], "mahalle": [Vector3(-60, 18, 250), Vector3(40, 4, 130)], "kurt": [Vector3(60, 50, -330), Vector3(-40, 90, -700)]},
	"shimo": {"resim": [Vector3(-110, 40, 330), Vector3(40, 24, -150)], "meydan": [Vector3(-26, 2.4, 30), Vector3(10, 26, -150)], "dere": [Vector3(150, 14, 190), Vector3(190, -8, 40)], "kus": [Vector3(60, 260, 480), Vector3(0, 0, 0)], "mahalle": [Vector3(60, 18, 190), Vector3(-20, 8, 60)], "dis": [Vector3(0, 30, -100), Vector3(330, 120, -690)]},
	"suna": {"meydan": [Vector3(0, 3.0, 22), Vector3(0, 18, -66)], "carsi": [Vector3(2, 2.4, 60), Vector3(4, 4, 160)], "pazar": [Vector3(4, 3.0, 222), Vector3(0, 8, 150)], "vaha": [Vector3(60, 14, 300), Vector3(50, 2, 190)],
		"kule": [Vector3(-330, 34, -60), Vector3(-260, 8, -190)], "kuyu": [Vector3(-222, 12, 120), Vector3(-228, 2, 92)], "dis": [Vector3(-700, 40, -60), Vector3(-870, 8, -60)], "yukari": [Vector3(40, 120, 420), Vector3(0, 0, 60)], "yukari2": [Vector3(-620, 130, -120), Vector3(-300, 0, 60)], "kus": [Vector3(0, 800, 900), Vector3(0, 0, 100)],
		"akademi": [Vector3(-150, 20, 120), Vector3(-182, 3, 84)], "kapi": [Vector3(920, 8, 120), Vector3(800, 8, 90)]},
}


func _w(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": OS.get_environment("KOY"), "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "top": Color(0.2, 0.32, 0.22), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.25)}
	main._start_new_game()
	await _w(5.0)
	while main.loading != null:
		await _w(0.5)
	Hud.close_dialog()
	for i in 10:
		if Interiors.inst.inside == "" and not Interiors.inst.busy:
			break
		if Interiors.inst.inside != "" and not Interiors.inst.busy:
			Interiors.inst.exit()
		await _w(1.5)
	Cheats.weather = OS.get_environment("HAVA") if OS.get_environment("HAVA") != "" else "açık"
	Hud.visible = false
	main.player.set_physics_process(false)
	main.player.visible = false
	Game.world.env.time_of_day = 0.42
	cam = Camera3D.new()
	cam.far = 4000.0
	cam.fov = 60.0
	get_tree().current_scene.add_child(cam)
	var ilk := true
	var kv: Dictionary = Game.village(OS.get_environment("KOY"))
	var mrk := Vector3(float(kv["x"]), 0, -float(kv["y"]))
	for ad in (OS.get_environment("KV").split(",") if OS.get_environment("KV") != "" else V[OS.get_environment("KOY")].keys()):
		var v: Array = V[OS.get_environment("KOY")][ad]
		var a: Vector3 = v[0]
		var b: Vector3 = v[1]
		if ad == "meydan":   # planın kendi meydanından köy salonuna bak
			var pj = JSON.parse_string(FileAccess.get_file_as_string("res://data/world/sehir/%s.json" % OS.get_environment("KOY")))
			if pj is Dictionary and not pj.get("meydan", []).is_empty() and pj.get("kage") is Array and not pj["kage"].is_empty():
				var m0: Array = pj["meydan"][0]
				var kg := Vector2(float(pj["kage"][1]) - float(m0[1]), float(pj["kage"][2]) - float(m0[2])).normalized()
				a = Vector3(float(m0[1]) - kg.x * float(m0[3]) * 0.8, 4.0, float(m0[2]) - kg.y * float(m0[4]) * 0.8)
				b = a + Vector3(kg.x * 60.0, 6.0, kg.y * 60.0)
		if OS.get_environment("KOY") == "kumo":   # mutlak yükseklik: iğne tepeleri
			a += Game.kumo_bl.O
			b += Game.kumo_bl.O
		else:
			a += Vector3(mrk.x, Game.terrain_height(mrk.x + a.x, mrk.z + a.z), mrk.z)
			b += Vector3(mrk.x, Game.terrain_height(mrk.x + b.x, mrk.z + b.z), mrk.z)
		main.player.global_position = Vector3(a.x, Game.terrain_height(a.x, a.z) + 0.5, a.z)
		cam.global_position = a
		cam.look_at(b)
		cam.make_current()
		if ilk:
			for bek in 90:
				await _w(1.0)
				if bek > 20 and OS.get_environment("KOY") == "kumo" and Game.kumo_bl != null and Game.kumo_bl.built:
					break
				if bek > 20 and OS.get_environment("KOY") != "kumo" and load("res://scripts/world/suna_bl.gd").son != null and load("res://scripts/world/suna_bl.gd").son.vid == OS.get_environment("KOY"):
					break
		await _w(14.0 if ilk else 5.0)
		ilk = false
		var f := 0.0
		for k in 5:
			await _w(0.4)
			f += Engine.get_frames_per_second()
		print("VADI %s FPS %.0f çizim %d üçgen %.1fM vram %d" % [ad, f / 5.0, Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1e6, Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576])
		get_viewport().get_texture().get_image().save_png("res://../_tmp/vadi/k_%s_%s.png" % [OS.get_environment("KOY"), ad])
	if OS.get_environment("UZAKNE") != "":   # görüşün ortasındaki uzak düğümler (ne olduğu bilinmeyen şey)
		for g in get_tree().root.find_children("*", "GeometryInstance3D", true, false):
			if not g.is_visible_in_tree():
				continue
			var ab: AABB = g.global_transform * g.get_aabb()
			var pc := ab.get_center()
			if ab.size.y > 150.0 and cam.is_position_in_frustum(pc) and pc.distance_to(cam.global_position) < 9000.0:
				print("UZAKNE %s boy %.0f en %.0f uzak %.0f" % [g.get_path(), ab.size.y, ab.size.x, pc.distance_to(cam.global_position)])
	if OS.get_environment("KAT") != "":   # son görünümde yük dökümü: sınıf sınıf kapat
		var kr: Node = Game.konoha_bl._body_root
		var sn := {}
		for g in kr.find_children("*", "GeometryInstance3D", true, false):
			var nn := String(g.name)
			var s := nn.substr(0, 3) if nn.begins_with("K2") else "ESYA" if nn.begins_with("ESYA") else "MM" if g is MultiMeshInstance3D else "tek"
			if not sn.has(s):
				sn[s] = []
			if g.visible:
				sn[s].append(g)
		var kim := {}
		var cp := cam.global_position
		for g in sn.get("tek", []):
			var dd: float = (g.global_transform * g.get_aabb().get_center()).distance_to(cp)
			if not g is MeshInstance3D or g.mesh == null or dd > (g.visibility_range_end if g.visibility_range_end > 0.0 else 1e9) or not cam.is_position_in_frustum(g.global_transform * g.get_aabb().get_center()):
				continue
			var up: Node = g
			while up != null and not up.has_meta("kb_nm"):
				up = up.get_parent()
			var ad2 := String(up.get_meta("kb_nm")) if up != null else String(g.name)
			kim[ad2] = int(kim.get(ad2, 0)) + g.mesh.get_surface_count()
		var kl := kim.keys()
		kl.sort_custom(func(x, y): return kim[x] > kim[y])
		for k in kl.slice(0, 28):
			print("KIM ", kim[k], " ", k)
		sn["GUNES"] = get_tree().root.find_children("*", "DirectionalLight3D", true, false)
		for s in sn:
			for g in sn[s]:
				if s == "GUNES":
					g.shadow_enabled = false
				else:
					g.visible = false
			await _w(1.5)
			print("VADI -%s (%d) FPS %.0f çizim %d" % [s, sn[s].size(), Engine.get_frames_per_second(), Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)])
			for g in sn[s]:
				if s == "GUNES":
					g.shadow_enabled = true
				else:
					g.visible = true
			await _w(0.5)
	# etkileşim noktaları gerçekten erişilebilir mi: noktada ve 2,5 m çevresinde ayakta duracak boşluk
	var sp := get_viewport().world_3d.direct_space_state
	var cap := CapsuleShape3D.new()
	cap.radius = 0.35
	cap.height = 1.7
	for it in Interact.items:
		var ip = it.get("pos")
		if not (ip is Vector3) or it.get("interior", false) or Vector2(ip.x - mrk.x, ip.z - mrk.z).length() > 1100.0:
			continue
		var bos := 0
		for yon in 9:
			var q := PhysicsShapeQueryParameters3D.new()
			q.shape = cap
			q.collision_mask = 1
			var yp: Vector3 = ip + (Vector3.ZERO if yon == 8 else Vector3(cos(yon * PI / 4.0), 0, sin(yon * PI / 4.0)) * 1.8)
			q.transform = Transform3D(Basis(), Vector3(yp.x, maxf(yp.y, Game.ground_height(yp.x, yp.z)) + 1.2, yp.z))
			bos += int(sp.intersect_shape(q, 1).is_empty())
		if bos < 2:
			print("ERIS kapalı ", it.get("room", ""), "/", it.get("type", it.get("kind", "")), " boş ", bos, " yer ", ip - mrk)
	print("VADI bitti")
	get_tree().quit()
