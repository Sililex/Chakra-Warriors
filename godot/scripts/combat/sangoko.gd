extends "res://scripts/combat/suna_garasu.gd"
## Sangokō (mercan kabuk): üç kuyruklu (Isobu) Chakra ve Bağ Modunun ÖZGÜN görünüşü ve kabuk vuruşu (tasarım bizim; oyuncu + düşman ORTAK).
## Beden koyu, üstünde ışıyan kabuk plakaları ve dallanan kızıl mercan damarları; plakalı üç kuyruk; sağ göz hep kapalı (kanon).
## Tuş basılı: kuyruklar bedene kabuk gibi sarılır, gelen darbeyi TUTAR (bedeli chakra). Bırakınca 360 derece biçer, su yayılır,
## çevrede mercan biter: kırılana dek kalır, değen rakibe sarılır. Zayıflığı şimşek: kabuğu deler ve çatlatır. Suda çabuk toparlar.

const KUY := 3
const DUR3 := [
	[Vector3(0, 0, 0), Vector3(.06, -.12, -.16), Vector3(.24, -.20, -.36), Vector3(.52, -.06, -.48), Vector3(.72, .26, -.50), Vector3(.74, .60, -.46), Vector3(.66, .88, -.38), Vector3(.62, 1.10, -.26)],
	[Vector3(0, 0, 0), Vector3(-.06, -.12, -.16), Vector3(-.24, -.20, -.36), Vector3(-.52, -.06, -.48), Vector3(-.72, .26, -.50), Vector3(-.74, .60, -.46), Vector3(-.66, .88, -.38), Vector3(-.62, 1.10, -.26)],
	[Vector3(0, .03, 0), Vector3(0, .02, -.20), Vector3(.02, .08, -.46), Vector3(.03, .36, -.66), Vector3(0, .72, -.70), Vector3(-.04, 1.06, -.60), Vector3(-.03, 1.32, -.42), Vector3(0, 1.46, -.22)]]
const KOS3 := [
	[Vector3(0, 0, 0), Vector3(.06, .00, -.20), Vector3(.20, .02, -.46), Vector3(.32, .00, -.76), Vector3(.36, .10, -1.04), Vector3(.34, .26, -1.30), Vector3(.36, .34, -1.52), Vector3(.44, .30, -1.72)],
	[Vector3(0, 0, 0), Vector3(-.06, .02, -.20), Vector3(-.20, .10, -.44), Vector3(-.32, .12, -.72), Vector3(-.34, .24, -.98), Vector3(-.32, .42, -1.22), Vector3(-.36, .50, -1.42), Vector3(-.46, .46, -1.60)],
	[Vector3(0, .03, 0), Vector3(0, .12, -.20), Vector3(.02, .30, -.44), Vector3(.02, .40, -.70), Vector3(-.02, .54, -.96), Vector3(0, .76, -1.18), Vector3(.04, .90, -1.36), Vector3(.06, .92, -1.54)]]

static var _orgu3: ArrayMesh
static var _mercan: Array = []
static var _halka_orgu: ArrayMesh
static var _damarli := {}     # örgü -> [weakref, damar örgüsü]
static var _zirhli := {}      # örgüler -> [weakref, zırh örgüsü]
var km: Array = []
var dh: Array = []
var kv: ShaderMaterial
var zr: ShaderMaterial
var ayak: ShaderMaterial
var ayak_mi: MultiMeshInstance3D
var isikcik: OmniLight3D
var kut: Array = []           # her kuyruğun sekiz noktası: (açı arkadan, yarıçap, yükseklik)
var kut0: Array = []          # bırakma anındaki biçim
var ham3: Array = []
var sar := 0.0                # 0 açık, 1 bedene sarılı
var biriken := 0.0            # kabuğun tuttuğu hasar: biçmeyi güçlendirir
var vt := 0.0
var _acilis := 0.0


static func kur3(model, durum: Dictionary, tier: int) -> void:
	var g = LazyFx.g("Sangoko").new()
	g.set_meta("garasu", true)   # ortak tuş / düşman kodu bununla bulur
	g.m = model
	g.kademe = tier
	g.st = durum
	var n: Node = model.get_parent()
	while n != null and not n.is_in_group("fighters"):
		n = n.get_parent()
	g.who = n as Node3D
	if g.who != null:
		g.who.set_meta("sangoko", g)
	model.add_child(g)
	(durum["nodes"] as Array).append(g)
	g._yap()


func _exit_tree() -> void:
	if is_queued_for_deletion() and who != null and is_instance_valid(who) and who.has_meta("sangoko") and who.get_meta("sangoko") == self:
		who.remove_meta("sangoko")


static func _mat3(ad: String) -> ShaderMaterial:
	var s := ShaderMaterial.new()
	s.shader = load("res://shaders/sangoko_%s.gdshader" % ad)
	return s


# ------------------------------------------------------------------ örgüler
static func _kuyruk_orgu3() -> ArrayMesh:
	if _orgu3 != null:
		return _orgu3
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	s.set_normal(Vector3.UP)
	for j in 181:
		for i in 26:
			s.set_color(Color(0, 0, 0, 0))
			s.set_uv2(Vector2.ZERO)
			s.set_uv(Vector2(i / 25.0, j / 180.0))
			s.add_vertex(Vector3.ZERO)
	for j in 180:
		for i in 25:
			var a := j * 26 + i
			for k in [a, a + 26, a + 1, a + 1, a + 26, a + 27]:
				s.add_index(k)
	var bas := [181 * 26]
	var dik := func(sk: float, ac: float, uz: float, en: float, yat: float) -> void:
		for j in 6:
			for i in 7:
				s.set_color(Color(uz / 0.3, en / 0.05, yat, 1.0))
				s.set_uv2(Vector2(sk, ac))
				s.set_uv(Vector2(i / 6.0, j / 5.0))
				s.add_vertex(Vector3.ZERO)
		for j in 5:
			for i in 6:
				var a: int = bas[0] + j * 7 + i
				for k in [a, a + 7, a + 1, a + 1, a + 7, a + 8]:
					s.add_index(k)
		bas[0] += 42
	for k in range(1, 15):   # her halkanın sırtında diken, ikisinde bir yanlarda da
		dik.call((k + 0.55) / 15.0, PI * 0.5, 0.088 * (1.0 - 0.02 * k), 0.020, 0.42)
		if k % 2 == 0:
			dik.call((k + 0.55) / 15.0, deg_to_rad(42), 0.055, 0.013, 0.45)
			dik.call((k + 0.55) / 15.0, deg_to_rad(138), 0.055, 0.013, 0.45)
	for k in 5:   # uç: parmak gibi açılan sivri plakalar
		var w := (k - 2) / 2.0
		dik.call(1.0, 0.0 if w >= 0.0 else PI, 0.235 - 0.055 * absf(w), 0.024, 1.0 - 0.36 * absf(w))
	_orgu3 = s.commit()
	return _orgu3


