class_name IntonV2B
## Inton'un çiçek (673-680), göz (685-687, 697, 698, 700, 707), sis (688), mühür (695) ve uyku (696) teknikleri.
## Oynanış sayıları eskisiyle aynı; görünüş kartların sahnesinden IntonLib parçalarıyla kurulur.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const A = preload("res://scripts/combat/fx/inton_v2.gd")
const UP := Vector3.UP
const KAN_IZ := [Color("3A1E2E"), Color("C5304E"), Color("FFC4CC")]
const GOVDE_R := [Color("2B2533"), Color("5C3B4C"), Color("B58291")]
const TUY := [Color("8D93A6"), Color("DADFE8"), Color("FFFFFF")]


static func _r(i: float, k: float) -> float:
	return fposmod(sin(i * 12.9898 + k * 78.233) * 43758.5453, 1.0)


## Yaprak perdesi / sütun için kısa yol: fn(i, u) -> [yer, dönüş, ton, saydamlık, boy]
static func yapraklar(pj, pal: Array, n: int, dur: float, fn: Callable) -> void:
	I.suru(pj, I.yaprak_mesh(), pal, n, dur, func(i: int, u: float) -> Array:
		var r = fn.call(i, u)
		return [Transform3D(Basis.from_euler(r[1]).scaled(Vector3.ONE * maxf(0.001, r[4])), r[0]), r[2], r[3]])


static func _patla(pj, p: Vector3, n: int, hiz: float, s: float, dur := 1.3) -> void:
	I.sac(pj, I.yaprak_mesh(), I.CICEK, p, n, hiz, dur, s, {"dus": 1.4, "r": 0.4})


## Kökleri ve tacıyla kiraz ağacı (kendi modelimiz), yanılsama tonlarında; yerden büyür
static func _kiraz(pj, p: Vector3, yaw: float, boyu: float, sn: float) -> Node3D:
	var r = A._agac_kur(pj, "res://assets/world_bl/common/tree_sakura.glb", p, yaw, boyu / 6.6, [Color("231D2B"), Color("4A2E3E"), Color("6B4456")], I.CICEK)
	var L = r.find_children("*", "MeshInstance3D", true, false)
	for x in L:
		x.set_instance_shader_parameter("fade", 1.0)
	var s0 = r.scale
	r.scale = Vector3(s0.x * 0.5, 0.02, s0.z * 0.5)
	r.create_tween().tween_property(r, "scale", s0, sn).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	return r


static func _agac_dagil(pj, r: Node3D, bekle: float, bh: float) -> void:
	var w = weakref(r)
	pj.after(bekle, func():
		var x = w.get_ref()
		if x == null:
			return
		var p: Vector3 = x.global_position
		_patla(pj, p + UP * bh * 0.72, 70, 4.0, 0.24, 1.7)
		_patla(pj, p + UP * bh * 0.30, 24, 3.0, 0.18, 1.3)
		for m in x.find_children("*", "MeshInstance3D", true, false):
			I.git(m, "fade", 1.0, 0.0, 0.35)
		I.sil(x, 0.37))


# ================================================================== 673 Magen: Jubaku Satsu
## Önce gövde kurbanın sırtına dayanır; sonra dallar koltuk altlarından öne doğru sarılır
static func magen_jubaku_satsu(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 20.0)
	if tt == null:
		return
	var at: Vector3 = pj.gp(tt.global_position)
	var s = A.bs(tt)
	var f = A.on(tt)
	var sg = f.cross(UP)
	var bh = 6.4 * s
	var ag = _kiraz(pj, at - f * 0.52 * s, 0.4, bh, 0.28)
	_agac_dagil(pj, ag, 4.0, bh)
	pj.st(tt, "bind", 4.0)
	for q in [1.0, -1.0]:
		var P = [Vector3(0, 0.70, 0) * s - f * 0.55 * s + sg * q * 0.10 * s, UP * 0.98 * s - f * 0.34 * s + sg * q * 0.30 * s, UP * 1.16 * s + sg * q * 0.33 * s,
			UP * (1.20 if q > 0 else 1.12) * s + f * 0.24 * s + sg * q * 0.20 * s, UP * (1.02 if q > 0 else 1.24) * s + f * 0.30 * s - sg * q * 0.08 * s,
			UP * (0.80 if q > 0 else 1.02) * s + f * 0.16 * s - sg * q * 0.29 * s, UP * (0.72 if q > 0 else 0.90) * s - f * 0.16 * s - sg * q * 0.30 * s]
		var Q = []
		for v in P:
			Q.append(at + v)
		var n = I.kol(pj, Q, [0.12 * s, 0.095 * s, 0.080 * s, 0.070 * s, 0.060 * s, 0.045 * s, 0.012 * s], GOVDE_R, 0.45, 0.24 + (0.0 if q > 0 else 0.14))
		I.cek(n, 3.35, 0.35)
		pj.after(0.62 + (0.0 if q > 0 else 0.14), func():   # dal ucunda tomurcuk açar
			for w in [3, 5]:
				I.sac(pj, I.yaprak_mesh(), I.CICEK, Q[w], 5, 1.2, 0.9, 0.12 * s, {"dus": 0.8}))
	yapraklar(pj, I.CICEK, 22, 4.0, func(i, u):
		var k = fposmod(u * 4.0 * 0.45 + _r(i, 3.0), 1.0)
		var a = TAU * _r(i, 1.0)
		return [at + Vector3(cos(a) * 2.0 * _r(i, 2.0), bh * 0.72 - k * bh * 0.70 , sin(a) * 2.0 * _r(i, 2.0)) + Vector3(sin(k * 8.0 + i), 0, cos(k * 7.0 + i)) * 0.3, Vector3(k * 7.0 + i, k * 4.0, sin(k * 9.0)), _r(i, 5.0), minf(1.0, k * 7.0) * (1.0 - smoothstep(0.85, 1.0, k)) * (1.0 - smoothstep(0.94, 1.0, u)), 0.17 * s])
	pj.after(1.6, func():
		if not pj.live(tt) or not is_instance_valid(c):
			return
		c.global_position = pj.gp(tt.global_position + tt.face_dir() * 1.2) if tt.has_method("face_dir") else c.global_position
		pj.anim(c, "cross", 1.6)
		var p = tt.global_position + UP * 1.2 * s
		pj.hit(c, tt.global_position + UP * 1.2, 1.3, pj.inf(c, "magen_jubaku_satsu", 2.2, {"knock": 4.0, "kind": "heavy", "hitstop": 0.12}))
		var kd = I.kam(pj, p)
		var yn = kd.cross(UP).normalized()
		A.yay(pj, 0.24, 0.13, KAN_IZ, func(): return p - yn * 0.9, yn, UP, func(u): return [1.0, lerpf(-0.9, 0.5, maxf(0.0, u * 1.6 - 0.6)), lerpf(-0.9, 0.7, minf(1.0, u * 2.4)), 1.0 - u * u])
		I.nokta(pj, p, 0.9 * s, KAN_IZ, 0.02, 0.03, 0.18, {"yildiz": 1.0})
		_patla(pj, p, 22, 6.0, 0.16, 0.9)
		_patla(pj, c.global_position + UP, 10, 3.0, 0.15, 0.8))
	Sfx.play("genjutsu", tt.global_position, 0.9)


# ================================================================== 674 Magen: Hanagasumi
## Kalın, çukur taç yaprağı: tabanı menteşede (0,0,0), ucu +Y; içi -Z'ye bakar
static func _tac_mesh() -> ArrayMesh:
	return I.cached("tac", func():
		var st = SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var NX = 10
		var NY = 14
		var f = func(i: int, j: int) -> Vector3:
			var x = float(i) / NX * 2.0 - 1.0
			var y = float(j) / NY
			var g = 0.52 * pow(sin(pow(y, 0.72) * PI * 0.93 + 0.14), 0.75)
			var uc = -0.10 * (1.0 - absf(x)) * smoothstep(0.85, 1.0, y)   # uçta küçük çentik
			var z = -0.34 * sin(y * PI * 0.95) + 0.42 * y * y   # aşağıda dışa bombeli, ucu içe
			return Vector3(x * g, y + uc - 0.06 * x * x * y, -z - 0.30 * g * (1.0 - x * x) + 0.02 * sin(x * 7.0) * y)
		for j in NY:
			for i in NX:
				for w in [[i, j], [i + 1, j + 1], [i + 1, j], [i, j], [i, j + 1], [i + 1, j + 1]]:
					st.set_uv(Vector2(float(w[0]) / NX, float(w[1]) / NY))
					st.add_vertex(f.call(w[0], w[1]))
		st.index()
		st.generate_normals()
		return st.commit())


## Dev tomurcuğun dış yaprakları üst üste kapanır, aralarından pembe sis kaçar; süre dolunca yaprakları savurarak patlar
static func magen_hanagasumi(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 20.0)
	pj.busy(c, 0.9)
	if tt == null:
		return
	var id = "magen_hanagasumi"
	pj._face(c, tt)
	pj._yama_seal(c)
	Sfx.play("genjutsu", c.global_position, 1.0)
	var gm = Eyes.genjutsu_land(c, tt, true)
	if gm <= 0.0:
		return
	var s = A.bs(tt)
	var at: Vector3 = pj.gp(tt.global_position)
	var hold = 1.7 * gm
	pj.st(tt, "bind", hold + 0.2)
	var bud = Node3D.new()
	I.koy(pj, bud, at - UP * 0.05)
	var men = []
	for k in 10:   # iç kat 4, dış kat 6: sırayla, biri öbürünün üstüne kapanır
		var ic = k < 4
		var a = TAU * k / 4.0 + 0.4 if ic else TAU * (k - 4) / 6.0
		var pv = Node3D.new()
		bud.add_child(pv)
		pv.rotation.y = a
		var h = Node3D.new()
		pv.add_child(h)
		h.position = Vector3(0, 0, 0.30 if ic else 0.42) * s
		var y = I.mi(_tac_mesh(), I.mat("tac", I.CICEK))
		h.add_child(y)
		var bo = (2.5 if ic else 2.85) * s
		y.scale = Vector3(bo * 0.82, bo, bo * 0.70)
		y.rotation.z = 0.16 if ic else -0.14   # hafif burulma: sarmal kapanış
		y.set_instance_shader_parameter("ton", 0.12 if ic else 0.0)
		h.rotation.x = 1.45
		h.scale = Vector3.ONE * 0.05
		men.append(h)
		var tw = h.create_tween()
		tw.tween_property(h, "scale", Vector3.ONE, 0.20).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		tw.tween_interval(0.04 + (k if ic else k - 4) * 0.035 + (0.0 if ic else 0.16))
		tw.tween_property(h, "rotation:x", -0.10 if ic else 0.0, 0.32).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	I.leke(pj, at, 1.7 * s, I.CICEK, 0.25, hold)
	for k in 9:   # yaprak aralıklarından kaçan pembe sis
		pj.after(0.30 + k * maxf(0.05, (hold - 0.5) / 9.0), func():
			var a = TAU * (k * 0.382) + 0.5
			var yn = Vector3(cos(a), 0, sin(a))
			var p = at + yn * 0.85 * s + UP * (0.5 + 1.5 * _r(k, 2.0)) * s
			var n = I.nokta(pj, p, 0.35 * s, I.CICEK, 0.08, 0.10, 0.55, {"a": 0.9, "sis": 1.0})
			var tw = n.create_tween().set_parallel()
			tw.tween_property(n, "scale", Vector3(1.0, 0.7, 1.0) * s, 0.7)
			tw.tween_property(n, "global_position", p + (yn * 0.8 + UP * 0.5) * s, 0.7).set_ease(Tween.EASE_OUT))
	Combat.popup_text(at + UP * 3.4, "Tomurcuğa hapsoldu!", I.CICEK[2])
	pj.after(maxf(0.1, hold - 0.18), func():   # patlamadan önce kısa sıkışma
		if is_instance_valid(bud):
			bud.create_tween().tween_property(bud, "scale", Vector3(0.88, 1.05, 0.88), 0.16))
	pj.after(hold, func():
		var p: Vector3 = (tt.global_position if is_instance_valid(tt) and pj.live(tt) else at) + UP * 1.2
		if is_instance_valid(bud):
			for k in men.size():
				var h = men[k]
				if not is_instance_valid(h):
					continue
				var tw = h.create_tween()
				tw.tween_property(h, "rotation:x", 1.35, 0.16).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT)
				tw.parallel().tween_property(h, "position", h.position * 4.0 + UP * 0.6, 0.45).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
				tw.tween_property(h, "scale", Vector3.ONE * 0.02, 0.28).set_ease(Tween.EASE_IN)
			bud.scale = Vector3.ONE
			I.sil(bud, 0.95)
		if not is_instance_valid(c) or not pj.live(c):
			return
		I.nokta(pj, p, 3.4 * s, I.CICEK, 0.03, 0.06, 0.35)
		_patla(pj, p, 110, 13.0 * s, 0.22 * s, 1.7)
		for k in 14:   # dışa savrulan çiçek tozu
			var a = TAU * k / 14.0
			var o = Vector3(cos(a), 0.15 + 0.45 * _r(k, 6.0), sin(a)).normalized()
			A.ciz(pj, p + o * 0.7 * s, p + o * 4.6 * s, 0.42, 0.13 * s, I.CICEK, 0.5)
		pj.shake(0.6)
		Sfx.play("boom", p, 1.1)
		pj.hit(c, p, 3.4 * s, pj.inf(c, id, 3.2, {"knock": 12.0, "launch": 5.0, "kind": "heavy", "hitstop": 0.09})))


