extends Node
## Yeni Konoha gösterimi (CW02 parselleri + Blender modelleri): _tmp/world_cw/city_konoha.json (tools/cw_world/gen_city.py).
## Eski dünyada açık deniz üstüne şehir arazisini (4 m) kurar, her parsele kendi modelini cephe yönüyle oturtur, sokak
## fenerleri + ağaçlar; gündüz / akşam görüntüleri _tmp/cw_city/*.png. Çıktı satırları "CWC".
var main: Node
var C: Dictionary
var O := Vector3.ZERO
var root: Node3D
var cam: Camera3D
var _cache := {}

const GLB := {
	"leader": "konoha_hokage_tower", "academy": "konoha_academy", "hospital": "konoha_hospital", "training": "konoha_training_ground",
	"contract_hall": "konoha_contract_hall", "weapon_shop": "konoha_weapon_shop", "teahouse": "konoha_teahouse",
	"tailor": "konoha_tailor", "pharmacy": "konoha_pharmacy", "scrolls": "konoha_scrolls", "ramen": "konoha_ramen",
	"bbq": "konoha_bbq", "gamble": "konoha_gamble", "inn": "konoha_inn", "anbu": "konoha_anbu_hq", "lookout": "konoha_lookout",
	"naka_shrine": "konoha_naka_shrine", "hyuga": "konoha_hyuga_compound", "home_player": "konoha_home_player",
	"gate": "konoha_gate", "mission_board": "konoha_mission_board", "bounty_board": "konoha_bounty_board",
}
const HOMES := ["konoha_home_a", "konoha_home_b", "konoha_home_c"]
const TREES := ["tree_broadleaf_a", "tree_broadleaf_b", "flora_kestane_A", "flora_kestane_B", "flora_kestane_C", "flora_mese_A", "flora_mese_B", "flora_mese_C", "tree_pine"]


func _w(s: float) -> void:
	await get_tree().create_timer(s).timeout


func W(x: float, n: float, y: float) -> Vector3:
	return O + Vector3(x, y, -n)


func _scene(name: String, sub := "konoha") -> PackedScene:
	if not _cache.has(name):
		var p := "res://assets/world_bl/%s/%s.glb" % [sub, name]
		_cache[name] = load(p) if ResourceLoader.exists(p) else null
	return _cache[name]


func _hgt(x: float, n: float) -> float:
	var N: int = C["n"]
	var g: float = C["grid"]
	var half: float = C["half"]
	var fj := (x + half) / g - 0.5
	var fi := (half - n) / g - 0.5
	var j := clampi(floori(fj), 0, N - 2)
	var i := clampi(floori(fi), 0, N - 2)
	var tx := clampf(fj - j, 0, 1)
	var tz := clampf(fi - i, 0, 1)
	var hs: Array = C["h"]
	return lerpf(lerpf(hs[i * N + j], hs[i * N + j + 1], tx), lerpf(hs[(i + 1) * N + j], hs[(i + 1) * N + j + 1], tx), tz)


func _place(ps: PackedScene, pos: Vector3, yaw: float, sc := 1.0) -> Node3D:
	var n: Node3D = ps.instantiate()
	root.add_child(n)
	n.global_position = pos
	n.rotation.y = yaw
	if sc != 1.0:
		n.scale = Vector3.ONE * sc
	for ap in n.find_children("*", "AnimationPlayer", true, false):
		var lst: PackedStringArray = ap.get_animation_list()
		for a in lst:
			if a.ends_with("_loop"):
				ap.get_animation(a).loop_mode = Animation.LOOP_LINEAR
				ap.play(a)
				ap.seek(randf() * 3.0, true)
				break
	return n