## Dallanan mercan (üç çeşit); COLOR.r = dipten uca 0..1
static func mercan_orgu(c: int) -> ArrayMesh:
	while _mercan.size() < 3:
		var r := RandomNumberGenerator.new()
		r.seed = 40 + _mercan.size()
		var s := SurfaceTool.new()
		s.begin(Mesh.PRIMITIVE_TRIANGLES)
		_dal(s, r, Vector3(0, -0.02, 0), Vector3.UP, 0.085, 0.0125, 3, 0.0)
		s.generate_normals()
		_mercan.append(s.commit())
	return _mercan[c % 3]


static func _dal(s: SurfaceTool, r: RandomNumberGenerator, p: Vector3, d: Vector3, uz: float, en: float, kat: int, t0: float) -> void:
	var t1 := t0 + (1.0 - t0) * 0.42 if kat > 0 else 1.0
	var sap := Vector3(r.randfn(0, 0.14), 0.06, r.randfn(0, 0.14))
	var halka := func(o: Vector3, y: Vector3, w: float) -> Array:
		var e := y.cross(Vector3(0.3, 0.1, 0.9)).normalized()
		var f := y.cross(e)
		return range(6).map(func(i): return o + (e * cos(i * TAU / 6.0) + f * sin(i * TAU / 6.0)) * w)
	var a: Array = halka.call(p, d, en)
	for j in 3:
		d = (d + sap).normalized()
		p += d * uz / 3.0
		var son: bool = j == 2 and kat == 0
		var b: Array = halka.call(p, d, en * (1.0 - 0.13 * (j + 1)) if not son else 0.0008)
		var ta := t0 + (t1 - t0) * j / 3.0
		var tb := t0 + (t1 - t0) * (j + 1) / 3.0
		for i in 6:
			var i2 := (i + 1) % 6
			for v in [[a[i], ta], [a[i2], ta], [b[i], tb], [a[i2], ta], [b[i2], tb], [b[i], tb]]:
				s.set_color(Color(v[1], 0, 0))
				s.add_vertex(v[0])
		a = b
	if kat == 0:
		return
	var yan := d.cross(Vector3(0.2, 0.1, 0.9)).normalized()
	var ac := r.randf() * TAU
	for q in (2 if r.randf() < 0.55 else 3):
		ac += TAU / 2.6 + r.randf_range(-0.4, 0.4)
		_dal(s, r, p - d * uz * 0.05 * q, (d + yan.rotated(d, ac) * r.randf_range(0.55, 0.95)).normalized(), uz * r.randf_range(0.62, 0.85), en * 0.62, kat - 1, t1)


# ------------------------------------------------------------------ kurulum
func _boyk() -> float:
	return 1.0 if kademe == 1 else 1.15


func _duz_iz(at: Vector3, fin: bool) -> void:
	var ps := _kabarcik(70 if fin else 22, 0.7, true)
	ps.spread = 65.0
	ps.initial_velocity_min = 1.0
	ps.initial_velocity_max = 5.0 if fin else 3.0
	ps.scale_amount_max = 2.0
	who.get_parent().add_child(ps)
	ps.global_position = at
	ps.emitting = true
	who.get_tree().create_timer(1.4).timeout.connect(ps.queue_free)


func _yap() -> void:
	NT = KUY
	KOMBO = [["sap", 1], ["kamci", 1], ["sap", 2], ["cekic", 3], ["supur", 3]]
	iz_renk = Color(0.45, 0.95, 0.90)
	var CL = LazyFx.g("CloakLook")
	var nodes: Array = st["nodes"]
	beden = _mat3("beden")
	beden.set_shader_parameter("head_cut", CL._rest(m, "Neck").origin.y + 0.05)
	sik = beden.duplicate()
	sik.set_shader_parameter("ort", 0.97)
	kv = _mat3("damar")
	kv.set_shader_parameter("desen", load("res://assets/fx_bl/sangoko/damar.png"))
	kv.set_shader_parameter("ac", 0.0)
	kv.render_priority = 2   # örtünün ve ışımanın üstünde çizilir (yoksa altında kalıp seçilmiyordu)
	zr = _mat3("zirh")
	var derili: Array = []
	for c in m.skel.get_children():
		if c is MeshInstance3D and c.skin != null and c.visible and c.mesh is ArrayMesh and c != m.get("face_mi") and not nodes.has(c) and not String(c.name).to_lower().contains("hair"):
			derili.append(c)
	for c in derili:
		var cm := MeshInstance3D.new()
		cm.mesh = CL._rest_mesh(c.mesh)
		m.skel.add_child(cm)
		cm.skin = c.skin
		cm.skeleton = cm.get_path_to(m.skel)
		cm.material_override = sik if String(c.name).begins_with("RigidMerge") or c == m.get("body_mesh") else beden
		cm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		nodes.append(cm)
	_dip_olc(derili)
	_yuzey_isle(derili)
	_hale(derili, Color(1.0, 0.16, 0.16), Color(0.85, 0.02, 0.04), Color(0, 0, 0, 0), Color(1.0, 0.22, 0.08))   # sağ göz kapalı: parıltısı yok
	hale[0].set_shader_parameter("guc", 0.30)
	var sb: ShaderMaterial = beden.duplicate()
	sb.set_shader_parameter("sac", 1.0)
	sb.set_shader_parameter("head_cut", 99.0)
	sb.set_shader_parameter("grow", 0.003)
	CL._tint_hair(m, st, sb)
	_tac(nodes)
	# üç kuyruk
	LazyFx.g("Soen")._kuyruk_orgu()
	for i in KUY:
		var kmat := _mat3("kuyruk")
		kmat.set_shader_parameter("kalin", 1.0 if kademe == 1 else 1.2)
		km.append(kmat)
		var mi := MeshInstance3D.new()
		mi.mesh = _kuyruk_orgu3()
		mi.material_override = kmat
		mi.custom_aabb = AABB(Vector3(-3, -3, -3), Vector3(6, 6, 6))
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(mi)
		dh.append(_hale_kuyruk(LazyFx.g("Soen")._govde, Color(0.45, 0.80, 0.95), Color(1.0, 0.06, 0.08), 0.070, 0.055))
		dh[i].set_shader_parameter("guc", 0.34)
		kut.append(range(8).map(func(j): return _kutup(DUR3[i][j])))
		ham3.append(PackedVector3Array())
	# durunca ayak çevresinde biten küçük mercanlar
	ayak = _mat3("mercan")
	ayak.set_shader_parameter("buyu", 0.0)
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = mercan_orgu(0)
	mm.instance_count = 13
	for i in 13:
		var a := i * 2.39996
		mm.set_instance_transform(i, Transform3D(Basis(Vector3.UP, a * 3.0).scaled(Vector3.ONE * randf_range(0.6, 1.05)), Vector3(cos(a), 0, sin(a)) * randf_range(0.52, 0.66)))
	ayak_mi = MultiMeshInstance3D.new()
	ayak_mi.multimesh = mm
	ayak_mi.material_override = ayak
	ayak_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	ayak_mi.top_level = true
	ayak_mi.visible = false
	add_child(ayak_mi)
	isikcik = OmniLight3D.new()
	isikcik.light_color = Color(1.0, 0.34, 0.32)
	isikcik.omni_range = 4.0
	isikcik.position = Vector3(0, 1.0, 0.7)
	add_child(isikcik)
	tane = _kabarcik(26, 2.4, false)
	tane.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
	tane.emission_sphere_radius = 0.75
	tane.position = Vector3(0, 0.8, 0)
	add_child(tane)


