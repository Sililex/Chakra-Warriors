class_name JugoV3
## Senjutsu bedeni (klan 405-412): et, plaka ve basınç. Ortak parçalar JugoV2'de; buradaki sekiz teknik kendi silüetini kurar.
## Oynanış sayıları eskisiyle aynı. Duruşlarda gövde dönüşü ve eğim derece cinsindendir.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const Y = preload("res://scripts/combat/fx/yang_v2.gd")
const J = preload("res://scripts/combat/fx/jugo_v2.gd")
const Z = preload("res://scripts/combat/fx/lib/zincir_lib.gd")
const LG = preload("res://scripts/combat/style_legs.gd")
const UP := Vector3.UP
const JUG := J.JUG
const ISI := J.ISI
const ET := [Color("54302A"), Color("A8644A"), Color("F0B07A")]


static func _iz(k: Array, son: Array) -> Vector3:
	var x = VFX.canli(k)
	if x != null:
		son[0] = x.global_position
	return son[0]


# ------------------------------------------------------------------ 405 Masakari
static func _uzuv(ad: String) -> Mesh:
	return I.cached("jug3_" + ad, func():
		var n: Node = (load("res://assets/fx_bl/jugo/uzuv.glb") as PackedScene).instantiate()
		var g: MeshInstance3D = n.find_child(ad, true, false)
		var q: Mesh = g.mesh
		n.free()
		return q)


