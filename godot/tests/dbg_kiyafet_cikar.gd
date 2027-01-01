extends Node
## Oyundaki kıyafet setlerinin ağlarını (olduğu gibi) ve oyun görüntülerini çıkarır: _tmp/kiyafet_bl/oyun/<set>_<m|f>/
## Çalıştır: AD=appdata_kul bash _tmp/sinav/kos3.sh dbg_kiyafet_cikar kiyafet_cikar 120 TEST_ALANI=1   (IDS=set_a,set_b  CINS=m,f)
var main: Node
var kam_yon := 0.0
const OUT := "D:/Naruto 3D Game/_tmp/kiyafet_bl/oyun/"


func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout


func _tf(t: Transform3D) -> Array:
	return [t.basis.x.x, t.basis.x.y, t.basis.x.z, t.basis.y.x, t.basis.y.y, t.basis.y.z, t.basis.z.x, t.basis.z.y, t.basis.z.z, t.origin.x, t.origin.y, t.origin.z]


func _mat(m: Material, dir: String, tag: String) -> Dictionary:
	var d := {}
	if m == null:
		return d
	d["sinif"] = m.get_class()
	if m is ShaderMaterial:
		d["shader"] = m.shader.resource_path if m.shader else ""
		var pr := {}
		for u in (m.shader.get_shader_uniform_list() if m.shader else []):
			var v = m.get_shader_parameter(u["name"])
			if v == null:
				continue
			if v is Texture2D:
				var im: Image = v.get_image()
				if im:
					if im.is_compressed():
						im.decompress()
					im.save_png(dir + tag + "_" + String(u["name"]) + ".png")
				pr[u["name"]] = "doku:" + tag + "_" + String(u["name"]) + ".png"
			else:
				pr[u["name"]] = str(v)
		d["par"] = pr
	elif m is BaseMaterial3D:
		d["renk"] = str(m.albedo_color)
		d["kose_rengi"] = m.vertex_color_use_as_albedo
		if m.albedo_texture:
			var im2: Image = m.albedo_texture.get_image()
			if im2:
				if im2.is_compressed():
					im2.decompress()
				im2.save_png(dir + tag + "_albedo.png")
				d["doku"] = tag + "_albedo.png"
	return d


func _dok(m, dir: String) -> void:
	var sk: Skeleton3D = m.skel
	var J := {"kemik": [], "ag": [], "model": _tf(m.global_transform), "iskelet": _tf(sk.global_transform)}
	for b in sk.get_bone_count():
		J["kemik"].append({"ad": sk.get_bone_name(b), "eb": sk.get_bone_parent(b), "din": _tf(sk.get_bone_global_rest(b)), "poz": _tf(sk.get_bone_global_pose(b))})
	var f := FileAccess.open(dir + "veri.bin", FileAccess.WRITE)
	var n := 0
	for mi in m.find_children("*", "MeshInstance3D", true, false):
		if mi.mesh == null:
			continue
		var e := {"ad": String(mi.name), "yol": String(m.get_path_to(mi)), "gor": mi.is_visible_in_tree(), "tf": _tf(mi.global_transform), "ust": String(mi.get_parent().name), "ust_sinif": mi.get_parent().get_class(), "yuz": []}
		if mi.get_parent() is BoneAttachment3D:
			e["kemik"] = String(mi.get_parent().bone_name)
		if mi.skin:
			var bn := []
			for i in mi.skin.get_bind_count():
				bn.append([String(mi.skin.get_bind_name(i)), mi.skin.get_bind_bone(i), _tf(mi.skin.get_bind_pose(i))])
			e["bag"] = bn
		for s in mi.mesh.get_surface_count():
			var a: Array = mi.mesh.surface_get_arrays(s)
			var y := {"tip": mi.mesh.surface_get_primitive_type(s) if mi.mesh is ArrayMesh else 3}
			for q in [["v", Mesh.ARRAY_VERTEX], ["n", Mesh.ARRAY_NORMAL], ["c", Mesh.ARRAY_COLOR], ["uv", Mesh.ARRAY_TEX_UV], ["uv2", Mesh.ARRAY_TEX_UV2], ["b", Mesh.ARRAY_BONES], ["w", Mesh.ARRAY_WEIGHTS], ["i", Mesh.ARRAY_INDEX]]:
				var x = a[q[1]]
				if x == null or x.size() == 0:
					continue
				var by: PackedByteArray = x.to_byte_array()
				y[q[0]] = [f.get_position(), by.size(), type_string(typeof(x)), x.size()]
				f.store_buffer(by)
			var mt: Material = mi.material_override if mi.material_override else mi.get_active_material(s)
			y["mat"] = _mat(mt, dir, "m%d_%d" % [n, s])
			e["yuz"].append(y)
		if mi.material_overlay:
			e["kaplama"] = _mat(mi.material_overlay, dir, "k%d" % n)
		J["ag"].append(e)
		n += 1
	f.close()
	var g := FileAccess.open(dir + "veri.json", FileAccess.WRITE)
	g.store_string(JSON.stringify(J))
	g.close()
	print("CIKAR %s ag=%d" % [dir.get_file() if dir.get_file() != "" else dir, n])


func _poz(m, dir: String, ad: String) -> void:
	var sk: Skeleton3D = m.skel
	var P := []
	for b in sk.get_bone_count():
		P.append(_tf(sk.get_bone_global_pose(b)))
	var g := FileAccess.open(dir + "poz_" + ad + ".json", FileAccess.WRITE)
	g.store_string(JSON.stringify({"poz": P, "iskelet": _tf(sk.global_transform), "model": _tf(m.global_transform)}))
	g.close()


