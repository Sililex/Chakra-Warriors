extends RefCounted
## Kendi tasarımımız iki ahşap tekniği (kart 456 / 464, klan 506 / 514):
##  ev()  : dört köşe direği birlikte çıkar, duvar tahtaları aralarında sırayla yükselir, çatının iki kanadı saçaktan dönüp mahyada
##          kapanır. Tek kat, dik çatı; kapı boşluğu -Z'de. Çarpışma görselin kendi duvar ve çatı levhalarıdır.
##  mizrak(): el önünden uzayan dal; kabuk uçta geriye kıvrılıp soyulur, içinden açık renkli öz sivrilerek devam eder.
const ML = preload("res://scripts/combat/fx/lib/mokuton_lib.gd")
const W := 7.0
const D := 5.0
const H := 3.3
const MAHYA := 5.9
const SACAK := 0.95
const KOYU := Color(0.29, 0.196, 0.259)
const ORTA := Color(0.596, 0.408, 0.263)
const ACIK := Color(0.776, 0.643, 0.427)

static var _c := {}


static func _tahta(g, a: Vector3, b: Vector3, en: float, kal: float, yuz: Vector3, sd: float, ton: Color, s0 := 0.0) -> void:
	# yassı yontma tahta: geniş yüzü yuz'a bakar, boyunca hafif eğri
	var orta: Vector3 = a.lerp(b, 0.5) + yuz * sin(sd * 3.7) * 0.03
	ML.tube(g, [a, orta, b], [0.7071, 0.7071 * (1.0 + 0.05 * sin(sd * 5.1)), 0.7071], {"sides": 4, "hard": true, "a0": PI * 0.25, "sx": kal, "sy": en,
		"nfn": func(_i, _p, _t): return yuz, "cap_end": true, "cap_start": true, "tint": ton, "seed": sd, "s0": s0})


static func _direk_mesh() -> ArrayMesh:
	if _c.has("direk"):
		return _c["direk"]
	var g = ML.Geo.new()
	for k in 4:
		var x: float = (W * 0.5) * (1.0 if k % 2 == 0 else -1.0)
		var z: float = (D * 0.5) * (1.0 if k < 2 else -1.0)
		var dis := Vector3(signf(x), 0, signf(z)).normalized()
		var pts: Array = []
		var rr: Array = []
		for i in 9:
			var t := i / 8.0
			pts.append(Vector3(x, -0.3 + t * (H + 0.45), z) + dis * (0.42 * pow(1.0 - t, 3.0) + 0.10 * sin(t * PI)))
			rr.append(0.24 + 0.17 * pow(1.0 - t, 3.0) + 0.05 * pow(t, 5.0))
		ML.tube(g, pts, rr, {"sides": 9, "gnarl": 0.11, "seed": k * 2.3, "cap_end": true})
		for r in 3:   # direk kökü toprağa yayılır
			var a := atan2(dis.z, dis.x) + (r - 1) * 0.85
			var y := Vector3(cos(a), 0, sin(a))
			var q0 := Vector3(x, 0.5, z) + dis * 0.3
			ML.tube(g, ML.bez(q0, q0 + y * 0.55 - Vector3.UP * 0.12, q0 + y * 1.25 - Vector3.UP * 0.62, 5), [0.2, 0.17, 0.13, 0.09, 0.03], {"sides": 6, "seed": r + k * 4.0, "cap_end": true})
	_c["direk"] = g.build()
	return _c["direk"]


