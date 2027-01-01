extends Node3D
## Suna-Garasu (kum camı): tek kuyruklu chakra modunun ÖZGÜN görünüşü ve kuyruk vuruşu (tasarım bizim; oyuncu + düşman ORTAK).
## Beden koyu kuma döner, üstünde kopuk ışıklı rüzgâr izleri; omuz, kol ve baldırda kehribar cam plakalar; tek kum kuyruk, ucu cam.
## Vuruş (Goku: gerilme -> iniş -> cam dikenler): saldırı tuşu basılı tutuldukça kuyruk gerilir, bırakınca saplanır.
## Dikenler sayaçla değil KIRILINCA biter ve sahibi dahil basanı keser. Islanınca cam çatlar: plakalar dökülür, mod zayıflar.

const C = preload("res://scripts/combat/style_common.gd")
const F = preload("res://scripts/combat/style_legs.gd")
const CHAKRA := 14.0          # vuruşun bedeli (tam gerilme x2)
const GER_MAX := 1.1          # tam gerilme (sn)
const BOS := [Vector3(0, 0, 0), Vector3(.02, -.10, -.17), Vector3(.12, -.17, -.40), Vector3(.30, -.02, -.62), Vector3(.44, .30, -.72), Vector3(.40, .62, -.68), Vector3(.22, .82, -.60), Vector3(.06, .88, -.62)]
const KOS := [Vector3(0, 0, 0), Vector3(.02, .02, -.20), Vector3(-.05, .06, -.46), Vector3(-.10, .18, -.74), Vector3(.02, .20, -1.0), Vector3(.14, .32, -1.24), Vector3(.12, .52, -1.46), Vector3(.02, .66, -1.62)]
const GER := [Vector3(0, 0, 0), Vector3(.05, .0, -.20), Vector3(.24, .14, -.50), Vector3(.46, .48, -.70), Vector3(.60, .86, -.66), Vector3(.68, 1.10, -.40), Vector3(.70, 1.10, -.08), Vector3(.68, .96, .16)]
const ARA := [Vector3(0, 0, 0), Vector3(.14, .04, -.20), Vector3(.46, .34, -.34), Vector3(.72, .74, -.20), Vector3(.78, .92, .14), Vector3(.70, .84, .60), Vector3(.56, .56, 1.00), Vector3(.44, .18, 1.32)]
const INI := [Vector3(0, 0, 0), Vector3(.18, .06, -.18), Vector3(.54, .38, -.24), Vector3(.76, .66, .02), Vector3(.70, .62, .46), Vector3(.52, .30, .92), Vector3(.34, -.30, 1.30), Vector3(.22, -1.02, 1.56)]

static var _plaka_onbellek := {}
var m                       # CharacterModel
var who: Node3D
var st := {}
var kademe := 1
var beden: ShaderMaterial
var sik: ShaderMaterial      # bedenin daha örtücü hâli
var cam: ShaderMaterial
var kuyruk: ShaderMaterial
var maske: ShaderMaterial
var kumul: ShaderMaterial
var kh: ShaderMaterial       # kuyruğun ışıması
var isik: OmniLight3D
var kumul_mi: MeshInstance3D
var tane: CPUParticles3D
var pts: Array = BOS.duplicate()
var t := 0.0
var evre := 0               # 0 boş, 1 geriliyor, 2 iniyor, 3 yerde, 4 toplanıyor
var et := 0.0
var guc := 0.0
var hasar := 0.0
var hiz := Vector3.ZERO
var catlak := 0.0
var _dolu := 0.0
var _basili := 0.0
var _son := Vector3.INF
var dip := Vector3(0, 0.0, -0.10)   # kuyruk dibi: kalça kemiğinin dinlenme yerinden kaçıklık (iskelet uzayı, arka -Z)
var uc := Vector3.ZERO      # kuyruk ucu (model uzayı)


static func kur(model, durum: Dictionary, tier: int) -> void:
	var g = new()
	g.set_meta("garasu", true)
	g.m = model
	g.kademe = tier
	g.st = durum
	var n: Node = model.get_parent()
	while n != null and not n.is_in_group("fighters"):
		n = n.get_parent()
	g.who = n as Node3D
	model.add_child(g)
	(durum["nodes"] as Array).append(g)
	g._yap()


static func bul(f: Node):
	var md = f.get("model") if f != null and is_instance_valid(f) else null
	if md == null or not is_instance_valid(md):
		return null
	for c in md.get_children():
		if c.has_meta("garasu") and not c.is_queued_for_deletion():
			return c
	return null


static func _boya(ad: String) -> ShaderMaterial:
	var s := ShaderMaterial.new()
	s.shader = load("res://shaders/garasu_%s.gdshader" % ad)
	return s


## Bedenden taşan ışıma + gözlerin parıltısı (iki mod da kullanır; renk moddan)
var hale: Array = []
func _hale(derili: Array, ic: Color, dis: Color, goz_r: Color, goz_l: Color) -> void:
	var CL = LazyFx.g("CloakLook")
	var sm := ShaderMaterial.new()
	sm.shader = load("res://shaders/mod_hale.gdshader")
	sm.set_shader_parameter("ic", Vector3(ic.r, ic.g, ic.b))
	sm.set_shader_parameter("dis", Vector3(dis.r, dis.g, dis.b))
	sm.set_shader_parameter("head_cut", CL._rest(m, "Neck").origin.y + 0.05)
	hale.append(sm)
	for c in derili:
		if String(c.name).begins_with("RigidMerge"):
			continue   # sert parçaların (toka, plaka) şişmiş kopyası köşeli durur
		var cm := MeshInstance3D.new()
		cm.mesh = CL._rest_mesh(c.mesh)
		m.skel.add_child(cm)
		cm.skin = c.skin
		cm.skeleton = cm.get_path_to(m.skel)
		cm.material_override = sm
		cm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		(st["nodes"] as Array).append(cm)
	var em = m.get("eye_mat")
	var yuz = m.get("face_mi")
	if em is ShaderMaterial and is_instance_valid(yuz) and yuz is Node3D:
		for k in [["eye_c_r", goz_r], ["eye_c_l", goz_l]]:
			var c = em.get_shader_parameter(k[0])
			if not c is Vector3 and m.get("sclera_mat") is ShaderMaterial:
				c = m.sclera_mat.get_shader_parameter(k[0])   # göz akı ayrı olan yüz
			if not c is Vector3 or (k[1] as Color).a <= 0.0:   # saydam renk: o göz kapalı
				continue
			var gm := ShaderMaterial.new()
			gm.shader = load("res://shaders/mod_goz.gdshader")
			gm.set_shader_parameter("renk", Vector3(k[1].r, k[1].g, k[1].b))
			hale.append(gm)
			var q := QuadMesh.new()
			q.size = Vector2(0.105, 0.105)
			var gi := MeshInstance3D.new()   # göz yeri yüz modelinin kendi ölçüsünde: ışık yüze bağlı
			gi.mesh = q
			gi.material_override = gm
			gi.position = (yuz as Node3D).transform * c
			gi.extra_cull_margin = 0.2
			gi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			gi.set_meta("tek", true)   # mod kapanınca yalnız kendisi silinir (yoksa yüzün bağlı olduğu ek de gidiyordu)
			yuz.get_parent().add_child(gi)   # yüzün çocuğu olursa yüz ifadesi ve göz kırpma durur
			(st["nodes"] as Array).append(gi)


