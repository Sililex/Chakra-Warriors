extends "res://scripts/combat/suna_garasu.gd"
## Sōen (çift alev): iki kuyruklu (Matatabi) Chakra ve Bağ Modunun ÖZGÜN görünüşü ve çift kuyruk vuruşu (tasarım bizim; oyuncu + düşman ORTAK).
## Tuş, gerilme ve düşman davranışı Suna-Garasu ile ortak (üst sınıf); görünüş, vuruş ve kalan iz buranın kendisi.
## Beden is karası, sarmal yarıklardan mavi alev sızar; alev kulak ve pençe; siyah desenli iki alev kuyruk.
## Vuruş: kuyruklar iki yana gerilir, bırakınca önde makas gibi kapanır, yerde X biçiminde mavi ateş kalır (yakıtı bitene / su dökülene dek).
## Su bu modun zayıflığı: ıslanınca kuyruklar cılızlaşır, güç azalır, ateş kalmaz.

const DUR := [Vector3(0, 0, 0), Vector3(.05, -.10, -.16), Vector3(.22, -.12, -.38), Vector3(.46, .06, -.50), Vector3(.60, .38, -.50), Vector3(.55, .68, -.45), Vector3(.64, .93, -.41), Vector3(.82, 1.03, -.39)]
const AKI := [Vector3(0, 0, 0), Vector3(.04, .04, -.20), Vector3(.16, .12, -.46), Vector3(.22, .12, -.76), Vector3(.13, .22, -1.02), Vector3(.16, .40, -1.26), Vector3(.27, .48, -1.46), Vector3(.38, .44, -1.64)]
const YAY := [Vector3(0, 0, 0), Vector3(.12, .00, -.17), Vector3(.40, .06, -.36), Vector3(.78, .16, -.44), Vector3(1.12, .26, -.34), Vector3(1.40, .34, -.10), Vector3(1.60, .42, .20), Vector3(1.66, .52, .50)]
const SAVUR := [Vector3(0, 0, 0), Vector3(.15, .00, -.16), Vector3(.48, .04, -.22), Vector3(.86, .10, .00), Vector3(1.05, .14, .38), Vector3(1.02, .14, .82), Vector3(.80, .10, 1.20), Vector3(.46, .06, 1.46)]
const MAKAS := [Vector3(0, 0, 0), Vector3(.15, .00, -.15), Vector3(.46, .02, -.18), Vector3(.74, .04, .10), Vector3(.72, .02, .52), Vector3(.42, -.04, .96), Vector3(-.06, -.16, 1.32), Vector3(-.56, -.34, 1.60)]

static var _govde: ArrayMesh
static var _diller: ArrayMesh
static var _yaprak := {}
var km: Array = []            # iki kuyruğun gövde boyası
var dm: Array = []            # iki kuyruğun alev dili boyası
var dh: Array = []            # iki kuyruğun ışıması
var kv: ShaderMaterial        # beden yarıkları
var al: ShaderMaterial        # kulak, pençe, bedendeki küçük alevler
var hk: ShaderMaterial        # ayak dibindeki halka
var halka: MultiMeshInstance3D
var isikcik: OmniLight3D
var ptt: Array = [DUR.duplicate(), DUR.duplicate()]
var hamm: Array = [PackedVector3Array(), PackedVector3Array()]
var _acilis := 0.0


static func kur2(model, durum: Dictionary, tier: int) -> void:
	var g = LazyFx.g("Soen").new()
	g.set_meta("garasu", true)   # ortak tuş / düşman kodu bununla bulur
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


static func _mat2(ad: String) -> ShaderMaterial:
	var s := ShaderMaterial.new()
	s.shader = load("res://shaders/soen_%s.gdshader" % ad)
	return s


# ------------------------------------------------------------------ örgüler
## Alev dili: kök başlangıçta, uç +Y; boyu 'boy', ucu 'egim' yönüne kıvrık
static func yaprak(boy: float, en: float, egim: Vector3) -> ArrayMesh:
	var key := "%.3f/%.3f/%s" % [boy, en, egim]
	if _yaprak.has(key):
		return _yaprak[key]
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	for j in 11:
		var t := j / 10.0
		var g: float = en * 1.5 * pow(sin(PI * (0.08 + 0.92 * t)), 0.9) * pow(1.0 - t, 0.75)
		for i in 7:
			var a := i / 6.0 * TAU
			s.set_uv(Vector2(i / 6.0, t))
			s.set_color(Color(0, 0, 0))
			s.set_normal(Vector3(cos(a), 0, sin(a)))
			s.add_vertex(Vector3.UP * boy * t + egim * boy * 0.45 * t * t + Vector3(cos(a) * g, 0, sin(a) * g * 0.55))
	for j in 10:
		for i in 6:
			var a := j * 7 + i
			for k in [a, a + 7, a + 1, a + 1, a + 7, a + 8]:
				s.add_index(k)
	_yaprak[key] = s.commit()
	return _yaprak[key]


