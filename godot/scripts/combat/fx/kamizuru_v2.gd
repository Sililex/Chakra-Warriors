class_name KamizuruV2
## Kamizuru (klan 137-146). Oynanış sayıları eskisiyle aynı. Eşek arısı: ince bel, çizgili ağır karın, iki ayrı saydam kanat çifti;
## balmumu mat, bal parlak. Sürü dalga dalga irtifa değiştirir, kilitlenince aralarda petek boşlukları kalır.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const Y = preload("res://scripts/combat/fx/yang_v2.gd")
const J = preload("res://scripts/combat/fx/jugo_v2.gd")
const LG = preload("res://scripts/combat/style_legs.gd")
const UP := Vector3.UP
const ARI := [Color("563A1E"), Color("D99828"), Color("FDE48A")]
const BAL := [Color("7A3E08"), Color("D98A18"), Color("F7C04A")]
const MUM := [Color("7E5218"), Color("D29A3E"), Color("F2D084")]
const KAYA := [Color("3E342C"), Color("75624F"), Color("A8927A")]
const HONEY_C := Color(1.0, 0.78, 0.25)

const ARI_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_always, shadows_disabled;
""" + I.RENK + """
uniform float cirp = 58.0;
instance uniform float fade = 1.0;
varying vec3 wn;
varying float kan;
void vertex() {
	kan = COLOR.b;
	if (COLOR.b > 0.5) {
		float ph = float(INSTANCE_ID) * 1.7 + COLOR.g * 0.9;
		VERTEX.y += (abs(VERTEX.x) - 0.12) * sin(TIME * cirp + ph) * 0.62;
	}
	wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}
void fragment() {
	vec3 w = wn * (FRONT_FACING ? 1.0 : -1.0);
	float is = clamp(w.y * 0.5 + 0.55, 0.0, 1.0);
	float t = COLOR.r;
	vec3 koyu = c0 * 0.42;
	vec3 col = mix(koyu, c1, smoothstep(0.15, 0.45, t));
	col = mix(col, c2, smoothstep(0.70, 1.0, t));
	col *= mix(0.62, 1.12, is);
	float fr = pow(1.0 - clamp(abs(dot(normalize(NORMAL), normalize(VIEW))), 0.0, 1.0), 2.5);
	col = mix(col, mix(c1, c2, 0.6), fr * 0.45 * smoothstep(0.4, 0.9, is));
	float al = 1.0;
	if (kan > 0.5) {
		float dm = 1.0 - smoothstep(0.02, 0.06, abs(fract(UV.y * 3.0 + UV.x * 0.8) - 0.5) - 0.02);
		float ke = smoothstep(0.80, 0.97, abs(UV.y * 2.0 - 1.0));
		col = mix(vec3(1.0, 0.96, 0.82), c0, clamp(dm * 0.45 + ke * 0.5, 0.0, 1.0));
		al = 0.26 + 0.45 * max(dm * 0.6, ke);
	}
	ALBEDO = col;
	ALPHA = al * fade;
}
"""

const BAL_YER_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
""" + I.RENK + """
instance uniform float k = 0.0;
instance uniform float fade = 1.0;
instance uniform float mat_ = 0.0;
instance uniform float tohum = 0.0;
varying vec3 lp;
""" + I.GUR + """
void vertex() { lp = VERTEX; }
void fragment() {
	float a = UV.x * TAU;
	float lob = 0.62 + 0.38 * ivn(vec3(cos(a) * 2.6 + tohum, sin(a) * 2.6, 3.0));
	float r = UV.y / max(0.02, lob * k);
	if (r > 1.0) { discard; }
	float n = ivn(lp * 2.2 + tohum);
	float ek = smoothstep(1.0, 0.80, r);
	float du = smoothstep(0.70, 0.86, r) * smoothstep(1.0, 0.90, r);
	vec3 col = mix(c0, c1, smoothstep(0.15, 0.75, r * 0.8 + n * 0.35));
	col = mix(col, c2, du * 0.55);
	float par = smoothstep(0.72, 0.80, ivn(vec3(lp.xz * 4.5 + VIEW.xz * 1.8, 5.0 + tohum))) * (1.0 - mat_);
	col = mix(col, vec3(1.0, 0.90, 0.62), par * 0.75 * ek);
	ALBEDO = mix(col, mix(c1, c2, 0.4 + 0.3 * n), mat_ * 0.8);
	ALPHA = ek * fade * 0.94;
}
"""

const MUM_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque, shadows_disabled;
""" + I.RENK + """
instance uniform float bas = 1.0;
instance uniform float fade = 1.0;
varying vec3 lp;
varying vec3 wn;
""" + I.GUR + """
void vertex() { lp = VERTEX; wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz); }
void fragment() {
	float n = ivn(lp * 5.0) * 0.6 + ivn(lp * 17.0) * 0.4;
	if (COLOR.a > bas + (n - 0.5) * 0.10 || n > fade * 1.25) { discard; }
	vec3 w = wn * (FRONT_FACING ? 1.0 : -1.0);
	float is = clamp(w.y * 0.35 + 0.60, 0.0, 1.0);
	float t = COLOR.r * 0.75 + (n - 0.5) * 0.22 + (is - 0.5) * 0.45;
	vec3 col = mix(c0, c1, smoothstep(0.08, 0.45, t));
	col = mix(col, c2, smoothstep(0.55, 0.95, t));
	if (COLOR.g > 0.5) {
		float par = smoothstep(0.58, 0.68, ivn(vec3(lp.xy * 9.0 + VIEW.xy * 2.0, 1.0)));
		col = mix(vec3(0.60, 0.30, 0.05), vec3(0.93, 0.60, 0.13), n);
		col = mix(col, vec3(1.0, 0.95, 0.72), par * 0.9);
	}
	ALBEDO = col;
}
"""

const KAGIT_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque, shadows_disabled;
instance uniform float kor = 0.0;
instance uniform float tohum = 0.0;
varying vec3 wn;
""" + I.GUR + """
void vertex() {
	float g = UV.y;
	VERTEX.y += (sin(TIME * 34.0 - g * 6.0 + tohum) * 0.11 + sin(TIME * 21.0 - g * 9.0 + tohum) * 0.05) * g;
	VERTEX.x += sin(TIME * 27.0 - g * 5.0 + tohum) * 0.05 * g;
}
void fragment() {
	vec2 p = UV;
	float n = ivn(vec3(p * vec2(6.0, 14.0), tohum)) * 0.6 + ivn(vec3(p * vec2(17.0, 36.0), tohum)) * 0.4;
	float uz = min(min(p.x, 1.0 - p.x) * 2.2, (1.0 - p.y) * 1.3);   // uçlardan içeri
	float y = kor * 0.62 - uz + (n - 0.5) * 0.30;
	if (y > 0.22) { discard; }
	vec3 col = mix(vec3(0.96, 0.90, 0.74), vec3(0.87, 0.78, 0.58), n);
	float cv = step(0.10, p.x) * step(p.x, 0.90) - step(0.17, p.x) * step(p.x, 0.83);
	float ya = smoothstep(0.55, 0.60, ivn(vec3(p.x * 9.0, p.y * 11.0, 7.0))) * step(0.26, p.x) * step(p.x, 0.74) * step(0.12, p.y) * step(p.y, 0.88);
	col = mix(col, vec3(0.55, 0.10, 0.05), clamp(cv * 0.8 + ya, 0.0, 1.0));
	col = mix(col, vec3(0.30, 0.12, 0.05), smoothstep(-0.14, 0.02, y));
	col = mix(col, vec3(1.6, 0.62, 0.14), smoothstep(0.02, 0.13, y));
	ALBEDO = col;
}
"""

const KAYA_SH := """
shader_type spatial;
render_mode cull_disabled, depth_draw_opaque, specular_disabled, diffuse_lambert_wrap;
""" + I.RENK + """
instance uniform float fade = 1.0;
varying vec3 lp;
""" + I.GUR + """
void vertex() { lp = VERTEX; }
void fragment() {
	float n = ivn(lp * 2.2) * 0.55 + ivn(lp * 7.0) * 0.30 + ivn(lp * 22.0) * 0.15;
	float hal = abs(fract(lp.y * 2.6 + n * 0.5) - 0.5) * 2.0;
	float t = COLOR.r + (n - 0.5) * 0.9 - smoothstep(0.75, 1.0, hal) * 0.45;
	vec3 col = mix(c0, c1, smoothstep(0.15, 0.55, t));
	col = mix(col, c2, smoothstep(0.68, 1.0, t));
	ALBEDO = col * (COLOR.g > 0.5 ? 0.22 : 1.0);
	ROUGHNESS = 1.0;
}
"""

const LARVA_SH := """
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_opaque, shadows_disabled;
""" + I.RENK + """
instance uniform float yut = 0.0;
varying vec3 wn;
varying float bz;
void vertex() {
	float d = sin(UV.x * 20.0 - TIME * 4.2);   // halkalar kuyruktan başa sırayla büzülür
	bz = d;
	float g = smoothstep(yut - 0.16, yut, UV.x) * smoothstep(yut + 0.16, yut, UV.x);
	vec3 rv = VERTEX - CUSTOM0.xyz;
	VERTEX = CUSTOM0.xyz + rv * (1.0 - 0.13 * max(d, 0.0) + 0.22 * g);
	wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}
void fragment() {
	float hk = abs(fract(UV.x * 8.5) - 0.5) * 2.0;
	float is = wn.y * 0.5 + 0.5;
	vec3 col = mix(c1, c2, smoothstep(0.1, 0.75, is + bz * 0.12));
	col = mix(col, c0, smoothstep(0.80, 1.0, hk) * 0.65);
	col = mix(col, c0 * 0.4, smoothstep(0.965, 0.985, UV.x));
	ALBEDO = col;
}
"""

const KAT_SH := """
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_never, shadows_disabled;
""" + I.RENK + """
uniform float taban = 0.0;
uniform float yuk = 0.0;
varying vec3 wp;
""" + I.GUR + """
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	float h = wp.y - taban;
	float n = ivn(vec3(wp.x * 7.0, wp.y * 2.2 + TIME * 0.35, wp.z * 7.0));
	if (h > yuk + n * 0.25) { discard; }
	float fr = 1.0 - clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0);
	vec3 col = mix(c0, c1, smoothstep(0.15, 0.7, n + fr * 0.4));
	col = mix(col, c2, smoothstep(0.62, 0.95, fr + n * 0.25));
	col = mix(col, vec3(1.0, 0.97, 0.82), smoothstep(0.66, 0.74, ivn(wp * vec3(5.0, 3.0, 5.0) + VIEW * 1.5)) * 0.8);
	ALBEDO = col;
	ALPHA = 0.42 + 0.35 * n + 0.25 * smoothstep(0.9, 0.2, h);
}
"""

## bal bedeni: önce dizler akar, sonra gövde çöker, dipte yayılır
const ERI_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque, shadows_disabled;
""" + I.RENK + """
instance uniform float e = 0.0;
varying vec3 wn;
varying vec3 lp;
""" + I.GUR + """
void vertex() {
	lp = VERTEX;
	float y = VERTEX.y;
	float e1 = smoothstep(0.0, 0.42, e);
	float e2 = smoothstep(0.34, 1.0, e);
	float bacak = min(y, 0.85);
	float ust = max(y - 0.85, 0.0);
	float diz = smoothstep(0.62, 0.45, y) * smoothstep(0.0, 0.3, y);
	float yeni = bacak * (1.0 - e1 * 0.85) + ust * (1.0 - e2 * 0.97);
	float yay_ = 1.0 + e1 * 0.55 * smoothstep(0.5, 0.0, y) + e2 * 1.8 * smoothstep(1.5, 0.0, y) + e1 * (1.0 - e2) * diz * 0.35;
	VERTEX = vec3(VERTEX.x * yay_, yeni * (1.0 - e2 * 0.6), VERTEX.z * yay_ - e1 * (1.0 - e2) * diz * 0.12);
	wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}