func _terrain() -> void:
	var N: int = C["n"]
	var g: float = C["grid"]
	var half: float = C["half"]
	var hs: Array = C["h"]
	var rd: Array = C["road"]
	var pz: Array = C["plaza"]
	var verts := PackedVector3Array()
	var cols := PackedColorArray()
	var nors := PackedVector3Array()
	verts.resize(N * N)
	cols.resize(N * N)
	nors.resize(N * N)
	for i in N:
		for j in N:
			var k := i * N + j
			verts[k] = Vector3(-half + (j + 0.5) * g, hs[k], -(half - (i + 0.5) * g))
			cols[k] = Color(rd[k] / 255.0, pz[k] / 255.0, 0.0)
			var hl: float = hs[i * N + maxi(j - 1, 0)]
			var hr: float = hs[i * N + mini(j + 1, N - 1)]
			var hu: float = hs[maxi(i - 1, 0) * N + j]
			var hd: float = hs[mini(i + 1, N - 1) * N + j]
			nors[k] = Vector3(hl - hr, 2.0 * g, hd - hu).normalized()
	var idx := PackedInt32Array()
	idx.resize((N - 1) * (N - 1) * 6)
	var t := 0
	for i in N - 1:
		for j in N - 1:
			var a := i * N + j
			idx[t] = a; idx[t + 1] = a + 1; idx[t + 2] = a + N + 1
			idx[t + 3] = a; idx[t + 4] = a + N + 1; idx[t + 5] = a + N
			t += 6
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = verts
	arr[Mesh.ARRAY_COLOR] = cols
	arr[Mesh.ARRAY_NORMAL] = nors
	arr[Mesh.ARRAY_INDEX] = idx
	var am := ArrayMesh.new()
	am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	var sh := Shader.new()
	sh.code = """shader_type spatial;
render_mode cull_disabled;
uniform sampler2D grass : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D dirt : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D cobble : source_color, filter_linear_mipmap, repeat_enable;
varying vec3 wp;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
float h21(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float vn(vec2 p) { vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(h21(i), h21(i + vec2(1, 0)), f.x), mix(h21(i + vec2(0, 1)), h21(i + vec2(1, 1)), f.x), f.y); }
void fragment() {
	float big = vn(wp.xz / 70.0) * 0.6 + vn(wp.xz / 23.0) * 0.4;
	vec3 g = mix(vec3(0.2, 0.36, 0.1), vec3(0.36, 0.52, 0.17), big);
	g = mix(g, vec3(0.42, 0.5, 0.2), smoothstep(0.7, 0.9, vn(wp.xz / 41.0 + 7.0)) * 0.5);
	g *= 1.0 + (texture(grass, wp.xz * 0.16).r * 0.6 + texture(grass, wp.xz * 0.023).r * 0.4 - 0.5) * 0.5;
	vec3 d = mix(vec3(0.5, 0.4, 0.28), vec3(0.6, 0.5, 0.36), vn(wp.xz / 9.0));
	d *= 1.0 + (texture(dirt, wp.xz * 0.35).r - 0.5) * 0.7;
	vec3 c = vec3(0.58, 0.55, 0.5) * (1.0 + (texture(cobble, wp.xz * 0.45).r - 0.5) * 0.9);
	float r = smoothstep(0.15, 0.55, COLOR.r + (vn(wp.xz * 0.7) - 0.5) * 0.25);
	vec3 col = mix(g, d, r);
	col = mix(col, c, smoothstep(0.25, 0.75, COLOR.g + (vn(wp.xz * 0.5) - 0.5) * 0.3));
	ALBEDO = col;
	ROUGHNESS = 0.95;
}"""
	var mat := ShaderMaterial.new()
	mat.shader = sh
	mat.set_shader_parameter("grass", load("res://assets/tex/grass.png"))
	mat.set_shader_parameter("dirt", load("res://assets/tex/dirt.png"))
	mat.set_shader_parameter("cobble", load("res://assets/tex/cobble.png"))
	var mi := MeshInstance3D.new()
	mi.mesh = am
	mi.material_override = mat
	var body := StaticBody3D.new()
	root.add_child(body)
	body.global_position = O
	body.add_child(mi)
	var cs := CollisionShape3D.new()
	var hm := HeightMapShape3D.new()
	hm.map_width = N
	hm.map_depth = N
	var fa := PackedFloat32Array()
	fa.resize(N * N)
	for k in N * N:
		fa[k] = hs[k]
	hm.map_data = fa
	cs.shape = hm
	cs.scale = Vector3(g, 1, g)
	body.add_child(cs)
	var dat := PackedFloat32Array()
	dat.resize(N * N)
	for k in N * N:
		dat[k] = float(hs[k]) + O.y
	Game.patches.append({"id": "cw_city", "x0": O.x - half, "z0": O.z - half, "size": half * 2.0, "n": N, "res": g, "fade": 1.0, "data": dat})