static func _kabarcik(n: int, omur: float, tek: bool) -> CPUParticles3D:
	var ps := CPUParticles3D.new()
	var sm := SphereMesh.new()
	sm.radius = 0.012
	sm.height = 0.024
	sm.radial_segments = 12
	sm.rings = 6
	ps.mesh = sm
	ps.material_override = _mat3("kabarcik")
	ps.amount = n
	ps.lifetime = omur
	ps.one_shot = tek
	ps.explosiveness = 0.97 if tek else 0.0
	ps.local_coords = false
	ps.direction = Vector3.UP
	ps.spread = 30.0
	ps.gravity = Vector3(0, -7.5, 0) if tek else Vector3(0, 0.12, 0)
	ps.initial_velocity_min = 0.05
	ps.initial_velocity_max = 0.22
	ps.scale_amount_min = 0.35
	ps.scale_amount_max = 1.3
	var c := Curve.new()
	c.add_point(Vector2(0, 0.0 if not tek else 1.0))
	c.add_point(Vector2(0.2, 1))
	c.add_point(Vector2(0.9, 1))
	c.add_point(Vector2(1, 0))
	ps.scale_amount_curve = c
	ps.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return ps


## Baştaki geriye yatan kabuk dikenleri + sol omuzda mercan
func _tac(nodes: Array) -> void:
	var CL = LazyFx.g("CloakLook")
	var D := [PackedVector3Array(), PackedVector3Array(), PackedColorArray(), PackedInt32Array(), PackedFloat32Array()]
	for q in [[-66, -.35, .15, .022], [66, -.35, .15, .022], [-40, .05, .20, .027], [40, .05, .20, .027], [-14, .30, .15, .022], [16, .34, .17, .023], [-84, .10, .12, .019], [84, .10, .12, .019], [-58, .55, .15, .021], [58, .55, .15, .021], [0, .95, .14, .021]]:
		var a := deg_to_rad(q[0])
		var d := Vector3(sin(a), cos(a), -float(q[1])).normalized()
		_diken_ekle(D, Vector3(0, 0.015, -0.012) + d * 0.098, d * 0.75 + Vector3(0, 0.05, -0.75), Vector3(0, 0.10, -0.02) + d * 0.05, float(q[2]) * 0.86, float(q[3]), 0.6, 0.85, 0)
	var am := _dizi_orgu(D, false)
	CL._on(m, nodes, "Head", am, Transform3D(Basis.IDENTITY, m._head_center()), zr)
	var mm := _mat3("mercan")
	var om: Vector3 = CL._rest(m, "LeftUpperArm").origin
	for k in 2:
		CL._on(m, nodes, "LeftShoulder", mercan_orgu(k + 1), Transform3D(Basis(Vector3(1, 0, 0.3).normalized(), -0.45 - 0.25 * k).scaled(Vector3.ONE * (0.62 - 0.1 * k)), om + Vector3(-0.035 * signf(om.x), 0.055, -0.045 - 0.03 * k)), mm)


static func _dizi_orgu(D: Array, derili: bool) -> ArrayMesh:
	if (D[0] as PackedVector3Array).is_empty():
		return null
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = D[0]
	a[Mesh.ARRAY_NORMAL] = D[1]
	a[Mesh.ARRAY_COLOR] = D[2]
	if derili:
		a[Mesh.ARRAY_BONES] = D[3]
		a[Mesh.ARRAY_WEIGHTS] = D[4]
	var am := ArrayMesh.new()
	am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	return am


static func _kose(D: Array, v: Vector3, n: Vector3, c: Color, b: int) -> void:
	D[0].append(v)
	D[1].append(n)
	D[2].append(c)
	for x in 4:
		D[3].append(b if x == 0 else 0)
		D[4].append(1.0 if x == 0 else 0.0)


static func _diken_ekle(D: Array, p: Vector3, yon: Vector3, egil: Vector3, uz: float, en: float, yas: float, ton: float, b: int) -> void:
	yon = yon.normalized()
	var e := yon.cross(egil if yon.cross(egil).length() > 0.001 else Vector3(1, 0.3, 0)).normalized()
	var h := e.cross(yon)
	var nok := func(j: int, i: int) -> Array:
		var t := j / 6.0
		var g: float = en * pow(1.0 - t, 0.8) * (1.0 + 0.10 * cos(t * 22.0)) + 0.0004
		var a := i * TAU / 7.0
		var r := e * cos(a) + h * sin(a) * yas
		return [p + yon * uz * t + egil * uz * t * t + r * g, r.normalized(), Color(clampf(1.0 - t * 6.0, 0.0, 1.0) * 0.8, 0, ton)]
	for j in 6:
		for i in 7:
			for q in [[j, i], [j + 1, i], [j, i + 1], [j, i + 1], [j + 1, i], [j + 1, i + 1]]:
				var v: Array = nok.call(q[0], q[1])
				_kose(D, v[0], v[1], v[2], b)