static func _duvar_mesh() -> ArrayMesh:
	if _c.has("duvar"):
		return _c["duvar"]
	var g = ML.Geo.new()
	var rng := RandomNumberGenerator.new()
	rng.seed = 41
	var tonlar := [Color(1, 1, 1), Color(0.86, 0.82, 0.8), Color(1.1, 1.06, 1.0), Color(0.94, 0.9, 0.86)]
	var n := 0
	for z in [D * 0.5, -D * 0.5]:
		var adet := 13
		for i in adet:
			var x: float = lerpf(-W * 0.5 + 0.42, W * 0.5 - 0.42, i / float(adet - 1))
			if z < 0.0 and absf(x) < 1.05:
				continue   # kapı boşluğu
			n += 1
			_tahta(g, Vector3(x, -0.15, z), Vector3(x, H - rng.randf_range(0.0, 0.05), z), 0.53, 0.13, Vector3(0, 0, signf(z)), n * 1.3, tonlar[n % 4], (n % 3) * -0.35)
	for x in [W * 0.5, -W * 0.5]:
		for i in 9:
			var z2: float = lerpf(-D * 0.5 + 0.42, D * 0.5 - 0.42, i / 8.0)
			n += 1
			_tahta(g, Vector3(x, -0.15, z2), Vector3(x, H - rng.randf_range(0.0, 0.05), z2), 0.54, 0.13, Vector3(signf(x), 0, 0), n * 1.3, tonlar[n % 4], (n % 3) * -0.35)
	# yatay kuşaklar, kapı söveleri ve eğri kapı üstü dalı
	for y in [0.35, H - 0.25]:
		for sg in [-1.0, 1.0]:
			_tahta(g, Vector3(sg * (W * 0.5 + 0.10), y, -D * 0.5), Vector3(sg * (W * 0.5 + 0.10), y, D * 0.5), 0.24, 0.12, Vector3(sg, 0, 0), y * 7.0 + sg, Color(0.62, 0.56, 0.56))
			if sg > 0.0 or y > 1.0:
				_tahta(g, Vector3(-W * 0.5, y, sg * (D * 0.5 + 0.10)), Vector3(W * 0.5, y, sg * (D * 0.5 + 0.10)), 0.24, 0.12, Vector3(0, 0, sg), y * 5.0 + sg, Color(0.62, 0.56, 0.56))
	for sg in [-1.0, 1.0]:
		ML.tube(g, [Vector3(sg * 1.08, -0.2, -D * 0.5 - 0.08), Vector3(sg * 1.02, 1.2, -D * 0.5 - 0.12), Vector3(sg * 1.1, 2.45, -D * 0.5 - 0.1)], [0.17, 0.13, 0.12], {"sides": 7, "gnarl": 0.12, "seed": 3.0 + sg, "tint": Color(0.7, 0.62, 0.6)})
	ML.tube(g, ML.bez(Vector3(-1.45, 2.36, -D * 0.5 - 0.13), Vector3(0, 2.95, -D * 0.5 - 0.2), Vector3(1.5, 2.34, -D * 0.5 - 0.13), 9), [0.05, 0.1, 0.13, 0.15, 0.15, 0.15, 0.13, 0.1, 0.05], {"sides": 7, "gnarl": 0.12, "seed": 8.0, "tint": Color(0.7, 0.62, 0.6)})
	# üçgen alın: mahyaya kadar daralan tahtalar
	for sg in [-1.0, 1.0]:
		for i in 9:
			var z3: float = lerpf(-D * 0.5 + 0.35, D * 0.5 - 0.35, i / 8.0)
			var ust: float = H + (MAHYA - H) * (1.0 - absf(z3) / (D * 0.5)) - 0.16
			n += 1
			_tahta(g, Vector3(sg * (W * 0.5 - 0.02), H - 0.1, z3), Vector3(sg * (W * 0.5 - 0.02), ust, z3), 0.54, 0.11, Vector3(sg, 0, 0), n * 1.3, tonlar[n % 4], H)
	_c["duvar"] = g.build()
	return _c["duvar"]