static func _kuyruk_orgu() -> void:
	if _govde != null:
		return
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	for j in 97:
		for i in 25:
			s.set_uv(Vector2(i / 24.0, j / 96.0))
			s.set_normal(Vector3.UP)
			s.add_vertex(Vector3.ZERO)
	for j in 96:
		for i in 24:
			var a := j * 25 + i
			for k in [a, a + 25, a + 1, a + 1, a + 25, a + 26]:
				s.add_index(k)
	_govde = s.commit()
	var r := RandomNumberGenerator.new()
	r.seed = 5
	s = SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	for d in 52:
		var uc_ := d >= 40   # son 12 dil uçtaki tutam
		var sk: float = (0.10 + 0.80 * (d + r.randf()) / 40.0) if not uc_ else 0.93 - 0.012 * (d - 40)
		var ac: float = r.randf() * TAU if not uc_ else (d - 40) * 2.39996
		var c := Color(r.randf_range(0.13, 0.26) * (0.6 + 0.7 * sk), r.randf_range(0.016, 0.026) * (0.6 + 0.8 * sk), r.randf(), 0.42) if not uc_ \
			else Color(0.44 - 0.022 * (d - 40), 0.046 - 0.0018 * (d - 40), r.randf(), 0.05 + 0.03 * (d - 40))
		for j in 11:
			for i in 7:
				s.set_uv(Vector2(i / 6.0, j / 10.0))
				s.set_uv2(Vector2(sk, ac))
				s.set_color(c)
				s.set_normal(Vector3.UP)
				s.add_vertex(Vector3.ZERO)
		for j in 10:
			for i in 6:
				var a := d * 77 + j * 7 + i
				for k in [a, a + 7, a + 1, a + 1, a + 7, a + 8]:
					s.add_index(k)
	_diller = s.commit()


func _boyk() -> float:
	return (1.0 if kademe == 1 else 1.18) * (1.0 - 0.35 * catlak)


func _duz_iz(at: Vector3, fin: bool) -> void:
	var ps := _kivilcim(80 if fin else 24, 0.7, true)
	ps.spread = 65.0
	ps.initial_velocity_min = 1.0
	ps.initial_velocity_max = 5.0 if fin else 3.0
	ps.scale_amount_max = 2.0
	who.get_parent().add_child(ps)
	ps.global_position = at
	ps.emitting = true
	who.get_tree().create_timer(1.4).timeout.connect(ps.queue_free)