## Balta yüzeyi: sırtta et ve yarık, ortada sertleşmiş kabuk, ağızda bilenmiş açık pah. UV.x 0 sırt .. 1 ağız
const BALTA_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque;
""" + I.RENK + """
instance uniform float isi = 0.0;
varying vec3 lp;
varying vec3 wn;
""" + I.GUR + """
void vertex() { lp = VERTEX; wn = (MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz; }
void fragment() {
	vec3 w = normalize(wn) * (FRONT_FACING ? 1.0 : -1.0);
	float is = clamp(w.y * 0.4 + 0.55 + 0.35 * dot(w, normalize(vec3(0.6, 0.0, 0.5))), 0.0, 1.0);
	float n = ivn(lp * 7.0) * 0.6 + ivn(lp * 21.0) * 0.4;
	float x = UV.x + (n - 0.5) * 0.06;
	float dam = ivn(vec3(UV.y * 34.0, UV.x * 3.0, 4.0));   // ağza doğru uzayan damarlar
	vec3 c = mix(c0 * 0.75, c1, smoothstep(0.25, 0.85, is * 0.8 + n * 0.3));
	c = mix(c, c0 * 0.62, smoothstep(0.60, 0.80, dam) * smoothstep(0.02, 0.2, x) * (1.0 - smoothstep(0.50, 0.66, x)) * 0.8);
	c = mix(c, mix(c1, c2, 0.45 + 0.5 * is), smoothstep(0.56, 0.62, x) * (1.0 - smoothstep(0.68, 0.74, x)));
	c = mix(c, c0 * 0.8, smoothstep(0.69, 0.73, x) * (1.0 - smoothstep(0.76, 0.80, x)) * 0.9);
	float bil = ivn(vec3(UV.y * 90.0, UV.x * 4.0, 9.0));
	c = mix(c, mix(c2, vec3(1.0, 0.95, 0.86), 0.45 + 0.4 * is) * (0.82 + 0.24 * bil), smoothstep(0.79, 0.83, x));
	c = mix(c, c2 * 1.6, isi * smoothstep(0.55, 0.75, dam) * (1.0 - smoothstep(0.45, 0.65, x)));
	ALBEDO = c;
}
"""


static func _balta() -> Node3D:
	var k := Node3D.new()
	var b = I.mi(_uzuv("balta"), I.cached("jug3_balta_m", func(): return Y._mal(BALTA_SH, "jug3_balta", JUG)))
	b.name = "agiz"
	k.add_child(b)
	k.add_child(I.mi(_uzuv("kok"), J.et(2.0, 5.0, 0.5)))
	return k


static func masakari(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 7.0)
	var d: Vector3 = pj._jump_at(c, tt, 3.0, 10.0 if tt else 3.0)
	pj.busy(c, 0.9)
	pj._jugo_piston(c, 0.9, 1.45)
	var kc := [c]
	var n := _balta()
	J.bagla(pj, c, "RightLowerArm", n, 0.92, func(b: Transform3D, el: float) -> Transform3D:
		var x = VFX.canli(kc)
		if x == null:
			return b
		var y: Vector3 = b.basis.y.normalized()
		var f: Vector3 = x.face_dir()
		var ag := (f - y * f.dot(y)) - UP * 0.05   # ağız hep inişin önünde: yukarıda ileri, aşağıda yere bakar
		if y.dot(f) > 0.55:
			ag = -UP - y * (-UP).dot(y)
		var bu := smoothstep(0.02, 0.24, el)
		var v := J._ac(el, 0.92, 0.22, 0.16)
		return Transform3D(J._yon(y, ag) * Basis.from_scale(Vector3(0.80 * v, (0.55 + 0.30 * bu) * v, 0.95 * lerpf(0.25, 1.0, bu) * v)), b.origin + y * 0.03))
	J.isit(n.get_node("agiz"), 0.10, 0.35)
	J.omuz(pj, c, 0.95, 1.5)
	var kal := {"RightUpperArm": Vector3(-0.30, 0.90, -0.32), "RightLowerArm": Vector3(-0.05, 0.62, -0.78)}
	var tep := {"RightUpperArm": Vector3(-0.18, 0.92, 0.36), "RightLowerArm": Vector3(0.0, 0.95, 0.30)}
	var in_ := {"RightUpperArm": Vector3(0.05, 0.28, 0.92), "RightLowerArm": Vector3(0.06, 0.20, 0.95)}
	J.poz(pj, c, 0.92, 0.35, [J.K(0.0, 0.3, 0, 4, J.G_R, J.G_L, LG.FIGHT), J.K(0.18, 0.15, -34, -20, kal, J.V_L, LG.HOP), J.K(0.28, 0.15, -26, -16, tep, J.V_L, LG.HOP),
		J.K(0.35, 0.80, 40, 50, in_, J.C_L, LG.LOW), J.K(0.60, 0.88, 44, 56, in_, J.C_L, LG.LOW), J.K(0.92, 0.2, 0, 5, J.G_R, J.G_L, LG.FIGHT)])   # inişte sağ omuz aşağı çekilir
	J.kasil(c.global_position, 0.9)
	pj.after(0.27, func():   # ağzın çizdiği dik yay
		var x = VFX.canli(kc)
		if x == null:
			return
		var V = LazyFx.g("IntonV2")
		var sd: Vector3 = x.face_dir().cross(UP) * 0.18
		for k in 3:
			V.yay(pj, 0.30, [0.70, 0.30, 0.12][k], [JUG, ISI, J.HAVA][k], func():
				var q = VFX.canli(kc)
				return (q.global_position if q != null else Vector3.ZERO) + UP * 1.25 + sd, d, UP, func(u: float):
					var b := lerpf(PI * 0.80, -0.62, 1.0 - pow(1.0 - minf(1.0, u * 2.6), 1.6))
					return [[1.75, 1.45, 1.98][k], b, minf(PI * 0.80, b + lerpf(2.2, 0.7, u)), 1.0 - smoothstep(0.45, 1.0, u)]))
	pj.after(0.35, func():
		if not pj.live(c):
			return
		var at: Vector3 = pj.gp(c.global_position + d * 1.6)
		GroundFX.add(at, "cracked", 3.0, 5.0)   # zemin yarığının oyun tarafı (üstünden geçen yavaşlar)
		var hs = pj.hit(c, at + UP, 2.6, pj.inf(c, "masakari", 2.0, {"knock": 14.0, "launch": 3.0, "kind": "heavy", "bleed": 3.0}))
		_yarik(pj, at - d * 0.5, d, 3.6)
		for h in hs:
			if is_instance_valid(h):
				var p: Vector3 = h.global_position + UP * 1.1
				LazyFx.g("IntonV2").ciz(pj, p + UP * 1.0 - d * 0.2, p - UP * 0.8 + d * 0.1, 0.20, 0.24, ISI)
				I.sac(pj, J.plaka(0.5, 0.14, 0.26), JUG, p, 6, 5.0, 0.6, 0.10, {"dus": 12.0, "yon": d + UP * 0.4})
		J.bosal(at, 0.8)
		Sfx.play("earth", at, 0.8, 0.9)
		pj.shake(0.65 if not hs.is_empty() else 0.4)
		Sfx.play("hit_heavy", at, 0.8))


## Balta yarığı: ileri doğru açılan tek kama; iki yandan yer levhaları kalkar
static func _yarik(pj, p: Vector3, d: Vector3, L: float) -> void:
	var sd := d.cross(UP)
	var f := randf() * 9.0
	for k in 2:
		I.serit(pj, 3.4, [0.46, 0.20][k], [Color("120C0E"), Color("1E1416"), Color("4A2C24")] if k == 0 else ISI, func(u: float) -> Array:
			var g := smoothstep(0.0, 0.045, u)
			var o := []
			for i in 20:
				var s := i / 19.0 * g
				o.append(pj.gp(p + d * L * s + sd * (0.12 * sin(s * 11.0 + f) + 0.06 * sin(s * 27.0 + f)) * s) + UP * (0.06 + 0.01 * k))
			return o, {"mod": 1.0 - k, "yer": true, "sa": func(u: float, s: float): return ((1.0 - smoothstep(0.80, 1.0, u)) if k == 0 else (1.0 - smoothstep(0.02, 0.16, u))) * smoothstep(0.0, 0.10, s) * smoothstep(1.0, 0.80, s)})
	for i in 7:
		var s := (i + 0.6) / 7.5
		var y := 1.0 if i % 2 == 0 else -1.0
		pj.after(0.03 + s * 0.10, func():
			var q: Vector3 = pj.gp(p + d * L * s + sd * y * 0.28)
			Y._tas(pj, q + UP * 0.05, 2, 5.5 * (1.1 - 0.5 * s), 0.13, (sd * y + UP * 0.8 + d * 0.5).normalized())
			Y._toz(pj, q + UP * 0.15, 0.55, 0.6, sd * y * 1.2 + UP * 0.5, Y.YER, 0.55))


# ------------------------------------------------------------------ 406 Kusari
static func _bogum() -> ArrayMesh:   # etten boğum: belden ince, iki ucu yakalı, sırtında çıkıntı. +Y boyunca; COLOR.r ton
	return I.cached("jug3_bogum", func():
		var P := [[-0.42, 0.10], [-0.36, 0.17], [-0.26, 0.235], [-0.15, 0.20], [0.0, 0.135], [0.13, 0.17], [0.25, 0.255], [0.34, 0.225], [0.40, 0.12]]
		var T := [0.05, 0.25, 0.80, 0.45, 0.10, 0.45, 0.95, 0.55, 0.05]
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		const A := 12
		for j in P.size():
			for i in A + 1:
				var a := TAU * i / A
				var r: float = P[j][1] * (1.0 + 0.28 * maxf(0.0, cos(a)) * (1.0 if j in [2, 6, 7] else 0.3))
				st.set_color(Color(T[j], 0, 0))
				st.add_vertex(Vector3(cos(a) * r, P[j][0], sin(a) * r * 0.88))
		for j in P.size() - 1:
			for i in A:
				var a := j * (A + 1) + i
				for q in [a, a + 1, a + A + 1, a + 1, a + A + 2, a + A + 1]:
					st.add_index(q)
		st.generate_normals()
		return st.commit())


static func _kanca() -> ArrayMesh:   # son halka: geri kıvrılan kemik kanca
	return I.cached("jug3_kanca", func():
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		const A := 9
		const N := 16
		for j in N + 1:
			var s := j / float(N)
			var a := lerpf(-0.2, 3.9, s)
			var m := Vector3(0.34 - 0.34 * cos(a) if s > 0.05 else 0.0, 0.10 + 0.34 * sin(maxf(0.0, a)) + 0.25 * s * (1.0 - s), 0)
			var r := 0.17 * pow(1.0 - s, 0.75) + 0.012
			var t := Vector3(sin(a), cos(a), 0)
			var nn := Vector3(-t.y, t.x, 0)
			for i in A + 1:
				var b := TAU * i / A
				st.set_color(Color(0.35 + 0.6 * s, 0, 0))
				st.add_vertex(m + nn * cos(b) * r + Vector3(0, 0, sin(b) * r * 0.8))
		for j in N:
			for i in A:
				var a := j * (A + 1) + i
				for q in [a, a + A + 1, a + 1, a + 1, a + A + 1, a + A + 2]:
					st.add_index(q)
		st.generate_normals()
		return st.commit())


static func kusari(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 16.0)
	pj.busy(c, 0.9)
	if tt == null:
		return
	pj._face(c, tt)
	pj._jugo_piston(c, 2.6, 1.3)
	J.omuz(pj, c, 2.6, 1.1)
	J.omuz(pj, c, 2.6, 0.9, true)
	J.poz(pj, c, 2.55, 0.18, [J.K(0.0, 0.3, 0, 8, J.C_R, J.C_L, LG.SHIFT), J.K(0.10, 0.45, 0, -8, J.C_R, J.C_L, LG.SHIFT), J.K(0.18, 0.40, 0, 24, J.V_R, J.V_L, LG.STEPIN), J.K(0.40, 0.40, 0, 20, J.V_R, J.V_L, LG.STEPIN),
		J.K(0.55, 0.62, 0, -14, J.V_R, J.V_L, LG.SHIFT), J.K(2.25, 0.60, 0, -12, J.V_R, J.V_L, LG.SHIFT), J.K(2.55, 0.2, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var bs: float = pj.body_scale(tt)
	var d: Vector3 = (tt.global_position - c.global_position)
	d.y = 0.0
	d = d.normalized()
	var a0 := atan2(-d.z, -d.x)
	var kt := [tt]
	var son := [tt.global_position]
	for k in 2:
		var el: Callable = J.kon(pj, c, "RightHand" if k == 0 else "LeftHand", 2.6)
		var yn := 1.0 if k == 0 else -1.0
		var h := (0.80 + k * 0.42) * bs
		Z.zincir(pj, 2.55, func(e: float) -> Array:
			var T := _iz(kt, son)
			var g := smoothstep(0.22, 0.42, e)
			var A: Vector3 = (el.call() as Transform3D).origin
			var sik := 0.0 if e < 0.2 else 0.10 * exp(-fposmod(e - 0.2, 0.5) * 9.0)   # halkalar daralıp gevşer
			var r := lerpf(0.75, 0.33 - sik * 0.5, g) * bs
			var B := T + Vector3(cos(a0), 0, sin(a0)) * r + UP * h
			var sd := d.cross(UP)
			var P := Z.bez3(A, A + d * A.distance_to(B) * 0.35 + UP * 0.30 * (1.0 - g) + sd * yn * 0.6 * (1.0 - g), B - d * 0.8 + sd * yn * 0.9 * (1.0 - g), B, 16)
			var W := []
			for i in 24:
				var u := i / 23.0
				var a := a0 + yn * u * TAU * 1.42
				W.append(T + Vector3(cos(a), 0, sin(a)) * r * (1.0 + 0.06 * u) + UP * (h + yn * 0.26 * u * bs))
			W.pop_front()
			P.append_array(W)
			return P, {"olc": 0.26, "maks": 130, "bag": kt, "mesh": _bogum(), "ucmesh": _kanca(), "adim": 0.74, "tekdon": 0.0, "pal": ET, "uz": func(e): return clampf(e / 0.22, 0.0, 1.0) * (1.0 - smoothstep(2.30, 2.50, e)),
			"ger": func(e): return smoothstep(0.24, 0.40, e), "isi": func(e, s): return 0.55 * smoothstep(0.10, 0.0, absf(s - e / 0.22)) + 0.5 * exp(-fposmod(e - 0.2, 0.5) * 10.0) * smoothstep(0.55, 0.9, s) * (1.0 if e > 0.2 else 0.0),
			"coz": func(_e): return 0.0})
	J.kasil(c.global_position, 0.8)
	Sfx.play("whoosh", c.global_position, 0.7, 0.7)
	pj.after(0.2, func():
		var x = VFX.canli(kt)
		if x == null or not pj.live(x):
			return
		pj.st(x, "bind", 2.3)
		J.kasil(x.global_position, 0.7)
		pj.every(2.3, 0.5, func(_i, _k):
			var y = VFX.canli(kt)
			if y != null and is_instance_valid(c) and pj.live(y):
				Sfx.play("th_flesh", y.global_position, 0.7, 0.6)
				y.take_hit(pj.inf(c, "kusari", 0.25, {"knock": 0.0, "kind": "light"}))))


# ------------------------------------------------------------------ 407 / 409 ortak: kılıftan fırlayan yumruk
static func _kilif(k: int) -> ArrayMesh:   # 0 dış kılıf (geniş, ağzı açık), 1 iç manşon, 2 kol gövdesi
	return I.cached("jug3_kilif%d" % k, func():
		if k == 0:
			return J.doner([[-0.10, 0.30], [0.0, 0.62], [0.10, 0.78], [0.22, 0.66], [0.55, 0.68], [0.78, 0.74], [0.92, 0.92], [1.0, 0.88], [0.99, 0.66], [0.80, 0.58], [0.40, 0.55]], 22, 0.05)
		if k == 1:
			return J.doner([[0.0, 0.50], [0.10, 0.56], [0.55, 0.52], [0.72, 0.56], [0.84, 0.70], [0.95, 0.68], [1.0, 0.50], [0.90, 0.42]], 20, 0.045)
		return J.doner([[0.0, 0.40], [0.25, 0.36], [0.6, 0.38], [0.9, 0.46], [1.0, 0.40]], 16, 0.06))


## uz(el) -> 0..1.3 yumruğun ileri çıkışı. Dış kılıf önkolda durur; iç manşon yarı yol, kol ve yumruk tam yol gider.
static func _atesli(pj, c: Node3D, dur: float, s: float, L: float, uz: Callable) -> Array:
	var kc := [c]
	var ag := [c.global_position, c.face_dir()]
	for k in 4:
		var n: Node3D
		if k < 3:
			n = I.mi(_kilif(k), J.et(0.86 if k == 0 else 2.0, 2.8, [0.45, 0.62, 0.30][k]))
			J.isit(n, 0.06 + 0.04 * k, 0.4)
		else:
			n = I.mi(_uzuv("yumruk"), J.et(2.0, 3.6, 0.42))   # sıkılı dev yumruk
			J.isit(n, 0.10, 0.35)
		J.bagla(pj, c, "RightLowerArm", n, dur, func(b: Transform3D, el: float) -> Transform3D:
			var x = VFX.canli(kc)
			if x == null:
				return b
			var y: Vector3 = b.basis.y.normalized()
			var u: float = uz.call(el)
			var v := J._ac(el, dur, 0.14, 0.16) * s
			var Bz := J._yon(y, UP)
			var ot := absf(u - float(uz.call(el - 0.03))) * 0.10   # hızla uzarken kısa titreme
			var o := b.origin - y * 0.06 * s
			if k == 0:
				return Transform3D(Bz * Basis.from_scale(Vector3(0.20, 0.34, 0.20) * v), o)
			if k == 1:
				return Transform3D(Bz * Basis.from_scale(Vector3(0.19, 0.30, 0.19) * v), o + y * (0.10 * s + u * L * 0.42))
			if k == 2:
				var bas := o + y * 0.12 * s
				return Transform3D(Bz * Basis.from_scale(Vector3(0.20 * v * (1.0 - 0.12 * u), 0.22 * v + u * L, 0.20 * v * (1.0 - 0.12 * u))), bas)
			var uc := o + y * (0.40 * s + u * L) + Bz.x * ot
			ag[0] = uc + y * 0.12 * s
			ag[1] = y
			return Transform3D(Bz * Basis.from_scale(Vector3.ONE * 0.46 * v), uc - y * 0.10 * s))
	return ag


static func kassokuken(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 7.0)
	var d: Vector3 = pj._face(c, tt)
	pj.busy(c, 0.7)
	pj._jugo_piston(c, 0.75, 1.25)
	var uz := func(e: float) -> float: return -0.10 * smoothstep(0.12, 0.24, e) * (1.0 - smoothstep(0.25, 0.30, e)) + smoothstep(0.25, 0.30, e) * (1.0 - smoothstep(0.44, 0.66, e))
	_atesli(pj, c, 0.80, 1.0, 0.95, uz)
	J.dirsek(pj, c, 0.72, 0.24, 1.05, 0.22)
	J.omuz(pj, c, 0.80, 1.15)
	J.poz(pj, c, 0.80, 0.30, [J.K(0.0, 0.3, -20, 6, J.G_R, J.G_L, LG.FIGHT), J.K(0.16, 0.62, -56, 6, J.C_R, J.V_L, LG.SHIFT), J.K(0.24, 0.66, -58, 4, J.C_R, J.V_L, LG.SHIFT), J.K(0.30, 0.46, 52, 24, J.V_R, J.C_L, LG.PIVOT), J.K(0.37, 0.50, 42, 12, J.V_R, J.C_L, LG.PIVOT),
		J.K(0.52, 0.50, 48, 20, J.V_R, J.C_L, LG.PIVOT), J.K(0.80, 0.2, 0, 5, J.G_R, J.G_L, LG.FIGHT)])
	J.kasil(c.global_position, 1.0)
	pj.after(0.3, func():
		if not pj.live(c):
			return
		var at: Vector3 = c.global_position + UP * 1.2 + d * 2.0
		var hs = pj.hit(c, at, 2.4, pj.inf(c, "kassokuken", 2.0, {"knock": 22.0, "launch": 4.0, "kind": "heavy", "hitstop": 0.1}))
		J.carp(pj, at, d, 1.35, not hs.is_empty())
		_halka(pj, c.global_position + UP * 1.15 + d * 0.55, d, 0.75)
		J.bosal(at, 0.9)
		if not hs.is_empty():
			pj.shake(0.7)
		Sfx.play("boom", at, 1.2))


## Kılıf ağzından yana boşalan basınç: kopuk, eşitsiz üç yay
static func _halka(pj, p: Vector3, d: Vector3, r: float) -> void:
	var u := d.cross(UP).normalized()
	var v := u.cross(d)
	for k in 3:
		var a := k * 2.2 + randf()
		LazyFx.g("IntonV2").yay(pj, 0.24, [0.20, 0.13, 0.09][k] * r, J.HAVA, func(): return p, u, v, func(q: float): return [r * lerpf(0.35, 1.3 + 0.3 * k, 1.0 - pow(1.0 - q, 2.5)), a, a + 1.5 - 0.3 * k, 1.0 - smoothstep(0.3, 1.0, q)])


static func kassokuken_isshiki(pj, c: Node3D, t: Node3D) -> void:
	const ID := "kassokuken_isshiki"
	var tt = pj.tg(c, t, 12.0)
	pj.busy(c, 1.0)
	pj._jugo_piston(c, 1.05, 1.35)
	var uz := func(e: float) -> float:   # ilk itiş, yarıya geri çekiliş, tam boy ikinci itiş
		return smoothstep(0.25, 0.30, e) * 0.85 - smoothstep(0.38, 0.50, e) * 0.43 + smoothstep(0.55, 0.60, e) * 0.88 - smoothstep(0.74, 0.95, e) * 1.30
	_atesli(pj, c, 1.08, 1.15, 1.05, uz)
	# kolun arkasında dizili memeler: sırayla açılır, her itişte birlikte boşalır
	for k in 5:
		var kok := Node3D.new()
		var m = I.mi(J.meme(0.20, 0.34), J.et(0.62, 3.4))
		kok.add_child(m)
		var j = J.jet(0.24, 3.4)
		kok.add_child(j)
		j.position.y = 0.8
		j.set_instance_shader_parameter("guc", 0.0)
		for q in 2:
			I.git(j, "guc", 0.0, 0.75 + 0.35 * q, 0.03, 0.24 + q * 0.30)
			I.git(j, "guc", 0.75 + 0.35 * q, 0.0, 0.16, 0.31 + q * 0.31)
		J.isit(m, 0.20, 0.75)
		var ks := [c]
		var yan := (k % 2) * 2.0 - 1.0
		J.bagla(pj, c, "RightUpperArm" if k > 2 else "RightLowerArm", kok, 1.06, func(b: Transform3D, el: float) -> Transform3D:
			var x = VFX.canli(ks)
			if x == null:
				return b
			var y: Vector3 = b.basis.y.normalized()
			var f: Vector3 = x.face_dir()
			var ark := (-f + UP * 0.35 + f.cross(UP) * yan * 0.45)
			ark = (ark - y * ark.dot(y) * 0.5).normalized()
			var u := J._ac(el - k * 0.025, 1.04, 0.13, 0.16) * (1.0 + 0.18 * (smoothstep(0.24, 0.28, el) - smoothstep(0.34, 0.42, el) + smoothstep(0.54, 0.58, el) - smoothstep(0.66, 0.76, el)))
			return Transform3D(J._yon(ark, y) * Basis.from_scale(Vector3(0.155, 0.20, 0.155) * u * (1.25 if k < 3 else 1.05)), b.origin + y * (0.02 + 0.09 * (k % 3)) + ark * 0.05))
	J.omuz(pj, c, 1.05, 1.35)
	J.poz(pj, c, 1.08, 0.30, [J.K(0.0, 0.3, -20, 6, J.G_R, J.G_L, LG.FIGHT), J.K(0.22, 0.62, -56, 6, J.C_R, J.V_L, LG.SHIFT), J.K(0.30, 0.44, 48, 22, J.V_R, J.C_L, LG.PIVOT), J.K(0.38, 0.46, 44, 18, J.V_R, J.C_L, LG.PIVOT),
		J.K(0.50, 0.66, 2, 10, {"RightUpperArm": Vector3(-0.42, -0.30, 0.10), "RightLowerArm": Vector3(0.05, -0.10, 1.0)}, J.V_L, LG.SHIFT), J.K(0.60, 0.50, 60, 34, J.V_R, J.C_L, LG.PIVOT), J.K(0.78, 0.55, 58, 30, J.V_R, J.C_L, LG.PIVOT), J.K(1.08, 0.2, 0, 5, J.G_R, J.G_L, LG.FIGHT)])
	J.kasil(c.global_position, 1.0)
	for k in 2:
		pj.after(0.3 + k * 0.3, func():
			if not pj.live(c):
				return
			var d: Vector3 = pj._face(c, tt)
			pj._jump_at(c, tt, 0.0, 6.0)
			var at: Vector3 = c.global_position + UP * 1.2 + d * 2.0
			pj.shake(0.30)
			var hs = pj.hit(c, at, 2.4, pj.inf(c, ID, 1.4, {"knock": 14.0 + k * 14.0, "launch": 3.0 * k, "kind": "heavy", "hitstop": 0.1}))
			J.carp(pj, at, d, 0.95 + k * 0.75, not hs.is_empty())
			_halka(pj, c.global_position + UP * 1.15 + d * 0.5, d, 0.6 + 0.35 * k)
			J.bosal(at, 1.1 - 0.3 * k)
			var g: Vector3 = pj.gp(c.global_position)
			for q in 2 + k * 2:
				Y._toz(pj, g + UP * 0.15 + d.cross(UP) * (q - 1.0) * 0.3, 0.7 + 0.2 * k, 0.55, -d * (1.6 + q * 0.5) + UP * 0.3, Y.YER, 0.55)
			if k == 1 and at.y - pj.gp(at).y < 2.5:
				_yarik(pj, pj.gp(at) - d * 0.4, d, 2.8)
			Sfx.play("boom", at, 1.1))


# ------------------------------------------------------------------ 408 Senninka
static func _boynuz(k: int) -> ArrayMesh:   # kaştan çıkan kalın boynuz: dipte etten yaka, gövdede boğum, uçta kıvrık. +Y dışa, +Z öne
	return I.cached("jug3_boynuz%d" % k, func():
		var P := []
		var R := []
		for i in 13:
			var s := i / 12.0
			P.append(Vector3(0, s * 1.0 - 0.18 * s * s, 0.10 * sin(s * 2.4) - 0.62 * s * s * (1.0 if k == 0 else 0.6)))
			R.append((0.19 * pow(1.0 - s, 0.8) + 0.004) * (1.0 + 0.10 * cos(s * 34.0) * (1.0 - s)) + (0.09 * exp(-pow(s / 0.07, 2.0))))
		return I.boru(P, R, 12, 0.85))


static func senninka(pj, c: Node3D, _t: Node3D) -> void:
	var d: Dictionary = Data.jutsu.get("senninka", {})
	var tier := int(d.get("tier", 2))
	var dur: float = LazyFx.g("Modes").mode_s("senninka") + tier * 10.0
	var nmods := {"melee": 1.3 + 0.08 * tier, "reach": 1.35, "armor": 0.85, "jutsu": 1.15 + 0.05 * tier}
	# doğa enerjisi yerden ve havadan sağ omza çekilir; desen o yandan yayılır
	var kc := [c]
	var om: Callable = J.kon(pj, c, "RightUpperArm", 0.9)
	var T := []
	for i in 34:
		var a := randf() * TAU
		T.append([Vector3(cos(a), randf_range(-0.55, 0.7), sin(a)) * randf_range(1.6, 2.9), randf_range(0.0, 0.38), randf_range(0.7, 1.2)])
	I.suru(pj, I.kiymik_mesh(), ISI, 34, 0.80, func(i: int, u: float) -> Array:
		var el: float = u * 0.80 - T[i][1]
		var p0: Vector3 = (om.call() as Transform3D).origin
		if el <= 0.0 or el > 0.40:
			return [Transform3D(Basis.from_scale(Vector3.ONE * 0.0001), p0), 0.5, 0.0]
		var k := pow(el / 0.40, 1.9)
		var of: Vector3 = (T[i][0] as Vector3).rotated(UP, k * 1.6)
		return [Transform3D(J._yon(-of, UP) * Basis.from_scale(Vector3(0.028, 0.20, 0.028) * T[i][2]), p0 + of * (1.0 - k)), 0.7, minf(1.0, el * 9.0)])
	J.kasil(c.global_position, 0.8)
	pj.after(0.35, func():
		if not pj.live(c):
			return
		var m = c.get("model")
		if m and is_instance_valid(m):   # beden bir an kabarır
			var s0: Vector3 = m.scale
			var tw: Tween = m.create_tween()
			tw.tween_property(m, "scale", s0 * 1.07, 0.12).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
			tw.tween_property(m, "scale", s0, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		var g: Vector3 = pj.gp(c.global_position)
		J.catlak(pj, g, 2.0, 3.0, 0.8)
		for q in 6:
			var a := q * TAU / 6.0
			Y._toz(pj, g + UP * 0.2, 0.8, 0.7, Vector3(cos(a), 0.1, sin(a)) * 1.7, Y.YER, 0.55)
		J.bosal(g, 0.7))
	# oynanış: beden silaha döner (kol balta / top olur) -> erim + ağır güç; NPC de aynı
	if not c is Player and c.has_method("add_buff"):
		c.add_buff("senninka", dur, nmods)
	if c is Player:
		Buffs.add("senninka", dur, nmods)
		Hud.msg("%s: %d sn" % [String(d.get("name", "Senninka")).split(" (")[0], int(dur)], Color("98583E").lightened(0.3))
	LazyFx.g("ModlarV3").izle(pj, c, "senninka", "jug", "jug", dur)   # görünüş 2026-12-31: Blender modu
	Sfx.play("seal", c.global_position, 0.8)


## Boynuzların dibi kaş kemiğine oturur: önce sağ, ardından küçüğü solda
static func _boynuzlar(pj, c: Node3D) -> void:
	var kc := [c]
	var t0 := Combat.saat_ms()
	var acik := func() -> bool:
		var x = VFX.canli(kc)
		if x == null or not pj.live(x):
			return false
		if Combat.saat_ms() - t0 < 300:
			return true
		return Buffs.has("senninka") if x is Player else (x.get("buffs") != null and x.buffs.has("senninka"))
	for q in [[-1.0, 0.150, 0.10, 0], [1.0, 0.105, 0.34, 1]]:
		var n = I.mi(_boynuz(q[3]), J.et(2.0, 2.2, 0.55))
		J._surekli(pj, kc, "Head", n, acik, func(b: Transform3D, el: float, kp: float, x) -> Transform3D:
			var y: Vector3 = b.basis.y.normalized()
			var f0: Vector3 = x.face_dir()
			var sag := f0.cross(y).normalized()
			var f := y.cross(sag).normalized()
			if f.dot(f0) < 0.0:
				f = -f
			var yan: Vector3 = sag * -float(q[0])
			var u := clampf((el - float(q[2])) / 0.30, 0.0, 1.0)
			u = (1.0 + 1.9 * pow(u - 1.0, 3.0) + 0.9 * pow(u - 1.0, 2.0)) * kp
			var o := b.origin + yan * 0.046 + y * 0.118 + f * 0.088   # kaş kemiği
			var uc := (f * 0.62 + y * 0.70 + yan * 0.34).normalized()
			return Transform3D(J._yon(uc, f) * Basis.from_scale(Vector3(float(q[1]), float(q[1]) * maxf(0.01, u), float(q[1])) * lerpf(0.75, 1.0, clampf(u, 0.0, 1.0))), o))
		J.isit(n, float(q[2]), 0.6)


# ------------------------------------------------------------------ 410 Saihō Kyūin
const HORTUM_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque;
""" + I.RENK + """
varying vec3 wn;
varying float kb;
varying float ac;
""" + I.GUR + """
void vertex() { wn = (MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz; kb = COLOR.r; ac = COLOR.a; }
void fragment() {
	float n = ivn(vec3(UV.x * 26.0, UV.y * 9.0, 2.0));
	float lif = ivn(vec3(UV.x * 5.0, UV.y * 34.0, 7.0));
	vec3 w = normalize(wn);
	float is = clamp(w.y * 0.5 + 0.5, 0.0, 1.0);
	vec3 c = mix(c0, c1, smoothstep(0.15, 0.75, is * 0.75 + n * 0.25 + kb * 0.25));
	c = mix(c, c2, smoothstep(0.62, 1.0, is * 0.6 + kb * 0.55));
	c *= 0.82 + 0.26 * lif;
	float zar = smoothstep(0.35, 0.95, kb) * smoothstep(0.45, 0.85, 1.0 - abs(dot(NORMAL, VIEW)));   // gerilen zarın parlak kenarı
	c = mix(c, c2 * 1.25, zar * 0.7);
	if (n * 0.6 + lif * 0.4 > ac * 1.3) { discard; }
	ALBEDO = c;
}
"""


## Kabarcıklı et hortumu: yol() -> noktalar, kab(s) -> kabarma 0..1, r(s) yarıçap, a genel görünürlük
static func hortum(pj, sure: float, yol: Callable, r: Callable, kab: Callable, gor: Callable, pal := ET, boya: Material = null) -> void:
	var im := ImmediateMesh.new()
	var n = I.mi(im, boya if boya != null else I.cached("jug3_hortum_" + pal[1].to_html(), func(): return Y._mal(HORTUM_SH, "jug3_hortum", pal)))
	n.extra_cull_margin = 40.0
	I.koy(pj, n, Vector3.ZERO)
	var kn := [n]
	const A := 11
	var ciz := func(w: float):
		var x = VFX.canli(kn)
		if x == null:
			return
		im.clear_surfaces()
		var el := w * sure
		var P: Array = yol.call(el)
		var m := P.size()
		var g: float = gor.call(el)
		if m < 3 or g < 0.02:
			return
		var o: Vector3 = P[0]
		x.global_position = o
		var X := []
		var N := []
		var xe := Vector3.ZERO
		for i in m:
			var t: Vector3 = ((P[mini(i + 1, m - 1)] as Vector3) - P[maxi(i - 1, 0)]).normalized()
			xe = (t.cross(UP) if xe == Vector3.ZERO else xe - t * xe.dot(t)).normalized()
			var ye := t.cross(xe)
			var s := i / float(m - 1)
			var kk: float = kab.call(el, s)
			var h := []
			var nn := []
			for j in A + 1:
				var a := TAU * j / A
				var loba := 1.0 + kk * (0.75 + 0.45 * sin(a * 2.0 + i * 1.3) + 0.25 * sin(a * 3.0 - i * 2.1))   # kabarcık eşitsiz şişer
				var dv := xe * cos(a) + ye * sin(a)
				h.append((P[i] as Vector3) - o + dv * float(r.call(s)) * loba)
				nn.append(dv)
			X.append(h)
			N.append([nn, kk, s])
		im.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
		for i in m - 1:
			for j in A:
				for q in [[i, j], [i + 1, j], [i, j + 1], [i, j + 1], [i + 1, j], [i + 1, j + 1]]:
					im.surface_set_color(Color(N[q[0]][1], 0, 0, g))
					im.surface_set_uv(Vector2(N[q[0]][2], float(q[1]) / A))
					im.surface_set_normal(N[q[0]][0][q[1]])
					im.surface_add_vertex(X[q[0]][q[1]])
		im.surface_end()
	ciz.call(0.0)
	var tw = n.create_tween()
	tw.tween_method(ciz, 0.0, 1.0, sure)
	tw.tween_callback(n.queue_free)


static func saiho_kyuin(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 6.0)
	pj.busy(c, 1.4)
	if tt:
		pj._jump_at(c, tt, 0.0, 6.0)
	var tutr := {"RightUpperArm": Vector3(-0.08, -0.08, 1.0), "RightLowerArm": Vector3(0.05, -0.02, 1.0)}
	J.poz(pj, c, 1.40, 0.30, [J.K(0.0, 0.3, -24, 8, J.C_R, J.G_L, LG.SHIFT), J.K(0.18, 0.40, -40, 6, J.C_R, J.V_L, LG.SHIFT), J.K(0.30, 0.45, 38, 22, tutr, J.C_L, LG.STEPIN), J.K(0.55, 0.62, 22, -6, tutr, J.C_L, LG.SHIFT), J.K(1.15, 0.60, 18, -10, tutr, J.C_L, LG.SHIFT), J.K(1.40, 0.2, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	J.kasil(c.global_position, 1.2)
	var kc := [c]
	pj.after(0.3, func():
		if not pj.live(c):
			return
		var d: Vector3 = c.face_dir()
		var at: Vector3 = c.global_position + UP * 1.1 + d * 1.0
		var vic = pj.hit(c, at, 1.4, pj.inf(c, "saiho_kyuin", 0.4, {"knock": 0.0, "kind": "heavy"}))
		var ilk := true
		for e in vic:
			pj.st(e, "bind", 1.2)
			_emis(pj, kc, e, ilk)
			if ilk:   # eksik hacim dolar: önce el, sonra önkol, sonra üst kol kalınlaşır
				pj._aki_arm(c, true, [1.55, 1.45, 1.35], 0.75, 0.15, 0.35, false)
			ilk = false
			var ke := [e]
			pj.every(1.0, 0.12, func(_i, _k):
				var x = VFX.canli(ke)
				var y = VFX.canli(kc)
				if x != null and y != null and pj.live(y) and pj.live(x):
					x.take_hit(pj.inf(y, "saiho_kyuin", 0.15, {"knock": 0.0, "kind": "light"}))
					pj.heal(y, y.max_hp * 0.025)))
	Sfx.play("absorb", c.global_position, 0.8)


static func _emis(pj, kc: Array, e: Node3D, ana: bool) -> void:
	var ke := [e]
	var son := [e.global_position]
	var bs: float = pj.body_scale(e)
	var c: Node3D = VFX.canli(kc)
	var K := {}
	for b in ["RightHand", "RightLowerArm", "RightUpperArm"]:
		K[b] = J.kon(pj, c, b, 1.3)
	var f: Vector3 = c.face_dir()
	var gog: Callable = J.kon(pj, e, "Chest", 1.3)
	var _p := _iz(ke, son)
	hortum(pj, 1.12, func(_el: float) -> Array:
		var h: Vector3 = (K["RightHand"].call() as Transform3D).origin
		var g: Vector3 = (gog.call() as Transform3D).origin
		var v := (g - h)
		v.y *= 0.5
		v = v.normalized() if v.length() > 0.05 else f
		var A := g - v * 0.10 * bs
		var L := [A, h, (K["RightLowerArm"].call() as Transform3D).origin, (K["RightUpperArm"].call() as Transform3D).origin]
		if not ana:
			L = [A, h]
		var o := []
		for i in L.size() - 1:
			var a: Vector3 = L[i]
			var b: Vector3 = L[i + 1]
			for j in 9:
				var u := j / 9.0
				o.append(a.lerp(b, u) - UP * sin(u * PI) * (0.07 * a.distance_to(b) if i == 0 else -0.015))
		o.append(L[L.size() - 1])
		return o, func(s: float): return lerpf(0.115, 0.062, smoothstep(0.0, 0.22, s)) * (1.0 - 0.25 * smoothstep(0.8, 1.0, s)),
		func(el: float, s: float): return pow(maxf(0.0, sin((s * 2.6 - el * 2.3) * TAU * 0.9)), 1.6) * smoothstep(0.0, 0.15, el) * (1.0 - 0.35 * s),   # temas yüzünden kola yürüyen dalga
		func(el: float): return smoothstep(0.0, 0.10, el) * (1.0 - smoothstep(0.95, 1.12, el)))
	# kavranan yüzey çöker: çevresinde içe bükülen koyu plakalar
	for k in 6:
		var n = I.mi(J.plaka(0.5, 0.12, 0.22), J.et(2.0, 2.6, 0.7))
		var a := k * TAU / 6.0 + 0.3
		J.bagla(pj, e, "Chest", n, 1.15, func(b: Transform3D, el: float) -> Transform3D:
			var o := b.origin - f * 0.115 * bs
			var x := f.cross(UP)
			var yn := x * cos(a) + UP * sin(a)
			var u := J._ac(el - 0.03 * k, 1.10, 0.14, 0.25)
			return Transform3D(J._yon(yn - f * 0.15, -f) * Basis.from_scale(Vector3(0.12, 0.16, 0.10) * bs * maxf(0.01, u)), o + yn * 0.045 * bs))
		J.isit(n, 0.05, 0.9)


# ------------------------------------------------------------------ 411 Saihō Haishutsu
static func saiho_haishutsu(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 1.2)
	var tgt: Node3D = c
	for a in pj.get_tree().get_nodes_in_group("fighters"):
		if a != c and pj.live(a) and not Combat.hostile(c, a) and a.global_position.distance_to(c.global_position) < 4.0 and a.get("hp") != null and a.hp < a.max_hp:
			tgt = a
			break
	var kendi := tgt == c
	if not kendi and c.has_method("face_to"):
		c.face_to(tgt.global_position)
	var kr := {"RightUpperArm": Vector3(0.20, -0.55, 0.80), "RightLowerArm": Vector3(0.80, -0.05, 0.35)} if kendi else {"RightUpperArm": Vector3(-0.05, -0.12, 0.99), "RightLowerArm": Vector3(0.05, 0.02, 1.0)}
	var kl := {"LeftUpperArm": Vector3(-0.10, -0.60, 0.78), "LeftLowerArm": Vector3(-0.75, 0.30, 0.55)}   # sol el veren kolu sıvazlar
	J.poz(pj, c, 1.25, 0.25, [J.K(0.0, 0.2, 0, 0, J.G_R, J.G_L, LG.FIGHT), J.K(0.20, 0.36, 22, 14, kr, kl, LG.STEPIN), J.K(0.75, 0.42, 26, 22, kr, kl, LG.STEPIN), J.K(0.95, 0.42, 24, 20, kr, J.G_L, LG.STEPIN), J.K(1.25, 0.15, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	pj._aki_arm(c, true, [0.72, 0.62, 0.85], 0.60, 0.25, 0.35)   # verilen hacim kadar kol incelir
	var kt := [tgt]
	var bs: float = pj.body_scale(tgt)
	var el: Callable = J.kon(pj, c, "RightHand", 1.8)
	var on: Callable = J.kon(pj, c, "RightLowerArm", 1.4)
	var om: Callable = J.kon(pj, c, "RightUpperArm", 1.4)
	var gg: Callable = J.kon(pj, tgt, "Spine" if kendi else "Chest", 2.2)
	var fs := [tgt.face_dir()]
	var yara := func() -> Array:   # yaranın ortası, dış yönü
		var x = VFX.canli(kt)
		if x != null:
			fs[0] = x.face_dir()
		var f: Vector3 = fs[0]
		if not kendi and is_instance_valid(c):
			var v: Vector3 = c.global_position - (gg.call() as Transform3D).origin
			v.y = 0.0
			if v.length() > 0.1:
				f = v.normalized()
		return [(gg.call() as Transform3D).origin + f * 0.135 * bs, f]
	# koldan el içine inen hücre dalgası, elden yaraya uzanan lifler
	hortum(pj, 1.0, func(_e: float) -> Array:
		var L := [(om.call() as Transform3D).origin, (on.call() as Transform3D).origin, (el.call() as Transform3D).origin, (yara.call() as Array)[0]]
		var o := []
		for i in 3:
			for j in 7:
				o.append((L[i] as Vector3).lerp(L[i + 1], j / 7.0))
		o.append(L[3])
		return o, func(s: float): return lerpf(0.045, 0.030, s), func(e: float, s: float): return pow(maxf(0.0, sin((e * 2.0 - s * 2.0) * TAU * 0.8)), 2.0) * smoothstep(0.0, 0.2, e) * (0.5 + 0.8 * s),
		func(e: float): return smoothstep(0.10, 0.25, e) * (1.0 - smoothstep(0.75, 1.0, e)))
	# lif katmanları: çapraz çapraz, alttan üste örülür
	const N := 16
	for i in N:
		var kat := i % 2
		var sr := i / 2
		var e0 := 0.25 + i * 0.045
		I.serit(pj, 2.1, (0.034 - 0.006 * kat) * bs, [ET, [Color("98583E"), Color("E69A53"), Color("FFE2B8")]][kat], func(w: float) -> Array:
			var e := w * 2.1 - e0
			if e <= 0.0:
				return []
			var q: Array = yara.call()
			var f: Vector3 = q[1]
			var x := f.cross(UP)
			var h := (sr - 3.5) * 0.030 * bs
			var eg := 0.65 if kat == 0 else -0.65
			var g := smoothstep(0.0, 0.18, e)
			var o := []
			for j in 12:
				var s := (j / 11.0 * g) * 2.0 - 1.0
				if kat == 1:
					s = -s
				var yx := s * 0.105 * bs * sqrt(maxf(0.05, 1.0 - pow((sr - 3.5) / 4.4, 2.0)))
				o.append((q[0] as Vector3) + x * yx + UP * (h + yx * eg * 0.6) - f * (yx * yx * 2.6 / bs - 0.012 - 0.004 * kat - 0.006 * sin(s * 14.0 + kat * PI)))
			return o, {"mod": 0.0, "incel": 0.5, "sa": func(w: float, _s): return 1.0 - smoothstep(0.72 + 0.012 * (N - i), 0.80 + 0.012 * (N - i), w)})
	pj.after(0.8, func():
		var x = VFX.canli(kt)
		if x != null and pj.live(x):
			pj.heal(x, x.max_hp * 0.4)
			I.nokta(pj, yara.call()[0], 0.24 * bs, ISI, 0.05, 0.05, 0.30)
			J.bosal(x.global_position, 1.3))
	J.kasil(c.global_position, 1.2)
	Sfx.play("heal", c.global_position, 0.8)


# ------------------------------------------------------------------ 412 Tarenpū Jirenpō
static func tarenpu_jirenpo(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 24.0)
	pj.busy(c, 1.6)
	pj._face(c, tt)
	pj._jugo_piston(c, 1.6, 1.4)
	var kc := [c]
	var kt := [tt]
	var d0: Vector3 = c.face_dir()
	const M := 6   # göbekte bir, çevresinde beş namlu
	var atis := []
	for k in M:
		atis.append(-9.0)
	var AG := []
	for k in M:
		AG.append(c.global_position + UP + d0)
	var bas := Combat.saat_ms()
	var nis := func(b: Transform3D) -> Vector3:
		var x = VFX.canli(kt)
		return ((x.global_position + UP * 1.1 - b.origin).normalized() if x != null else d0)
	for k in M:
		var kok := Node3D.new()
		var n = I.mi(J._namlu(), J.et(0.60, 3.2, 0.5))
		kok.add_child(n)
		n.scale = Vector3(0.36, 0.62, 0.36) * (1.15 if k == 0 else 1.0)
		var yp = I.mi(J.plaka(0.52, 0.12, 0.30), J.et(2.0, 2.4))   # nilüfer yaprağı: namlunun dış yüzünde
		kok.add_child(yp)
		yp.visible = k > 0
		yp.scale = Vector3(0.34, 0.66, 0.28)
		yp.position = Vector3(0, 0.02, 0.10)
		J.isit(n, 0.28, 1.2)
		J.isit(yp, 0.12, 0.5)
		var a := (k - 1) * TAU / 5.0 + 0.3
		var gp_ := [0.0]
		J.bagla(pj, c, "RightLowerArm", kok, 1.62, func(b: Transform3D, el: float) -> Transform3D:
			var y: Vector3 = nis.call(b)
			var Bz := J._yon(y, UP)
			var ds := Bz * Vector3(cos(a), 0, sin(a)) if k > 0 else UP
			var ay := 0.0 if k == 0 else smoothstep(0.12, 0.32, el) * (1.0 - smoothstep(1.42, 1.58, el)) * 0.62   # dışa yatar
			var gec: float = (Combat.saat_ms() - bas) / 1000.0 - float(atis[k])
			var tep := exp(-gec * 11.0) if gec >= 0.0 else 0.0   # her namlu kendi geri tepmesini oynar
			gp_[0] = tep
			var e := (y + ds * (ay + 0.10 * tep)).normalized() if k > 0 else y
			var v := J._ac(el - 0.02 * k, 1.60, 0.20, 0.16)
			var o := b.origin + y * 0.06 + ds * (0.105 if k > 0 else 0.0) - e * 0.20 * tep
			AG[k] = o + e * 0.62 * v
			return Transform3D(J._yon(e, ds) * Basis.from_scale(Vector3(1.0 + 0.18 * tep, 1.0 - 0.10 * tep, 1.0 + 0.18 * tep) * v), o))
	J.omuz(pj, c, 1.6, 1.25)
	var ni := {"RightUpperArm": Vector3(-0.25, -0.45, 0.60), "RightLowerArm": Vector3(0.02, -0.02, 1.0)}
	var des := {"LeftUpperArm": Vector3(-0.15, -0.60, 0.78), "LeftLowerArm": Vector3(-0.62, 0.10, 0.78)}
	var Q := [J.K(0.0, 0.2, 0, 5, J.G_R, J.G_L, LG.FIGHT), J.K(0.26, 0.66, 18, 10, ni, des, LG.SHIFT)]
	for k in 9:
		Q.append(J.K(0.35 + k * 0.12, 0.68, 20, 8 - (k % 2) * 3, ni, des, LG.SHIFT))
		Q.append(J.K(0.39 + k * 0.12, 0.72, 13, -3, ni, des, LG.SHIFT))
	Q.append(J.K(1.62, 0.2, 0, 5, J.G_R, J.G_L, LG.FIGHT))
	J.poz(pj, c, 1.62, 0.35, Q)
	J.kasil(c.global_position, 0.9)
	for k in 9:
		pj.after(0.35 + k * 0.12, func():
			if not pj.live(c):
				return
			var o: Vector3 = pj.hand_pos(c)
			var dir: Vector3 = pj.aim_at(c, tt, o).rotated(UP, randf_range(-0.12, 0.12))
			var nm: int = [1, 3, 5, 2, 4, 0, 1, 4, 2][k]
			atis[nm] = (Combat.saat_ms() - bas) / 1000.0
			var agz: Vector3 = AG[nm]
			_alaz(pj, agz, dir, 0.42)
			var top := Node3D.new()
			var ic = I.mi(I.cached("jug3_mermi", func(): return J.doner([[-0.62, 0.0], [-0.30, 0.10], [0.0, 0.20], [0.18, 0.225], [0.32, 0.17], [0.40, 0.0]], 12, 0.05)), J.et(2.0, 3.5, 0.6))
			top.add_child(ic)
			ic.basis = J._yon(dir, UP) * Basis.from_scale(Vector3(0.85, 1.0, 0.85))
			ic.set_instance_shader_parameter("isi", 1.0)
			ic.position = agz - o
			ic.create_tween().tween_property(ic, "position", Vector3.ZERO, 0.10)
			I.nokta(pj, Vector3.ZERO, 0.42, ISI, 0.02, 1.2, 0.05, {"ana": ic})
			var ki := [ic]
			var iz := [agz]
			I.serit(pj, 0.9, 0.17, ISI, func(_u: float) -> Array:
				var x = VFX.canli(ki)
				if x != null and x.is_inside_tree():
					iz.append(x.global_position)
				else:
					iz.pop_front()
				if iz.size() > 9:
					iz.pop_front()
				return iz.duplicate() if iz.size() > 2 else [], {"sa": func(_u, s): return s * 0.9})
			pj.shot(c, o, dir, 30.0, top, pj.inf(c, "tarenpu_jirenpo", 0.35, {"knock": 5.0, "kind": "heavy"}), tt, false, 1.2, func(pp, _h):
				J.carp(pj, pp, dir, 0.55))
			Sfx.play("th_steam", o, 1.2 + 0.05 * (k % 3), 0.5)
			Sfx.play("boom", o, 1.5))


## Namlu ağzı: üç kopuk alaz dili ve bir an parlayan öz
static func _alaz(pj, p: Vector3, d: Vector3, s: float) -> void:
	I.nokta(pj, p, s * 0.8, ISI, 0.01, 0.02, 0.07, {"yildiz": 1.0})
	var x := d.cross(UP).normalized()
	var y := x.cross(d)
	for k in 3:
		var a := k * TAU / 3.0 + randf()
		var v := (d + (x * cos(a) + y * sin(a)) * 0.45).normalized()
		LazyFx.g("IntonV2").ciz(pj, p, p + v * s * randf_range(1.2, 1.9), 0.10, 0.16 * s, ISI)
