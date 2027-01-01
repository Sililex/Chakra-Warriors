extends Node
## Verilen noktalardan görüntü. N=ad:kx,kz,ky:hx,hz,hy:saat;...  (Konoha yerel koordinatı, w ile başlayan ad dünya; ky/hy zeminden) | eski: Özel mekânlar: 14 usta ini, kale, mağara ağzı, sözleşme diyarları. L=ad,ad (boş: hepsi). ODA=köy:oda,köy:oda → oda içleri
var main: Node
func _w(s: float) -> void:
	await get_tree().create_timer(s).timeout

func _cek(ad: String) -> void:
	var f := 0.0
	for k in 4:
		await _w(0.4)
		f += Engine.get_frames_per_second()
	print("VADI %s FPS %.0f çizim %d üçgen %.1fM" % [ad, f / 4.0, Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1e6])
	if OS.get_environment("OLC") != "":
		var rv := get_viewport().get_viewport_rid()
		RenderingServer.viewport_set_measure_render_time(rv, true)
		await _w(1.5)
		print("VADI olc kod %.1f ms fizik %.1f ms gezinme %.1f ms | ekran karti %.1f ms islemci cizim %.1f ms | dugum %d nesne %d cift %d" % [Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0,
			Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0, Performance.get_monitor(Performance.TIME_NAVIGATION_PROCESS) * 1000.0, RenderingServer.viewport_get_measured_render_time_gpu(rv), RenderingServer.viewport_get_measured_render_time_cpu(rv),
			Performance.get_monitor(Performance.OBJECT_NODE_COUNT), Performance.get_monitor(Performance.PHYSICS_3D_ACTIVE_OBJECTS), Performance.get_monitor(Performance.PHYSICS_3D_COLLISION_PAIRS)])
	get_viewport().get_texture().get_image().save_png("res://../_tmp/vadi/k_in_%s.png" % ad)

## ağır sistemi bul: çocukları tek tek durdurup kare süresine bakar, en çok düşürenin içine iner
func _sure() -> float:
	for k in 2:
		await get_tree().process_frame
	var t := Time.get_ticks_usec()
	for k in 5:
		await get_tree().process_frame
	return (Time.get_ticks_usec() - t) / 5000.0

func _agir(n: Node, d: int) -> void:
	var taban: float = await _sure()
	var en: Node = null
	var enk := 0.0
	for ch in n.get_children():
		if ch == self or ch.is_ancestor_of(self) or not is_instance_valid(ch):
			continue
		var pm := ch.process_mode
		ch.process_mode = Node.PROCESS_MODE_DISABLED
		var s2: float = await _sure()
		if is_instance_valid(ch):
			ch.process_mode = pm
		if taban - s2 > taban * 0.2:
			var sc = ch.get_script() if is_instance_valid(ch) else null
			print("VADI agir %s%s [%s] %.0f -> %.0f ms" % ["  ".repeat(d), ch.name, sc.resource_path if sc else ch.get_class(), taban, s2])
			if taban - s2 > enk:
				enk = taban - s2
				en = ch
	if en != null and d < 8 and en.get_child_count() < 400:
		await _agir(en, d + 1)

