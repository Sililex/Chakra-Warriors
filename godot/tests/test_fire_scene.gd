extends Node
## YENİ DÜNYA onay sahnesi: Ateş ormanı + nehir + şelale (Blender zemin dokuları, Blender gök/bulut, Blender su, Blender ağaç/örtü).
## Oyun açılır, eski dünya gizlenir, oyuncunun 600 m üstünde 400x400 m'lik sahne kurulur; 4 açı x gündüz / akşam / gece.
## Görüntü _tmp/fire_scene/*.png. Çıktı satırları "FS".
var main: Node
const SZ := 420.0
const STEP := 2.0
const CLIFF_Z := -70.0
const CLIFF_H := 30.3
var O: Vector3
var rng := RandomNumberGenerator.new()
var noise := FastNoiseLite.new()


func _w(s: float) -> void:
	await get_tree().create_timer(s).timeout


func river_x(z: float) -> float:
	return 18.0 * sin(z / 55.0) + 8.0 * sin(z / 23.0 + 1.0)


func pool_c() -> Vector2:
	return Vector2(river_x(CLIFF_Z + 14.0), CLIFF_Z + 14.0)


## arazi yüksekliği (yerel): yayvan tepeler, nehir yatağı, kayalık basamağı (üst plato), şelale havuzu
func h(x: float, z: float) -> float:
	var y := noise.get_noise_2d(x, z) * 9.0 + noise.get_noise_2d(x * 3.1, z * 3.1) * 1.6
	y += smoothstep(70.0, 200.0, absf(x)) * 30.0   # vadi yamaçları
	y += smoothstep(CLIFF_Z + 4.0, CLIFF_Z - 4.0, z) * CLIFF_H   # kayalık
	var dr := absf(x - river_x(z))
	y -= (1.0 - smoothstep(5.0, 11.0, dr)) * 3.2   # nehir yatağı
	# şelale modelinin oturduğu yer: zemin modelin altında kalsın (model kendi havuzunu / kayasını getirir)
	var fx := absf(x - river_x(CLIFF_Z))
	if fx < 27.0 and z > CLIFF_Z - 1.0 and z < CLIFF_Z + 30.0:
		y = minf(y, -0.6 - (1.0 - smoothstep(20.0, 27.0, fx)) * 2.0)
	return y


func water_y(z: float) -> float:
	return -1.9 + (CLIFF_H if z < CLIFF_Z else 0.0)


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 98, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.1, 0.15, 0.3), "skin": Color(0.9, 0.75, 0.6), "eye": Color(0.2, 0.2, 0.2), "age": "adult"}
	await main._start_new_game()
	await _w(2.0)
	Hud.close_dialog()
	if Interiors.inst.inside != "":
		Interiors.inst.exit()
		await _w(3.0)
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://../_tmp/fire_scene"))
	var env = main.world.env
	Game.settings["dark_night"] = false   # oyuncunun "zifiri gece" ayarı testte kapalı (normal gece)
	env.use_bl_sky()
	for c in main.world.get_children():
		if c != env and c is Node3D:
			c.visible = false
	for c in get_tree().current_scene.get_children():
		if c is Node3D and c != main.world and c != main.player:
			c.visible = false
	main.player.visible = false
	main.player.process_mode = Node.PROCESS_MODE_DISABLED
	O = main.player.global_position + Vector3(0, 600, 0)
	noise.seed = 7
	noise.frequency = 0.006
	noise.fractal_octaves = 3
	rng.seed = 11
	var root := Node3D.new()
	root.position = O
	get_tree().current_scene.add_child(root)
	var t0 := Time.get_ticks_msec()
	_terrain(root)
	_water(root)
	_falls(root)
	_cliffs(root)
	var nt := _trees(root)
	var ng := _cover(root)
	print("FS kuruldu ", Time.get_ticks_msec() - t0, " ms  ağaç ", nt, "  örtü ", ng)
	var cam := Camera3D.new()
	cam.far = 4000.0
	cam.fov = 62.0
	get_tree().current_scene.add_child(cam)
	cam.make_current()
	Hud.visible = false
	var pc := pool_c()
	var views := [
		[Vector3(pc.x + 10, h(pc.x + 10, pc.y + 70) + 6, pc.y + 70), Vector3(pc.x, CLIFF_H * 0.6, CLIFF_Z)],   # şelaleye bakış
		[Vector3(river_x(60) + 4, h(river_x(60) + 4, 60) + 2.5, 60), Vector3(river_x(140), 0, 140)],   # nehir boyunca aşağı
		[Vector3(-120, 60, 120), Vector3(0, 10, -40)],   # tepeden genel
		[Vector3(70, h(70, 20) + 1.7, 20), Vector3(140, h(140, -10) + 6, -10)],   # orman içi
	]
	var times := {"a_gunduz": 0.45, "b_aksam": 0.73, "c_gece": 0.9}
	for nm in times:
		env.time_of_day = times[nm]
		env.weather = "açık"
		env.overcast = 0.0
		await _w(1.5)
		for i in views.size():
			cam.global_position = O + views[i][0]
			cam.look_at(O + views[i][1])
			await _w(0.7)
			get_viewport().get_texture().get_image().save_png("res://../_tmp/fire_scene/%s_%d.png" % [nm, i])
	print("FS bitti")
	get_tree().quit()