func _yap() -> void:
	NT = 2
	KOMBO = [["kamci", 1], ["kamci", 1], ["sap", 2], ["yukari", 2], ["supur", 2]]
	iz_renk = Color(0.35, 0.65, 1.0)
	var CL = LazyFx.g("CloakLook")
	var nodes: Array = st["nodes"]
	beden = _mat2("beden")
	beden.set_shader_parameter("head_cut", CL._rest(m, "Neck").origin.y + 0.05)
	sik = beden.duplicate()
	sik.set_shader_parameter("ort", 0.97)
	kv = _mat2("kivrim")
	kv.set_shader_parameter("desen", load("res://assets/fx_bl/soen/kivrim.png"))
	kv.set_shader_parameter("ac", 0.0)
	al = _mat2("alev")
	al.set_shader_parameter("boy", 0.15)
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
		_isle(c)
	_dip_olc(derili)
	_hale(derili, Color(0.30, 0.72, 1.0), Color(0.02, 0.20, 1.0), Color(0.25, 0.95, 0.40), Color(1.0, 0.80, 0.18))
	var sb: ShaderMaterial = beden.duplicate()
	sb.set_shader_parameter("sac", 1.0)
	sb.set_shader_parameter("head_cut", 99.0)
	sb.set_shader_parameter("grow", 0.003)
	CL._tint_hair(m, st, sb)
	# kulaklar: iki kat alev; pençe: el yönünde dört uzun alev
	var hc: Vector3 = m._head_center()
	for sx in [-1.0, 1.0]:
		CL._on(m, nodes, "Head", yaprak(0.23, 0.044, Vector3(-0.35 * sx, 0.1, 0.0)), Transform3D(Basis(Vector3(0, 0, 1), -0.50 * sx), hc + Vector3(0.075 * sx, 0.095, -0.01)), al)
		CL._on(m, nodes, "Head", yaprak(0.16, 0.026, Vector3(-0.3 * sx, 0.1, -0.2)), Transform3D(Basis(Vector3(0, 0, 1), -0.72 * sx), hc + Vector3(0.092 * sx, 0.085, -0.03)), al)
	for sd in ["Right", "Left"]:
		var la: Vector3 = CL._rest(m, sd + "LowerArm").origin
		var hd: Vector3 = CL._rest(m, sd + "Hand").origin
		var y := (hd - la).normalized()
		var x := y.cross(Vector3.UP).normalized()
		for i in 4:
			var yy := (y + x * (i - 1.5) * 0.12).normalized()
			var xx := (x - yy * x.dot(yy)).normalized()
			CL._on(m, nodes, sd + "Hand", yaprak(0.21 - 0.016 * absf(i - 1.4), 0.012, Vector3(0, 0, 0.5)), Transform3D(Basis(xx, yy, xx.cross(yy)), hd + y * 0.11 + x * (i - 1.5) * 0.024), al)
	# iki kuyruk
	_kuyruk_orgu()
	for i in 2:
		km.append(_mat2("kuyruk"))
		km[i].set_shader_parameter("desen", load("res://assets/fx_bl/soen/kuyruk.png"))
		dm.append(_mat2("dil"))
		for q in [[_govde, km[i]], [_diller, dm[i]]]:
			var mi := MeshInstance3D.new()
			mi.mesh = q[0]
			mi.material_override = q[1]
			mi.custom_aabb = AABB(Vector3(-3, -3, -3), Vector3(6, 6, 6))
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(mi)
		dh.append(_hale_kuyruk(_govde, Color(0.30, 0.72, 1.0), Color(0.02, 0.18, 1.0), 0.070, 0.075))
	# durunca ayak çevresinde yanan halka
	hk = _mat2("alev")
	hk.set_shader_parameter("boy", 0.16)
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = yaprak(0.16, 0.021, Vector3(0.2, 0, 0))
	mm.instance_count = 44
	for i in 44:
		var a := i * 2.39996
		mm.set_instance_transform(i, Transform3D(Basis(Vector3.UP, a).scaled(Vector3.ONE * randf_range(0.5, 1.15)), Vector3(cos(a), 0, sin(a)) * randf_range(0.46, 0.55)))
	halka = MultiMeshInstance3D.new()
	halka.multimesh = mm
	halka.material_override = hk
	halka.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	halka.top_level = true
	halka.visible = false
	add_child(halka)
	isikcik = OmniLight3D.new()
	isikcik.light_color = Color(0.22, 0.50, 1.0)
	isikcik.omni_range = 4.0
	isikcik.light_energy = 0.9
	isikcik.position = Vector3(0, 1.0, 0.7)
	add_child(isikcik)
	tane = _kivilcim(46, 1.0, false)
	tane.emission_shape = CPUParticles3D.EMISSION_SHAPE_POINTS
	add_child(tane)


static func _kivilcim(n: int, omur: float, tek: bool) -> CPUParticles3D:
	var ps := CPUParticles3D.new()
	ps.mesh = TetraMesh()
	var sm := StandardMaterial3D.new()
	sm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	sm.albedo_color = Color(0.35, 1.1, 2.6)
	ps.material_override = sm
	ps.amount = n
	ps.lifetime = omur
	ps.one_shot = tek
	ps.explosiveness = 0.95 if tek else 0.0
	ps.local_coords = false
	ps.direction = Vector3.UP
	ps.spread = 40.0
	ps.gravity = Vector3(0, 1.4 if not tek else -3.0, 0)
	ps.initial_velocity_min = 0.1
	ps.initial_velocity_max = 0.6
	ps.scale_amount_min = 0.4
	ps.scale_amount_max = 1.2
	var c := Curve.new()
	c.add_point(Vector2(0, 1))
	c.add_point(Vector2(1, 0))
	ps.scale_amount_curve = c
	ps.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return ps


# ------------------------------------------------------------------ bedendeki yarıklar + küçük alevler (iş parçacığında kurulur)
static var _isli := {}   # örgü -> [weakref, yarık örgüsü, alev örgüsü]

func _isle(src: MeshInstance3D) -> void:
	var key: int = src.mesh.get_instance_id()
	if _isli.has(key) and _isli[key][0].get_ref() != null:
		_tak(src, _isli[key][1], _isli[key][2])
		return
	var yuz: Array = []
	for si in src.mesh.get_surface_count():
		var ar: Array = src.mesh.surface_get_arrays(si)
		if ar[Mesh.ARRAY_BONES] != null and ar[Mesh.ARRAY_NORMAL] != null and ar[Mesh.ARRAY_INDEX] != null:
			yuz.append([ar[Mesh.ARRAY_VERTEX], ar[Mesh.ARRAY_NORMAL], ar[Mesh.ARRAY_BONES], ar[Mesh.ARRAY_WEIGHTS], ar[Mesh.ARRAY_INDEX]])
	if yuz.is_empty():
		return
	var kol := {}   # kemik bağı -> yarık boyu
	for b in src.skin.get_bind_count():
		var bn := String(src.skin.get_bind_name(b))
		if bn == "" and src.skin.get_bind_bone(b) >= 0:
			bn = m.skel.get_bone_name(src.skin.get_bind_bone(b))
		kol[b] = 0.050 if bn.contains("Arm") or bn.contains("Shoulder") else 0.058 if bn.contains("Leg") or bn.contains("Foot") else 0.0 if bn.contains("Hand") or bn.contains("Head") or bn.contains("Neck") or bn.contains("Thumb") or bn.contains("Index") or bn.contains("Middle") or bn.contains("Ring") or bn.contains("Little") else 0.085
	var kaynak: WeakRef = weakref(src)
	var ben: WeakRef = weakref(self)
	var orgu: WeakRef = weakref(src.mesh)
	WorkerThreadPool.add_task(func():
		var son := _isle_is(yuz, kol)
		(func():
			var a = _orgu(son[0])
			var b = _orgu(son[1])
			if orgu.get_ref() != null:
				_isli[key] = [orgu, a, b]
			var s = kaynak.get_ref()
			var g = ben.get_ref()
			if s != null and g != null and not g.is_queued_for_deletion():
				g._tak(s, a, b)).call_deferred())