# ================================================================== 675 Magen: Jubaku Messatsu
static func _yuz(pj, p: Vector3, f: Vector3, s: float) -> Node3D:   # kabuktaki oyuk yüz: iki göz çukuru + açık ağız
	var r = Node3D.new()
	I.koy(pj, r, p)
	r.look_at(p + f, UP)
	for w in [[Vector3(-0.17, 0.20, 0), Vector2(0.115, 0.075), -0.35], [Vector3(0.17, 0.20, 0), Vector2(0.115, 0.075), 0.35], [Vector3(0, -0.13, 0), Vector2(0.11, 0.20), 0.0]]:
		var hp = []
		var hr = []
		for i in 17:   # kabuğun şişkin kenarı
			var a = TAU * i / 16.0
			hp.append(Vector3(cos(a) * w[1].x, sin(a) * w[1].y, 0))
			hr.append(0.030 + 0.010 * sin(a * 3.0))
		var h = I.mi(I.boru(hp, hr, 7), I.mat("govde", GOVDE_R))
		var ic = I.mi(I.cached("oyuk", func():
			var m = SphereMesh.new()
			m.radius = 1.0
			m.height = 2.0
			m.radial_segments = 16
			m.rings = 8
			return m), I.mat("duz", [Color("0B0810"), Color("0B0810"), Color("0B0810")]))
		r.add_child(h)
		h.add_child(ic)
		ic.scale = Vector3(w[1].x, w[1].y, 0.015)
		h.position = w[0]
		h.rotation.z = w[2]
	r.scale = Vector3.ONE * s
	return r