## Damarlar + kabuk plakaları: ikisi de giysinin gerçek yüzeyinden, iş parçacığında; aynı giyside önbellekten
func _yuzey_isle(derili: Array) -> void:
	if derili.is_empty():
		return
	var CL = LazyFx.g("CloakLook")
	var S = LazyFx.g("Soen")
	var ben: WeakRef = weakref(self)
	var ana = derili[0]
	for src in derili:
		var nk: int = src.mesh.surface_get_array_len(0) if src.mesh.get_surface_count() > 0 else 0
		if src.skin.get_bind_count() > ana.skin.get_bind_count() or (src.skin.get_bind_count() == ana.skin.get_bind_count() and nk > ana.mesh.surface_get_array_len(0)):
			ana = src
	var hepsi: Array = []
	var zkey := ""
	for src in derili:
		var bag := {}
		for b in src.skin.get_bind_count():
			var bn := String(src.skin.get_bind_name(b))
			if bn == "" and src.skin.get_bind_bone(b) >= 0:
				bn = m.skel.get_bone_name(src.skin.get_bind_bone(b))
			bag[bn] = b
		var yuz: Array = []
		for si in src.mesh.get_surface_count():
			var ar: Array = src.mesh.surface_get_arrays(si)
			if ar[Mesh.ARRAY_VERTEX] != null:
				hepsi.append(ar[Mesh.ARRAY_VERTEX])
			if ar[Mesh.ARRAY_BONES] != null and ar[Mesh.ARRAY_NORMAL] != null and ar[Mesh.ARRAY_INDEX] != null:
				yuz.append([ar[Mesh.ARRAY_VERTEX], ar[Mesh.ARRAY_NORMAL], ar[Mesh.ARRAY_BONES], ar[Mesh.ARRAY_WEIGHTS], ar[Mesh.ARRAY_INDEX]])
		var key: int = src.mesh.get_instance_id()
		zkey += "%d/" % key
		if src == ana:
			set_meta("bag", bag)
		if yuz.is_empty():
			continue
		if _damarli.has(key) and _damarli[key][0].get_ref() != null:
			_derile(src, _damarli[key][1], kv)
			continue
		var kol := {}   # kemik bağı -> damar boyu
		for bn: String in bag:
			kol[bag[bn]] = 0.080 if bn.contains("Arm") or bn.contains("Shoulder") else 0.095 if bn.contains("Leg") else 0.0 if ["Hand", "Foot", "Toe", "Head", "Neck", "Thumb", "Index", "Middle", "Ring", "Little"].any(func(x): return bn.contains(x)) else 0.125
		var ks: WeakRef = weakref(src)
		var orgu: WeakRef = weakref(src.mesh)
		WorkerThreadPool.add_task(func():
			var son: Array = S._isle_is(yuz, kol, true)
			(func():
				var a = S._orgu(son[0])
				if orgu.get_ref() != null:
					_damarli[key] = [orgu, a]
				var g = ben.get_ref()
				if ks.get_ref() != null and g != null and not g.is_queued_for_deletion():
					g._derile(ks.get_ref(), a, g.kv)).call_deferred())
	var bg: Dictionary = get_meta("bag")
	if _zirhli.has(zkey):
		_derile(ana, _zirhli[zkey], zr)
		return
	var yer := {}
	for bn in ["Hips", "Spine", "Chest", "UpperChest", "Neck", "RightUpperArm", "RightLowerArm", "RightHand", "LeftUpperArm", "LeftLowerArm", "LeftHand", "RightLowerLeg", "RightFoot", "LeftLowerLeg", "LeftFoot"]:
		yer[bn] = CL._rest(m, bn).origin
	var as_: WeakRef = weakref(ana)
	WorkerThreadPool.add_task(func():
		var D := _zirh_is(hepsi, yer, bg)
		(func():
			var am := _dizi_orgu(D, true)
			if _zirhli.size() > 40:
				_zirhli.clear()
			_zirhli[zkey] = am
			var g = ben.get_ref()
			if as_.get_ref() != null and g != null and not g.is_queued_for_deletion():
				g._derile(as_.get_ref(), am, g.zr)).call_deferred())


func _derile(src: MeshInstance3D, a, mat: Material) -> void:
	if a == null:
		return
	var mi := MeshInstance3D.new()
	mi.mesh = a
	m.skel.add_child(mi)
	mi.skin = src.skin
	mi.skeleton = mi.get_path_to(m.skel)
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	(st["nodes"] as Array).append(mi)


## Kabuk plakaları (dinlenme duruşu, ön +Z): sırtta beş sıra, omuzda üç, ön kolda dört, baldırda üç
static func _zirh_is(hepsi: Array, yer: Dictionary, bag: Dictionary) -> Array:
	const HC := 0.022
	var kova := {}
	for vv: PackedVector3Array in hepsi:
		for v in vv:
			var k := Vector3i((v / HC).floor())
			if not kova.has(k):
				kova[k] = v
	var D := [PackedVector3Array(), PackedVector3Array(), PackedColorArray(), PackedInt32Array(), PackedFloat32Array()]
	var ny: float = yer["Neck"].y
	var hy: float = yer["Hips"].y
	for si in 5:
		var sayi: int = [3, 4, 5, 4, 3][si]
		var gn: float = [.115, .150, .150, .130, .105][si]
		var y := lerpf(ny - 0.075, hy + 0.055, si / 4.0)
		var kem := "UpperChest" if y > yer["UpperChest"].y else "Chest" if y > yer["Chest"].y else "Spine" if y > yer["Spine"].y else "Hips"
		for q in sayi:
			var u := (q - (sayi - 1) / 2.0) * 2.0 / maxf(1.0, sayi - 1)
			_plaka_ekle(D, kova, HC, Vector3(u * gn, y, 0.02), Vector3(u * 0.35, 0.05, -1), Vector3(0, -1, -0.12), 0.072, 0.060, 0.026, 0.060 if (q + si) % 2 == 0 else 0.0, 0.3 + 0.3 * ((q * 7 + si) % 3) / 2.0, int(bag.get(kem, 0)), 0.26)
	for sd in ["Right", "Left"]:
		var ua: Vector3 = yer[sd + "UpperArm"]
		var la: Vector3 = yer[sd + "LowerArm"]
		var hd: Vector3 = yer[sd + "Hand"]
		var a1 := la - ua
		for q in [[.62, .062, .066, .05], [.32, .070, .076, .07], [.03, .070, .072, .09]]:
			_plaka_ekle(D, kova, HC, ua + a1 * float(q[0]), Vector3(0, 1, -0.12), a1.normalized(), q[1], q[2], .030, q[3], .5, int(bag.get(sd + "UpperArm", 0)), 0.16)
		var a2 := hd - la
		for k in 4:
			_plaka_ekle(D, kova, HC, la + a2 * float([.84, .58, .32, .08][k]), Vector3(0, 0.75, -0.65), a2.normalized(), .046, .042 + .004 * k, .016, .045 if k % 2 == 1 else 0.0, .3 + .2 * k, int(bag.get(sd + "LowerArm", 0)), 0.14)
		var ll: Vector3 = yer[sd + "LowerLeg"]
		var a3: Vector3 = yer[sd + "Foot"] - ll
		for k in 3:
			_plaka_ekle(D, kova, HC, ll + a3 * float([.78, .46, .13][k]), Vector3(signf(ll.x) * 0.3, 0, 1), a3.normalized(), .066, .046 + .005 * k, .016, .05 if k == 2 else 0.0, .3 + .2 * k, int(bag.get(sd + "LowerLeg", 0)), 0.18)
	return D