static func _orgu(d: Array) -> ArrayMesh:
	if (d[0] as PackedVector3Array).is_empty():
		return null
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = d[0]
	a[Mesh.ARRAY_NORMAL] = d[1]
	a[Mesh.ARRAY_TEX_UV] = d[2]
	a[Mesh.ARRAY_COLOR] = d[3]
	a[Mesh.ARRAY_BONES] = d[4]
	a[Mesh.ARRAY_WEIGHTS] = d[5]
	var am := ArrayMesh.new()
	am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, Mesh.ARRAY_FLAG_USE_8_BONE_WEIGHTS if (d[4] as PackedInt32Array).size() == (d[0] as PackedVector3Array).size() * 8 else 0)
	return am


func _tak(src: MeshInstance3D, a, b) -> void:
	for q in [[a, kv], [b, al]]:
		if q[0] == null:
			continue
		var mi := MeshInstance3D.new()
		mi.mesh = q[0]
		m.skel.add_child(mi)
		mi.skin = src.skin
		mi.skeleton = mi.get_path_to(m.skel)
		mi.material_override = q[1]
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		(st["nodes"] as Array).append(mi)


## Yarık: seçilen noktanın çevresindeki gerçek üçgenler kopyalanır, sarmal deseni o noktaya göre düz izdüşümle taşır (kumaşla birlikte bükülür)
static func _isle_is(yuz: Array, kol: Dictionary, dik := false) -> Array:   # dik: desen yukarı büyür (mercan damarı)
	var r := RandomNumberGenerator.new()
	r.seed = 9
	var K := [PackedVector3Array(), PackedVector3Array(), PackedVector2Array(), PackedColorArray(), PackedInt32Array(), PackedFloat32Array()]
	var A := [PackedVector3Array(), PackedVector3Array(), PackedVector2Array(), PackedColorArray(), PackedInt32Array(), PackedFloat32Array()]
	var yer: Array = []   # [nokta, normal, boy, e, f, çeşit, sıra]
	var ayer: Array = []
	const HC := 0.10
	var pr0: int = (yuz[0][2] as PackedInt32Array).size() / (yuz[0][0] as PackedVector3Array).size()
	for y in yuz:
		var vv: PackedVector3Array = y[0]
		var nn: PackedVector3Array = y[1]
		var bb: PackedInt32Array = y[2]
		var ww: PackedFloat32Array = y[3]
		var ix: PackedInt32Array = y[4]
		var pr: int = bb.size() / vv.size()
		if pr != pr0:
			continue
		var bas := yer.size()
		for _d in 3500:
			var i := r.randi() % vv.size()
			var en := 0
			for k in pr:
				if ww[i * pr + k] > ww[i * pr + en]:
					en = k
			var b: float = kol.get(bb[i * pr + en], 0.0)
			if b <= 0.0:
				continue
			b *= r.randf_range(0.85, 1.2)
			var p := vv[i]
			var n := nn[i].normalized()
			var bos := true
			for q in yer:
				if (q[0] as Vector3).distance_to(p) < (b + float(q[2])) * 0.92:
					bos = false
					break
			if bos and yer.size() < 130:
				var e := n.cross(Vector3.UP)
				e = (e if e.length() > 0.2 else n.cross(Vector3.RIGHT)).normalized().rotated(n, r.randf() * TAU if not dik else r.randf_range(-0.5, 0.5))
				yer.append([p, n, b, e, n.cross(e), r.randi() % 4, r.randf()])
			# küçük alev: arkaya ve yukarı bakan yerlerde
			if ayer.size() < 46 and (n.z < -0.25 or n.y > 0.55) and r.randf() < 0.3:
				var uz := true
				for q in ayer:
					if (q as Vector3).distance_to(p) < 0.085:
						uz = false
						break
				if uz:
					ayer.append(p)
					_dil_ekle(A, p - n * 0.006, (n * 0.45 + Vector3.UP).normalized(), r.randf_range(0.09, 0.18), r.randf_range(0.011, 0.018), r.randf(), bb.slice(i * pr, i * pr + pr), ww.slice(i * pr, i * pr + pr))
		var kova := {}
		for c in range(bas, yer.size()):
			var o := Vector3i((yer[c][0] / HC).floor())
			for x in range(-1, 2):
				for yy in range(-1, 2):
					for z in range(-1, 2):
						kova.get_or_add(o + Vector3i(x, yy, z), []).append(c)
		for t in range(0, ix.size() - 2, 3):
			var p0 := vv[ix[t]]
			var ad = kova.get(Vector3i((p0 / HC).floor()))
			if ad == null:
				continue
			for c in ad:
				var q: Array = yer[c]
				var d: Vector3 = p0 - (q[0] as Vector3)
				if d.length_squared() > float(q[2]) * float(q[2]) * 1.9 or nn[ix[t]].dot(q[1]) < 0.35 or absf(d.dot(q[1])) > 0.03:
					continue
				var uv: Array = []
				var mn := Vector2(9, 9)
				var mx := Vector2(-9, -9)
				for k in 3:
					var dd: Vector3 = vv[ix[t + k]] - (q[0] as Vector3)
					var u := Vector2(dd.dot(q[3]), dd.dot(q[4])) / float(q[2])
					uv.append(u)
					mn = mn.min(u)
					mx = mx.max(u)
				if mn.x > 1.0 or mn.y > 1.0 or mx.x < -1.0 or mx.y < -1.0:
					continue
				var kk := Vector2(int(q[5]) % 2, int(q[5]) / 2)
				for k in 3:
					var i := ix[t + k]
					K[0].append(vv[i])
					K[1].append(nn[i])
					K[2].append((kk + ((uv[k] as Vector2).clamp(-Vector2.ONE, Vector2.ONE) * 0.5 + Vector2(0.5, 0.5))) * 0.5)
					K[3].append(Color(q[6], 0, 0))
					for x in pr:
						K[4].append(bb[i * pr + x])
						K[5].append(ww[i * pr + x])
	return [K, A]