## Arkadan yükselen ağaç, dallarını bileklerde kilitler; kabukta oyuk bir yüz açılır; kunailer yaprak kümelerinden doğar
static func magen_jubaku_messatsu(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 20.0)
	pj.busy(c, 1.0)
	if tt == null:
		return
	var id = "magen_jubaku_messatsu"
	pj._face(c, tt)
	pj._yama_seal(c)
	Sfx.play("genjutsu", c.global_position, 0.9)
	var gm = Eyes.genjutsu_land(c, tt, true)
	if gm <= 0.0:
		return
	var s = A.bs(tt)
	var at: Vector3 = pj.gp(tt.global_position)
	var f = A.on(tt)
	var bd: Vector3 = -f
	var sg = f.cross(UP)
	var hold = 2.6 * gm
	pj.st(tt, "bind", hold)
	# gövde: kurbanın arkasında yükselir, tepede V açılır
	var kok = at - f * 0.85 * s
	var parca = []
	parca.append(I.kol(pj, [kok - UP * 0.1, kok + UP * 0.9 * s + sg * 0.05, kok + UP * 2.2 * s - sg * 0.10 * s - f * 0.08, kok + UP * 3.4 * s + sg * 0.08 * s, kok + UP * 4.6 * s], [0.62 * s, 0.44 * s, 0.46 * s, 0.34 * s, 0.16 * s], GOVDE_R, 0.40, 0.0, {"yan": 14}))
	for k in 5:
		var a = -1.2 + k * 0.6
		var yn = (sg * sin(a) - f * cos(a) * 0.6).normalized()
		parca.append(I.kol(pj, [kok + UP * 0.30 * s, kok + yn * 0.55 * s + UP * 0.12 * s, kok + yn * 1.25 * s - UP * 0.06], [0.20 * s, 0.13 * s, 0.02], GOVDE_R, 0.25, 0.10 + k * 0.02))
	for k in 7:   # tepedeki kıvrık dallar
		var a = TAU * k / 7.0
		var yn = Vector3(cos(a), 0, sin(a))
		var b0 = kok + UP * (3.0 + 0.2 * (k % 4)) * s
		parca.append(I.kol(pj, [b0, b0 + yn * 0.8 * s + UP * 0.5 * s, b0 + yn * 1.7 * s + UP * 0.7 * s, b0 + yn * 2.2 * s + UP * 1.3 * s], [0.13 * s, 0.09 * s, 0.05 * s, 0.006], GOVDE_R, 0.30, 0.34 + k * 0.02))
	yapraklar(pj, I.CICEK, 150, hold, func(i, u):   # dal uçlarında titreyen çiçek
		var a = TAU * (i % 7) / 7.0
		var yn = Vector3(cos(a), 0, sin(a))
		var z = 0.45 + 0.65 * _r(i, 1.0)
		var p = kok + UP * (3.0 + 0.2 * ((i % 7) % 4)) * s + (yn * 2.2 * z + UP * 1.1 * z * z) * s + Vector3(_r(i, 2.0) - 0.5, _r(i, 3.0) - 0.5, _r(i, 4.0) - 0.5) * 1.15 * s
		return [p, Vector3(_r(i, 5.0) * 6.0, _r(i, 6.0) * 6.0, sin(u * hold * 3.0 + i) * 0.25), 0.1 + 0.8 * _r(i, 7.0), smoothstep(0.55, 0.75, u * hold), 0.24 * s * smoothstep(0.5, 0.8, u * hold)])
	# dallar iki bileğe kilitlenir
	for q in 2:
		var ys = 1.0 if q == 0 else -1.0
		var b = A.eklem(tt, 5 + q)
		var om = kok + UP * (1.55 if q == 0 else 1.35) * s + sg * ys * 0.30 * s
		var P = [om, om + sg * ys * 0.55 * s + f * 0.20 * s, b + sg * ys * 0.38 * s + UP * 0.20 * s - f * 0.1 * s]
		for i in 9:
			var a = i * TAU / 6.0
			P.append(b + (sg * ys * cos(a) + f * sin(a)) * 0.095 * s + UP * (0.05 - i * 0.014) * s)
		var R = [0.12 * s, 0.085 * s, 0.060 * s]
		for i in 9:
			R.append((0.040 - i * 0.0035) * s)
		parca.append(I.kol(pj, P, R, GOVDE_R, 0.40, 0.22 + q * 0.08))
		pj.after(0.60 + q * 0.08, func():
			I.nokta(pj, b, 0.35 * s, KAN_IZ, 0.02, 0.03, 0.18, {"yildiz": 1.0})
			_patla(pj, b, 5, 2.0, 0.11, 0.7))
	var yz = _yuz(pj, kok + UP * 2.45 * s + f * 0.40 * s - sg * 0.10 * s, f, 1.05 * s)   # kurbanın başının üstünde, kabukta
	yz.scale = Vector3(1.0, 0.02, 1.0) * s
	var yt = yz.create_tween()
	yt.tween_interval(0.42)
	yt.tween_property(yz, "scale", Vector3.ONE * 1.05 * s, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	Combat.popup_text(at + UP * 3.2, "Ağaca bağlandı!", KAN_IZ[1])
	for k in 9:
		pj.after(0.75 + k * 0.11, func():
			if not is_instance_valid(c) or not is_instance_valid(tt) or not pj.live(c) or not pj.live(tt):
				return
			var a = k * 2.4
			var o = Vector3(cos(a), 0.35 + 0.25 * sin(k * 1.3), sin(a)).normalized()
			if o.dot(bd) > 0.5:
				o = (o - bd * 1.4).normalized()
			var aim: Vector3 = tt.global_position + UP * (0.7 + (k % 3) * 0.35) * s
			var from: Vector3 = aim + o * 6.5
			var kb = MB.new()
			CharacterModel._kunai_mesh(kb)
			var kn = MeshInstance3D.new()
			kn.mesh = kb.build(null)
			kn.material_override = Props.toon()
			kn.scale = Vector3.ONE * 1.5
			var last = k == 8
			var pr = pj.shot(c, from, (aim - from).normalized(), 46.0, kn, pj.inf(c, id, 0.9 if last else 0.3, {"knock": 6.0 if last else 0.0, "kind": "heavy" if last else "light", "bleed": 3.0, "hitstop": 0.02}), null, false, 0.4)
			pr.radius = 0.5
			I.nokta(pj, from, 0.45, I.CICEK, 0.03, 0.04, 0.2, {"yildiz": 0.8})
			_patla(pj, from, 6, 2.2, 0.14, 0.7)
			A.ciz(pj, from, aim, 0.26, 0.05, I.CICEK)
			Sfx.play("throw_kunai", from, 1.2 + k * 0.03, 0.6))
	pj.after(hold, func():
		_patla(pj, kok + UP * 3.6 * s, 60, 4.5, 0.22 * s, 1.6)
		_patla(pj, at + UP * 1.2 * s, 18, 3.0, 0.16 * s, 1.1)
		for n in parca:
			if is_instance_valid(n):
				I.cek(n, 0.0, 0.4)
		if is_instance_valid(yz):
			var tw = yz.create_tween()
			tw.tween_property(yz, "scale", Vector3(1.0, 0.02, 1.0) * s, 0.16)
			tw.tween_callback(yz.queue_free))


# ================================================================== 676 Magen: Jutō
static func _tomruk() -> ArrayMesh:
	return I.cached("tomruk", func(): return I.boru([Vector3(0, -0.04, 0), Vector3(0, 0.02, 0), Vector3(0, 0.33, 0), Vector3(0, 0.66, 0), Vector3(0, 0.985, 0), Vector3(0, 1, 0), Vector3(0, 1.004, 0)], [0.050, 0.047, 0.044, 0.046, 0.043, 0.036, 0.001], 11))


## Dikey tomruklar sırayla yükselir, içeri yatarak üstteki göğü daraltır; etiketler tutuşur, kule üstüne çöker
static func magen_juto(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 20.0)
	pj.busy(c, 1.0)
	if tt == null:
		return
	var id = "magen_juto"
	pj._face(c, tt)
	pj._yama_seal(c)
	Sfx.play("genjutsu", c.global_position, 0.8)
	var gm = Eyes.genjutsu_land(c, tt, true)
	if gm <= 0.0:
		return
	var s = maxf(1.0, A.bs(tt))
	var at: Vector3 = pj.gp(tt.global_position)
	var hold = 2.2 * gm
	pj.st(tt, "bind", hold + 0.1)
	I.leke(pj, at, 2.2 * s, I.CICEK, 0.3, hold)
	var N = 15
	var tom = []
	var etk = []
	for k in N:
		var a = TAU * k / N
		var yn = Vector3(cos(a), 0, sin(a))
		var pv = Node3D.new()
		I.koy(pj, pv, pj.gp(at + yn * 1.75 * s))
		pv.rotation.y = -a - PI * 0.5   # -Z dışa bakar değil: yerel +Z = yn
		var h = (5.0 + 0.9 * _r(k, 1.0)) * s
		var n = I.mi(_tomruk(), I.mat("govde", GOVDE_R, {"lif": 1.0}))
		pv.add_child(n)
		n.scale = Vector3.ONE * h
		n.position.y = -h * 1.03
		tom.append([pv, n, yn, h])
		var gec = 0.02 * k
		var tw = pv.create_tween()
		tw.tween_interval(gec)
		tw.tween_property(n, "position:y", 0.0, 0.34).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		# yükseldikçe içeri yatar: üstteki gök daralır
		var eks = pv.global_basis * Vector3.RIGHT
		var b0 = pv.global_basis
		var yon = 1.0 if (Basis(eks, 0.1) * UP).dot(yn) < 0.0 else -1.0
		pv.set_meta("dur", [eks, yon, b0])
		tw.tween_method(func(v: float): pv.global_basis = Basis(eks, yon * v) * b0, 0.0, 0.245, maxf(0.2, hold - 0.55 - gec)).set_trans(Tween.TRANS_SINE)
		pj.after(gec, func(): I.sac(pj, I.kiymik_mesh(), GOVDE_R, pj.gp(at + yn * 1.75 * s) + UP * 0.1, 4, 3.5, 0.6, 0.14, {"dus": 7.0, "uzun": 1.6, "yon": UP}))
		if k % 2 == 0:   # patlayıcı etiket
			var e = I.mi(I.cached("etiket", func():
				var q = BoxMesh.new()
				q.size = Vector3(0.16, 0.36, 0.008)
				return q), I.mat("etiket", [Color("5C3B4C"), Color("B8283C"), Color("F7E6CF")]))
			n.add_child(e)
			var ey = 0.24 + 0.42 * _r(k, 3.0)
			var dis = n.global_basis.inverse() * yn
			e.position = Vector3(0, ey, 0) + dis.normalized() * 0.052
			e.scale = Vector3.ONE / h * s
			etk.append(e)
	Sfx.play("earth", at, 0.8)
	Combat.popup_text(at + UP * 6.6 * s, "Kuleye hapsoldu!", KAN_IZ[1])
	for k in mini(7, etk.size()):
		pj.after(hold - 0.65 + k * 0.08, func():
			if is_instance_valid(etk[k]):
				I.nokta(pj, etk[k].global_position, 0.65 * s, I.KABUS, 0.05, 0.12, 0.35, {"yildiz": 0.8}))
	pj.after(hold, func():
		for w in tom:   # içe çöker
			var pv = w[0]
			if not is_instance_valid(pv):
				continue
			var m = pv.get_meta("dur")
			var tw = pv.create_tween()
			tw.tween_method(func(v: float): pv.global_basis = Basis(m[0], m[1] * v) * m[2], 0.245, 1.25 + 0.25 * _r(w[3], 2.0), 0.42).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
			tw.tween_callback(func():
				I.sac(pj, I.kiymik_mesh(), GOVDE_R, pv.global_position + UP * 0.5, 6, 6.0, 0.8, 0.30, {"dus": 9.0, "uzun": 1.8, "yon": UP}))
			tw.tween_property(w[1], "position:y", -w[3] * 0.5, 0.35).set_ease(Tween.EASE_IN)
			tw.parallel().tween_method(func(v: float): w[1].set_instance_shader_parameter("fade", v), 1.0, 0.0, 0.35)
			tw.tween_callback(pv.queue_free)
		if not is_instance_valid(c) or not pj.live(c):
			return
		for k in 6:   # etiketlerin patlaması: sıcak öz, sönerken yaprağa döner
			var a = k * 1.26
			var p = at + Vector3(cos(a) * 1.3, 0.6 + k * 0.75, sin(a) * 1.3) * s
			pj.after(k * 0.03, func():
				I.nokta(pj, p, 1.9 * s, [Color("6E2A22"), Color("F08A3C"), Color("FFF3C8")], 0.03, 0.05, 0.30)
				I.sac(pj, I.kiymik_mesh(), I.KABUS, p, 8, 11.0, 0.5, 0.16 * s, {"uzun": 3.0, "dus": 3.0})
				_patla(pj, p, 10, 7.0, 0.20 * s, 1.4))
		I.leke(pj, at, 3.2 * s, [Color("17121A"), Color("2A1F2B"), Color("8E4A3C")], 0.10, 4.0, 1.0)
		pj.shake(0.9)
		Sfx.play("boom", at, 0.7)
		if is_instance_valid(tt) and pj.live(tt):
			tt.take_hit(pj.inf(c, id, 4.2, {"knock": 8.0, "launch": 3.0, "kind": "heavy", "element": "katon", "burn": 2.5, "hitstop": 0.1})))


# ================================================================== 677 Kaki Buyō
## Yapraktan klon çevrede döner; eteğinden kopan yapraklar arkasında kalan perdeye katılır
static func kaki_buyo(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 1.5)
	var id = "kaki_buyo"
	pj.anim(c, "seal", 1.2)
	var cl = pj.decoy(c, c.global_position + c.face_dir() * 2.2, 1.6)
	var ck := [cl]
	Sfx.play("wind", c.global_position, 1.4, 0.7)
	var ky = I.kopya(pj, c, I.CICEK, {"govde": 0.95, "kenar": 0.9, "alt": 0.30})
	var ck2 := [c]
	var mrk := [c.global_position]
	var AC = 0.42 / 0.04   # klonun saniyedeki açısı
	if is_instance_valid(cl) and cl.get("model"):
		cl.model.visible = false
	# perde: klonun geçtiği yerde doğan yapraklar olduğu yerde yükselir, yavaş döner
	yapraklar(pj, I.CICEK, 210, 1.75, func(i, u):
		var el = u * 1.75
		var dog = 1.45 * i / 210.0
		var yas = el - dog
		if yas <= 0.0:
			return [mrk[0], Vector3.ZERO, 0.0, 0.0, 0.01]
		var a = dog * AC + yas * 1.1
		var r = 3.0 + (_r(i, 1.0) - 0.4) * 0.8 * minf(1.0, yas * 3.0)
		var y = 0.45 + 0.35 * _r(i, 2.0) + yas * (0.6 + 1.5 * _r(i, 3.0))
		return [mrk[0] + Vector3(cos(a) * r, y, sin(a) * r), Vector3(yas * 6.0 + i, a, yas * 4.0), _r(i, 5.0), minf(1.0, yas * 12.0) * (1.0 - smoothstep(1.55, 1.75, el)), 0.30])
	I.leke(pj, pj.gp(c.global_position), 3.6, I.CICEK, 0.4, 1.35)
	var spin = func(i, k):
		var cc = VFX.canli(ck2)
		if cc == null or not pj.live(cc):
			return
		var cen: Vector3 = cc.global_position
		mrk[0] = cen
		var a = i * 0.42
		var yer = pj.gp(cen + Vector3(cos(a), 0, sin(a)) * 3.0)
		var d2 = VFX.canli(ck)
		if d2 != null:
			d2.global_position = yer
			if "velocity" in d2:
				d2.velocity = Vector3.ZERO
		if is_instance_valid(ky):
			ky.global_position = yer + UP * 0.12
			ky.rotation.y = -a + PI
			I.kop(ky, "taban", yer + UP * 0.12)
		if i % 6 == 5:
			var last = k > 0.85
			for e in pj.enemies_near(cc, cen, 4.8):
				var v: Vector3 = e.global_position - cen
				v.y = 0
				e.take_hit(pj.inf(cc, id, 0.75 if last else 0.3, {"knock": 9.0 if last else 0.0, "launch": 9.0 if last else 2.2, "kind": "heavy" if last else "light", "hitstop": 0.03, "dir": v.normalized() if v.length() > 0.1 else cc.face_dir()}))
				_patla(pj, e.global_position + UP, 24 if last else 7, 6.0, 0.17, 0.8)
			for p in pj.get_tree().get_nodes_in_group("projectiles"):
				if is_instance_valid(p) and p.get("shooter") != cc and p.global_position.distance_to(cen + UP) < 3.2:
					_patla(pj, p.global_position, 10, 4.0, 0.15, 0.8)
					p.queue_free()
	pj.every(1.5, 0.04, spin, func():
		if is_instance_valid(ky):
			_patla(pj, ky.global_position + UP, 60, 5.5, 0.2, 1.4)
			ky.queue_free()
		var d2 = VFX.canli(ck)
		if d2 != null:
			d2.queue_free())


# ================================================================== 678 Genjutsu: Shinkirō
## Ayak vuruşundan pembe sis halkası açılır, yapraklar yukarı süzülür; büyücü sisin içinde kaybolur
static func genjutsu_shinkiro(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 16.0)
	pj.busy(c, 1.5)
	var id = "genjutsu_shinkiro"
	var d = pj._face(c, tt)
	pj.anim(c, "crouch", 1.6)
	var cen: Vector3 = c.global_position
	var g = pj.gp(cen)
	I.leke(pj, g, 6.0, I.CICEK, 0.45, 1.6, 0.5)
	for kat in 2:   # iki halka: önde alçak ve hızlı, arkada yüksek ve yavaş
		for k in 18:
			var a = TAU * (k + kat * 0.5) / 18.0
			var yn = Vector3(cos(a), 0, sin(a))
			var n = I.nokta(pj, g + yn * 0.5 + UP * 0.35, 0.5, I.CICEK, 0.10, 1.05 + kat * 0.3, 0.7, {"a": 0.85 - kat * 0.15, "sis": 1.0})
			var R = 5.2 - kat * 1.8 + _r(k, kat) * 0.7
			var son = pj.gp(cen + yn * R) + UP * (0.55 + kat * 0.8 + _r(k, 3.0) * 0.3)
			var tw = n.create_tween().set_parallel()
			tw.tween_property(n, "global_position", son, 0.7 + kat * 0.2).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT)
			tw.tween_property(n, "scale", Vector3(1.8, 1.0 + kat * 0.5, 1.0), 0.7 + kat * 0.2).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	yapraklar(pj, I.CICEK, 130, 2.1, func(i, u):
		var el = u * 2.1
		var yas = maxf(0.0, el - 0.55 * _r(i, 9.0))
		var a = TAU * _r(i, 1.0) + yas * 0.9
		var r = (0.8 + 4.6 * _r(i, 2.0)) * (1.0 - exp(-yas * 5.0))
		return [g + Vector3(cos(a) * r, 0.1 + yas * (0.7 + 1.7 * _r(i, 3.0)), sin(a) * r), Vector3(yas * 4.0 + i, a, yas * 3.0), _r(i, 5.0), minf(1.0, yas * 9.0) * (1.0 - smoothstep(0.72, 1.0, u)), 0.20])
	Sfx.play("genjutsu", cen, 1.1)
	var m = c.get("model")
	pj.after(0.25, func():
		if not is_instance_valid(c) or not pj.live(c):
			return
		var ky = I.kopya(pj, c, I.CICEK, {"govde": 0.8, "kenar": 0.8})
		I.kop_git(ky, "sil", 0.0, 1.0, 0.4)
		I.sil(ky, 0.45)
		if is_instance_valid(m):
			m.visible = false
		for e in pj.enemies_near(c, cen, 12.0):
			if Eyes.genjutsu_land(c, e, false) > 0.0:
				if e.has_method("lose_target"):
					e.lose_target(1.6))
	pj.after(0.8, func():
		if not is_instance_valid(c) or not pj.live(c) or tt == null or not is_instance_valid(tt) or not pj.live(tt):
			return
		var x = tt
		var fd = (x.global_position - cen)
		fd.y = 0
		fd = fd.normalized() if fd.length() > 0.2 else d
		c.global_position = pj.gp(x.global_position - fd * 1.2)
		var hp: Vector3 = x.global_position + UP * 1.1
		var sd = fd.cross(UP)
		for k in 8:   # görünmeyen yumruk: çizgiler tek noktada toplanır
			var o = sd * (_r(k, 14.0) - 0.5) * 2.2 + UP * (_r(k, 15.0) - 0.5) * 1.7
			A.ciz(pj, hp - fd * 2.6 + o, hp, 0.22, 0.07, I.CICEK)
		_patla(pj, hp, 26, 8.0, 0.16, 0.8)
		I.nokta(pj, hp, 1.1, I.CICEK, 0.02, 0.03, 0.2, {"yildiz": 1.0})
		Sfx.play("punch", x.global_position, 0.9)
		x.take_hit(pj.inf(c, id, 0.9, {"knock": 13.0, "launch": 6.5, "kind": "heavy", "hitstop": 0.07, "dir": fd})))
	pj.after(1.15, func():
		if is_instance_valid(m):
			m.visible = true
		if not is_instance_valid(c) or not pj.live(c) or tt == null or not is_instance_valid(tt) or not pj.live(tt):
			return
		var x = tt
		var fd = (x.global_position - c.global_position)
		fd.y = 0
		fd = fd.normalized() if fd.length() > 0.2 else d
		c.global_position = x.global_position - fd * 1.1 + UP * 0.2
		if c is CharacterBody3D:
			c.velocity = UP * 2.0
		_patla(pj, c.global_position + UP, 34, 4.5, 0.17, 0.9)
		pj._kick_pose(c, 0.3)
		var kp: Vector3 = x.global_position + UP * 1.0
		var cp: Vector3 = c.global_position + UP * 1.0
		A.yay(pj, 0.26, 0.20, KAN_IZ, func(): return cp, fd, UP, func(u): return [1.35, lerpf(-1.4, 0.9, maxf(0.0, u * 1.7 - 0.7)), lerpf(-1.4, 1.1, minf(1.0, u * 2.6)), 1.0 - u * u])
		I.nokta(pj, kp, 1.3, KAN_IZ, 0.02, 0.03, 0.2, {"yildiz": 1.0})
		_patla(pj, kp, 24, 8.0, 0.17, 0.9)
		pj.shake(0.5)
		Sfx.play("punch", x.global_position, 0.7)
		x.take_hit(pj.inf(c, id, 1.8, {"knock": 20.0, "launch": 0.0, "kind": "heavy", "hitstop": 0.1, "dir": fd})))
	pj.after(1.5, func():
		if is_instance_valid(m):
			m.visible = true)