static func _plaka_ekle(D: Array, kova: Dictionary, hc: float, c: Vector3, d: Vector3, asagi: Vector3, boy: float, en: float, kalk: float, dik: float, ton: float, b: int, azami: float) -> void:
	d = d.normalized()
	var a := (asagi - d * asagi.dot(d)).normalized()
	var e := d.cross(a)
	var orn: Array = []   # 5x5 yüzey örneği: dışarıdan içeri ilk dolu göz
	var dolu: Array = []
	for i in 5:
		for j in 5:
			var p := c + a * ((i / 2.0 - 1.0) * boy) + e * ((j / 2.0 - 1.0) * en * 0.9)
			var son := -1.0
			var t := azami
			while t > 0.0:
				var v = kova.get(Vector3i(((p + d * t) / hc).floor()))
				if v != null:
					son = ((v as Vector3) - p).dot(d)
					break
				t -= 0.008
			orn.append(son)
			if son > 0.0:
				dolu.append(son)
	if dolu.size() < 5:
		return
	dolu.sort()
	var orta: float = dolu[dolu.size() / 2]
	for i in 25:
		orn[i] = clampf(orn[i] if orn[i] > 0.0 else orta - 0.012, orta - 0.035, orta + 0.022)
	var G: Array = []
	var R: Array = []
	for i in 11:
		var u := i / 5.0 - 1.0
		var ge: float = (1.0 - pow(maxf(0.0, u), 2.6) * 0.98) * (0.72 + 0.28 * (1.0 - pow(maxf(0.0, -u), 3.0)))
		for j in 9:
			var w := j / 4.0 - 1.0
			var x := (u + 1.0) * 2.0
			var y := (w * ge / 0.9 + 1.0) * 2.0
			var x0 := clampi(int(x), 0, 3)
			var y0 := clampi(int(y), 0, 3)
			var fx := clampf(x - x0, 0.0, 1.0)
			var fy := clampf(y - y0, 0.0, 1.0)
			var h: float = lerpf(lerpf(orn[x0 * 5 + y0], orn[x0 * 5 + y0 + 1], fy), lerpf(orn[x0 * 5 + 5 + y0], orn[x0 * 5 + 6 + y0], fy), fx)
			h = lerpf(h, orta, 0.25)
			var kn := maxf(absf(w), absf(u))
			var ust := 1.0 - pow(kn, 5.0)
			G.append(c + a * (u * boy) + e * (w * en * ge) + d * (h + 0.006 + (0.013 + kalk * (u + 1.0) / 2.0) * (0.25 + 0.75 * ust) + 0.006 * (1.0 - w * w) - (0.004 if kn > 0.99 else 0.0)))
			R.append(Color(pow(maxf(0.0, (kn - 0.72) / 0.28), 1.2), 0, ton))
	var N: Array = []
	for i in 11:
		for j in 9:
			var du: Vector3 = G[mini(i + 1, 10) * 9 + j] - G[maxi(i - 1, 0) * 9 + j]
			var dw: Vector3 = G[i * 9 + mini(j + 1, 8)] - G[i * 9 + maxi(j - 1, 0)]
			var n := du.cross(dw)
			n = n.normalized() if n.length() > 1e-8 else d
			N.append(n if n.dot(d) > 0.0 else -n)
	for i in 10:
		for j in 8:
			var q := i * 9 + j
			for k in [q, q + 1, q + 9, q + 1, q + 10, q + 9]:
				_kose(D, G[k], N[k], R[k], b)
	if dik > 0.0:
		_diken_ekle(D, (G[6 * 9 + 4] as Vector3) - d * 0.006, d + a * 0.25, -a * 0.35, dik, dik * 0.26, 1.0, 0.9, b)


# ------------------------------------------------------------------ kabuk + biçme
func ger() -> bool:
	if evre != 0 or who == null or who.is_dead() or float(who.get("chakra")) < CHAKRA or catlak > 0.5:
		return false   # çatlak kabukla sarınılmaz
	evre = 1
	et = 0.0
	guc = 0.0
	biriken = 0.0
	m.overlay.play_keys({"len": 60.0, "hit": 99.0, "keys": [
		C.t(0.0, 0.35, 0, 4, C.R_GUARD, C.L_GUARD, F.FIGHT), C.t(0.28, 0.80, 0, 20, C.R_SEAL, C.L_SEAL, F.LOW),
		C.t(60.0, 0.80, 0, 20, C.R_SEAL, C.L_SEAL, F.LOW)]}, 1.0)
	Sfx.play("water", who.global_position, 0.7, 0.7)
	return true


func vur(dmg: float) -> void:
	if evre != 1:
		return
	guc = clampf(et / GER_MAX, 0.0, 1.0)
	who.set("chakra", maxf(0.0, float(who.get("chakra")) - CHAKRA * (1.0 + guc)))
	hasar = dmg * (1.0 + 1.0 * guc) + minf(biriken * 0.5, dmg * 1.2)   # kabuğun yediği darbe biçmeye geçer
	evre = 2
	et = 0.0
	vt = 0.0
	kut0 = kut.duplicate(true)
	m.overlay.play_keys({"len": 1.0, "hit": 0.16, "keys": [
		C.t(0.0, 0.80, 0, 20, C.R_SEAL, C.L_SEAL, F.LOW), C.t(0.14, 0.65, 0, 4, C.R_SPREAD, C.L_SPREAD, F.LOW),
		C.t(0.50, 0.65, 0, 6, C.R_SPREAD, C.L_SPREAD, F.LOW), C.t(1.0, 0.35, 0, 4, C.R_GUARD, C.L_GUARD, F.FIGHT)]}, 1.0)
	Sfx.play("swing_heavy", who.global_position + Vector3.UP, 0.7)


func birak() -> void:
	if evre == 1:
		m.overlay.play_keys({"len": 0.3, "hit": 9.0, "keys": [C.t(0.0, 0.6, 0, 12, C.R_SEAL, C.L_SEAL, F.LOW), C.t(0.3, 0.35, 0, 4, C.R_GUARD, C.L_GUARD, F.FIGHT)]}, 1.0)
	super.birak()


## Gelen darbe (Player / Enemy take_hit ortak çağırır). true = kabuk tuttu, darbe geçmedi
static func tut(f: Node3D, info: Dictionary) -> bool:
	if not f.has_meta("sangoko"):
		return false
	var g = f.get_meta("sangoko")
	if not is_instance_valid(g) or g.is_queued_for_deletion():
		f.remove_meta("sangoko")
		return false
	return g._tut(info)