## Çatı kanadı: menteşesi saçakta (orijin), +Z mahyaya doğru uzanır; üst üste binen uzun ahşap padavralar + üç mertek
static func _kanat_mesh(L: float) -> ArrayMesh:
	if _c.has("kanat"):
		return _c["kanat"]
	var g = ML.Geo.new()
	var rng := RandomNumberGenerator.new()
	rng.seed = 97
	var X := W * 0.5 + 0.8
	var sira := 6
	for s in sira:
		var z0: float = -SACAK + (L + SACAK) * s / float(sira)
		var z1: float = z0 + (L + SACAK) / float(sira) + 0.22
		var x := -X
		var j := 0
		while x < X - 0.05:
			var en: float = minf(rng.randf_range(0.55, 0.95), X - x)
			var kis: float = rng.randf_range(-0.14, 0.05) if s > 0 else rng.randf_range(-0.22, 0.08)
			var tn: float = rng.randf_range(0.62, 0.92)
			_tahta(g, Vector3(x + en * 0.5, 0.13 + 0.0, z0 + kis), Vector3(x + en * 0.5, 0.03, minf(z1, L + 0.05)), en - 0.03, 0.09, Vector3.UP, s * 5.0 + j, Color(tn, tn * 0.93, tn * 0.95))
			x += en
			j += 1
	for k in 4:
		var mx: float = lerpf(-X + 0.25, X - 0.25, k / 3.0)
		_tahta(g, Vector3(mx, -0.09, -SACAK - 0.15), Vector3(mx, -0.09, L), 0.18, 0.16, Vector3.UP, 60.0 + k, Color(0.6, 0.53, 0.54))
	_c["kanat"] = g.build()
	return _c["kanat"]


static func _mahya_mesh() -> ArrayMesh:
	if _c.has("mahya"):
		return _c["mahya"]
	var g = ML.Geo.new()
	var X := W * 0.5 + 1.05
	var pts: Array = []
	var rr: Array = []
	for i in 11:
		var t := i / 10.0
		var x := lerpf(-X, X, t)
		pts.append(Vector3(x, 0.05 + 0.42 * pow(absf(t * 2.0 - 1.0), 3.0), 0))
		rr.append(0.23 - 0.13 * pow(absf(t * 2.0 - 1.0), 4.0))
	ML.tube(g, pts, rr, {"sides": 9, "gnarl": 0.12, "seed": 4.4, "cap_end": true, "cap_start": true, "tint": Color(0.66, 0.58, 0.58)})
	_c["mahya"] = g.build()
	return _c["mahya"]


