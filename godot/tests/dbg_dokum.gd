extends "res://tests/dbg_yuk.gd"
## Kare yükünün hesapla dökümü: NOKTA noktasında kameranın gördüğü her parça (görüş hunisi + görünme uzaklığı) ad kümesine göre çizim / üçgen toplamı.
static var _uc := {}


func _ucgen(m: Mesh) -> int:
	if not _uc.has(m):
		var n := 0
		for s in m.get_surface_count():
			if m is ArrayMesh:
				var i: int = (m as ArrayMesh).surface_get_array_index_len(s)
				n += (i if i > 0 else (m as ArrayMesh).surface_get_array_len(s)) / 3
			else:
				n += 12
		_uc[m] = n
	return _uc[m]


## görünürlük ebeveyni (üst bölge) kendi menzilinde çiziliyorsa çocuk kapalıdır
func _ust_acik(g: GeometryInstance3D, p: Vector3) -> bool:
	if g.visibility_parent.is_empty():
		return false
	var u := g.get_node_or_null(g.visibility_parent) as GeometryInstance3D
	if u == null:
		return false
	var d := (u.global_transform * u.get_aabb()).get_center().distance_to(p)
	return d >= u.visibility_range_begin


func _sure(ad: String) -> void:
	var vp := get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(vp, true)
	var top := [0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
	var n := 120
	var t0 := Time.get_ticks_usec()
	for i in n:
		await get_tree().process_frame
		top[0] += Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0
		top[1] += Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0
		top[2] += RenderingServer.viewport_get_measured_render_time_cpu(vp)
		top[3] += RenderingServer.viewport_get_measured_render_time_gpu(vp)
		top[4] += RenderingServer.get_frame_setup_time_cpu()
	print("SURE %s kare %.1f ms | oyun kodu %.1f fizik %.1f çizici %.1f kurulum %.1f kart %.1f ms | FPS %d" % [ad, (Time.get_ticks_usec() - t0) / 1000.0 / n, top[0] / n, top[1] / n, top[2] / n, top[4] / n, top[3] / n, Engine.get_frames_per_second()])


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.2, 0.3, 0.5), "top2": Color(0.1, 0.1, 0.1), "pants": Color(0.1, 0.1, 0.1), "top_style": "ceket", "pants_style": "ninja", "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.3, 0.4, 0.5)}
	main._start_new_game()
	await _w(4.0)
	while main.loading != null:
		await _w(0.5)
	Hud.close_dialog()
	Game.world.env.time_of_day = 0.45
	await _w(2.0)
	if Interiors.inst != null and Interiors.inst.inside != "":
		Interiors.inst.abort()
		await _w(0.5)
	main.player.set_physics_process(false)
	var cam := Camera3D.new()
	add_child(cam)
	cam.far = 9000.0
	cam.fov = 75.0
	for s in OS.get_environment("NOKTA").split(";", false):
		var q := s.split(":")
		var a := q[1].split(",")
		var b := q[2].split(",")
		var p := Vector3(float(a[0]), 0, float(a[1]))
		p.y = Game.terrain_height(p.x, p.z) + float(a[2])
		var h := Vector3(float(b[0]), 0, float(b[1]))
		h.y = Game.terrain_height(h.x, h.z) + float(b[2])
		main.player.global_position = p + Vector3(0, 1, 0)
		main.player.visible = false
		cam.global_position = p
		cam.look_at(h)
		cam.make_current()
		for i in int(OS.get_environment("BEK")) if OS.has_environment("BEK") else 14:
			await _w(1.0)
			main.player.global_position = p + Vector3(0, 1, 0)
		await _w(1.0)
		await _sure(q[0])
		# _tmp/instr.py takılıysa: her betiğin kare başına süresi
		Engine.set_meta("pf", {})
		var k0 := Engine.get_process_frames()
		for i in 300:
			await get_tree().process_frame
		var pf: Dictionary = Engine.get_meta("pf")
		var kn := float(Engine.get_process_frames() - k0)
		Engine.remove_meta("pf")
		var pfl: Array = pf.keys()
		pfl.sort_custom(func(x, y): return pf[x] > pf[y])
		var tp := 0.0
		for x in pfl:
			tp += pf[x] / 1000.0 / kn
		if not pfl.is_empty():
			print("PF %s betik toplam %.2f ms/kare" % [q[0], tp])
			for x in pfl.slice(0, 26):
				print("PF   %6.3f ms  %s" % [pf[x] / 1000.0 / kn, x])
		var duz := cam.get_frustum()
		var top := {}
		var hep := 0
		for n in get_tree().root.find_children("*", "GeometryInstance3D", true, false):
			var g := n as GeometryInstance3D
			if not g.is_visible_in_tree() or not (g is MeshInstance3D or g is MultiMeshInstance3D):
				continue
			hep += 1
			var kutu: AABB = g.global_transform * g.get_aabb()
			var d := kutu.get_center().distance_to(p)
			if g.visibility_range_end > 0.0 and d > g.visibility_range_end or d < g.visibility_range_begin:
				continue
			var ic := true
			for pl: Plane in duz:
				var u := Vector3(kutu.position.x if pl.normal.x > 0.0 else kutu.end.x, kutu.position.y if pl.normal.y > 0.0 else kutu.end.y, kutu.position.z if pl.normal.z > 0.0 else kutu.end.z)
				if pl.is_point_over(u):
					ic = false
					break
			if not ic or _ust_acik(g, p):
				continue
			var me: Mesh = (g as MeshInstance3D).mesh if g is MeshInstance3D else ((g as MultiMeshInstance3D).multimesh.mesh if (g as MultiMeshInstance3D).multimesh else null)
			if me == null:
				continue
			var kac := 1
			if g is MultiMeshInstance3D:
				kac = (g as MultiMeshInstance3D).multimesh.visible_instance_count
				if kac < 0:
					kac = (g as MultiMeshInstance3D).multimesh.instance_count
			var ad := String(g.name).rstrip("0123456789_-@").lstrip("@")
			var yl := String(g.get_path()).split("/")
			if ad in ["MultiMeshInstance3D", "MeshInstance3D", "govde"]:   # adsız: ağın kendi adı
				var mt: Material = me.surface_get_material(0) if me.get_surface_count() > 0 else null
				ad += ":" + (me.resource_path.get_file().left(30) if me.resource_path != "" and not me.resource_path.contains("::") else me.resource_name.left(24) if me.resource_name != "" else (mt.resource_name.left(24) if mt else "?"))
				if ad.begins_with("govde") and g.owner:
					ad += "<" + String(g.owner.scene_file_path).get_file().left(26)
				elif ad.begins_with("govde"):
					ad += "<" + String(g.get_parent().get_meta("kb_nm", g.get_parent().name)).left(26)
			var kisa := "%s/%s" % ["/".join(yl.slice(4, mini(yl.size() - 1, 6))).left(40), ad.left(60)]
			if not top.has(kisa):
				top[kisa] = [0, 0, 0, 0, kisa]
			var e: Array = top[kisa]
			e[0] += me.get_surface_count()
			e[1] += _ucgen(me) * kac
			e[2] += 1
			if g.cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_OFF and d < 260.0:
				e[3] += me.get_surface_count()
		var l: Array = top.values()
		var tc := 0
		var tu := 0
		for e in l:
			tc += e[0]
			tu += e[1]
		print("DOKUM %s sahnede %d düğüm, görünen çizim %d, üçgen %.1fM (motor: çizim %d üçgen %.1fM FPS %d)" % [q[0], hep, tc, tu / 1e6, Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1e6, Engine.get_frames_per_second()])
		l.sort_custom(func(x, y): return x[0] > y[0])
		for e in l.slice(0, 46):
			print("DOKUM çizim %4d gölge %4d üçgen %7d düğüm %4d  %s" % [e[0], e[3], e[1], e[2], e[4]])
		l.sort_custom(func(x, y): return x[1] > y[1])
		for e in l.slice(0, 22):
			print("DOKUM ÜÇGEN %7d çizim %4d düğüm %4d  %s" % [e[1], e[0], e[2], e[4]])
	print("DOKUM bitti")
	get_tree().quit()