func _tut(info: Dictionary) -> bool:
	var sarili: bool = evre == 1 and et > 0.28
	if String(info.get("element", "")) == "raiton" and float(info.get("dmg", 0.0)) > 0.0:   # şimşek ıslak kabuğu deler
		if catlak < 0.5:
			catlak = 1.0
			_guc_yaz(0.6)
			Combat.popup_text(who.global_position + Vector3.UP * 2.2, "Kabuk çatladı!", Color(0.7, 0.9, 1.0))
			Sfx.play("hit_blade", who.global_position, 0.8, 0.8)
		catlak = 1.0
		if evre == 1:
			birak()
		return false
	if not sarili or info.get("sure", false):
		return false
	var h: float = float(info.get("dmg", 5.0)) * Combat.jutsu_factor(info)
	var bedel := h * 0.35
	var ck := float(who.get("chakra"))
	if ck < bedel or Combat.crushes_guard(info, who):   # chakra yetmezse ya da dev gövde ezerse kabuk açılır
		who.set("chakra", maxf(0.0, ck - bedel))
		Combat.popup_text(who.global_position + Vector3.UP * 2.2, "Kabuk kırıldı!", Color(1.0, 0.6, 0.45))
		Sfx.play("hit_heavy", who.global_position, 0.6)
		catlak = maxf(catlak, 0.75)
		_guc_yaz(0.6)
		birak()
		return false
	who.set("chakra", ck - bedel)
	biriken += h
	Combat.note_block(who, info)
	Sfx.play("block", who.global_position, 0.8, 0.8)
	var ps := _kabarcik(16, 0.5, true)
	ps.spread = 80.0
	ps.initial_velocity_max = 3.0
	who.get_parent().add_child(ps)
	var a = info.get("attacker")
	var y: Vector3 = (a.global_position - who.global_position) * Vector3(1, 0, 1) if a is Node3D and is_instance_valid(a) else Vector3.FORWARD
	ps.global_position = who.global_position + Vector3.UP * 1.1 + y.normalized() * 0.55
	ps.emitting = true
	get_tree().create_timer(1.0).timeout.connect(ps.queue_free)
	return true


func _carp() -> void:
	var r := 2.5 + 0.7 * guc
	var at: Vector3 = who.global_position
	var vurulan: Array = Combat.hit_sphere(who, at + Vector3.UP * 0.8, r, {"dmg": hasar, "knock": 8.0 + 6.0 * guc, "launch": 2.5 + 2.0 * guc, "kind": "heavy", "melee": true, "element": "suiton", "hitstop": 0.08, "sangoko": true})
	for f in vurulan:
		if is_instance_valid(f) and f.has_method("apply_status"):
			f.apply_status("wet", 4.0)
	Sfx.play("water", at, 0.6)
	if not vurulan.is_empty():
		Sfx.play("hit_heavy", at, 0.85)
	var ps := _kabarcik(int(90 + 110 * guc), 1.0, true)
	ps.emission_shape = CPUParticles3D.EMISSION_SHAPE_RING
	ps.emission_ring_axis = Vector3.UP
	ps.emission_ring_radius = 1.3
	ps.emission_ring_inner_radius = 0.7
	ps.emission_ring_height = 0.1
	ps.spread = 38.0
	ps.radial_accel_min = 2.0
	ps.radial_accel_max = 7.0
	ps.initial_velocity_min = 1.4
	ps.initial_velocity_max = 4.2 + 1.5 * guc
	ps.scale_amount_max = 2.2
	who.get_parent().add_child(ps)
	ps.global_position = at + Vector3.UP * 0.1
	ps.emitting = true
	get_tree().create_timer(1.6).timeout.connect(ps.queue_free)
	if who == Game.player and Game.world:
		Game.world.env.add_shake(0.35 + 0.3 * guc)
	Mercan.koy(who, at, r / 2.5, hasar * 0.10)


# ------------------------------------------------------------------ her kare
## Kutupsal: açı bedenin ARKASINDAN başlar; kuyruk bedenin çevresine dolanır, içinden geçmez
func _kutup(p: Vector3) -> Vector3:
	var z := p.z + dip.z   # beden ekseni kuyruk dibinin önünde
	return Vector3(atan2(p.x, -z), Vector2(p.x, z).length(), p.y)


func _acik(p: Vector3) -> Vector3:   # kutupsal -> model düğümü (ön -Z), dibe göre
	return Vector3(-p.y * sin(p.x), p.z, p.y * cos(p.x) + dip.z)


func _yerlestir() -> PackedVector3Array:
	var P := PackedVector3Array()
	if m == null or not is_instance_valid(m) or m.skel == null or ham3.is_empty() or ham3[KUY - 1].size() < 8:
		return P
	var hp: Transform3D = m.skel.get_bone_global_pose(m.skel.find_bone("Hips"))
	var ms: Transform3D = m.global_transform.affine_inverse() * m.skel.global_transform
	var don: Basis = hp.basis.orthonormalized() * LazyFx.g("CloakLook")._rest(m, "Hips").basis.orthonormalized().inverse()
	var hip: Vector3 = ms * (hp.origin + don * dip)
	var mb: Basis = ms.basis.orthonormalized()
	var dn: Basis = mb * don * mb.inverse()
	var eks := hip + Vector3(0, 0, dip.z)   # beden ekseni
	for k in KUY:
		P = PackedVector3Array()
		var U := PackedVector3Array()
		for i in 8:
			var q: Vector3 = ham3[k][i]
			P.append(hip + (dn * q).lerp(q, smoothstep(0.1, 0.6 if evre in [1, 2, 3] else 1.0, i / 7.0)))
		var u := Vector3.UP
		for i in 8:   # sırt yönü kuyruk boyunca taşınır; sarılınca dışarı bakar
			var T: Vector3 = (P[mini(i + 1, 7)] - P[maxi(i - 1, 0)]).normalized()
			u = (u - T * u.dot(T)).normalized()
			var dis: Vector3 = (P[i] - eks) * Vector3(1, 0, 1)
			var w := u.lerp(dis.normalized(), clampf(sar * 1.2, 0.0, 1.0)) if dis.length() > 0.05 else u
			w = w - T * w.dot(T)
			U.append(w.normalized() if w.length() > 0.05 else u)
		km[k].set_shader_parameter("pts", P)
		km[k].set_shader_parameter("sirt", U)
		dh[k].set_shader_parameter("pts", P)
	kalca = hip
	uc = P[7]
	return P