static func ev(pj: Node, at: Vector3, yaw: float, dur: float) -> Node3D:
	var root := Node3D.new()
	ML.put(pj, root, at)
	root.rotation.y = yaw
	var son := dur + 1.0
	var o := {"parent": root, "soft": false, "shadow": true, "ow": 0.03, "body": ORTA, "nf": 1.2, "taper": 0.25}
	var dk = ML.inst(pj, _direk_mesh(), Vector3.ZERO, o)
	ML.life(dk, H + 0.7, 0.30, dur + 0.35, 0.5, 0.0, {"taper": 0.25})
	var dv = ML.inst(pj, _duvar_mesh(), Vector3.ZERO, o)
	ML.life(dv, MAHYA + 0.8, 0.42, dur + 0.05, 0.35, 0.22, {"taper": 0.25})
	var yuk := MAHYA - H
	var L := Vector2(D * 0.5, yuk).length()
	var egim := atan2(yuk, D * 0.5)
	for sg in [-1.0, 1.0]:
		var men := Node3D.new()   # saçaktaki menteşe
		root.add_child(men)
		men.position = Vector3(0, H, -sg * D * 0.5)
		men.rotation.y = 0.0 if sg > 0.0 else PI
		var kol := Node3D.new()
		men.add_child(kol)
		var ko = ML.inst(pj, _kanat_mesh(L), Vector3.ZERO, {"parent": kol, "soft": false, "shadow": true, "ow": 0.03, "body": ORTA.lerp(KOYU, 0.45), "nf": 1.2, "grow": 100000.0})
		ko.scale = Vector3(1, 1, 0.02)
		kol.rotation.x = -PI * 0.5 - 0.75   # dışa açık kanat
		kol.visible = false
		var tw := kol.create_tween()
		tw.tween_interval(0.42)
		tw.tween_callback(func(): kol.visible = true)
		tw.tween_property(ko, "scale", Vector3.ONE, 0.2).set_ease(Tween.EASE_OUT)
		tw.tween_property(kol, "rotation:x", -egim, 0.26).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		tw.tween_property(kol, "rotation:x", -egim - 0.07, 0.07).set_ease(Tween.EASE_OUT)
		tw.tween_property(kol, "rotation:x", -egim, 0.08).set_ease(Tween.EASE_IN)
		tw.tween_interval(maxf(dur - 0.75, 0.1))
		tw.tween_property(kol, "rotation:x", -PI * 0.5 - 0.75, 0.28).set_ease(Tween.EASE_IN)
		tw.tween_property(ko, "scale", Vector3(1, 1, 0.02), 0.14)
		tw.tween_callback(men.queue_free)
	var mh = ML.inst(pj, _mahya_mesh(), Vector3(0, MAHYA + 0.1, 0), {"parent": root, "soft": false, "shadow": true, "ow": 0.03, "body": KOYU.lerp(ORTA, 0.35), "nf": 1.2})
	mh.scale = Vector3(0.02, 0.4, 0.4)
	mh.visible = false
	var tm: Tween = mh.create_tween()
	tm.tween_interval(0.88)
	tm.tween_callback(func():
		mh.visible = true
		ML.chips(pj, root.to_global(Vector3(0, MAHYA + 0.2, 0)), 14, 4.5, {"size": 0.2}))   # kanatlar mahyada çarpışır
	tm.tween_property(mh, "scale", Vector3.ONE, 0.16).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tm.tween_interval(maxf(dur - 0.45, 0.1))
	tm.tween_property(mh, "scale", Vector3(0.02, 0.4, 0.4), 0.14)
	tm.tween_callback(mh.queue_free)
	# çarpışma: duvar levhaları + iki eğik çatı levhası
	var sb := StaticBody3D.new()
	var on := (W * 0.5 - 1.08)
	var kutular := [[Vector3(0, H * 0.5, D * 0.5), Vector3(W, H, 0.2), 0.0], [Vector3(W * 0.5, H * 0.5, 0), Vector3(0.2, H, D), 0.0], [Vector3(-W * 0.5, H * 0.5, 0), Vector3(0.2, H, D), 0.0],
		[Vector3(1.08 + on * 0.5, H * 0.5, -D * 0.5), Vector3(on, H, 0.2), 0.0], [Vector3(-1.08 - on * 0.5, H * 0.5, -D * 0.5), Vector3(on, H, 0.2), 0.0],
		[Vector3(0, H - 0.4, -D * 0.5), Vector3(2.2, 0.8, 0.2), 0.0]]
	for sg in [-1.0, 1.0]:
		var bo := L + SACAK
		var ort := (L - SACAK) * 0.5
		kutular.append([Vector3(0, H + sin(egim) * ort, -sg * (D * 0.5 - cos(egim) * ort)), Vector3(W + 1.6, 0.2, bo), -sg * egim])
	for k in kutular:
		var cs := CollisionShape3D.new()
		var sh := BoxShape3D.new()
		sh.size = k[1]
		cs.shape = sh
		cs.position = k[0]
		cs.rotation.x = k[2]
		sb.add_child(cs)
	root.add_child(sb)
	sb.process_mode = Node.PROCESS_MODE_INHERIT
	ML.kill(pj, dur + 0.55, sb)
	ML.kill(pj, son + 0.5, root)
	var w: Vector3 = root.global_position
	for k in 4:
		var kp := root.to_global(Vector3(W * 0.5 * (1.0 if k % 2 == 0 else -1.0), 0.1, D * 0.5 * (1.0 if k < 2 else -1.0)))
		var sc: Color = ML.soil_col(kp)
		ML.chips(pj, kp, 9, 5.0, {"col": sc, "col2": sc.lightened(0.2), "size": 0.28})
		ML.scar(pj, kp, 1.5, dur, {"lines": 6.0, "pit": 0.3})
	ML.dust_ring(pj, w, 4.6, 7, 0.9, 0.7)
	return root