func _hale_kuyruk(orgu: Mesh, ic: Color, dis: Color, taban: float, orta: float) -> ShaderMaterial:
	var sm := ShaderMaterial.new()
	sm.shader = load("res://shaders/mod_hale_kuyruk.gdshader")
	sm.set_shader_parameter("ic", Vector3(ic.r, ic.g, ic.b))
	sm.set_shader_parameter("dis", Vector3(dis.r, dis.g, dis.b))
	sm.set_shader_parameter("taban", taban)
	sm.set_shader_parameter("orta", orta)
	hale.append(sm)
	var mi := MeshInstance3D.new()
	mi.mesh = orgu
	mi.material_override = sm
	mi.custom_aabb = AABB(Vector3(-3, -3, -3), Vector3(6, 6, 6))
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)
	return sm


func _yap() -> void:
	KOMBO = [["kamci", 1], ["sap", 1], ["supur", 1], ["cekic", 1]]
	iz_renk = Color(1.0, 0.78, 0.42)
	var CL = LazyFx.g("CloakLook")
	var nodes: Array = st["nodes"]
	beden = _boya("beden")
	beden.set_shader_parameter("head_cut", CL._rest(m, "Neck").origin.y + 0.05)
	beden.set_shader_parameter("chest_y", CL._rest(m, "UpperChest").origin.y)
	cam = _boya("cam")
	var derili: Array = []
	for c in m.skel.get_children():
		if c is MeshInstance3D and c.skin != null and c.visible and c.mesh is ArrayMesh and c != m.get("face_mi") and not nodes.has(c) and not String(c.name).to_lower().contains("hair"):
			derili.append(c)
	sik = beden.duplicate()
	sik.set_shader_parameter("ort", 0.97)
	for c in derili:
		var cm := MeshInstance3D.new()
		cm.mesh = CL._rest_mesh(c.mesh)
		m.skel.add_child(cm)
		cm.skin = c.skin
		cm.skeleton = cm.get_path_to(m.skel)
		cm.material_override = beden
		if String(c.name).begins_with("RigidMerge") or c == m.get("body_mesh"):   # kayış, eldiven, el: altındaki renk sızmasın
			cm.material_override = sik
		cm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		nodes.append(cm)
	_plakalar(derili, nodes)
	_dip_olc(derili)
	var sb: ShaderMaterial = beden.duplicate()   # saç da kuma döner
	sb.set_shader_parameter("sac", 1.0)
	sb.set_shader_parameter("head_cut", 99.0)
	sb.set_shader_parameter("grow", 0.003)
	CL._tint_hair(m, st, sb)
	_maske(nodes)
	# kuyruk: 24 x 96 ızgara, biçimi boyada
	var sf := SurfaceTool.new()
	sf.begin(Mesh.PRIMITIVE_TRIANGLES)
	for j in 97:
		for i in 25:
			sf.set_uv(Vector2(i / 24.0, j / 96.0))
			sf.set_normal(Vector3.UP)
			sf.add_vertex(Vector3.ZERO)
	for j in 96:
		for i in 24:
			var a := j * 25 + i
			for k in [a, a + 25, a + 1, a + 1, a + 25, a + 26]:
				sf.add_index(k)
	var km := MeshInstance3D.new()
	km.mesh = sf.commit()
	kuyruk = _boya("kuyruk")
	kuyruk.set_shader_parameter("kalin", 1.0 if kademe == 1 else 1.25)
	km.material_override = kuyruk
	km.custom_aabb = AABB(Vector3(-3, -3, -3), Vector3(6, 6, 6))
	add_child(km)
	_hale(derili, Color(1.0, 0.62, 0.20), Color(1.0, 0.32, 0.04), Color(1.0, 0.62, 0.16), Color(1.0, 0.62, 0.16))
	kh = _hale_kuyruk(km.mesh, Color(1.0, 0.55, 0.16), Color(1.0, 0.28, 0.03), 0.085, 0.115)
	isik = OmniLight3D.new()
	isik.light_color = Color(1.0, 0.66, 0.34)
	isik.omni_range = 4.0
	isik.position = Vector3(0, 1.0, 0.7)
	add_child(isik)
	kumul_mi = MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(2, 2)
	pm.subdivide_width = 40
	pm.subdivide_depth = 40
	kumul_mi.mesh = pm
	kumul = _boya("kumul")
	kumul_mi.material_override = kumul
	kumul_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	kumul_mi.top_level = true
	add_child(kumul_mi)
	tane = _kum(90, 1.1, false)
	tane.emission_shape = CPUParticles3D.EMISSION_SHAPE_POINTS
	tane.direction = Vector3.DOWN
	tane.initial_velocity_max = 0.5
	add_child(tane)


## Yüzün yalın kopyası: konum, normal, kemik + dinlenme konumu (yüz modelindeki öbür veri katmanları alınmaz)
static func _maske_mesh(src: Mesh) -> ArrayMesh:
	var key := "maske/%d" % src.get_instance_id()
	if _plaka_onbellek.has(key) and _plaka_onbellek[key][0].get_ref() != null:
		return _plaka_onbellek[key][1]
	var am := ArrayMesh.new()
	for si in src.get_surface_count():
		var ar: Array = src.surface_get_arrays(si)
		var vv: PackedVector3Array = ar[Mesh.ARRAY_VERTEX]
		var a := []
		a.resize(Mesh.ARRAY_MAX)
		for k in [Mesh.ARRAY_VERTEX, Mesh.ARRAY_NORMAL, Mesh.ARRAY_BONES, Mesh.ARRAY_WEIGHTS, Mesh.ARRAY_INDEX]:
			a[k] = ar[k]
		var cu := PackedFloat32Array()
		cu.resize(vv.size() * 4)
		for i in vv.size():
			cu[i * 4] = vv[i].x
			cu[i * 4 + 1] = vv[i].y
			cu[i * 4 + 2] = vv[i].z
		a[Mesh.ARRAY_CUSTOM0] = cu
		var fl: int = Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT
		if ar[Mesh.ARRAY_BONES] != null and (ar[Mesh.ARRAY_BONES] as PackedInt32Array).size() == vv.size() * 8:
			fl |= Mesh.ARRAY_FLAG_USE_8_BONE_WEIGHTS
		am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, fl)
	_plaka_onbellek[key] = [weakref(src), am]
	return am


## Yüzü bütünüyle kapatan cam maske (yüzün kendi biçiminde; göz yarıkları karakterin gerçek göz yerinde)
func _maske(nodes: Array) -> void:
	var y = m.get("face_mi")
	if not (y is MeshInstance3D) or not is_instance_valid(y) or y.mesh == null:
		return
	maske = _boya("maske")
	var em = m.get("eye_mat")
	if em is ShaderMaterial:
		for k in [["goz_a", "eye_c_r"], ["goz_b", "eye_c_l"]]:
			var c = em.get_shader_parameter(k[1])
			if c is Vector3:
				maske.set_shader_parameter(k[0], c)
	var fo := MeshInstance3D.new()
	fo.mesh = _maske_mesh(y.mesh)
	y.add_child(fo)
	if y.skin != null:
		fo.skin = y.skin
		fo.skeleton = fo.get_path_to(y.get_node(y.skeleton))
	fo.material_override = maske
	fo.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	nodes.append(fo)