func _process(dt: float) -> void:
	if who == null or not is_instance_valid(who) or m == null or Game.paused:
		return
	t += dt
	et += dt
	_acilis = minf(1.6, _acilis + dt * 0.9)
	kv.set_shader_parameter("ac", _acilis)
	if who == Game.player:
		_oyuncu(dt)
	elif evre == 1 and et > 2.5:   # düşman dövüşten koptuysa kabukta kalmaz
		birak()
	if evre in [1, 2] and (who.is_dead() or (who.has_method("has_status") and who.has_status("stun"))):
		birak()
	if evre == 1:   # kabuğu tutmak da chakra yer
		who.set("chakra", maxf(0.0, float(who.get("chakra")) - dt * 4.0))
		if float(who.get("chakra")) <= 0.0:
			birak()
	_islak(dt)
	var v: Vector3 = who.get("velocity") if who.get("velocity") is Vector3 else Vector3.ZERO
	hiz = hiz.lerp(v, minf(1.0, dt * 5.0))
	var hh := Vector2(hiz.x, hiz.z).length()
	var kos := clampf(hh / 7.0, 0.0, 1.0)
	var carpacak := false
	if evre in [2, 3]:
		vt += dt
		if evre == 2 and vt >= 0.16:
			evre = 3
			et = 0.0
			carpacak = true
		elif evre == 3 and vt > 0.80:
			evre = 4
			et = 0.0
	elif evre == 4 and et > 0.7:
		evre = 0
	if evre == 1:
		guc = clampf(et / GER_MAX, 0.0, 1.0)
	sar = move_toward(sar, 1.0 if evre == 1 else 0.0, dt * (3.6 if evre == 1 else 6.0))
	hedef4 = []
	_duz_kare(dt)
	var kk := _boyk()
	var ez := -dip.z
	for k in KUY:
		var P := PackedVector3Array()
		var w := t + k * 1.7
		var H: PackedVector3Array = hedef4[k] if not hedef4.is_empty() else PackedVector3Array()   # düz vuruş: kuyruk komboya katılır
		if not H.is_empty():
			for i in 8:   # düz uzayda izlenir (kutupsalda omuz üstünden geçemez), açı kuyruk boyunca kesintisiz yazılır
				var o := _acik(kut[k][i])
				o = o.lerp(Vector3(-H[i].x, H[i].y, -H[i].z) * kk, 1.0 - exp(-dt * oran4 * (1.25 - 0.5 * i / 7.0)))
				P.append(o)
				kut[k][i] = _kutup(Vector3(-o.x, o.y, -o.z))
			ham3[k] = P
			continue
		for i in 8:
			var s := i / 7.0
			if evre in [2, 3]:
				var d2 := smoothstep(0.0, 0.12, vt)
				var d3 := smoothstep(0.05, 0.50, vt)
				var ac := Vector3((7.6 + 1.3 * k) * pow(s, 0.9), ez + (1.72 + 0.10 * k + 0.35 * guc) * s, float([-0.60, -0.40, -0.18][k]) * smoothstep(0.0, 0.4, s))
				var sn := Vector3((1.3 * (k - 1) + 0.3) * pow(s, 1.2), ac.y, ac.z)
				kut[k][i] = (kut0[k][i] as Vector3).lerp(ac, d2).lerp(sn, d3)
			else:
				var h: Vector3
				if evre == 1:
					h = Vector3((6.6 + 0.7 * k) * s, lerpf(ez, 0.47, smoothstep(0.0, 0.3, s)) - 0.05 * s * k, (float([-0.62, -0.02, 0.54][k]) + 0.16 * s) * smoothstep(0.0, 0.35, s))
					h.y += (0.004 * sin(t * 70.0 + i) - 0.03 * guc) * s
				else:
					h = _kutup((DUR3[k][i] as Vector3).lerp(KOS3[k][i], kos)) * Vector3(1, kk, kk)
					h.x += sin(w * 1.8 - 3.0 * s) * 0.10 * s
					h.z += sin(w * 2.1 - 3.5 * s) * 0.06 * s * (1.0 + kos * 0.6)
				if i == 0:
					h.x = 0.0
				kut[k][i] = (kut[k][i] as Vector3).lerp(h, 1.0 - exp(-dt * (8.0 if evre == 1 else 5.0) * (1.2 - 0.4 * s)))
			P.append(_acik(kut[k][i]))
		ham3[k] = P
	ham4 = ham3
	if not m.skel.skeleton_updated.is_connected(_yerlestir):
		m.skel.skeleton_updated.connect(_yerlestir)
	_yerlestir()
	if carpacak:
		_carp()
	var isi := 1.0 + 0.55 * guc * float(evre in [1, 2, 3])
	for x in [beden, kv]:
		x.set_shader_parameter("isi", isi * (1.0 - 0.7 * catlak))
	zr.set_shader_parameter("isi", isi)
	zr.set_shader_parameter("catlak", catlak)
	for x in hale:
		x.set_shader_parameter("isi", isi * (1.0 - 0.7 * catlak))
	for x in km:
		x.set_shader_parameter("isi", isi)
		x.set_shader_parameter("catlak", catlak)
		x.set_shader_parameter("sis", 0.75 * sar + 0.25 * float(evre in [2, 3]))
	isikcik.light_energy = isi * (0.38 + 0.05 * sin(t * 2.6)) * (1.0 - 0.7 * catlak)
	var yerde: bool = bool(who.get("grounded")) if who.get("grounded") != null else true
	_dolu = clampf(_dolu + dt * (0.9 if yerde and hh < 0.4 else -3.5), 0.0, 1.0)
	ayak_mi.visible = _dolu > 0.02
	ayak.set_shader_parameter("buyu", _dolu)
	ayak_mi.global_transform = Transform3D(Basis.IDENTITY, who.global_position)


## Çatlak kabuk yavaş kapanır; ıslakken üç kat çabuk (Isobu su canavarı)
func _islak(dt: float) -> void:
	if catlak <= 0.0:
		return
	var once := catlak
	var su: bool = who.has_method("has_status") and who.has_status("wet")
	catlak = maxf(0.0, catlak - dt * 0.14 * (3.0 if su else 1.0))
	if once >= 0.5 and catlak < 0.5:
		_guc_yaz(1.0)