## Üç renk kuşaklı yaprak sütunu: koyu, orta, açık sarmal birbirine dolanır
static func _sutun(pj, at: Vector3, n: int, dur: float, H: float, r0: float, r1: float, hiz: float) -> void:
	yapraklar(pj, I.CICEK, n, dur, func(i, u):
		var el = u * dur
		var kus = i % 3
		var dog = 0.32 * _r(i, 1.0)
		var yas = maxf(0.0, el - dog)
		var cep = 1.0 - exp(-yas * hiz)   # yükselen cephe
		var y = minf(cep, fposmod(_r(i, 4.0) + el * 0.55, 1.0))   # ardı tabandan beslenir, sütun kopmaz
		var a = TAU * kus / 3.0 + y * 7.5 + (_r(i, 2.0) - 0.5) * 0.95 + el * 2.0
		var r = lerpf(r0, r1, y) * (0.86 + 0.28 * _r(i, 3.0))
		return [at + Vector3(cos(a) * r, y * H, sin(a) * r), Vector3(yas * 9.0 + i, -a, yas * 5.0), [-0.15, 0.30, 0.85][kus] + 0.12 * _r(i, 5.0), minf(1.0, yas * 14.0) * smoothstep(0.0, 0.05, y) * (1.0 - smoothstep(0.88, 1.0, y) * 0.8) * (1.0 - smoothstep(0.70, 1.0, u)), 0.31])


# ================================================================== 679 Sansai
static func sansai(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.8)
	var id = "sansai"
	var tt = pj.tg(c, t, 18.0)
	var d = pj._face(c, tt)
	pj.anim(c, "push", 1.4)
	var at: Vector3 = pj.gp(tt.global_position) if tt else pj.gp(c.global_position + d * 8.0)
	var from: Vector3 = pj.hand_pos(c)
	yapraklar(pj, I.CICEK, 36, 0.55, func(i, u):   # elden hedefe akan yaprak kolu
		var k = clampf(u * 1.8 - 0.8 * _r(i, 1.0), 0.0, 1.0)
		var p = from.lerp(at + UP * 0.2, k) + UP * sin(k * PI) * 0.9
		var a = i * 2.1 + k * 9.0
		return [p + (d.cross(UP) * cos(a) + UP * sin(a)) * 0.28 * sin(k * PI + 0.2), Vector3(k * 9.0 + i, a, 0), 0.9 * _r(i, 3.0), minf(1.0, k * 12.0) * (1.0 - smoothstep(0.92, 1.0, k)), 0.20])
	Sfx.play("wind", c.global_position, 1.5, 0.7)
	pj.after(0.3, func():
		if not is_instance_valid(c) or not pj.live(c):
			return
		I.leke(pj, at, 2.4, I.CICEK, 0.12, 0.9)
		_sutun(pj, at, 420, 1.45, 8.0, 0.75, 1.75, 2.6)
		for k in 3:   # kuşakların önünde yükselen üç parlak sarmal çizgi
			var a0 = TAU * k / 3.0
			I.serit(pj, 0.75, 0.16, I.CICEK, func(u):
				var o = []
				for i in 22:
					var q = clampf(u * 1.5 - 0.5 * (1.0 - i / 21.0), 0.0, 1.0)
					var a = a0 + q * 7.5
					o.append(at + Vector3(cos(a), 0, sin(a)) * lerpf(0.8, 1.7, q) + UP * q * 7.0)
				return o, {"sa": func(u, _s): return 1.0 - smoothstep(0.7, 1.0, u)})
		Sfx.play("wind", at, 1.0)
		for e in pj.enemies_near(c, at, 2.6):
			e.take_hit(pj.inf(c, id, 2.6, {"knock": 3.0, "launch": 13.0, "kind": "heavy", "hitstop": 0.07}))
			var em = e.get("model")   # sütunun içinde dönerek yükselir
			if em != null and is_instance_valid(em) and em is Node3D:
				var y0 = em.rotation.y
				var tw = em.create_tween()
				tw.tween_method(func(v: float): em.rotation.y = y0 + v, 0.0, TAU * 2.0, 0.95).set_trans(Tween.TRANS_SINE)
				tw.tween_callback(func(): em.rotation.y = y0))


# ================================================================== 680 Yūkōju
## Dirsek ve iki tekme, art arda kalan üç kısa kızıl izle sayılır; üçüncü izin ardından yer yapraklarla patlar
static func yukoju(pj, c: Node3D, t: Node3D) -> void:
	const ID := "yukoju"
	var tt = pj.tg(c, t, 7.0)
	pj.busy(c, 1.25)
	pj._jump_at(c, tt, 0.0, 12.0 if tt and tt.global_position.distance_to(c.global_position) > 2.2 else 2.0)
	var steps = [["hook", 0.14, 0.45], ["kick", 0.42, 0.5], ["kick", 0.7, 0.6]]
	for k in 3:
		pj.after(float(steps[k][1]), func():
			if not is_instance_valid(c) or not pj.live(c):
				return
			var x = tt if tt != null and is_instance_valid(tt) and pj.live(tt) else null
			var fd: Vector3 = pj._face(c, x) if x != null else c.face_dir()
			if x != null and c is CharacterBody3D:
				c.velocity = fd * clampf((c.global_position.distance_to(x.global_position) - 1.2) / 0.1, 0.0, 16.0)
			if String(steps[k][0]) == "kick":
				pj._kick_pose(c, 0.22)
			else:
				pj.anim(c, "hook", 2.0)
			var p = c.global_position + UP * 1.1 + fd * 1.2
			var sd = fd.cross(UP)
			var ip = p + UP * [0.35, 0.0, -0.35][k] - fd * 0.25
			var eg = [0.35, -0.45, 0.15][k]
			# iz: vuruşta parlar, sayı olarak yer patlayana dek durur
			A.yay(pj, 1.05 - float(steps[k][1]) + 0.12, 0.085, KAN_IZ, func(): return ip - fd * 0.35, (fd * 0.75 + sd * 0.65).normalized(), (sd * 0.75 + UP * eg).normalized(), func(u):
				var g = clampf(u * 9.0, 0.0, 1.0)
				return [0.75, -0.85, lerpf(-0.85, 0.75, g), 1.0 - smoothstep(0.85, 1.0, u)])
			if not pj.hit(c, p, 2.0, pj.inf(c, ID, float(steps[k][2]), {"knock": 1.5, "kind": "light", "hitstop": 0.04, "dir": fd})).is_empty():
				I.nokta(pj, p + UP * [0.35, 0.0, -0.35][k], 0.75, KAN_IZ, 0.02, 0.03, 0.16, {"yildiz": 1.0})
				_patla(pj, p, 6 + k * 4, 5.0, 0.14, 0.7)
			Sfx.play("punch", p, 1.0 + k * 0.1))
	pj.after(0.98, func():
		if not is_instance_valid(c) or not pj.live(c):
			return
		var x = tt if tt != null and is_instance_valid(tt) and pj.live(tt) else null
		var at: Vector3 = pj.gp(x.global_position) if x != null else pj.gp(c.global_position + c.face_dir() * 1.6)
		I.leke(pj, at, 1.9, I.CICEK, 0.10, 0.9)
		for k in 7:   # yerden fışkıran yaprak dilleri
			var a = TAU * k / 7.0
			var yn = Vector3(cos(a), 0, sin(a))
			A.ciz(pj, at + yn * 0.3, at + yn * 1.5 + UP * (2.2 + 0.6 * _r(k, 1.0)), 0.40, 0.16, I.CICEK, 0.5)
		_sutun(pj, at, 120, 1.2, 4.6, 0.9, 1.5, 4.0)
		_patla(pj, at + UP * 0.3, 30, 8.0, 0.2, 1.2)
		Sfx.play("wind", at, 1.3)
		for e in pj.enemies_near(c, at, 2.8):
			e.take_hit(pj.inf(c, ID, 1.3, {"knock": 2.0, "launch": 11.0, "kind": "heavy", "hitstop": 0.07})))


# ================================================================== göz ışığı ve göz kapağı
## Tek gözde duran küçük ışık; sonda iki göz kapağı yayı ağırca kapanır
static func goz_isik(pj, c: Node3D, yan: float, dur: float, pal: Array, kapan := false) -> void:
	var ba = LazyFx.g("DojutsuLib").head_attach(c)
	if ba == null:
		return
	I.nokta(pj, Vector3(yan * 0.032, 0.065, 0.115), 0.055, pal, 0.08, maxf(0.05, dur - 0.35), 0.27, {"ana": ba, "yildiz": 0.45})
	I.sil(ba, dur + 0.9)
	if kapan:
		pj.after(maxf(0.05, dur - 0.35), func():
			if not is_instance_valid(ba):
				return
			for q in [1.0, -1.0]:
				A.yay(pj, 0.85, 0.018, pal, func(): return ba.global_transform * Vector3(yan * 0.032, 0.065, 0.12) if is_instance_valid(ba) and ba.is_inside_tree() else Vector3.ZERO,
					ba.global_basis.x.normalized(), ba.global_basis.y.normalized() * q, func(u): return [0.05, 0.25, PI - 0.25, (1.0 - smoothstep(0.75, 1.0, u)) * smoothstep(0.0, 0.1, u)]))


## Eski duruş kâğıt gibi kenarından soyulur
static func soyul(pj, c: Node3D, pal: Array, sn := 0.9) -> Node3D:
	var ky = I.kopya(pj, c, pal, {"govde": 0.92, "kenar": 0.9})
	I.kop_git(ky, "soy", 0.0, 1.0, sn).set_trans(Tween.TRANS_SINE)
	I.sil(ky, sn + 0.05)
	return ky


# ================================================================== 685 Izanagi
static func izanagi(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 0.4)
	var start_hp = float(c.get("hp")) if c.get("hp") != null else 0.0
	var dur = PathJutsu.IZANAGI_DUR
	c.set_meta("izanagi_hp", start_hp)
	c.set_meta("izanagi_until", Time.get_ticks_msec() + int(dur * 1000.0))
	if c is Player:
		Buffs.add("izanagi", dur, {"_name": "İzanagi", "_desc": "%d sn: ölüm dahil başına gelen her şey yanılsama; sonunda bir Sharingan gözün kararır" % int(dur)})
		Hud.msg("İzanagi: gerçekle yanılsama yer değiştirdi (%d sn). Bedeli bir göz." % int(dur), Color(1, 0.45, 0.45), 5.0)
	else:
		Combat.popup_text(c.global_position + UP * 2.6, "İzanagi!", Color(0.9, 0.15, 0.2))
	goz_isik(pj, c, 1.0, dur, I.KIZIL, true)   # bedelin sayacı: tek göz süre boyunca yanar, sonunda kapanır
	soyul(pj, c, I.KIZIL, 0.85)
	pj.after(dur, func():
		if not is_instance_valid(c):
			return
		c.remove_meta("izanagi_hp")
		c.remove_meta("izanagi_until")
		var now = float(c.get("hp"))
		if now < start_hp and now > 0.0:
			pj.heal(c, start_hp - now)
			soyul(pj, c, I.KIZIL, 0.7)   # yaralı duruş soyulur, yarasız beden kalır
		if c is Player:
			if c.combat and c.combat.modes and c.combat.modes.eyes:
				c.combat.modes.eyes.izanagi_cost()
		elif c.has_meta("eyes"):
			Eyes.npc_izanagi_cost(c)
			Combat.popup_text(c.global_position + UP * 2.6, "Gözü karardı", Color(0.7, 0.2, 0.25)))
	Sfx.play("genjutsu", c.global_position, 0.8)