## Cam plakalar: kemik ağırlığı kol / omuz / baldırda olan köşelerden seçilir, o köşenin kemiklerine derilenir (koşarken kaymaz)
func _plakalar(derili: Array, nodes: Array) -> void:
	for src in derili:
		var key := "%d/%d" % [src.mesh.get_instance_id(), kademe]
		if not _plaka_onbellek.has(key) or _plaka_onbellek[key][0].get_ref() == null:
			_plaka_onbellek[key] = [weakref(src.mesh), _plaka_mesh(src)]
		var am = _plaka_onbellek[key][1]
		if am == null:
			continue
		var mi := MeshInstance3D.new()
		mi.mesh = am
		m.skel.add_child(mi)
		mi.skin = src.skin
		mi.skeleton = mi.get_path_to(m.skel)
		mi.material_override = cam
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		nodes.append(mi)


func _plaka_mesh(src: MeshInstance3D) -> ArrayMesh:
	var hedef := {}
	for b in src.skin.get_bind_count():
		var bn := String(src.skin.get_bind_name(b))
		if bn == "" and src.skin.get_bind_bone(b) >= 0:
			bn = m.skel.get_bone_name(src.skin.get_bind_bone(b))
		if bn.ends_with("Shoulder") or bn.ends_with("UpperArm"):
			hedef[b] = 0.072
		elif bn.ends_with("LowerArm") or bn.ends_with("LowerLeg"):
			hedef[b] = 0.070
	var rng := RandomNumberGenerator.new()
	rng.seed = 11
	var V := PackedVector3Array()
	var N := PackedVector3Array()
	var K := PackedColorArray()
	var B := PackedInt32Array()
	var W := PackedFloat32Array()
	var per := 4
	var yer: Array = []
	for si in src.mesh.get_surface_count():
		var ar: Array = src.mesh.surface_get_arrays(si)
		if ar[Mesh.ARRAY_BONES] == null or ar[Mesh.ARRAY_NORMAL] == null:
			continue
		var vv: PackedVector3Array = ar[Mesh.ARRAY_VERTEX]
		var nn: PackedVector3Array = ar[Mesh.ARRAY_NORMAL]
		var bb: PackedInt32Array = ar[Mesh.ARRAY_BONES]
		var ww: PackedFloat32Array = ar[Mesh.ARRAY_WEIGHTS]
		var pr: int = bb.size() / vv.size()
		for _d in 5000:
			var i := rng.randi() % vv.size()
			var en := 0
			for k in pr:
				if ww[i * pr + k] > ww[i * pr + en]:
					en = k
			var kb := bb[i * pr + en]
			if not hedef.has(kb) or ww[i * pr + en] < 0.55:
				continue
			var p := vv[i]
			var ara: float = float(hedef[kb]) * (1.0 if kademe == 1 else 0.86)
			if yer.any(func(q): return (q as Vector3).distance_squared_to(p) < ara * ara):
				continue
			yer.append(p)
			var n := nn[i].normalized()
			var as_ := Vector3.DOWN - n * Vector3.DOWN.dot(n)
			as_ = as_.normalized() if as_.length() > 0.2 else n.cross(Vector3.RIGHT).normalized()
			var e := n.cross(as_)
			var b := ara * rng.randf_range(0.70, 0.82)
			var g := b * rng.randf_range(0.66, 0.80)
			var ton := rng.randf()
			var sira := rng.randf_range(0.05, 1.0)
			var alt: Array = []
			var ust: Array = []
			for u in [Vector2(-.78, -.55), Vector2(-.80, .50), Vector2(.10, .98), Vector2(.72, .52), Vector2(1.12, 0), Vector2(.70, -.56), Vector2(.08, -1)]:
				var q: Vector3 = p + as_ * (u.x * b) + e * (u.y * g) + n * (0.006 + 0.008 * maxf(0.0, u.x))
				alt.append(q)
				ust.append(p + (q - p) * 0.72 + n * 0.010)
			var tepe := p + n * 0.020
			for k in 7:
				var k2 := (k + 1) % 7
				for v in [[alt[k], 1.0], [ust[k2], 0.0], [alt[k2], 1.0], [alt[k], 1.0], [ust[k], 0.0], [ust[k2], 0.0], [ust[k], 0.0], [tepe, 0.0], [ust[k2], 0.0]]:
					V.append(v[0])
					N.append(n)
					K.append(Color(v[1], ton, sira))
					for x in per:
						B.append(kb if x == 0 else 0)
						W.append(1.0 if x == 0 else 0.0)
	if V.is_empty():
		return null
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = V
	a[Mesh.ARRAY_NORMAL] = N
	a[Mesh.ARRAY_COLOR] = K
	a[Mesh.ARRAY_BONES] = B
	a[Mesh.ARRAY_WEIGHTS] = W
	var am := ArrayMesh.new()
	am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	return am


## Kuyruk dibi bedenin (giysinin) kalça hizasındaki gerçek arka yüzeyinin 5 cm içinde başlar: her beden ve kıyafette yapışık
func _dip_olc(derili: Array) -> void:
	var h: Vector3 = LazyFx.g("CloakLook")._rest(m, "Hips").origin
	var z := -0.08
	for c in derili:
		for si in c.mesh.get_surface_count():
			var vv: PackedVector3Array = c.mesh.surface_get_arrays(si)[Mesh.ARRAY_VERTEX]
			for v in vv:
				if absf(v.x - h.x) < 0.05 and absf(v.y - h.y) < 0.05:
					z = minf(z, v.z - h.z)
	dip = Vector3(0, 0, maxf(z, -0.20) + 0.05)   # sırttaki pelerin / çanta dibi dışarı çekmesin


static func _kum(n: int, omur: float, tek: bool) -> CPUParticles3D:
	var ps := CPUParticles3D.new()
	var tm := TetraMesh()
	ps.mesh = tm
	var sm := StandardMaterial3D.new()
	sm.vertex_color_use_as_albedo = true
	sm.roughness = 0.9
	sm.emission_enabled = true
	sm.emission = Color(1.0, 0.42, 0.10)
	sm.emission_energy_multiplier = 0.35
	ps.material_override = sm
	ps.amount = n
	ps.lifetime = omur
	ps.one_shot = tek
	ps.explosiveness = 0.96 if tek else 0.0
	ps.local_coords = false
	ps.gravity = Vector3(0, -7.0, 0)
	ps.scale_amount_min = 0.5
	ps.scale_amount_max = 1.5
	ps.color = Color(0.72, 0.46, 0.20)
	ps.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return ps


static var _tet: ArrayMesh
static func TetraMesh() -> ArrayMesh:
	if _tet == null:
		var s := SurfaceTool.new()
		s.begin(Mesh.PRIMITIVE_TRIANGLES)
		var q := [Vector3(1, 1, 1), Vector3(1, -1, -1), Vector3(-1, 1, -1), Vector3(-1, -1, 1)]
		for f in [[0, 1, 2], [0, 3, 1], [0, 2, 3], [1, 3, 2]]:
			for k in f:
				s.add_vertex(q[k] * 0.0045)
		s.generate_normals()
		_tet = s.commit()
	return _tet