var _son_saat := 0.42


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "top": Color(0.2, 0.32, 0.22), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.15, 0.1)}
	main._start_new_game()
	await _w(5.0)
	while main.loading != null:
		await _w(0.5)
	WorldAkatsuki.D()   # Akatsuki verisi yeni oyunda dünya simülasyonu çağırınca doğar; sığınak dışı kurulsun
	Hud.close_dialog()
	for i in 10:
		if Interiors.inst.inside == "" and not Interiors.inst.busy:
			break
		if not Interiors.inst.busy:
			Interiors.inst.exit()
		await _w(1.5)
	Cheats.weather = OS.get_environment("HAVA")   # bos = ulkenin kendi havasi
	Hud.visible = false
	Game.world.env.time_of_day = 0.42
	var pl = main.player
	pl.set_physics_process(false)
	pl.visible = false
	var cam := Camera3D.new()
	cam.far = 6000.0
	cam.fov = 65.0
	get_tree().current_scene.add_child(cam)
	var KB = Game.konoha_bl
	# koyde gercekten kurulan borular
	var say := {}
	var yer: Array = []
	pl.global_position = Vector3(-12460, Game.terrain_height(-12460, 120) + 1.0, 120)
	cam.global_position = pl.global_position + Vector3(0, 30, 0)
	cam.make_current()
	await _w(12.0)
	for mm in get_tree().root.find_children("*giant_pipe*", "MultiMeshInstance3D", true, false):
		if mm.multimesh == null or not String(mm.name).begins_with("S2Y"): continue
		var ad := "straight" if String(mm.name).contains("straight") else "elbow"
		for i in mm.multimesh.instance_count:
			var t: Transform3D = mm.global_transform * mm.multimesh.get_instance_transform(i)
			var yeni := true
			for e in yer:
				if e[1].origin.distance_to(t.origin) < 0.5: yeni = false
			if yeni:
				yer.append([ad, t]); say[ad] = int(say.get(ad, 0)) + 1
	print("BORU kurulan ", say, " düğüm örneği ", get_tree().root.find_children("*giant_pipe*", "", true, false).slice(0, 4))
	yer.sort_custom(func(a, b): return a[1].origin.distance_to(pl.global_position) < b[1].origin.distance_to(pl.global_position))
	var bak: Array = []
	for ad in ["straight", "elbow"]:
		bak.append_array(yer.filter(func(e): return e[0] == ad).slice(0, 3))
	if OS.get_environment("KATI") != "":
		var sp: PhysicsDirectSpaceState3D = pl.get_world_3d().direct_space_state
		for ad in ["straight", "elbow"]:
			var t3: Transform3D = yer.filter(func(e): return e[0] == ad)[0][1]
			pl.global_position = t3 * Vector3(0, 1, 12)
			await _w(6.0)
			for z in [0.0, 2.2, 3.0]:
				var sat := ""
				for xi in range(-16, 18):
					var u: Vector3 = t3 * Vector3(xi * 0.5, 7.6, z)
					var h: Dictionary = sp.intersect_ray(PhysicsRayQueryParameters3D.create(u, u + Vector3.DOWN * 12.0, 1))
					sat += " %.1f" % (h["position"].y - t3.origin.y) if not h.is_empty() else " -"
				print("KATI %s z%.1f x-8..8.5:%s" % [ad, z, sat])
		get_tree().quit()
		return
	var nn: Array = []
	for i in bak.size():
		var t2: Transform3D = bak[i][1]
		print("BORU ", i, " ", bak[i][0], " ", t2.origin)
		for yan in ([[9, -13], [15, 9]] if i % 3 == 0 else [[11, -12]]):
			var kk: Vector3 = t2 * Vector3(yan[0], 0, -yan[1])
			var hh: Vector3 = t2 * Vector3(2, 0, 0)
			nn.append("w%d%s:%f,%f,4:%f,%f,5" % [i, "ab"[0 if yan[1] < 0 else 1], kk.x, kk.z, hh.x, hh.z])
	for q: String in nn:
		var p := q.split(":")
		var o: Vector3 = Vector3.ZERO if p[0].begins_with("w") else KB.O
		var k: PackedFloat64Array = p[1].split_floats(",")
		var h: PackedFloat64Array = p[2].split_floats(",")
		var kp := Vector3(o.x + k[0], 0, o.z + k[1])
		var hp := Vector3(o.x + h[0], 0, o.z + h[1])
		kp.y = k[2] - 1000.0 if k[2] > 500.0 else Game.terrain_height(kp.x, kp.z) + k[2]   # 1000 üstü: mutlak yükseklik (deniz üstü ada)
		hp.y = h[2] - 1000.0 if h[2] > 500.0 else Game.terrain_height(hp.x, hp.z) + h[2]
		Game.world.env.time_of_day = float(p[3]) if p.size() > 3 else 0.42
		pl.global_position = kp.move_toward(hp, 5.0)
		pl.global_position.y = Game.terrain_height(pl.global_position.x, pl.global_position.z) + 1.0
		cam.global_position = kp
		cam.look_at(hp)
		cam.make_current()
		if Combat.kalabalik != null and absf(Game.world.env.time_of_day - _son_saat) > 0.05:      # saat atlayınca sokak o saatin halkıyla yeniden dolar
			if Combat.kalabalik.vl != null:      # evre VillageLife'ta sonra değişiyordu: gece fotoğrafı öğlen kalabalığıyla doluyordu
				Combat.kalabalik.vl.phase = Combat.kalabalik.vl._phase_of(Game.world.env.time_of_day)
			Combat.kalabalik.temizle()
			Combat.kalabalik.koy = ""
		_son_saat = Game.world.env.time_of_day
		await _w(float(OS.get_environment("BEK")) if OS.get_environment("BEK") != "" else 12.0)
		print("YER %s kamera %s hedef %s su %.1f" % [p[0], kp, hp, Game.water_level(hp.x, hp.z, Game.terrain_height(hp.x, hp.z))])
		await _cek(p[0])
		var fy := 0
		for _e in Lights._havuz[0] + Lights._havuz[1]:
			var l = _e[0]
			if l.visible and l.global_position.distance_to(get_viewport().get_camera_3d().global_position) < 40.0:
				fy += 1
		print("FENER %s kamera yakınında yanan %d / toplam nokta %d" % [p[0], fy, Lights.points.size()])
		var _ee = Game.world.env
		print("ISIK %s orman %.2f gece ay %s | ortam %.3f %s gok payi %.2f pozlama %.2f golge %.2f gunes %.2f %s taban %.2f" % [p[0], float(_ee.orman_k), str(_ee.get("bl_sky")), _ee.env.ambient_light_energy, _ee.env.ambient_light_color, _ee.env.ambient_light_sky_contribution, _ee.env.tonemap_exposure, _ee.sun.shadow_opacity, _ee.sun.light_energy, _ee.sun.light_color, float(_ee.get("_shade"))])
		print("ATMO %s %s k %.2f gok %.2f hava %s yağış %.2f pus %s yoğ %.5f" % [p[0], Game.world.env.atmo_id, Game.world.env.atmo_k, Game.world.env.env.fog_sky_affect, str(Game.world.env.get("weather")), Game.world.env.yagis, Game.world.env.env.fog_light_color, Game.world.env.env.fog_density])
		if Combat.kalabalik != null:
			print("KALABALIK %s saat %.2f canlı %d işte %d hedef %d" % [p[0], Game.world.env.time_of_day, Combat.kalabalik.canli, Combat.kalabalik.isli, Combat.kalabalik.hedef])
		if OS.get_environment("AGIR") != "":
			process_mode = Node.PROCESS_MODE_ALWAYS
			await _agir(get_tree().root, 0)
			await _agir(main, 0)
	var VL = load("res://scripts/world/village_life.gd")
	var say2 := {}
	for st in VL.sites.get("konoha", []):
		say2[st["type"]] = int(say2.get(st["type"], 0)) + 1
	print("YER alanlar ", say2)
	print("VADI bitti")
	get_tree().quit()