static func _dil_ekle(A: Array, p: Vector3, y: Vector3, boy: float, en: float, faz: float, b: PackedInt32Array, w: PackedFloat32Array) -> void:
	var e := y.cross(Vector3.FORWARD if absf(y.z) < 0.8 else Vector3.RIGHT).normalized()
	var f := e.cross(y)
	var nok := func(j: int, i: int) -> Vector3:
		var t := j / 7.0
		var g: float = en * 1.5 * pow(sin(PI * (0.08 + 0.92 * t)), 0.9) * pow(1.0 - t, 0.75)
		var a := i / 5.0 * TAU
		return p + y * boy * t + Vector3.UP * boy * 0.15 * t * t + e * (cos(a) * g + sin(5.0 * t + faz * TAU) * boy * 0.14 * t) + f * sin(a) * g * 0.55
	for j in 7:
		for i in 5:
			for q in [[j, i], [j + 1, i], [j, i + 1], [j, i + 1], [j + 1, i], [j + 1, i + 1]]:
				A[0].append(nok.call(q[0], q[1]))
				A[1].append(f)
				A[2].append(Vector2(q[1] / 5.0, q[0] / 7.0))
				A[3].append(Color(faz, 0, 0))
				A[4].append_array(b)
				A[5].append_array(w)


# ------------------------------------------------------------------ vuruş
func ger() -> bool:
	if evre != 0 or who == null or who.is_dead() or float(who.get("chakra")) < CHAKRA:
		return false
	evre = 1
	et = 0.0
	guc = 0.0
	m.overlay.play_keys({"len": GER_MAX + 0.4, "hit": 9.0, "keys": [
		C.t(0.0, 0.35, 0, 4, C.R_GUARD, C.L_GUARD, F.FIGHT), C.t(0.30, 0.60, 0, 16, C.R_SPREAD, C.L_SPREAD, F.LOW),
		C.t(GER_MAX, 0.85, 0, 24, C.R_BACK, C.L_BACK, F.LOW), C.t(GER_MAX + 0.4, 0.85, 0, 24, C.R_BACK, C.L_BACK, F.LOW)]}, 1.0)
	Sfx.play("fire", who.global_position, 1.25, 0.6)
	return true