# ------------------------------------------------------------------ vuruş
func mesgul() -> bool:
	return evre in [1, 2, 3]


## Gerilmeye başla. Döner: başladı mı (chakra yoksa hayır)
func ger() -> bool:
	if evre != 0 or who == null or who.is_dead():
		return false
	if float(who.get("chakra")) < CHAKRA:
		return false
	evre = 1
	et = 0.0
	guc = 0.0
	m.overlay.play_keys({"len": GER_MAX + 0.4, "hit": 9.0, "keys": [
		C.t(0.0, 0.35, 0, 4, C.R_GUARD, C.L_GUARD, F.FIGHT), C.t(0.35, 0.55, 26, -10, C.R_BACK, C.L_GUARD, F.SHIFT),
		C.t(GER_MAX, 0.72, 38, -16, C.R_BACK, C.L_LOW, F.SHIFT), C.t(GER_MAX + 0.4, 0.72, 38, -16, C.R_BACK, C.L_LOW, F.SHIFT)]}, 1.0)
	Sfx.play("th_sand", who.global_position, 0.8, 0.6)
	return true


func vur(dmg: float) -> void:
	if evre != 1:
		return
	guc = clampf(et / GER_MAX, 0.0, 1.0)
	who.set("chakra", maxf(0.0, float(who.get("chakra")) - CHAKRA * (1.0 + guc)))
	hasar = dmg * (1.0 + 1.3 * guc) * (0.55 if catlak > 0.5 else 1.0)
	evre = 2
	et = 0.0
	m.overlay.play_keys({"len": 1.05, "hit": 0.24, "keys": [
		C.t(0.0, 0.70, 34, -14, C.R_BACK, C.L_LOW, F.SHIFT), C.t(0.12, 0.5, 0, 12, C.R_HIGH, C.L_BACK, F.STEPIN),
		C.t(0.24, 0.9, -24, 40, C.R_GROUND, C.L_BACK, F.LOW), C.t(0.62, 0.86, -20, 36, C.R_GROUND, C.L_BACK, F.LOW),
		C.t(1.05, 0.35, 0, 4, C.R_GUARD, C.L_GUARD, F.FIGHT)]}, 1.0)
	Sfx.play("swing_heavy", who.global_position + Vector3.UP, 0.75)


func birak() -> void:
	if evre in [1, 2]:
		evre = 4
		et = 0.0


func _carp() -> void:
	var at: Vector3 = m.global_transform * uc   # kuyruğun gerçekten saplandığı yer
	at.y = Game.ayak_yeri(at)
	var r := 1.3 + 0.9 * guc
	Combat.hit_sphere(who, at + Vector3.UP * 0.6, r, {"dmg": hasar, "knock": 9.0 + 8.0 * guc, "launch": 4.0 + 3.0 * guc, "kind": "heavy", "melee": true, "element": "doton", "hitstop": 0.09, "garasu": true})
	Sfx.play("th_sand", at, 0.7)
	Sfx.play("hit_heavy", at, 0.8)
	Carpma.koy(who, at, r, guc, catlak < 0.5)
	var ps := _kum(int(260 + 340 * guc), 1.3, true)
	ps.direction = Vector3.UP
	ps.spread = 62.0
	ps.initial_velocity_min = 1.5
	ps.initial_velocity_max = 5.5 + 2.5 * guc
	ps.scale_amount_max = 2.6
	who.get_parent().add_child(ps)
	ps.global_position = at + Vector3.UP * 0.05
	ps.emitting = true
	who.get_tree().create_timer(2.0).timeout.connect(ps.queue_free)
	if who == Game.player and Game.world:
		Game.world.env.add_shake(0.35 + 0.3 * guc)
	if catlak < 0.5:   # ıslak kum cama dönmez
		Diken.koy(who, at, r, hasar * 0.22)


# ------------------------------------------------------------------ her kare
var _ham := PackedVector3Array()   # kuyruğun bu karedeki biçimi (dibe göre)
## Kuyruğu kalçaya oturtur. Yumruk / tekme duruşu iskelete _process'ten SONRA eklenir; o yüzden iskelet son hâlini alınca
## (skeleton_updated) yeniden çağrılır: yalnız _process'te konunca vururken dip bedenden kopuyordu (2026-12-30)
func _yerlestir() -> PackedVector3Array:
	var P := PackedVector3Array()
	if m == null or not is_instance_valid(m) or m.skel == null or _ham.size() < 8:
		return P
	var hp: Transform3D = m.skel.get_bone_global_pose(m.skel.find_bone("Hips"))
	var ms: Transform3D = m.global_transform.affine_inverse() * m.skel.global_transform
	var don: Basis = hp.basis.orthonormalized() * LazyFx.g("CloakLook")._rest(m, "Hips").basis.orthonormalized().inverse()
	var hip: Vector3 = ms * (hp.origin + don * dip)
	var mb: Basis = ms.basis.orthonormalized()
	var dm: Basis = mb * don * mb.inverse()
	for i in 8:
		var q: Vector3 = _ham[i]
		P.append(hip + (dm * q).lerp(q, smoothstep(0.1, 0.6 if evre in [1, 2, 3] else 1.0, i / 7.0)))
	kalca = hip
	uc = P[7]
	kuyruk.set_shader_parameter("pts", P)
	kh.set_shader_parameter("pts", P)
	return P