## Ölümün geri alındığı an: ölen duruş yerinde soyulur, kısa boşluk kalır, yeni beden öbür yerde netleşir
static func izanagi_an(c: Node3D, eski: Vector3) -> void:
	var pj = PathJutsu.get_pinst()
	var yeni = c.global_position
	var ky = I.kopya(pj, c, I.KIZIL, {"govde": 0.95, "kenar": 0.95})
	var nt = I.cogalt(pj, ky, yeni, I.KIZIL, {"govde": 0.95, "kenar": 1.0, "fade": 0.0})
	ky.global_position = eski
	I.kop(ky, "taban", eski)
	I.kop_git(ky, "soy", 0.0, 1.0, 0.75).set_trans(Tween.TRANS_SINE)
	I.sil(ky, 0.8)
	var m = c.get("model")
	if m != null and is_instance_valid(m):
		m.visible = false   # kısa boşluk
		pj.after(0.42, func():
			if is_instance_valid(m):
				m.visible = true)
	var tw = nt.create_tween()
	tw.tween_interval(0.22)
	tw.tween_method(func(v: float): I.kop(nt, "fade", v), 0.0, 1.0, 0.18)
	tw.tween_method(func(v: float): I.kop(nt, "fade", v), 1.0, 0.0, 0.35)
	tw.tween_callback(nt.queue_free)


# ================================================================== 686 Izanami
## Aynı ayak izi, aynı düşen tüy, aynı yönden gelen ışık her saniye baştan yaşanır; ilk ve son duruş birebir aynıdır
static func izanami(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 20.0)
	if tt == null:
		if c is Player:
			Hud.msg("Izanami: döngüye alınacak hedef yok.", Color(0.8, 0.8, 0.8))
		return
	var gm = Eyes.genjutsu_land(c, tt, true)
	if gm <= 0.0:
		return
	pj.busy(c, 0.8)
	goz_isik(pj, c, 1.0, 6.0, I.KAN, true)
	var anchor = tt.global_position
	var s = A.bs(tt)
	Sfx.play("genjutsu", anchor, 0.6)
	pj.st(tt, "stun", 6.2)
	if tt is Player:
		A.perde(pj, Color(0.56, 0.09, 0.16, 0.6), 5.8, 0.7)
	var ilk = I.kopya(pj, tt, I.KAN, {"govde": 0.75, "kenar": 0.95, "fade": 0.0})   # döngünün ilk anı
	I.sil(ilk, 6.9)
	var f = A.on(tt)
	var sg = f.cross(UP)
	var kd = I.yon2(I.kam(pj, anchor))
	var iz0 = pj.gp(anchor + f * 0.55 * s + sg * 0.12 * s)
	var tuy0 = anchor + UP * 2.3 * s + sg * 0.55 * s + kd * 0.4 * s
	for k in 6:
		pj.after(k * 1.0, func():
			if not is_instance_valid(tt) or not pj.live(tt):
				return
			tt.global_position = anchor
			if tt.get("model"):
				tt.model.play("hit", 0.02, 1.0, true)   # her turda aynı duruş, aynı hız
			if is_instance_valid(ilk):   # ilk an bedenin üstüne tam oturur, bedene karışır
				var tw = ilk.create_tween()
				tw.tween_method(func(v: float): I.kop(ilk, "fade", v), 1.0, 0.0, 0.40)
				tw.tween_interval(0.36)
				tw.tween_method(func(v: float): I.kop(ilk, "fade", v), 0.0, 0.85, 0.22)
			# aynı yönden aynı ışık
			var h0 = anchor + UP * 3.0 * s - sg * 1.5 * s - kd * 0.6 * s
			var h1 = anchor + sg * 0.6 * s - kd * 0.6 * s
			I.serit(pj, 0.85, 1.1 * s, [I.KAN[1], I.KAN[1].lerp(I.KAN[2], 0.5), I.KAN[2]], func(_u): return [h0, h0.lerp(h1, 0.35), h0.lerp(h1, 0.7), h1],
				{"incel": 0.0, "sa": func(u, k): return 0.26 * sin(minf(1.0, u) * PI) * smoothstep(0.0, 0.3, k) * (1.0 - smoothstep(0.75, 1.0, k))})
			# aynı ayak izi
			pj.after(0.16, func(): I.leke(pj, iz0, 0.17 * s, I.KAN, 0.05, 0.55, 0.2, f * 0.9))
			# aynı düşen tüy
			I.suru(pj, I.tuy_mesh(), I.KAN, 1, 0.96, func(_i, u):
				var p = tuy0 - UP * u * 2.15 * s + sg * sin(u * 8.0) * 0.22 * s
				return [Transform3D(Basis.from_euler(Vector3(1.2, u * 3.0, sin(u * 8.0) * 0.7)).scaled(Vector3.ONE * 0.42 * s), p), 0.45, smoothstep(0.0, 0.08, u) * (1.0 - smoothstep(0.90, 1.0, u))])
			if tt is Player and Game.world and Game.world.env:
				Game.world.env.screen_flash(0.35)
			Sfx.play("genjutsu", anchor, 0.35))
	pj.after(6.1, func():
		if is_instance_valid(ilk):   # son duruş = ilk duruş; bu kez kırılmadan sönüp gider
			var son = I.cogalt(pj, ilk, anchor, I.KAN, {"govde": 0.75, "kenar": 0.95})
			I.kop_git(son, "sil", 0.0, 1.0, 0.6)
			I.sil(son, 0.65)
		if not is_instance_valid(tt) or not pj.live(tt):
			return
		if Combat.can_give_up(tt):
			Combat.give_up(tt, c if is_instance_valid(c) else null)   # görev ve olaylar yenilmiş sayar
			if tt.get("model"):
				tt.model.play("idle", 0.2)
			Combat.popup_text(tt.global_position + UP * 2.6, "Kaderini kabul etti...", Color(0.95, 0.85, 0.85))
		else:
			pj.st(tt, "stun", 2.5)
			pj.st(tt, "fear", 4.0)
			Combat.popup_text(tt.global_position + UP * 2.6, "Döngüden kurtuldu", Color(0.95, 0.85, 0.85)))
	if c is Player and c.combat and c.combat.modes and c.combat.modes.eyes:
		c.combat.modes.eyes.izanagi_cost("İzanami")
	elif c.has_meta("eyes"):
		c.remove_meta("eyes")
		Combat.popup_text(c.global_position + UP * 2.6, "Gözü karardı", Color(0.7, 0.2, 0.25))


# ================================================================== 687 Kotoamatsukami
## Yalnız büyücünün gözünde ince bir desen netleşir; hedefin bakışında kısa bir duraksama olur; başka işaret yok
static func _ince_desen(pj, c: Node3D, dur: float) -> void:
	var ba = LazyFx.g("DojutsuLib").head_attach(c)
	if ba == null:
		return
	I.sil(ba, dur + 0.2)
	for k in 4:
		A.yay(pj, dur, 0.016, I.KAN, func(): return ba.global_transform * Vector3(0.032, 0.065, 0.125) if is_instance_valid(ba) and ba.is_inside_tree() else Vector3.ZERO,
			ba.global_basis.x.normalized(), ba.global_basis.y.normalized(), func(u):
				var n = smoothstep(0.0, 0.45, u)   # dağınık yaylar yerine oturur
				var a = TAU * k / 4.0 + (1.0 - n) * (1.5 + k) + u * 0.8
				return [lerpf(0.11, 0.045, n), a, a + lerpf(0.3, 1.25, n), smoothstep(0.0, 0.15, u) * (1.0 - smoothstep(0.85, 1.0, u))])
	I.nokta(pj, Vector3(0.032, 0.065, 0.12), 0.035, I.KAN, 0.25, dur * 0.5, 0.25, {"ana": ba})


static func kotoamatsukami(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.6)
	var red = Color(0.95, 0.15, 0.2)
	var tt = pj.tg(c, t, 22.0)
	if not (c is Player):
		for f in pj.get_tree().get_nodes_in_group("fighters"):
			if f != Game.player and f.get("team") == "player" and pj.live(f) and f.global_position.distance_to(c.global_position) < 22.0:
				tt = f
				break
	if tt == null:
		if c is Player:
			Hud.msg("Kotoamatsukami: hedef yok.", Color(0.8, 0.8, 0.8))
		return
	var gm = Eyes.genjutsu_land(c, tt, true)
	if gm <= 0.0:
		return
	_ince_desen(pj, c, 1.1)
	pj.after(0.2, func():
		if not pj.live(tt):
			return
		var m = tt.get("model")   # bakıştaki duraksama: beden bir an donar
		if m != null and is_instance_valid(m) and m.get("anim") is AnimationPlayer:
			var ap: AnimationPlayer = m.anim
			var h0 = ap.speed_scale
			ap.speed_scale = 0.0
			pj.after(0.38, func():
				if is_instance_valid(ap):
					ap.speed_scale = h0 if h0 > 0.0 else 1.0)
		goz_isik(pj, tt, 1.0, 0.45, I.KAN)
		goz_isik(pj, tt, -1.0, 0.45, I.KAN)
		Sfx.play("genjutsu", tt.global_position, 1.4, 0.4)
		if tt == Game.player:
			pj.st(tt, "stun", 1.6)
			if Game.world:
				Game.world.env.flash_tint(Color(0.85, 0.05, 0.05, 0.2), 0.8)
			return
		if tt.has_meta("boss") or not ("team" in tt):
			pj.st(tt, "stun", 6.0)
			Combat.popup_text(tt.global_position + UP * 2.4, "İradesi sarsıldı", red.lightened(0.3))
			return
		tt.set_meta("koto_mark", true)
		var dur = 45.0 * gm
		Combat.sway(tt, String(c.team), dur)
		goz_isik(pj, tt, 1.0, dur, I.KAN)   # iradesi çevrilenin gözündeki tek küçük nokta: süre boyunca okunur
		pj.after(dur, func():
			if pj.live(tt) and tt.has_meta("koto_mark"):
				tt.remove_meta("koto_mark")))