func _terrain(root: Node3D) -> void:
	var n := int(SZ / STEP)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var pc := pool_c()
	for j in n + 1:
		for i in n + 1:
			var x := -SZ * 0.5 + i * STEP
			var z := -SZ * 0.5 + j * STEP
			var dr := absf(x - river_x(z))
			var forest := smoothstep(45.0, 75.0, absf(x)) * (0.6 + noise.get_noise_2d(x * 2.0 + 300, z * 2.0) * 0.8)
			var path := 1.0 - smoothstep(1.2, 2.6, absf(x - (river_x(z) + 26.0 + 6.0 * sin(z / 31.0))))
			var gravel := (1.0 - smoothstep(9.0, 13.0, dr)) * smoothstep(3.0, 6.0, dr)
			var dp := Vector2(x, z).distance_to(pc)
			var moss := (1.0 - smoothstep(12.0, 30.0, dp)) * 0.9 + (1.0 - smoothstep(10.0, 16.0, dr)) * 0.25
			st.set_color(Color(clampf(forest, 0, 1), path, clampf(gravel + (1.0 - smoothstep(14.0, 18.0, dp)) * 0.6, 0, 1), clampf(moss, 0, 1)))
			st.add_vertex(Vector3(x, h(x, z), z))
	for j in n:
		for i in n:
			var a := j * (n + 1) + i
			st.add_index(a)
			st.add_index(a + 1)
			st.add_index(a + n + 1)
			st.add_index(a + 1)
			st.add_index(a + n + 2)
			st.add_index(a + n + 1)
	st.generate_normals()
	var mi := MeshInstance3D.new()
	mi.mesh = st.commit()
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/terrain_bl.gdshader")
	var G := "res://assets/world_bl/ground/"
	m.set_shader_parameter("t_grass", load(G + "fire_grass.png"))
	m.set_shader_parameter("t_forest", load(G + "fire_forest_floor.png"))
	m.set_shader_parameter("t_path", load(G + "fire_path.png"))
	m.set_shader_parameter("t_gravel", load(G + "fire_gravel.png"))
	m.set_shader_parameter("t_moss", load(G + "fire_moss.png"))
	var rock := G + "earth_granite.png"
	m.set_shader_parameter("t_rock", load(rock) if ResourceLoader.exists(rock) else load(G + "fire_gravel.png"))
	m.set_shader_parameter("h_grass", load(G + "fire_grass_h.png"))
	m.set_shader_parameter("h_path", load(G + "fire_path_h.png"))
	m.set_shader_parameter("h_gravel", load(G + "fire_gravel_h.png"))
	m.set_shader_parameter("n_path", load(G + "fire_path_n.png"))
	mi.material_override = m
	root.add_child(mi)


func _water_mat(flow: Vector2) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/water_bl.gdshader")
	var W := "res://assets/world_bl/water/"
	m.set_shader_parameter("wave_n", load(W + "water_wave_n.png"))
	m.set_shader_parameter("glint_tex", load(W + "water_glint.png"))
	m.set_shader_parameter("foam_tex", load(W + "water_foam.png"))
	m.set_shader_parameter("flow_tex", load(W + "water_flow.png"))
	m.set_shader_parameter("flow", flow)
	m.set_shader_parameter("surface_displacement", 0.15)
	return m


## nehir şeridi: yatağı izleyen su yüzeyi (alt ve üst plato ayrı)
func _water(root: Node3D) -> void:
	for seg in [[-SZ * 0.5, CLIFF_Z - 15.0], [CLIFF_Z + 27.0, SZ * 0.5]]:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var z0: float = seg[0]
		var z1: float = seg[1]
		var k := int((z1 - z0) / 2.0)
		for j in k:
			var za := z0 + (z1 - z0) * j / k
			var zb := z0 + (z1 - z0) * (j + 1) / k
			var y := water_y((za + zb) * 0.5)
			var xa := river_x(za)
			var xb := river_x(zb)
			var w := 11.0
			var q := [Vector3(xa - w, y, za), Vector3(xa + w, y, za), Vector3(xb + w, y, zb), Vector3(xb - w, y, zb)]
			for idx in [0, 1, 2, 0, 2, 3]:
				st.set_normal(Vector3.UP)
				st.add_vertex(q[idx])
		var mi := MeshInstance3D.new()
		mi.mesh = st.commit()
		mi.material_override = _water_mat(Vector2(0, 1.4))
		root.add_child(mi)


