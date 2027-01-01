extends Node
## YENİ DÜNYA adım 2 onayı: 6 bölge yer görüntüsü (Suna çölü, Kumo kayalığı, Ame bataklığı, Taki şelalesi, Yu sıcak su, Don karı).
## Her bölge 400x400 m sahne: bölgenin Blender zemin dokuları + ağaç + örtü + büyük kaya; 2 açı gündüz + 1 akşam.
## Görüntü _tmp/region_scene/<bölge>_<açı>.png. Çıktı satırları "RS".
var main: Node
const SZ := 400.0
const STEP := 2.0
var O: Vector3
var rng := RandomNumberGenerator.new()
var noise := FastNoiseLite.new()
var cfg: Dictionary
var cache := {}
var raw := false   # true: göl çukuru olmadan yükseklik (su seviyesi hesabı)

const G := "res://assets/world_bl/ground/"

var REGIONS := {
	"suna": {
		"tex": ["wind_sand_ripple", "wind_sand_hard", "wind_sandstone_pave", "wind_clay_cracked", "wind_salt_crust", "wind_canyon_rock"],
		"relief": "dunes", "amp": 9.0, "pond": 22.0, "pond_y": -1.2,
		"trees": [["palm_oasis_a", 0.5], ["palm_oasis_b", 0.3], ["date_palm_a", 0.2]], "tree_n": 60, "tree_zone": "pond",
		"cover": {"gc_wind_shrub_a": [900, "dry"], "gc_wind_shrub_b": [700, "dry"], "gc_wind_succulent_a": [400, "dry"], "gc_wind_succulent_b": [300, "dry"],
			"gc_wind_tumble_twigs": [500, "dry"], "gc_wind_bones": [40, "dry"], "gc_wind_oasis_grass": [6000, "bank"]},
		"cliffs": ["cliff_canyon_red_a", "cliff_canyon_red_b", "cliff_canyon_red_c"], "cliff_n": 7, "props": [["talus_canyon", 10]],
		"weather": "açık",
	},
	"kumo": {
		"tex": ["earth_alpine_grass", "lightning_crag_moss", "earth_stone_step", "earth_scree", "lightning_crag_moss", "lightning_crag"],
		"relief": "crag", "amp": 22.0,
		"trees": [["pine_coast_wind_a", 0.5], ["pine_coast_wind_b", 0.5]], "tree_n": 120, "tree_zone": "any",
		"cover": {"gc_lightning_grass": [12000, "open"], "gc_lightning_moss_cushion": [1500, "open"], "gc_lightning_glass_shards": [150, "open"],
			"gc_earth_grass_a": [5000, "open"], "gc_earth_edelweiss": [600, "open"], "gc_earth_scree": [500, "open"]},
		"needles": ["rock_needle_karst_a", "rock_needle_karst_b", "rock_needle_karst_c"], "needle_n": 16,
		"cliffs": ["cliff_crag_pale_a", "cliff_crag_pale_b", "cliff_crag_pale_c"], "cliff_n": 4, "props": [["talus_crag", 10]],
		"weather": "açık",
	},
	"ame": {
		"tex": ["water_swamp_mud", "water_moss", "rain_wet_concrete", "water_wet_stone", "water_moss", "water_wet_stone"],
		"relief": "flat", "amp": 3.0, "pond": 60.0, "pond_y": -0.6,
		"trees": [["dead_tree_ame_a", 0.35], ["dead_tree_ame_b", 0.35], ["dead_tree_ame_c", 0.3]], "tree_n": 70, "tree_zone": "any",
		"cover": {"gc_water_swamp_reeds": [5000, "bank"], "gc_water_marsh_grass_a": [6000, "open"], "gc_water_marsh_grass_b": [5000, "open"],
			"gc_rain_dead_grass": [3000, "open"], "gc_rain_wet_weed": [2500, "open"], "gc_rain_algae_mat": [600, "bank"], "gc_rain_scrap": [80, "open"]},
		"props": [["mangrove_a", 8], ["mangrove_b", 8]],
		"weather": "yağmur",
	},
	"taki": {
		"tex": ["fire_grass", "fire_forest_floor", "fire_path", "fire_gravel", "falls_wet_moss_rock", "falls_wet_moss_rock"],
		"relief": "valley", "amp": 8.0, "pond": 40.0, "pond_y": -1.6,
		"trees": [["tree_konoha_giant_a", 0.2], ["tree_konoha_giant_b", 0.2], ["willow_a", 0.15], ["willow_b", 0.15], ["flora_mese_A", 0.15], ["flora_mese_B", 0.15]], "tree_n": 140, "tree_zone": "away",
		"cover": {"gc_falls_fern_large": [2500, "open"], "gc_falls_drip_moss": [1500, "bank"], "gc_grass_short_a": [9000, "open"], "gc_grass_short_b": [7000, "open"],
			"gc_fern_a": [2500, "open"], "gc_moss_mound_a": [800, "bank"], "gc_reeds_a": [1500, "bank"]},
		"hero": "tree_hero_taki", "falls": "water_fall_l",
		"props": [["granite_mass_a", 4], ["granite_mass_b", 4]],
		"weather": "açık",
	},
	"yu": {
		"tex": ["grass_dry", "hot_momiji", "fire_path", "hot_sulphur", "hot_travertine", "earth_slag"],
		"relief": "hills", "amp": 14.0, "pond": 24.0, "pond_y": -0.8, "hot": true,
		"trees": [["momiji_big_a", 0.35], ["momiji_big_b", 0.35], ["momiji_big_c", 0.3]], "tree_n": 110, "tree_zone": "away",
		"cover": {"gc_hot_momiji_carpet": [4000, "open"], "gc_hot_sulphur_bits": [800, "bank"], "gc_hot_steam_rocks": [120, "bank"],
			"gc_grass_short_a": [5000, "open"], "gc_grass_dry_a": [3000, "open"], "gc_fern_a": [1200, "open"]},
		"cliffs": ["cliff_basalt_dark_a", "cliff_basalt_dark_b", "cliff_basalt_dark_c"], "cliff_n": 4, "props": [["talus_volcanic", 8]],
		"weather": "açık",
	},
	"don": {
		"tex": ["frost_snow", "frost_tundra", "frost_snow_packed", "frost_ice", "frost_tundra", "earth_granite"],
		"relief": "hills", "amp": 18.0,
		"trees": [["pine_snow_a", 0.35], ["pine_snow_b", 0.35], ["pine_snow_c", 0.2], ["birch_tundra_a", 0.05], ["birch_tundra_b", 0.05]], "tree_n": 160, "tree_zone": "any",
		"cover": {"gc_frost_snow_grass": [6000, "open"], "gc_frost_tundra_sedge": [4000, "open"], "gc_frost_shrub": [700, "open"],
			"gc_frost_snow_clumps": [1200, "open"], "gc_frost_flowers": [500, "open"]},
		"props": [["talus_ice", 6], ["granite_mass_a", 3]],
		"weather": "kar",
	},
}