func _process(dt: float) -> void:
	if who == null or not is_instance_valid(who) or m == null or Game.paused:
		return
	t += dt
	et += dt
	if who == Game.player:
		_oyuncu(dt)
	if evre in [1, 2] and (who.is_dead() or (who.has_method("has_status") and who.has_status("stun"))):
		birak()
	_islak(dt)
	var v: Vector3 = who.get("velocity") if who.get("velocity") is Vector3 else Vector3.ZERO
	hiz = hiz.lerp(v, minf(1.0, dt * 5.0))
	var hh := Vector2(hiz.x, hiz.z).length()
	var kos := clampf(hh / 7.0, 0.0, 1.0)
	var hedef: Array = []
	var oran := 5.0
	var carpacak := false
	match evre:
		1:
			hedef = GER
			oran = 7.0
		2:
			hedef = ARA if et < 0.12 else INI
			oran = 26.0 if et < 0.12 else 38.0
			if et >= 0.24:
				evre = 3
				et = 0.0
				pts = INI.duplicate()
				carpacak = true
		3:
			hedef = INI
			oran = 30.0
			if et > 0.42:
				evre = 4
				et = 0.0
		4:
			oran = 6.0
			if et > 0.7:
				evre = 0
	hedef4 = []
	_duz_kare(dt)
	if not hedef4.is_empty() and not (hedef4[0] as PackedVector3Array).is_empty():   # düz vuruş: kuyruk komboya katılır
		hedef = Array(hedef4[0])
		oran = oran4
	var kk := _boyk()
	# dip kalça kemiğiyle birlikte döner (koşarken / vururken beden eğilince ayrılmaz); uca doğru modelin yönüne geçer
	_ham.clear()
	for i in 8:
		var s := i / 7.0
		var h: Vector3
		if hedef.is_empty():
			h = (BOS[i] as Vector3).lerp(KOS[i], kos)
			h += Vector3(sin(t * 2.1 - 3.2 * s) * 0.085, sin(t * 2.1 + 0.9 - 3.6 * s) * 0.05, sin(t * 1.7 - 3.0 * s) * 0.045) * s * (1.0 + kos * 0.6)
		else:
			h = hedef[i]
			if evre == 1:
				h += Vector3(0, 0.10, -0.10) * guc * s + Vector3(sin(t * 38.0 + i), cos(t * 33.0 + i * 2.0), 0) * 0.006 * guc * s
		# uca doğru geciken izleme: kamçı gibi arkadan gelir
		pts[i] = (pts[i] as Vector3).lerp(h, 1.0 - exp(-dt * oran * (1.25 - 0.5 * s if evre != 3 else 1.0)))
		var q: Vector3 = pts[i] * (kk if i > 0 else 1.0)
		q = Vector3(-q.x, q.y, -q.z)   # tablolar +Z = ön; model düğümünde ön -Z
		_ham.append(q)
	ham4 = [_ham]
	if not m.skel.skeleton_updated.is_connected(_yerlestir):
		m.skel.skeleton_updated.connect(_yerlestir)
	var P := _yerlestir()
	if carpacak:
		_carp()
	if evre == 1:
		guc = clampf(et / GER_MAX, 0.0, 1.0)
	var isi := (1.0 + 0.9 * guc * float(evre in [1, 2, 3])) * (1.0 - 0.8 * catlak)
	for x in [beden, cam, kuyruk]:
		x.set_shader_parameter("isi", isi)
	if maske != null:
		maske.set_shader_parameter("isi", isi)
	for x in hale:
		x.set_shader_parameter("isi", isi)
	isik.light_energy = isi * (0.9 + 0.12 * sin(t * 7.0))
	tane.emission_points = P
	tane.global_transform = m.global_transform
	# durunca ayak dibinde kumul birikir, yürüyünce dağılır
	var yerde: bool = bool(who.get("grounded")) if who.get("grounded") != null else true
	if _son == Vector3.INF or who.global_position.distance_to(_son) > 0.35:
		_son = who.global_position
		_dolu = maxf(0.0, _dolu - 0.5)
	elif yerde and hh < 0.4:
		_dolu = minf(1.0, _dolu + dt * 0.5)
	kumul.set_shader_parameter("dolu", _dolu)
	kumul_mi.visible = _dolu > 0.02
	kumul_mi.global_transform = Transform3D(Basis.IDENTITY, who.global_position + Vector3.UP * 0.02)


## Oyuncu: saldırı tuşu 0,28 sn'den uzun basılı kalırsa kuyruk gerilir, bırakınca iner
func _oyuncu(dt: float) -> void:
	var c = who.combat
	if c == null:
		return
	var bas: bool = Input.is_action_pressed("attack") and not Game.ui_open
	_basili = _basili + dt if bas else 0.0
	if evre == 0 and _basili > 0.28 and who.grounded and c.action in ["", "attack"] and not c.air_attack:
		if ger():
			c.branch = ""
			c.action = ""
	if evre == 1:
		if c.action != "" and c.action != "garasu":
			birak()   # darbe yedin / kaçındın: gerilme bozulur
			return
		c.action = "garasu"
		c.t = 0.0
		who.input_locked = maxf(who.input_locked, 0.08)
		var tg = c.lock_target if c.lock_target != null and is_instance_valid(c.lock_target) else Combat.nearest_enemy(who, 5.0)
		if tg != null:
			var d: Vector3 = tg.global_position - who.global_position
			who.facing = lerp_angle(who.facing, atan2(-d.x, -d.z), minf(1.0, dt * 9.0))
		if not bas and et > 0.18:
			vur(16.0 * LazyFx.g("Stats").melee_mult(Game.profile))
	elif evre in [2, 3]:
		if c.action == "garasu":
			c.t = 0.0
			who.input_locked = maxf(who.input_locked, 0.08)
	elif c.action == "garasu":
		c.action = ""


## Su camı çatlatır: plakalar dökülür, ışık söner, mod zayıflar; kuruyunca kum yeniden ısınır
func _islak(dt: float) -> void:
	var su: bool = who.has_method("has_status") and who.has_status("wet")
	var once := catlak
	catlak = clampf(catlak + dt * (3.0 if su else -0.35), 0.0, 1.0)
	cam.set_shader_parameter("kirik", catlak)
	if once < 0.5 and catlak >= 0.5:
		_guc_yaz(0.6)
		Combat.popup_text(who.global_position + Vector3.UP * 2.2, "Cam çatladı!", Color(0.7, 0.9, 1.0))
		Sfx.play("hit_blade", who.global_position, 1.5, 0.7)
	elif once >= 0.5 and catlak < 0.5:
		_guc_yaz(1.0)


func _guc_yaz(k: float) -> void:
	var tab: Dictionary = Buffs.active if who == Game.player else (who.get("buffs") if who.get("buffs") is Dictionary else {})
	var kay = tab.get("biju_mode")
	if not (kay is Dictionary) or not (kay.get("mods") is Dictionary):
		return
	var md: Dictionary = kay["mods"]
	var asil: Dictionary = LazyFx.g("BijuModes").MODS[kademe]
	for x in ["melee", "speed", "jutsu"]:
		if md.has(x) and asil.has(x):
			md[x] = 1.0 + (float(asil[x]) - 1.0) * k


## Düşman: yakın dövüşte arada kuyruğunu gerip vurur (Enemy._attack çağırır). true = bu karede vuruşu kuyruk yönetiyor
static func dusman(e, dt: float) -> bool:
	var g = bul(e)
	if g == null:
		return false
	if g.evre == 0:
		if g.mesgul() or e.get_meta("garasu_bak", 0) > Time.get_ticks_msec():
			return false
		e.set_meta("garasu_bak", Time.get_ticks_msec() + 2600)
		if randf() > 0.45 or not g.ger():
			return false
		e.set_meta("garasu_ger", randf_range(0.4, GER_MAX))
	if g.evre == 1 and g.et >= float(e.get_meta("garasu_ger", 0.6)):
		g.vur(6.0 * float(e.power) * e.buff_mod("melee"))
	if g.mesgul():
		e.step_move(Vector3.ZERO, dt, false)
		return true
	return false


# ------------------------------------------------------------------ cam dikenler
## Çarpma: kum tacı + sıcak ışık (geçici), camlaşmış çatlak iz (kalır; en çok 16 iz, uzaklaşınca silinir)
# ------------------------------------------------------------------ düz vuruş kombosu: kuyruklar yumruk / tekmeyle aynı anda vurur
## Adım: [hareket, kaç kuyruk]. kamci: yandan yaya savrulur; sap: mızrak gibi saplanır; cekic: tepeden iner; yukari: yerden kaldırır;
## supur: bedenle birlikte döner, çevreyi biçer. Modun betiği KOMBO'yu verir; oyuncu ve düşman aynı (KeyedCombos.on_start / on_strike).
var NT := 1                   # kuyruk sayısı
var np4 := 8                  # kuyruk başına nokta
var ham4: Array = []          # her kuyruğun bu karedeki biçimi (dibe göre, model düğümü)
var hedef4: Array = []        # vuruş pozu (boşsa dinlenme)
var oran4 := 5.0
var kalca := Vector3(0, 0.95, 0)   # kuyruk dibi (model uzayı)