## Kabuğu uçta soyulan dal mızrağı. from → end; dur: açık kalma süresi
static func mizrak(pj: Node, from: Vector3, end: Vector3, r: float, dur: float) -> void:
	var L := from.distance_to(end)
	if L < 0.5:
		return
	var z := (end - from) / L
	var x := (z.cross(Vector3.UP) if absf(z.y) < 0.95 else Vector3.RIGHT).normalized()
	var y := x.cross(z).normalized()
	var ph := randf() * TAU
	var yay := randf_range(0.25, 0.6)
	var yol := func(t: float) -> Vector3:   # hafif burulan yol
		return from + z * L * t + (x * cos(ph + t * 3.4) + y * sin(ph + t * 3.4)) * sin(t * PI) * yay
	var kes := 0.72   # kabuğun bittiği yer
	var g = ML.Geo.new()
	var pts: Array = []
	var rr: Array = []
	for i in 12:
		var t := kes * i / 11.0
		pts.append(yol.call(t) - from)
		rr.append(r * (0.85 + 0.35 * sin(minf(t * 2.2, 1.0) * PI * 0.5)) * (1.0 - 0.25 * t))
	var s1: float = ML.tube(g, pts, rr, {"sides": 9, "gnarl": 0.12, "seed": ph, "cap_end": true, "cap_start": true})
	for k in 3:   # yan sürgünler
		var i0 := 3 + k * 3
		var q: Vector3 = pts[i0]
		var yn := (x * cos(ph + k * 2.4) + y * sin(ph + k * 2.4))
		ML.tube(g, ML.bez(q, q + yn * r * 2.6 + z * r * 2.0, q + yn * r * 3.6 + z * r * 7.0, 5), [r * 0.45, r * 0.38, r * 0.28, r * 0.16, r * 0.03], {"sides": 6, "seed": k * 3.0, "s0": s1 * i0 / 11.0, "cap_end": true})
	var kab = ML.inst(pj, g.build(), from, {"soft": false, "shadow": true, "ow": 0.02, "body": ORTA, "nf": 1.2, "taper": 0.9})
	ML.life(kab, s1, 0.13, dur + 0.08, 0.3, 0.0, {"taper": 0.9})
	# öz: açık renkli, sivri; kabuğun içinden sonra uzar
	var go = ML.Geo.new()
	var op: Array = []
	var orr: Array = []
	for i in 9:
		var u := i / 8.0
		op.append(yol.call(lerpf(kes - 0.1, 1.0, u)) - from)
		orr.append(r * 0.72 * pow(1.0 - u, 0.7) + 0.004)
	var s2: float = ML.tube(go, op, orr, {"sides": 7, "gnarl": 0.05, "seed": ph + 2.0, "cap_end": false})
	var oz = ML.inst(pj, go.build(), from, {"soft": false, "shadow": true, "ow": 0.016, "body": ACIK.lightened(0.18), "nf": 1.2, "taper": 0.5})
	ML.life(oz, s2, 0.10, dur - 0.05, 0.22, 0.11, {"taper": 0.5})
	# soyulan kabuk dilleri: uçta geriye kıvrılır
	var uc: Vector3 = yol.call(kes)
	var zu: Vector3 = (yol.call(kes + 0.02) - yol.call(kes - 0.02)).normalized()
	var gd = ML.Geo.new()
	for k in 6:
		var a := TAU * k / 6.0 + ph
		var yn := (x * cos(a) + y * sin(a))
		yn = (yn - zu * yn.dot(zu)).normalized()
		var bo := r * randf_range(3.2, 5.0)
		var yy := yn
		ML.tube(gd, ML.bez(yn * r * 0.72 - zu * r, yn * r * 1.2 + zu * bo * 0.62, yn * (r + bo * 0.62) - zu * bo * 0.35, 7), [r * 0.55, r * 0.56, r * 0.52, r * 0.45, r * 0.34, r * 0.2, r * 0.03],
			{"sides": 5, "sx": 0.28, "sy": 1.0, "gnarl": 0.05, "seed": k * 1.9, "cap_end": false, "nfn": func(_i, _p, _t): return yy})
	var dil = ML.inst(pj, gd.build(), uc, {"soft": false, "shadow": true, "ow": 0.016, "body": ORTA.lerp(KOYU, 0.25), "nf": 1.2, "taper": 0.3})
	ML.life(dil, r * 8.0, 0.16, dur - 0.05, 0.2, 0.12, {"taper": 0.3})
	pj.get_tree().create_timer(0.13).timeout.connect(func():
		ML.chips(pj, uc, 6, 4.0, {"size": 0.14}))