func _w(s: float) -> void:
	await get_tree().create_timer(s).timeout


func h(x: float, z: float) -> float:
	var a: float = cfg.amp
	var y := 0.0
	match cfg.relief:
		"dunes":
			var r := 1.0 - absf(noise.get_noise_2d(x * 0.8, z * 0.35))
			y = pow(r, 3.0) * a + noise.get_noise_2d(x, z) * a * 0.5
		"crag":
			var r2 := 1.0 - absf(noise.get_noise_2d(x * 0.9, z * 0.9))
			y = pow(r2, 2.0) * a + noise.get_noise_2d(x * 2.5, z * 2.5) * 3.0
		"valley":
			y = noise.get_noise_2d(x, z) * a + smoothstep(60.0, 190.0, absf(x)) * 26.0
			y -= (1.0 - smoothstep(6.0, 14.0, absf(x - _rx(z)))) * 3.0
		"flat":
			y = noise.get_noise_2d(x, z) * a
		_:
			y = noise.get_noise_2d(x, z) * a + noise.get_noise_2d(x * 3.0, z * 3.0) * a * 0.15
	if cfg.has("pond") and not raw:
		# göl: çevresi su seviyesinin hemen üstüne yumuşakça düzlenir (kıyı), içi yatak
		var d := Vector2(x, z).length()
		var r0: float = cfg.pond
		y = lerpf(y, float(cfg.pond_y) + 0.5, 1.0 - smoothstep(r0 * 1.15, r0 * 1.8, d))
		y = lerpf(y, float(cfg.pond_y) - 1.6, 1.0 - smoothstep(r0 * 0.8, r0 * 1.05, d))
	return y


