extends Node
## Yaşayan yüz yakın çekim (2026-12-23): menüde, dünya kurulmadan; her ifade / bakış tek karede -> _tmp/yuz/<kişi>.png
var main: Node


func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout


func _ready() -> void:
	await get_tree().process_frame
	await _w(1.0)
	var vp := SubViewport.new()
	vp.own_world_3d = true
	vp.size = Vector2i(560, 620)
	vp.msaa_3d = Viewport.MSAA_4X
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(vp)
	var we := WorldEnvironment.new()
	var en := Environment.new()
	en.background_mode = Environment.BG_COLOR
	en.background_color = Color(0.45, 0.55, 0.62)
	en.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	en.ambient_light_color = Color(0.8, 0.82, 0.9)
	en.ambient_light_energy = 0.7
	we.environment = en
	vp.add_child(we)
	var li := DirectionalLight3D.new()
	li.rotation_degrees = Vector3(-35, 200, 0)
	vp.add_child(li)
	var cam := Camera3D.new()
	vp.add_child(cam)
	cam.fov = 22
	cam.current = true
	var hedef := Node3D.new()
	vp.add_child(hedef)
	DirAccess.make_dir_recursive_absolute("D:/Naruto 3D Game/_tmp/yuz")
	var kisi := {"erkek": {"gender": "m", "hair_style": "diken"}, "kadin": {"gender": "f", "hair_style": "uzun"}}
	for ad in kisi:
		var m := CharacterModel.new()
		vp.add_child(m)
		var lk: Dictionary = {"hair": Color(0.08, 0.08, 0.1), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.25, 0.45, 0.8), "village": "konoha", "age": "adult", "top": Color(0.2, 0.2, 0.25), "pants": Color(0.15, 0.15, 0.17)}
		lk.merge(kisi[ad], true)
		m.setup(lk)
		await _w(2.0)
		var fm: MeshInstance3D = m.face_mi
		var fc = m.get_meta("face_ctl", null)
		print("YZ %s şekilli yüz %s, denetçi %s" % [ad, fm.mesh.has_meta("sekil"), fc != null])
		var hc: Vector3 = m.global_transform * m._head_center()
		cam.global_position = hc + Vector3(0.0, 0.03, -0.95)
		cam.look_at(hc + Vector3(0, 0.02, 0), Vector3.UP)
		var top := Image.create(560 * 5, 620 * 2, false, Image.FORMAT_RGB8)
		var i := 0
		# elle: denetçi kapalı, ağırlıklar doğrudan
		fc.set_process(false)
		for d in [["duz", Vector4(0, 0, 0, 0), Vector4.ZERO], ["kapali", Vector4(0, 1, 0, 0), Vector4.ZERO], ["ofke", Vector4(0, 0, 1, 0), Vector4.ZERO],
				["gulme", Vector4(0.2, 0.15, 0, 1), Vector4.ZERO], ["uzgun", Vector4(0, 0.1, 0, 0), Vector4(1, 0, 0, 0)], ["konusma", Vector4(0.8, 0, 0, 0), Vector4.ZERO],
				["sol_bak", Vector4(0, 0, 0, 0), Vector4(0, 0.0042, 0, 0)], ["sag_yukari", Vector4(0, 0, 0, 0), Vector4(0, -0.0042, 0.0024, 0)]]:
			fm.set_instance_shader_parameter("ifade", d[1])
			fm.set_instance_shader_parameter("ifade2", d[2])
			await _w(0.12)
			await RenderingServer.frame_post_draw
			var im := vp.get_texture().get_image()
			im.convert(Image.FORMAT_RGB8)
			top.blit_rect(im, Rect2i(0, 0, 560, 620), Vector2i(i % 5 * 560, i / 5 * 620))
			i += 1
		# gerçek denetçi: soldaki / sağdaki hedefe bakış (baş + göz)
		fc.set_process(true)
		m.fight_on = true
		for x in [-1.8, 1.8]:
			hedef.global_position = hc + Vector3(x, 0.4, -2.0) - Vector3.UP * 1.6
			fc._ara = 1e9
			fc.hedef = hedef
			fc.hedef_p = Vector3.ZERO
			await _w(0.9)
			print("YZ %s hedef x %.1f baş payı %.2f göz %s yön %s" % [ad, x, m.overlay.look_w, fc._goz, m.overlay.look_dir])
			await RenderingServer.frame_post_draw
			var im2 := vp.get_texture().get_image()
			im2.convert(Image.FORMAT_RGB8)
			top.blit_rect(im2, Rect2i(0, 0, 560, 620), Vector2i(i % 5 * 560, i / 5 * 620))
			i += 1
		top.save_jpg("D:/Naruto 3D Game/_tmp/yuz/%s.jpg" % ad, 0.88)
		m.queue_free()
		await _w(0.2)
	print("YZ bitti")
	get_tree().quit()
