extends Node
## Yaprak / çimen yanıp sönmesi: Konoha ağacına ve çimene sabit kamera, art arda 8 kare; pikselin parlaklığı kareler arası
## 0,3'ten fazla oynuyorsa "yanıp sönen". Kontur ekran efekti açık / kapalı ayrı sayılır.
var main: Node
var _sun: DirectionalLight3D
var _sun_xf: Transform3D
var _kilit := false


func _process(_dt: float) -> void:
	if _kilit and _sun:
		_sun.global_transform = _sun_xf


func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout


func _flick(tag: String) -> void:
	var ims: Array = []
	var cam0: Camera3D = get_viewport().get_camera_3d()
	var b0: Basis = cam0.global_transform.basis
	for i in 16:
		await _w(0.18)
		var im := get_viewport().get_texture().get_image()
		if i < 6:
			im.get_region(Rect2i(1000, 150, 700, 450)).save_png("../_tmp/flk/tam_%s_%02d.png" % [tag, i])
		im.resize(640, 345, Image.INTERPOLATE_BILINEAR)
		ims.append(im)
	var n := 0
	var mask := Image.create(640, 345, false, Image.FORMAT_RGB8)
	for y in 345:
		for x in 640:
			var lo := 9.0
			var hi := -9.0
			for im in ims:
				var l: float = (im as Image).get_pixel(x, y).get_luminance()
				lo = minf(lo, l)
				hi = maxf(hi, l)
			if hi - lo > 0.12:
				n += 1
				mask.set_pixel(x, y, Color(1, 0, 0))
			else:
				mask.set_pixel(x, y, (ims[0] as Image).get_pixel(x, y) * 0.5)
	mask.save_png("../_tmp/flk/flick_%s.png" % tag)
	(ims[0] as Image).save_png("../_tmp/flk/flick_%s_kare.png" % tag)
	for q in 16:
		(ims[q] as Image).save_png("../_tmp/flk/seq_%s_%02d.png" % [tag, q])
	print("FL %s yanıp sönen piksel %d (%.2f%%)" % [tag, n, 100.0 * n / (640.0 * 345.0)])


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2), "age": "adult"}
	main._start_new_game()
	while main.get("loading") != null:
		await _w(0.5)
	await _w(3.0)
	await main.fast_travel("konoha")
	await _w(8.0)
	Cheats.weather = "açık"
	Game.world.env.time_of_day = 0.45
	await _w(4.0)
	var tree: Node3D = null
	var best := 1e9
	var tc := Vector3.ZERO
	for g in get_tree().root.find_children("*", "GeometryInstance3D", true, false):
		var gi := g as GeometryInstance3D
		var m0: Material = gi.material_override
		if m0 == null and gi is MeshInstance3D and (gi as MeshInstance3D).mesh and (gi as MeshInstance3D).mesh.get_surface_count() > 0:
			for k in (gi as MeshInstance3D).mesh.get_surface_count():
				var mk := (gi as MeshInstance3D).mesh.surface_get_material(k)
				if mk is ShaderMaterial and (mk as ShaderMaterial).shader and (mk as ShaderMaterial).shader.resource_path.ends_with("anime_leaf.gdshader"):
					m0 = mk
		if m0 == null and gi is MultiMeshInstance3D and (gi as MultiMeshInstance3D).multimesh and (gi as MultiMeshInstance3D).multimesh.mesh:
			m0 = (gi as MultiMeshInstance3D).multimesh.mesh.surface_get_material(0)
		if gi is MeshInstance3D and not (m0 is ShaderMaterial and (m0 as ShaderMaterial).shader and (m0 as ShaderMaterial).shader.resource_path.ends_with("anime_leaf.gdshader")):
			continue
		if gi is MultiMeshInstance3D:
			var mmm: Mesh = (gi as MultiMeshInstance3D).multimesh.mesh if (gi as MultiMeshInstance3D).multimesh else null
			var ok := false
			if mmm:
				for k in mmm.get_surface_count():
					var mk2 := mmm.surface_get_material(k)
					if mk2 and String(mk2.resource_name).contains("leafcard"):
						ok = true
			if not ok or (gi as MultiMeshInstance3D).visibility_range_begin > 1.0:
				continue
			var c2 := gi.global_position
			var d2 := c2.distance_to(Game.player.global_position)
			if d2 < best:
				best = d2
				tree = gi
				tc = c2 + Vector3(0, 7, 0)
			continue
		if not gi is MeshInstance3D:
			continue
		var c := gi.global_transform * gi.get_aabb().get_center()
		var d := c.distance_to(Game.player.global_position)
		if d < best:
			best = d
			tree = gi
			tc = c
	if tree:
		var tp := tc + Vector3(14, 0, 10)
		tp.y = Game.terrain_height(tp.x, tp.z) + 1.0
		Game.player.global_position = tp
		await _w(4.0)
		tc.y = Game.terrain_height(tc.x, tc.z) + 7.0
	var cam := Camera3D.new()
	main.add_child(cam)
	cam.fov = 60
	cam.current = true
	var post = Game.world.env.post
	if is_instance_valid(post):
		post.get_parent().remove_child(post)
		cam.add_child(post)
		post.position = Vector3(0, 0, -0.5)
	Game.player.visible = false
	print("FL ağaç ", tree.name if tree else "yok", " oyuncu ", Game.player.global_position)
	if tree:
		var c := tc
		cam.global_position = c + Vector3(11, -4.5, 8)
		cam.look_at(c)
		post.visible = true
		await _w(2.0)
		Game.world.env.env.ssao_enabled = true
		get_viewport().msaa_3d = Viewport.MSAA_4X
		await _w(0.5)
		await _flick("normal")
		cam.global_position = c + Vector3(-12, -3.0, -9)
		cam.look_at(c)
		await _w(1.0)
		await _flick("arka_aci")
	get_tree().quit()
