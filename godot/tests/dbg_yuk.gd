extends Node
## Kare yükü dökümü: NOKTA="ad:x,z,h:tx,tz,th;..." (dünya) noktasında her tür görüntü sırayla gizlenir; çizim, üçgen, ekran kartı süresi.
var main: Node


func _w(s: float) -> void:
	await get_tree().create_timer(s, true, false, true).timeout


func _olc(s := 1.2) -> Array:
	await _w(0.5)
	var vp := get_viewport().get_viewport_rid()
	var g := 0.0
	var c := 0.0
	var n := 0
	var t0 := Time.get_ticks_usec()
	while Time.get_ticks_usec() - t0 < s * 1e6:
		await get_tree().process_frame
		g += RenderingServer.viewport_get_measured_render_time_gpu(vp)
		c += RenderingServer.viewport_get_measured_render_time_cpu(vp)
		n += 1
	var sn := (Time.get_ticks_usec() - t0) / 1e6
	return [n / sn, g / n, c / n, Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1e6]


func _yaz(ad: String, a: Array, b: Array) -> void:
	print("YK %-14s FPS %3.0f kart %5.1f ms çizici %4.1f ms çizim %5d üçgen %5.1f M | gizlenince kart -%.1f çizim -%d üçgen -%.1f" % [ad, a[0], a[1], a[2], a[3], a[4], b[1] - a[1], b[3] - a[3], b[4] - a[4]])


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.2, 0.2, 0.25), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.15, 0.1)}
	main._start_new_game()
	await _w(4.0)
	while main.loading != null:
		await _w(0.5)
	Hud.close_dialog()
	Game.world.env.time_of_day = 0.45
	await _w(3.0)
	if Interiors.inst != null and Interiors.inst.inside != "":
		Interiors.inst.abort()
		await _w(0.5)
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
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
		var t := 0.0
		while t < float(OS.get_environment("BEK") if OS.has_environment("BEK") else "24"):
			await _w(1.0)
			t += 1.0
			main.player.global_position = p + Vector3(0, 1, 0)
		var tam: Array = await _olc(2.0)
		_yaz(q[0] + " TAM", tam, tam)
		var kume := {"sokak": [], "kalabalik": [], "kisi": [], "bina": [], "bitki": [], "bulut": []}
		var sayi := {}
		for n in get_tree().root.find_children("*", "GeometryInstance3D", true, false):
			var g := n as GeometryInstance3D
			if not g.is_visible_in_tree():
				continue
			var ad := String(g.name)
			var yol := String(g.get_path())
			var k := ""
			if "_sk_" in ad or "Sokak_" in yol:
				k = "sokak"
			elif "alabal" in yol:
				k = "kalabalik"
			elif "Skeleton3D" in yol or "VFace" in ad:
				k = "kisi"
			elif "agac" in ad or "Vegetation" in yol or "Grass" in yol or "Parsel" in yol or "ot_" in ad:
				k = "bitki"
			elif "loud" in yol:
				k = "bulut"
			else:
				k = "bina"
			kume[k].append(g)
			var kisa := yol.get_slice("/", 3) + "/" + ad.rstrip("0123456789_-@")
			if g.global_position.distance_to(p) < 400.0:
				sayi[kisa] = int(sayi.get(kisa, 0)) + 1
		for k in kume:
			for g in kume[k]:
				g.set_meta("yk", g.visible)
				g.visible = false
			var o: Array = await _olc()
			for g in kume[k]:
				if is_instance_valid(g):
					g.visible = g.get_meta("yk")
			_yaz("-" + k + " (%d)" % kume[k].size(), o, tam)
		for l in get_tree().root.find_children("*", "DirectionalLight3D", true, false):
			l.set_meta("yk", l.shadow_enabled)
			l.shadow_enabled = false
		_yaz("-golge", await _olc(), tam)
		for l in get_tree().root.find_children("*", "DirectionalLight3D", true, false):
			l.shadow_enabled = l.get_meta("yk")
		var we: Environment = get_viewport().world_3d.environment
		if we == null:
			for e in get_tree().root.find_children("*", "WorldEnvironment", true, false):
				we = (e as WorldEnvironment).environment
		var es := [we.ssao_enabled, we.volumetric_fog_enabled, we.glow_enabled]
		we.ssao_enabled = false
		we.volumetric_fog_enabled = false
		we.glow_enabled = false
		_yaz("-golgeleme/pus/parlama", await _olc(), tam)
		we.ssao_enabled = es[0]
		we.volumetric_fog_enabled = es[1]
		we.glow_enabled = es[2]
		var sr := get_viewport().scaling_3d_scale
		get_viewport().scaling_3d_scale = 0.5
		_yaz("yarı çözünürlük", await _olc(), tam)
		get_viewport().scaling_3d_scale = sr
		var l2 := []
		for k in sayi:
			l2.append([sayi[k], k])
		l2.sort_custom(func(x, y): return x[0] > y[0])
		print("YK düğüm: ", l2.slice(0, 26))
	print("YK bitti")
	get_tree().quit()