func _cek(cc: Camera3D, m, dir: String, ad: String, yaw: float, el: float, cy: float, boy: float, cx := 0.0) -> void:
	# Blender'dakiyle aynı kamera: dik izdüşüm, merkez (cx, cy), görüş yüksekliği boy; yaw 0 = önden
	# model döner, kamera ve güneş sabit: ışık her açıda kameranın sol üstünden
	m.rotation.y = kam_yon + PI - yaw
	await get_tree().process_frame
	var kd := Vector3(sin(kam_yon), 0, cos(kam_yon))
	var ks: Vector3 = Vector3.UP.cross(kd).normalized()
	var c: Vector3 = m.global_position + Vector3.UP * cy + ks * cx * cos(yaw)
	var d := kd * cos(el) + Vector3.UP * sin(el)
	cc.projection = Camera3D.PROJECTION_ORTHOGONAL
	cc.size = boy
	cc.near = 0.05
	cc.far = 40.0
	cc.global_position = c + d * 5.0
	cc.look_at(c, Vector3.UP)
	await get_tree().process_frame
	await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var im: Image = get_viewport().get_texture().get_image()
	im.convert(Image.FORMAT_RGB8)
	var h := im.get_height()
	var w := im.get_width()
	var ew := int(h * 0.62)
	im.get_region(Rect2i(w / 2 - ew / 2, 0, ew, h)).save_png(dir + "oyun_" + ad + ".png")


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "kısa", "hair": Color(0.12, 0.1, 0.1), "top": Color(0.32, 0.36, 0.42), "pants": Color(0.22, 0.24, 0.28), "skin": Color(0.9, 0.72, 0.58), "eye": Color(0.2, 0.2, 0.2)}
	main._start_new_game()
	Hud.show_game_hud(false)
	var pl = main.player
	pl.respawn(Game.TEST_BAHCE + Vector3(0, 0.3, 0))
	await _w(2.5)
	Hud.close_dialog()
	pl.input_locked = 99.0
	main.world.env.time_of_day = 0.42
	var cc := Camera3D.new()
	main.add_child(cc)
	cc.current = true
	main.world.env.time_of_day = 0.5
	await _w(3.0)
	var yer := Game.TEST_BAHCE + Vector3(30, 1500, 0)
	var en := Environment.new()
	en.background_mode = Environment.BG_COLOR
	en.background_color = Color(0.835, 0.855, 0.865)
	en.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	en.ambient_light_color = Color(0.62, 0.64, 0.7)
	en.ambient_light_energy = 0.6
	cc.environment = en
	cc.global_position = yer + Vector3(0, 1, 5)
	await _w(1.5)
	for dl in main.find_children("*", "DirectionalLight3D", true, false):
		if dl.visible:
			var sd: Vector3 = dl.global_transform.basis.z
			print("GUNES %s yon %s renk %s guc %.2f" % [dl.name, str(sd), str(dl.light_color), dl.light_energy])
			if dl.light_energy > 0.2 and kam_yon == 0.0:
				kam_yon = atan2(sd.x, sd.z) + deg_to_rad(40.0)
	var ids := (OS.get_environment("IDS") if OS.get_environment("IDS") != "" else "set_chunin,set_genin,set_anbu,set_akatsuki,set_suna").split(",")
	var cins := (OS.get_environment("CINS") if OS.get_environment("CINS") != "" else "m,f").split(",")
	for sid in ids:
		for g in cins:
			var dir: String = OUT + sid + "_" + g + "/"
			DirAccess.make_dir_recursive_absolute(dir)
			var lk := {"gender": g, "hair_style": "kısa", "hair": Color(0.12, 0.1, 0.1), "eye": Color(0.2, 0.2, 0.2), "skin": Color(0.9, 0.72, 0.58), "top": Color(0.32, 0.36, 0.42), "top2": Color(0.32, 0.36, 0.42), "pants": Color(0.22, 0.24, 0.28), "face_id": 0, "age": "adult"}
			Gear.preview_set_look(lk, sid)
			var m = CharacterModel.new()
			main.add_child(m)
			m.global_position = yer
			m.setup(lk)
			for _i in 40:
				if m.anim != null:
					break
				await get_tree().process_frame
			m.play("idle", 0.0, 1.0, true)
			await _w(1.0)
			_dok(m, dir)
			m.set_process(false)
			if m.anim:
				m.anim.pause()
			_poz(m, dir, "durus")
			var B := deg_to_rad(1.0)
			for q in [["on", 0.0, 3.0, 0.90, 1.95], ["uc", 35.0, 6.0, 0.90, 1.95], ["yan", 90.0, 3.0, 0.90, 1.95], ["arka", 180.0, 5.0, 0.90, 1.95]]:
				await _cek(cc, m, dir, q[0], q[1] * B, q[2] * B, q[3], q[4])
			await _cek(cc, m, dir, "y1", 22.0 * B, 8.0 * B, 1.38 if g == "m" else 1.26, 0.55, 0.05)
			await _cek(cc, m, dir, "y2", 202.0 * B, 14.0 * B, 1.38 if g == "m" else 1.26, 0.55, 0.05)
			m.set_process(true)
			if m.anim:
				m.anim.play()
			m.play("run", 0.0, 1.0, true)
			await _w(1.3)
			m.set_process(false)
			if m.anim:
				m.anim.pause()
			_poz(m, dir, "kosu")
			for q in [["kon", 18.0, 5.0, 0.90, 1.95], ["kar", 145.0, 8.0, 0.90, 1.95]]:
				await _cek(cc, m, dir, q[0], q[1] * B, q[2] * B, q[3], q[4])
			print("CEKILDI %s %s" % [sid, g])
			m.queue_free()
			await get_tree().process_frame
	print("CIKAR_BITTI")
	get_tree().quit()