func _rx(z: float) -> float:   # Taki nehri
	return 10.0 * sin(z / 50.0)


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 98, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.1, 0.15, 0.3), "skin": Color(0.9, 0.75, 0.6), "eye": Color(0.2, 0.2, 0.2), "age": "adult"}
	await main._start_new_game()
	await _w(2.0)
	Hud.close_dialog()
	if Interiors.inst.inside != "":
		Interiors.inst.exit()
		await _w(3.0)
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://../_tmp/region_scene"))
	var env = main.world.env
	Game.settings["dark_night"] = false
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
	var cam := Camera3D.new()
	cam.far = 4000.0
	cam.fov = 62.0
	get_tree().current_scene.add_child(cam)
	cam.make_current()
	Hud.visible = false
	var only := OS.get_environment("REGION")
	for nm in REGIONS:
		if only != "" and not (nm in only.split(",")):
			continue
		cfg = REGIONS[nm]
		noise.seed = nm.hash() & 0xffff
		noise.frequency = 0.007
		noise.fractal_octaves = 3
		rng.seed = nm.hash()
		var root := Node3D.new()
		root.position = O
		get_tree().current_scene.add_child(root)
		var t0 := Time.get_ticks_msec()
		if cfg.has("pond"):
			# su seviyesi: göl çevresi halkasının (1.25-1.6 r) en alçak yeri - 0.4 m; böylece su hiçbir yerde arazinin üstünde taşmaz
			raw = true
			var sum := 0.0
			for k in 96:
				var a := TAU * k / 96.0
				sum += h(cos(a) * cfg.pond * 1.3, sin(a) * cfg.pond * 1.3)
			raw = false
			cfg.pond_y = sum / 96.0 - 0.3   # çevrenin ortalaması: kıyı düzlenir, su ne çukurda ne havada
		_terrain(root)
		if cfg.has("pond"):
			_pond(root)
		if cfg.has("falls"):
			_falls(root)
		if cfg.has("cliffs"):
			_cliffs(root)
		if cfg.has("needles"):
			_needles(root)
		if cfg.has("hero"):
			_put(root, cfg.hero, Vector3(55, 0, 20), 1.0)
		for p in cfg.get("props", []):
			for i in int(p[1]):
				var a := rng.randf() * TAU
				var rr := rng.randf_range(40.0, 170.0)
				_put(root, p[0], Vector3(cos(a) * rr, 0, sin(a) * rr), rng.randf_range(0.8, 1.3))
		var nt := _trees(root)
		var ng := _cover(root)
		print("RS ", nm, " kuruldu ", Time.get_ticks_msec() - t0, " ms  ağaç ", nt, "  örtü ", ng)
		var views := _views(nm)
		Cheats.weather = cfg.weather   # oyunun kendi bölge havası testi bozmasın
		env.weather = cfg.weather
		env.overcast = 0.85 if cfg.weather == "yağmur" else (0.5 if cfg.weather == "kar" else 0.0)
		await _w(4.0)   # önceki bölgenin yağmur damlaları dinsin
		var times := {"a": 0.42, "b": 0.71}
		for tn in times:
			env.time_of_day = times[tn]
			await _w(1.5)
			for i in views.size():
				if tn == "b" and i > 0:
					continue
				cam.global_position = O + views[i][0]
				cam.look_at(O + views[i][1])
				await _w(0.8)
				get_viewport().get_texture().get_image().save_png("res://../_tmp/region_scene/%s_%s%d.png" % [nm, tn, i])
		root.queue_free()
		await _w(0.5)
	Cheats.weather = ""
	print("RS bitti")
	get_tree().quit()