func _buildings() -> int:
	var gen_x := {}
	var placed := 0
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	for p in C["parcels"]:
		var tip: String = p["tip"]
		var nm: String = GLB.get(tip, "")
		if tip == "home":
			nm = HOMES[rng.randi() % 3]
		if nm == "":
			continue
		if p.get("gen", false):
			var th2: float = deg_to_rad(float(p["face"]))
			var fd2 := Vector3(sin(th2), 0, -cos(th2))
			var at2 := W(p["x"], p["n"], p["y"]) + fd2 * (float(p["dp"]) * 0.5 - 1.0)
			if not gen_x.has(nm):
				gen_x[nm] = []
			gen_x[nm].append(Transform3D(Basis(Vector3.UP, atan2(fd2.x, fd2.z)), at2))
			placed += 1
			continue
		var ps := _scene(nm)
		if ps == null:
			print("CWC model yok: ", nm)
			continue
		var th: float = deg_to_rad(float(p["face"]))
		var fd := Vector3(sin(th), 0, -cos(th))
		var yaw := atan2(fd.x, fd.z)
		var c := W(p["x"], p["n"], p["y"])
		var at := c + fd * (float(p["dp"]) * 0.5 - 1.0)   # model orijini = kapı önü: parselin cephe kenarına
		_place(ps, at, yaw)
		placed += 1
	for k in gen_x:
		_mm(k, gen_x[k], "konoha")
	return placed


func _streets() -> int:
	var lamp := _scene("street_lamp", "common")
	var toro := _scene("stone_toro", "common")
	var cnt := 0
	for s in C["streets"]:
		if s["kind"] == "ara":
			continue
		var pts: Array = s["pts"]
		var acc := 0.0
		var side := 1.0
		for i in range(1, pts.size()):
			var a: Array = pts[i - 1]
			var b: Array = pts[i]
			var d := Vector2(b[0] - a[0], b[1] - a[1])
			acc += d.length()
			if acc > 34.0 and lamp:
				acc = 0.0
				var nrm := Vector2(-d.y, d.x).normalized() * (float(s["w"]) * 0.5 + 1.2) * side
				side = -side
				var x: float = b[0] + nrm.x
				var n: float = b[1] + nrm.y
				_place(lamp, W(x, n, _hgt(x, n)), randf() * TAU)
				cnt += 1
	for c in C["centers"]:
		for k in 4:
			var a := k * TAU / 4.0 + 0.4
			var x: float = c[0] + cos(a) * 18.0
			var n: float = c[1] + sin(a) * 18.0
			if toro:
				_place(toro, W(x, n, _hgt(x, n)), a)
	return cnt


func _mm(nm: String, xfs: Array, sub := "common") -> void:
	var ps := _scene(nm, sub)
	if ps == null or xfs.is_empty():
		return
	var tmp: Node3D = ps.instantiate()
	for mi in tmp.find_children("*", "MeshInstance3D", true, false):
		var local: Transform3D = (mi as Node3D).transform
		var p: Node = mi.get_parent()
		while p != null and p != tmp:
			if p is Node3D:
				local = (p as Node3D).transform * local
			p = p.get_parent()
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = mi.mesh
		mm.instance_count = xfs.size()
		for k in xfs.size():
			mm.set_instance_transform(k, xfs[k] * local)
		var mmi := MultiMeshInstance3D.new()
		mmi.multimesh = mm
		if mi.material_override:
			mmi.material_override = mi.material_override
		root.add_child(mmi)
	tmp.free()


