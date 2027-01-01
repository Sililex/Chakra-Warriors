class_name YuhiV2
## Yūhi genjutsuları (klan 365-366): gül yaprağı ve fasulye sarmaşığı. Ön kat yavaşça açılırken arka kat ters yöne kayar;
## gerçek silüet ikisinin arasında kaybolur. Oynanış sayıları eskisiyle aynı.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const Y = preload("res://scripts/combat/fx/yang_v2.gd")
const J = preload("res://scripts/combat/fx/jugo_v2.gd")
const J3 = preload("res://scripts/combat/fx/jugo_v3.gd")
const LG = preload("res://scripts/combat/style_legs.gd")
const UP := Vector3.UP
const PAL := [Color("3A384D"), Color("9D5067"), Color("F0B5BA")]
const ARKA := [Color("2A2839"), Color("5A3F58"), Color("9D5067")]
const IPLIK := [Color("3A2C30"), Color("8A6A5C"), Color("D8BBA0")]
const SAP := [Color("2C2B3E"), Color("6A4258"), Color("C98491")]
const YUHI := Color(1.0, 0.7, 0.8)

## Sarmaşık yüzeyi: COLOR.r boyalı ton, COLOR.a 0 dış kabuk / .5 iç zar / 1 dane
const BITKI_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque;
""" + I.RENK + """
instance uniform float fade = 1.0;
varying vec3 wn;
varying vec3 lp;
varying vec4 vc;
""" + I.GUR + """
void vertex() { lp = VERTEX; wn = (MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz; vc = COLOR; }
void fragment() {
	vec3 w = normalize(wn) * (FRONT_FACING ? 1.0 : -1.0);
	float is = clamp(w.y * 0.45 + 0.55 + 0.2 * dot(w, normalize(vec3(0.5, 0.0, 0.6))), 0.0, 1.0);
	float n = ivn(lp * vec3(16.0, 5.0, 16.0)) * 0.6 + ivn(lp * 34.0) * 0.4;
	float t = vc.r * 0.62 + is * 0.42 + (n - 0.5) * 0.12;
	vec3 c = mix(c0, c1, smoothstep(0.22, 0.62, t));
	c = mix(c, c2, smoothstep(0.66, 1.0, t));
	if (vc.a > 0.25 && vc.a < 0.75) { c = mix(c1, c2 * 1.08, smoothstep(0.35, 0.85, t)); }   // iç zar açık ve kadifemsi
	if (vc.a > 0.75) { c = mix(c1 * 0.8, c2 * 1.15, smoothstep(0.45, 0.95, t)); }
	if (n > fade * 1.25) { discard; }
	ALBEDO = c;
}
"""


static func _model(ad: String) -> Mesh:
	return I.cached("yuh_" + ad, func():
		var n: Node = (load("res://assets/fx_bl/yuhi/bakla.glb") as PackedScene).instantiate()
		var g: MeshInstance3D = n.find_child(ad, true, false)
		var q: Mesh = g.mesh
		n.free()
		return q)


static func _m() -> ShaderMaterial:
	return I.cached("yuhm_bitki", func(): return Y._mal(BITKI_SH, "yuh_bitki", PAL))


static func _ses(p: Vector3, pi_ := 1.0) -> void:   # yaprak hışırtısı ve iki yankısı
	Sfx.play("th_leaves", p, pi_)
	for k in 2:
		Game.get_tree().create_timer(0.17 * (k + 1)).timeout.connect(func(): Sfx.play("th_leaves", p, pi_ * (0.86 - 0.12 * k), 0.55 - 0.22 * k))


## Aynı parçadan n tane; fn(i, el) -> Transform3D
static func _dizi(pj, mesh: Mesh, n: int, dur: float, fn: Callable) -> MultiMeshInstance3D:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = mesh
	mm.instance_count = n
	var x := MultiMeshInstance3D.new()
	x.multimesh = mm
	x.material_override = _m()
	x.extra_cull_margin = 40.0
	I.koy(pj, x, Vector3.ZERO)
	var g := func(u: float):
		for i in n:
			mm.set_instance_transform(i, fn.call(i, u * dur))
	g.call(0.0)
	var tw := x.create_tween()
	tw.tween_method(g, 0.0, 1.0, dur)
	tw.tween_callback(x.queue_free)
	return x


## Bedenin yüzeyinden n nokta: [yer, dışa yön]; silüeti yaprakla örtmek için
static func _yuzey(pj, c: Node3D, n: int) -> Array:
	var kop: Node3D = I.kopya(pj, c, PAL)
	var V := []
	var N := []
	for e in kop.get_children():
		if not e is MeshInstance3D or e.mesh == null:
			continue
		var gt: Transform3D = e.global_transform
		for s in e.mesh.get_surface_count():
			var a: Array = e.mesh.surface_get_arrays(s)
			var vv: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
			var nn = a[Mesh.ARRAY_NORMAL]
			var ad := maxi(1, vv.size() / 700)
			for i in range(0, vv.size(), ad):
				V.append(gt * vv[i])
				N.append((gt.basis * (nn[i] as Vector3)).normalized() if nn != null and nn.size() > i else UP)
	kop.queue_free()
	var o := []
	if V.is_empty():
		for i in n:
			var a := randf() * TAU
			o.append([c.global_position + Vector3(cos(a) * 0.22, randf() * 1.7, sin(a) * 0.22), Vector3(cos(a), 0, sin(a))])
		return o
	# boy boyunca eşit dağılsın: yüzdeki sık köşeler yaprakları yutmasın
	var K := {}
	for i in V.size():
		var h := int(((V[i] as Vector3).y - c.global_position.y) * 9.0)
		if not K.has(h):
			K[h] = []
		K[h].append(i)
	var A := K.keys()
	for i in n:
		var L: Array = K[A[i % A.size()]]
		var j: int = L[randi() % L.size()]
		o.append([V[j], N[j]])
	return o


# ------------------------------------------------------------------ 365 Hanabira Nogare
static func yuhi_hanabira(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 18.0)
	pj.busy(c, 0.5)
	var trapped: bool = c.has_method("has_status") and (c.has_status("stun") or c.has_status("bind") or c.has_status("sleep"))
	var p0: Vector3 = c.global_position
	if trapped:
		for k in ["stun", "bind", "sleep"]:
			c.statuses.erase(k)
		Combat.popup_text(c.global_position + UP * 2.6, "Yapraklara dağıldı!", YUHI)
	const N := 230
	var S := _yuzey(pj, c, N)
	_ip(pj, p0, pj.body_scale(c), 1.0 if trapped else 0.0)
	var m = c.get("model")
	if m:
		m.visible = false
	var kc := [c]
	var kt := [tt]
	var f0: Vector3 = c.face_dir() if c.has_method("face_dir") else Vector3.FORWARD
	var son := [tt.global_position if tt != null else p0, tt.face_dir() if tt != null and tt.has_method("face_dir") else f0]
	var hed := func() -> Vector3:
		var x = VFX.canli(kt)
		if x != null:
			son[0] = x.global_position
			if x.has_method("face_dir"):
				son[1] = x.face_dir()
		return son[0]
	var R := []
	for i in N:
		R.append([randf(), randf_range(-1.0, 1.0), randf() * TAU, randf_range(0.75, 1.3)])
	var var_ := tt != null
	for kat in 2:   # 0 ön kat (açık, büyük), 1 arka kat (koyu): birbirine ters kayar
		var yon := 1.0 if kat == 0 else -1.0
		I.suru(pj, I.yaprak_mesh(), PAL if kat == 0 else ARKA, N / 2, 1.75, func(q: int, u: float) -> Array:
			var i := q * 2 + kat
			var el := u * 1.75
			var r: Array = R[i]
			var s: Array = S[i]
			var p: Vector3 = s[0]
			var nn: Vector3 = s[1]
			var h := clampf((p.y - p0.y) / 1.8, 0.0, 1.0)
			var ay := 0.04 + 0.20 * (1.0 - h) + 0.10 * float(r[0])   # tek tek kopar: önce baş, en son ayaklar
			var e := el - ay
			var b := 0.125 * float(r[3]) * (1.0 if kat == 0 else 0.86)
			var ust := (UP - nn * UP.dot(nn))
			ust = ust.normalized() if ust.length() > 0.1 else f0
			var duz := Basis(ust.cross(nn).normalized(), -ust, nn)   # pul gibi üst üste binmiş duruş
			if e <= 0.0:
				var ac := smoothstep(0.0, 0.05, el + 0.03)
				return [Transform3D(duz * Basis.from_scale(Vector3.ONE * b * (0.8 + 0.4 * ac)), p + nn * (0.012 + 0.02 * kat)), float(r[0]) * 0.5, 1.0]
			var sag := f0.cross(UP) * yon
			var T: Vector3 = hed.call()
			var tk: Vector3 = p + (nn * 0.35 + sag * 0.55) * minf(e, 0.4) * 1.6 + UP * (0.25 * sin(minf(e, 0.5) * 6.0) - 0.25 * e * e)
			var P := tk
			if var_:
				# akın: hedefin çevresinde yarım tur sarar, arkasında yeniden beden olur
				var g := smoothstep(0.02, 0.42, e)
				var a0 := atan2(p0.z - T.z, p0.x - T.x)
				var a := a0 + yon * lerpf(0.0, PI, smoothstep(0.30, 0.72, e)) + float(r[1]) * 0.35
				var cev := T + Vector3(cos(a), 0, sin(a)) * (0.75 + 0.35 * float(r[0])) + UP * (0.25 + 1.5 * h + 0.12 * sin(el * 7.0 + float(r[2])))
				var yol := UP * sin(g * PI) * (0.35 + 0.5 * float(r[0])) + sag * sin(g * PI) * 0.7
				P = tk.lerp(cev, g) + yol
				if i % 5 < 2:   # yaprakların bir kısmı hedefte kalıp üstüne konar
					P = P.lerp(T + Vector3(cos(float(r[2]) + el), 0, sin(float(r[2]) + el)) * 0.30 + UP * (0.3 + 1.4 * h), smoothstep(0.42, 0.65, e))
				else:
					var ark: Vector3 = T - (son[1] as Vector3) * 1.2
					P = P.lerp(ark + (p - p0).rotated(UP, PI * 0.5) * 1.05, smoothstep(0.50, 0.72, e) * (1.0 - smoothstep(0.80, 1.1, e)))
			P -= UP * 0.7 * pow(maxf(0.0, e - 0.85), 1.5)
			var don := Basis(Vector3(cos(float(r[2])), 0.4, sin(float(r[2]))).normalized(), e * (3.0 + 2.5 * float(r[0])) * yon + 0.6 * sin(e * 5.0))
			var bb := duz.slerp((don * duz).orthonormalized(), clampf(e * 5.0, 0.0, 1.0))
			return [Transform3D(bb * Basis.from_scale(Vector3.ONE * b), P), float(r[0]) * 0.6 + 0.15 * sin(e * 9.0 + float(r[2])), 1.0 - smoothstep(0.95 + 0.25 * float(r[0]), 1.30 + 0.25 * float(r[0]), e)])
	if tt == null:
		pj.after(0.6, func():
			if is_instance_valid(c) and c.get("model"):
				c.model.visible = true)
		_ses(p0, 1.1)
		return
	pj.after(0.6, func():
		var x = VFX.canli(kt)
		if x != null and pj.live(x) and pj.live(c):
			var gm = Eyes.genjutsu_land(c, x, false)
			if gm > 0.0:
				pj.st(x, "bind", 3.0 * gm)
				_sersem(pj, x, 3.5)
				if x.has_method("lose_target"):
					x.lose_target(3.0)
				x.take_hit(pj.inf(c, "yuhi_hanabira", 0.6, {"knock": 0.0, "launch": 0.0, "kind": "light", "pierce_guard": true}))
			c.global_position = pj.gp(x.global_position - (x.face_dir() if x.has_method("face_dir") else Vector3.FORWARD) * 1.2)
			if c.has_method("face_to"):
				c.face_to(x.global_position)
			var sak := {"RightUpperArm": Vector3(-0.25, -0.55, 0.75), "RightLowerArm": Vector3(0.35, 0.65, 0.65)}
			J.poz(pj, c, 0.85, 0.2, [J.K(0.0, 0.55, 24, 20, sak, J.G_L, LG.SHIFT), J.K(0.35, 0.42, 14, 8, sak, J.V_L, LG.STEPIN), J.K(0.85, 0.15, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
			_ses(x.global_position, 0.9)
		if is_instance_valid(c) and c.get("model"):
			c.model.visible = true)
	Sfx.play("genjutsu", c.global_position, 1.2)
	_ses(p0, 1.15)


## Boşta kalan ip: silüetin çevresinde bir an gergin durur, sonra gevşeyip yere yığılır. gorun 0 ise bağ yokmuş, ip çizilmez
static func _ip(pj, p: Vector3, bs: float, gorun: float) -> void:
	if gorun <= 0.0:
		return
	var g: Vector3 = pj.gp(p)
	var f := randf() * TAU
	J3.hortum(pj, 2.6, func(el: float) -> Array:
		var d := clampf((el - 0.14) / 0.42, 0.0, 1.0)
		var o := []
		for i in 76:
			var s := i / 75.0
			var a := f + s * TAU * 3.0
			var dus := clampf(d * 1.6 - (1.0 - s) * 0.5, 0.0, 1.0)
			dus *= dus
			var r := lerpf(0.25, 0.36 + 0.10 * sin(a * 0.7 + 1.0) + 0.06 * sin(a * 2.3), dus) * bs
			if s < 0.05 or s > 0.95:
				r *= 1.0 + 1.6 * dus * absf(s - 0.5) * 0.9
			var y := lerpf(p.y + (0.78 + 0.52 * s) * bs, g.y + 0.035 + 0.025 * sin(a * 1.5) * sin(a * 1.5), dus)
			o.append(Vector3(p.x + cos(a) * r, y + 0.05 * sin(a * 2.0) * dus * (1.0 - d), p.z + sin(a) * r * lerpf(0.8, 1.0, dus)))
		return o, func(_s: float): return 0.024 * bs, func(_el: float, s: float): return 0.22 + 0.22 * sin(s * 260.0),
		func(el: float): return 1.0 - smoothstep(2.0, 2.55, el), IPLIK)
	pj.after(0.42, func(): Sfx.play("throw", g, 0.6, 0.4))


## Aklı dağılan hedef: başının çevresinde iki kat yaprak ters yönlerde süzülür
static func _sersem(pj, e: Node3D, dur: float) -> void:
	var ke := [e]
	var son := [e.global_position]
	var h: float = I.boy(e)
	var bs: float = pj.body_scale(e)
	for kat in 2:
		var n := 7 if kat == 0 else 5
		var yon := 1.0 if kat == 0 else -1.0
		I.suru(pj, I.yaprak_mesh(), PAL if kat == 0 else ARKA, n, dur, func(i: int, u: float) -> Array:
			var x = VFX.canli(ke)
			if x != null:
				son[0] = x.global_position
			var el := u * dur
			var a := i * TAU / n + yon * el * (1.1 if kat == 0 else 0.8) + 0.5 * sin(i * 2.1)
			var r := (0.36 + 0.07 * sin(i * 3.7 + el) + 0.08 * kat) * bs
			var p: Vector3 = (son[0] as Vector3) + Vector3(cos(a) * r, h * 0.93 + 0.10 * sin(el * 1.7 + i * 1.9) * bs - 0.10 * kat, sin(a) * r)
			var tn := Vector3(-sin(a), 0.25 * sin(el * 2.0 + i), cos(a)) * yon
			return [Transform3D(J._yon(tn, Vector3(cos(a), 0.6, sin(a))) * Basis.from_scale(Vector3.ONE * 0.13 * bs), p), 0.4 + 0.3 * sin(i * 1.3), smoothstep(0.0, 0.08, u) * (1.0 - smoothstep(0.88, 1.0, u)) * (1.0 if x != null else 0.0)])


# ------------------------------------------------------------------ 366 Ingen Shibari
static func yuhi_sarmasik(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 22.0)
	pj.busy(c, 0.8)
	if tt == null:
		return
	var gm = Eyes.genjutsu_land(c, tt, true)
	if gm <= 0.0:
		return
	# kullanıcı: silüeti iki kat yaprakta ters yönlere kayıp silinir
	var p0: Vector3 = c.global_position
	var S := _yuzey(pj, c, 90)
	var f0: Vector3 = c.face_dir()
	for kat in 2:
		var yon := 1.0 if kat == 0 else -1.0
		I.suru(pj, I.yaprak_mesh(), PAL if kat == 0 else ARKA, 45, 0.75, func(q: int, u: float) -> Array:
			var s: Array = S[q * 2 + kat]
			var nn: Vector3 = s[1]
			var e := maxf(0.0, u * 0.75 - 0.12 * float(q % 7) / 7.0)
			var p: Vector3 = (s[0] as Vector3) + f0.cross(UP) * yon * (0.9 * e + 1.6 * e * e) + nn * e * 0.4 - UP * 0.5 * e * e
			return [Transform3D(J._yon(UP.rotated(f0, yon * e * 4.0), nn + UP * 0.01) * Basis.from_scale(Vector3.ONE * 0.15), p), 0.3 + 0.3 * sin(q * 1.7), 1.0 - smoothstep(0.45, 0.72, e)])
	var m = c.get("model")
	if m:
		m.visible = false   # kullanıcı kaybolur
	var hold: float = 3.5 * gm
	var kt := [tt]
	pj.after(0.25, func():
		var x = VFX.canli(kt)
		if x == null or not pj.live(x):
			return
		_filiz(pj, x, hold)
		_sersem(pj, x, hold)
		pj.st(x, "bind", hold)
		var up: Tween = x.create_tween()   # sarmaşıklar hedefi havaya kaldırır
		up.tween_property(x, "global_position", x.global_position + UP * 1.6, 0.6).set_trans(Tween.TRANS_SINE)
		var front: Vector3 = pj.gp(x.global_position + ((c.global_position - x.global_position) * Vector3(1, 0, 1)).normalized() * 1.6)
		var d: Vector3 = (x.global_position - front) * Vector3(1, 0, 1)
		d = d.normalized() if d.length() > 0.01 else f0
		_kabuk(pj, front, d)
		pj.after(0.75, func():   # kabuk açıldı: iki yarının arasından öne çıkar
			if not is_instance_valid(c):
				return
			c.global_position = front
			if c.has_method("face_to"):
				c.face_to(front + d)
			if c.get("model"):
				c.model.visible = true
			var y = VFX.canli(kt)
			if y != null and pj.live(y):
				pj._kick_pose(c, 0.25)
				var vp: Vector3 = y.global_position + UP * 0.9
				LazyFx.g("IntonV2").ciz(pj, front + UP * 0.9 + d * 0.3, vp, 0.18, 0.13, PAL)
				_sac(pj, vp, d, 12)
				y.take_hit(pj.inf(c, "yuhi_sarmasik", 1.4, {"knock": 6.0, "launch": 0.0, "kind": "heavy", "pierce_guard": true})))
		pj.every(hold, 0.7, func(_i, _k):
			var tt_can = VFX.canli(kt)
			if pj.live(tt_can) and is_instance_valid(c):
				tt_can.take_hit(pj.inf(c, "yuhi_sarmasik", 0.2, {"knock": 0.0, "launch": 0.0, "kind": "light"})), Callable()))
	pj.after(2.0, func():   # güvence
		if is_instance_valid(c) and c.get("model"):
			c.model.visible = true)
	Sfx.play("genjutsu", c.global_position, 1.0)
	_ses(p0, 1.0)


static func _sac(pj, p: Vector3, d: Vector3, n: int) -> void:   # darbede kopan yapraklar
	var R := []
	for i in n:
		R.append([(d * randf_range(0.6, 2.2) + Vector3(randf_range(-1, 1), randf_range(0.2, 1.5), randf_range(-1, 1)) * 1.4), randf() * TAU, randf_range(0.09, 0.16)])
	_dizi(pj, _model("yaprak"), n, 1.1, func(i: int, el: float) -> Transform3D:
		var v: Vector3 = R[i][0]
		var q := p + v * (1.0 - exp(-el * 3.0)) * 0.6 - UP * 0.9 * el * el
		return Transform3D(Basis(Vector3(cos(R[i][1]), 0.3, sin(R[i][1])).normalized(), el * 5.0 + R[i][1]) * Basis.from_scale(Vector3.ONE * maxf(0.001, float(R[i][2]) * (1.0 - smoothstep(0.75, 1.1, el)))), q))


## Filizler: ayaktan yukarı dolanır, yaprağı sardıkça açar, son kıvrımda baklaları çatlatır; kalkan hedefi yerden sapla taşır
static func _filiz(pj, e: Node3D, hold: float) -> void:
	var ke := [e]
	var g: Vector3 = pj.gp(e.global_position)
	var son := [e.global_position]
	var bs: float = pj.body_scale(e)
	var h: float = I.boy(e)
	var yer := func() -> Vector3:
		var x = VFX.canli(ke)
		if x != null:
			son[0] = x.global_position
		return son[0]
	const K := 3
	var yol := func(k: int, s: float, el: float) -> Vector3:   # s 0 kök .. 1 uç
		var T: Vector3 = yer.call()
		var yon := 1.0 if k != 1 else -1.0
		var a := k * TAU / K + yon * s * TAU * (1.9 + 0.25 * k)
		var kk := clampf(s / 0.22, 0.0, 1.0)
		var sar := (0.30 - 0.05 * sin(clampf((s - 0.22) / 0.78, 0.0, 1.0) * PI)) * bs
		var r := lerpf(0.75 * bs, sar, smoothstep(0.0, 1.0, kk)) * (1.0 - 0.04 * sin(el * 2.6 + k))   # sargı nefes gibi sıkışır
		var y0 := g.y - 0.08
		var y1 := T.y + (0.08 + (h * (0.80 - 0.07 * k)) * clampf((s - 0.22) / 0.78, 0.0, 1.0))
		return Vector3(T.x + cos(a) * r, lerpf(y0, y1, kk) if s < 0.22 else y1, T.z + sin(a) * r)
	var boy_ := func(el: float, k: int) -> float: return smoothstep(0.0, 0.52, el - 0.05 * k)
	var DUR := hold + 0.6
	for k in K:
		J3.hortum(pj, DUR, func(el: float) -> Array:
			var b: float = maxf(0.03, boy_.call(el, k))
			var o := []
			for i in 44:
				o.append(yol.call(k, i / 43.0 * b, el))
			return o, func(s: float): return lerpf(0.050, 0.014, pow(s, 0.8)) * bs * (1.15 if k == 0 else 0.95),
			func(_el: float, s: float): return 0.10 + 0.55 * pow(maxf(0.0, sin(s * 40.0 + k)), 12.0),   # boğumlar
			func(el: float): return 1.0 - smoothstep(hold, hold + 0.55, el), SAP)
	# yapraklar: sap geçtikten hemen sonra açılır
	const YP := 13
	_dizi(pj, _model("yaprak"), K * YP, DUR, func(i: int, el: float) -> Transform3D:
		var k := i % K
		var s := 0.10 + 0.86 * float(i / K) / (YP - 1.0)
		var b: float = boy_.call(el, k)
		var ac := smoothstep(0.0, 0.16, b - s * 0.98 + 0.02) * (1.0 - smoothstep(hold - 0.05 + 0.02 * (i % 9), hold + 0.45, el))
		var p: Vector3 = yol.call(k, s, el)
		var T: Vector3 = son[0]
		var dis := (p - T) * Vector3(1, 0, 1)
		dis = dis.normalized() if dis.length() > 0.01 else Vector3.RIGHT
		var yan := dis.cross(UP) * (1.0 if i % 2 == 0 else -1.0)
		var uc := (dis * 0.75 + yan * 0.6 + UP * (0.35 + 0.18 * sin(el * 2.2 + i))).normalized().lerp(UP, 1.0 - ac)
		return Transform3D(J._yon(uc, dis * 0.5 + UP) * Basis.from_scale(Vector3.ONE * maxf(0.001, (0.15 + 0.05 * sin(i * 2.7)) * bs * ac)), p + dis * 0.02 - UP * 0.8 * pow(maxf(0.0, el - hold), 2.0)))
	# baklalar son kıvrımda: iki yarısı ayrı ayrı açılır
	const BK := 5
	for y in 2:
		var sg := 1.0 if y == 0 else -1.0
		_dizi(pj, _model("sag" if y == 0 else "sol"), BK, DUR, func(i: int, el: float) -> Transform3D:
			var k := i % K
			var s := 0.80 + 0.17 * (i / float(BK))
			var b: float = boy_.call(el, k)
			var bu := smoothstep(0.80, 1.0, b) * (1.0 - smoothstep(hold + 0.05, hold + 0.5, el))
			var ac := smoothstep(0.50 + 0.05 * i, 0.72 + 0.05 * i, el)
			ac = ac + 0.18 * sin(ac * PI)   # açılıp hafifçe geri yaylanır
			var p: Vector3 = yol.call(k, s, el)
			var dis := (p - (son[0] as Vector3)) * Vector3(1, 0, 1)
			dis = dis.normalized() if dis.length() > 0.01 else Vector3.RIGHT
			var uc := (dis * 0.85 - UP * (0.55 + 0.10 * sin(el * 2.0 + i))).normalized()
			var Bz := J._yon(uc, dis + UP * 0.8)
			return Transform3D(Bz * Basis(Vector3(0, 0, 1), -sg * ac * 0.55) * Basis(UP, sg * ac * 0.5) * Basis.from_scale(Vector3.ONE * maxf(0.001, 0.42 * bs * bu)), p))
	pj.after(0.55, func(): _ses(son[0], 1.25))
	pj.after(hold, func(): _ses(son[0], 0.8))


## Yerden yükselen büyük bakla: önce kapalı, sonra iki yarısı yanlara açılır ve kapanıp toprağa çekilir
static func _kabuk(pj, p: Vector3, d: Vector3) -> void:
	const L := 2.35
	var sag := d.cross(UP).normalized()
	for y in 2:
		var sg := 1.0 if y == 0 else -1.0
		_dizi(pj, _model("sag" if y == 0 else "sol"), 1, 1.75, func(_i: int, el: float) -> Transform3D:
			var u := clampf(el / 0.5, 0.0, 1.0)
			var cik := 1.0 + 1.9 * pow(u - 1.0, 3.0) + 0.9 * pow(u - 1.0, 2.0)
			var ac := smoothstep(0.48, 0.75, el)
			ac += 0.16 * sin(ac * PI)
			var k := smoothstep(1.20, 1.70, el)
			var ti := 0.04 * sin(el * 60.0) * smoothstep(0.30, 0.48, el) * (1.0 - smoothstep(0.48, 0.52, el))   # açılmadan önce titrer
			var B := Basis(sag, UP, sag.cross(UP)) * Basis(Vector3(0, 0, 1), -sg * (ac * 0.72 + k * 0.5) + ti)
			return Transform3D(B * Basis.from_scale(Vector3(1.35, 1.0, 1.35) * L * (1.0 - 0.75 * k)), p - UP * (L * 1.02 * (1.0 - cik) + 0.10 + 1.5 * k)))
	# dipte yaprak halkası (eşitsiz) ve kabaran toprak
	_dizi(pj, _model("yaprak"), 7, 1.75, func(i: int, el: float) -> Transform3D:
		var a := i * 2.4 + 0.5
		var v := Vector3(cos(a), 0, sin(a))
		var u := smoothstep(0.05 + 0.03 * i, 0.35 + 0.03 * i, el) * (1.0 - smoothstep(1.25, 1.65, el))
		return Transform3D(J._yon((v + UP * lerpf(1.6, 0.45, u)).normalized(), UP - v * 0.3) * Basis.from_scale(Vector3.ONE * maxf(0.001, (0.46 + 0.14 * sin(i * 2.1)) * u)), p + v * 0.22 + UP * 0.03))
	Y._tas(pj, p + UP * 0.05, 6, 4.0, 0.12)
	for k in 4:
		var a := k * TAU / 4.0 + 0.4
		Y._toz(pj, p + UP * 0.15, 0.7, 0.6, Vector3(cos(a), 0.3, sin(a)) * 1.2, Y.YER, 0.5)
	pj.after(0.50, func(): _ses(p, 0.75))