func vur(dmg: float) -> void:
	if evre != 1:
		return
	guc = clampf(et / GER_MAX, 0.0, 1.0)
	who.set("chakra", maxf(0.0, float(who.get("chakra")) - CHAKRA * (1.0 + guc)))
	hasar = dmg * (1.0 + 1.3 * guc) * (0.55 if catlak > 0.5 else 1.0)
	evre = 2
	et = 0.0
	m.overlay.play_keys({"len": 0.95, "hit": 0.24, "keys": [
		C.t(0.0, 0.80, 0, 22, C.R_BACK, C.L_BACK, F.LOW), C.t(0.12, 0.5, 0, 6, C.R_SPREAD, C.L_SPREAD, F.STEPIN),
		C.t(0.24, 0.7, 0, 26, C.R_SEAL, C.L_SEAL, F.LOW), C.t(0.55, 0.65, 0, 22, C.R_SEAL, C.L_SEAL, F.LOW),
		C.t(0.95, 0.35, 0, 4, C.R_GUARD, C.L_GUARD, F.FIGHT)]}, 1.0)
	Sfx.play("swing_heavy", who.global_position + Vector3.UP, 1.05)


func _carp() -> void:
	var r := 1.35 + 0.7 * guc
	var on: Vector3 = -m.global_basis.z.normalized()   # model önü -Z
	var sag: Vector3 = on.cross(Vector3.UP).normalized()
	var at: Vector3 = who.global_position + on * 1.45
	var kim := who
	var h := hasar * 0.55
	for i in 2:   # her kuyruk ayrı vurur: biri kaçılırsa öbürü yakalar
		var yan: Vector3 = sag * (0.45 if i == 0 else -0.45)
		var isle := func():
			if is_instance_valid(kim) and not kim.is_dead():
				Combat.hit_sphere(kim, at + yan + Vector3.UP * 0.9, r, {"dmg": h, "knock": 3.0 + 9.0 * guc * i, "launch": (2.0 + 3.0 * guc) * i, "kind": "heavy", "melee": true, "element": "katon", "burn": 2.0, "hitstop": 0.06})
				Sfx.play("hit_heavy", at + yan, 1.0 + 0.15 * i, 0.7)
		if i == 0:
			isle.call()
		else:
			get_tree().create_timer(0.08).timeout.connect(isle)
	Sfx.play("fire", at, 0.8)
	var ps := _kivilcim(int(70 + 90 * guc), 0.8, true)
	ps.spread = 70.0
	ps.initial_velocity_min = 1.5
	ps.initial_velocity_max = 5.0 + 3.0 * guc
	ps.scale_amount_max = 2.4
	who.get_parent().add_child(ps)
	ps.global_position = at + Vector3.UP * 0.8
	ps.emitting = true
	get_tree().create_timer(1.6).timeout.connect(ps.queue_free)
	if who == Game.player and Game.world:
		Game.world.env.add_shake(0.3 + 0.3 * guc)
	if catlak < 0.5:
		MaviAtes.koy(who, at, atan2(on.x, on.z), 1.2 + 0.9 * guc, hasar * 0.14)


# ------------------------------------------------------------------ her kare
func _yerlestir() -> PackedVector3Array:
	var P := PackedVector3Array()
	if m == null or not is_instance_valid(m) or m.skel == null or hamm[1].size() < 8:
		return P
	var CL = LazyFx.g("CloakLook")
	var hp: Transform3D = m.skel.get_bone_global_pose(m.skel.find_bone("Hips"))
	var ms: Transform3D = m.global_transform.affine_inverse() * m.skel.global_transform
	var don: Basis = hp.basis.orthonormalized() * CL._rest(m, "Hips").basis.orthonormalized().inverse()
	var hip: Vector3 = ms * (hp.origin + don * dip)
	var mb: Basis = ms.basis.orthonormalized()
	var dn: Basis = mb * don * mb.inverse()
	for k in 2:
		P = PackedVector3Array()
		for i in 8:
			var q: Vector3 = hamm[k][i]
			P.append(hip + (dn * q).lerp(q, smoothstep(0.1, 0.6 if evre in [1, 2, 3] else 1.0, i / 7.0)))
		km[k].set_shader_parameter("pts", P)
		dm[k].set_shader_parameter("pts", P)
		dh[k].set_shader_parameter("pts", P)
	kalca = hip
	uc = P[7]
	return P


