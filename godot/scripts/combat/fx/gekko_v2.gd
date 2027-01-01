class_name GekkoV2
## Gekkō (klan 048-055). Oynanış sayıları eskisiyle aynı. Bıçak ağzında ince mavi hilal, koyu sırt, metal uç ayrı.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const K = preload("res://scripts/combat/fx/lib/kum_lib.gd")
const Y = preload("res://scripts/combat/fx/yang_v2.gd")
const UP := Vector3.UP
const AY := [Color("2A344B"), Color("8297BE"), Color("E0EBFF")]
const SIRT := [Color("111828"), Color("2A344B"), Color("6078A4")]
const AGIZ := [Color("8297BE"), Color("E0EBFF"), Color("FFFFFF")]

## Hilal: UV.y 0 dış kesici ağız → 1 iç kenar; iç taraf lif lif çözülür, uçlar en son akar
const HILAL_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
""" + I.RENK + """
instance uniform float fade = 1.0;
instance uniform float bas = 1.0;
instance uniform float kuy = 0.0;
instance uniform float coz = 0.0;
instance uniform float tohum = 0.0;
""" + I.GUR + """
void fragment() {
	float n = ivn(vec3(UV.x * 16.0, UV.y * 1.6 - TIME * 2.2, tohum)) * 0.65 + ivn(vec3(UV.x * 38.0, UV.y * 2.4 - TIME * 3.0, tohum + 4.0)) * 0.35;
	float v = UV.y;
	vec3 col = mix(c2 * 1.2, c1, smoothstep(0.08, 0.42, v));
	col = mix(col, c0, smoothstep(0.45, 0.95, v));
	col = mix(col, c2, smoothstep(0.62, 0.80, n) * (1.0 - smoothstep(0.3, 0.8, v)) * 0.5);
	float al = 1.0 - smoothstep(0.30 - coz * 0.3, 1.0 - coz * 0.7, v + (n - 0.5) * (0.55 + coz));
	al = max(al, (1.0 - smoothstep(0.05, 0.14, v)) * (1.0 - coz));
	al *= smoothstep(kuy - 0.02, kuy + 0.10, UV.x + 0.10 * step(kuy, 0.0)) * (1.0 - smoothstep(bas - 0.08, bas + 0.02, UV.x - 0.10 * step(1.0, bas)));
	ALBEDO = col;
	ALPHA = clamp(al, 0.0, 1.0) * fade * smoothstep(0.5, 1.5, -VERTEX.z);
}
"""

## Kopyanın üstünü örten ay gölgesi: beden karanlık, yalnız ışığın geldiği yan ince gümüş
const GOLGE_SH := """
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_never, shadows_disabled;
""" + I.RENK + """
uniform vec3 yon = vec3(0.6, 0.7, 0.2);
uniform float guc = 1.0;
varying vec3 wn;
void vertex() { wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz); VERTEX += NORMAL * 0.004; }
void fragment() {
	float k = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 1.8);
	float y = smoothstep(0.25, 0.85, dot(normalize(wn), normalize(yon)));
	vec3 col = mix(c0 * 0.45, c1, y * 0.55);
	col = mix(col, c2, k * smoothstep(-0.1, 0.5, dot(normalize(wn), normalize(yon))));
	ALBEDO = col;
	ALPHA = guc * 0.94;
}
"""


static func _duz(d: Vector3) -> Vector3:
	var q = Vector3(d.x, 0, d.z)
	return q.normalized() if q.length() > 0.01 else Vector3.FORWARD


static func hilal_mesh(ac := 1.25, kal := 0.42) -> ArrayMesh:   # tepe noktası orijinde, kesici ağız +Y'ye bakar
	return I.cached("hilal_%.2f_%.2f" % [ac, kal], func():
		var st = SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var N = 36
		var fn = func(i: int, v: float, s: float) -> Vector3:
			var a = lerpf(-ac, ac, float(i) / N)
			var tt = pow(maxf(0.0, cos(a / ac * PI * 0.5)), 0.85) * kal + 0.004
			var r = 1.0 - tt * v
			return Vector3(sin(a) * r, cos(a) * r - 1.0, s * 0.16 * tt * sin(pow(v, 0.7) * PI))
		for s in [-1.0, 1.0]:
			for i in N:
				for j in 5:
					var v0 = j / 5.0
					var v1 = (j + 1) / 5.0
					for w in [[i, v0], [i + 1, v0], [i + 1, v1], [i, v0], [i + 1, v1], [i, v1]]:
						st.set_uv(Vector2(float(w[0]) / N, w[1]))
						st.set_normal(Vector3(0, 0, s))
						st.add_vertex(fn.call(w[0], w[1], s))
		return st.commit())


static func hmat(pal := AY) -> ShaderMaterial:
	return I.cached("hilal_m_" + pal[1].to_html(), func():
		var m = ShaderMaterial.new()
		m.shader = I.cached("hilal_sh", func():
			var s = Shader.new()
			s.code = Game.sh(HILAL_SH)
			return s)
		for i in 3:
			m.set_shader_parameter("c%d" % i, pal[i])
		return m)


## yon: kesici ağzın baktığı yön, eks: uçların ekseni
static func hilal(pj, p: Vector3, yon: Vector3, eks: Vector3, r: float, ac := 1.25, kal := 0.42) -> MeshInstance3D:
	var n = I.mi(hilal_mesh(ac, kal), hmat())
	I.koy(pj, n, p)
	var x = (eks - yon * eks.dot(yon)).normalized()
	n.global_basis = Basis(x, yon.normalized(), x.cross(yon.normalized())).scaled(Vector3.ONE * r)
	n.set_instance_shader_parameter("tohum", randf() * 30.0)
	return n


## Ay ışığı kılıcı: avuçtan +Z'ye uzar; koyu sırt + ondan ayrı duran ince parlak ağız
static func kilic(pj, c: Node3D, sure: float, ac := 0.12) -> Array:
	var ba = pj.bone_attach(c, "RightHand")
	if ba == null:
		return []
	var s = I.mi(I.cached("ay_sirt", func(): return I.boru([Vector3(0, 0.0, -0.16), Vector3(0, 0, 0.0), Vector3(0, 0.0, 0.10), Vector3(0, 0.02, 0.55), Vector3(0, 0.075, 1.0), Vector3(0, 0.12, 1.18)], [0.014, 0.016, 0.013, 0.012, 0.010, 0.002], 8, 2.4)), I.mat("govde", SIRT))
	var a = I.mi(I.cached("ay_agiz", func(): return I.boru([Vector3(0, -0.045, 0.08), Vector3(0, -0.052, 0.30), Vector3(0, -0.034, 0.62), Vector3(0, 0.022, 0.98), Vector3(0, 0.115, 1.24)], [0.003, 0.009, 0.010, 0.009, 0.001], 6, 2.2)), I.mat("govde", AGIZ))
	for n in [s, a]:
		ba.add_child(n)
		n.set_instance_shader_parameter("yakin", 0.6)
	I.git(s, "bas", 0.0, 1.0, ac)
	I.git(a, "bas", 0.0, 1.0, ac, ac * 0.4)
	I.git(s, "kuy", 0.0, 1.0, 0.16, maxf(0.05, sure - 0.16))
	I.git(a, "kuy", 0.0, 1.0, 0.18, sure)   # ağzın ince ucu bilek durduktan sonra kısa süre daha akar
	pj.free_after(sure + 0.25, ba)
	return [s, a, ba]


static func _toz(pj, p: Vector3, n: int, r: float) -> void:   # yavaş inen seyrek ay tozu
	var T = []
	for i in n:
		T.append([p + Vector3(randf_range(-r, r), randf_range(-0.3, 0.8), randf_range(-r, r)), randf() * TAU, randf_range(0.02, 0.045)])
	I.suru(pj, I.kiymik_mesh(), AY, n, 1.1, func(i: int, u: float) -> Array:
		var q = T[i]
		return [Transform3D(Basis.from_euler(Vector3(u * 2.0 + q[1], q[1], 0)).scaled(Vector3(1, 2.4, 1) * q[2]), q[0] + Vector3(sin(u * 4.0 + q[1]) * 0.12, -u * 0.6, 0)), 0.9, sin(u * PI)])


static func _kes(pj, p: Vector3, d: Vector3, s := 1.0, egim := 0.5) -> void:   # temas: ince yarık + iki kopuk uç
	var sg = d.cross(UP)
	sg = sg.normalized() if sg.length() > 0.01 else Vector3.RIGHT
	var ek = (sg * cos(egim) + UP * sin(egim)).normalized()
	LazyFx.g("IntonV2").ciz(pj, p - ek * 0.9 * s, p + ek * 0.9 * s, 0.22, 0.09 * s, AGIZ)
	I.sac(pj, I.kiymik_mesh(), AY, p, int(7 * s), 4.5, 0.4, 0.05, {"dus": 7.0})


# ================================================================== 048 Mikazukigiri
static func gekko_mikazukigiri(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.7)
	var id = "gekko_mikazukigiri"
	var tt = pj.tg(c, t, 20.0)
	var d: Vector3 = pj._face(c, tt)
	kilic(pj, c, 0.5, 0.14)
	I.nokta(pj, pj.hand_pos(c), 0.35, AGIZ, 0.05, 0.06, 0.12, {"yildiz": 0.3})
	pj.anim(c, "slash_c", 2.0)
	var cw = weakref(c)
	pj.after(0.18, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var from: Vector3 = cc.global_position + UP * 1.2 + d * 0.8
		var mm: Vector3 = cc.global_position + UP * 1.15
		LazyFx.g("IntonV2").yay(pj, 0.24, 0.30, AY, func(): return mm, UP, d, func(u: float): return [1.45, lerpf(-0.5, 0.7, minf(1.0, u * 2.0)), lerpf(-0.4, 2.2, minf(1.0, u * 3.5)), 1.0 - smoothstep(0.45, 1.0, u)])
		var h = hilal(pj, from, d, UP, 1.55, 1.20, 0.55)
		var g = hilal(pj, from, d, UP, 1.40, 1.05, 0.30)   # bir an geriden akan ince artçı
		g.set_instance_shader_parameter("fade", 0.45)
		var gy: Vector3 = pj.gp(from)
		LazyFx.g("IntonV2").ciz(pj, gy + UP * 0.05, pj.gp(gy + d * 14.0) + UP * 0.05, 0.75, 0.10, AY)
		var kh := [h, g]
		var S0 = h.scale
		pj.every(0.45, 1.0 / 60.0, func(_i, k):
			if is_instance_valid(kh[0]):
				kh[0].global_position = from + d * 14.0 * k
				kh[0].scale = Vector3(S0.x * (1.0 + 0.10 * k), S0.y * lerpf(1.0, 0.45, k), S0.z)   # yol aldıkça incelir
			if is_instance_valid(kh[1]):
				kh[1].global_position = from + d * maxf(0.0, 14.0 * k - 0.9)
				kh[1].scale = Vector3(1.40, lerpf(1.2, 0.5, k), 1.4), func():
			for q in kh:
				if is_instance_valid(q):
					I.git(q, "coz", 0.0, 1.0, 0.22)
					I.son(q, 0.08, 0.16))
		Sfx.play("swing_sword", from, 1.3)
		var hitk = {}
		pj.every(0.45, 0.03, func(_i, k):
			var c2 = cw.get_ref()
			if c2 == null or not pj.live(c2):
				return
			for e in pj.enemies_near(c2, from + d * 14.0 * k, 1.5):
				if hitk.has(e.get_instance_id()):
					continue
				hitk[e.get_instance_id()] = true
				_kes(pj, e.global_position + UP * 1.1, d, 1.0, 1.35)
				e.take_hit(pj.inf(c2, id, 1.3, {"knock": 6.0, "kind": "heavy", "bleed": 3.0, "hitstop": 0.06, "dir": d}))))


# ================================================================== 049 Mangetsu Senpū
static func gekko_mangetsu_senpu(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 0.7)
	var id = "gekko_mangetsu_senpu"
	kilic(pj, c, 0.45, 0.06)
	pj.anim(c, "slash_b", 1.8)
	var f0 = c.facing if "facing" in c else 0.0
	var cw = weakref(c)
	pj.every(0.3, 1.0 / 60.0, func(_i, k):
		var c2 = cw.get_ref()
		if c2 != null and is_instance_valid(c2) and "facing" in c2:
			c2.facing = f0 + TAU * k)
	var cen: Vector3 = c.global_position + UP * I.boy(c) * 0.55
	var f = _duz(c.face_dir())
	var sg = f.cross(UP)
	var V = LazyFx.g("IntonV2")
	Sfx.play("swing_sword", cen, 1.0)
	# bel hizasında tek kesik: 0.3 sn'de kapanır, birleşme noktası parlar, oradan iki yana açılarak söner
	V.yay(pj, 0.72, 0.34, AY, func(): return cen, f, sg, func(u: float):
		var s = u * 0.72
		if s < 0.30:
			return [2.35, 0.0, TAU * smoothstep(0.0, 1.0, s / 0.30), 1.0]
		var q = smoothstep(0.38, 0.72, s)
		return [2.35 + q * 0.25, PI * q, TAU - PI * q, 1.0 - q * 0.5])
	V.yay(pj, 0.55, 0.06, AGIZ, func(): return cen + UP * 0.02, f, sg, func(u: float):
		var s = u * 0.55
		return [2.50, maxf(0.0, TAU * minf(1.0, s / 0.30) - 2.4 * (1.0 - smoothstep(0.24, 0.32, s))), TAU * minf(1.0, s / 0.30), 1.0 - smoothstep(0.30, 0.55, s)])
	pj.after(0.29, func():
		var p = cen + f * 2.4
		I.nokta(pj, p, 1.25, AGIZ, 0.03, 0.05, 0.22, {"yildiz": 0.85})
		I.sac(pj, I.kiymik_mesh(), AY, p, 9, 4.0, 0.4, 0.05, {"dus": 5.0})
		_toz(pj, cen, 16, 2.4))
	pj.after(0.15, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		for e in pj.enemies_near(cc, cc.global_position, 3.0):
			var v: Vector3 = e.global_position - cc.global_position
			v.y = 0
			_kes(pj, e.global_position + UP * 1.0, v.normalized() if v.length() > 0.1 else f, 0.9, 0.05)
			e.take_hit(pj.inf(cc, id, 1.2, {"knock": 9.0, "kind": "heavy", "bleed": 2.0, "hitstop": 0.06, "dir": v.normalized() if v.length() > 0.1 else cc.face_dir()})))


# ================================================================== 050 Getsuei Bunshin
static func _isik_seridi(pj, p: Vector3, yn: Vector3, en: float, sure: float, a: float) -> void:   # yukarıdan eğik düşen ince ay ışığı bandı
	I.serit(pj, sure, en, AY, func(_u: float) -> Array:
		var o = []
		for i in 9:
			o.append(p + yn * (1.0 - i / 8.0) * 6.0)
		return o, {"incel": 0.0, "sa": func(u: float, s: float): return a * smoothstep(0.0, 0.55, s) * smoothstep(0.0, 0.12, u) * (1.0 - smoothstep(0.55, 1.0, u))})


static func gekko_getsuei_bunshin(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 14.0)
	pj.busy(c, 1.0)
	var id = "gekko_getsuei_bunshin"
	pj._face(c, tt)
	pj._yama_seal(c)
	if tt == null:
		return
	var cw = weakref(c)
	var tw = weakref(tt)
	var KL = []
	for k in 3:
		var a = k * TAU / 3.0 + 0.5
		var o = Vector3(cos(a), 0, sin(a))
		var p: Vector3 = pj.gp(tt.global_position + o * 1.6)
		# her kopya başka eğimde, başka genişlikte bir ışık şeridinden çıkar
		var yn = (UP + o * [0.55, -0.25, 0.30][k] + o.cross(UP) * [0.10, 0.45, -0.35][k]).normalized()
		_isik_seridi(pj, p, yn, [0.95, 0.60, 1.25][k], 0.95, [0.55, 0.75, 0.42][k])
		I.leke(pj, p, 0.62, SIRT, 0.12, 0.9, 0.35)
		var cl = pj.decoy(c, p, 1.2)
		if cl == null:
			continue
		cl.set_meta("no_smoke", true)
		var m = Y._mal(GOLGE_SH, "ay_golge", AY)
		m.set_shader_parameter("yon", yn)
		Y._kat(cl, m)
		KL.append([weakref(cl), p])
		var md = cl.get("model")
		if md != null and is_instance_valid(md):   # şeridin içinden yükselerek belirir
			md.scale = Vector3(1.0, 0.04, 1.0)
			md.create_tween().tween_property(md, "scale", Vector3.ONE, 0.22).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT).set_delay(k * 0.05)
	for q in KL:
		pj.after(0.26, func():
			var x = q[0].get_ref()
			if x != null and is_instance_valid(x):
				kilic(pj, x, 0.45, 0.10)
				pj.anim(x, "slash_a", 2.0))
	pj.after(0.45, func():
		var cc = cw.get_ref()
		var x = tw.get_ref()
		if cc == null or x == null or not pj.live(cc) or not pj.live(x):
			return
		var q: Vector3 = x.global_position + UP * 1.1
		var V = LazyFx.g("IntonV2")
		for i in KL.size():
			var a: Vector3 = KL[i][1] + UP * [1.7, 0.75, 1.15][i]
			var dr = (q - a).normalized()
			V.ciz(pj, a, q + dr * 1.35, 0.30, [0.20, 0.13, 0.17][i], AY, 0.0, i * 0.02)
			V.ciz(pj, a + UP * 0.03, q + dr * 1.55, 0.24, 0.045, AGIZ, 0.0, i * 0.02)
		pj.after(0.06, func(): I.sac(pj, I.kiymik_mesh(), AY, q, 12, 5.0, 0.45, 0.06, {"dus": 7.0}))
		Sfx.play("swing_sword", x.global_position, 1.2)
		x.take_hit(pj.inf(cc, id, 1.2, {"knock": 4.0, "kind": "heavy", "bleed": 3.0, "stun": 0.4, "hitstop": 0.1, "pierce_guard": true})))


# ================================================================== 051 Tsukimi Iai
static func gekko_tsukimi_iai(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 14.0)
	pj.busy(c, 1.0)
	var id = "gekko_tsukimi_iai"
	var d: Vector3 = pj._face(c, tt)
	pj.anim(c, "crouch", 1.0)
	var cw = weakref(c)
	# çömelme: belde duran kılıcın sırtından kabzadan uca yürüyen tek ince gümüş hat
	var sg = d.cross(UP)
	var bel = func(s: float) -> Vector3:
		var cc = cw.get_ref()
		if cc == null or not is_instance_valid(cc):
			return Vector3.ZERO
		var h: Vector3 = I.kemik(cc, "Hips", 0.42)
		return h - sg * 0.20 + d * 0.28 - (d * 1.05 + UP * 0.24) * s + UP * 0.05 * sin(s * PI)
	for q in 2:
		var pal = SIRT if q == 0 else AGIZ
		I.serit(pj, 0.5, 0.075 if q == 0 else 0.026, pal, func(u: float) -> Array:
			var o = []
			var k = smoothstep(0.0, 0.25, u) if q == 0 else smoothstep(0.15, 0.95, u)
			if k < 0.03:
				return []
			for i in 13:
				o.append(bel.call(i / 12.0 * k) + UP * (0.03 if q == 1 else 0.0))
			return o, {"incel": 0.15})
	pj.after(0.42, func():
		var v = bel.call(1.0)
		if v != Vector3.ZERO:
			I.nokta(pj, v, 0.45, AGIZ, 0.03, 0.02, 0.08, {"yildiz": 0.9}))
	pj.after(0.5, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		kilic(pj, cc, 0.4, 0.02)
		var p0: Vector3 = cc.global_position
		var L = clampf((p0.distance_to(tt.global_position) + 2.0) if tt and is_instance_valid(tt) else 9.0, 4.0, 14.0)
		var p1: Vector3 = pj.gp(p0 + d * L)
		cc.global_position = p1
		if cc is CharacterBody3D:
			cc.velocity = Vector3.ZERO
		pj.anim(cc, "slash_c", 2.4)
		var V = LazyFx.g("IntonV2")
		var y0 = UP * 1.05
		# doğrulurken yatay açılan kesik: başta dar, hedefte en geniş; ardından hat ikiye ayrılır
		V.yay(pj, 0.30, 0.34, AY, func(): return p0 + y0 + d * 0.2, -sg, d, func(u: float): return [1.5, -0.7, lerpf(-0.7, 2.3, minf(1.0, u * 4.0)), 1.0 - smoothstep(0.4, 1.0, u)])
		V.ciz(pj, p0 + y0, p1 + y0, 0.30, 0.05, AGIZ)
		pj.after(0.12, func():
			for s in [-1.0, 1.0]:
				I.serit(pj, 0.42, 0.10, AY, func(u: float) -> Array:
					var o = []
					for i in 19:
						var q = i / 18.0
						o.append(p0.lerp(p1, q) + y0 + UP * s * sin(q * PI) * (0.03 + 0.22 * u))
					return o, {"sa": func(u: float, _s: float): return 1.0 - u})
			_toz(pj, p0.lerp(p1, 0.5) + y0, 12, L * 0.4))
		Sfx.play("swing_sword", p1, 1.5)
		for e in pj.enemies_near(cc, p0.lerp(p1, 0.5), L * 0.5 + 0.5):
			var v: Vector3 = e.global_position - p0
			var along = v.dot(d)
			var perp = v - d * along
			perp.y = 0
			if along > -0.5 and along < L + 0.5 and perp.length() < 1.6:
				_kes(pj, e.global_position + UP * 1.1, d, 1.3, 0.0)
				e.take_hit(pj.inf(cc, id, 2.0, {"knock": 6.0, "kind": "heavy", "bleed": 3.0, "hitstop": 0.12, "pierce_guard": true, "dir": d})))


# ================================================================== 052 Gekka Ranzan
static func gekko_gekka_ranzan(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 9.0)
	pj.busy(c, 1.2)
	var id = "gekko_gekka_ranzan"
	kilic(pj, c, 1.1, 0.10)
	pj._jump_at(c, tt, 0.0, 10.0 if tt and tt.global_position.distance_to(c.global_position) > 2.4 else 1.0)
	var cw = weakref(c)
	var tw = weakref(tt) if tt else null
	var YP = []
	for k in 6:
		pj.after(0.18 + k * 0.15, func():
			var cc = cw.get_ref()
			if cc == null or not pj.live(cc):
				return
			var x = tw.get_ref() if tw else null
			var f: Vector3 = pj._face(cc, x) if x != null and pj.live(x) else cc.face_dir()
			if x != null and pj.live(x) and cc is CharacterBody3D:
				cc.velocity = f * clampf((cc.global_position.distance_to(x.global_position) - 1.6) / 0.12, 0.0, 12.0)
			pj.anim(cc, ["slash_a", "slash_b"][k % 2], 3.0)
			var last = k == 5
			# altı yaprak aynı merkezin çevresinde sırayla açılır, sonuncusuyla birlikte dışa dökülür
			var m: Vector3 = (x.global_position + UP * I.boy(x) * 0.58) if x != null and pj.live(x) else cc.global_position + UP * 1.1 + f * 1.8
			m -= f * 0.45
			var sg = f.cross(UP).normalized()
			var a = PI * 0.5 - k * TAU / 6.0
			var r = sg * cos(a) + UP * sin(a)
			var tn = sg * -sin(a) + UP * cos(a)
			var h = hilal(pj, m + r * 0.95, tn, r, 0.62 + 0.05 * (k % 2), 1.35, 0.62)
			I.git(h, "bas", 0.0, 1.0, 0.07)
			YP.append([h, r])
			LazyFx.g("IntonV2").ciz(pj, m + r * 0.15, m + r * 1.7, 0.14, 0.06, AGIZ)
			if last:
				for q in YP:
					if is_instance_valid(q[0]):
						var n: MeshInstance3D = q[0]
						n.create_tween().tween_property(n, "global_position", n.global_position + q[1] * 0.75 + UP * -0.15, 0.40).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
						I.git(n, "coz", 0.0, 1.0, 0.36, 0.06)
						I.son(n, 0.16, 0.26)
				I.nokta(pj, m, 0.9, AGIZ, 0.02, 0.04, 0.16, {"yildiz": 0.6})
			else:
				I.sil(h, 1.3 - k * 0.15)
			Sfx.play("swing_sword", cc.global_position, 1.2 + k * 0.05)
			Combat.hit_zone(cc, pj.gp(cc.global_position), f, 2.6, 60.0, 2.4, pj.inf(cc, id, 0.95 if last else 0.32, {"knock": 12.0 if last else 1.0, "launch": 3.0 if last else 0.0, "kind": "heavy", "bleed": 1.5, "hitstop": 0.08 if last else 0.02})))


# ================================================================== 053 Shingetsu
static func _daral(pj, c: Node3D, ters: bool) -> void:   # silüet ince hilale daralır (ters: hilalden açılır)
	var k = I.kopya(pj, c, [Color("0C1220"), Color("2A344B"), Color("8297BE")], {})
	var f = _duz(c.face_dir())
	var sg = f.cross(UP)
	var cm = c.get_viewport().get_camera_3d()
	if cm != null:
		sg = _duz(cm.global_basis.x)
	var b: float = I.boy(c)
	var p: Vector3 = c.global_position
	var yn = -sg if not ters else sg
	var h = hilal(pj, p + UP * b * 0.52 + yn * b * 0.42, yn, UP, b * 0.60, 1.30, 0.62)
	var S = h.scale
	var dr = Basis(sg, UP, sg.cross(UP))
	var kh := [k, h]
	pj.every(0.24, 1.0 / 60.0, func(_i, u):
		var q = u if not ters else 1.0 - u
		if is_instance_valid(kh[0]):
			var g = maxf(0.03, 1.0 - q * 1.5)
			kh[0].global_basis = dr * Basis.from_scale(Vector3(g, 1, 1)) * dr.inverse()
			kh[0].global_position = p + yn * b * 0.36 * smoothstep(0.0, 0.7, q)
		if is_instance_valid(kh[1]):
			kh[1].scale = Vector3(S.x * lerpf(1.0, 0.75, q), S.y * maxf(0.03, (1.0 - q) * 1.2 if q > 0.4 else 0.72 * smoothstep(0.0, 0.4, q)), S.z)
			kh[1].set_instance_shader_parameter("fade", smoothstep(0.0, 0.3, q) if not ters else smoothstep(0.0, 0.2, q) * (1.0 - smoothstep(0.92, 1.0, 1.0 - q))), func():
		for x in kh:
			if is_instance_valid(x):
				x.queue_free())


static func gekko_shingetsu(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 14.0)
	pj.busy(c, 0.9)
	var id = "gekko_shingetsu"
	_daral(pj, c, false)
	var m = c.get("model")
	if m:
		m.visible = false
	if tt and tt.has_method("lose_target"):
		tt.lose_target(0.8)
	var cw = weakref(c)
	var tw = weakref(tt) if tt else null
	pj.after(0.5, func():
		var cc = cw.get_ref()
		if cc == null or not is_instance_valid(cc):
			return
		if cc.get("model"):
			cc.model.visible = true
		var x = tw.get_ref() if tw else null
		if x == null or not pj.live(cc) or not pj.live(x):
			return
		var back: Vector3 = (x.face_dir() if x.has_method("face_dir") else (x.global_position - cc.global_position).normalized())
		back.y = 0
		cc.global_position = pj.gp(x.global_position - back.normalized() * 1.3)
		var f: Vector3 = pj._face(cc, x)
		_daral(pj, cc, true)
		kilic(pj, cc, 0.4, 0.04)
		pj.anim(cc, "slash_c", 2.4)
		var mm: Vector3 = cc.global_position + UP * 1.1
		LazyFx.g("IntonV2").yay(pj, 0.28, 0.26, AY, func(): return mm, f.cross(UP), (f + UP * 0.35).normalized(), func(u: float): return [1.45, 0.2, lerpf(0.2, 2.9, minf(1.0, u * 3.5)), 1.0 - smoothstep(0.45, 1.0, u)])
		_kes(pj, x.global_position + UP * 1.15, f, 1.1, 0.35)
		Sfx.play("swing_sword", x.global_position, 1.4)
		x.take_hit(pj.inf(cc, id, 1.8, {"knock": 8.0, "kind": "heavy", "bleed": 3.0, "stun": 0.5, "hitstop": 0.1, "pierce_guard": true})))


# ================================================================== 054 Tsuki no Wa
static func cember_mesh() -> ArrayMesh:   # içi boş ay halkası: ağız kalınlığı çevrede değişir, bir yerde neredeyse kopar
	return I.cached("ay_cember", func():
		var st = SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var N = 72
		var fn = func(i: int, v: float, s: float) -> Vector3:
			var a = TAU * i / N
			var w = 0.05 + 0.23 * pow(0.5 + 0.5 * cos(a), 1.2)
			var r = 1.0 - w * v
			return Vector3(cos(a) * r, s * 0.10 * w * sin(pow(v, 0.7) * PI), sin(a) * r)
		for s in [-1.0, 1.0]:
			for i in N:
				for j in 4:
					var v0 = j / 4.0
					var v1 = (j + 1) / 4.0
					for q in [[i, v0], [i + 1, v0], [i + 1, v1], [i, v0], [i + 1, v1], [i, v1]]:
						st.set_uv(Vector2(0.3 + 0.4 * float(q[0]) / N, q[1] * 0.75))
						st.set_normal(Vector3(0, s, 0))
						st.add_vertex(fn.call(q[0], q[1], s))
		return st.commit())


static func gekko_tsuki_no_wa(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.7)
	var id = "gekko_tsuki_no_wa"
	var tt = pj.tg(c, t, 20.0)
	var d: Vector3 = pj._face(c, tt)
	pj.anim(c, "throw", 1.8)
	var cw = weakref(c)
	var start: Vector3 = pj.hand_pos(c)
	var end: Vector3 = (tt.global_position + UP * 1.0) if tt else start + d * 14.0
	var kok = Node3D.new()
	I.koy(pj, kok, start)
	var h = I.mi(cember_mesh(), hmat())
	kok.add_child(h)
	kok.scale = Vector3.ONE * 0.12
	var sg = d.cross(UP).normalized()
	var hits = {}
	Sfx.play("whoosh", start, 1.4)
	var kr := [kok, h]
	var G = []
	I.serit(pj, 1.25, 0.85, AY, func(_u: float) -> Array:
		var s = Time.get_ticks_msec() * 0.001
		if is_instance_valid(kr[0]) and kr[0].is_inside_tree():
			G.append([s, kr[0].global_position])
		while G.size() > 0 and s - G[0][0] > 0.15:
			G.pop_front()
		var o = []
		for q in G:
			o.append(q[1])
		return o if o.size() > 2 and o[0].distance_to(o[-1]) > 0.6 else [], {"incel": 0.0, "sa": func(_u: float, s: float): return s * s * 0.38})
	pj.every(1.2, 1.0 / 60.0, func(_i, k):
		var r = VFX.canli(kr)
		var cc = cw.get_ref()
		if r == null:
			return
		var back_to: Vector3 = pj.hand_pos(cc) if cc != null and is_instance_valid(cc) else start
		# ilk an avuç üstünde yatay döner ve hızlanır; fırlatılırken düzlemi eğilir
		var p: Vector3 = start.lerp(end, sin(k * PI)) if k < 0.5 else end.lerp(back_to, (k - 0.5) * 2.0)
		if k < 0.10 and cc != null and is_instance_valid(cc):
			p = p.lerp(pj.hand_pos(cc) + UP * 0.22, 1.0 - k * 10.0)
		r.global_position = p
		r.scale = Vector3.ONE * (lerpf(0.12, 0.85, minf(1.0, k * 9.0)) if k < 0.9 else lerpf(0.85, 0.15, (k - 0.9) * 10.0))
		var eg = 0.75 * smoothstep(0.06, 0.16, k) * (1.0 if k < 0.5 else -1.0)
		r.global_basis = Basis(d, eg) * Basis(sg, 0.12)
		r.scale = Vector3.ONE * (lerpf(0.12, 0.85, minf(1.0, k * 9.0)) if k < 0.9 else lerpf(0.85, 0.15, (k - 0.9) * 10.0))
		kr[1].rotate_y(lerpf(0.10, 0.62, smoothstep(0.0, 0.12, k)))
		if cc == null or not pj.live(cc):
			return
		var leg = 0 if k < 0.5 else 1
		for e in pj.enemies_near(cc, p, 1.3):
			var key = "%d_%d" % [e.get_instance_id(), leg]
			if hits.has(key):
				continue
			hits[key] = true
			_kes(pj, e.global_position + UP * 1.05, d, 0.95, 0.7 if leg == 0 else -0.7)
			e.take_hit(pj.inf(cc, id, 0.9, {"knock": 3.0, "kind": "heavy", "bleed": 2.0, "hitstop": 0.05})), func():
		var r = VFX.canli(kr)
		if r != null:
			I.sac(pj, I.kiymik_mesh(), AY, r.global_position, 8, 1.8, 0.35, 0.04)
			r.queue_free())


# ================================================================== 055 Kagetsuki Otoshi
static func gekko_kagetsuki_otoshi(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 12.0)
	pj.busy(c, 1.1)
	var id = "gekko_kagetsuki_otoshi"
	var d: Vector3 = pj._face(c, tt)
	var at: Vector3 = pj.gp(tt.global_position if tt else c.global_position + d * 5.0)
	var p0: Vector3 = c.global_position
	var cw = weakref(c)
	var sd = d.cross(UP).normalized()
	kilic(pj, c, 0.95, 0.12)
	pj.anim(c, "jump", 1.4)
	var hh := [null]
	pj.after(0.33, func():   # tepede doğan dev hilal: kesici ağzı aşağıda, uçları yukarı kıvrık
		var n = hilal(pj, at + UP * 5.2, Vector3.DOWN, sd, 2.6, 1.55, 0.50)
		hh[0] = n
		I.git(n, "bas", 0.0, 1.0, 0.16)
		n.create_tween().tween_property(n, "global_position", at + UP * 3.4, 0.24).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
		I.sil(n, 1.4))
	pj.every(0.6, 1.0 / 60.0, func(_i, k):
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var top = p0.lerp(at - d * 1.2, 0.6) + UP * 5.0
		cc.global_position = p0.lerp(top, k / 0.6) if k < 0.6 else top.lerp(at - d * 1.2, (k - 0.6) / 0.4)
		if cc is CharacterBody3D:
			cc.velocity = Vector3.ZERO, func():
		var n = VFX.canli(hh)
		if n != null:   # orta ağız önce değer, uçlar sonra çöker
			var S: Vector3 = n.scale
			var tw = n.create_tween()
			tw.tween_property(n, "global_position", at - UP * 0.10, 0.06)
			tw.tween_property(n, "scale", Vector3(S.x * 1.35, S.y * 0.40, S.z), 0.13).set_ease(Tween.EASE_OUT)
			I.git(n, "coz", 0.0, 1.0, 0.30, 0.16)
			I.son(n, 0.26, 0.25)
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		pj.anim(cc, "slash_c", 2.2)
		_yarik(pj, at, sd, 3.6)
		Y._tas(pj, at, 14, 6.5, 0.17)
		for s in [-1.0, 1.0]:
			Y._toz(pj, at + sd * s * 0.6 + UP * 0.2, 1.1, 0.9, sd * s * 2.6 + UP * 0.6)
		Sfx.play("swing_sword", at, 0.9)
		pj.shake(0.4)
		for e in pj.enemies_near(cc, at, 2.4):
			_kes(pj, e.global_position + UP * 1.0, d, 1.2, PI * 0.5)
			e.take_hit(pj.inf(cc, id, 1.6, {"knock": 4.0, "launch": -4.0, "kind": "heavy", "bleed": 3.0, "stun": 0.5, "hitstop": 0.12, "pierce_guard": true})))


static func _yarik(pj, at: Vector3, sd: Vector3, L: float) -> void:   # ortadan iki uca açılan yarık; dibinde sönen ay ışığı
	for s in [-1.0, 1.0]:
		var P = []
		var R = []
		var Q = []
		for i in 8:
			var u = i / 7.0
			var q: Vector3 = pj.gp(at + sd * s * L * u + sd.cross(UP) * sin(u * 8.0 + s) * 0.16 * u) - at
			P.append(q + UP * 0.02)
			Q.append(q + UP * 0.07)
			R.append(0.30 * pow(1.0 - u, 0.7) + 0.02)
		var a = I.mi(I.boru(P, R, 6, 0.22, true), I.mat("govde", [Color("17110E"), Color("33241A"), Color("6B4E36")]))
		var r2 = []
		for r in R:
			r2.append(r * 0.34)
		var b = I.mi(I.boru(Q, r2, 5, 0.4), I.mat("govde", AY))
		for n in [a, b]:
			I.koy(pj, n, at)
			I.git(n, "bas", 0.0, 1.0, 0.12)
		I.git(b, "kuy", 0.0, 1.0, 0.7, 0.45)
		I.git(a, "kuy", 0.0, 1.0, 0.8, 2.4)
		I.sil(b, 1.3)
		I.sil(a, 3.4)
