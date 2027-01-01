class_name ChinoikeV2
## Chinoike (klan 026-028). Oynanış sayıları eskisiyle aynı; ejder = üst üste binen ağır kan lobları, ayrı çene, kopan sıvı köprüler.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const K = preload("res://scripts/combat/fx/lib/kum_lib.gd")
const Y = preload("res://scripts/combat/fx/yang_v2.gd")
const UP := Vector3.UP
const KANR := [Color("410E22"), Color("A3223C"), Color("F47977")]
const KARA := [Color("0E070C"), Color("2A0F1C"), Color("6E2238")]
const ZMOR := [Color("2B1038"), Color("7D3AA0"), Color("E3B4FA")]

## Ağır sıvı gövde: UV.x boyunca akan, üst üste binen damla biçimli loblar
const KAN_SH := """
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_opaque, shadows_disabled;
""" + I.RENK + """
uniform float sik = 9.0;
uniform float akis = 1.1;
uniform float kabar = 0.10;
instance uniform float bas = 1.0;
instance uniform float kuy = 0.0;
instance uniform float yakin = 1.4;
instance uniform float parla = 0.0;
varying vec3 lp;
varying float lb;
varying vec3 wn;
""" + I.GUR + """
float lob(vec3 p, float u) {
	float n = ivn(p * 1.7 + vec3(0.0, 0.0, 4.0));
	float f = fract(u * sik - TIME * akis + n * 1.3);
	return pow(f, 2.2) * (1.0 - smoothstep(0.88, 1.0, f));   // yavaş kalkan, aniden kapanan dudak
}
void vertex() {
	float k = bas >= 1.0 ? 1.0 : smoothstep(bas, bas - 0.10, UV.x);
	if (kuy > 0.0) {
		k *= smoothstep(kuy, kuy + 0.12, UV.x);
	}
	lb = lob(VERTEX, UV.x);
	vec3 olc = vec3(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz), length(MODEL_MATRIX[2].xyz));
	VERTEX = mix(CUSTOM0.xyz, VERTEX, k) + NORMAL * lb * kabar * k / max(olc.x, 0.01);
	lp = VERTEX;
	wn = normalize(MODEL_NORMAL_MATRIX * NORMAL);
}
void fragment() {
	if (UV.x > bas || UV.x < kuy) {
		discard;
	}
	float l = lob(lp, UV.x);
	float fr = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float ust = wn.y * 0.5 + 0.5;
	vec3 col = mix(c0, c1, smoothstep(0.10, 0.75, l * 0.75 + ust * 0.45));
	col = mix(col, c0 * 0.8, (1.0 - smoothstep(0.0, 0.10, l)) * 0.55);          // lobun altına düşen koyu gölge
	float isl = smoothstep(0.62, 0.80, l) * smoothstep(0.45, 0.85, ust);
	col = mix(col, c2, isl * 0.85);
	col = mix(col, c1 * 1.25, smoothstep(0.65, 1.0, fr) * 0.5);
	float nk = ivn(lp * 5.0 + vec3(0.0, TIME, 0.0));
	col = mix(col, c2 * 1.25, smoothstep(0.74, 0.80, nk) * smoothstep(0.6, 0.95, ust) * 0.8);   // ıslak parlama
	ALBEDO = mix(col, c2 * 1.2, parla);
	ALPHA = smoothstep(yakin * 0.4, yakin, -VERTEX.z);
}
"""