func _views(nm: String) -> Array:
	match nm:
		"taki":
			return [[Vector3(-30, h(-30, 120) + 4, 120), Vector3(10, 30, -60)], [Vector3(20, h(20, 60) + 2, 60), Vector3(55, 30, 20)]]
		"suna":
			return [[Vector3(-60, h(-60, 70) + 3, 70), Vector3(10, 2, -10)], [Vector3(30, 26, -150), Vector3(-40, 5, 80)]]
		"ame":
			return [[Vector3(-35, h(-35, 75) + 7, 75), Vector3(0, -1, -10)], [Vector3(60, h(60, -120) + 2, -120), Vector3(0, 3, 0)]]
		"kumo":
			return [[Vector3(-20, h(-20, 30) + 14, 30), Vector3(-120, 40, -120)], [Vector3(10, h(10, -10) + 3, -10), Vector3(140, 50, 60)]]
		"yu":
			return [[Vector3(-20, h(-20, 32) + 12, 32), Vector3(2, -2, -4)], [Vector3(80, h(80, -60) + 2, -60), Vector3(-60, 10, 60)]]
	return [[Vector3(-90, h(-90, 130) + 3, 130), Vector3(20, 15, -40)], [Vector3(80, h(80, -60) + 2, -60), Vector3(-60, 20, 60)]]


func _terrain(root: Node3D) -> void:
	var n := int(SZ / STEP)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for j in n + 1:
		for i in n + 1:
			var x := -SZ * 0.5 + i * STEP
			var z := -SZ * 0.5 + j * STEP
			var fo := clampf(0.5 + noise.get_noise_2d(x * 2.0 + 300, z * 2.0) * 1.2, 0, 1)
			var path := 1.0 - smoothstep(1.4, 2.8, absf(x - (30.0 + 14.0 * sin(z / 40.0))))
			var gr := clampf(noise.get_noise_2d(x * 3.0 + 900, z * 3.0) * 1.5 - 0.2, 0, 1)
			var mo := 0.0
			if cfg.has("pond"):
				var d := Vector2(x, z).length()
				var r0: float = cfg.pond
				mo = (1.0 - smoothstep(r0 * 1.0, r0 * 1.5, d)) * 0.8
				gr = maxf(gr, (1.0 - smoothstep(r0 * 1.1, r0 * 1.35, d)) * 0.6)
			if cfg.relief == "valley":
				mo = maxf(mo, (1.0 - smoothstep(10.0, 18.0, absf(x - _rx(z)))) * 0.7)
			st.set_color(Color(fo, path, gr, mo))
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
	var t: Array = cfg.tex
	m.set_shader_parameter("t_grass", _tex(t[0]))
	m.set_shader_parameter("t_forest", _tex(t[1]))
	m.set_shader_parameter("t_path", _tex(t[2]))
	m.set_shader_parameter("t_gravel", _tex(t[3]))
	m.set_shader_parameter("t_moss", _tex(t[4]))
	m.set_shader_parameter("t_rock", _tex(t[5]))
	m.set_shader_parameter("h_grass", _tex(t[0] + "_h"))
	m.set_shader_parameter("h_path", _tex(t[2] + "_h"))
	m.set_shader_parameter("h_gravel", _tex(t[3] + "_h"))
	m.set_shader_parameter("n_path", _tex(t[2] + "_n"))
	mi.material_override = m
	root.add_child(mi)


func _tex(nm: String) -> Texture2D:
	if ResourceLoader.exists(G + nm + ".png"):
		return load(G + nm + ".png")
	print("RS doku yok ", nm)
	return load(G + "fire_grass.png")


func _water_mat(flow: Vector2) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/water_bl.gdshader")
	var W := "res://assets/world_bl/water/"
	m.set_shader_parameter("wave_n", load(W + "water_wave_n.png"))
	m.set_shader_parameter("glint_tex", load(W + "water_glint.png"))
	m.set_shader_parameter("foam_tex", load(W + "water_foam.png"))
	m.set_shader_parameter("flow_tex", load(W + "water_flow.png"))
	m.set_shader_parameter("flow", flow)
	m.set_shader_parameter("surface_displacement", 0.1)
	return m