func _forest() -> int:
	var rng := RandomNumberGenerator.new()
	rng.seed = 5
	var half: float = C["half"]
	var by := {}
	var cnt := 0
	var kinds := ["flora_kestane_A", "flora_kestane_B", "flora_kestane_C", "flora_mese_A", "flora_mese_B", "flora_mese_C", "tree_broadleaf_a", "tree_broadleaf_b", "tree_pine"]
	for k in 30000:
		var x := rng.randf_range(-half, half)
		var n := rng.randf_range(-half, half)
		var r := Vector2(x, n).length()
		if r < 640.0:
			continue
		var dens := clampf((r - 640.0) / 90.0, 0.0, 1.0) * (0.55 + 0.45 * sin(x * 0.013) * cos(n * 0.017))
		if rng.randf() > dens:
			continue
		var nm: String = kinds[rng.randi() % kinds.size()]
		if not by.has(nm):
			by[nm] = []
		var s := rng.randf_range(0.9, 1.4)
		by[nm].append(Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3.ONE * s), W(x, n, _hgt(x, n) - 0.3)))
		cnt += 1
	for nm in by:
		_mm(nm, by[nm])
	return cnt


func _trees() -> int:
	var rng := RandomNumberGenerator.new()
	rng.seed = 11
	var occ := {}
	for p in C["parcels"]:
		var r: float = maxf(float(p["en"]), float(p["dp"])) * 0.5 + 3.0
		for dx in range(-int(r / 4.0), int(r / 4.0) + 1):
			for dz in range(-int(r / 4.0), int(r / 4.0) + 1):
				occ[Vector2i(int(floor(p["x"] / 4.0)) + dx, int(floor(p["n"] / 4.0)) + dz)] = true
	var rd: Array = C["road"]
	var N: int = C["n"]
	var g: float = C["grid"]
	var half: float = C["half"]
	var by := {}
	var cnt := 0
	for t in 5000:
		var x := rng.randf_range(-640, 640)
		var n := rng.randf_range(-640, 640)
		if occ.has(Vector2i(int(floor(x / 4.0)), int(floor(n / 4.0)))):
			continue
		var i := int((half - n) / g)
		var j := int((x + half) / g)
		if int(rd[i * N + j]) > 10:
			continue
		var ok2 := true
		for c in C["centers"]:
			if Vector2(x - c[0], n - c[1]).length() < 30.0:
				ok2 = false
		if not ok2:
			continue
		var nm: String = TREES[rng.randi() % TREES.size()]
		if rng.randf() < 0.3:
			nm = "tree_sakura"
		if not by.has(nm):
			by[nm] = []
		var sc := rng.randf_range(0.85, 1.2)
		by[nm].append(Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3.ONE * sc), W(x, n, _hgt(x, n) - 0.2)))
		occ[Vector2i(int(floor(x / 4.0)), int(floor(n / 4.0)))] = true
		cnt += 1
	for nm in by:
		_mm(nm, by[nm])
	return cnt


func _shot(eye: Vector3, at: Vector3, name: String) -> void:
	cam.global_position = eye
	cam.look_at(at, Vector3.UP)
	await _w(1.2)
	get_viewport().get_texture().get_image().save_png("res://../_tmp/cw_city/" + name + ".png")