## Bakujin: beden kapkara maddeyle kaplanır, ışık göğüsten dışa doğru çatlar
const CATLAK_SH := """
shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
""" + I.RENK + """
uniform float kap = 0.0;
uniform float ac = 0.0;
uniform vec3 orta = vec3(0.0);
uniform float sis = 0.0;
varying vec3 w;
""" + I.GUR + """
void vertex() {
	VERTEX += NORMAL * (0.004 + sis * 0.05 * ivn(VERTEX * 9.0 + TIME));
	w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz - orta;
}
vec2 voro(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	float a = 9.0;
	float b = 9.0;
	for (int x = -1; x <= 1; x++) for (int y = -1; y <= 1; y++) for (int z = -1; z <= 1; z++) {
		vec3 g = vec3(float(x), float(y), float(z));
		vec3 o = vec3(ih(i + g), ih(i + g + 7.0), ih(i + g + 13.0));
		float d = length(g + o - f);
		if (d < a) { b = a; a = d; } else if (d < b) { b = d; }
	}
	return vec2(a, b);
}
void fragment() {
	float r = length(w * vec3(1.0, 0.75, 1.0));
	float n = ivn(w * 7.0);
	float k = smoothstep(0.0, 0.10, kap * 1.5 - r - n * 0.2);
	vec2 v = voro(w * 5.0 + vec3(n * 0.9));
	float kl = mix(0.012, 0.085, smoothstep(0.35, 0.75, ivn(w * 4.0 + 9.0)));   // kalınlığı değişen, yer yer kopuk yarık
	float iz = 1.0 - smoothstep(kl * 0.3, kl, v.y - v.x);
	float hale = 1.0 - smoothstep(0.0, 0.30, v.y - v.x);
	float g = smoothstep(0.0, 0.25, ac * 1.4 - r);
	vec3 col = mix(c0, c1, n * 0.6);
	vec3 isik = mix(vec3(0.75, 0.10, 0.20), vec3(1.0, 0.62, 0.45), smoothstep(0.3, 1.1, ac - r * 0.6));
	ALBEDO = mix(col + vec3(0.42, 0.04, 0.10) * hale * g * 0.7, isik * 1.25, iz * g);
	ALPHA = k;
}
"""


static func _m(kod: String, ad: String, pal: Array, kw := {}, ortak := true) -> ShaderMaterial:
	var f = func():
		var m = ShaderMaterial.new()
		m.shader = I.cached("chi_sh_" + ad, func():
			var s = Shader.new()
			s.code = Game.sh(kod)
			return s)
		for i in 3:
			m.set_shader_parameter("c%d" % i, pal[i])
		for q in kw:
			m.set_shader_parameter(q, kw[q])
		return m
	return I.cached("chi_%s_%s_%s" % [ad, pal[1].to_html(), str(kw)], f) if ortak else f.call()


static func kan(kw := {}, pal := KANR) -> ShaderMaterial:
	return _m(KAN_SH, "kan", pal, kw)


static func _goz(pj, c: Node3D, dur: float) -> void:   # Ketsuryūgan: iki gözde kızıl nokta
	var ba = pj.bone_attach(c, "Head")
	if ba == null:
		return
	for s in [-1.0, 1.0]:
		var n = I.nokta(pj, Vector3(s * 0.032, 0.065, 0.10), 0.06, KANR, 0.08, dur - 0.3, 0.2, {"yildiz": 0.5, "ana": ba})
		n.scale = Vector3.ONE * 0.06
	pj.free_after(dur, ba)


## Yaradan / bilekten akan kan: kalın akıntı
static func kan_akis(pj, a: Vector3, b: Vector3, r: float, sn: float, kemer := 0.6) -> void:
	var P = []
	var R = []
	for i in 9:
		var u = i / 8.0
		P.append((b - a) * u + UP * sin(PI * u) * kemer + (b - a).cross(UP).normalized() * sin(u * 6.0) * 0.12)
		R.append(r * (0.4 + 0.8 * u))
	var n = I.mi(I.boru(P, R, 10), kan({"sik": 5.0, "akis": 3.0, "kabar": 0.05}))
	I.koy(pj, n, a)
	I.git(n, "bas", 0.0, 1.0, sn)
	I.git(n, "kuy", 0.0, 1.0, sn, sn * 0.9)
	I.sil(n, sn * 2.0 + 0.05)


static func damla(pj, p: Vector3, n: int, hiz: float, s := 0.10, yon := Vector3.ZERO, pal := KANR) -> void:
	var T = []
	for i in n:
		var d = (Vector3(randf_range(-1, 1), randf_range(-0.2, 1), randf_range(-1, 1)).normalized() + yon).normalized()
		T.append([d * hiz * randf_range(0.35, 1.0), s * randf_range(0.5, 1.4)])
	var g = pj.gp(p).y
	var x = I.suru(pj, K.topak(1), pal, n, 0.9, func(i: int, u: float) -> Array:
		var t = u * 0.9
		var v: Vector3 = T[i][0] + Vector3.DOWN * 16.0 * t
		var q = p + T[i][0] * t + Vector3.DOWN * 8.0 * t * t
		var e = 1.0
		if q.y < g + 0.04:
			q.y = g + 0.04
			v = Vector3.RIGHT
			e = 0.25
		var y = v.normalized()
		var z = y.cross(Vector3.RIGHT if absf(y.x) < 0.9 else UP).normalized()
		return [Transform3D(Basis(y.cross(z), y, z) * Basis.from_scale(Vector3(0.7, 1.7, 0.7) * T[i][1] * (1.0 - smoothstep(0.7, 1.0, u)) * (Vector3(1.6, 1.0, 1.6) if e < 1.0 else Vector3.ONE)), q), 0.5, 1.0])
	x.material_override = K.mat("tane", {}, pal)