func _pond(root: Node3D) -> void:
	# göl yüzü: daire (kare düzlem tepe yamaçlarında kenar gösteriyordu); kıyı çizgisi arazinin çukur kenarına oturur
	var r: float = cfg.pond * 1.12   # kenar kıyı düzlüğünün altında kalır
	var st0 := SurfaceTool.new()
	st0.begin(Mesh.PRIMITIVE_TRIANGLES)
	var seg := 64
	for ri in 8:
		var r_a := r * ri / 8.0
		var r_b := r * (ri + 1) / 8.0
		for k in seg:
			var a0 := TAU * k / seg
			var a1 := TAU * (k + 1) / seg
			var q := [Vector3(cos(a0) * r_a, 0, sin(a0) * r_a), Vector3(cos(a0) * r_b, 0, sin(a0) * r_b), Vector3(cos(a1) * r_b, 0, sin(a1) * r_b), Vector3(cos(a1) * r_a, 0, sin(a1) * r_a)]
			for idx in [0, 1, 2, 0, 2, 3]:
				st0.set_normal(Vector3.UP)
				st0.add_vertex(q[idx])
	var mi := MeshInstance3D.new()
	mi.mesh = st0.commit()
	mi.position = Vector3(0, cfg.pond_y, 0)
	var m := _water_mat(Vector2(0.05, 0.08))
	if cfg.get("hot", false):
		m.set_shader_parameter("murk", 0.2)
	if cfg.weather == "yağmur":
		m.set_shader_parameter("murk", 0.75)   # Ame: bulanık gri-yeşil bataklık suyu
	mi.material_override = m
	root.add_child(mi)
	if cfg.relief == "valley":   # Taki: nehir şeridi havuzdan güneye
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for j in 80:
			var za := 30.0 + j * 2.2
			var zb := za + 2.2
			var q := [Vector3(_rx(za) - 9, cfg.pond_y, za), Vector3(_rx(za) + 9, cfg.pond_y, za), Vector3(_rx(zb) + 9, cfg.pond_y, zb), Vector3(_rx(zb) - 9, cfg.pond_y, zb)]
			for idx in [0, 1, 2, 0, 2, 3]:
				st.set_normal(Vector3.UP)
				st.add_vertex(q[idx])
		var rm := MeshInstance3D.new()
		rm.mesh = st.commit()
		rm.material_override = _water_mat(Vector2(0, 1.2))
		root.add_child(rm)


func _load(nm: String) -> Node3D:
	for d in ["res://assets/world_bl/nature/", "res://assets/world_bl/common/", "res://assets/world_bl/landmarks/"]:
		if ResourceLoader.exists(d + nm + ".glb"):
			if not cache.has(nm):
				cache[nm] = load(d + nm + ".glb")
			var n = (cache[nm] as PackedScene).instantiate()
			_vcol_fix(n)
			for ap in n.find_children("*", "AnimationPlayer", true, false):
				for an in ap.get_animation_list():
					if an.ends_with("_loop"):
						ap.get_animation(an).loop_mode = Animation.LOOP_LINEAR
						ap.play(an)
						break
			return n
	print("RS model yok ", nm)
	return null


func _put(root: Node3D, nm: String, p: Vector3, sc: float) -> Node3D:
	var n := _load(nm)
	if n == null:
		return null
	n.position = Vector3(p.x, h(p.x, p.z) - 0.4, p.z)
	n.rotation.y = rng.randf() * TAU
	n.scale = Vector3.ONE * sc
	root.add_child(n)
	return n


func _vcol_fix(n: Node) -> void:
	for mi in n.find_children("*", "MeshInstance3D", true, false):
		var m3 := mi as MeshInstance3D
		if m3.mesh == null:
			continue
		for si in m3.mesh.get_surface_count():
			var mat := m3.mesh.surface_get_material(si)
			if mat is StandardMaterial3D and (m3.mesh.surface_get_format(si) & Mesh.ARRAY_FORMAT_COLOR):
				(mat as StandardMaterial3D).vertex_color_use_as_albedo = true


func _falls(root: Node3D) -> void:
	# Taki: büyük şelale havuzun kuzeyinde, arkasında granit duvar
	var f := _load(cfg.falls)
	if f:
		f.position = Vector3(0, -1.6, -cfg.pond * 0.9)
		root.add_child(f)
	for i in 6:
		var side := -1.0 if i % 2 == 0 else 1.0
		var c := _load(["cliff_granite_grey_b", "cliff_granite_grey_c"][i % 2])
		if c:
			c.position = Vector3(side * (48.0 + 38.0 * int(i / 2)), -2.0, -cfg.pond * 0.9 - 6.0)
			root.add_child(c)