# ------------------------------------------------------------------ çevrede kalan mercan
## Yerden biter, KIRILANA dek kalır. Sahibine ve dostlarına dokunmaz; değen rakibe sarılır (yavaşlatır, üçüncüde tutar). Su onarır.
class Mercan extends Node3D:
	static var hepsi: Array = []
	var sahip: Node3D
	var r := 1.0
	var dmg := 3.0
	var ilk := 40.0
	var can := 40.0
	var t := 0.0
	var mat: ShaderMaterial
	var dm: ShaderMaterial
	var dmi: MeshInstance3D
	var isik: OmniLight3D
	var yerler := PackedVector3Array()
	var _vurdu := {}
	var _sayi := {}

	static func koy(kim: Node3D, at: Vector3, olcek: float, h: float) -> void:
		var y := Game.ground_height(at.x, at.z)
		if absf(at.y - y) > 2.0:
			return
		var d := Mercan.new()
		d.sahip = kim
		d.r = olcek
		d.dmg = h
		d.ilk = 26.0 + h * 5.0
		d.can = d.ilk
		kim.get_parent().add_child(d)
		d.global_position = Vector3(at.x, y, at.z)
		d._yap()
		hepsi.append(d)
		while hepsi.size() > 10:
			hepsi[0]._bit()

	## Dünyaya inen darbeler (WorldDamage.impact): kırar; su onarır
	static func darbe(pos: Vector3, yari: float, info: Dictionary) -> void:
		if hepsi.is_empty() or info.get("sangoko", false):
			return
		for d in hepsi.duplicate():
			if not is_instance_valid(d) or d.t < 0.2 or d.global_position.distance_to(pos) > d.r * 1.8 + yari:
				continue
			if String(info.get("element", "")) == "suiton":
				d.can = minf(d.ilk, d.can + float(info.get("dmg", 0.0)))
				continue
			d.can -= float(info.get("dmg", 0.0))
			if d.can <= 0.0:
				d.kir()

	func _yap() -> void:
		var S = LazyFx.g("Sangoko")
		mat = S._mat3("mercan")
		mat.set_shader_parameter("buyu", 0.0)
		var o := global_position
		var xf := [[], [], []]
		for i in 33:
			var a := i * 2.39996 + randf_range(-0.2, 0.2)
			var u := randf_range(0.95, 1.75) * r
			var p := Vector3(sin(a) * u, 0, cos(a) * u)
			p.y = Game.ground_height(o.x + p.x, o.z + p.z) - o.y
			if absf(p.y) > 1.2:
				continue
			yerler.append(p)
			var yat := Basis(Vector3(cos(a), 0, -sin(a)), 0.38)   # dışa yatık
			xf[i % 3].append(Transform3D((yat * Basis(Vector3.UP, randf() * TAU)).scaled(Vector3.ONE * randf_range(1.6, 2.6)), p))
		for c in 3:
			var mu := MultiMesh.new()
			mu.transform_format = MultiMesh.TRANSFORM_3D
			mu.mesh = S.mercan_orgu(c)
			mu.instance_count = xf[c].size()
			for i in xf[c].size():
				mu.set_instance_transform(i, xf[c][i])
			var mi := MultiMeshInstance3D.new()
			mi.multimesh = mu
			mi.material_override = mat
			mi.custom_aabb = AABB(Vector3(-2.6, -1.5, -2.6) * r, Vector3(5.2, 3.5, 5.2) * r)
			add_child(mi)
		# su halkası: çevrenin gerçek yüksekliğine oturur
		var s := SurfaceTool.new()
		s.begin(Mesh.PRIMITIVE_TRIANGLES)
		for i in 97:
			var a := i / 96.0 * TAU
			var h := clampf(Game.ground_height(o.x + sin(a) * 2.5 * r, o.z + cos(a) * 2.5 * r) - o.y, -1.0, 1.0)
			for j in 9:
				s.set_uv(Vector2(i / 96.0, j / 8.0))
				s.set_color(Color(h * 0.5 + 0.5, 0, 0))
				s.set_normal(Vector3.UP)
				s.add_vertex(Vector3.ZERO)
		for i in 96:
			for j in 8:
				var a := i * 9 + j
				for k in [a, a + 9, a + 1, a + 1, a + 9, a + 10]:
					s.add_index(k)
		dm = S._mat3("dalga")
		dm.set_shader_parameter("boy", r)
		dmi = MeshInstance3D.new()
		dmi.mesh = s.commit()
		dmi.material_override = dm
		dmi.custom_aabb = AABB(Vector3(-3, -1.5, -3) * r, Vector3(6, 3.5, 6) * r)
		dmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(dmi)
		isik = OmniLight3D.new()
		isik.light_color = Color(1.0, 0.24, 0.20)
		isik.omni_range = 3.5 * r
		isik.position.y = 0.6
		add_child(isik)

	func _physics_process(dt: float) -> void:
		t += dt
		if t < 1.6:
			mat.set_shader_parameter("buyu", clampf((t - 0.08) / 0.45, 0.0, 1.0))
			mat.set_shader_parameter("isi", 0.8 + 2.0 * exp(-t * 3.0))
			if dmi != null:
				dm.set_shader_parameter("yas", t)
				if t > 1.2:
					dmi.queue_free()
					dmi = null
		isik.light_energy = 0.18 + 3.2 * exp(-t * 4.0)
		mat.set_shader_parameter("ezik", 1.0 - clampf(can / ilk, 0.0, 1.0))
		if Game.player and global_position.distance_to(Game.player.global_position) > 220.0:
			_bit()   # dünya boşaldı
			return
		if t < 0.7 or Engine.get_physics_frames() % 6 != 0:
			return
		var now := Time.get_ticks_msec()
		for f in get_tree().get_nodes_in_group("fighters"):
			if not is_instance_valid(f) or f == sahip or f.is_dead() or now < int(_vurdu.get(f.get_instance_id(), 0)):
				continue
			var v: Vector3 = f.global_position - global_position
			if absf(v.y) > 1.3 or Vector2(v.x, v.z).length() > r * 1.75 + 0.35:
				continue
			if is_instance_valid(sahip) and not Combat.hostile(sahip, f):
				continue
			for p in yerler:
				if Vector2(v.x - p.x, v.z - p.z).length() < 0.34 and absf(v.y - p.y) < 0.8:
					_deg(f, now)
					break

	func _deg(f, now: int) -> void:
		var id: int = f.get_instance_id()
		_vurdu[id] = now + 900
		_sayi[id] = int(_sayi.get(id, 0)) + 1
		f.take_hit({"dmg": dmg, "kind": "light", "knock": 0.0, "attacker": sahip if is_instance_valid(sahip) else null, "no_link": true, "saplanir": true, "sangoko": true})
		if not is_instance_valid(f) or not f.has_method("apply_status"):
			return
		f.apply_status("slow", 1.2)
		if int(_sayi[id]) % 3 == 0:
			f.apply_status("stun", 0.8)
			Combat.popup_text(f.global_position + Vector3.UP * 2.2, "Mercan sardı!", Color(1.0, 0.55, 0.5))
			can -= ilk * 0.34   # saran mercan kopar

	func kir() -> void:
		var ps := CPUParticles3D.new()
		ps.mesh = LazyFx.g("Sangoko").TetraMesh()
		var sm := StandardMaterial3D.new()
		sm.albedo_color = Color(0.95, 0.32, 0.28)
		sm.roughness = 0.6
		ps.material_override = sm
		ps.amount = 150
		ps.lifetime = 1.0
		ps.one_shot = true
		ps.explosiveness = 0.97
		ps.emission_shape = CPUParticles3D.EMISSION_SHAPE_POINTS
		ps.emission_points = yerler
		ps.direction = Vector3.UP
		ps.spread = 70.0
		ps.initial_velocity_min = 1.0
		ps.initial_velocity_max = 3.4
		ps.gravity = Vector3(0, -8.0, 0)
		ps.scale_amount_min = 1.2
		ps.scale_amount_max = 4.0
		get_parent().add_child(ps)
		ps.global_position = global_position + Vector3.UP * 0.1
		ps.emitting = true
		get_tree().create_timer(1.6).timeout.connect(ps.queue_free)
		Sfx.play("hit_blade", global_position, 0.7, 0.8)
		_bit()

	func _bit() -> void:
		hepsi.erase(self)
		queue_free()