## Ejder başı: -Z'ye bakar, boy ~1.6; "cene" menteşeli
static func bas_kur(s: float) -> Node3D:
	var r = Node3D.new()
	var m = kan({"sik": 2.2, "akis": 0.5, "kabar": 0.035})
	var ek = func(ana: Node3D, ad: String, P: Array, R: Array, yas := 1.0, mt: Material = m) -> MeshInstance3D:
		var n = I.mi(I.cached("chi_bas_" + ad, func(): return I.boru(P, R, 16, yas)), mt)
		ana.add_child(n)
		n.set_instance_shader_parameter("yakin", 1.0)
		return n
	ek.call(r, "kafa", [Vector3(0, 0.02, 0.75), Vector3(0, 0.10, 0.40), Vector3(0, 0.17, 0.02), Vector3(0, 0.10, -0.38), Vector3(0, 0.07, -0.78), Vector3(0, 0.05, -1.02)], [0.40, 0.44, 0.42, 0.30, 0.22, 0.12], 0.72)
	for q in [-1.0, 1.0]:
		var t = "s" if q > 0 else "l"
		ek.call(r, "kas" + t, [Vector3(q * 0.10, 0.34, -0.42), Vector3(q * 0.27, 0.42, -0.10), Vector3(q * 0.36, 0.40, 0.30)], [0.03, 0.10, 0.05])
		ek.call(r, "boy" + t, [Vector3(q * 0.20, 0.36, 0.12), Vector3(q * 0.34, 0.66, 0.42), Vector3(q * 0.40, 0.78, 0.85), Vector3(q * 0.34, 0.76, 1.30)], [0.12, 0.10, 0.06, 0.012])   # geriye akan boynuz
		ek.call(r, "yel" + t, [Vector3(q * 0.30, 0.10, 0.25), Vector3(q * 0.58, 0.16, 0.55), Vector3(q * 0.74, 0.05, 1.05)], [0.13, 0.09, 0.012], 0.5)
		ek.call(r, "yel2" + t, [Vector3(q * 0.30, -0.08, 0.30), Vector3(q * 0.52, -0.14, 0.62), Vector3(q * 0.58, -0.30, 1.00)], [0.11, 0.07, 0.012], 0.5)
		ek.call(r, "bur" + t, [Vector3(q * 0.08, 0.20, -0.80), Vector3(q * 0.13, 0.24, -0.93), Vector3(q * 0.10, 0.14, -1.04)], [0.05, 0.08, 0.03])
		ek.call(r, "biy" + t, [Vector3(q * 0.14, 0.08, -0.92), Vector3(q * 0.44, 0.22, -0.78), Vector3(q * 0.66, 0.10, -0.25), Vector3(q * 0.78, 0.22, 0.45)], [0.035, 0.030, 0.022, 0.006])
		var g = ek.call(r, "goz" + t, [Vector3(q * 0.20, 0.25, -0.40), Vector3(q * 0.30, 0.29, -0.24), Vector3(q * 0.35, 0.33, -0.05)], [0.012, 0.045, 0.010], 1.0, I.mat("govde", [Color("C8952E"), Color("FFD76A"), Color("FFF7D0")]))
		g.set_instance_shader_parameter("parla", 0.6)
		for k in 4:   # üst dişler: donmuş damlalar
			ek.call(r, "dis%s%d" % [t, k], [Vector3(q * (0.13 + k * 0.035), -0.02, -0.92 + k * 0.20), Vector3(q * (0.13 + k * 0.035), -0.12, -0.93 + k * 0.20), Vector3(q * (0.12 + k * 0.03), -0.22 + k * 0.02, -0.90 + k * 0.20)], [0.05, 0.035, 0.004], 1.0, I.mat("govde", [Color("A3223C"), Color("F47977"), Color("FFE4DE")]))
	ek.call(r, "agiz", [Vector3(0, -0.05, 0.35), Vector3(0, -0.04, -0.10), Vector3(0, -0.02, -0.80)], [0.30, 0.27, 0.13], 0.55, I.mat("govde", [Color("0B0306"), Color("1C060C"), Color("3A0E18")]))   # koyu ağız boşluğu
	var ce = Node3D.new()
	ce.name = "cene"
	r.add_child(ce)
	ce.position = Vector3(0, -0.12, 0.28)
	ek.call(ce, "alt", [Vector3(0, 0.0, 0.12), Vector3(0, -0.09, -0.30), Vector3(0, -0.07, -0.78), Vector3(0, 0.0, -1.14)], [0.26, 0.25, 0.17, 0.07], 0.55)
	ek.call(ce, "dil", [Vector3(0, 0.08, -0.20), Vector3(0, 0.10, -0.60), Vector3(0, 0.16, -0.95)], [0.10, 0.08, 0.02], 0.4, I.mat("govde", [Color("5A1226"), Color("C23A55"), Color("FFA8A4")]))
	for q in [-1.0, 1.0]:
		for k in 3:
			ek.call(ce, "adis%d%d" % [int(q), k], [Vector3(q * (0.12 + k * 0.03), 0.0, -1.02 + k * 0.24), Vector3(q * (0.12 + k * 0.03), 0.11, -1.03 + k * 0.24), Vector3(q * (0.11 + k * 0.03), 0.19, -1.0 + k * 0.24)], [0.045, 0.03, 0.004], 1.0, I.mat("govde", [Color("A3223C"), Color("F47977"), Color("FFE4DE")]))
	var kp = []   # çeneler arasında gerilip kopan sıvı köprüler
	for k in 4:
		var n = I.mi(I.cached("chi_kopru", func(): return I.boru([Vector3(0, -1, 0), Vector3(0, -0.5, 0), Vector3(0, 0, 0), Vector3(0, 0.5, 0), Vector3(0, 1, 0)], [0.050, 0.022, 0.012, 0.022, 0.050], 8)), kan({"sik": 2.2, "akis": 0.5, "kabar": 0.035}))
		r.add_child(n)
		n.set_instance_shader_parameter("yakin", 1.0)
		kp.append([n, Vector3((-1.0 if k % 2 else 1.0) * (0.12 + 0.02 * k), -0.06, -0.80 + k * 0.17)])
	r.set_meta("kopru", kp)
	r.scale = Vector3.ONE * s
	cene(r, 0.05)
	return r


