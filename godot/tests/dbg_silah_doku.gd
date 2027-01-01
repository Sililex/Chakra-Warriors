extends Node
## Silah ve çağrı hayvanı görünüşü + doku belleği (TEST_ALANI=1). ET=önce/sonra
var main: Node

func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout

func _glb(kl: String) -> Array:
	var out := []
	for f in ResourceLoader.list_directory(kl):
		if f.ends_with(".glb"): out.append(kl + "/" + f)
		elif f.ends_with("/"): out.append_array(_glb(kl + "/" + f.trim_suffix("/")))
	return out

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "kısa", "rank": 2}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	await _w(2.0)
	var et := OS.get_environment("ET")
	var m0 := Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1048576.0
	var tut := []
	for kl in ["res://assets/weapons_bl", "res://assets/chars/kuchiyose"]:
		var L := _glb(kl)
		var t0 := Time.get_ticks_msec()
		for p in L: tut.append(load(p))
		await _w(0.5)
		var m1 := Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1048576.0
		print("SD %s: %d model, doku +%.0f MB, yükleme %d ms" % [kl.get_file(), L.size(), m1 - m0, Time.get_ticks_msec() - t0])
		m0 = m1
		var sv := SubViewport.new()
		sv.size = Vector2i(2400, 1350)
		sv.own_world_3d = true
		sv.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		sv.msaa_3d = Viewport.MSAA_4X
		add_child(sv)
		var we := WorldEnvironment.new()
		var en := Environment.new()
		en.background_mode = Environment.BG_COLOR
		en.background_color = Color(0.36, 0.4, 0.44)
		en.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
		en.ambient_light_color = Color(0.8, 0.85, 0.95)
		en.ambient_light_energy = 0.7
		we.environment = en
		sv.add_child(we)
		var su := DirectionalLight3D.new()
		su.rotation_degrees = Vector3(-42, 32, 0)
		su.light_energy = 1.4
		sv.add_child(su)
		var cam := Camera3D.new()
		cam.projection = Camera3D.PROJECTION_ORTHOGONAL
		cam.size = 4.5
		cam.position = Vector3(0, 0, 20)
		sv.add_child(cam)
		var adim := maxi(1, L.size() / 12)
		for i in 12:
			if i * adim >= L.size(): break
			var n: Node3D = (load(L[i * adim]) as PackedScene).instantiate()
			sv.add_child(n)
			var bb := AABB()
			var ilk := true
			for q in n.find_children("*", "MeshInstance3D", true, false):
				var a: AABB = (n.global_transform.affine_inverse() * q.global_transform) * q.get_aabb()
				bb = a if ilk else bb.merge(a)
				ilk = false
			var s := 1.5 / maxf(bb.get_longest_axis_size(), 0.001)
			var yer := Vector3(-3.0 + 2.0 * (i % 4), 1.5 - 1.5 * (i / 4), 0)
			n.transform = Transform3D(Basis.from_euler(Vector3(0.25, 0.7, 0)).scaled(Vector3.ONE * s), Vector3.ZERO)
			n.position = yer - n.basis * bb.get_center()
			if i < 1: print("SD ilk ", L[i * adim])
		await _w(1.0)
		await RenderingServer.frame_post_draw
		sv.get_texture().get_image().save_png("D:/Naruto 3D Game/_tmp/tokumu/sd_%s_%s.png" % [kl.get_file(), et])
		sv.queue_free()
	print("SD BITTI")
	get_tree().quit()