func _load_glb(nm: String) -> Node3D:
	for d in ["res://assets/world_bl/nature/", "res://assets/world_bl/common/"]:
		if ResourceLoader.exists(d + nm + ".glb"):
			var n = (load(d + nm + ".glb") as PackedScene).instantiate()
			_vcol_fix(n)
			for ap in n.find_children("*", "AnimationPlayer", true, false):
				for an in ap.get_animation_list():
					if an.ends_with("_loop"):
						ap.get_animation(an).loop_mode = Animation.LOOP_LINEAR
						ap.play(an)
						break
			return n
	return null


func _falls(root: Node3D) -> void:
	var f := _load_glb("water_fall_m")
	if f == null:
		print("FS şelale modeli yok")
		return
	var x := river_x(CLIFF_Z)
	f.position = Vector3(x, -1.4, CLIFF_Z)
	root.add_child(f)
	var ab := AABB()
	for mi in f.find_children("*", "MeshInstance3D", true, false):
		ab = ab.merge((mi as MeshInstance3D).get_aabb())
	print("FS şelale boyu ", ab.size)


func _ok_tree(x: float, z: float) -> bool:
	if absf(x - river_x(z)) < 16.0 or absf(z - CLIFF_Z) < 9.0:
		return false
	if absf(x - (river_x(z) + 26.0 + 6.0 * sin(z / 31.0))) < 4.0:
		return false
	return true


func _trees(root: Node3D) -> int:
	var big := ["tree_konoha_giant_a", "tree_konoha_giant_b", "tree_konoha_giant_c"]
	var mid := ["tree_konoha_young_a", "tree_konoha_young_b", "flora_mese_A", "flora_mese_B", "flora_mese_C", "flora_kestane_A", "flora_kestane_B", "tree_broadleaf_a", "tree_broadleaf_b"]
	var cache := {}
	var cnt := 0
	for t in 900:
		var x := rng.randf_range(-SZ * 0.48, SZ * 0.48)
		var z := rng.randf_range(-SZ * 0.48, SZ * 0.48)
		if not _ok_tree(x, z):
			continue
		var dens := smoothstep(30.0, 80.0, absf(x - river_x(z))) * (0.5 + noise.get_noise_2d(x * 2.0 + 300, z * 2.0))
		if rng.randf() > dens:
			continue
		var pick: String = (big if rng.randf() < 0.18 else mid).pick_random()
		var n := _load_glb(pick)
		if n == null:
			n = _load_glb(mid.slice(2).pick_random())
		if n == null:
			continue
		n.position = Vector3(x, h(x, z) - 0.3, z)
		n.rotation.y = rng.randf() * TAU
		n.scale = Vector3.ONE * rng.randf_range(0.85, 1.2)
		root.add_child(n)
		cnt += 1
		cache[pick] = true
	return cnt