static func cene(r: Node3D, a: float) -> void:   # a: 0 kapalı, 1 sonuna dek açık
	if not is_instance_valid(r):
		return
	var ce = r.get_node("cene")
	ce.rotation.x = -0.72 * a
	var kp = r.get_meta("kopru")
	for k in kp.size():
		var n = kp[k][0]
		if not is_instance_valid(n):
			continue
		var ust: Vector3 = kp[k][1]
		var alt_: Vector3 = ce.transform * (ust - ce.position + Vector3(0, 0.02, 0))
		var kopma = 0.52 + 0.11 * k   # her köprü başka açıklıkta kopar
		var L = ust.distance_to(alt_)
		n.visible = a < kopma and L > 0.03
		var i = clampf(1.15 - a / kopma, 0.15, 1.0)
		n.transform = Transform3D(Basis.from_scale(Vector3(i * 1.3, L * 0.5, i * 1.3)), (ust + alt_) * 0.5)


## Kan ejderi. pts dünya noktaları (son = varsayılan hedef). Baş ud'ye dek kalkar, bekler, sonra vurur; isir vuruş anında çağrılır.
static func ejder(pj, pts: Array, hedef: Callable, s: float, tk: float, tb: float, tv: float, isir: Callable, kal := 0.45, ud := 0.42) -> void:
	var o: Vector3 = pts[0]
	var P = []
	var R = []
	var B = LazyFx.g("BocekLib")
	for i in 21:
		var u = i / 20.0
		P.append(B.egri(pts, u) - o)
		R.append(s * (0.62 - 0.24 * u) * (0.55 + 0.45 * smoothstep(0.0, 0.10, u)))
	var son: Vector3 = P[20]
	var gov = I.mi(I.boru(P, R, 16), kan({"sik": maxf(4.0, son.length() * 0.85 / s), "akis": 1.6, "kabar": 0.16 * s}))
	gov.extra_cull_margin = 6.0
	I.koy(pj, gov, o)
	gov.set_instance_shader_parameter("bas", 0.0)
	var bs = bas_kur(s)
	I.koy(pj, bs, o)
	var T = tk + tb + tv
	var kn := [gov, bs]
	var dm = {"t": 0.0}
	gov.create_tween().tween_method(func(t: float):
		if not is_instance_valid(kn[0]) or not is_instance_valid(kn[1]):
			return
		var u: float
		if t < tk:
			u = ud * (1.0 - pow(1.0 - t / tk, 2.0))
		elif t < tk + tb:
			u = ud + 0.02 * sin((t - tk) * 9.0)
		else:
			u = lerpf(ud, 1.0, pow((t - tk - tb) / tv, 1.7))
		u = clampf(u, 0.02, 1.0)
		var h: Vector3 = hedef.call() - o   # gövde hedefe göre bütün olarak uyar
		if h.length() > 0.5 and son.length() > 0.5:
			var q = Quaternion(son.normalized(), h.normalized()) if son.normalized().dot(h.normalized()) > -0.99 else Quaternion.IDENTITY
			kn[0].basis = Basis(q).scaled(Vector3.ONE * (h.length() / son.length()))
		var xf: Transform3D = kn[0].global_transform
		var f = u * 20.0
		var i = mini(int(f), 19)
		var p: Vector3 = (P[i] as Vector3).lerp(P[i + 1], f - i)
		var y: Vector3 = P[mini(i + 2, 20)] - P[maxi(i - 1, 0)]
		if u < ud + 0.05 and tb > 0.0:   # beklerken hedefe bakar
			y = y.normalized().lerp((xf.affine_inverse() * (o + h) - p).normalized(), 0.65)
		kn[0].set_instance_shader_parameter("bas", minf(0.999, u + 0.03))
		y = (xf.basis * y).normalized()
		kn[1].global_transform = Transform3D(Basis.looking_at(y, UP if absf(y.y) < 0.97 else Vector3.RIGHT) * Basis.from_scale(Vector3.ONE * s), xf * p - y * 0.25 * s)
		var a = 0.10 + 0.35 * smoothstep(tk * 0.4, tk, t) + 0.55 * smoothstep(tk + tb, tk + tb + tv * 0.55, t)
		a *= 1.0 - smoothstep(T - 0.05, T, t) * 0.85
		cene(kn[1], a)
		if t - dm["t"] > 0.09:
			dm["t"] = t
			damla(pj, xf * p, 3, 1.2, 0.07 * s, Vector3.DOWN), 0.0, T, T)
	pj.after(T, func():
		if not is_instance_valid(kn[1]):
			return
		isir.call(kn[1].global_position)
		damla(pj, kn[1].global_position, 22, 6.0, 0.13 * s)
		I.leke(pj, pj.gp(kn[1].global_position), 1.2 * s, KANR, 0.10, 2.5, 0.8)
		# gövde kuyruktan başa sıvıya çöker
		I.git(kn[0], "kuy", 0.0, 1.0, 0.45, kal * 0.4)
		var tw = kn[1].create_tween()
		tw.tween_interval(kal * 0.4 + 0.22)
		tw.tween_property(kn[1], "scale", Vector3(s * 1.1, 0.02, s * 1.1), 0.22).set_ease(Tween.EASE_IN)
		tw.parallel().tween_property(kn[1], "global_position", pj.gp(kn[1].global_position), 0.22).set_ease(Tween.EASE_IN)
		tw.tween_callback(func():
			if is_instance_valid(kn[1]):
				damla(pj, kn[1].global_position + UP * 0.2, 14, 3.5, 0.10 * s))
		tw.tween_callback(kn[1].queue_free)
		I.sil(kn[0], kal * 0.4 + 0.5))