# ================================================================== 688 Kasumi Jūsha
## İki sis katmanı arasında omuz ve baş aralıkları açılır; hayaletlerin alt kenarı sürüklenir; vurulan yatay sis dilimlerine ayrılır
static func kasumi_jusha_no_jutsu(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 0.6)
	pj.anim(c, "cast", 1.2)
	var center = c.global_position + c.face_dir() * 3.5
	var f = A.on(c)
	var sg = f.cross(UP)
	for kat in 2:   # alçak ve yüksek iki yatık sis katmanı; arası (omuz-baş hizası) açık
		for k in 9:
			var p = pj.gp(center + sg * (k - 4) * 1.05 + f * (_r(k, kat) - 0.5) * 2.4) + UP * (0.45 if kat == 0 else 2.35)
			var n = I.nokta(pj, p, 1.0, I.SIS, 0.35, 5.0, 1.2, {"a": 0.95 if kat == 0 else 0.75, "sis": 1.0})
			n.scale = Vector3(0.6, 0.2, 1)
			var tw = n.create_tween()
			tw.tween_property(n, "scale", Vector3(2.5, 0.52 if kat == 0 else 0.40, 1), 0.7).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
			tw.parallel().tween_property(n, "global_position", p + sg * (0.9 if kat == 0 else -0.9), 6.4)
	var ana = I.kopya(pj, c, I.SIS, {"fade": 0.0})
	I.sil(ana, 7.6)
	for k in 5:
		var a = (k - 2.0) * 0.55
		var at = center + c.face_dir().rotated(UP, a) * 4.0 * 0.6
		var d = pj.decoy(c, at, 7.0, func(pos: Vector3):
			if is_instance_valid(ana):   # silueti yatay sis dilimlerine ayrılır
				var ky = I.cogalt(pj, ana, pos, I.SIS, {"govde": 0.75, "kenar": 0.7})
				I.kop_git(ky, "dilim", 0.05, 0.85, 0.6).set_ease(Tween.EASE_OUT)
				I.son(ky, 0.25, 0.4)
			for q in 3:
				var n = I.nokta(pj, pos + UP * (0.5 + q * 0.55), 0.5, I.SIS, 0.04, 0.1, 0.5, {"a": 0.9, "sis": 1.0})
				n.create_tween().tween_property(n, "scale", Vector3(1.7, 0.28, 1), 0.6).set_ease(Tween.EASE_OUT))
		if d == null or not is_instance_valid(d):
			continue
		d.set_meta("no_smoke", true)   # sönünce duman topu değil sis dilimleri
		for x in d.find_children("*", "GeometryInstance3D", true, false):
			x.transparency = 0.42
		for q in 2:   # sürüklenen alt kenar
			I.nokta(pj, Vector3((q - 0.5) * 0.35, 0.22, 0.0), 0.55, I.SIS, 0.3, 6.0, 0.6, {"ana": d, "a": 0.9, "sis": 1.0}).scale = Vector3(0.75, 0.30, 1)
		var dk := [d]
		I.serit(pj, 6.8, 0.55, I.SIS, _suruk(dk), {"yer": true, "sa": func(u, s): return 0.45 * (1.0 - s) * (1.0 - smoothstep(0.9, 1.0, u))})
	for e in pj.enemies_near(c, center, 10.0):
		pj.st(e, "slow", 3.0)
	Sfx.play("genjutsu", center, 0.9)


static func _suruk(dk: Array) -> Callable:   # ayak altında geriden gelen sis izi
	var iz := []
	return func(_u) -> Array:
		var d = VFX.canli(dk)
		if d == null or not d.is_inside_tree():
			return []
		var p: Vector3 = d.global_position + UP * 0.10
		if iz.is_empty() or p.distance_to(iz[0]) > 0.12:
			iz.push_front(p)
		if iz.size() > 14:
			iz.pop_back()
		return iz


# ================================================================== 695 Rikudō no In no Chikara
## Avuçta oturan koyu hilal; temasta iki sınır çizgisi ters yönlerde dolanır; mühür kapanınca yalnız mat iz kalır
static func rikudo_no_in_no_chikara(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 10.0)
	pj.busy(c, 1.0)
	var ba = pj.bone_attach(c, "RightHand")
	if ba:
		var P = []
		var R = []
		for i in 15:
			var a = lerpf(0.55, TAU - 0.55, i / 14.0)
			P.append(Vector3(cos(a) * 0.055, sin(a) * 0.055 + 0.085, 0.045))
			R.append(0.003 + 0.020 * sin(i / 14.0 * PI))
		var h = I.mi(I.boru(P, R, 8, 0.55), I.mat("govde", I.BAG))
		h.set_instance_shader_parameter("yakin", 0.4)
		ba.add_child(h)
		I.git(h, "bas", 0.0, 1.0, 0.22)
		I.nokta(pj, Vector3(0, 0.085, 0.05), 0.13, I.BAG, 0.1, 0.7, 0.15, {"ana": ba, "koyu": 1.0})
		pj.free_after(1.0, ba)
	if tt == null:
		return
	pj._jump_at(c, tt, 0.5, 9.0)
	pj.after(0.35, func():
		if not (pj.live(c) and pj.live(tt)):
			return
		var s = A.bs(tt)
		var on_ = I.yon2(c.global_position - tt.global_position)
		var sg = on_.cross(UP)
		var gog = tt.global_position + UP * 1.12 * s + on_ * 0.20 * s
		I.nokta(pj, gog, 0.55 * s, I.BAG, 0.03, 0.10, 0.25, {"koyu": 1.0})
		var mk = tt.global_position
		for q in [1.0, -1.0]:   # temastan iki yana, ters yönde dolanan sınır çizgileri
			I.serit(pj, 1.5, 0.085 * s, I.BAG, func(u):
				var bas = smoothstep(0.0, 0.42, u)
				var kuy = smoothstep(0.55, 0.92, u)   # mühür kapanırken yine temasa çekilir
				var o = []
				for i in 40:
					var k = lerpf(0.0, 1.0 - kuy, i / 39.0) * bas
					var a = q * k * TAU * 1.75
					var r = lerpf(0.24, 0.52, smoothstep(0.0, 0.18, k)) * s
					o.append(mk + (on_ * cos(a) + sg * sin(a)) * r + UP * (1.12 + (0.62 if q > 0 else -0.95) * k) * s)
				return o, {"mod": 1.0, "incel": 0.6})
			I.serit(pj, 1.5, 0.022 * s, I.BAG, func(u):   # çizginin parlayan kenarı
				var bas = smoothstep(0.0, 0.42, u)
				var kuy = smoothstep(0.55, 0.92, u)
				var o = []
				for i in 40:
					var k = lerpf(0.0, 1.0 - kuy, i / 39.0) * bas
					var a = q * k * TAU * 1.75
					var r = lerpf(0.25, 0.54, smoothstep(0.0, 0.18, k)) * s
					o.append(mk + (on_ * cos(a) + sg * sin(a)) * r + UP * (1.16 + (0.62 if q > 0 else -0.95) * k) * s)
				return o, {"incel": 0.6})
		pj.after(1.36, func():   # yalnız mat iz
			if is_instance_valid(tt) and tt.is_inside_tree():
				I.nokta(pj, tt.to_local(tt.global_position + UP * 1.12 * s + on_ * 0.21 * s), 0.17 * s, I.BAG, 0.05, 1.6, 0.6, {"ana": tt, "koyu": 1.0})
				I.nokta(pj, tt.global_position + UP * 1.12 * s + on_ * 0.24 * s, 0.35 * s, I.BAG, 0.02, 0.02, 0.15, {"yildiz": 1.0}))
		I.leke(pj, pj.gp(tt.global_position), 1.2 * s, I.BAG, 0.3, 1.5)
		pj.st(tt, "stun", 3.0)
		tt.take_hit(pj.inf(c, "rikudo_no_in_no_chikara", 1.6, {"knock": 0.0, "kind": "heavy", "chakra_drain": 60.0})))
	Sfx.play("seal", c.global_position, 0.8)


# ================================================================== 696 Nehan Shōja
## Önce tek tüy, sonra farklı derinliklerde salınan beyaz tüyler; uyku çökünce yerde gölge; en son tüyün sapı silinir
static func nehan_shoja_no_jutsu(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 0.8)
	var at = c.global_position
	var f = A.on(c)
	var T = []
	for i in 78:
		var ilk = i == 0
		var a = TAU * _r(i, 1.0)
		var r = 12.0 * sqrt(_r(i, 2.0))
		var p = at + f * 2.2 if ilk else at + Vector3(cos(a) * r, 0, sin(a) * r)
		T.append([p, pj.gp(p).y + 0.06, 0.0 if ilk else 0.55 + 1.2 * _r(i, 3.0), 3.4 if ilk else randf_range(3.5, 7.5), 1.7 if ilk else randf_range(1.6, 2.3), 0.62 if ilk else randf_range(0.30, 0.62), randf() * TAU])
	I.suru(pj, I.tuy_mesh(), TUY, 78, 5.4, func(i: int, u: float) -> Array:
		var w = T[i]
		var el = u * 5.4 - w[2]
		if el < 0.0:
			return [Transform3D(Basis.from_scale(Vector3.ONE * 0.001), w[0]), 0.5, 0.0]
		var k = minf(1.0, el / w[4])
		var sal = sin(el * 3.1 + w[6]) * (1.0 - k * 0.6)
		var y = lerpf(w[3], 0.0, k * (0.75 + 0.25 * k))
		var p = Vector3(w[0].x + sal * 0.55, w[1] + y, w[0].z + cos(el * 2.3 + w[6]) * 0.35)
		var yat = smoothstep(0.86, 1.0, k)   # yere yatar
		var B = Basis.from_euler(Vector3(lerpf(0.9 + sal * 0.5, PI * 0.5, yat), w[6] + el * 0.8 * (1.0 - yat), sal * 0.9 * (1.0 - yat))).scaled(Vector3.ONE * w[5])
		var sil = maxf(0.0, el - w[4] - 0.7)
		return [Transform3D(B, p), 0.35 + 0.5 * _r(i, 8.0), smoothstep(0.0, 0.2, el) * clampf(1.0 - sil * 0.75, 0.0, 1.0)])
	pj.after(1.2, func():
		if not is_instance_valid(c):
			return
		for e in pj.enemies_near(c, at, 13.0):
			pj.st(e, "stun", 4.0)
			I.leke(pj, pj.gp(e.global_position), 1.15 * A.bs(e), I.GOLGE, 0.7, 4.0, 0.6)
			Combat.popup_text(e.global_position + UP * 2.3, "Zzz...", Color(0.9, 0.9, 1.0)))
	Sfx.play("genjutsu", at, 0.6)