func _boyk() -> float:
	return 1.0 if kademe == 1 else 1.2


var KOMBO: Array = []
var iz_renk := Color(1, 0.6, 0.2)
var d_tur := ""
var d_n := 1
var d_i := 0
var d_t := 0.0
var d_hit := 0.2
var d_yon := 1.0
var d_ilk := 0                 # sıradaki kuyruk: her vuruşta başka kuyruk çalışır
var d_yer := Vector3(0, 0.3, 1.3)
var d_alt := 0.0                # kökün kalçadan yüksekliği kadar aşağı (Baryon pelerini sırttan çıkar)
var iz_mi: MeshInstance3D
var iz_yol := {}               # kuyruk -> [dünya noktaları]


static func kombo_basla(kim: Node3D, i: int) -> void:
	var g = LazyFx.g("SunaGarasu").bul(kim)
	if g != null and g.has_method("duz"):
		g.duz(i)


static func kombo_vur(kim: Node3D, i: int) -> void:
	var g = LazyFx.g("SunaGarasu").bul(kim)
	if g != null and g.has_method("duz") and g.d_tur != "":
		g.d_vurdu(i)


func duz(i: int) -> void:
	if KOMBO.is_empty() or evre in [1, 2, 3]:
		return
	var q: Array = KOMBO[i % KOMBO.size()]
	d_tur = q[0]
	d_n = mini(int(q[1]), NT)
	d_i = i
	d_t = 0.0
	d_hit = maxf(0.14, float(m.overlay.key_anim.get("hit", 0.25)) / maxf(0.1, float(m.overlay.key_spd)))
	d_yon = 1.0 if i % 2 == 0 else -1.0
	d_ilk = (d_ilk + (3 if NT > 3 else 1)) % NT
	iz_yol.clear()


func d_vurdu(i: int) -> void:
	var fin := i >= KOMBO.size() - 1
	var at: Vector3 = m.global_transform * (kalca + Vector3(-d_yer.x, d_yer.y, -d_yer.z) * _boyk())
	_duz_iz(at, fin or (bary_mi() and i % 3 == 2))
	Sfx.play("swing_heavy", at, (0.8 if fin else 1.15) + 0.05 * (i % 3), 0.55)
	if fin:
		sars(0.35)


func bary_mi() -> bool:
	return false


func _duz_iz(at: Vector3, fin: bool) -> void:   # değdiği yerde modun kendi doğası (her mod kendi betiğinde değiştirir)
	var ps := _kum(150 if fin else 45, 0.9, true)
	ps.spread = 70.0
	ps.initial_velocity_min = 0.8
	ps.initial_velocity_max = 4.5 if fin else 2.6
	ps.scale_amount_max = 2.2
	who.get_parent().add_child(ps)
	ps.global_position = at
	ps.emitting = true
	who.get_tree().create_timer(1.6).timeout.connect(ps.queue_free)


func _duz_uc(z: float, kay: float) -> Vector3:   # kuyruk ucunun yolu; z: vuruşa göre an (0 = değme)
	var H := d_yer + Vector3(kay * 0.35, 0.0, 0.0)
	var S := H
	var E := H
	match d_tur:
		"kamci":
			S = Vector3(d_yon * (1.45 + absf(kay) * 0.2), 0.95 + kay * 0.3, -0.25)
			E = Vector3(-d_yon * 1.35, -0.05 + kay * 0.3, 0.75)
			H.y += kay * 0.35
		"sap":
			S = Vector3(kay * 0.8 + d_yon * 0.25, 1.05, -0.75)
			E = H + Vector3(0, -0.05, 0.40)
			H.y += absf(kay) * 0.25
		"cekic":
			S = Vector3(kay * 0.9, 1.95, -0.35)
			E = Vector3(H.x * 1.1, -0.85, H.z + 0.05)
		"yukari":
			S = Vector3(kay * 0.7 + d_yon * 0.3, -0.80, 0.05)
			E = Vector3(H.x * 0.6, 1.75, H.z * 0.7)
		"kapan":   # iki yandan çene gibi kapanır
			S = Vector3((1.0 if kay >= 0.0 else -1.0) * (1.55 + absf(kay) * 0.3), 0.55 - absf(kay) * 0.5, 0.35)
			E = H + Vector3(-kay * 0.5, 0, 0.15)
			H.x += kay * 0.15
		"burgu":   # uçlar dönerek birleşir, matkap gibi girer
			var a := z * 26.0 + kay * 3.1
			var R := clampf(-z * 3.4, 0.06, 0.55)
			S = Vector3(cos(a) * 0.55, 0.45 + sin(a) * 0.55, -0.15)
			H += Vector3(cos(a), sin(a), 0) * R * 0.5
			E = H + Vector3(0, 0, 0.55)
	if d_tur in ["kamci", "cekic", "yukari", "kapan", "burgu", "sap"]:
		S.y -= d_alt
		if d_tur != "sap" and d_tur != "kapan" and d_tur != "burgu":
			E.y -= d_alt
	var hz := 0.13
	if z < -hz:
		return S
	if z < 0.0:
		var u := (z + hz) / hz
		return _yay(S, H, u * u * (3.0 - 2.0 * u))
	var v := minf(1.0, z / 0.13)
	return _yay(H, E, 1.0 - (1.0 - v) * (1.0 - v))


func _yay(a: Vector3, b: Vector3, u: float) -> Vector3:   # düz çizgi değil dışa bombeli yay
	var o := a.lerp(b, u)
	var dis := Vector3(o.x, 0, o.z + 0.4)
	return o + (dis.normalized() if dis.length() > 0.05 else Vector3.ZERO) * sin(u * PI) * (0.30 if d_tur == "kamci" else 0.12)