void fragment() {
	float n = ivn(vec3(lp.x * 6.0, lp.y * 2.0 + e * 3.0, lp.z * 6.0));
	float fr = 1.0 - clamp(abs(dot(normalize(NORMAL), normalize(VIEW))), 0.0, 1.0);
	vec3 col = mix(c0, c1, smoothstep(0.1, 0.7, n * 0.7 + wn.y * 0.25 + 0.2));
	col = mix(col, c2, smoothstep(0.5, 0.95, fr + n * 0.2));
	col = mix(col, vec3(1.0, 0.92, 0.66), smoothstep(0.74, 0.82, ivn(lp * vec3(9.0, 3.0, 9.0) + VIEW * 1.5)) * 0.7);
	ALBEDO = col;
	ALPHA = 1.0 - smoothstep(0.88, 1.0, e);
}
"""


static func _m(kod: String, ad: String, pal: Array) -> ShaderMaterial:
	return I.cached("kmz_%s_%s" % [ad, pal[1].to_html()], func(): return Y._mal(kod, "kmz_" + ad, pal))


# ------------------------------------------------------------------ arı
static func _tup(st: SurfaceTool, P: Array, R: Array, n: int, ton: Callable, bas := 1.0) -> void:   # renkli tüp; R sayı ya da Vector2
	if n >= 12:   # dev model: ara halkalarla yuvarlanır
		var P2 = []
		var R2 = []
		for i in P.size() - 1:
			var a: Vector3 = P[maxi(i - 1, 0)]
			var b: Vector3 = P[mini(i + 2, P.size() - 1)]
			var r0 = R[maxi(i - 1, 0)]
			var r1 = R[i]
			var r2 = R[i + 1]
			var r3 = R[mini(i + 2, P.size() - 1)]
			r0 = r0 if r0 is Vector2 else Vector2(r0, r0)
			r1 = r1 if r1 is Vector2 else Vector2(r1, r1)
			r2 = r2 if r2 is Vector2 else Vector2(r2, r2)
			r3 = r3 if r3 is Vector2 else Vector2(r3, r3)
			for q in 4:
				P2.append((P[i] as Vector3).cubic_interpolate(P[i + 1], a, b, q / 4.0))
				R2.append((r1 as Vector2).cubic_interpolate(r2, r0, r3, q / 4.0).max(Vector2(0.004, 0.004)))
		P2.append(P[-1])
		R2.append(R[-1])
		P = P2
		R = R2
	var off = int(st.get_meta("n", 0))
	var pn = Vector3.ZERO
	var K = P.size()
	for i in K:
		var tg: Vector3 = (P[mini(i + 1, K - 1)] - P[maxi(i - 1, 0)]).normalized()
		var nx: Vector3 = tg.cross(UP if absf(tg.y) < 0.9 else Vector3.RIGHT).normalized() if pn == Vector3.ZERO else (pn - tg * pn.dot(tg)).normalized()
		pn = nx
		var ny = nx.cross(tg).normalized()
		var r: Vector2 = R[i] if R[i] is Vector2 else Vector2(R[i], R[i])
		var u = float(i) / (K - 1)
		for k in n + 1:
			var a = TAU * k / n
			var o = nx * cos(a) * r.x + ny * sin(a) * r.y
			st.set_color(Color(ton.call(u), 0.0, 0.0, bas))
			st.set_uv(Vector2(u, float(k) / n))
			st.set_normal((nx * cos(a) + ny * sin(a)).normalized())
			st.add_vertex(P[i] + o)
	for i in K - 1:
		for k in n:
			var a = off + i * (n + 1) + k
			for q in [a, a + n + 1, a + 1, a + 1, a + n + 1, a + n + 2]:
				st.add_index(q)
	st.set_meta("n", off + K * (n + 1))


static func _kanat(st: SurfaceTool, sg: float, uz: float, en: float, k0: Vector3, geri: float, no: float) -> void:
	var off = int(st.get_meta("n", 0))
	for i in 9:
		var u = i / 8.0
		var w = en * (0.25 + 0.75 * sin(PI * pow(clampf(u * 0.86 + 0.08, 0.0, 1.0), 1.5)))
		for k in 3:
			var v = k / 2.0
			st.set_color(Color(1.0, no, 1.0, 1.0))
			st.set_uv(Vector2(u, v))
			st.set_normal(UP)
			st.add_vertex(k0 + Vector3(sg * u * uz, u * 0.10, u * uz * geri + (v - 0.35) * w))
	for i in 8:
		for k in 2:
			var a = off + i * 3 + k
			for q in [a, a + 3, a + 1, a + 1, a + 3, a + 4]:
				st.add_index(q)
	st.set_meta("n", off + 27)


static func _st() -> SurfaceTool:
	var st = SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_meta("n", 0)
	return st


static func _on(st: SurfaceTool, n: int) -> void:   # baş + göğüs + bel
	_tup(st, [Vector3(0, -0.03, -0.70), Vector3(0, -0.02, -0.64), Vector3(0, 0.0, -0.52), Vector3(0, 0.02, -0.40), Vector3(0, 0.01, -0.33)], [0.02, Vector2(0.13, 0.12), Vector2(0.20, 0.16), Vector2(0.15, 0.13), 0.07], n, func(u): return 0.55 if u > 0.45 else 0.80)
	_tup(st, [Vector3(0, 0.0, -0.36), Vector3(0, 0.04, -0.26), Vector3(0, 0.07, -0.08), Vector3(0, 0.05, 0.12), Vector3(0, 0.0, 0.24), Vector3(0, -0.02, 0.30)], [0.05, Vector2(0.20, 0.20), Vector2(0.27, 0.26), Vector2(0.23, 0.22), 0.10, 0.04], n, func(u): return 0.10 if u > 0.3 else 0.42)
	_tup(st, [Vector3(0, -0.02, 0.28), Vector3(0, 0.02, 0.36), Vector3(0, 0.0, 0.45)], [0.045, 0.032, 0.05], maxi(5, n - 4), func(_u): return 0.35)
	for sg in [-1.0, 1.0]:
		_tup(st, [Vector3(0.06 * sg, 0.0, -0.66), Vector3(0.15 * sg, 0.04, -0.60), Vector3(0.18 * sg, 0.06, -0.48), Vector3(0.12 * sg, 0.07, -0.40)], [0.02, Vector2(0.045, 0.07), Vector2(0.045, 0.07), 0.02], 6, func(_u): return 0.0)   # göz
		_tup(st, [Vector3(0.05 * sg, 0.09, -0.62), Vector3(0.12 * sg, 0.24, -0.72), Vector3(0.22 * sg, 0.20, -0.92)], [0.018, 0.014, 0.010], 4, func(_u): return 0.05)
		_tup(st, [Vector3(0.08 * sg, -0.08, -0.66), Vector3(0.09 * sg, -0.13, -0.78), Vector3(0.02 * sg, -0.14, -0.85)], [0.030, 0.022, 0.003], 4, func(_u): return 0.35)


static func _karin(st: SurfaceTool, n: int, kivir: float) -> void:   # menteşe (0,0,0): ağır, aşağı kıvrık, iğneli
	var P = []
	var R = []
	var K = 15
	var p = Vector3.ZERO
	var a = 0.10
	for i in K:
		var u = float(i) / (K - 1)
		P.append(p)
		R.append(maxf(0.012, 0.27 * pow(sin(PI * clampf(0.04 + u * 0.90, 0.0, 1.0)), 0.72) * (1.0 - 0.32 * u)))
		a = 0.10 + kivir * u
		p += Vector3(0, -sin(a), cos(a)) * (0.96 / (K - 1))
	_tup(st, P, R, n, func(u): return (0.62 if fposmod(u * 5.2 + 0.15, 1.0) < 0.56 else 0.02) if u < 0.93 else 0.0)
	var d = Vector3(0, -sin(a), cos(a))
	_tup(st, [p - d * 0.03, p + d * 0.12, p + d * 0.27], [0.024, 0.014, 0.001], 5, func(_u): return 0.0)


static func ari_mesh() -> ArrayMesh:   # sürü arısı (tek parça, ucuz); -Z ileri, boy ~2
	return I.cached("kmz_ari", func():
		var st = _st()
		_on(st, 7)
		var s2 = _st()
		_karin(s2, 8, 0.85)
		var o = SurfaceTool.new()
		o.begin(Mesh.PRIMITIVE_TRIANGLES)
		for sg in [-1.0, 1.0]:
			for k in 3:
				_tup(st, [Vector3(0.12 * sg, -0.12, -0.18 + k * 0.14), Vector3(0.30 * sg, -0.20, -0.14 + k * 0.17), Vector3(0.26 * sg, -0.44, 0.02 + k * 0.20)], [0.026, 0.020, 0.008], 3, func(_u): return 0.05)
			_kanat(st, sg, 0.98, 0.32, Vector3(0.13 * sg, 0.24, -0.12), 0.42, 0.0)
			_kanat(st, sg, 0.66, 0.26, Vector3(0.13 * sg, 0.20, 0.06), 0.72, 1.0)
		o.append_from(st.commit(), 0, Transform3D.IDENTITY)
		o.append_from(s2.commit(), 0, Transform3D(Basis.IDENTITY, Vector3(0, 0, 0.44)))
		return o.commit())


## Dev eşek arısı: karnı, altı bacağı ayrı oynar. meta: karin, bacak[6] (kalça düğümü, diz düğümü, taraf, sıra)
static func dev_ari(s: float) -> Node3D:
	var k = Node3D.new()
	var g = Node3D.new()
	k.add_child(g)
	g.scale = Vector3.ONE * s
	var m = I.cached("kmz_dev_mat", func():
		var q = Y._mal(ARI_SH, "kmz_ari", ARI)
		q.set_shader_parameter("cirp", 40.0)
		return q)
	g.add_child(I.mi(I.cached("kmz_dev_on", func():
		var st = _st()
		_on(st, 16)
		for sg in [-1.0, 1.0]:
			_kanat(st, sg, 1.10, 0.34, Vector3(0.13 * sg, 0.24, -0.12), 0.38, 0.0)
			_kanat(st, sg, 0.74, 0.28, Vector3(0.13 * sg, 0.20, 0.06), 0.66, 1.0)
		return st.commit()), m))
	var kr = Node3D.new()
	g.add_child(kr)
	kr.position = Vector3(0, 0, 0.44)
	kr.add_child(I.mi(I.cached("kmz_dev_karin", func():
		var st = _st()
		_karin(st, 18, 0.55)
		return st.commit()), m))
	var B = []
	for sg in [-1.0, 1.0]:
		for i in 3:
			var h = Node3D.new()
			g.add_child(h)
			h.position = Vector3(0.14 * sg, -0.12, -0.20 + i * 0.16)
			var uz = 0.34 + i * 0.05
			h.add_child(I.mi(I.cached("kmz_uyluk_%d" % i, func():
				var st = _st()
				_tup(st, [Vector3.ZERO, Vector3(0, -uz * 0.5, 0), Vector3(0, -uz, 0)], [0.030, 0.052, 0.026], 7, func(u): return 0.05 if u < 0.6 else 0.5)
				return st.commit()), m))
			var d = Node3D.new()
			h.add_child(d)
			d.position = Vector3(0, -uz, 0)
			d.add_child(I.mi(I.cached("kmz_baldir_%d" % i, func():
				var st = _st()
				_tup(st, [Vector3.ZERO, Vector3(0, -uz * 0.6, 0.0), Vector3(0, -uz * 1.15, 0.03), Vector3(0, -uz * 1.35, -0.06)], [0.026, 0.024, 0.014, 0.003], 6, func(u): return 0.45 if u < 0.5 else 0.05)
				return st.commit()), m))
			B.append([h, d, sg, i])
	k.set_meta("govde", g)
	k.set_meta("karin", kr)
	k.set_meta("bacak", B)
	bacak(k, "asili")
	return k


static func bacak(a: Node3D, poz: String, sn := 0.0) -> void:   # asili | yatik (dalış) | kanca (ön çift öne kancalanır)
	for q in a.get_meta("bacak"):
		var i: int = q[3]
		var sg: float = q[2]
		var u = Vector3(-0.25 + i * 0.28, 0, 0.55 * sg)
		var b = Vector3(0.55, 0, -0.35 * sg)
		if poz == "yatik":
			u = Vector3(-1.45 + i * 0.12, 0, 0.18 * sg)
			b = Vector3(-0.15, 0, 0)
		elif poz == "kanca":
			u = Vector3(1.05, 0, 0.42 * sg) if i == 0 else Vector3(-0.15 - i * 0.30, 0, 0.35 * sg)
			b = Vector3(-1.75, 0, -0.25 * sg) if i == 0 else Vector3(0.55, 0, -0.2 * sg)
		if sn <= 0.0:
			q[0].rotation = u
			q[1].rotation = b
		else:
			q[0].create_tween().tween_property(q[0], "rotation", u, sn).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
			q[1].create_tween().tween_property(q[1], "rotation", b, sn).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


static func sok(a: Node3D, sn := 0.10) -> void:   # karın belden öne kıvrılır, iğne dalış eksenine gelir
	var kr: Node3D = a.get_meta("karin")
	var g: Node3D = a.get_meta("govde")
	var t = kr.create_tween()
	t.tween_property(kr, "rotation:x", 1.95, sn).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	t.tween_interval(0.16)
	t.tween_property(kr, "rotation:x", 0.30, 0.30)
	var t2 = g.create_tween()
	t2.tween_property(g, "rotation:x", 0.35, sn)
	t2.tween_interval(0.14)
	t2.tween_property(g, "rotation:x", 0.0, 0.28)
	bacak(a, "yatik", sn)
	var ka := [a]
	a.create_tween().tween_callback(func():
		var x = VFX.canli(ka)
		if x != null:
			bacak(x, "asili", 0.25)).set_delay(sn + 0.2)


## Sürü: fn(i, el) -> Vector3 ya da null (görünmez). Arılar gidiş yönüne bakar; her üçüncüsü kısa bal sarısı tire bırakır
static func suru(pj, n: int, dur: float, s: float, fn: Callable, kw := {}) -> void:
	var mm = MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = ari_mesh()
	mm.instance_count = n
	var x = MultiMeshInstance3D.new()
	x.multimesh = mm
	x.material_override = _m(ARI_SH, "ari", ARI)
	x.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	x.extra_cull_margin = 60.0
	pj.get_tree().current_scene.add_child(x)
	x.global_transform = Transform3D.IDENTITY
	var nt = n / 3 if kw.get("tire", true) else 0
	var tm: MultiMesh = null
	if nt > 0:
		tm = MultiMesh.new()
		tm.transform_format = MultiMesh.TRANSFORM_3D
		tm.use_colors = true
		tm.mesh = I.kiymik_mesh()
		tm.instance_count = nt
		var y = MultiMeshInstance3D.new()
		y.multimesh = tm
		y.material_override = I.mat("pul", ARI)
		y.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		y.extra_cull_margin = 60.0
		x.add_child(y)
	var S = []
	var son = []
	var yon = []
	for i in n:
		S.append(randf_range(0.8, 1.2) * s)
		son.append(null)
		yon.append(Vector3.FORWARD)
	var sabit: Callable = kw.get("yon", Callable())
	var t0 = Combat.saat_ms()
	var onc := [0.0]
	x.create_tween().tween_method(func(_u: float):
		var el = (Combat.saat_ms() - t0) / 1000.0
		var dt = maxf(0.004, el - onc[0])
		onc[0] = el
		for i in n:
			var p = fn.call(i, el)
			if p == null:
				mm.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * 0.0001), Vector3.ZERO))
				son[i] = null
				if tm != null and i % 3 == 0 and i / 3 < nt:
					tm.set_instance_transform(i / 3, Transform3D(Basis.from_scale(Vector3.ONE * 0.0001), Vector3.ZERO))
				continue
			var v = Vector3.ZERO
			if son[i] != null:
				v = (p - son[i]) / dt
			son[i] = p
			var hed: Vector3 = v
			if sabit.is_valid():
				var q = sabit.call(i, el)
				if q != null:
					hed = q
			if hed.length() > 0.4:
				yon[i] = (yon[i] as Vector3).lerp(hed.normalized(), clampf(dt * 14.0, 0.05, 1.0)).normalized()
			var d: Vector3 = yon[i]
			var b = Basis.looking_at(d, UP if absf(d.y) < 0.95 else Vector3.RIGHT)
			var kap = clampf((dur - el) / 0.25, 0.0, 1.0) * clampf(el / 0.12, 0.0, 1.0)
			mm.set_instance_transform(i, Transform3D(b * Basis.from_scale(Vector3.ONE * maxf(0.0001, S[i] * kap)), p))
			if tm != null and i % 3 == 0 and i / 3 < nt:
				var hz = v.length()
				var L = clampf(hz * 0.045, 0.0, 0.55)
				if L < 0.08:
					tm.set_instance_transform(i / 3, Transform3D(Basis.from_scale(Vector3.ONE * 0.0001), p))
				else:
					var vn = v.normalized()
					tm.set_instance_transform(i / 3, Transform3D(J._yon(vn, UP) * Basis.from_scale(Vector3(0.012, L, 0.012)), p - vn * (L * 0.6 + S[i])))
					tm.set_instance_color(i / 3, Color(0.7, 1, 1, 0.75 * kap)), 0.0, 1.0, dur)
	I.sil(x, dur + 0.02)


static func petek_yeri(n_s: int) -> Array:   # silindir üstünde petek köşeleri: altıgen ortaları boş
	return I.cached("kmz_petek_%d" % n_s, func():
		var o = []
		for j in 7:
			for i in n_s:
				if posmod(i - j, 3) == 0:
					continue
				o.append([TAU * (i + 0.5 * (j % 2)) / n_s, j / 6.0])
		return o)


# ------------------------------------------------------------------ bal ve mum
static func golcuk(pj, p: Vector3, r: float, sn: float, dur: float, mum := 0.0) -> MeshInstance3D:
	var g = pj.gp(p)
	preload("res://scripts/world/yer_izi.gd").ekle(g, r * 0.62, 1, dur)   # ot balın altında kalır
	var n = I.mi(LazyFx.g("HyugaV2").yer_mesh(pj, g, r, 0.0, 0.05), _m(BAL_YER_SH, "yer", BAL))
	I.koy(pj, n, g)
	n.set_instance_shader_parameter("tohum", randf() * 30.0)
	n.set_instance_shader_parameter("k", 0.0)
	var kn := [n]
	n.create_tween().tween_method(func(u: float):
		var x = VFX.canli(kn)
		if x != null:
			x.set_instance_shader_parameter("k", 1.0 - pow(1.0 - u, 2.4)), 0.0, 1.0, sn)
	I.git(n, "mat_", 0.0, mum, dur * 0.7, dur * 0.2)
	I.git(n, "fade", 1.0, 0.0, 0.7, maxf(0.1, dur - 0.7))
	I.sil(n, dur + 0.05)
	return n


static func _damla_mesh() -> ArrayMesh:
	return I.cached("kmz_damla", func(): return I.boru([Vector3(0, 0.0, 0), Vector3(0, 0.28, 0), Vector3(0, 0.55, 0), Vector3(0, 0.80, 0), Vector3(0, 1.0, 0)], [0.02, 0.05, 0.13, 0.24, 0.13], 9))


static func sicra(pj, p: Vector3, n: int, hiz: float, s := 0.16, yon := UP) -> void:   # kalın bal damlaları
	I.sac(pj, _damla_mesh(), BAL, p, n, hiz, 0.75, s, {"dus": 11.0, "yon": yon})


## İki nokta arası sarkan bal ipliği; en alçak yerinde kalınlaşıp damlar
static func iplik(pj, a_fn: Callable, b_fn: Callable, dur: float, en: float, sark: float, uza := 0.18, pal := BAL) -> void:
	var f = randf() * 6.0
	var ib := I.serit(pj, dur, en, pal, func(u: float) -> Array:
		var el = u * dur
		var a = a_fn.call()
		var b = b_fn.call()
		if a == null or b == null:
			return []
		var k = smoothstep(0.0, uza, el)
		if k < 0.03:
			return []
		var o = []
		for i in 17:
			var s = i / 16.0 * k
			o.append((a as Vector3).lerp(b, s) - UP * sin(s * PI) * sark * (1.0 + 0.15 * sin(el * 3.0 + f)))
		return o, {"mod": 0.0, "incel": 0.25, "sa": func(u: float, _s): return 1.0 - smoothstep(0.86, 1.0, u)})
	ib.name = "Iplik"
	if sark > 0.12:
		for q in 3:
			pj.after(uza + 0.2 + q * minf(0.55, dur * 0.25), func():
				var a = a_fn.call()
				var b = b_fn.call()
				if a != null and b != null:
					damlat(pj, (a as Vector3).lerp(b, 0.5) - UP * sark, en * 1.8))


static func damlat(pj, p: Vector3, s: float) -> void:   # uzayıp kopan tek kalın damla
	var g = pj.gp(p).y
	var H = maxf(0.15, p.y - g)
	var n = I.mi(_damla_mesh(), I.mat("govde", BAL))
	I.koy(pj, n, p)
	n.set_instance_shader_parameter("yakin", 0.4)
	var kn := [n]
	var L = 0.35 + sqrt(H * 0.22)
	n.create_tween().tween_method(func(u: float):
		var x = VFX.canli(kn)
		if x == null:
			return
		var uz = smoothstep(0.0, 0.45, u)
		var du = clampf((u - 0.45) / 0.55, 0.0, 1.0)
		var boy = s * (0.6 + 2.6 * uz * (1.0 - du * 0.65))
		x.global_transform = Transform3D(Basis(Vector3.RIGHT, PI) * Basis.from_scale(Vector3(s * 1.7, boy, s * 1.7) * (1.0 - smoothstep(0.96, 1.0, u))), Vector3(p.x, p.y - H * du * du, p.z)), 0.0, 1.0, L)
	I.sil(n, L + 0.01)


static func petek_mesh(nx: int, ny: int, tohum := 0) -> ArrayMesh:   # +Z yüzü açık gözler; a = yükseklik (kurulma sırası)
	return I.cached("kmz_petek_m_%d_%d_%d" % [nx, ny, tohum], func():
		var rn = RandomNumberGenerator.new()
		rn.seed = 7 + tohum
		var st = SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var r = 0.145
		var W = r * sqrt(3.0)
		var H = (ny - 1) * r * 1.5 + r * 2.0
		var v = func(p: Vector3, t: float, bal: float, nr: Vector3):
			st.set_color(Color(t, bal, 0.0, clampf(p.y / H, 0.0, 1.0)))
			st.set_uv(Vector2.ZERO)
			st.set_normal(nr)
			st.add_vertex(p)
		for j in ny:
			for i in nx:
				var ek = float(i) / (nx - 1) * 2.0 - 1.0
				if j == ny - 1 and rn.randf() < 0.55 or (absf(ek) > 0.9 and rn.randf() < 0.45 and j > 0):
					continue
				var c = Vector3((i - (nx - 1) * 0.5 + 0.5 * (j % 2)) * W, r + j * r * 1.5, rn.randf_range(-0.03, 0.03) - ek * ek * 0.10)
				var dr = rn.randf_range(0.10, 0.17)
				var bal = 1.0 if rn.randf() < 0.42 else 0.0
				for k in 6:
					var a0 = PI / 6.0 + k * PI / 3.0
					var a1 = a0 + PI / 3.0
					var e0 = Vector3(cos(a0), sin(a0), 0)
					var e1 = Vector3(cos(a1), sin(a1), 0)
					var ic = 0.80
					var on = Vector3(0, 0, 0.02)
					var ar = Vector3(0, 0, -dr)
					var nr = -(e0 + e1).normalized()
					for q in [[e0 * r, 0.80, Vector3.BACK, Vector3.ZERO], [e1 * r, 0.80, Vector3.BACK, Vector3.ZERO], [e0 * r * ic, 1.0, Vector3.BACK, on], [e1 * r, 0.80, Vector3.BACK, Vector3.ZERO], [e1 * r * ic, 1.0, Vector3.BACK, on], [e0 * r * ic, 1.0, Vector3.BACK, on]]:
						v.call(c + q[0] + q[3], q[1], 0.0, q[2])
					for q in [[e0, on, 0.55], [e1, on, 0.55], [e0, ar, 0.05], [e1, on, 0.55], [e1, ar, 0.05], [e0, ar, 0.05]]:
						v.call(c + q[0] * r * ic + q[1], q[2], 0.0, nr)
					var db = Vector3(0, 0, -dr * (0.35 if bal > 0.5 else 0.95))
					for q in [e0 * r * ic, e1 * r * ic, Vector3.ZERO]:
						v.call(c + q + db, 0.05, bal, Vector3.BACK)
					for q in [[e0, 0.0], [e1, 0.0], [e0, -dr], [e1, 0.0], [e1, -dr], [e0, -dr]]:
						v.call(c + q[0] * r + Vector3(0, 0, q[1]), 0.35, 0.0, -nr)
					for q in [e0, e1, Vector3.ZERO]:
						v.call(c + q * r + Vector3(0, 0, -dr), 0.30, 0.0, Vector3.FORWARD)
		return st.commit())


## vücuda yapışan bal topağı
static func yapis(pj, x: Node3D, bone: String, s: float, dur: float) -> void:
	var g = I.mi(I.cached("kmz_topak", func():
		var st = _st()
		_tup(st, [Vector3(0, 0.55, 0), Vector3(0.02, 0.38, 0), Vector3(0, 0.05, 0.02), Vector3(-0.02, -0.30, 0), Vector3(0, -0.62, 0.02), Vector3(0, -0.95, 0.0)], [0.05, 0.42, 0.62, 0.50, 0.22, 0.05], 12, func(_u): return 0.5)
		return st.commit()), _m(BAL_TOP_SH, "topak", BAL))
	var kx := [x]
	var of = Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)).normalized() * 0.09 * s / 0.3
	J.bagla(pj, x, bone, g, dur, func(b: Transform3D, el: float) -> Transform3D:
		var sa = 1.0 + 0.35 * smoothstep(0.1, 1.5, el)   # ağırlıkla aşağı uzar
		var xx = VFX.canli(kx)
		var f = Basis(UP, xx.rotation.y) if xx != null else Basis.IDENTITY
		var v = s * J._ac(el, dur, 0.14, 0.35)
		return Transform3D(f * Basis.from_scale(Vector3(v * 0.9, v * sa, v * 0.9)), b.origin + of + b.basis.y.normalized() * 0.06))


const BAL_TOP_SH := """
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_opaque, shadows_disabled;
""" + I.RENK + """
varying vec3 lp;
varying vec3 wn;
""" + I.GUR + """
void vertex() {
	lp = VERTEX;
	VERTEX *= 0.86 + 0.28 * ivn(vec3(VERTEX.x * 3.0, VERTEX.y * 2.0, VERTEX.z * 3.0));
	wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}