func _process(dt: float) -> void:
	if who == null or not is_instance_valid(who) or m == null or Game.paused:
		return
	t += dt
	et += dt
	_acilis = minf(1.0, _acilis + dt * 0.9)
	kv.set_shader_parameter("ac", _acilis)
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
			hedef = YAY
			oran = 7.0
		2:
			hedef = SAVUR if et < 0.12 else MAKAS
			oran = 26.0 if et < 0.12 else 38.0
			if et >= 0.24:
				evre = 3
				et = 0.0
				carpacak = true
		3:
			hedef = MAKAS
			oran = 30.0
			if et > 0.32:
				evre = 4
				et = 0.0
		4:
			oran = 6.0
			if et > 0.6:
				evre = 0
	if evre == 1:
		guc = clampf(et / GER_MAX, 0.0, 1.0)
	hedef4 = []
	_duz_kare(dt)
	var kk := _boyk()
	for k in 2:
		var yon := 1.0 if k == 0 else -1.0
		var P := PackedVector3Array()
		var H: PackedVector3Array = hedef4[k] if not hedef4.is_empty() else PackedVector3Array()   # düz vuruş: kuyruk komboya katılır
		for i in 8:
			var s := i / 7.0
			var w := t + k * 1.7   # iki kuyruk birbirinden bağımsız salınır
			var h: Vector3
			if hedef.is_empty():
				h = (DUR[i] as Vector3).lerp(AKI[i], kos) + Vector3(0, 0.12 * k * s, 0)
				h += Vector3(sin(w * 1.9 - 3.2 * s) * 0.10, sin(w * 2.3 + 0.9 - 3.6 * s) * 0.06, sin(w * 1.5 - 3.0 * s) * 0.05) * s * (1.0 + kos * 0.6)
			else:
				h = hedef[i] + Vector3(0, 0.16 * k * s, 0)   # biri üstten, biri alttan geçer
				if evre == 1:
					h += Vector3(0.12, 0.06, -0.12) * guc * s + Vector3(sin(t * 36.0 + i + k), cos(t * 31.0 + i * 2.0), 0) * 0.006 * guc * s
			if not H.is_empty():
				h = Vector3(H[i].x * yon, H[i].y, H[i].z)   # tablo sağ kuyruk içindir, sol aynalanır
			ptt[k][i] = (ptt[k][i] as Vector3).lerp(h, 1.0 - exp(-dt * (oran if H.is_empty() else oran4) * (1.25 - 0.5 * s if evre != 3 else 1.0)))
			var q: Vector3 = ptt[k][i] * (kk if i > 0 else 1.0)
			P.append(Vector3(-q.x * yon, q.y, -q.z) + (Vector3(-0.025 * yon, 0, 0)))   # tablolar +Z = ön; model düğümünde ön -Z
		hamm[k] = P
	ham4 = hamm
	if not m.skel.skeleton_updated.is_connected(_yerlestir):
		m.skel.skeleton_updated.connect(_yerlestir)
	var P1 := _yerlestir()
	if carpacak:
		_carp()
	var isi := (1.0 + 0.7 * guc * float(evre in [1, 2, 3])) * (1.0 - 0.75 * catlak)
	for x in [beden, kv, al, hk, km[0], km[1], dm[0], dm[1]]:
		x.set_shader_parameter("isi", isi)
	for x in hale:
		x.set_shader_parameter("isi", isi)
	for x in [km[0], km[1], dm[0], dm[1], dh[0], dh[1]]:
		x.set_shader_parameter("kalin", (1.0 if kademe == 1 else 1.22) * (1.0 - 0.5 * catlak))
	isikcik.light_energy = isi * (1.7 + 0.12 * sin(t * 11.0) + 0.08 * sin(t * 17.3))
	tane.emission_points = P1
	tane.global_transform = m.global_transform
	var yerde: bool = bool(who.get("grounded")) if who.get("grounded") != null else true
	_dolu = clampf(_dolu + dt * (0.8 if yerde and hh < 0.4 else -3.0), 0.0, 1.0)
	halka.visible = _dolu > 0.02
	halka.global_transform = Transform3D(Basis.IDENTITY.scaled(Vector3(1, maxf(0.02, _dolu), 1)), who.global_position)


## Su alevi kısar: kuyruklar incelir, ışık söner, güç azalır; kuruyunca yeniden harlar
func _islak(dt: float) -> void:
	var su: bool = who.has_method("has_status") and who.has_status("wet")
	var once := catlak
	catlak = clampf(catlak + dt * (3.0 if su else -0.35), 0.0, 1.0)
	if once < 0.5 and catlak >= 0.5:
		_guc_yaz(0.6)
		Combat.popup_text(who.global_position + Vector3.UP * 2.2, "Alev cılızladı!", Color(0.7, 0.9, 1.0))
		Sfx.play("water", who.global_position, 1.5, 0.7)
	elif once >= 0.5 and catlak < 0.5:
		_guc_yaz(1.0)