# ================================================================== 026 Ketsuryūdan
static func ketsuryudan(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.9)
	var id = "ketsuryudan"
	var tt = pj.tg(c, t, 22.0)
	var d = pj._face(c, tt)
	_goz(pj, c, 1.2)
	pj._yama_seal(c)
	var kc := [c]
	var kt := [tt]
	var from: Vector3 = pj._blood_source(c, 16.0)[0]
	var fb: Vector3 = c.global_position + d * 12.0 + UP
	var hed = func() -> Vector3:
		var x = VFX.canli(kt)
		return x.global_position + UP * I.boy(x) * 0.6 if x != null and pj.live(x) else fb
	Sfx.play("water", from, 0.6)
	var g = pj.gp(from)
	I.leke(pj, g, 1.5, KANR, 0.10, 1.4, 0.6)   # yerde toplanan kan gölü
	kan_akis(pj, from, g + UP * 0.05, 0.09, 0.14, 0.0)
	var to: Vector3 = hed.call()
	var sg = d.cross(UP)
	ejder(pj, [g - UP * 0.3, g + UP * 1.5 - d * 0.5 + sg * 0.5, g.lerp(to, 0.40) + UP * 3.2 + sg * 0.9, g.lerp(to, 0.78) + UP * 1.6 - sg * 0.4, to], hed, 0.95, 0.34, 0.06, 0.35, func(p: Vector3):
		var x = VFX.canli(kc)
		if x == null or not pj.live(x):
			return
		Sfx.play("bite", p, 0.7)
		pj.hit(x, hed.call(), 2.2, pj.inf(x, id, 2.8, {"knock": 10.0, "launch": 2.0, "kind": "heavy", "bleed": 4.0, "hitstop": 0.09})))