# ================================================================== yanılsama dünyası (697, 700)
## Derinlikten dünya konumu: yarıçap dışı ve zemin, boyalı gökyüzü / düz ufukla değişir; kişiler yerinde kalır.
## ters 0: kan kızılı gök + kara düz zemin. ters 1: gök kara, zemin kızıl (tonlar yer değiştirir), yalnız alanın içi
const DUNYA_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, depth_test_disabled, shadows_disabled, fog_disabled;
""" + I.RENK + """
uniform sampler2D ekran : hint_screen_texture, repeat_disable, filter_linear;
uniform sampler2D derin : hint_depth_texture, repeat_disable, filter_nearest;
uniform vec3 mrk;
uniform float yr = 12.0;
uniform float ters = 0.0;
uniform float guc = 0.0;
uniform vec3 ay_yon = vec3(0.3, 0.35, -0.9);
uniform float zaman = 0.0;
""" + I.GUR + """
void vertex() {
	POSITION = vec4(VERTEX.xy, 1.0, 1.0);
}
void fragment() {
	vec3 s = textureLod(ekran, SCREEN_UV, 0.0).rgb;
	float d = textureLod(derin, SCREEN_UV, 0.0).r;
	vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, d, 1.0);
	v.xyz /= v.w;
	vec3 w = (INV_VIEW_MATRIX * vec4(v.xyz, 1.0)).xyz;
	vec3 cam = INV_VIEW_MATRIX[3].xyz;
	vec3 yn = normalize((INV_VIEW_MATRIX * vec4(v.xyz, 0.0)).xyz);
	float uz = length(w.xz - mrk.xz);
	float gk = d < 0.0000001 ? 1.0 : 0.0;
	// gökyüzü
	float h = yn.y;
	vec3 gok = mix(c2, c1, smoothstep(0.0, 0.28, h));
	gok = mix(gok, c1 * 0.45, smoothstep(0.25, 0.9, h));
	float b1 = ivn(vec3(yn.xz / max(0.12, h + 0.12) * 1.6 + vec2(zaman * 0.03, 0.0), 3.0));
	float b2 = ivn(vec3(yn.xz / max(0.12, h + 0.12) * 4.0 + vec2(zaman * 0.05, 0.0), 7.0));
	vec3 an = normalize(ay_yon);
	float ad = acos(clamp(dot(yn, an), -1.0, 1.0));
	float ay = 1.0 - smoothstep(0.115, 0.125, ad);
	float hale = exp(-max(0.0, ad - 0.12) * 7.0);
	gok += c2 * hale * 0.55;
	gok = mix(gok, vec3(1.0, 0.86, 0.80), ay);
	float bl = smoothstep(0.52, 0.72, b1 * 0.7 + b2 * 0.3) * smoothstep(0.03, 0.16, h);
	gok = mix(gok, c0 * 1.3, bl * 0.80);   // ayın önünden çok yavaş kayan bulutlar
	// zemin
	float zu = smoothstep(2.0, 40.0, length(w.xz - cam.xz));
	vec3 yer = mix(c0 * 0.55, c0 * 0.9, ivn(vec3((w.xz - mrk.xz) * 0.35 + 40.0, 1.0)) * 0.5);
	yer = mix(yer, c1 * 0.35, zu * 0.35);
	vec2 yk = w.xz - mrk.xz;
	vec3 yerT = mix(c1 * 0.55, mix(c1, c2, 0.55), ivn(vec3(yk * 0.55 + 40.0, zaman * 0.05)) * 0.6 + ivn(vec3(yk * 2.1 + 90.0, 3.0)) * 0.4);
	vec3 gokT = mix(c0, c0 * 0.4, smoothstep(0.0, 0.6, h));
	float ic = 1.0 - smoothstep(yr * 0.96, yr, uz);
	float alcak = 1.0 - smoothstep(0.18, 0.75, w.y - mrk.y);
	float g = dot(s, vec3(0.3, 0.55, 0.15));
	vec3 kisi = mix(s, mix(c0, c2 * 1.1, smoothstep(0.02, 0.8, g)), 0.72);
	vec3 col;
	float a = guc;
	if (ters < 0.5) {
		vec3 dis = h > 0.0 ? gok : yer;   // geniş boşluk: alan dışında hiçbir şey yok, yalnız düz ufuk
		vec3 icr = mix(kisi, yer, alcak);
		col = mix(dis, icr, ic * (1.0 - gk));
	} else {
		vec3 icr = mix(kisi, yerT, alcak * 0.85);
		float kn = smoothstep(yr * 0.93, yr * 0.985, uz) * ic;
		icr = mix(icr, c2 * 1.4, kn * alcak);
		float camic = 1.0 - smoothstep(yr * 0.9, yr, length(cam.xz - mrk.xz));
		col = mix(mix(s, gokT, camic * max(gk, 0.72)), icr, ic * (1.0 - gk));
		a *= max(ic * (1.0 - gk), camic);
	}
	ALBEDO = col;
	ALPHA = clamp(a, 0.0, 1.0);
}
"""


static func dunya(pj, merkez: Vector3, yr: float, ters: float, sn: float, ac := 0.12, kapan := 0.3) -> MeshInstance3D:
	var m = ShaderMaterial.new()
	m.shader = I.cached("sh_dunya", func():
		var s = Shader.new()
		s.code = Game.sh(DUNYA_SH)
		return s)
	m.render_priority = -20
	for i in 3:
		m.set_shader_parameter("c%d" % i, I.KAN[i])
	m.set_shader_parameter("mrk", merkez)
	m.set_shader_parameter("yr", yr)
	m.set_shader_parameter("ters", ters)
	var kd = I.kam(pj, merkez + UP)
	m.set_shader_parameter("ay_yon", (-I.yon2(kd) + I.yon2(kd).cross(UP) * -0.32 + UP * 0.34).normalized())
	var q = QuadMesh.new()
	q.size = Vector2(2, 2)
	var n = I.mi(q, m)
	n.extra_cull_margin = 16000.0
	I.koy(pj, n, merkez)
	var tw = n.create_tween()
	tw.tween_method(func(x: float):
		m.set_shader_parameter("zaman", x)
		m.set_shader_parameter("guc", minf(clampf(x / ac, 0.0, 1.0), clampf((sn - x) / kapan, 0.0, 1.0))), 0.0, sn, sn)
	tw.tween_callback(n.queue_free)
	return n


# ================================================================== 697 Tsukuyomi
static func _hac_mesh() -> ArrayMesh:
	return I.cached("hac", func():
		var st = SurfaceTool.new()
		st.create_from(I.boru([Vector3(0, -0.1, 0), Vector3(0, 1.6, 0), Vector3(0, 3.3, 0)], [0.17, 0.15, 0.14], 4, 0.8, true), 0)
		st.append_from(I.boru([Vector3(-1.2, 2.45, 0), Vector3(0, 2.45, 0), Vector3(1.2, 2.45, 0)], [0.12, 0.15, 0.12], 4, 0.8, true), 0, Transform3D.IDENTITY)
		return st.commit())


static func _kilic_mesh() -> ArrayMesh:   # ağzı +Y
	return I.cached("kilic", func():
		var st = SurfaceTool.new()
		st.create_from(I.boru([Vector3(0, -0.45, 0), Vector3(0, -0.02, 0)], [0.026, 0.024], 6), 0)
		st.append_from(I.boru([Vector3(-0.11, 0, 0), Vector3(0.11, 0, 0)], [0.022, 0.022], 6), 0, Transform3D.IDENTITY)
		st.append_from(I.boru([Vector3(0, 0, 0), Vector3(0, 0.9, 0), Vector3(0, 1.35, 0), Vector3(0, 1.6, 0)], [0.055, 0.050, 0.042, 0.001], 4, 0.28, true), 0, Transform3D.IDENTITY)
		return st.commit())


## Kan kızılı gök ve kara düz ufuk arasında geniş boşluk; bulutlar ayın önünden çok yavaş kayar. Dışarıdan bakana yalnız göz görünür
static func tsukuyomi_core(c: Node3D, t: Node3D) -> void:
	var pj = PathJutsu.get_pinst()
	var tg = Jutsu._tg(c, t, 20.0)
	if tg == null:
		if c is Player: Hud.msg("Göz göze gelecek hedef yok.", Color(0.8, 0.8, 0.8))
		return
	goz_isik(pj, c, 1.0, 1.9, I.KAN)
	goz_isik(pj, c, -1.0, 1.9, I.KAN)
	var gm = Eyes.genjutsu_land(c, tg, true)
	if gm <= 0.0:
		return
	Sfx.play("genjutsu", c.global_position, 0.5)
	var base: Vector3 = tg.global_position
	var s = A.bs(tg)
	var ici = c == Game.player or tg == Game.player   # yanılsamayı yaşayan / kuran görür
	if ici:
		dunya(pj, pj.gp(base), 9.0 * s, 0.0, 1.95)
	tg.apply_status("stun", 1.9)
	var back: Vector3 = I.yon2(base - c.global_position)
	if tg.get("model"):
		tg.model.play("hit", 0.05, 0.4, true)
	goz_isik(pj, tg, 1.0, 1.8, I.KAN)
	goz_isik(pj, tg, -1.0, 1.8, I.KAN)
	if ici:
		var hac = I.mi(_hac_mesh(), I.mat("govde", I.KAN))
		I.koy(pj, hac, base + back * 0.35 * s)
		hac.look_at(hac.global_position + back, UP)
		hac.scale = Vector3(1, 0.02, 1) * s
		var ht = hac.create_tween()
		ht.tween_property(hac, "scale", Vector3.ONE * s, 0.14).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		ht.tween_interval(1.5)
		ht.tween_property(hac, "scale", Vector3(1, 0.02, 1) * s, 0.18).set_ease(Tween.EASE_IN)
		ht.tween_callback(hac.queue_free)
		for k in 8:
			pj.after(0.15 + k * 0.14, func():
				if not is_instance_valid(tg):
					return
				var a = k * 2.3
				var side = back.cross(UP).normalized()
				var dir = (back * 0.8 + side * cos(a) * 0.7 + UP * sin(a) * 0.4).normalized()
				var hp = tg.global_position + UP * (0.85 + 0.75 * _r(k, 3.0)) * s
				var sw = I.mi(_kilic_mesh(), I.mat("govde", I.KAN))
				I.koy(pj, sw, hp - dir * 4.0 * s)
				sw.global_basis = Basis(Quaternion(UP, dir)) * Basis.from_scale(Vector3.ONE * s)
				sw.set_instance_shader_parameter("parla", 0.5)
				var tw = sw.create_tween()
				tw.tween_property(sw, "global_position", hp - dir * 1.15 * s, 0.07).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_IN)
				tw.tween_callback(func():
					sw.set_instance_shader_parameter("parla", 0.0)
					I.nokta(pj, hp, 0.55 * s, I.KAN, 0.02, 0.02, 0.14, {"yildiz": 1.0})
					I.sac(pj, I.kiymik_mesh(), I.KAN, hp, 5, 4.0, 0.45, 0.09, {"uzun": 2.0, "dus": 6.0, "yon": -dir})
					Sfx.play("throw_kunai", hp, 0.7))
				tw.tween_interval(maxf(0.05, 1.45 - k * 0.14))
				tw.tween_method(func(v: float): sw.set_instance_shader_parameter("fade", v), 1.0, 0.0, 0.15)
				tw.tween_callback(sw.queue_free))
	Combat.popup_text(base + UP * 2.8, "72 saat...", Color(0.95, 0.2, 0.2))
	c.get_tree().create_timer(1.75).timeout.connect(func():
		if not is_instance_valid(tg) or tg.is_dead() or not is_instance_valid(c):
			return
		tg.apply_status("stun", 5.0 * gm)
		tg.apply_status("fear", 7.0 * gm)
		tg.take_hit(Jutsu._inf(c, "tsukuyomi", 2.2 * gm, {"knock": 0.0, "attacker": c, "dir": Vector3.ZERO}))
		# kanon: 72 saatlik işkence zihni çökertir: savunma / kalkan aşılır, öldürmez; canın %25'i (gm ile azalır)
		if not tg.is_dead():
			tg.hp = maxf(1.0, float(tg.hp) - float(tg.max_hp) * 0.25 * gm)
			if "chakra" in tg:
				tg.chakra = maxf(0.0, float(tg.chakra) - float(tg.get("max_chakra") if tg.get("max_chakra") != null else 100.0) * 0.3 * gm)
		if tg.get("model"):
			tg.model.play("crouch", 0.1, 0.8)
		Combat.popup_text(tg.global_position + UP * 2.4, "Zihni çöktü", Color(0.9, 0.3, 0.35)))


# ================================================================== 698 Magen: Kyō Tenchi-ten
## Gelen görüntü dik bir düzlemde ters döner; bozulma kaynağına doğru geri yürür
static func magen_kyo_tenchi_ten(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.4)
	var DUR = 6.0
	goz_isik(pj, c, 1.0, DUR, I.KIZIL)
	goz_isik(pj, c, -1.0, DUR, I.KIZIL)
	if c is Player:
		Buffs.add("magen_kyo", DUR, {"_name": "Kyō Tenchi-ten", "_desc": "sana yapılan genjutsu saldırana geri döner"})
	else:
		c.set_meta("kyo_until", Time.get_ticks_msec() + int(DUR * 1000.0))
	var f = A.on(c)
	var uc = c.global_position + f * 9.0
	if t != null and is_instance_valid(t) and t.global_position.distance_to(c.global_position) < 26.0:
		uc = t.global_position
	ayna_yurur(pj, c.global_position + f * 1.1 + UP * 1.25, uc + UP * 1.2)
	Sfx.play("genjutsu", c.global_position, 1.2)


static func ayna_yurur(pj, a: Vector3, b: Vector3) -> void:
	var d = I.dilim(pj, a, 0.02, 1.6, I.KIZIL, 1.0)   # dik düzlem: açılır, görüntüyü ters çevirir
	d.set_instance_shader_parameter("cizgi", 1.0)
	d.set_instance_shader_parameter("ton", 0.45)
	var tw = d.create_tween()
	tw.tween_property(d, "scale", Vector3(1.15, 1.6, 1), 0.14).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_method(func(v: float): d.set_instance_shader_parameter("ayna", v), 0.0, 1.0, 0.26).set_trans(Tween.TRANS_CUBIC)
	tw.tween_interval(0.12)
	tw.tween_property(d, "scale", Vector3(0.03, 1.7, 1), 0.12).set_ease(Tween.EASE_IN)
	tw.tween_callback(d.queue_free)
	var yol = b - a
	var n = 5
	for k in n:   # bozulma adım adım kaynağa yürür
		pj.after(0.50 + k * 0.09, func():
			var p = a + yol * (k + 0.7) / n
			var w = I.dilim(pj, p, 0.85 + k * 0.12, 1.4, I.KIZIL, 0.0)
			w.set_instance_shader_parameter("ton", 0.55)
			w.set_instance_shader_parameter("cizgi", 0.8)
			var wt = w.create_tween()
			wt.tween_method(func(v: float):
				w.set_instance_shader_parameter("ayna", 1.0 - v)
				w.set_instance_shader_parameter("buk", -0.45 * (1.0 - v))
				w.set_instance_shader_parameter("fade", 1.0 - v * v), 0.0, 1.0, 0.34)
			wt.tween_callback(w.queue_free))
	pj.after(0.50 + n * 0.09, func(): I.nokta(pj, b, 0.7, I.KIZIL, 0.02, 0.04, 0.22, {"yildiz": 1.0}))


# ================================================================== 700 Tsukuyomi Mōdo
## Alanda yer ile göğün tonları yer değiştirir; içeride ilerleyen kişinin omzu görünmez bir düzleme takılır, elleri ağır ağır öne açılır
static func tsukuyomi_mode(pj, c: Node3D, _t: Node3D) -> void:
	var R = 14.0
	var dur = 8.0
	c.set_meta("tsuku_modu", Game.now() + dur)   # Modes: sürerken başka mod açılmaz
	pj.busy(c, 0.6)
	MsArts._anim(c, "cast", 1.0)
	goz_isik(pj, c, 1.0, dur, I.KAN)
	goz_isik(pj, c, -1.0, dur, I.KAN)
	Sfx.play("genjutsu", c.global_position, 0.6)
	var ctr = Jutsu._ground(c.global_position)
	dunya(pj, ctr, R, 1.0, dur, 0.5, 0.6)
	var seen = {}
	var st = {"tick": -1.0}
	var wr = weakref(c)
	var say = Node3D.new()
	I.koy(pj, say, ctr)
	var tw = say.create_tween()
	tw.tween_method(func(x: float):
		var n = wr.get_ref()
		if n == null or n.is_dead():
			return
		var el = x * dur
		if el - st["tick"] < 0.5:
			return
		st["tick"] = el
		if "chakra" in n:
			n.chakra = maxf(0.0, float(n.chakra) - 3.0)
		n.hp = maxf(1.0, float(n.hp) - float(n.max_hp) * 0.006)
		for f in MsArts._foes(n, ctr, R):
			var id = f.get_instance_id()
			if not seen.has(id):
				seen[id] = Eyes.genjutsu_land(n, f, false)
				if float(seen[id]) > 0.0:
					Combat.popup_text(MsArts._chest(f) + UP, "Tsukuyomi", Color(1.0, 0.4, 0.45))
			var gmf := float(seen[id])
			if gmf > 0.0:
				if not seen.has(-id):
					seen[-id] = true
					f.apply_status("stun", 3.0 * gmf)
					f.apply_status("fear", 4.0 * gmf)
					_takil(pj, f, 3.0 * gmf)
				f.apply_status("slow", 0.8)
				f.hp = maxf(1.0, float(f.hp) - float(f.max_hp) * 0.02 * gmf)
				if "chakra" in f:
					f.chakra = maxf(0.0, float(f.chakra) - 2.0 * gmf), 0.0, 1.0, dur)
	tw.tween_callback(say.queue_free)


## Görünmez düzlem: omuz hizasında ince dik dilim, değdiği yerde küçük ışık; kollar yavaşça öne açılır
static func _takil(pj, e: Node3D, sn: float) -> void:
	var s = A.bs(e)
	var f = A.on(e)
	var p = e.global_position + f * 0.55 * s + UP * 1.05 * s
	var alt = e.global_position + f * 0.50 * s
	I.serit(pj, sn, 0.05 * s, I.KAN, func(u): return [alt + UP * 0.1, alt + UP * lerpf(0.3, 1.1, smoothstep(0.0, 0.1, u)) * s, alt + UP * lerpf(0.5, 2.1, smoothstep(0.0, 0.1, u)) * s],
		{"sa": func(u, k): return 0.8 * sin(k * PI) * (1.0 - smoothstep(0.85, 1.0, u))})
	I.nokta(pj, p + UP * 0.32 * s, 0.45 * s, I.KAN, 0.02, 0.06, 0.25, {"yildiz": 1.0})
	var m = e.get("model")
	if m != null and is_instance_valid(m) and m.get("overlay") != null:
		var ov = m.overlay
		m.play("idle", 0.15, 0.4)
		var kt = e.create_tween()
		kt.tween_method(func(v: float):
			if is_instance_valid(ov):
				ov.cast_pose = {"arms": [["RightUpperArm", Vector3(-0.35, lerpf(-0.9, -0.25, v), lerpf(0.1, 0.95, v)).normalized()], ["RightLowerArm", Vector3(-0.1, lerpf(-0.6, 0.35, v), lerpf(0.5, 0.95, v)).normalized()],
					["LeftUpperArm", Vector3(0.35, lerpf(-0.9, -0.25, v), lerpf(0.1, 0.95, v)).normalized()], ["LeftLowerArm", Vector3(0.1, lerpf(-0.6, 0.35, v), lerpf(0.5, 0.95, v)).normalized()]],
					"fL": [0.05, 0.05, 0.05, 0.05, 0.1], "fR": [0.05, 0.05, 0.05, 0.05, 0.1], "spine": -8.0 * (1.0 - v) - 4.0, "neck": 0.0, "hips_yaw": 0.0}, 0.0, 1.0, minf(1.3, sn * 0.5)).set_trans(Tween.TRANS_SINE)
		kt.tween_interval(maxf(0.1, sn - 1.5))
		kt.tween_callback(func():
			if is_instance_valid(ov):
				ov.cast_pose = {})


# ================================================================== 707 Mugen Tsukuyomi (mugen_tsukuyomi_fx çağırır)
const AY_SH := """
shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled, fog_disabled;
""" + I.RENK + """
instance uniform float des = 0.0;
varying vec3 lp;
""" + I.GUR + """
void vertex() {
	lp = normalize(VERTEX);
}
void fragment() {
	float a = acos(clamp(-lp.z, -1.0, 1.0));   // desenin merkezi oyuncuya bakan yüz; halkalar ayın eğrisine sarılır
	float f = atan(lp.y, lp.x);
	float n = ivn(lp * 5.0) * 0.6 + ivn(lp * 13.0) * 0.4;
	vec3 col = mix(c1, c2, 0.35 + n * 0.5);
	float hl = 0.0;
	for (int i = 1; i <= 4; i++) {
		float r = float(i) * 0.31;
		hl = max(hl, (1.0 - smoothstep(0.018, 0.034, abs(a - r))) * smoothstep(float(i) * 0.2 - 0.2, float(i) * 0.2, des));
	}
	float tm = 0.0;
	for (int k = 0; k < 9; k++) {
		float sr = float(k / 3 + 1) * 0.31;
		float ta = 6.28318 * float(k % 3) / 3.0 + float(k / 3) * 0.7 + TIME * 0.05;
		float fa = mod(f - ta + 3.14159, 6.28318) - 3.14159;
		vec2 q = vec2(fa * sin(max(a, 0.05)), a - sr);
		float bas = 1.0 - smoothstep(0.050, 0.062, length(q));
		float kuy = 1.0 - smoothstep(0.0, 0.012, abs(q.y - 0.045 + q.x * q.x * 2.2) - 0.030 * (1.0 - clamp(q.x / 0.19, 0.0, 1.0)));
		kuy *= step(0.0, q.x) * step(q.x, 0.19);
		tm = max(tm, max(bas, kuy) * smoothstep(0.55, 0.9, des));
	}
	float bb = 1.0 - smoothstep(0.075, 0.09, a);
	col = mix(col, c0 * 0.8, clamp(max(max(hl, tm), bb * des), 0.0, 1.0));
	float fr = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	col = mix(c2 * 1.25, col, smoothstep(0.0, 0.35, fr));
	ALBEDO = col * 1.25;
}
"""


static func ay(pj, at: Vector3, dur: float) -> Node3D:
	var m = ShaderMaterial.new()
	m.shader = I.cached("sh_ay", func():
		var s = Shader.new()
		s.code = Game.sh(AY_SH)
		return s)
	var P = [Color("2A0E16"), Color("C22B3A"), Color("FFB9A6")]
	for i in 3:
		m.set_shader_parameter("c%d" % i, P[i])
	var kr = SphereMesh.new()
	kr.radius = 75.0
	kr.height = 150.0
	kr.radial_segments = 64
	kr.rings = 40
	var n = I.mi(kr, m)
	I.koy(pj, n, at + Vector3(0, 520, -900))
	n.look_at(at, UP)
	n.scale = Vector3.ONE * 0.4
	I.git(n, "des", 0.0, 1.0, 1.6, 0.5)
	var tw = n.create_tween()
	tw.tween_property(n, "scale", Vector3.ONE * 2.2, 1.4).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_interval(dur - 3.0)
	tw.tween_property(n, "scale", Vector3.ONE * 0.01, 1.6).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.tween_callback(n.queue_free)
	var l = OmniLight3D.new()
	l.light_color = Color(1.0, 0.42, 0.36)
	l.light_energy = 2.5
	l.omni_range = 1400.0
	n.add_child(l)
	return n


## Geniş ışık cepheleri yeryüzünde sırayla ilerler
static func cepheler(pj, at: Vector3) -> void:
	var P = [Color("7A1A28"), Color("F0604E"), Color("FFE3C9")]
	for k in 4:
		pj.after(1.0 + k * 0.55, func():
			I.serit(pj, 2.6, 7.0 - k * 0.6, P, func(u):
				var r = 2.0 + 62.0 * (1.0 - pow(1.0 - u, 1.7))
				var o = []
				for i in 65:
					var a = TAU * i / 64.0
					var p = at + Vector3(cos(a), 0, sin(a)) * r
					p.y = Game.jutsu_floor_at(p).y + 0.12
					o.append(p)
				return o, {"yer": true, "incel": 0.0, "sa": func(u, _s): return 0.85 * smoothstep(0.0, 0.08, u) * (1.0 - smoothstep(0.55, 1.0, u))}))


## Aydınlık zemine karşı koyu kök kıvrımları: yerden çıkar, kişiyi sarmal sararak koza örer
static func koza(pj, e: Node3D, dur: float) -> void:
	var h: float = maxf(1.6, float(e.get("height")) if e.get("height") != null else 1.8)
	var r: float = maxf(0.45, float(e.get("radius")) if e.get("radius") != null else 0.45) + 0.16
	var KOK = [Color("1C1216"), Color("4A2C2C"), Color("C98A74")]
	var kok = Node3D.new()
	var base = e.global_position
	base.y = Game.ayak_yeri(base)
	I.koy(pj, kok, base)
	I.nokta(pj, UP * 0.15, 2.4, [Color("7A1A28"), Color("F0604E"), Color("FFE3C9")], 0.5, maxf(0.5, dur - 2.0), 1.0, {"ana": kok, "a": 0.45})
	for k in 8:
		var a0 = TAU * k / 8.0
		var yn = Vector3(cos(a0), 0, sin(a0))
		var P = [yn * (r + 1.7) - UP * 0.12, yn.rotated(UP, 0.25) * (r + 1.0) + UP * 0.10, yn.rotated(UP, 0.6) * (r + 0.35) + UP * 0.05]
		var R = [0.02, 0.07, 0.11]
		for i in 10:
			var u = (i + 1) / 10.0
			var a = a0 + 0.8 + u * 2.7
			var rr = r * (0.70 + 0.32 * sin(u * PI)) * (1.0 - 0.78 * smoothstep(0.80, 1.0, u))
			P.append(Vector3(cos(a) * rr, u * (h + 0.25), sin(a) * rr))
			R.append(lerpf(0.105, 0.035, u))
		var n = I.mi(I.boru(P, R, 7), I.mat("govde", KOK, {"lif": 1.0}))
		kok.add_child(n)
		I.git(n, "bas", 0.0, 1.0, 1.1, k * 0.05).set_ease(Tween.EASE_OUT)
		var tw = n.create_tween()
		tw.tween_interval(maxf(1.4, dur - 1.0 + k * 0.04))
		tw.tween_method(func(v: float): n.set_instance_shader_parameter("bas", v), 1.0, 0.0, 0.7)
	I.sil(kok, dur + 0.4)
	var w: WeakRef = weakref(e)
	var tm := Timer.new()
	tm.wait_time = 0.2
	tm.autostart = true
	kok.add_child(tm)
	tm.timeout.connect(func():
		var x = w.get_ref()
		if x != null and is_instance_valid(x) and not x.is_dead():
			var p: Vector3 = x.global_position
			p.y = Game.ayak_yeri(p)
			kok.global_position = p)