# ------------------------------------------------------------------ yerde kalan mavi ateş
## X biçiminde iki yay. Sayaçla değil yakıtıyla biter: yandıkça kısalır, yağmur çabuk bitirir, su söndürür, rüzgâr harlar. Taraf seçmez.
class MaviAtes extends Node3D:
	static var hepsi: Array = []
	var sahip: Node3D
	var r := 1.5
	var dmg := 3.0
	var ilk := 30.0
	var yakit := 30.0
	var t := 0.0
	var harla := 0.0
	var mat: ShaderMaterial
	var mm: MultiMeshInstance3D
	var isik: OmniLight3D
	var yerler: PackedVector3Array = []
	var _vurdu := {}

	static func koy(kim: Node3D, at: Vector3, yon: float, yari: float, h: float) -> void:
		var y := Game.ground_height(at.x, at.z)
		if absf(at.y - y) > 2.0 or Game.water_level(at.x, at.z) > y + 0.02:
			return   # havada ya da suyun üstünde yanacak yer yok
		var d := MaviAtes.new()
		d.sahip = kim
		d.r = yari
		d.dmg = h
		d.ilk = 18.0 + 14.0 * yari
		d.yakit = d.ilk
		kim.get_parent().add_child(d)
		d.global_position = Vector3(at.x, y, at.z)
		d._yap(yon)
		hepsi.append(d)
		while hepsi.size() > 14:
			hepsi[0]._bit()

	## Dünyaya inen darbeler (WorldDamage.impact): su söndürür, rüzgâr harlar
	static func darbe(pos: Vector3, yari: float, info: Dictionary) -> void:
		if hepsi.is_empty():
			return
		var el := String(info.get("element", ""))
		if not el in ["suiton", "fuuton", "doton", "hyoton"]:
			return
		for d in hepsi.duplicate():
			if is_instance_valid(d) and d.global_position.distance_to(pos) < d.r + yari:
				if el == "fuuton":
					d.harla = 4.0
				else:
					d._son()

	func _yap(yon: float) -> void:
		var S = LazyFx.g("Soen")
		mat = S._mat2("alev")
		mat.set_shader_parameter("boy", 0.42)
		var o := global_position
		var b := Basis(Vector3.UP, yon)
		var xf: Array = []
		for k in 2:
			for i in 21:
				var u := i / 10.0 - 1.0
				var p: Vector3 = b * Vector3(u * r * (1.0 if k == 0 else -1.0), 0, u * r * 0.62 + (1.0 - u * u) * r * 0.16)
				p.y = clampf(Game.ground_height(o.x + p.x, o.z + p.z) - o.y, -1.0, 1.0)
				yerler.append(p)
				for _j in 2:
					var q := p + Vector3(randf_range(-0.09, 0.09), -0.02, randf_range(-0.09, 0.09))
					xf.append(Transform3D(Basis(Vector3.UP, randf() * TAU).scaled(Vector3.ONE * randf_range(0.45, 1.1) * (1.15 - 0.6 * absf(u))), q))
		var mu := MultiMesh.new()
		mu.transform_format = MultiMesh.TRANSFORM_3D
		mu.mesh = S.yaprak(0.42, 0.052, Vector3(0.18, 0, 0))
		mu.instance_count = xf.size()
		for i in xf.size():
			mu.set_instance_transform(i, xf[i])
		mm = MultiMeshInstance3D.new()
		mm.multimesh = mu
		mm.material_override = mat
		mm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(mm)
		isik = OmniLight3D.new()
		isik.light_color = Color(0.20, 0.46, 1.0)
		isik.omni_range = 2.5 + r * 1.6
		isik.position.y = 0.5
		add_child(isik)

	func _physics_process(dt: float) -> void:
		t += dt
		harla = maxf(0.0, harla - dt)
		var yagmur: bool = Game.world != null and Game.world.env != null and Game.world.env.rain != null and Game.world.env.rain.emitting
		yakit -= dt * (2.5 if harla > 0.0 else 1.0) * (6.0 if yagmur else 1.0)
		if yakit <= 0.0 or (Game.player and global_position.distance_to(Game.player.global_position) > 220.0):
			_bit()
			return
		var k := smoothstep(0.0, 0.45, yakit / ilk) * minf(1.0, t * 6.0)
		mm.scale = Vector3(1, maxf(0.05, k * (1.6 if harla > 0.0 else 1.0)), 1)
		mat.set_shader_parameter("isi", 0.5 + 0.5 * k + 1.2 * exp(-t * 3.0))
		isik.light_energy = k * (1.3 + 0.2 * sin(t * 12.0) + 0.15 * sin(t * 19.0)) + 3.0 * exp(-t * 4.0)
		if t < 0.6 or Engine.get_physics_frames() % 6 != 0:
			return
		var now := Time.get_ticks_msec()
		for f in get_tree().get_nodes_in_group("fighters"):   # sahibi de basarsa yanar
			if not is_instance_valid(f) or f.is_dead() or now < int(_vurdu.get(f.get_instance_id(), 0)):
				continue
			var v: Vector3 = f.global_position - global_position
			if absf(v.y) > 0.8 or Vector2(v.x, v.z).length() > r * 1.3 + 0.5:
				continue
			for p in yerler:
				if Vector2(v.x - p.x, v.z - p.z).length() < 0.42:
					_vurdu[f.get_instance_id()] = now + 800
					f.take_hit({"dmg": dmg, "kind": "light", "knock": 0.0, "element": "katon", "attacker": sahip if is_instance_valid(sahip) and sahip != f else null, "no_link": true, "saplanir": true})
					if f.has_method("apply_status"):
						f.apply_status("burn", 1.5)
					break

	func _son() -> void:
		Sfx.play("water", global_position, 1.6, 0.7)
		_bit()

	func _bit() -> void:
		hepsi.erase(self)
		queue_free()