# ================================================================== 027 Ketsuryū Shōten
static func ketsuryu_shoten(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.6)
	var id = "ketsuryu_shoten"
	var tt = pj.tg(c, t, 24.0)
	var d = pj._face(c, tt)
	_goz(pj, c, 2.5)
	pj._yama_seal(c)
	var kc := [c]
	var src: Array = pj._blood_source(c, 20.0)
	var base: Vector3 = pj.gp(c.global_position + d * 2.0)
	I.leke(pj, base, 3.0, KANR, 0.20, 2.0, 0.6)
	for q in src:
		kan_akis(pj, q, base + UP * 0.2, 0.12, 0.18, 0.9)
	Sfx.play("water", base, 0.5)
	# ortak kızıl gövde: kabarıp boyunlara ayrılan kütle
	var kt = I.mi(I.cached("chi_govde", func(): return I.boru([Vector3(0, -0.5, 0), Vector3(0, 0.1, 0), Vector3(0, 0.8, 0), Vector3(0, 1.5, 0), Vector3(0, 2.0, 0)], [1.9, 1.7, 1.25, 0.95, 0.45], 26)), kan({"sik": 3.0, "akis": -0.9, "kabar": 0.22}))
	I.koy(pj, kt, base)
	kt.scale = Vector3(0.4, 0.05, 0.4)
	var kw = kt.create_tween()
	kw.tween_property(kt, "scale", Vector3.ONE, 0.24).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	kw.tween_interval(1.55)
	kw.tween_property(kt, "scale", Vector3(1.5, 0.02, 1.5), 0.35).set_ease(Tween.EASE_IN)
	kw.tween_callback(kt.queue_free)
	damla(pj, base + UP * 0.5, 18, 5.0, 0.12, UP)
	var list = pj.enemies_near(c, c.global_position, 24.0)
	if tt and not tt in list:
		list.push_front(tt)
	var sg = d.cross(UP)
	for k in 8:
		var kx := [list[k % list.size()] if not list.is_empty() else null]
		var off = Vector3(cos(k * 0.8), 0, sin(k * 0.8)) * 0.6
		var fb: Vector3 = base + d * 8.0 + off * 4.0 + UP
		var hed = func() -> Vector3:
			var x = VFX.canli(kx)
			return x.global_position + UP * 1.1 + off * 0.5 if x != null and pj.live(x) else fb
		var yn = (k - 3.5) / 3.5   # boyunlar farklı yüksekliklere açılır
		var tp = base + sg * yn * 3.4 + UP * (3.0 + 1.5 * cos(yn * 1.4) + 0.7 * sin(k * 2.4)) - d * (0.5 - 0.5 * absf(yn))
		var to: Vector3 = hed.call()
		var bas0 = 0.03 * k
		# ısırık anı eskisiyle aynı: 0.2 + k * 0.1 + 0.6 sn; çeneler sırayla kalkar
		pj.after(0.10 + bas0, func():
			ejder(pj, [base + UP * 0.9, base.lerp(tp, 0.55) + UP * 0.9 + sg * yn * 0.5, tp, tp.lerp(to, 0.55) + UP * 0.6 + sg * yn * 0.6, to], hed, 0.62, 0.30, 0.10 + k * 0.07, 0.30, func(_p: Vector3):
				var x = VFX.canli(kc)
				if x == null or not pj.live(x):
					return
				var p: Vector3 = hed.call()
				Sfx.play("bite", p, 0.8 + k * 0.04)
				for e in pj.enemies_near(x, p, 1.8):
					if not is_instance_valid(e) or e.is_dead():
						continue
					e.take_hit(pj.inf(x, id, 0.6, {"knock": 3.0, "kind": "heavy", "bleed": 3.0, "hitstop": 0.04}))
					pj.st(e, "bind", 0.8), 0.55, 0.50))