func _ready() -> void:
	await get_tree().process_frame
	var f := FileAccess.open(ProjectSettings.globalize_path("res://../_tmp/world_cw/city_konoha.json"), FileAccess.READ)
	C = JSON.parse_string(f.get_as_text())
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://../_tmp/cw_city"))
	main.creator_state = {"slot": 98, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.1, 0.15, 0.3), "skin": Color(0.9, 0.75, 0.6), "eye": Color(0.2, 0.2, 0.2), "age": "adult"}
	await main._start_new_game()
	await _w(2.0)
	Hud.close_dialog()
	if Interiors.inst.inside != "":
		Interiors.inst.exit()
		await _w(3.0)
	var start: Vector3 = main.player.global_position
	var half: float = C["half"]
	var found := false
	var hmin := 1e9
	for v in C["h"]:
		hmin = minf(hmin, float(v))
	for r in range(6000, 60000, 2000):
		for a in 24:
			var c := start + Vector3(cos(a * TAU / 24.0), 0, sin(a * TAU / 24.0)) * r
			var ok := true
			for i in 13:
				for j in 13:
					if Game.terrain_height(c.x - half + i * half / 6.0, c.z - half + j * half / 6.0) > -3.0:
						ok = false
			if ok:
				O = Vector3(c.x, 6.0 - hmin, c.z)
				found = true
				break
		if found:
			break
	print("CWC yer %s %s" % [str(O), str(found)])
	root = Node3D.new()
	get_tree().current_scene.add_child(root)
	var t0 := Time.get_ticks_msec()
	_terrain()
	var nb := _buildings()
	var nl := _streets()
	var nt := _trees() + _forest()
	print("CWC kuruldu: bina %d fener %d ağaç %d (%.1f sn)" % [nb, nl, nt, (Time.get_ticks_msec() - t0) / 1000.0])
	var pl = main.player
	var c1: Array = C["centers"][1]
	pl.respawn(W(c1[0], c1[1], c1[2] + 1.0))
	main.world.env.time_of_day = 0.36
	await _w(4.0)
	cam = Camera3D.new()
	cam.fov = 55.0
	cam.far = 6000.0
	get_tree().current_scene.add_child(cam)
	cam.make_current()
	Hud.visible = false
	pl.visible = false
	var ctr := W(0, 0, 20)
	await _shot(W(120, -760, 170), W(0, -60, 10), "a_kus_bakisi_guney")
	await _shot(W(-520, -380, 110), W(-80, 40, 10), "b_kus_bakisi_guneybati")
	var lead: Dictionary = {}
	var acad: Dictionary = {}
	var ramen: Dictionary = {}
	var gate: Dictionary = {}
	for p in C["parcels"]:
		if p["tip"] == "leader": lead = p
		if p["tip"] == "academy": acad = p
		if p["tip"] == "ramen": ramen = p
		if p["tip"] == "gate": gate = p
	var lp := W(lead["x"], lead["n"], lead["y"])
	await _shot(lp + Vector3(-70, 45, 95), lp + Vector3(0, 12, 0), "c_hokage")
	var ap := W(acad["x"], acad["n"], acad["y"])
	await _shot(ap + Vector3(60, 30, 70), ap + Vector3(0, 6, 0), "d_akademi")
	var rp := W(ramen["x"], ramen["n"], ramen["y"])
	var c1p := W(c1[0], c1[1], c1[2])
	await _shot(c1p + Vector3(-6, 2.0, 14), c1p + Vector3(20, 3, -30), "e_carsi_sokak")
	await _shot(rp + Vector3(10, 2.2, 14), rp + Vector3(0, 2.5, 0), "f_ramen")
	var gp := W(gate["x"], gate["n"], gate["y"])
	await _shot(gp + Vector3(0, 3, 40).rotated(Vector3.UP, deg_to_rad(-float(gate["face"]))), gp + Vector3(0, 6, 0), "g_ana_kapi")
	main.world.env.time_of_day = 0.76
	await _w(3.0)
	await _shot(W(-520, -380, 110), W(-80, 40, 10), "h_aksam_genel")
	await _shot(c1p + Vector3(-6, 2.0, 14), c1p + Vector3(20, 3, -30), "i_aksam_carsi")
	main.world.env.time_of_day = 0.95
	await _w(3.0)
	await _shot(W(-520, -380, 110), W(-80, 40, 10), "j_gece_genel")
	print("CWC bitti")
	get_tree().quit()