func _duz_kare(dt: float) -> void:
	if d_tur != "" and evre in [0, 4]:
		d_t += dt
		var z := d_t - d_hit
		var son := 0.34 if d_tur == "supur" else 0.26
		if z > son or who.is_dead() or (who.has_method("has_status") and who.has_status("stun")):
			d_tur = ""
		else:
			if z < 0.0:
				var h = rakip(3.2)
				d_yer = Vector3(0, 0.32 - d_alt, 1.35)
				if h != null and is_instance_valid(h):
					var q := tablo(h.global_position + Vector3.UP * minf(1.15, 0.65 * maxf(1.2, Combat.body_height(h))))
					d_yer = Vector3(clampf(q.x, -0.6, 0.6), clampf(q.y, -0.3 - d_alt * 1.3, 0.9), clampf(q.z, 0.8, 2.3))
			hedef4 = []
			for k in NT:
				hedef4.append(PackedVector3Array())
			oran4 = 13.0 if z < -0.13 else 38.0
			for j in d_n:
				var k := (d_ilk + j * maxi(1, NT / d_n)) % NT if d_n < NT else j
				var kay := (j - (d_n - 1) / 2.0) / maxf(1.0, (d_n - 1) / 2.0) if d_n > 1 else 0.0
				if d_tur == "supur":
					oran4 = lerpf(14.0, 130.0, smoothstep(-0.24, -0.12, z))   # dönerken kuyruk boyu kısalmasın
					var u := clampf((z + 0.20) / 0.46, 0.0, 1.0)
					var aci := d_yon * (2.6 - u * 6.0) + kay * 0.75
					var L := PackedVector3Array()
					for i in np4:
						var s := i / (np4 - 1.0)
						var a := aci + d_yon * s * 0.9   # uç geriden gelir
						var R := s * (1.55 + 0.35 * sin(u * PI))
						L.append(Vector3(sin(a) * R, 0.10 * sin(s * PI) + (kay * 0.35 + d_yer.y * 0.5) * s, cos(a) * R))
					hedef4[k] = L
				else:
					var uc_ := _duz_uc(z, kay)
					hedef4[k] = kol(k, uc_, {"kamci": 0.85, "sap": 0.95, "cekic": 1.55, "yukari": 0.35, "kapan": 0.55, "burgu": 0.75}[d_tur] - d_alt * 0.6, 0.75)
	_iz_ciz(dt)


## Vuran kuyruk uçlarının ardında kalan ışık şeridi (vuruş süresince)
func _iz_ciz(_dt: float) -> void:
	if iz_mi == null:
		if d_tur == "":
			return
		iz_mi = MeshInstance3D.new()
		iz_mi.mesh = ImmediateMesh.new()
		iz_mi.top_level = true
		iz_mi.material_override = ShaderMaterial.new()
		iz_mi.material_override.shader = load("res://shaders/kmod_iz.gdshader")
		iz_mi.material_override.set_shader_parameter("renk", Vector3(iz_renk.r, iz_renk.g, iz_renk.b))
		iz_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(iz_mi)
		iz_mi.global_transform = Transform3D.IDENTITY
	var im: ImmediateMesh = iz_mi.mesh
	im.clear_surfaces()
	var z := d_t - d_hit
	if d_tur != "" and z > -0.14:
		for j in mini(d_n, 5):
			var k := (d_ilk + j * maxi(1, NT / d_n)) % NT if d_n < NT else j * NT / mini(d_n, 5)
			if (ham4[k] as PackedVector3Array).size() < np4:
				continue
			if not iz_yol.has(k):
				iz_yol[k] = []
			(iz_yol[k] as Array).append([m.global_transform * (kalca + ham4[k][np4 - 1]), m.global_transform * (kalca + ham4[k][np4 - (4 if np4 > 8 else 3)]), t])
	for k in iz_yol.keys():
		var L: Array = iz_yol[k]
		while not L.is_empty() and t - float(L[0][2]) > 0.16:
			L.pop_front()
		if L.size() < 2:
			if d_tur == "":
				iz_yol.erase(k)
			continue
		im.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
		for q in L:
			var y := 1.0 - (t - float(q[2])) / 0.16
			im.surface_set_uv(Vector2(y, 0.0))
			im.surface_add_vertex(q[0])
			im.surface_set_uv(Vector2(y, 1.0))
			im.surface_add_vertex((q[1] as Vector3).lerp(q[0], 0.35 * (1.0 - y)))
		im.surface_end()


func egri(K: Array) -> PackedVector3Array:   # az noktalı çizgiyi 12 noktaya böler
	var R := PackedVector3Array()
	var n := K.size()
	for i in np4:
		var x := i / float(np4 - 1) * (n - 1.0001)
		var j := int(x)
		R.append((K[j] as Vector3).cubic_interpolate(K[mini(j + 1, n - 1)], K[maxi(j - 1, 0)], K[mini(j + 2, n - 1)], x - j))
	return R


## Kuyruk k: sırttan kalkıp omuz üstünden hedefe (tablo uzayı) uzanan yay; yay_ = tepe yüksekliği, acik = yana açılma
func kol(k: int, h: Vector3, yay_: float, acik: float) -> PackedVector3Array:
	var u := (k - (NT - 1) / 2.0) / maxf(1.0, (NT - 1) / 2.0)
	return egri([Vector3.ZERO, Vector3(u * acik * 0.45, 0.22, -0.34), Vector3(u * acik, yay_ * 0.72, -0.34), Vector3(u * acik * 0.95, yay_, 0.10),
		Vector3(u * acik * 0.75, yay_ * 0.9, 0.42).lerp(h, 0.34), Vector3(u * acik * 0.4, yay_ * 0.75, 0.55).lerp(h, 0.72), h])


func tablo(w: Vector3) -> Vector3:   # dünyadaki yer -> kuyruk tablosu (dibe göre, +Z ön)
	var l: Vector3 = m.global_transform.affine_inverse() * w - kalca
	return Vector3(-l.x, l.y, -l.z) / _boyk()


func ileri() -> Vector3:
	return -m.global_basis.z.normalized()


func rakip(menzil: float):   # kilitli hedef / düşmanın hedefi / öndeki en yakın
	var h = who.combat.lock_target if who == Game.player and who.combat != null else who.get("target")
	if h != null and is_instance_valid(h) and not h.is_dead() and h.global_position.distance_to(who.global_position) <= menzil + 0.8:
		return h
	return Combat.nearest_enemy(who, menzil, ileri(), 0.2)


func sars(k: float) -> void:
	if who == Game.player and Game.world:
		Game.world.env.add_shake(k)