# ================================================================== 028 Bakujin
static func _muhur() -> ArrayMesh:   # açık halka + üç çengel
	return I.cached("chi_muhur", func():
		var st = SurfaceTool.new()
		var P = []
		var R = []
		for i in 22:
			var a = i / 21.0 * TAU * 0.86
			P.append(Vector3(cos(a), sin(a), 0))
			R.append(0.10 * (0.4 + 0.6 * sin(PI * i / 21.0)))
		st.create_from(I.boru(P, R, 6, 0.5), 0)
		for k in 3:
			var a = TAU * k / 3.0 + 0.4
			var q = func(x: float, r: float) -> Vector3: return Vector3(cos(a + x), sin(a + x), 0) * r
			st.append_from(I.boru([q.call(0.0, 0.12), q.call(0.25, 0.45), q.call(0.8, 0.66)], [0.15, 0.10, 0.015], 6, 0.5), 0, Transform3D.IDENTITY)
		return st.commit())


static func bakujin_no_jutsu(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 4.0)
	if tt == null:
		if c == Game.player:
			Hud.msg("Bakujin: dokunacak kadar yakın hedef yok", Color(0.85, 0.1, 0.12))
		return
	pj.busy(c, 0.6)
	var id = "bakujin_no_jutsu"
	pj._face(c, tt)
	_goz(pj, c, 1.0)
	pj.anim(c, "jab", 1.8)
	var cw = weakref(c)
	var tw = weakref(tt)
	var iz = {"n": null}
	pj.after(0.15, func():   # dokunuş: küçük mor mühür
		var cc = cw.get_ref()
		var x = tw.get_ref()
		if cc == null or x == null or not pj.live(cc) or not pj.live(x):
			return
		x.take_hit(pj.inf(cc, id, 0.3, {"knock": 0.0, "kind": "light", "hitstop": 0.04, "pierce_guard": true}))
		x.set_meta("bakujin_by", cc.get_instance_id())
		x.set_meta("bakujin_until", Time.get_ticks_msec() + 12000)
		Combat.popup_text(x.global_position + UP * 2.6, "Zehirli chakra!", Color(0.7, 0.1, 0.25))
		Sfx.play("seal", x.global_position, 1.2)
		var h = I.boy(x)
		var y = I.yon2(cc.global_position - x.global_position)
		var gk = I.kemik(x, "UpperChest", 0.72)
		I.nokta(pj, gk + y * 0.22, 0.45, ZMOR, 0.03, 0.05, 0.22, {"yildiz": 0.6})
		var ba = pj.bone_attach(x, "UpperChest")
		var n = I.mi(_muhur(), I.mat("govde", ZMOR))
		n.set_instance_shader_parameter("yakin", 0.6)
		n.set_instance_shader_parameter("parla", 0.35)
		if ba != null:
			ba.add_child(n)
			n.global_transform = Transform3D(Basis.looking_at(-y, UP) * Basis.from_scale(Vector3.ONE * 0.085 * h / 1.8), gk + y * 0.15 * h / 1.8)
			iz["n"] = ba
			I.sil(ba, 12.0)
		else:
			x.add_child(n)
			n.position = UP * h * 0.65
			n.scale = Vector3.ONE * 0.09 * h / 1.8
			iz["n"] = n
			I.sil(n, 12.0)
		n.set_instance_shader_parameter("bas", 0.0)
		I.git(n, "bas", 0.0, 1.0, 0.25))
	var fired = {"v": false}
	pj.every(12.0, 0.1, func(i, _k):   # kanarsa tetiklenir
		var cc = cw.get_ref()
		var x = tw.get_ref()
		if fired["v"] or cc == null or x == null or not pj.live(x) or not x.has_meta("bakujin_until"):
			return
		var bleeding = (x.has_method("has_status") and x.has_status("bleed")) or (x.has_meta("last_wound") and Time.get_ticks_msec() - int(x.get_meta("last_wound")) < 400)
		if i < 3 or not bleeding:
			return
		fired["v"] = true
		Combat.popup_text(x.global_position + UP * 2.6, "Kan tetikledi!", Color(0.2, 0.0, 0.05))
		if is_instance_valid(iz["n"]):
			iz["n"].queue_free()
		pj.st(x, "bind", 0.75)
		_sis(pj, x)
		pj.after(0.75, func():
			var c2 = cw.get_ref()
			var x2 = tw.get_ref()
			if x2 == null or not is_instance_valid(x2):
				return
			var p: Vector3 = x2.global_position + UP * 1.0
			_kara_patla(pj, p)
			pj.shake(0.8)
			Sfx.play("boom", p, 0.8)
			x2.remove_meta("bakujin_until")
			if c2 == null or not pj.live(c2) or not pj.live(x2):
				return
			var mx = float(x2.get("max_hp")) if x2.get("max_hp") != null else 100.0
			var ex = pj.inf(c2, id, 1.0, {"knock": 8.0, "launch": 4.0, "kind": "heavy", "hitstop": 0.12, "pierce_guard": true})
			ex["dmg"] = mx * 0.7   # kurbanı yok eder; Combat.cap_one_shot güçlü hedefte kırpar
			ex["execute"] = true
			x2.take_hit(ex)
			for e in pj.enemies_near(c2, p, 3.5):
				if e != x2 and is_instance_valid(e) and not e.is_dead():
					e.take_hit(pj.inf(c2, id, 1.2, {"knock": 14.0, "launch": 4.0, "kind": "heavy"}))), func():
		var x = tw.get_ref()
		if x != null and is_instance_valid(x) and x.has_meta("bakujin_until"):
			x.remove_meta("bakujin_until"))