## zemin örtüsü: Blender çimen / eğrelti / çiçek / saz (MultiMesh)
func _cover(root: Node3D) -> int:
	var kinds := {
		"gc_grass_short_a": [9000, "meadow"], "gc_grass_short_b": [7000, "meadow"], "gc_grass_short_c": [5000, "meadow"],
		"gc_flowers_wild_a": [900, "meadow"], "gc_flowers_wild_b": [700, "meadow"], "gc_flowers_wild_c": [600, "meadow"],
		"gc_fern_a": [2500, "forest"], "gc_fern_b": [2000, "forest"], "gc_leaf_litter_a": [1500, "forest"], "gc_mushrooms_a": [300, "forest"],
		"gc_moss_mound_a": [500, "wet"], "gc_reeds_a": [1200, "bank"], "gc_reeds_b": [900, "bank"],
		"gc_grass_tall_a": [1500, "meadow"], "gc_clover_patch": [1500, "meadow"], "gc_twigs_a": [400, "forest"], "gc_leaf_litter_b": [1200, "forest"],
	}
	var total := 0
	var any := false
	for k in kinds:
		var n := _load_glb(k)
		if n == null:
			continue
		any = true
		var meshes := n.find_children("*", "MeshInstance3D", true, false)
		if meshes.is_empty():
			continue
		var src := meshes[0] as MeshInstance3D
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = src.mesh
		var xs: Array[Transform3D] = []
		var want: int = int(kinds[k][0] * 2.5)
		var zone: String = kinds[k][1]
		var tries := 0
		while xs.size() < want and tries < want * 6:
			tries += 1
			var x := rng.randf_range(-SZ * 0.48, SZ * 0.48)
			var z := rng.randf_range(-SZ * 0.48, SZ * 0.48)
			var dr := absf(x - river_x(z))
			var fo := smoothstep(45.0, 75.0, absf(x))
			var ok := false
			match zone:
				"meadow": ok = dr > 13.0 and fo < 0.5 and absf(x - (river_x(z) + 26.0 + 6.0 * sin(z / 31.0))) > 2.6
				"forest": ok = fo > 0.4
				"bank": ok = dr > 9.0 and dr < 14.0
				"wet": ok = Vector2(x, z).distance_to(pool_c()) < 30.0 and dr > 10.0
			if not ok or absf(z - CLIFF_Z) < 5.0:
				continue
			var b := Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3.ONE * rng.randf_range(0.8, 1.3))
			xs.append(Transform3D(b, Vector3(x, h(x, z) - 0.05, z)))
		mm.instance_count = xs.size()
		for i in xs.size():
			mm.set_instance_transform(i, xs[i])
		var mmi := MultiMeshInstance3D.new()
		mmi.multimesh = mm
		var gm := ShaderMaterial.new()
		gm.shader = load("res://shaders/gc_wind.gdshader")
		gm.set_shader_parameter("sway", 0.25 if k.contains("tall") or k.contains("reeds") else 0.1)
		mmi.material_override = gm
		mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		root.add_child(mmi)
		total += xs.size()
		n.free()
	if not any:
		var n := _load_glb("grass_tuft")
		if n:
			print("FS örtü yok, eski çimen")
			n.free()
	return total


## kayalık: arazi basamağının önüne granit kayalık modülleri (40 m genişlik), şelalenin iki yanından dışa doğru dizilir;
## alt kısmı toprağa gömülü, ön tepe kenarı platoyla aynı boyda (modelin kendi sınır kutusundan ölçülür)
func _cliffs(root: Node3D) -> void:
	var fx := river_x(CLIFF_Z)
	var i := 0
	for side in [-1.0, 1.0]:
		var off := 26.0 + 20.0
		while off < SZ * 0.55:
			var nm: String = "cliff_granite_grey_" + ["b", "c"][i % 2]
			var n := _load_glb(nm)
			if n:
				root.add_child(n)
				n.position = Vector3(fx + side * off, 0, CLIFF_Z + 9.0)
				var top := _front_top(n)
				n.position.y = CLIFF_H + 0.5 - top
				if i < 2:
					var ab3 := AABB()
					for mi in n.find_children("*", "MeshInstance3D", true, false):
						ab3 = ab3.merge((mi as MeshInstance3D).global_transform * (mi as MeshInstance3D).get_aabb())
					print("FS kaya ", nm, " top ", top, " poz ", n.global_position, " kutu ", ab3)
			off += 40.0
			i += 1


func _load_glb_dir(d: String, nm: String) -> Node3D:
	if ResourceLoader.exists(d + nm + ".glb"):
		return (load(d + nm + ".glb") as PackedScene).instantiate()
	return null


## glTF COLOR_0: Blender'da köşe rengiyle boyanan parçalar (çam, çatlak, cel tonu) Godot'ta rengi çarpan olarak kullansın
func _vcol_fix(n: Node) -> void:
	for mi in n.find_children("*", "MeshInstance3D", true, false):
		var m3 := mi as MeshInstance3D
		if m3.mesh == null:
			continue
		for si in m3.mesh.get_surface_count():
			if m3.mesh.surface_get_format(si) & Mesh.ARRAY_FORMAT_COLOR:
				var mat = m3.mesh.surface_get_material(si)
				if mat is StandardMaterial3D:
					mat.vertex_color_use_as_albedo = true


## modülün ön tepe kenarı (yerel y): kaya gövdesinin ön 14 m'lik şeridindeki köşelerin en yükseği (arkadaki tepe yamacı sayılmaz)
func _front_top(n: Node3D) -> float:
	var best := -1e9
	for mi in n.find_children("*", "MeshInstance3D", true, false):
		var m3 := mi as MeshInstance3D
		if m3.mesh == null or not String(m3.name).to_lower().contains("wall"):
			continue
		var xf := n.global_transform.affine_inverse() * m3.global_transform
		var zmax := -1e9
		var pts: Array[Vector3] = []
		for si in m3.mesh.get_surface_count():
			for v in m3.mesh.surface_get_arrays(si)[Mesh.ARRAY_VERTEX]:
				var q: Vector3 = xf * v
				pts.append(q)
				zmax = maxf(zmax, q.z)
		for q in pts:
			if q.z > zmax - 14.0:
				best = maxf(best, q.y)
	return best if best > -1e8 else 70.0