class Carpma extends Node3D:
	static var izler: Array = []
	static var tac_mesh: ArrayMesh
	var t := 0.0
	var tac: MeshInstance3D
	var tm: ShaderMaterial
	var im: ShaderMaterial
	var isik: OmniLight3D

	static func koy(kim: Node3D, at: Vector3, yari: float, g: float, cam_olur: bool) -> void:
		var c := Carpma.new()
		kim.get_parent().add_child(c)
		c.global_position = at
		c._yap(yari, g, cam_olur)
		izler.append(c)
		while izler.size() > 16:
			var e = izler.pop_front()
			if is_instance_valid(e):
				e.queue_free()

	func _yap(yari: float, g: float, cam_olur: bool) -> void:
		var SG = LazyFx.g("SunaGarasu")
		if tac_mesh == null:
			var s := SurfaceTool.new()
			s.begin(Mesh.PRIMITIVE_TRIANGLES)
			for j in 9:
				for i in 105:
					s.set_uv(Vector2(i / 104.0, j / 8.0))
					s.set_normal(Vector3.UP)
					s.add_vertex(Vector3.ZERO)
			for j in 8:
				for i in 104:
					var a := j * 105 + i
					for k in [a, a + 105, a + 1, a + 1, a + 105, a + 106]:
						s.add_index(k)
			tac_mesh = s.commit()
		tm = SG._boya("tac")
		tm.set_shader_parameter("guc", g)
		tac = MeshInstance3D.new()
		tac.mesh = tac_mesh
		tac.material_override = tm
		tac.custom_aabb = AABB(Vector3(-4, -1, -4), Vector3(8, 5, 8))
		tac.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(tac)
		isik = OmniLight3D.new()
		isik.light_color = Color(1.0, 0.56, 0.2)
		isik.omni_range = 5.0 + 3.0 * g
		isik.position.y = 0.7
		add_child(isik)
		if not cam_olur:
			return
		var z := SurfaceTool.new()   # iz arazinin eğimine oturur
		z.begin(Mesh.PRIMITIVE_TRIANGLES)
		var o := global_position
		var b := yari * 1.35
		for j in 13:
			for i in 13:
				var x := (i / 6.0 - 1.0) * b
				var y := (j / 6.0 - 1.0) * b
				z.set_uv(Vector2(i / 12.0, j / 12.0))
				z.set_normal(Vector3.UP)
				z.add_vertex(Vector3(x, clampf(Game.ground_height(o.x + x, o.z + y) - o.y, -1.0, 1.0) + 0.03, y))
		for j in 12:
			for i in 12:
				var a := j * 13 + i
				for k in [a, a + 1, a + 13, a + 1, a + 14, a + 13]:
					z.add_index(k)
		im = SG._boya("iz")
		im.set_shader_parameter("tohum", float(randi() % 40))
		var mi := MeshInstance3D.new()
		mi.mesh = z.commit()
		mi.material_override = im
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(mi)

	func _process(dt: float) -> void:
		t += dt
		if tac != null:
			tm.set_shader_parameter("yas", minf(t / 0.95, 1.0))
			isik.light_energy = 5.0 * exp(-t * 4.5)
			if t > 0.95:
				tac.queue_free()
				isik.queue_free()
				tac = null
				if im == null:
					queue_free()
		if im != null:
			im.set_shader_parameter("kor", exp(-t * 0.7))
		if Game.player and global_position.distance_to(Game.player.global_position) > 220.0:
			queue_free()

	func _exit_tree() -> void:
		izler.erase(self)


class Diken extends Node3D:
	static var hepsi: Array = []
	var sahip: Node3D
	var r := 1.5
	var dmg := 4.0
	var can := 30.0
	var t := 0.0
	var mat: ShaderMaterial
	var _vurdu := {}

	static func koy(kim: Node3D, at: Vector3, yari: float, h: float) -> void:
		var d := Diken.new()
		d.sahip = kim
		d.r = yari
		d.dmg = h
		d.can = 20.0 + h * 2.0
		kim.get_parent().add_child(d)
		d.global_position = at
		d._yap()
		hepsi.append(d)

	## Dünyaya inen her darbe (WorldDamage.impact) yakındaki camı kırar
	static func darbe(pos: Vector3, yari: float, info: Dictionary) -> void:
		if hepsi.is_empty() or info.get("garasu", false):
			return
		for d in hepsi.duplicate():
			if is_instance_valid(d) and d.t > 0.15 and d.global_position.distance_to(pos) < d.r + yari:
				d.can -= float(info.get("dmg", 0.0)) * (2.0 if String(info.get("element", "")) == "suiton" else 1.0)
				if d.can <= 0.0:
					d.kir()

	func _yap() -> void:
		mat = LazyFx.g("SunaGarasu")._boya("cam")
		var s := SurfaceTool.new()
		s.begin(Mesh.PRIMITIVE_TRIANGLES)
		var rng := RandomNumberGenerator.new()
		rng.randomize()
		var n := int(12 + 15 * r)
		for k in n:
			var ac := k * 2.39996
			var uz := r * 0.92 * sqrt((k + 0.5) / n)
			var di := Vector3(cos(ac), 0, sin(ac))
			var boy := rng.randf_range(0.24, 0.40) * (1.7 - 1.0 * uz / r) * (0.8 + 0.25 * r)   # ortadakiler uzun
			var y := (di * rng.randf_range(0.25, 0.7) * uz / r + Vector3.UP).normalized()
			var q := y.cross(di).normalized()
			var h := q.cross(y)
			var en := boy * rng.randf_range(0.10, 0.15)
			var c0 := di * uz - y * 0.05
			var ton := rng.randf()
			for i in 6:
				var a0 := i * TAU / 6.0
				var a1 := (i + 1) * TAU / 6.0
				var b0 := c0 + (q * cos(a0) + h * sin(a0) * 0.7) * en
				var b1 := c0 + (q * cos(a1) + h * sin(a1) * 0.7) * en
				var g0 := b0 + y * boy * 0.3
				var g1 := b1 + y * boy * 0.3
				var uc := c0 + y * boy
				for v in [[b0, .6], [g0, .2], [g1, .2], [b0, .6], [g1, .2], [b1, .6], [g0, .2], [uc, 1.0], [g1, .2]]:
					s.set_color(Color(v[1], ton, 1.0))
					s.set_normal(y)
					s.add_vertex(v[0])
		var mi := MeshInstance3D.new()
		mi.mesh = s.commit()
		mi.material_override = mat
		add_child(mi)
		mi.scale = Vector3(1, 0.02, 1)
		var tw := mi.create_tween()
		tw.tween_property(mi, "scale", Vector3.ONE, 0.13).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)

	func _physics_process(dt: float) -> void:
		t += dt
		mat.set_shader_parameter("isi", 0.35 + 2.2 * exp(-t * 1.6))   # taze cam kor gibi, soğuyunca söner (kalır)
		if Game.player and global_position.distance_to(Game.player.global_position) > 220.0:
			_bit()   # dünya boşaldı
			return
		if t < 0.6 or Engine.get_physics_frames() % 6 != 0:
			return
		var now := Time.get_ticks_msec()
		for f in get_tree().get_nodes_in_group("fighters"):   # taraf seçmez: sahibi de basarsa kesilir
			if not is_instance_valid(f) or f.is_dead() or now < int(_vurdu.get(f.get_instance_id(), 0)):
				continue
			var v: Vector3 = f.global_position - global_position
			if absf(v.y) > 0.5 or Vector2(v.x, v.z).length() > r * 0.9:
				continue
			var hz = f.get("velocity")
			if hz is Vector3 and Vector2(hz.x, hz.z).length() < 0.6:
				continue   # kıpırdamayan kesilmez
			_vurdu[f.get_instance_id()] = now + 900
			f.take_hit({"dmg": dmg, "kind": "light", "knock": 0.0, "attacker": sahip if is_instance_valid(sahip) and sahip != f else null, "no_link": true, "saplanir": true})
			if f.has_method("apply_status"):
				f.apply_status("slow", 0.8)
			can -= 6.0
			if can <= 0.0:
				kir()
				return

	func kir() -> void:
		var ps: CPUParticles3D = LazyFx.g("SunaGarasu")._kum(130, 0.9, true)
		ps.direction = Vector3.UP
		ps.spread = 75.0
		ps.initial_velocity_min = 1.0
		ps.initial_velocity_max = 4.0
		ps.scale_amount_max = 3.6
		ps.color = Color(0.95, 0.50, 0.12)
		get_parent().add_child(ps)
		ps.global_position = global_position + Vector3.UP * 0.15
		ps.emitting = true
		get_tree().create_timer(1.6).timeout.connect(ps.queue_free)
		Sfx.play("hit_blade", global_position, 1.6, 0.8)
		_bit()

	func _bit() -> void:
		hepsi.erase(self)
		queue_free()