static func _sis(pj, x: Node3D) -> void:   # kara madde bedeni kaplar, şişer; ışık içten dışa çatlar
	var L = ["UpperChest", "Chest", "Spine", "LeftUpperArm", "RightUpperArm", "LeftUpperLeg", "RightUpperLeg"]
	var ov = Y._ov(x)
	var m = _m(CATLAK_SH, "catlak", KARA, {"orta": I.kemik(x, "Chest", 0.65)}, false)
	var geri: Callable = Y._kat(x, m)
	pj.create_tween().tween_method(func(u: float):
		if is_instance_valid(x):
			m.set_shader_parameter("orta", I.kemik(x, "Chest", 0.65))
		m.set_shader_parameter("kap", smoothstep(0.0, 0.45, u) * 1.4)
		m.set_shader_parameter("ac", smoothstep(0.35, 1.0, u) * 1.3)
		m.set_shader_parameter("sis", smoothstep(0.2, 1.0, u))
		if ov != null and is_instance_valid(ov):
			for bn in L:
				ov.bulk[bn] = lerpf(1.0, 1.75 if not bn.contains("Leg") and not bn.contains("Arm") else 1.35, u * u), 0.0, 1.0, 0.72)
	pj.after(0.78, func():
		geri.call()
		if ov != null and is_instance_valid(ov):
			for bn in L:
				ov.bulk.erase(bn))


static func _kara_patla(pj, p: Vector3) -> void:
	I.nokta(pj, p, 2.6, [Color("A3223C"), Color("F47977"), Color("FFF2E6")], 0.02, 0.05, 0.20, {"yildiz": 0.4})
	for k in 11:   # dışa fırlayan kara-kızıl sivri kollar
		var d = Vector3(cos(k * 2.4), sin(k * 1.7) * 0.7 + 0.25, sin(k * 2.4)).normalized()
		var L = randf_range(1.4, 2.8)
		var y = d.cross(UP).normalized() * 0.3
		var n = I.mi(I.boru([d * 0.2, d * L * 0.45 + y, d * L * 0.8 + y * 0.6, d * L], [0.22, 0.30, 0.16, 0.01], 9), kan({"sik": 2.0, "akis": -4.0, "kabar": 0.10}, KANR if k % 3 else KARA))
		I.koy(pj, n, p)
		I.git(n, "bas", 0.0, 1.0, 0.10)
		I.git(n, "kuy", 0.0, 1.0, 0.24, 0.12)
		I.sil(n, 0.42)
	damla(pj, p, 26, 9.0, 0.14)
	damla(pj, p, 20, 11.0, 0.17, Vector3.ZERO, KARA)
	I.leke(pj, pj.gp(p), 2.6, KARA, 0.10, 5.0, 1.2)
	for k in 6:
		var a = TAU * k / 6.0
		I.leke(pj, pj.gp(p + Vector3(cos(a), 0, sin(a)) * randf_range(2.0, 3.6)), randf_range(0.3, 0.7), KANR if k % 2 else KARA, 0.2, 4.0, 1.0)
	for k in 7:
		var a = TAU * k / 7.0
		Y._toz(pj, p + Vector3(cos(a), 0.2, sin(a)) * 0.7, 1.3, 1.0, Vector3(cos(a), 0.6, sin(a)) * 1.6, KARA, 0.7)