void fragment() {
	float n = ivn(lp * 3.0);
	float fr = 1.0 - clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0);
	vec3 col = mix(c0, c1, smoothstep(0.1, 0.7, n * 0.6 + wn.y * 0.3 + 0.3));
	col = mix(col, c2, smoothstep(0.55, 0.95, fr) * 0.8);
	float h = max(dot(normalize(NORMAL), normalize(VIEW + (VIEW_MATRIX * vec4(0.35, 0.9, 0.25, 0.0)).xyz)), 0.0);
	col = mix(col, vec3(1.0, 0.98, 0.86), smoothstep(0.955, 0.975, h));
	ALBEDO = col;
}
"""


static func _el_poz(pj, c: Node3D, L: float) -> void:   # kollar iki yana, yenler sürüye açılır
	var a = {"RightUpperArm": Vector3(-0.62, -0.42, 0.66), "RightLowerArm": Vector3(-0.35, 0.18, 0.92)}
	var b = {"LeftUpperArm": Vector3(0.62, -0.42, 0.66), "LeftLowerArm": Vector3(0.35, 0.18, 0.92)}
	var o = Y._ov(c)
	J.poz(pj, c, L, 0.2, [J.K(0.0, 0.15, 0, 5, J.G_R, J.G_L, LG.FIGHT), J.K(0.14, 0.45, 0, -10, {"RightUpperArm": Vector3(-0.70, -0.60, -0.35), "RightLowerArm": Vector3(-0.50, 0.30, 0.80)}, {"LeftUpperArm": Vector3(0.70, -0.60, -0.35), "LeftLowerArm": Vector3(0.50, 0.30, 0.80)}, LG.SHIFT),
		J.K(0.28, 0.35, 0, 18, a, b, LG.STEPIN), J.K(maxf(0.4, L - 0.15), 0.30, 0, 14, a, b, LG.FIGHT), J.K(L, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	if o != null:
		o.fist = {"Right": -1.0, "Left": -1.0}
		var ko := [o]
		pj.after(L, func():
			var x = VFX.canli(ko)
			if x != null:
				x.fist = {})


# ================================================================== 137 Hachi no Mure
static func kamizuru_bees(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 30.0)
	var d: Vector3 = pj.fwd(c, t)
	var start: Vector3 = c.global_position + UP * 1.5
	var pos = {"p": start, "v": start, "kil": 0.0, "r": 0.8, "h": 1.7}
	_el_poz(pj, c, 0.7)
	var kt := [tt]
	pj.every(5.0, 0.1, func(i, _k):
		var x = VFX.canli(kt)
		var goal = x.global_position + UP * 1.2 if pj.live(x) else pos["p"]
		pos["p"] = pos["p"].lerp(goal, 0.12)
		if i % 5 == 0:
			for e in pj.enemies_near(c, pos["p"], 2.2):
				pj.hit(c, e.global_position + UP, 0.8, pj.inf(c, "kamizuru_bees", 0.14, {"knock": 0.0, "burn": 2.0}))
				pj.st(e, "slow", 1.0)
				if is_instance_valid(e):
					pos["r"] = 0.62 * ClanJutsu.body_scale(e)
					pos["h"] = 1.8 * ClanJutsu.body_scale(e)
					_sokum(pj, e.global_position + UP * randf_range(0.7, 1.5)))
	var P = petek_yeri(18)
	var n = 78
	var el_ = [pj.hand_pos(c, true), pj.hand_pos(c, false)]
	var D = d
	var R = []
	for i in n:
		R.append(Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)))
	var sonk := [0]
	suru(pj, n, 5.0, 0.115, func(i: int, el: float):
		if i == 0:   # merkez her karede bir kez ilerler
			pos["v"] = pos["v"].lerp(pos["p"], 0.14)
			var x = VFX.canli(kt)
			var yakin = x != null and pj.live(x) and pos["v"].distance_to(x.global_position + UP * 1.2) < 1.1
			pos["kil"] = clampf(pos["kil"] + (0.05 if yakin else -0.06), 0.0, 1.0)
			var g = x.global_position + UP * 1.2 - pos["v"] if x != null else D
			g.y = 0.0
			if g.length() > 0.8:
				D = g.normalized()
		if el < float(i) * 0.006:
			return null
		var sd = D.cross(UP).normalized()
		var kum = i % 4
		var fz = kum * 1.6
		var zz = (absf(fposmod(el * 2.1 + kum * 0.27, 1.0) * 2.0 - 1.0) * 2.0 - 1.0)   # keskin zikzak
		var m: Vector3 = pos["v"] + sd * zz * (0.75 + 0.2 * kum) + UP * (0.45 * sin(el * 3.3 + fz) + (kum - 1.5) * 0.22) - D * (kum * 0.45 - 0.7)
		var q: Vector3 = m + (R[i] as Vector3) * 0.34 + Vector3(sin(el * 9.0 + i), cos(el * 11.0 + i * 1.3), sin(el * 8.0 + i * 2.1)) * 0.07
		if i % 13 == 5:   # bir uçuş çizgisi keskin açıyla ayrılıp geri döner
			var w = fposmod(el * 0.8 + 0.1 * (i / 13), 1.0)
			var gd = absf(w * 2.0 - 1.0)
			q += (sd * 1.6 + UP * 0.8 + D * 0.5) * (1.0 - gd) * smoothstep(0.0, 0.1, w)
		if pos["kil"] > 0.0:
			var h = P[i % P.size()]
			var a = h[0] + el * 1.1
			var bos = pos["v"] - UP * 1.2
			var rr = pos["r"] * (1.0 + 0.10 * sin(el * 4.0 + h[1] * 5.0))
			var pt: Vector3 = bos + Vector3(cos(a) * rr, 0.12 + h[1] * pos["h"], sin(a) * rr)
			q = q.lerp(pt, smoothstep(0.0, 1.0, pos["kil"]))
		if el < 0.45:
			q = (el_[i % 2] as Vector3).lerp(q, smoothstep(0.0, 0.45, el))
		return q)
	sonk[0] = 1
	Sfx.play("th_bees", c.global_position, 1.0)


static func _sokum(pj, p: Vector3) -> void:   # iğne temasları: kısa üç çizik + damla
	for k in 3:
		var d = Vector3(randf_range(-1, 1), randf_range(-0.6, 0.6), randf_range(-1, 1)).normalized()
		LazyFx.g("IntonV2").ciz(pj, p + d * 0.55, p + d * 0.18, 0.12, 0.030, [Color("5A2A6E"), Color("D99828"), Color("FFF3C0")], 0.0, k * 0.03)
	sicra(pj, p, 3, 1.6, 0.05)


# ================================================================== 138 Mitsu Rensei: Rōheki
static func kamizuru_wax(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 25.0)
	var yan = {"RightUpperArm": Vector3(-0.50, -0.70, -0.45), "RightLowerArm": Vector3(-0.30, -0.70, 0.60)}
	var ya2 = {"LeftUpperArm": Vector3(0.50, -0.70, -0.45), "LeftLowerArm": Vector3(0.30, -0.70, 0.60)}
	J.poz(pj, c, 0.62, 0.12, [J.K(0.0, 0.15, 0, -6, J.G_R, J.G_L, LG.FIGHT), J.K(0.08, 0.35, 0, -22, yan, ya2, LG.SHIFT), J.K(0.18, 0.40, 0, 34, yan, ya2, LG.STEPIN), J.K(0.40, 0.35, 0, 28, yan, ya2, LG.STEPIN), J.K(0.62, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	sicra(pj, Jutsu._mouth(c), 6, 2.0, 0.08, Jutsu._aim(c, t))
	for k in 3:
		var d = Jutsu._aim(c, t).rotated(UP, (k - 1) * 0.12)
		var on_hit = func(pos, target):
			if pj.live(target):
				pj.st(target, "bind", 3.0)
				yapis(pj, target, "Hips", 0.24 * ClanJutsu.body_scale(target), 3.0)
				yapis(pj, target, "LeftLowerLeg", 0.18 * ClanJutsu.body_scale(target), 3.0)
			_peteksur(pj, pos, _duz(d), k)
			pj.every(5.0, 0.3, func(_i, _k):
				for e in pj.enemies_near(c, pos, 2.4):
					pj.st(e, "slow", 0.5))
		var g = Node3D.new()
		var b = I.mi(_damla_mesh(), I.mat("govde", MUM))
		b.basis = Basis(Vector3.RIGHT, -PI * 0.5) * Basis.from_scale(Vector3(1.1, 1.25, 1.1))
		b.position.z = 0.55
		b.set_instance_shader_parameter("yakin", 0.5)
		g.add_child(b)
		for q in 2:   # ardından ince iplikte iki küçük damla
			var b2 = I.mi(_damla_mesh(), I.mat("govde", BAL))
			b2.basis = Basis(Vector3.RIGHT, -PI * 0.5) * Basis.from_scale(Vector3(0.45, 0.7, 0.45) * (1.0 - q * 0.3))
			b2.position = Vector3(0.06 * (q * 2 - 1), -0.05 - q * 0.08, 1.15 + q * 0.45)
			b2.set_instance_shader_parameter("yakin", 0.5)
			g.add_child(b2)
		var pr = pj.shot(c, Jutsu._mouth(c), d, 22.0, g, pj.inf(c, "kamizuru_wax", 0.3, {"knock": 0.0}), tt, false, 1.6, on_hit)
		pr.gravity = 6.0
	Sfx.play("th_bees", c.global_position, 1.3, 0.4)
	Sfx.play("th_flesh", c.global_position, 0.8)


static func _duz(v: Vector3) -> Vector3:
	var f := Vector3(v.x, 0.0, v.z)
	return f.normalized() if f.length() > 0.01 else Vector3.FORWARD


static func _peteksur(pj, pos: Vector3, d: Vector3, no: int) -> void:   # üst üste binen iki petek yüzü, alt sıradan kalın mum
	var g = pj.gp(pos)
	golcuk(pj, g, 2.4, 0.5, 5.0, 1.0)
	sicra(pj, g + UP * 0.3, 9, 4.0, 0.12)
	Sfx.play("th_flesh", g, 1.1)
	var x = d.cross(UP)
	for q in 2:
		var n = I.mi(petek_mesh(7, 5, no * 2 + q), _m(MUM_SH, "mum", MUM))
		var o = g + x * (0.42 * (q * 2 - 1)) + d * (0.45 + 0.26 * q) + UP * (0.10 + 0.14 * q)
		o.y = pj.gp(o).y + 0.10 + 0.14 * q
		I.koy(pj, n, o)
		n.global_basis = Basis(x, UP, -d) * Basis(UP, 0.16 * (q * 2 - 1)) * Basis(Vector3.RIGHT, -0.10 - 0.06 * q) * Basis.from_scale(Vector3(1.05, 1.0, 1.4))
		n.set_instance_shader_parameter("bas", 0.0)
		I.git(n, "bas", -0.05, 1.1, 0.38, q * 0.12)
		I.git(n, "fade", 1.0, 0.0, 0.8, 4.2)
		I.sil(n, 5.05)
		for k in 5:
			var yer = o + x * ((k - 2) * 0.42 + randf_range(-0.08, 0.08)) + UP * 0.12 - d * 0.10
			for w in 4:
				pj.after(0.35 + w * 1.0 + k * 0.17, func(): damlat(pj, yer, 0.17))
			iplik(pj, func(): return yer, func(): return pj.gp(yer) + UP * 0.03, 4.6, 0.13, 0.0, 0.5, MUM)


# ================================================================== 139 Hachi Bakudan
static func _etiket_mesh() -> ArrayMesh:
	return I.cached("kmz_etiket", func():
		var st = SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for j in 11:
			for i in 2:
				st.set_uv(Vector2(i, j / 10.0))
				st.set_normal(UP)
				st.add_vertex(Vector3((i - 0.5) * 0.44, 0, j / 10.0 * 1.10))
		for j in 10:
			var a = j * 2
			for q in [a, a + 1, a + 2, a + 1, a + 3, a + 2]:
				st.add_index(q)
		return st.commit())


static func hachi_bakudan_no_jutsu(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.9)
	var id = "hachi_bakudan_no_jutsu"
	var tt = pj.tg(c, t, 28.0)
	var d = pj._face(c, tt)
	_el_poz(pj, c, 0.95)
	var cw = weakref(c)
	var list = pj.enemies_near(c, c.global_position, 28.0)
	var origin: Vector3 = c.global_position + UP * 2.0
	var sd = _duz(d).cross(UP)
	var el_ = [pj.hand_pos(c, true), pj.hand_pos(c, false)]
	suru(pj, 18, 0.95, 0.11, func(i: int, el: float):
		var a = i * 0.7 + el * 6.0
		var q = origin + sd * cos(a) * 0.9 + UP * (0.25 * sin(a * 2.0) + 0.2) + _duz(d) * sin(a) * 0.4
		return (el_[i % 2] as Vector3).lerp(q, smoothstep(0.0, 0.3, el)))
	Sfx.play("th_bees", origin, 1.1)
	for k in 10:
		pj.after(0.12 + k * 0.06, func():
			var cc = cw.get_ref()
			if cc == null or not pj.live(cc):
				return
			var target = tt if (k % 2 == 0 or list.is_empty()) else list[k % list.size()]
			if not is_instance_valid(target):
				target = null
			var dk = (pj.aim_at(cc, target, origin) + Vector3(randf_range(-0.5, 0.5), randf_range(0.15, 0.6), randf_range(-0.5, 0.5))).normalized()
			var bee = Node3D.new()
			var b = I.mi(ari_mesh(), _m(ARI_SH, "ari", ARI))
			b.scale = Vector3.ONE * 0.20
			bee.add_child(b)
			var e = I.mi(_etiket_mesh(), I.cached("kmz_kagit", func():
				var m = ShaderMaterial.new()
				var s = Shader.new()
				s.code = Game.sh(KAGIT_SH)
				m.shader = s
				return m))
			bee.add_child(e)
			e.position = Vector3(0, -0.06, 0.20)
			e.scale = Vector3.ONE * 0.62
			e.set_instance_shader_parameter("tohum", randf() * 9.0)
			var ke := [e]
			var kt := [target]
			var hitf = func(pp, _h):
				patla(pj, pp, 1.0)
				Sfx.play("boom", pp, 1.4, 0.55)
				var c2 = cw.get_ref()
				if c2 != null and pj.live(c2):
					pj.hit(c2, pp, 2.3, pj.inf(c2, id, 0.52, {"knock": 5.0, "launch": 1.0, "kind": "heavy", "element": "katon", "burn": 2.0}))
			var pr = pj.shot(cc, origin, dk, 24.0, bee, pj.inf(cc, id, 0.08, {"knock": 0.0, "kind": "light"}), target if pj.live(target) else null, false, 2.2, hitf)
			pr.radius = 0.4
			var L0 = origin.distance_to(target.global_position) if target != null else 14.0
			pj.every(2.2, 1.0 / 30.0, func(_i, _k):   # hedefe yaklaştıkça kâğıt uçları kızarır
				var x = VFX.canli(ke)
				if x == null or not x.is_inside_tree():
					return
				var h = VFX.canli(kt)
				var m = x.global_position.distance_to(h.global_position + UP) if h != null else 9.0
				x.set_instance_shader_parameter("kor", 1.0 - smoothstep(1.0, minf(9.0, L0 * 0.7), m))))


static func patla(pj, p: Vector3, s: float) -> void:   # etiket patlaması: eşitsiz alev dilleri, yanık kâğıt kıymığı
	const AT := [Color("7A2C10"), Color("F07A1E"), Color("FFE9A8")]
	I.nokta(pj, p, 0.8 * s, AT, 0.02, 0.03, 0.12, {"yildiz": 1.0})
	var T = []
	for i in 13:
		T.append([Vector3(randf_range(-1, 1), randf_range(-0.35, 1), randf_range(-1, 1)).normalized(), randf_range(0.6, 1.25), randf()])
	I.suru(pj, _damla_mesh(), AT, 13, 0.42, func(i: int, u: float) -> Array:
		var q = T[i]
		var k = 1.0 - pow(1.0 - u, 3.0)
		var y: Vector3 = (q[0] + UP * u * 0.8).normalized()
		var bo = s * q[1]
		return [Transform3D(J._yon(y, UP) * Basis.from_scale(Vector3(1.5 * (1.0 - u) + 0.1, 0.5 + 0.7 * k, 1.5 * (1.0 - u) + 0.1) * bo * 0.75 * minf(1.0, u * 12.0)), p + y * bo * (0.10 + 1.05 * k)), clampf(1.1 - u * 1.3, 0.0, 1.0), 1.0 - smoothstep(0.55, 1.0, u)])
	I.sac(pj, I.kiymik_mesh(), [Color("2A140A"), Color("8A5A30"), Color("F4E4BC")], p, 12, 5.0 * s, 0.9, 0.07 * s, {"dus": 4.0, "yon": UP * 0.4})
	for q in 3:
		Y._toz(pj, p + UP * (0.2 + 0.2 * q), 0.8 * s, 0.7, Vector3(randf_range(-1, 1), 1.0, randf_range(-1, 1)) * 0.9, [Color("2E241E"), Color("5E4A3A"), Color("8E765E")], 0.5)
	var g = pj.gp(p)
	if p.y - g.y < 1.8:
		I.leke(pj, g, 0.8 * s, [Color("1C120C"), Color("3A2416"), Color("6A4A30")], 0.06, 2.2, 0.6)


# ================================================================== 140 Hachimitsu
static func hachimitsu_no_jutsu(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 22.0)
	if tt == null:
		if c == Game.player:
			Hud.msg("Hachimitsu no Jutsu: sürünün saracağı hedef yok", HONEY_C)
		return
	pj.busy(c, 0.8)
	var id = "hachimitsu_no_jutsu"
	pj._face(c, tt)
	_el_poz(pj, c, 0.85)
	var cw = weakref(c)
	var tw = weakref(tt)
	var from: Vector3 = c.global_position + UP * 1.8
	Sfx.play("th_bees", from, 1.0)
	var s = {"honey": 0, "p": from, "bit": false}
	var ez = {}   # ezilen arılar (i -> true)
	var bs = ClanJutsu.body_scale(tt)
	suru(pj, 30, 6.0, 0.12 * maxf(1.0, bs * 0.7), func(i: int, el: float):
		if s["bit"] or ez.has(i):
			return null
		var a = el * (5.2 if i % 2 == 0 else -4.6) + i * TAU / 30.0 * 7.0
		var r = (0.72 + 0.22 * sin(el * 4.0 + i)) * bs
		var q: Vector3 = s["p"] + Vector3(cos(a) * r, (0.75 * sin(i * 1.9 + el * 2.4)) * bs, sin(a) * r)
		return from.lerp(q, smoothstep(0.0, 0.35, el)))
	pj.every(6.0, 0.05, func(i, _k):
		var cc = cw.get_ref()
		var x = tw.get_ref()
		if cc == null or x == null or not pj.live(cc) or not pj.live(x):
			s["bit"] = true
			return
		s["p"] = s["p"].lerp(x.global_position + UP * 1.1 * bs, 0.2)
		if i % 8 == 7 and s["p"].distance_to(x.global_position + UP * 1.1 * bs) < 1.5 * bs:
			x.take_hit(pj.inf(cc, id, 0.17, {"knock": 0.0, "kind": "light", "poison": 1.5, "hitstop": 0.0}))
			s["honey"] += 1
			if not is_instance_valid(x):
				return
			var bone = ["Chest", "Hips", "LeftUpperArm", "RightUpperLeg", "RightUpperArm", "LeftUpperLeg", "UpperChest"][s["honey"] % 7]
			if s["honey"] <= 9:
				yapis(pj, x, bone, 0.20 * bs, maxf(0.8, 6.0 - i * 0.05))
				ez[s["honey"] * 2] = true
				_ezil(pj, x, bone, bs, maxf(0.8, 5.8 - i * 0.05))
			if s["honey"] == 2:
				pj.st(x, "slow", 6.0)
			elif s["honey"] == 5:
				pj.st(x, "bind", 3.0)
				Combat.popup_text(x.global_position + UP * 2.8, "Bala saplandı!", HONEY_C)
				Sfx.play("th_flesh", x.global_position, 0.7)
				golcuk(pj, x.global_position, 1.3 * bs, 0.6, 3.2, 0.8))


static func _ezil(pj, x: Node3D, bone: String, bs: float, dur: float) -> void:   # ezilen arının yerinden yere kehribar iplik
	var kon = J.kon(pj, x, bone, dur)
	var a = randf() * TAU
	var of = Vector3(cos(a), 0, sin(a))
	var p: Vector3 = (kon.call() as Transform3D).origin + of * 0.14 * bs
	var yr = pj.gp(x.global_position + of * randf_range(0.55, 0.95) * bs) + UP * 0.03
	iplik(pj, func(): return (kon.call() as Transform3D).origin + of * 0.12 * bs, func(): return yr, dur, 0.075 * bs, 0.10 * bs, 0.35)
	pj.after(0.30, func(): golcuk(pj, yr, 0.34 * bs, 0.5, dur - 0.2, 0.6))
	sicra(pj, p, 5, 2.4, 0.07, of)
	I.sac(pj, I.kiymik_mesh(), ARI, p, 5, 2.6, 0.5, 0.035, {"dus": 7.0, "yon": of})


# ================================================================== 141 Iwa Hachinosu
static func _kovan() -> Array:   # [kaya, iç karanlık]
	return I.cached("kmz_kovan", func():
		var pr = [[1.95, 0.0], [2.05, 0.35], [1.92, 0.75], [2.0, 1.1], [1.75, 1.5], [1.72, 1.85], [1.38, 2.25], [1.28, 2.55], [0.86, 2.9], [0.60, 3.12], [0.02, 3.28]]
		var A = 60
		var N = 40
		var gr = FastNoiseLite.new()
		gr.frequency = 0.9
		gr.seed = 5
		var kem = func(a: float, y: float) -> float:   # basık kemer: 1 dışında kaya
			var x = a * 1.95
			return pow(absf(x) / 1.12, 2.2) + pow(maxf(0.0, y) / 0.92, 2.2)
		var out = []
		for ic in 2:
			var st = SurfaceTool.new()
			st.begin(Mesh.PRIMITIVE_TRIANGLES)
			for j in N + 1:
				var q = float(j) / N * (pr.size() - 1)
				var i0 = mini(int(q), pr.size() - 2)
				var f = q - i0
				var r = lerpf(pr[i0][0], pr[i0 + 1][0], f)
				var y = lerpf(pr[i0][1], pr[i0 + 1][1], f)
				for i in A + 1:
					var a = TAU * i / A
					var ai = wrapf(a - PI * 0.5, -PI, PI)   # 0 = ön (-Z)
					var nn = gr.get_noise_3d(cos(a) * 2.0, y * 1.2, sin(a) * 2.0)
					var rr = r * (1.0 + nn * 0.13)
					var yy = y
					var k = kem.call(ai, y)
					var dud = exp(-pow((k - 1.18) * 4.0, 2.0)) * 0.16   # kemer dudağı dışa kabarır
					if absf(ai) < 1.2:
						rr += dud
					if ic == 1:
						rr = r * 0.90
					st.set_color(Color(0.45 + nn * 0.5 + dud * 2.2 + y * 0.05, float(ic), 0.0, 1.0))
					st.set_uv(Vector2(float(i) / A, float(j) / N))
					st.add_vertex(Vector3(cos(a) * rr, yy, -sin(a) * rr))
			for j in N:
				for i in A:
					var a0 = wrapf(TAU * (i + 0.5) / A - PI * 0.5, -PI, PI)
					var qy = (j + 0.5) / N * (pr.size() - 1)
					var i1 = mini(int(qy), pr.size() - 2)
					var ym = lerpf(pr[i1][1], pr[i1 + 1][1], qy - i1)
					if absf(a0) < 1.3 and kem.call(a0, ym) < 1.0:
						continue
					var a = j * (A + 1) + i
					for z in [a, a + 1, a + A + 1, a + 1, a + A + 2, a + A + 1]:
						st.add_index(z)
			st.generate_normals()
			out.append(st.commit())
		return out)


static func iwa_hachinosu(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.0)
	var id = "iwa_hachinosu"
	var tt = pj.tg(c, t, 16.0)
	var d = pj._face(c, tt)
	var al = {"RightUpperArm": Vector3(-0.30, -0.86, 0.42), "RightLowerArm": Vector3(0.05, -0.95, 0.30)}
	var a2 = {"LeftUpperArm": Vector3(0.30, -0.86, 0.42), "LeftLowerArm": Vector3(-0.05, -0.95, 0.30)}
	J.poz(pj, c, 1.0, 0.2, [J.K(0.0, 0.2, 0, 0, J.G_R, J.G_L, LG.FIGHT), J.K(0.16, 1.0, 0, 70, al, a2, LG.LOW), J.K(0.55, 1.0, 0, 66, al, a2, LG.LOW), J.K(0.78, 0.45, 0, 0, J.G_R, J.G_L, LG.LOW), J.K(1.0, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var at: Vector3 = pj.gp(c.global_position + d * 5.0)
	if tt:
		at = pj.gp(c.global_position.lerp(tt.global_position, 0.7))
	var cw = weakref(c)
	var kv = Node3D.new()
	var M = _kovan()
	var ky = _m(KAYA_SH, "kaya", KAYA)
	var a_ = I.mi(M[0], ky)
	a_.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	kv.add_child(a_)
	kv.add_child(I.mi(M[1], ky))
	var lv = I.mi(I.cached("kmz_larva", func():
		var P = []
		var R = []
		for i in 15:
			var u = i / 14.0
			var a = 2.6 - u * 2.75
			P.append(Vector3(cos(a) * 0.62 + 0.10, 0.40 + 0.20 * smoothstep(0.7, 1.0, u), sin(a) * 0.62 + 0.10 - 0.95 * smoothstep(0.55, 1.0, u)))
			R.append(0.42 * pow(sin(PI * clampf(0.07 + u * 0.83, 0.0, 1.0)), 0.6))
		return I.boru(P, R, 18)), _m(LARVA_SH, "larva", [Color("8E6A34"), Color("E6CF8E"), Color("FFF7D8")]))
	kv.add_child(lv)
	lv.position = Vector3(-0.15, 0.0, -0.35)
	pj.scene_add(kv, at - UP * 3.4)
	kv.rotation.y = atan2(-d.x, -d.z)   # kemer atana bakar
	var kk := [kv]
	kv.create_tween().tween_property(kv, "global_position", at, 0.40).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	J.catlak(pj, at, 4.2, 8.4, 0.0)
	Y._tas(pj, at, 16, 7.0, 0.18)
	for q in 8:
		var a = q * TAU / 8.0
		Y._toz(pj, at + Vector3(cos(a), 0.12, sin(a)) * 1.8, 1.2, 0.9, Vector3(cos(a), 0.2, sin(a)) * 1.4, KAYA, 0.6)
	Sfx.play("earth", at, 0.8)
	Sfx.play("th_bees", at, 0.8, 0.8)
	var ag = at + d * -1.9 + UP * 0.45   # kemer ağzı (atana bakan yüz)
	ag = at - Vector3(d.x, 0, d.z).normalized() * 1.9 + UP * 0.45
	var x0 = _duz(d).cross(UP)
	suru(pj, 26, 9.0, 0.10, func(i: int, el: float):
		if el < 0.4 + i * 0.05:
			return null
		var w = fposmod(el * 0.16 + i / 26.0, 1.0)   # ağızdan çıkar, kovanı eğik halkalarla dolanır, geri girer
		var a = w * TAU * 2.0
		var r = 2.5 + 0.35 * sin(i * 2.0)
		var q = at + (-_duz(d) * cos(a) + x0 * sin(a)) * r + UP * (0.6 + 2.0 * sin(w * PI) + 0.25 * sin(el * 3.0 + i))
		var ic = smoothstep(0.0, 0.08, w) * (1.0 - smoothstep(0.92, 1.0, w))
		return ag.lerp(q, ic))
	const CK := [Color("2C6E9E"), Color("7CC8F0"), Color("E8FAFF")]
	pj.every(9.0, 0.1, func(i, _k):
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc) or VFX.canli(kk) == null:
			return
		if i % 5 != 4:
			return
		var yedi = false
		for e in pj.enemies_near(cc, at, 7.0):   # larva chakra yer
			yedi = true
			e.take_hit(pj.inf(cc, id, 0.12, {"knock": 0.0, "kind": "light", "chakra_drain": 6.0, "hitstop": 0.0}))
			if not is_instance_valid(e):
				continue
			var ep: Vector3 = e.global_position + UP * 1.1
			var md = ep.lerp(ag, 0.5) + UP * 0.9 + x0 * randf_range(-0.6, 0.6)
			I.serit(pj, 0.55, 0.075, CK, func(u: float) -> Array:
				var k1 = clampf(u * 1.8, 0.0, 1.0)
				var k0 = clampf(u * 1.8 - 0.8, 0.0, 1.0)
				var o = []
				if k1 - k0 < 0.03:
					return o
				for q in 15:
					var s = lerpf(k0, k1, q / 14.0)
					o.append(ep.lerp(md, s).lerp(md.lerp(ag, s), s))
				return o)
		if yedi:
			var l = lv if is_instance_valid(lv) else null
			if l != null:
				I.git(l, "yut", 1.1, -0.2, 0.42), func():
		var h = VFX.canli(kk)
		if h != null:
			var t2 = h.create_tween()
			t2.tween_property(h, "global_position", at - UP * 3.5, 0.55).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
			t2.tween_callback(h.queue_free)
			Y._tas(pj, at, 10, 5.0, 0.15)
			for q in 7:
				var a = q * TAU / 7.0
				Y._toz(pj, at + Vector3(cos(a), 0.12, sin(a)) * 1.6, 1.2, 0.9, Vector3(cos(a), 0.2, sin(a)), KAYA, 0.55))


# ================================================================== 142 Ōbachi Rakka
static func obachi_rakka(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 22.0)
	if tt == null:
		if c == Game.player:
			Hud.msg("Ōbachi Rakka: arının kapacağı hedef yok", HONEY_C)
		return
	pj.busy(c, 0.9)
	var id = "obachi_rakka"
	var d = pj._face(c, tt)
	var yk = {"RightUpperArm": Vector3(-0.35, 0.80, 0.40), "RightLowerArm": Vector3(-0.15, 0.95, 0.25)}
	var asg = {"RightUpperArm": Vector3(-0.15, -0.35, 0.92), "RightLowerArm": Vector3(0.0, -0.45, 0.90)}
	J.poz(pj, c, 1.1, 0.4, [J.K(0.0, 0.2, 0, 0, J.G_R, J.G_L, LG.FIGHT), J.K(0.16, 0.2, -20, -14, yk, J.G_L, LG.SHIFT), J.K(0.34, 0.45, 20, 20, asg, J.C_L, LG.STEPIN), J.K(0.60, 0.3, 10, -6, yk, J.C_L, LG.FIGHT), J.K(1.1, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var cw = weakref(c)
	var tw = weakref(tt)
	var bs = ClanJutsu.body_scale(tt)
	var S = 1.9 * maxf(1.0, bs * 0.8)
	var bee = dev_ari(S)
	var start: Vector3 = tt.global_position - d * 7.0 + UP * 9.0
	pj.scene_add(bee, start)
	bee.global_basis = Basis.looking_at((tt.global_position - start).normalized(), UP)
	bacak(bee, "yatik")   # dalışta altı bacak arkaya yatar
	var bw = weakref(bee)
	var gv: Node3D = bee.get_meta("govde")
	gv.scale = Vector3.ONE * S * 0.2
	gv.create_tween().tween_property(gv, "scale", Vector3.ONE * S, 0.16).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	for q in 3:   # dalış çizgileri
		var of = Vector3([-0.8, 0.0, 0.8][q], [0.1, 0.5, 0.1][q], 0) * S * 0.6
		var H = []
		I.serit(pj, 0.75, [0.10, 0.06, 0.10][q], ARI, func(u: float) -> Array:
			var b = bw.get_ref()
			if b != null and u < 0.55:
				H.append(b.global_transform * of)
			if H.size() > 14 or (u > 0.55 and not H.is_empty()):
				H.pop_front()
			return H.duplicate())
	Sfx.play("th_bees", start, 0.6)
	var s = {"grab": false, "t": 0.0}
	pj.every(2.6, 0.03, func(i, _k):
		var b = bw.get_ref()
		var x = tw.get_ref()
		var cc = cw.get_ref()
		if b == null or cc == null:
			return
		var tm = i * 0.03
		if x == null or not pj.live(x):
			b.global_position += UP * 0.5
			return
		var grip: Vector3 = UP * (1.9 * bs + 0.5)
		if tm < 0.4:
			b.global_position = start.lerp(x.global_position + grip, tm / 0.4)
			if i == 9:
				bacak(b, "kanca", 0.10)   # yakalamada ön çift kanca
		elif tm < 1.25:
			if not s["grab"]:
				s["grab"] = true
				pj.st(x, "bind", 1.6)
				x.take_hit(pj.inf(cc, id, 0.5, {"knock": 0.0, "kind": "light", "poison": 3.0, "hitstop": 0.04}))
				Combat.popup_text(x.global_position + UP * 3.0, "Dev arı kaptı!", HONEY_C)
				sok(b, 0.12)
				bacak(b, "kanca", 0.08)
				_sokum(pj, x.global_position + UP * 1.6 * bs)
				var g = pj.gp(x.global_position)
				for q in 6:   # kanat çırpışının ezdiği toz
					var a = q * TAU / 6.0
					Y._toz(pj, g + UP * 0.15, 1.1, 0.7, Vector3(cos(a), 0.05, sin(a)) * 2.6, Y.YER, 0.55)
			var np: Vector3 = b.global_position + (UP * 9.0 + d * 2.0) * 0.03
			b.global_basis = Basis.looking_at(d, UP) * Basis(Vector3.RIGHT, 0.25)
			b.global_position = np
			x.global_position = np - grip
			if x is CharacterBody3D:
				x.velocity = Vector3.ZERO
		else:
			b.global_position += (UP * 6.0 - d * 8.0) * 0.03
			if s["grab"]:
				s["grab"] = false
				s["t"] = 1.0
				bacak(b, "asili", 0.12)
			if s["t"] > 0.0:
				var gy: float = pj.gp(x.global_position).y
				var ny: float = maxf(gy, x.global_position.y - 34.0 * 0.03)
				x.global_position.y = ny
				if x is CharacterBody3D:
					x.velocity = Vector3.ZERO
				if ny <= gy + 0.02:
					s["t"] = 0.0
					var at: Vector3 = pj.gp(x.global_position)
					J.catlak(pj, at, 2.6, 3.0, 0.0)
					Y._tas(pj, at, 12, 7.0, 0.15)
					for q in 7:
						var a = q * TAU / 7.0
						Y._toz(pj, at + UP * 0.2, 1.1, 0.7, Vector3(cos(a), 0.12, sin(a)) * 2.6, Y.YER, 0.6)
					pj.shake(0.7)
					Sfx.play("boom", at, 0.8)
					pj.hit(cc, at + UP * 0.5, 3.0, pj.inf(cc, id, 2.4, {"knock": 6.0, "kind": "heavy", "stun": 1.2, "hitstop": 0.1})), func():
		var b = bw.get_ref()
		if b != null:
			var et = b.create_tween()
			et.tween_property(b, "global_position", b.global_position + UP * 3.0 - d * 2.0, 0.4)
			et.parallel().tween_property(b, "scale", Vector3.ONE * 0.05, 0.4).set_ease(Tween.EASE_IN)
			et.tween_callback(b.queue_free))
	pj.free_after(4.0, bee)


# ================================================================== 143 Hachi no Yoroi
static func hachi_no_yoroi(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 0.6)
	var id = "hachi_no_yoroi"
	var ic_ = {"RightUpperArm": Vector3(-0.45, -0.55, 0.60), "RightLowerArm": Vector3(0.80, 0.20, 0.50), "LeftUpperArm": Vector3(0.45, -0.55, 0.60), "LeftLowerArm": Vector3(-0.80, 0.20, 0.50)}
	var dis = {"RightUpperArm": Vector3(-0.85, -0.40, 0.10), "RightLowerArm": Vector3(-0.60, 0.40, 0.65), "LeftUpperArm": Vector3(0.85, -0.40, 0.10), "LeftLowerArm": Vector3(0.60, 0.40, 0.65)}
	J.poz(pj, c, 0.75, 0.3, [J.K(0.0, 0.2, 0, 0, J.G_R, J.G_L, LG.FIGHT), J.K(0.18, 0.55, 0, 24, ic_, {}, LG.LOW), J.K(0.38, 0.30, 0, -12, dis, {}, LG.LOW), J.K(0.75, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var DUR = 12.0
	var cw = weakref(c)
	Sfx.play("th_bees", c.global_position, 1.0)
	var mods = {"armor": 0.75, "_name": "Hachi no Yoroi", "_desc": "arı sürüsü bedenini sarar: darbeler hafifler, yaklaşan sokulur"}
	if c is Player:
		Buffs.add(id, DUR, mods)
	elif c.has_method("add_buff"):
		c.add_buff(id, DUR, mods)
	# göğüs, sırt ve omuzda sık plakalar: [bağ, açı, yükseklik]
	var gog = J.kon(pj, c, "UpperChest", DUR + 0.2)
	var bel = J.kon(pj, c, "Spine", DUR + 0.2)
	var om = [J.kon(pj, c, "RightUpperArm", DUR + 0.2), J.kon(pj, c, "LeftUpperArm", DUR + 0.2)]
	var L = []
	for pl in 2:   # ön ve arka plaka: üst üste binen petek sıraları
		for j in 5:
			for i in 5:
				L.append([0, (i - 2 + 0.5 * (j % 2) - 0.25) * 0.36 + PI * pl, j / 4.0])
	for q in 2:
		for i in 6:
			L.append([1 + q, i * 1.05, float(i % 3) / 2.0])
	var R = []
	for i in L.size():
		R.append(Vector3(randf_range(-1, 1), randf_range(-0.2, 1), randf_range(-1, 1)).normalized())
	var ucus = {}   # i -> kaçış anı
	var hp := [float(c.hp)]
	var vu := [-9.0]
	suru(pj, L.size(), DUR, 0.080, func(i: int, el: float):
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return null
		if i == 0:
			var h = float(cc.hp)
			if h < hp[0] - 0.5:   # darbede çevredekiler uçar, sonra yerlerine döner
				vu[0] = el
				var fr = randf() * TAU
				for q in L.size():
					if absf(wrapf(L[q][1] - fr, -PI, PI)) < 1.5 or L[q][0] > 0:
						ucus[q] = el
				_sokum(pj, cc.global_position + UP * 1.2)
			hp[0] = h
		var f: Vector3 = cc.face_dir()
		var x = f.cross(UP)
		var q = L[i]
		var p: Vector3
		if q[0] == 0:
			var a: Vector3 = (bel.call() as Transform3D).origin
			var b: Vector3 = (gog.call() as Transform3D).origin
			var dis_ = f * cos(q[1]) + x * sin(q[1])
			p = a.lerp(b + (b - a) * 0.55, q[2]) + dis_ * (0.165 + 0.02 * sin(q[2] * PI)) * (1.0 + 0.04 * sin(el * 7.0 + i))
		else:
			var b: Transform3D = om[q[0] - 1].call()
			var y = b.basis.y.normalized()
			var u0 = y.cross(f).normalized()
			p = b.origin + y * (0.02 + 0.10 * q[2]) + (u0 * cos(q[1]) + u0.cross(y) * sin(q[1])) * 0.085 + UP * 0.02
		var gel = smoothstep(0.05 + 0.006 * i, 0.45 + 0.006 * i, el)
		if gel < 1.0:
			var a = el * 9.0 + i
			p = (cc.global_position + UP * (0.4 + 0.03 * i) + Vector3(cos(a), 0, sin(a)) * 1.5).lerp(p, gel)
		if ucus.has(i):
			var e2 = el - ucus[i]
			var k = sin(clampf(e2 / 1.3, 0.0, 1.0) * PI)
			p += ((R[i] as Vector3) * 1.5 + Vector3(sin(el * 13.0 + i), cos(el * 11.0 + i), 0) * 0.12) * k
			if e2 > 1.3:
				ucus.erase(i)
		return p, {"tire": false, "yon": func(i: int, el: float):   # plakada baş yukarı, karın aşağı; kaçarken uçuş yönü
			var cc = cw.get_ref()
			if cc == null or el < 0.5 or ucus.has(i):
				return null
			var f: Vector3 = cc.face_dir()
			var ds = f * cos(L[i][1]) + f.cross(UP) * sin(L[i][1])
			return (UP * 1.0 - ds * 0.30) * 3.0})
	pj.every(DUR, 0.05, func(i, _k):
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		if i % 12 == 11:   # yaklaşanı sokar
			for e in pj.enemies_near(cc, cc.global_position, 2.6):
				e.take_hit(pj.inf(cc, id, 0.16, {"knock": 0.0, "kind": "light", "poison": 2.0, "hitstop": 0.0}))
				pj.st(e, "slow", 1.0)
				if is_instance_valid(e):
					var a0: Vector3 = cc.global_position + UP * 1.2
					var b0: Vector3 = e.global_position + UP * 1.2
					suru(pj, 5, 0.8, 0.09, func(q: int, el: float):
						var u = clampf(el / 0.8, 0.0, 1.0)
						var g = sin(u * PI)
						return a0.lerp(b0, minf(1.0, g * 1.15)) + Vector3(sin(q * 2.0 + el * 9.0), cos(q * 1.4 + el * 8.0), cos(q + el * 7.0)) * 0.22)
					_sokum(pj, b0))


# ================================================================== 144 Kuchiyose: Ōbachi
static func kamizuru_hachi(pj, c: Node3D, _t: Node3D) -> void:
	var K = LazyFx.g("KuchiFX").al(LazyFx.g("KuchiFX").CAGRI).K   # bütün çağrılar aynı eski mührü kullanır
	K.muhur(pj, K.avuc(pj, c), c.facing, 2.6)
	var at: Vector3 = pj.gp(c.global_position + c.face_dir() * 2.0)
	var list = ClanConstruct.spawn(c, "bee", 3, Jutsu._jd("kamizuru_hachi"))
	Sfx.play("poof", at, 1.0)
	Sfx.play("th_bees", at, 0.7)
	var W = []
	for u in (list if list is Array else []):
		W.append(weakref(u))
	suru(pj, 36, 1.0, 0.10, func(i: int, el: float):   # mühürden yükselen sürü üç dev arıya dağılır
		var a = i * 0.9 + el * 8.0
		var q = at + Vector3(cos(a), 0, sin(a)) * (0.5 + 1.0 * el) + UP * (0.2 + 2.6 * minf(1.0, el * 2.0) + 0.3 * sin(a))
		if W.size() > 0:
			var u = W[i % W.size()].get_ref()
			if u != null and is_instance_valid(u):
				q = q.lerp(u.global_position + UP * 0.5, smoothstep(0.35, 0.95, el))
		return q)


# ================================================================== 145 Hachi Senbon
static func _igne_mesh() -> ArrayMesh:   # +Y uç; uçta tek mor nokta
	return I.cached("kmz_igne", func(): return I.boru([Vector3(0, -0.5, 0), Vector3(0, -0.42, 0), Vector3(0, 0.0, 0), Vector3(0, 0.5, 0)], [0.012, 0.030, 0.020, 0.003], 6, 1.0))


static func _igne(sc: float) -> Node3D:
	var k = Node3D.new()
	var a = I.mi(_igne_mesh(), I.mat("govde", [Color("563A1E"), Color("D9B468"), Color("FFF3C8")]))
	a.set_instance_shader_parameter("yakin", 0.4)
	k.add_child(a)
	var b = I.mi(I.cached("kmz_mor", func():
		var s = SphereMesh.new()
		s.radius = 0.034
		s.height = 0.075
		s.radial_segments = 10
		s.rings = 6
		return s), I.mat("govde", [Color("4A1A66"), Color("8E3CC4"), Color("D79AF4")]))
	b.set_instance_shader_parameter("yakin", 0.4)
	b.position.y = 0.36
	k.add_child(b)
	k.scale = Vector3.ONE * sc
	return k


static func kamizuru_hari(pj, c: Node3D, t: Node3D) -> void:
	var list = pj.enemies_near(c, c.global_position, 28.0)
	var origin: Vector3 = c.global_position + UP * 2.2
	var ad: Vector3 = Jutsu._aim(c, t)
	var fl = _duz(ad)
	var sd = fl.cross(UP).normalized()
	_el_poz(pj, c, 0.75)
	var kay = {}
	var yer = func(k: int) -> Vector3:   # iki eğik sıra
		var s = k % 6
		var r = k / 6
		return origin + sd * ((s - 2.5) * 0.52 + r * 0.26) + UP * (0.55 - r * 0.42 + (s - 2.5) * 0.12) - fl * (0.3 + r * 0.35)
	suru(pj, 12, 1.25, 0.21, func(i: int, el: float):
		var q: Vector3 = yer.call(i) + UP * 0.05 * sin(el * 9.0 + i)
		if kay.has(i):
			q -= (kay[i][1] as Vector3) * 0.35 * exp(-(el - kay[i][0]) * 9.0)   # atışın geri tepmesi
		return (c.global_position + UP * 1.3 if is_instance_valid(c) else origin).lerp(q, smoothstep(0.0, 0.10, el)), {"tire": false, "yon": func(_i, _el): return fl * 3.0 - UP * 1.2})
	for k in 12:
		var target = list[k % list.size()] if not list.is_empty() else null
		var dk = (Jutsu._aim(c, t) + Vector3(randf_range(-0.6, 0.6), randf_range(0.1, 0.6), randf_range(-0.6, 0.6))).normalized()
		var kt := [target]
		pj.after(k * 0.04, func():
			if not is_instance_valid(c):
				return
			kay[k] = [k * 0.04, dk]
			var nd = Node3D.new()
			var g = _igne(1.25)
			nd.add_child(g)
			g.basis = Basis(Vector3.RIGHT, -PI * 0.5) * Basis.from_scale(Vector3.ONE * 1.25)
			var pr = pj.shot(c, origin, dk, 30.0, nd, pj.inf(c, "kamizuru_hari", 0.12, {"knock": 0.5, "kind": "light", "burn": 2.5}), VFX.canli(kt), false, 1.6, func(hp, tgt):
				pj.st(tgt, "slow", 2.0)
				_sapla(pj, hp, tgt, dk))
			# görünüş kanat altından çıkar, uçuş çizgisine çabucak oturur
			nd.position = pr.global_basis.inverse() * ((yer.call(k) as Vector3) - UP * 0.18 - origin)
			nd.create_tween().tween_property(nd, "position", Vector3.ZERO, 0.16)
			LazyFx.g("IntonV2").ciz(pj, (yer.call(k) as Vector3) - UP * 0.18, (yer.call(k) as Vector3) - UP * 0.18 + dk * 1.6, 0.14, 0.022, ARI))
	Sfx.play("th_bees", c.global_position, 1.4)
	Sfx.play("throw", c.global_position, 1.6)


static func _sapla(pj, hp: Vector3, tgt: Node3D, d: Vector3) -> void:   # iğne saplı kalır
	var n = _igne(1.0)
	var b = J._yon(d, UP)
	if tgt != null and is_instance_valid(tgt):
		tgt.add_child(n)
	else:
		pj.get_tree().current_scene.add_child(n)
	n.global_transform = Transform3D(b * Basis.from_scale(Vector3.ONE * 0.95), hp - d * 0.15)
	var tw = n.create_tween()
	tw.tween_property(n, "rotation:x", n.rotation.x + 0.12, 0.04)
	tw.tween_property(n, "rotation:x", n.rotation.x, 0.12)
	pj.free_after(2.2, n)
	sicra(pj, hp, 2, 1.4, 0.04, -d)


# ================================================================== 146 Mitsu Bunshin
static func _insan() -> ArrayMesh:   # baldan beden silüeti
	return I.cached("kmz_insan", func():
		var st = _st()
		var t = func(_u): return 0.5
		_tup(st, [Vector3(0, 0.78, 0), Vector3(0, 0.88, 0), Vector3(0, 1.02, 0), Vector3(0, 1.22, 0), Vector3(0, 1.36, 0), Vector3(0, 1.43, 0)], [0.09, Vector2(0.11, 0.15), Vector2(0.10, 0.13), Vector2(0.11, 0.17), Vector2(0.09, 0.15), 0.06], 14, t)
		_tup(st, [Vector3(0, 1.40, 0), Vector3(0, 1.48, 0), Vector3(0, 1.60, 0.01), Vector3(0, 1.72, 0), Vector3(0, 1.79, 0)], [0.055, 0.085, 0.125, 0.11, 0.02], 14, t)
		for sg in [-1.0, 1.0]:
			_tup(st, [Vector3(0.09 * sg, 0.86, 0), Vector3(0.11 * sg, 0.66, 0.0), Vector3(0.12 * sg, 0.44, -0.02), Vector3(0.12 * sg, 0.22, 0.0), Vector3(0.12 * sg, 0.03, 0.0)], [0.085, 0.080, 0.062, 0.055, 0.050], 10, t)
			_tup(st, [Vector3(0.17 * sg, 1.34, 0), Vector3(0.23 * sg, 1.14, 0), Vector3(0.25 * sg, 0.94, -0.04), Vector3(0.25 * sg, 0.80, -0.07)], [0.055, 0.050, 0.042, 0.030], 9, t)
		return st.commit())


static func kamizuru_mitsu_bunshin(pj, c: Node3D, _t: Node3D) -> void:
	var at: Vector3 = c.global_position + c.global_transform.basis.x * 2.5
	var g0 = pj.gp(at)
	var yn = c.facing
	var bo = clampf(I.boy(c) / 1.79, 0.6, 1.6)
	var dok = {"RightUpperArm": Vector3(-0.85, -0.30, 0.42), "RightLowerArm": Vector3(-0.90, -0.35, 0.20)}
	J.poz(pj, c, 0.7, 0.2, [J.K(0.0, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT), J.K(0.18, 0.4, -40, 10, dok, J.G_L, LG.LOW), J.K(0.45, 0.4, -40, 8, dok, J.G_L, LG.LOW), J.K(0.7, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var el_ = J.kon(pj, c, "RightHand", 0.8)
	iplik(pj, func(): return (el_.call() as Transform3D).origin, func(): return g0 + UP * 0.05, 0.6, 0.14, 0.15, 0.15)
	var on_pop = func(p: Vector3):
		_dagil(pj, p, yn, bo)
		for e in pj.enemies_near(c, p, 5.0):
			pj.st(e, "bind", 3.0)
			if is_instance_valid(e):
				var bs = ClanJutsu.body_scale(e)
				yapis(pj, e, "LeftFoot", 0.17 * bs, 3.0)
				yapis(pj, e, "RightFoot", 0.17 * bs, 3.0)
				golcuk(pj, e.global_position, 0.8 * bs, 0.4, 3.0, 1.0)
				var ke := [e]
				var pg = pj.gp(p) + UP * 0.05
				iplik(pj, func():
					var x = VFX.canli(ke)
					return x.global_position + UP * 0.45 * bs if x != null else null, func(): return pg, 3.0, 0.09, 0.15, 0.25, MUM)
	var dec = pj.decoy(c, at, 12.0, on_pop)
	golcuk(pj, at, 0.75, 0.4, 11.5, 0.2)
	sicra(pj, g0 + UP * 0.2, 7, 2.2, 0.09)
	Sfx.play("th_flesh", at, 1.0)
	Sfx.play("th_bees", at, 1.2, 0.4)
	# bal, ayaktan başa bedeni kaplar
	var dw = weakref(dec)
	pj.after(0.05, func():
		var x = dw.get_ref()
		if x == null or not is_instance_valid(x):
			return
		var m = ShaderMaterial.new()
		m.shader = I.cached("kmz_kat_sh", func():
			var s = Shader.new()
			s.code = Game.sh(KAT_SH)
			return s)
		for i in 3:
			m.set_shader_parameter("c%d" % i, BAL[i])
		m.set_shader_parameter("taban", g0.y)
		Y._kat(x, m)
		x.create_tween().tween_method(func(v: float): m.set_shader_parameter("yuk", v), 0.0, 2.6, 0.55))
	pj.every(12.0, 0.6, func(_i, _k):
		var x = dw.get_ref()
		if x == null or not is_instance_valid(x):
			return
		damlat(pj, x.global_position + Vector3(randf_range(-0.2, 0.2), randf_range(0.5, 1.1), randf_range(-0.2, 0.2)), 0.10))


static func _dagil(pj, p: Vector3, yn: float, bo: float) -> void:   # önce dizler akar, mum ipleri iki yana gerilir
	var g = pj.gp(p)
	var n = I.mi(_insan(), _m(ERI_SH, "eri", BAL))
	I.koy(pj, n, g)
	n.rotation.y = yn
	n.scale = Vector3.ONE * bo
	I.git(n, "e", 0.0, 1.0, 1.35)
	I.sil(n, 1.4)
	golcuk(pj, g, 2.6, 0.9, 3.4, 1.0)
	sicra(pj, g + UP * 0.8, 14, 5.0, 0.13)
	Sfx.play("th_flesh", g, 0.7)
	var x = Basis(UP, yn).x
	for k in 6:
		var sg = -1.0 if k % 2 == 0 else 1.0
		var h = [1.25, 1.25, 0.95, 0.95, 0.55, 0.55][k] * bo
		var uc = pj.gp(g + x * sg * (1.7 + 0.55 * (k / 2)) + Basis(UP, yn).z * (k / 2 - 1) * 0.7) + UP * 0.03
		var t0 = Combat.saat_ms()
		iplik(pj, func():
			var e = clampf((Combat.saat_ms() - t0) / 1300.0, 0.0, 1.0)
			return g + x * sg * 0.14 + UP * h * (1.0 - 0.85 * smoothstep(0.15, 1.0, e)), func(): return uc, 1.7, 0.12 - 0.02 * (k / 2), 0.12, 0.14, MUM)