func _cliffs(root: Node3D) -> void:
	var list: Array = cfg.cliffs
	for i in int(cfg.cliff_n):
		var a := TAU * i / float(cfg.cliff_n) + rng.randf_range(-0.3, 0.3)
		var rr := rng.randf_range(120.0, 175.0)
		var p := Vector3(cos(a) * rr, 0, sin(a) * rr)
		var c := _put(root, list[i % list.size()], p, rng.randf_range(0.8, 1.1))
		if c:
			c.position.y -= 3.0
			c.look_at(O + Vector3(0, c.position.y, 0), Vector3.UP)
			c.rotate_y(PI)


func _needles(root: Node3D) -> void:
	var list: Array = cfg.needles
	for i in int(cfg.needle_n):
		var a := rng.randf() * TAU
		var rr := rng.randf_range(95.0, 195.0)
		var p := Vector3(cos(a) * rr, 0, sin(a) * rr)
		var near := false
		for v in _views("kumo"):
			if Vector2(p.x - v[0].x, p.z - v[0].z).length() < 45.0:
				near = true
		if not near:
			_put(root, list.pick_random(), p, rng.randf_range(1.0, 2.4))


func _ok(x: float, z: float, zone: String) -> bool:
	var d := Vector2(x, z).length()
	var pr: float = cfg.get("pond", 0.0)
	if pr > 0.0 and d < pr * 1.05:
		return false
	if cfg.relief == "valley" and absf(x - _rx(z)) < 11.0 and z > 20.0:
		return false
	if absf(x - (30.0 + 14.0 * sin(z / 40.0))) < 3.0:
		return false
	match zone:
		"pond": return pr > 0.0 and d < pr * 2.2
		"away": return d > 30.0
		"bank": return pr > 0.0 and d < pr * 1.6 or (cfg.relief == "valley" and absf(x - _rx(z)) < 18.0)
		"dry": return pr <= 0.0 or d > pr * 1.8
	return true


func _trees(root: Node3D) -> int:
	var list: Array = cfg.trees
	var cnt := 0
	var tries := 0
	while cnt < int(cfg.tree_n) and tries < 4000:
		tries += 1
		var x := rng.randf_range(-SZ * 0.48, SZ * 0.48)
		var z := rng.randf_range(-SZ * 0.48, SZ * 0.48)
		if not _ok(x, z, cfg.tree_zone):
			continue
		if cfg.tree_zone != "pond" and rng.randf() > 0.4 + noise.get_noise_2d(x * 2.0 + 300, z * 2.0):
			continue
		var r := rng.randf()
		var pick: String = list[0][0]
		for e in list:
			r -= float(e[1])
			if r <= 0.0:
				pick = e[0]
				break
		if _put(root, pick, Vector3(x, 0, z), rng.randf_range(0.85, 1.2)):
			cnt += 1
	return cnt


func _cover(root: Node3D) -> int:
	var total := 0
	for k in cfg.cover:
		var n := _load(k)
		if n == null:
			continue
		var meshes := n.find_children("*", "MeshInstance3D", true, false)
		if meshes.is_empty():
			n.free()
			continue
		var src := meshes[0] as MeshInstance3D
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = src.mesh
		var xs: Array[Transform3D] = []
		var want: int = int(cfg.cover[k][0] * 2.0)
		var zone: String = cfg.cover[k][1]
		var tries := 0
		while xs.size() < want and tries < want * 6:
			tries += 1
			var x := rng.randf_range(-SZ * 0.48, SZ * 0.48)
			var z := rng.randf_range(-SZ * 0.48, SZ * 0.48)
			if not _ok(x, z, zone if zone != "open" else "any"):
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
		gm.set_shader_parameter("sway", 0.25 if k.contains("reed") or k.contains("headhigh") or k.contains("tall") else 0.1)
		mmi.material_override = gm
		mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		root.add_child(mmi)
		total += xs.size()
		n.free()
	return total
