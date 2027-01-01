class_name KurbagaV2
## Efsane Yolu: Kurbağa Bilgesi (066-074). Oynanış sayıları eskisiyle aynı; saç, yağ, et ve ses her biri kendi biçiminde.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const Y = preload("res://scripts/combat/fx/yang_v2.gd")
const J = preload("res://scripts/combat/fx/jugo_v2.gd")
const SU = preload("res://scripts/combat/fx/silah_ustasi.gd")
const K = preload("res://scripts/combat/fx/kuchi_fx.gd")
const BL = preload("res://scripts/actors/summon_bl.gd")
const LG = preload("res://scripts/combat/style_legs.gd")
const UP := Vector3.UP
const YAG := [Color("7A3A08"), Color("E08A1C"), Color("FFE9A0")]
const ET := [Color("6B1C22"), Color("C4524C"), Color("F2A28C")]
const ATES := [Color("8E1408"), Color("F05A14"), Color("FFD85A")]
const KURB := [Color("33482A"), Color("6F8F44"), Color("C9D38A")]
const SES := [Color("2F5A3A"), Color("9FD07A"), Color("F6FFD8")]
const IS_ := [Color("0C0A0C"), Color("201A1E"), Color("4A3C3A")]

## Yontu boyası: köşe rengi kanal (R boşluk, G desen, B çıkıntı); üç düz ton
const YONTU_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque, shadows_disabled;
uniform vec3 c0 : source_color = vec3(0.3);
uniform vec3 c1 : source_color = vec3(0.6);
uniform vec3 c2 : source_color = vec3(0.9);
uniform vec3 cB : source_color = vec3(0.05);
uniform vec3 cG : source_color = vec3(0.5, 0.2, 0.15);
uniform vec3 cK : source_color = vec3(1.0);
uniform float cik = 0.6;            // çıkıntının boya gücü
instance uniform float sil = 0.0;
instance uniform float parla = 0.0;
varying vec3 wn;
varying vec3 ch;
varying vec3 lp;
""" + I.GUR + """
void vertex() { wn = (MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz; ch = COLOR.rgb; lp = VERTEX; }
void fragment() {
	vec3 w = normalize(wn) * (FRONT_FACING ? 1.0 : -1.0);
	float is = dot(w, normalize(vec3(0.42, 0.80, 0.38))) * 0.5 + 0.5;
	float n = ivn(lp * 9.0) * 0.6 + ivn(lp * 23.0) * 0.4;
	float t = is + (n - 0.5) * 0.16;
	vec3 c = mix(c0, c1, smoothstep(0.32, 0.42, t));
	c = mix(c, c2, smoothstep(0.70, 0.80, t));
	c = mix(c, cK * (0.62 + 0.38 * is), smoothstep(0.35, 0.65, ch.b) * cik);
	c = mix(c, cG * (0.6 + 0.5 * is), smoothstep(0.35, 0.65, ch.g));
	c = mix(c, cB, smoothstep(0.40, 0.62, ch.r));
	float ke = 1.0 - abs(dot(normalize(NORMAL), VIEW));
	c = mix(c, c0 * 0.45, smoothstep(0.72, 0.90, ke) * 0.8);
	c = mix(c, c2 * 1.25, parla * 0.8);
	if (n < sil * 1.05 - 0.02) { discard; }
	ALBEDO = c;
}
"""


static func yontu(ad: String, pal: Array, bos: Color, desen: Color, kab: Color, cik := 0.6, i := 0, id := "yol_hayvan") -> MeshInstance3D:
	var x: MeshInstance3D = K.parca(id, ad, i)
	x.material_override = I.cached("yontu_%s%s%s%s%d" % [pal[1].to_html(), bos.to_html(), desen.to_html(), kab.to_html(), int(cik * 10)], func() -> ShaderMaterial:
		var m: ShaderMaterial = Y._mal(YONTU_SH, "yontu", pal)
		m.set_shader_parameter("cB", bos)
		m.set_shader_parameter("cG", desen)
		m.set_shader_parameter("cK", kab)
		m.set_shader_parameter("cik", cik)
		return m)
	x.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return x


# ---------------------------------------------------------------- canlı teller: bütün teller tek ağda
const TEL_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque, shadows_disabled;
uniform vec3 c0 : source_color = vec3(0.1);
uniform vec3 c1 : source_color = vec3(0.3);
uniform vec3 c2 : source_color = vec3(0.6);
uniform float islak = 0.0;
varying vec3 wn;
varying float al;
varying float no;
""" + I.GUR + """
void vertex() { wn = (MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz; al = COLOR.a; no = COLOR.r; }
void fragment() {
	vec3 w = normalize(wn);
	float is = dot(w, normalize(vec3(0.42, 0.80, 0.38))) * 0.5 + 0.5;
	float lif = ivn(vec3(UV.y * 17.0, UV.x * 4.0, no * 31.0));
	float t = is * 0.8 + lif * 0.36;
	vec3 c = mix(c0, c1, smoothstep(0.38, 0.52, t));
	c = mix(c, c2, smoothstep(0.80, 0.90, t));
	c = mix(c, c0 * 0.6, smoothstep(0.30, 0.18, lif) * 0.7);
	if (islak > 0.5) { c = mix(c, vec3(1.0, 0.93, 0.88), smoothstep(0.86, 0.90, is) * step(0.35, lif) * 0.85); }
	if (ivn(vec3(UV.x * 30.0, UV.y * 5.0, no * 9.0)) > al * 1.05) { discard; }
	ALBEDO = c;
}
"""


static func tel_m(pal: Array, islak := 0.0) -> ShaderMaterial:
	return I.cached("krb_tel%s%s%d" % [pal[0].to_html(), pal[1].to_html(), int(islak)], func() -> ShaderMaterial:
		var m: ShaderMaterial = Y._mal(TEL_SH, "krb_tel", pal)
		m.set_shader_parameter("islak", islak)
		return m)


## n tel; yol(k, el) -> nokta dizisi (hepsi aynı sayıda ya da boş), r(k, s) yarıçap, al(el) görünürlük, yas: yassılık
static func teller(pj, sure: float, n: int, yol: Callable, r: Callable, mat: Material, al := Callable(), yas := 1.0, kose := 6) -> MeshInstance3D:
	var am := ArrayMesh.new()
	var x: MeshInstance3D = I.mi(am, mat)
	x.extra_cull_margin = 60.0
	x.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	I.koy(pj, x, Vector3.ZERO)
	x.global_transform = Transform3D.IDENTITY
	var kx := [x]
	var ciz := func(u: float):
		var z = VFX.canli(kx)
		if z == null:
			return
		am.clear_surfaces()
		var el := u * sure
		var a: float = al.call(el) if al.is_valid() else 1.0
		if a < 0.02:
			return
		var V := PackedVector3Array()
		var N := PackedVector3Array()
		var T := PackedVector2Array()
		var C := PackedColorArray()
		var X := PackedInt32Array()
		var o := Vector3.INF
		for k in n:
			var P: Array = yol.call(k, el)
			var m := P.size()
			if m < 3:
				continue
			if o == Vector3.INF:
				o = P[0]
			var xe := Vector3.ZERO
			var b0 := V.size()
			for i in m:
				var p: Vector3 = P[i]
				var t := ((P[mini(i + 1, m - 1)] as Vector3) - (P[maxi(i - 1, 0)] as Vector3)).normalized()
				if xe == Vector3.ZERO:
					xe = t.cross(UP)
					if xe.length() < 0.05:
						xe = t.cross(Vector3.RIGHT)
				xe = (xe - t * xe.dot(t)).normalized()
				var ye := t.cross(xe)
				var s := i / float(m - 1)
				var rr: float = r.call(k, s)
				for j in kose + 1:
					var q := TAU * j / kose
					var dv := xe * cos(q) + ye * sin(q) * yas
					V.append(p - o + dv * rr)
					N.append((xe * cos(q) * yas + ye * sin(q)).normalized())
					T.append(Vector2(s, float(j) / kose))
					C.append(Color(fposmod(k * 0.377, 1.0), 1, 1, a))
					if i < m - 1 and j < kose:
						var w := b0 + i * (kose + 1) + j
						X.append_array([w, w + kose + 1, w + 1, w + 1, w + kose + 1, w + kose + 2])
		if V.is_empty():
			return
		var A := []
		A.resize(Mesh.ARRAY_MAX)
		A[Mesh.ARRAY_VERTEX] = V
		A[Mesh.ARRAY_NORMAL] = N
		A[Mesh.ARRAY_TEX_UV] = T
		A[Mesh.ARRAY_COLOR] = C
		A[Mesh.ARRAY_INDEX] = X
		am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, A)
		z.global_position = o
	ciz.call(0.0)
	var tw := x.create_tween()
	tw.tween_method(ciz, 0.0, 1.0, sure)
	tw.tween_callback(x.queue_free)
	return x


# ---------------------------------------------------------------- saç
static func _sac_pal(c: Node3D) -> Array:
	var h: Color = c.model.look.get("hair", Color(0.9, 0.9, 0.88)) if c.get("model") else Color(0.9, 0.9, 0.88)
	h = h.lerp(Color(0.32, 0.30, 0.36), 0.35 if h.get_luminance() < 0.15 else 0.0)
	return [h.darkened(0.55), h, h.lightened(0.45)]


## Saç tutamı: kökü başlangıçta, +Y'ye uzanır, ucu +Z'ye kıvrılır; ortası sırtlı
static func _tutam() -> ArrayMesh:
	return I.cached("krb_tutam", func() -> ArrayMesh:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var n := 7
		var H := []
		for i in n + 1:
			var s := i / float(n)
			var w := 0.5 * pow(1.0 - s, 0.62) * (0.62 + 0.75 * sin(minf(s * 2.2 + 0.25, 1.0) * PI * 0.5))
			var o := Vector3(0, s, 0.16 * s * s)
			H.append([o + Vector3(-w, 0, -0.03), o + Vector3(0, 0, w * 0.55), o + Vector3(w, 0, -0.03), o + Vector3(0, 0, -w * 0.30)])
		for i in n:
			for j in 4:
				var a: Vector3 = H[i][j]
				var b: Vector3 = H[i][(j + 1) % 4]
				var c: Vector3 = H[i + 1][(j + 1) % 4]
				var d: Vector3 = H[i + 1][j]
				var no := (b - a).cross(d - a).normalized()
				if no.length() < 0.5:
					no = Vector3.BACK
				for q in [[a, 0, 0], [b, 1, 0], [c, 1, 1], [a, 0, 0], [c, 1, 1], [d, 0, 1]]:
					st.set_normal(no)
					st.set_uv(Vector2((i + q[2]) / float(n), (j + q[1]) / 4.0))
					st.add_vertex(q[0])
		return st.commit())


const TUTAM_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque, shadows_disabled;
uniform vec3 c0 : source_color = vec3(0.1);
uniform vec3 c1 : source_color = vec3(0.3);
uniform vec3 c2 : source_color = vec3(0.6);
varying vec3 wn;
varying float ton;
varying float al;
""" + I.GUR + """
void vertex() { wn = (MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz; ton = COLOR.r; al = COLOR.a; }
void fragment() {
	float is = dot(normalize(wn) * (FRONT_FACING ? 1.0 : -1.0), normalize(vec3(0.42, 0.80, 0.38))) * 0.5 + 0.5;
	float lif = ivn(vec3(UV.y * 20.0, UV.x * 3.0, ton * 17.0));
	float t = is * 0.75 + (ton - 0.5) * 0.22 + lif * 0.30;
	vec3 c = mix(c0, c1, smoothstep(0.36, 0.46, t));
	c = mix(c, c2, smoothstep(0.76, 0.84, t));
	c = mix(c, c0, smoothstep(0.30, 0.0, UV.x) * 0.6);          // dipler koyu
	c = mix(c, c0 * 0.55, smoothstep(0.26, 0.16, lif) * 0.7);
	if (al < 0.99 && ivn(vec3(UV * vec2(5.0, 9.0), ton * 9.0)) > al) { discard; }
	ALBEDO = c;
}
"""


static func _tutamlar(pj, pal: Array, n: int, dur: float, fn: Callable) -> void:
	var x: MultiMeshInstance3D = I.suru(pj, _tutam(), pal, n, dur, func(i: int, u: float) -> Array: return fn.call(i, u * dur))
	x.material_override = I.cached("krb_ttm" + pal[1].to_html(), func(): return Y._mal(TUTAM_SH, "krb_tutam", pal))


static func _yb(y: Vector3, z: Vector3) -> Basis:   # +Y yöne, +Z tercihe
	y = y.normalized()
	var x := y.cross(z)
	if x.length() < 0.02:
		x = y.cross(Vector3.RIGHT)
	x = x.normalized()
	return Basis(x, y, x.cross(y))


static func _bas(c: Node3D) -> Vector3:
	return I.kemik(c, "Head", 0.90) + UP * 0.10 * I.boy(c) / 1.8


# ---------------------------------------------------------------- yere oturan ağ (UV -1..1)
static func _yer_ag(pj, at: Vector3, r: float, n := 15) -> ArrayMesh:
	var V := PackedVector3Array()
	var T := PackedVector2Array()
	var X := PackedInt32Array()
	for j in n:
		for i in n:
			var q := Vector2(i, j) / float(n - 1) * 2.0 - Vector2.ONE
			var p := at + Vector3(q.x, 0, q.y) * r
			V.append(Vector3(q.x * r, clampf(pj.gp(p + UP * 0.5).y - at.y, -r, r) + 0.05, q.y * r))
			T.append(q)
			if i < n - 1 and j < n - 1:
				var w := j * n + i
				X.append_array([w, w + 1, w + n + 1, w, w + n + 1, w + n])
	var A := []
	A.resize(Mesh.ARRAY_MAX)
	A[Mesh.ARRAY_VERTEX] = V
	A[Mesh.ARRAY_TEX_UV] = T
	A[Mesh.ARRAY_INDEX] = X
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, A)
	return m


const GOL_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
uniform vec3 c0 : source_color = vec3(0.4);
uniform vec3 c1 : source_color = vec3(0.7);
uniform vec3 c2 : source_color = vec3(1.0);
uniform float ac = 0.0;             // cepler büyüyüp birleşir
uniform float son = 0.0;
uniform float yan = 0.0;            // 1: tutuşmuş gölün altın çizgileri
uniform float toh = 0.0;
varying vec2 q;
""" + I.GUR + """
float alan(vec2 p) {
	float f = 0.0;
	for (int i = 0; i < 9; i++) {
		float a = float(i) * 2.4 + toh, d = sqrt(float(i) / 9.0) * 0.72;
		float g = smoothstep(float(i) * 0.05, float(i) * 0.05 + 0.5, ac) * (1.0 - smoothstep(0.1 * float(8 - i) * 0.8, 0.1 * float(8 - i) * 0.8 + 0.35, son));
		vec2 o = p - vec2(cos(a), sin(a)) * d;
		f += (0.045 + 0.022 * sin(float(i) * 3.1 + toh)) * g / (dot(o, o) + 0.012);
	}
	return f + (ivn(vec3(p * 4.0, toh)) - 0.5) * 0.25;
}
void vertex() { q = UV; }
void fragment() {
	float f = alan(q);
	if (f < 1.0 || length(q) > 0.99) { discard; }
	vec2 e = vec2(0.02, 0.0);
	vec2 g = vec2(alan(q + e.xy) - f, alan(q + e.yx) - f) / 0.02;
	float ke = clamp((f - 1.0) / max(length(g), 0.6), 0.0, 1.0);      // kıyıya uzaklık
	vec3 c = mix(c0, c1, smoothstep(0.012, 0.05, ke));
	vec2 is = normalize(vec2(0.7, 0.5));
	float sr = dot(normalize(g + 0.0001), is);                       // kalın kıyı ışığı: göğe bakan yaka
	c = mix(c, c2, smoothstep(0.02, 0.035, ke) * smoothstep(0.085, 0.06, ke) * smoothstep(0.35, 0.7, sr));
	float dl = ivn(vec3(q * 5.0 + vec2(TIME * 0.05, 0.0), toh + 3.0));
	c = mix(c, mix(c1, c2, 0.55), smoothstep(0.62, 0.68, dl) * smoothstep(0.08, 0.14, ke));
	c = mix(c, c0, smoothstep(0.32, 0.26, dl) * smoothstep(0.08, 0.14, ke) * 0.55);
	if (yan > 0.5) {
		float dm = abs(ivn(vec3(q * 6.0 + ivn(vec3(q * 3.0, TIME * 0.4)) * 0.8, toh)) - 0.5);        // altın damarlar
		c = mix(vec3(0.16, 0.05, 0.03), vec3(0.55, 0.11, 0.03), smoothstep(0.35, 0.65, dl));
		float gu = (0.75 + 0.25 * sin(TIME * 5.0 + q.x * 9.0)) * (1.0 - son);
		c = mix(c, vec3(1.0, 0.50, 0.08) , smoothstep(0.075, 0.045, dm) * gu);
		c = mix(c, vec3(1.0, 0.90, 0.50) * 1.25, smoothstep(0.035, 0.015, dm) * gu);
		c = mix(c, vec3(1.0, 0.62, 0.15), smoothstep(0.045, 0.01, ke) * gu);
	}
	ALBEDO = c;
	ALPHA = 0.94;
}
"""


static func _gol(pj, at: Vector3, r: float, dur: float, pal: Array, yan := 0.0, acil := 0.7) -> void:
	var m: ShaderMaterial = Y._mal(GOL_SH, "krb_gol", pal)
	m.set_shader_parameter("yan", yan)
	m.set_shader_parameter("toh", randf() * 30.0)
	var x: MeshInstance3D = I.mi(_yer_ag(pj, at, r), m)
	x.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	I.koy(pj, x, at)
	var tw := x.create_tween()
	tw.tween_method(func(v: float): m.set_shader_parameter("ac", v), 0.0, 1.0, acil).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
	tw.tween_interval(maxf(0.05, dur - acil))
	tw.tween_method(func(v: float): m.set_shader_parameter("son", v), 0.0, 1.0, 0.9)
	tw.tween_callback(x.queue_free)


# ---------------------------------------------------------------- ağır damla
static func _damla() -> ArrayMesh:   # önü +Y, kuyruğu -Y
	return I.cached("krb_damla", func() -> ArrayMesh:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var R := []
		for i in 9:
			var s := i / 8.0
			R.append([lerpf(-1.15, 0.5, s), 0.5 * sin(PI * pow(s, 1.7)) if s > 0.0 else 0.0])
		for i in 8:
			for j in 9:
				var h := func(a: int, b: int) -> void:
					var an := TAU * b / 9.0
					var rr: Array = R[a]
					var p := Vector3(cos(an) * float(rr[1]), rr[0], sin(an) * float(rr[1]))
					st.set_normal((Vector3(cos(an), 0, sin(an)) + UP * lerpf(-0.5, 1.4, pow(a / 8.0, 3.0))).normalized())
					st.set_uv(Vector2(a / 8.0, b / 9.0))
					st.add_vertex(p)
				for w in [[i, j], [i + 1, j], [i + 1, j + 1], [i, j], [i + 1, j + 1], [i, j + 1]]:
					h.call(w[0], w[1])
		return st.commit())


const DAMLA_SH := """
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_opaque, shadows_disabled;
uniform vec3 c0 : source_color = vec3(0.4);
uniform vec3 c1 : source_color = vec3(0.7);
uniform vec3 c2 : source_color = vec3(1.0);
varying vec3 wn;
varying float al;
void vertex() { wn = (MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz; al = COLOR.a; }
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float is = dot(normalize(wn), normalize(vec3(0.42, 0.80, 0.38)));
	float ke = 1.0 - abs(dot(normalize(NORMAL), VIEW));
	vec3 c = mix(c0, c1, smoothstep(-0.45, -0.25, is));
	c = mix(c, mix(c1, c2, 0.5), smoothstep(0.55, 0.75, ke) * smoothstep(-0.2, 0.1, -is));     // alt kenardan sızan ışık
	c = mix(c, c2, hd_sm(0.72, 0.80, is));
	c = mix(c, c0 * 0.6, hd_sm(0.80, 0.92, ke) * 0.6);
	{ hd_k *= (hd_ken((al) - (0.03))); }
	ALBEDO = c;
	if (hd_k < 0.5) { discard; }
}
"""


static func _damlalar(pj, pal: Array, n: int, dur: float, fn: Callable) -> void:
	var x: MultiMeshInstance3D = I.suru(pj, _damla(), pal, n, dur, func(i: int, u: float) -> Array: return fn.call(i, u * dur))
	x.material_override = I.cached("krb_dml" + pal[1].to_html(), func(): return Y._mal(DAMLA_SH, "krb_damla", pal))


# ------------------------------------------------------------------ 066 Gamayudan
const PUF_R := {"RightUpperArm": Vector3(-0.35, -0.70, 0.55), "RightLowerArm": Vector3(0.50, 0.75, 0.42)}
const PUF_L := {"LeftUpperArm": Vector3(0.40, -0.80, 0.30), "LeftLowerArm": Vector3(0.20, -0.45, 0.85)}

static func gamayudan(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.7)
	var d: Vector3 = pj.fwd(c, t)
	J.poz(pj, c, 1.05, 0.1, [J.K(0.0, 0.18, 0, -16, PUF_R, PUF_L, LG.FIGHT), J.K(0.08, 0.26, 0, 20, PUF_R, PUF_L, LG.STEPIN), J.K(0.48, 0.24, 0, 16, PUF_R, PUF_L, LG.STEPIN), J.K(1.05, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var mo: Vector3 = _bas(c) + d * 0.15 - UP * 0.03
	var son: Vector3 = pj.gp(mo + d * 12.0)
	var kc := [c]
	_yag_atis(pj, func() -> Vector3:
		var x = VFX.canli(kc)
		return _bas(x) + d * 0.15 - UP * 0.03 if x != null else mo, son, 0.50, 1.0)
	pj.after(0.29, func(): _gol(pj, son, 4.5, 8.0, YAG))
	var at := son
	pj.every(8.0, 0.15, func(i, _k):
		if i % 3 == 0:
			var x = VFX.canli(kc)
			if x != null:
				for e in pj.enemies_near(x, at, 4.5):
					if pj.live(e):
						pj.st(e, "slow", 1.0), Callable())
	Combat.hit_zone(c, c.global_position, d, 12.0, 18.0, 3.0, pj.inf(c, "gamayudan", 0.8, {"knock": 9.0, "kind": "heavy"}))
	Sfx.play("water", c.global_position, 0.7)


## Kehribar iplik: ağızda ince, öne doğru boğum boğum olup ağır damlalara kopar
static func _yag_atis(pj, agiz: Callable, son: Vector3, sure: float, s: float) -> void:
	var a0: Vector3 = agiz.call()
	var L := a0.distance_to(son)
	var yol := func(z: float) -> Vector3:
		var a: Vector3 = agiz.call()
		return a.lerp(son, z) + UP * sin(z * PI) * L * 0.055
	teller(pj, sure + 0.16, 1, func(_k: int, el: float) -> Array:
		var on := minf(el / 0.20, 1.0) * 0.42
		var ar := clampf((el - sure) / 0.14, 0.0, 1.0) * 0.42
		if on - ar < 0.03:
			return []
		var P := []
		for i in 13:
			var z := lerpf(ar, on, i / 12.0)
			P.append(yol.call(z) + UP * 0.03 * sin(z * 60.0 - el * 26.0) * z * 2.0)
		return P, func(_k: int, z: float) -> float: return s * (0.035 + 0.075 * z + 0.055 * z * maxf(0.0, sin(z * 24.0))) * (1.0 - smoothstep(0.93, 1.0, z)), tel_m(YAG, 1.0), Callable(), 1.0, 8)
	const N := 26
	var T := []
	for i in N:
		T.append([i * sure / N, randf_range(0.30, 0.38), Vector3(randf_range(-1, 1), randf_range(-0.6, 0.6), randf_range(-1, 1)), randf_range(0.75, 1.35)])
	_damlalar(pj, YAG, N, sure + 0.75, func(i: int, el: float) -> Array:
		var q: Array = T[i]
		var u := (el - float(q[0])) / float(q[1])
		if u < 0.22 or u > 1.0:
			return SU._gizli()
		var p: Vector3 = yol.call(u) + (q[2] as Vector3) * 0.75 * u * u
		var v: Vector3 = (yol.call(minf(u + 0.03, 1.0)) as Vector3) - (yol.call(u - 0.03) as Vector3)
		var g: float = float(q[3]) * s * lerpf(0.16, 0.42, u)
		return [Transform3D(_yb(v, UP) * Basis.from_scale(Vector3(g, g * lerpf(1.7, 1.05, u), g)), p), 0.5, 1.0])


# ------------------------------------------------------------------ 067 Kebari Senbon
static func kebari_senbon(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.0)
	var pal := _sac_pal(c)
	var d: Vector3 = pj.fwd(c, t)
	var sd := d.cross(UP).normalized()
	J.poz(pj, c, 1.25, 0.2, [J.K(0.0, 0.30, 0, 10, J.G_R, J.G_L, LG.FIGHT), J.K(0.16, 0.48, 0, 38, {"RightUpperArm": Vector3(-0.7, -0.6, -0.35), "RightLowerArm": Vector3(-0.6, -0.7, -0.35)}, {"LeftUpperArm": Vector3(0.7, -0.6, -0.35), "LeftLowerArm": Vector3(0.6, -0.7, -0.35)}, LG.LOW), J.K(0.85, 0.46, 0, 34, {"RightUpperArm": Vector3(-0.7, -0.6, -0.35), "RightLowerArm": Vector3(-0.6, -0.7, -0.35)}, {"LeftUpperArm": Vector3(0.7, -0.6, -0.35), "LeftLowerArm": Vector3(0.6, -0.7, -0.35)}, LG.LOW), J.K(1.25, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var kc := [c]
	const N := 40
	_tutamlar(pj, pal, N, 1.45, func(i: int, el: float) -> Array:
		var x = VFX.canli(kc)
		if x == null:
			return SU._gizli()
		var B := Basis(UP, atan2(d.x, d.z))
		var f := i * 2.39996
		var h := 1.0 - (i + 0.5) / N * 1.15                          # tepeden enseye
		var rr := sqrt(maxf(0.0, 1.0 - h * h))
		var n := (B * Vector3(cos(f) * rr, h, sin(f) * rr - 0.25)).normalized()
		var kalk := smoothstep(0.0, 0.16, el)                          # dipler kalkar, dikenleşir
		var yat := smoothstep(0.84, 1.20, el)                          # kalan saç geriye yatar
		var tp := 0.07 * sin(el * 58.0 + i) * kalk * (1.0 - smoothstep(0.75, 0.9, el))      # her salışta titrer
		var yn := (n * 0.6 - d * 0.5).slerp((n + UP * 0.22 + d * 0.30).normalized(), kalk).slerp((-d * 0.9 - UP * 0.35 + n * 0.35).normalized(), yat)
		var uz := lerpf(0.10, 0.46 + 0.16 * sin(i * 2.7), kalk) * lerpf(1.0, 0.45, yat)
		var kl := 0.085 * (1.0 - smoothstep(1.22, 1.45, el))
		return [Transform3D(_yb(yn + sd * tp, -d) * Basis.from_scale(Vector3(kl * lerpf(1.6, 1.0, kalk), uz, kl)), _bas(x) + n * 0.085), fposmod(f, 1.0), 1.0])
	Sfx.play("whoosh", c.global_position, 1.7)
	var im: ArrayMesh = _tutam()
	var ig: Material = I.cached("krb_igne" + pal[1].to_html(), func():
		return Y._mal(TUTAM_SH.replace("ton = COLOR.r; al = COLOR.a;", "ton = 0.8; al = 1.0;"), "krb_igne", pal))
	for g in 10:                                                       # on dar tarak, her biri beş iğne
		var ya := randf_range(-0.28, 0.28)
		var yu := randf_range(-0.10, 0.10)
		for k in 5:
			pj.after(0.2 + (g * 5 + k) * 0.012, func():
				var x = VFX.canli(kc)
				if x == null:
					return
				var n := Node3D.new()
				var y := I.mi(im, ig)
				y.basis = Basis(Vector3.RIGHT, -PI * 0.5) * Basis.from_scale(Vector3(0.030, 0.62, 0.030))
				y.position.z = 0.3
				n.add_child(y)
				var dr := (d + sd * (ya + (k - 2) * 0.018) + UP * (yu + (k - 2) * 0.006)).normalized()
				var hd := _bas(x) + d * 0.25 + sd * ((k - 2) * 0.085 + ya * 0.6) + UP * (0.12 - absf(k - 2) * 0.03)
				pj.shot(x, hd, dr, 55.0, n, pj.inf(x, "kebari_senbon", 0.06, {"knock": 0.5, "kind": "light", "bleed": 1.0}), null, false, 1.2, func(p: Vector3, h):
					if h != null:
						if k % 2 == 0:                                       # küçük eğik çentik
							var yc := (sd * 0.8 + UP * (0.6 if g % 2 == 0 else -0.6)).normalized()
							I.suru(pj, I.kiymik_mesh(), [pal[0], Color("B8AFA4"), Color("FFFFFF")], 1, 0.20, func(_i: int, u: float) -> Array:
								return [Transform3D(Basis(Quaternion(UP, yc)) * Basis.from_scale(Vector3(0.30, 0.62, 0.30) * (1.0 - u * 0.7)), p), 0.95, 1.0 - u])
					elif k % 2 == 0 and absf(p.y - pj.gp(p).y) < 0.5:
						var s := I.mi(im, ig)
						I.koy(pj, s, p - dr * 0.30)
						s.global_basis = _yb(dr, UP) * Basis.from_scale(Vector3(0.030, 0.62, 0.030))
						var tw := s.create_tween()
						tw.tween_interval(1.6)
						tw.tween_property(s, "scale", Vector3(0.002, 0.3, 0.002), 0.4)
						tw.tween_callback(s.queue_free)))


# ------------------------------------------------------------------ 068 Ranjishigami
static func ranjishigami_no_jutsu(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 14.0)
	pj.busy(c, 1.2)
	if tt == null:
		return
	var pal := _sac_pal(c)
	var kc := [c]
	var kt := [tt]
	var CEK_R := {"RightUpperArm": Vector3(-0.55, -0.55, -0.35), "RightLowerArm": Vector3(-0.15, 0.10, 0.95)}
	var CEK_L := {"LeftUpperArm": Vector3(0.55, -0.55, -0.35), "LeftLowerArm": Vector3(0.15, 0.10, 0.95)}
	J.poz(pj, c, 1.5, 0.35, [J.K(0.0, 0.18, 0, -8, J.G_R, J.G_L, LG.FIGHT), J.K(0.14, 0.30, 0, 24, J.G_R, J.G_L, LG.STEPIN), J.K(0.34, 0.30, 0, 14, J.G_R, J.G_L, LG.STEPIN), J.K(0.50, 0.36, 0, -16, CEK_R, CEK_L, LG.LOW), J.K(1.15, 0.36, 0, -14, CEK_R, CEK_L, LG.LOW), J.K(1.5, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	const YL := 30                                                        # ense arkasında kabaran yele
	_tutamlar(pj, pal, YL, 2.95, func(i: int, el: float) -> Array:
		var x = VFX.canli(kc)
		if x == null:
			return SU._gizli()
		var fd: Vector3 = x.face_dir()
		var sg := fd.cross(UP)
		var a := (i % 10) / 9.0 * 2.0 - 1.0
		var r := i / 10
		var kb := smoothstep(0.0, 0.18, el) * (1.0 - smoothstep(2.6, 2.95, el))
		var yn := (-fd * (0.9 - 0.25 * r) + sg * a * 0.85 + UP * (0.75 - 0.55 * r - a * a * 0.4) + UP * 0.10 * sin(el * 5.0 + i)).normalized()
		return [Transform3D(_yb(yn, -UP) * Basis.from_scale(Vector3(0.20, 0.30 + 0.50 * kb, 0.20) * (0.35 + 0.65 * kb) * smoothstep(0.0, 0.06, el)), _bas(x) - fd * 0.06 - UP * 0.06 * r + sg * a * 0.05), fposmod(i * 0.61, 1.0), 1.0])
	Sfx.play("whoosh", c.global_position, 0.8)
	const KN := 8
	const M := 26
	var son := [tt.global_position]
	teller(pj, 2.95, KN, func(k: int, el: float) -> Array:
		var x = VFX.canli(kc)
		if x == null:
			return []
		var h = VFX.canli(kt)
		if h != null:
			son[0] = h.global_position
		var hb := I.boy(h) if h != null else 1.75
		var kal: float = K.kenar(h) if h != null else 0.4
		var fd: Vector3 = x.face_dir()
		var a: Vector3 = _bas(x) - fd * 0.10
		var he: Vector3 = son[0]
		var w := -1.0 if k % 2 == 0 else 1.0
		var yk := (k / 2) / 3.0
		var dz := (he - a) * Vector3(1, 0, 1)
		var L := maxf(dz.length(), 0.3)
		dz /= L
		var sg := dz.cross(UP)
		var uz := 1.0 - pow(1.0 - clampf((el - 0.02 * (k / 2)) / 0.32, 0.0, 1.0), 2.0)          # iki pençe açılır
		var sar := smoothstep(0.30, 0.52, el)                                                      # uçlar hedefi dolanır
		var ger := smoothstep(0.42, 0.62, el) * (1.0 - smoothstep(2.32, 2.45, el))                  # sargı çekilince teller düzleşir
		var bir := smoothstep(2.35, 2.90, el)                                                      # bırakınca uçlar geri dalgalanır
		var nb := 0.0
		for z in 4:                                                                                 # her sıkışta kısa nabız
			var q := el - 0.85 - z * 0.5
			if q > 0.0:
				nb = maxf(nb, exp(-q * 9.0))
		var P := []
		var ge := lerpf(1.0, 0.30, ger)
		var yuk := lerpf(0.25, 0.92, yk) * hb
		for i in M:
			var s := i / float(M - 1) * uz * (1.0 - bir * 0.86)
			var g := clampf(s / 0.62, 0.0, 1.0)
			var yan := (0.62 + 0.18 * yk) * w
			var acik := sin(g * PI * 0.62) * ge * (1.0 + 0.6 * (L / 8.0))
			var he2 := he + sg * (kal + 0.18) * w + UP * yuk
			var p := a.lerp(he2, g) + sg * yan * acik + UP * sin(g * PI) * 0.45 * (0.4 + yk) * ge
			p += (sg * sin(g * 11.0 + k * 1.9 - el * 7.0) + UP * cos(g * 9.0 + k - el * 6.0)) * 0.13 * sin(g * PI) * (1.0 - ger * 0.9)
			if s > 0.62:                                                                              # pençe ucu: yan geçer, arkadan kapanır
				var v := (s - 0.62) / 0.38
				var ac := v * lerpf(1.3, 5.2, sar)
				var rr := (kal + lerpf(0.42, 0.10, sar)) * (1.0 - 0.10 * nb) + 0.02 * k * 0.4
				p = he + (sg * w * cos(ac) + dz * sin(ac)) * rr + UP * (yuk + v * 0.22 * (1.0 if k % 4 < 2 else -1.0) * sar)
			if bir > 0.0:                                                                             # geri savrulan uç
				p += (UP * 0.55 * sin(s * 7.0 - bir * 6.0 + k) + sg * w * 0.5 * sin(s * 5.0 - bir * 5.0)) * s * bir
			P.append(p)
		return P, func(k: int, s: float) -> float: return (0.062 - 0.006 * (k % 3)) * (1.0 - 0.45 * s) * (1.0 - smoothstep(0.86, 1.0, s) * 0.95), tel_m(pal), func(el: float) -> float: return 1.0 - smoothstep(2.75, 2.95, el))
	pj.after(0.35, func():
		if not pj.live(tt):
			return
		pj.st(tt, "bind", 2.4)
		pj.every(2.0, 0.5, func(_i, _k):
			var h = VFX.canli(kt)
			var x = VFX.canli(kc)
			if x != null and pj.live(h):
				h.take_hit(pj.inf(x, "ranjishigami_no_jutsu", 0.25, {"knock": 0.0, "kind": "light"})), Callable())
		Combat.popup_text(tt.global_position + UP * 2.4, "Yeleye sarıldı!", Color(0.95, 0.9, 0.8)))


# ------------------------------------------------------------------ 069 Hari Jizō
static func hari_jizo(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 0.4)
	var pal := _sac_pal(c)
	var KP_R := {"RightUpperArm": Vector3(-0.30, -0.80, 0.50), "RightLowerArm": Vector3(0.75, 0.30, 0.55)}
	var KP_L := {"LeftUpperArm": Vector3(0.30, -0.80, 0.50), "LeftLowerArm": Vector3(-0.75, 0.30, 0.55)}
	J.poz(pj, c, 0.75, 0.15, [J.K(0.0, 0.25, 0, 14, KP_R, KP_L, LG.FIGHT), J.K(0.12, 0.40, 0, 34, KP_R, KP_L, LG.LOW), J.K(0.55, 0.36, 0, 28, KP_R, KP_L, LG.LOW), J.K(0.75, 0.2, 0, 8, J.G_R, J.G_L, LG.FIGHT)])
	Sfx.play("whoosh", c.global_position, 0.7)
	var by := I.boy(c)
	var kc := [c]
	const SR := 7
	const KL := 15
	var VUR := []                                                  # [yön, an]
	var S := {"t": 0.0, "can": float(c.hp) if c.get("hp") != null else 0.0}
	_tutamlar(pj, pal, SR * KL, 4.55, func(i: int, el: float) -> Array:
		var x = VFX.canli(kc)
		if x == null:
			return SU._gizli()
		S["t"] = el
		var r := i / KL                                              # 0 alt .. 6 tepe
		var f := TAU * (i % KL + 0.5 * (r % 2)) / KL + 0.15 * sin(i * 3.7)
		var s := r / float(SR - 1)
		var dv := Vector3(cos(f), 0, sin(f))
		var el_ := lerpf(-0.35, 1.25, s)                              # dışa bakış yüksekliği
		var ge := (0.40 + 0.24 * sin(PI * (0.16 + s * 0.72))) * by / 1.8
		var t0 := 0.02 + (1.0 - s) * 0.12
		var ku := clampf((el - t0) / 0.16, 0.0, 1.0)
		ku = 1.0 + 1.9 * pow(ku - 1.0, 3.0) + 0.9 * pow(ku - 1.0, 2.0)
		var ta := 3.98 + (1.0 - s) * 0.26                               # tepeden açılır
		var ac := smoothstep(ta, ta + 0.26, el)
		var sek := 0.0
		for v in VUR:                                                  # vurulan sıra dışarı sekip geri kilitlenir
			var z: float = el - float(v[1])
			if z >= 0.0 and z < 0.5:
				sek = maxf(sek, smoothstep(0.25, 0.85, dv.dot(v[0])) * (1.0 - absf(s - 0.5) * 0.9) * (smoothstep(0.0, 0.05, z) * (1.0 - smoothstep(0.14, 0.34, z)) + 0.12 * sin(z * 40.0) * exp(-z * 9.0)))
		var yn := (dv * cos(el_) + UP * sin(el_)).normalized()
		var yat := (UP * 0.95 + dv * 0.5).normalized()                  # plaka üst üste biner: yukarı-dışa bakar
		var y := yat.slerp(yn, 0.42 + 0.55 * sek)
		y = (-dv * 0.2 - UP).normalized().slerp(y, clampf(ku, 0.0, 1.0)) if ku < 1.0 else y
		y = y.slerp((dv * 0.9 - UP * 0.55).normalized(), ac)
		var p: Vector3 = x.global_position + UP * (0.02 + s * 0.94) * by * lerpf(0.55, 1.0, clampf(ku, 0, 1)) + dv * ge * (0.62 + 0.38 * ku) * (1.0 - 0.42 * s * s) + yn * 0.22 * sek - UP * ac * 0.35
		var uz := (0.62 + 0.16 * sin(i * 5.1)) * by / 1.8 * (1.0 + 0.25 * sek)
		return [Transform3D(_yb(y, yn) * Basis.from_scale(Vector3(0.34, uz, 0.26) * maxf(ku, 0.0) * (1.0 - 0.85 * smoothstep(ta + 0.10, ta + 0.30, el))), p), 0.25 + 0.55 * fposmod(i * 0.61803, 1.0) + 0.25 * sek, 1.0])
	if c is Player:
		Buffs.add("hari_jizo", 4.0, {"armor": 0.1, "_name": "Diken Bekçisi"})
	pj.every(4.0, 0.25, func(_i, _k):
		var x: Node3D = VFX.canli(kc)
		if not pj.live(x):
			return
		var L: Array = pj.hit(x, x.global_position + UP, 2.2, pj.inf(x, "hari_jizo", 0.15, {"knock": 6.0, "kind": "light", "bleed": 1.0}))
		var hp := float(x.hp) if x.get("hp") != null else 0.0
		if L.is_empty() and hp < float(S["can"]) - 0.01:
			L = pj.enemies_near(x, x.global_position, 12.0).slice(0, 1)
		S["can"] = hp
		for e in L:
			if is_instance_valid(e):
				var d: Vector3 = (e.global_position - x.global_position) * Vector3(1, 0, 1)
				VUR.append([d.normalized() if d.length() > 0.05 else Vector3.FORWARD, S["t"]])
				Sfx.play("blade", x.global_position, 1.5, 0.35)
		while VUR.size() > 6:
			VUR.pop_front(), Callable())


# ------------------------------------------------------------------ 070 Gamaguchi Shibari
const MIDE_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque, shadows_disabled;
uniform vec3 c0 : source_color = vec3(0.3);
uniform vec3 c1 : source_color = vec3(0.6);
uniform vec3 c2 : source_color = vec3(0.9);
uniform vec4 dok[4];                     // temas yerleri (dünya), w güç
instance uniform float toh = 0.0;
varying vec3 wn;
varying vec3 ch;
varying vec3 lp;
varying float cu;
""" + I.GUR + """
void vertex() {
	lp = VERTEX; ch = COLOR.rgb;
	float h = clamp(VERTEX.y / 3.4, 0.0, 1.0);
	VERTEX += NORMAL * 0.055 * sin(TIME * 3.2 - VERTEX.y * 2.2 + toh) * (0.4 + ch.b);        // yukarı yürüyen kasılma
	vec3 p = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	cu = 0.0;
	for (int i = 0; i < 4; i++) {
		vec3 q = p - dok[i].xyz;
		float g = dok[i].w * exp(-dot(q, q) * 0.55);
		cu = max(cu, g);
	}
	VERTEX.z += cu * 0.75;                                                                     // elastik çukur: dışarı gömülür
	wn = (MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz;
}
void fragment() {
	vec3 w = normalize(wn) * (FRONT_FACING ? 1.0 : -1.0);
	float is = dot(w, normalize(vec3(0.42, 0.80, 0.38))) * 0.5 + 0.5;
	float n = ivn(lp * vec3(3.0, 7.0, 3.0) + toh);
	float t = is * 0.70 + ch.b * 0.34 + (n - 0.5) * 0.18 - ch.r * 0.35;
	vec3 c = mix(c0, c1, smoothstep(0.34, 0.44, t));
	c = mix(c, c2, smoothstep(0.80, 0.88, t));
	c = mix(c, c0 * 0.55, smoothstep(0.45, 0.8, ch.r) * 0.85);
	c = mix(c, mix(c0, vec3(0.45, 0.16, 0.35), 0.6), smoothstep(0.4, 0.8, ch.g) * 0.7);             // damar
	float pr = ivn(vec3(lp.x * 5.0, lp.y * 1.4 + TIME * 0.12, toh));
	c = mix(c, vec3(1.0, 0.86, 0.74), smoothstep(0.80, 0.84, pr) * smoothstep(0.55, 0.8, is) * 0.8);  // ıslak parıltı
	c = mix(c, c0, cu * 0.55);
	ALBEDO = c;
}
"""

const TABAN_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque, shadows_disabled;
uniform vec3 c0 : source_color = vec3(0.3);
uniform vec3 c1 : source_color = vec3(0.6);
uniform vec3 c2 : source_color = vec3(0.9);
uniform float ac = 0.0;
varying vec2 q;
varying float yk;
""" + I.GUR + """
float kiv(vec2 p) { float r = length(p), a = atan(p.y, p.x); float w = sin(r * 17.0 + sin(a * 3.0) * 1.6 + ivn(vec3(p * 3.0, 2.0)) * 3.0 - TIME * 1.1); return 0.5 + 0.5 * w; }
void vertex() {
	q = UV; float r = length(q);
	yk = kiv(q);
	VERTEX.y += (0.05 + 0.24 * yk * smoothstep(0.05, 0.35, r)) * ac * smoothstep(1.0, 0.86, r);
}
void fragment() {
	float r = length(q) + (ivn(vec3(q * 7.0, 5.0)) - 0.5) * 0.14;
	if (r > 0.95 * ac) { discard; }
	float e = 0.02;
	vec3 n = normalize(vec3(kiv(q + vec2(e, 0.0)) - kiv(q - vec2(e, 0.0)), 0.35, kiv(q + vec2(0.0, e)) - kiv(q - vec2(0.0, e))));
	float t = dot(n * vec3(-1.0, 1.0, -1.0), normalize(vec3(0.42, 0.80, 0.38))) * 0.5 + 0.3 * yk + 0.12;
	vec3 c = mix(c0 * 0.6, c0, smoothstep(0.10, 0.25, yk));
	c = mix(c, c1, smoothstep(0.42, 0.52, t));
	c = mix(c, c2, smoothstep(0.80, 0.86, t));
	c = mix(c, c0 * 0.45, smoothstep(0.88, 0.94, r / max(ac, 0.01)));
	ALBEDO = c;
}
"""


static func kuchiyose_gamaguchi_shibari(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.0)
	var tt = pj.tg(c, t, 16.0)
	var A := {"RightUpperArm": Vector3(-0.25, -0.70, 0.66), "RightLowerArm": Vector3(0.05, -0.90, 0.42)}
	var B := {"LeftUpperArm": Vector3(0.25, -0.70, 0.66), "LeftLowerArm": Vector3(-0.05, -0.90, 0.42)}
	J.poz(pj, c, 1.25, 0.1, [J.K(0.0, 0.40, 0, 26, A, B, LG.LOW), J.K(0.08, 0.62, 0, 44, A, B, LG.LOW), J.K(0.95, 0.60, 0, 40, A, B, LG.LOW), J.K(1.25, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var n := Mide.new()
	n.pj = pj
	n.c = c
	n.at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 7.0)
	n.k = maxf(1.0, (K.kenar(tt) + 2.0) / 5.0) if tt else 1.0        # dev gövde de midenin içinde kalır
	pj.get_tree().current_scene.add_child(n)
	Sfx.play("earth", c.global_position, 0.8, 0.6)


class Mide extends Node:
	const TUT := 6.0
	var pj
	var c: Node3D
	var at: Vector3
	var k := 1.0
	var t := 0.0
	var tik := 0
	var kok: Node3D
	var tab: ShaderMaterial
	var et: ShaderMaterial
	var duvar := []            # [düğüm, açı, gecikme]
	var tutulan := {}          # kimlik -> bağ var
	var DOK := [Vector4.ZERO, Vector4.ZERO, Vector4.ZERO, Vector4.ZERO]
	var kapandi := false
	var kz := 0.0

	func _ready() -> void:
		kok = Node3D.new()
		pj.get_tree().current_scene.add_child(kok)
		kok.global_position = at
		tab = Y._mal(TABAN_SH, "krb_taban", ET)
		var z: MeshInstance3D = I.mi(LazyFx.g("KurbagaV2")._yer_ag(pj, at, 5.9 * k, 41), tab)
		z.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		kok.add_child(z)
		et = Y._mal(MIDE_SH, "krb_mide", ET)
		var ac := 0.0
		for i in 8:                                             # aralıkları eşit olmayan sekiz sırt: üç geniş geçit açık kalır
			var bos: float = [0.62, 0.60, 1.02, 0.60, 0.63, 1.05, 0.60, 1.0][i]
			ac += bos
			var x: MeshInstance3D = K.parca("yol_hayvan", "duvar%d" % (i % 3))
			x.material_override = et
			x.set_instance_shader_parameter("toh", i * 1.7)
			x.extra_cull_margin = 2.0
			var g := Node3D.new()
			kok.add_child(g)
			var yn := Vector3(cos(ac), 0, sin(ac))
			g.global_position = pj.gp(at + yn * 5.15 * k) - UP * 0.15
			g.global_basis = Basis(UP, atan2(yn.x, yn.z))
			g.add_child(x)
			x.scale = Vector3(1.25 + 0.12 * (i % 3), 0.001, 1.15) * k
			duvar.append([x, Vector3(1.25 + 0.12 * (i % 3), 1.10 + 0.16 * ((i * 5) % 4), 1.15) * k, 0.05 * ((i * 3) % 8)])
		Sfx.play("earth", at, 0.6)
		pj.shake(0.5)

	func _process(dt: float) -> void:
		if Game.paused:
			return
		if kapandi:
			kz += dt
		tab.set_shader_parameter("ac", smoothstep(0.0, 0.45, t) * (1.0 - smoothstep(0.55, 1.2, kz)))
		for i in duvar.size():
			var q: Array = duvar[i]
			var u := clampf((t - float(q[2])) / 0.42, 0.0, 1.0)
			var g := 1.0 + 2.4 * pow(u - 1.0, 3.0) + 1.4 * pow(u - 1.0, 2.0)
			var s := smoothstep(float(q[2]), float(q[2]) + 0.65, kz)     # yanlardan geri soyulur: tepesi dışa devrilir
			var b: Vector3 = q[1]
			(q[0] as Node3D).scale = Vector3(b.x * (1.0 - 0.35 * s), maxf(0.001, b.y * g * (1.0 - 0.55 * s * s)), b.z)
			(q[0] as Node3D).rotation.x = 1.75 * s * s
			(q[0] as Node3D).position.y = -1.6 * k * smoothstep(0.55, 1.0, s)
		var L: Array = pj.enemies_near(c, at, 6.4 * k) if is_instance_valid(c) else []
		for i in 4:
			var v: Vector4 = DOK[i]
			var w := 0.0
			if i < L.size() and is_instance_valid(L[i]):
				var p: Vector3 = L[i].global_position
				v = Vector4(p.x, p.y + 1.1, p.z, v.w)
				w = 1.0
			v.w = lerpf(v.w, w, minf(1.0, dt * 6.0))
			DOK[i] = v
		et.set_shader_parameter("dok", PackedVector4Array(DOK))

	func _physics_process(dt: float) -> void:
		if Game.paused or kapandi:
			return
		t += dt
		if t >= TUT + 0.4 or not pj.live(c):
			kapandi = true
			Sfx.play("earth", at, 0.5, 0.6)
			get_tree().create_timer(1.4).timeout.connect(queue_free)
			return
		if t >= 0.35 + tik * 0.5:
			tik += 1
			for e in pj.enemies_near(c, at, 5.2 * k):
				sar(e)
				pj.st(e, "bind", 0.6)
				e.take_hit(pj.inf(c, "kuchiyose_gamaguchi_shibari", 0.12, {"knock": 0.0, "kind": "light", "attacker": c}))
				if tik % 2 == 0 and tik < 12 and is_instance_valid(e):
					var u: Vector3 = e.global_position + UP * (I.boy(e) + 1.6)
					LazyFx.g("KurbagaV2")._damlalar(pj, [Color("4F6B1A"), Color("A9C23A"), Color("F4FFB0")], 5, 0.55, func(i: int, el: float) -> Array:   # mide suyu damlar
						var z := el - 0.05 * i
						if z < 0.0 or z > 0.32:
							return SU._gizli()
						return [Transform3D(Basis(Vector3.RIGHT, PI) * Basis.from_scale(Vector3(0.12, 0.17, 0.12)), u + Vector3(sin(i * 2.4) * 0.35, -z * z * 14.0 - z * 0.6, cos(i * 2.4) * 0.35)), 0.5, 1.0])

	func sar(e: Node3D) -> void:                              # tabandan çıkan et kordonları bacakları ve beli dolar
		var id := e.get_instance_id()
		if tutulan.has(id) or tutulan.size() >= 4:
			return
		tutulan[id] = true
		var ke := [e]
		var kn := [self]
		var g: float = K.kenar(e)
		var h := I.boy(e)
		var son := [e.global_position]
		LazyFx.g("KurbagaV2").teller(pj, TUT + 1.2, 3, func(i: int, el: float) -> Array:
			var y = VFX.canli(ke)
			var m = VFX.canli(kn)
			if y != null:
				son[0] = y.global_position
			var bit: bool = m == null or m.kapandi or not pj.live(y) or (son[0] as Vector3).distance_to(m.at) > 5.6 * m.k + g + 1.0
			var A: Dictionary = m.tutulan if m != null else {}
			var z: float = A.get("z%d%d" % [id, i], 0.0)
			z = move_toward(z, 0.0 if bit else 1.0, 0.045)
			if m != null:
				A["z%d%d" % [id, i]] = z
			if z < 0.05:
				return []
			var a0 := i * TAU / 3.0 + 0.4
			var o: Vector3 = son[0]
			var P := []
			for j in 20:
				var s := j / 19.0 * z
				var a := a0 + s * 5.0
				var rr := lerpf(g + 1.1, g * 0.62 + 0.10, smoothstep(0.0, 0.35, s)) + 0.015 * sin(el * 5.0 + j)
				P.append(o + Vector3(cos(a), 0, sin(a)) * rr + UP * (h * (0.06 + 0.12 * i) * smoothstep(0.1, 0.4, s) + h * 0.32 * s * s - 0.08 * (1.0 - s)))
			return P, func(_i: int, s: float) -> float: return 0.105 * (1.0 - 0.72 * s) * clampf(g / 0.4, 0.9, 5.0), LazyFx.g("KurbagaV2").tel_m(ET, 1.0), Callable(), 1.0, 7)
		Sfx.play("water", e.global_position, 1.2, 0.5)

	func _exit_tree() -> void:
		if is_instance_valid(kok):
			kok.queue_free()


# ---------------------------------------------------------------- oyundaki küçük kurbağa çağrısı (aynı iskelet, bu işin boyunda)
static func _kurbaga(pj, at: Vector3, d: Vector3, h: float, klip: String, kal: float) -> Node3D:
	var n := Node3D.new()
	var o := {"root": n}
	BL.build(o, "toad_small", h)
	pj.scene_add(n, at)
	n.global_basis = Basis(UP, atan2(-d.x, -d.z))
	n.scale = Vector3(1.15, 0.03, 1.15)
	var tw := n.create_tween()                                       # yerden kabarıp oturur; duman yok
	tw.tween_property(n, "scale", Vector3(0.90, 1.16, 0.90), 0.11).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
	tw.tween_property(n, "scale", Vector3.ONE, 0.09)
	tw.tween_interval(maxf(0.05, kal - 0.42))
	tw.tween_property(n, "scale", Vector3(1.10, 0.80, 1.10), 0.08)
	tw.tween_property(n, "scale", Vector3(0.75, 0.02, 0.75), 0.14)
	tw.tween_callback(n.queue_free)
	var ap: AnimationPlayer = o["bl_ap"]
	if ap.has_animation(klip):
		ap.play(klip, 0.08)
	n.set_meta("ap", ap)
	LazyFx.g("KapiV2")._alcak_toz(pj, at, 5, 1.3, 0.5)
	return n


# ------------------------------------------------------------------ 071 Katon: Gamayu Endan
const DALGA_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque, shadows_disabled;
uniform float el = 0.0;
uniform float gen = 2.0;
uniform float yuk = 2.4;
varying vec2 q;
varying float ust;
""" + I.GUR + """
void vertex() {
	float u = UV.x * 2.0 - 1.0, s = UV.y;                            // s: 0 arka etek .. 0.55 tepe .. 1 öne kıvrılan ağız
	q = vec2(u, s);
	float ke = 1.0 - pow(abs(u), 2.6);
	float h = yuk * (0.35 + 0.65 * ke) * (1.0 + 0.16 * sin(u * 7.0 + el * 9.0) + 0.12 * sin(u * 13.0 - el * 13.0));
	float y, z;
	if (s < 0.55) { float k = s / 0.55; y = h * pow(k, 1.7); z = -mix(4.6, 0.0, k) * (0.5 + 0.5 * ke); }
	else { float a = (s - 0.55) / 0.45 * 3.9; y = h - h * 0.34 * (1.0 - cos(a)); z = h * 0.40 * sin(a) + h * 0.10 * a; }
	z -= u * u * gen * 0.55;                                           // kanatlar geride kalan hilal
	ust = s;
	float dl = ivn(vec3(u * 9.0, s * 6.0 - el * 7.0, 1.0)) - 0.5;
	y += dl * 0.45 * smoothstep(0.2, 0.6, s);
	VERTEX = vec3(u * gen, max(y, 0.02), -z);
}
void fragment() {
	float ak = ivn(vec3(q.x * 8.0, q.y * 7.0 - el * 9.0, 3.0));
	float ince = ivn(vec3(q.x * 26.0, q.y * 13.0 - el * 15.0, 9.0));
	float n = ak * 0.65 + ince * 0.35;
	float t = n * 0.75 + smoothstep(0.15, 0.62, q.y) * 0.42 - smoothstep(0.80, 1.0, q.y) * 0.30;
	vec3 c = mix(vec3(0.36, 0.03, 0.03), vec3(0.80, 0.10, 0.04), smoothstep(0.30, 0.42, t));
	c = mix(c, vec3(1.0, 0.42, 0.07), smoothstep(0.55, 0.64, t));
	c = mix(c, vec3(1.0, 0.84, 0.36) * 1.15, smoothstep(0.78, 0.86, t));
	float ip = abs(fract(q.x * 2.6 + sin(q.y * 6.0 - el * 4.0) * 0.18) - 0.5);                          // içinde sürüklenen kehribar yağ damarı
	c = mix(c, vec3(1.0, 0.66, 0.16), smoothstep(0.07, 0.035, ip) * smoothstep(0.05, 0.3, q.y) * smoothstep(0.75, 0.5, q.y));
	float yir = smoothstep(0.75, 1.0, abs(q.x)) * 0.8 + smoothstep(0.35, 0.0, q.y) * 0.95 + smoothstep(0.55, 0.95, el) * 1.15 + smoothstep(0.86, 1.0, q.y) * 0.5;
	if (n < yir - 0.02) { discard; }
	if (n < yir + 0.07) { c = mix(c, vec3(1.0, 0.78, 0.30), 0.8); }
	ALBEDO = c;
}
"""


static func _dalga_ag() -> ArrayMesh:
	return I.cached("krb_dalga", func() -> ArrayMesh:
		var V := PackedVector3Array()
		var T := PackedVector2Array()
		var X := PackedInt32Array()
		for j in 25:
			for i in 41:
				V.append(Vector3(i / 20.0 - 1.0, j / 24.0, 0))
				T.append(Vector2(i / 40.0, j / 24.0))
				if i < 40 and j < 24:
					var w := j * 41 + i
					X.append_array([w, w + 1, w + 42, w, w + 42, w + 41])
		var A := []
		A.resize(Mesh.ARRAY_MAX)
		A[Mesh.ARRAY_VERTEX] = V
		A[Mesh.ARRAY_TEX_UV] = T
		A[Mesh.ARRAY_INDEX] = X
		var m := ArrayMesh.new()
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, A)
		m.custom_aabb = AABB(Vector3(-12, -1, -9), Vector3(24, 9, 18))
		return m)


## Alev dili: kökü başlangıçta, +Y'ye kıvrılarak incelir
static func _dil_ag() -> ArrayMesh:
	return I.cached("krb_dil", func() -> ArrayMesh:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for yz in 2:
			for i in 10:
				var F := []
				for q in 2:
					var s := (i + q) / 10.0
					var w := 0.30 * pow(sin(clampf(s * 0.86 + 0.14, 0, 1) * PI), 0.8) * (1.0 - s * 0.35)
					var o := Vector3(0.20 * sin(s * 4.2) * s, s, 0.16 * sin(s * 3.0 + 1.0) * s)
					var yn := Vector3(w, 0, 0) if yz == 0 else Vector3(0, 0, w)
					F.append([o - yn, o + yn, s])
				for q in [[0, 0], [0, 1], [1, 1], [0, 0], [1, 1], [1, 0]]:
					st.set_uv(Vector2(q[1], F[q[0]][2]))
					st.add_vertex(F[q[0]][q[1]])
		return st.commit())


const DIL_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque, shadows_disabled;
varying float ton;
varying float al;
""" + I.GUR + """
void vertex() { ton = COLOR.r; al = COLOR.a; }
void fragment() {
	float n = ivn(vec3(UV.x * 4.0, UV.y * 5.0 - TIME * 5.0, ton * 19.0));
	float k = (1.0 - abs(UV.x * 2.0 - 1.0)) * (1.15 - UV.y);
	float t = k + (n - 0.5) * 0.75 - (1.0 - al) * 1.2;
	if (t < 0.12) { discard; }
	vec3 c = mix(vec3(0.62, 0.07, 0.03), vec3(1.0, 0.40, 0.07), smoothstep(0.22, 0.32, t));
	c = mix(c, vec3(1.0, 0.86, 0.42) * 1.2, smoothstep(0.55, 0.66, t));
	ALBEDO = mix(c, c * vec3(0.55, 0.32, 0.30), step(ton, 0.25));
}
"""


static func diller(pj, n: int, dur: float, fn: Callable) -> void:
	var x: MultiMeshInstance3D = I.suru(pj, _dil_ag(), ATES, n, dur, func(i: int, u: float) -> Array: return fn.call(i, u * dur))
	x.material_override = I.cached("krb_dil_m", func(): return Y._mal(DIL_SH, "krb_dil", ATES))


static func katon_gamayu_endan(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.5)
	var d: Vector3 = pj.fwd(c, t)
	var sg := d.cross(UP).normalized()
	var ta: Vector3 = pj.gp(c.global_position + sg * 1.8)
	J.poz(pj, c, 1.85, 0.7, [J.K(0.0, 0.16, 0, -6, PUF_R, PUF_L, LG.FIGHT), J.K(0.45, 0.22, 0, -22, PUF_R, PUF_L, LG.SHIFT), J.K(0.66, 0.24, 0, -24, PUF_R, PUF_L, LG.SHIFT), J.K(0.78, 0.36, 0, 22, PUF_R, PUF_L, LG.STEPIN), J.K(1.40, 0.34, 0, 18, PUF_R, PUF_L, LG.STEPIN), J.K(1.85, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var kr := _kurbaga(pj, ta, d, 1.55, "sk_yag", 2.05)
	Sfx.play("th_frog", ta, 0.9)
	var kc := [c]
	pj.after(0.4, func():                                              # kurbağanın yağı alçaktan
		var ag := ta + UP * 0.78 + d * 0.75
		_yag_atis(pj, func() -> Vector3: return ag, pj.gp(ta + d * 11.0) + UP * 0.3, 0.42, 1.45)
		Sfx.play("water", ta, 0.6))
	pj.after(0.7, func():
		var x: Node3D = VFX.canli(kc)
		if not pj.live(x):
			return
		var o: Vector3 = x.global_position
		var ag2: Vector3 = _bas(x) + d * 0.18
		# yukarıdan gelen nefes: ince boyun, öne genişleyen iki dilli alev; yağa 3 m ileride kavuşur
		diller(pj, 34, 0.62, func(i: int, el: float) -> Array:
			var z := el - 0.011 * i
			if z < 0.0 or z > 0.24:
				return SU._gizli()
			var u := z / 0.24
			var f := i * 2.4
			var q := ag2.lerp(o + d * 4.6 + sg * 0.7 + UP * 0.7, u) + (sg * cos(f) + UP * sin(f)) * 0.55 * u * u
			return [Transform3D(_yb(d * 1.2 - UP * 0.15 + (sg * cos(f) + UP * sin(f)) * 0.35, UP) * Basis.from_scale(Vector3(0.35, 0.9, 0.35) * (0.45 + 2.0 * u)), q), fposmod(f, 1.0) * 0.8 + 0.2, 1.0 - 0.5 * u])
		var m: ShaderMaterial = Y._mal(DALGA_SH, "krb_dalga", ATES)
		var w: MeshInstance3D = I.mi(_dalga_ag(), m)
		w.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		I.koy(pj, w, o)
		w.global_basis = Basis(UP, atan2(-d.x, -d.z))
		var kw := [w]
		var tw := w.create_tween()
		tw.tween_method(func(el: float):
			var y = VFX.canli(kw)
			if y == null:
				return
			var u := clampf((el - 0.06) / 0.70, 0.0, 1.0)
			var L := lerpf(2.2, 23.0, 1.0 - pow(1.0 - u, 1.7))
			m.set_shader_parameter("el", el)
			m.set_shader_parameter("gen", lerpf(1.0, 6.0, u))
			m.set_shader_parameter("yuk", lerpf(0.5, 3.1, smoothstep(0.0, 0.45, u)) * (1.0 - 0.55 * smoothstep(0.72, 1.0, el)))
			y.global_position = pj.gp(o + d * L), 0.0, 1.0, 1.0)
		tw.tween_callback(w.queue_free)
		diller(pj, 46, 1.15, func(i: int, el: float) -> Array:                # tepe ve kanatlardan kopan diller
			var t0 := 0.10 + 0.016 * i
			var z := el - t0
			if z < 0.0 or z > 0.36:
				return SU._gizli()
			var u0 := clampf((t0 - 0.06) / 0.70, 0.0, 1.0)
			var L := lerpf(2.2, 23.0, 1.0 - pow(1.0 - u0, 1.7))
			var e := sin(i * 7.3)
			var gn := lerpf(1.0, 6.0, u0)
			var p: Vector3 = pj.gp(o + d * (L - absf(e) * gn * 0.5) + sg * e * gn * 0.92) + UP * (lerpf(0.6, 2.5, u0) * (1.0 - e * e * 0.6) + z * 3.0) + d * z * 7.0
			return [Transform3D(_yb(UP + d * 0.5 + sg * e * 0.5, d) * Basis.from_scale(Vector3(0.9, 1.5, 0.9) * (0.7 + 0.4 * sin(i * 2.1)) * (1.0 - z)), p), fposmod(i * 0.618, 1.0), 1.0 - smoothstep(0.1, 0.36, z)])
		Sfx.play("fire", o, 0.6)
		Combat.hit_zone(x, o, d, 24.0, 26.0, 4.0, pj.inf(x, "katon_gamayu_endan", 1.6, {"element": "katon", "burn": 3.0, "knock": 8.0, "kind": "heavy"}))
		var gol: Vector3 = pj.gp(o + d * 12.0)
		I.leke(pj, gol, 5.0, [Color("120B09"), Color("261712"), Color("3C261C")], 0.5, 12.0, 1.5)
		_gol(pj, gol, 4.2, 5.0, ATES, 1.0, 0.45)
		diller(pj, 26, 5.4, func(i: int, el: float) -> Array:                  # yanan yağ gölü: yalnız ceplerin üstünde kısa diller
			var f := i * 2.39996
			var rr := sqrt((i + 0.5) / 26.0) * 3.3
			var ph := fposmod(el * (1.5 + 0.4 * sin(f)) + f, 1.0)
			var a := smoothstep(0.3, 0.7, el) * (1.0 - smoothstep(4.4 + 0.03 * i, 4.8 + 0.02 * i, el))
			return [Transform3D(Basis(UP, f + el) * Basis.from_scale(Vector3(0.7, 0.55 + 0.75 * sin(ph * PI), 0.7) * a), gol + Vector3(cos(f) * rr, 0.02 + ph * 0.12, sin(f) * rr)), fposmod(f, 1.0) * 0.75 + 0.25, a * (1.0 - 0.5 * ph)])
		pj.every(5.0, 0.5, func(_i, _k):
			var y = VFX.canli(kc)
			if y != null:
				for e in pj.enemies_near(y, gol, 4.0):
					e.take_hit(pj.inf(y, "katon_gamayu_endan", 0.12, {"element": "katon", "burn": 1.0, "knock": 0.0, "kind": "light"})), Callable())
		pj.shake(0.8))


# ------------------------------------------------------------------ 072 Senpō: Kawazu Naki
const YAY_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
uniform vec3 c0 : source_color = vec3(0.3);
uniform vec3 c1 : source_color = vec3(0.6);
uniform vec3 c2 : source_color = vec3(0.9);
varying float al;
varying float ton;
void vertex() { al = COLOR.a; ton = COLOR.r; }
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float k = abs(UV.y * 2.0 - 1.0), uc = sin(clamp(UV.x, 0.0, 1.0) * 3.14159);
	float e = 1.0 - k / max(uc, 0.02);
	{ hd_k *= (hd_ken((e) - (0.0))); hd_k *= (hd_ken((al) - (0.01))); }
	float ti = 0.75 + 0.25 * sin(UV.x * 60.0 - TIME * 40.0);                       // telin titreşimi
	vec3 c = mix(c0, c1, smoothstep(0.05, 0.35, e));
	c = mix(c, c2 * 1.25, smoothstep(0.55, 0.75, e * ti));
	ALBEDO = c;
	ALPHA = al * smoothstep(0.0, 0.18, e) * 0.92;
	if (hd_k < 0.01) { discard; }
	ALPHA *= hd_k;
}
"""


## Bir parantez yayı: XY düzleminde yarıçap 1, +X yanında ±58°
static func _yay_ag() -> ArrayMesh:
	return I.cached("krb_yay", func() -> ArrayMesh:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for i in 22:
			for q in [[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]]:
				var s: float = (i + q[0]) / 22.0
				var a := lerpf(-1.01, 1.01, s)
				st.set_uv(Vector2(s, q[1]))
				st.add_vertex(Vector3(cos(a), sin(a), 0) * (0.93 + 0.14 * q[1]) + Vector3(0, 0, 0.05 * (q[1] - 0.5)))
		return st.commit())


static func _yaylar(pj, n: int, dur: float, fn: Callable) -> void:
	var x: MultiMeshInstance3D = I.suru(pj, _yay_ag(), SES, n, dur, func(i: int, u: float) -> Array: return fn.call(i, u * dur))
	x.material_override = I.cached("krb_yay_m", func(): return Y._mal(YAY_SH, "krb_yay", SES))


static func senpo_kawazu_naki(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 1.6)
	var A := {"RightUpperArm": Vector3(-0.35, -0.75, 0.55), "RightLowerArm": Vector3(0.62, 0.20, 0.76)}
	var B := {"LeftUpperArm": Vector3(0.35, -0.75, 0.55), "LeftLowerArm": Vector3(-0.62, 0.20, 0.76)}
	J.poz(pj, c, 1.9, 0.4, [J.K(0.0, 0.16, 0, 0, A, B, LG.FIGHT), J.K(0.30, 0.30, 0, 8, A, B, LG.LOW), J.K(1.55, 0.30, 0, 6, A, B, LG.LOW), J.K(1.9, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var kc := [c]
	var by := I.boy(c)
	var AG := {}
	for w in [-1.0, 1.0]:
		var er: bool = w < 0
		var n := Node3D.new()
		var g := yontu("yasli", KURB if er else [Color("4A3A5A"), Color("8C74A0"), Color("D9C6DC")], Color("15180E"), Color("E8DDB4") if er else Color("F0D8CE"), Color("F2C838"), 0.95)
		n.add_child(g)
		var ks := I.mi(I.cached("krb_kese", func():
			var s: SphereMesh = SphereMesh.new()
			s.radius = 0.5
			s.height = 1.0
			s.radial_segments = 18
			s.rings = 10
			return s), Y._mal(DAMLA_SH.replace("al = COLOR.a;", "al = 1.0;"), "krb_kese", [Color("B06A3A"), Color("EFC08A"), Color("FFF3D8")]))
		ks.position = Vector3(0, 0.245, -0.150)
		n.add_child(ks)
		pj.scene_add(n, c.global_position)
		var kn := [n]
		var bn := "LeftUpperArm" if w > 0 else "RightUpperArm"
		var tw := n.create_tween()
		tw.tween_method(func(el: float):
			var y = VFX.canli(kn)
			var x = VFX.canli(kc)
			if y == null or x == null:
				return
			var fd: Vector3 = x.face_dir()
			var sl: Vector3 = fd.cross(UP) * -w
			var ge := smoothstep(0.0, 0.10, el) * (1.0 - smoothstep(5.75, 6.0, el))
			var zp := maxf(0.0, sin(clampf(el / 0.22, 0.0, 1.0) * PI)) * 0.28                        # omuza konma
			var p: Vector3 = I.kemik(x, bn, 0.82) + UP * 0.075 + sl * 0.02
			var so: bool = el > 0.30 and el < 1.60
			# iki kese farklı aralıkla: biri kısa-kısa, öbürü uzun
			var ss := absf(sin(el * (15.5 if er else 9.4) + (0.0 if er else 1.1))) if so else 0.10 + 0.08 * sin(el * 3.0 + w)
			y.global_position = p + UP * zp * 0.6
			y.global_basis = Basis(UP, atan2(-fd.x, -fd.z) + w * 0.12) * Basis(Vector3.RIGHT, (0.16 * ss if so else 0.0)) * Basis.from_scale(Vector3(1.0, 1.0 + zp * 0.5, 1.0) * maxf(ge, 0.01) * 0.62 * by / 1.8)
			ks.scale = Vector3(0.10 + 0.24 * ss, 0.06 + 0.19 * ss, 0.05 + 0.19 * ss)
			AG[w] = y.global_position + UP * 0.16 * by / 1.8 + fd * 0.18, 0.0, 6.0, 6.0)
		tw.tween_callback(n.queue_free)
	Sfx.play("genjutsu", c.global_position, 0.5)
	# sağ ve soldan çıkan parantezler birbirinin içinden geçip badem kurar
	const NS := 9
	var O := {}
	_yaylar(pj, NS * 2, 2.75, func(i: int, el: float) -> Array:
		var s: int = i / 2
		var w := -1.0 if i % 2 == 0 else 1.0
		var z := el - 0.4 - s * 0.125
		var x = VFX.canli(kc)
		if z < 0.0 or z > 1.15 or x == null or not AG.has(w):
			return SU._gizli()
		if not O.has(i):
			O[i] = [AG[w], x.face_dir()]
		var fd: Vector3 = O[i][1]
		var sl := fd.cross(UP) * -1.0
		var u := z / 1.15
		var by2 := 0.30 + 3.4 * u
		var ic := smoothstep(0.02, 0.38, u)                                       # ayrık dururken içeri girer
		var a := lerpf(1.15, 0.55, ic) + 0.05 * sin(u * 26.0 + s)
		var o: Vector3 = (O[i][0] as Vector3).lerp((O[i][0] as Vector3) - sl * w * 0.22 * by / 1.8, ic) + fd * u * 22.0 + UP * 0.25 * u
		var ek := Basis(-sl * w, UP, (-sl * w).cross(UP))                              # yayın kavisli yanı karşı tarafa bakar
		return [Transform3D(ek * Basis(Vector3.BACK, 0.06 * (s % 3 - 1)) * Basis.from_scale(Vector3(by2, by2, 1.0)), o + sl * w * a * by2), 0.5, smoothstep(0.0, 0.06, u) * (1.0 - smoothstep(0.70, 1.0, u))])
	pj.after(1.2, func():
		var x = VFX.canli(kc)
		if x == null:
			return
		for e in pj.enemies_near(x, x.global_position, 26.0):
			pj.st(e, "stun", 6.0)
			_kilit(pj, e)
			Combat.popup_text(e.global_position + UP * 2.4, "Kurbağa şarkısı!", PathJutsu.SAGE))


## Duyanın gözü önünde kilitlenen badem; 6 sn sonra son yankı ters yöne açılır
static func _kilit(pj, e: Node3D) -> void:
	var ke := [e]
	_yaylar(pj, 6, 6.5, func(i: int, el: float) -> Array:
		var x = VFX.canli(ke)
		if x == null or (x.has_method("is_dead") and x.is_dead()):
			return SU._gizli()
		var w := -1.0 if i % 2 == 0 else 1.0
		var r := i / 2
		var ko := smoothstep(0.0, 0.16 + 0.05 * r, el)
		var bz := smoothstep(5.95, 6.45, el)
		var fd: Vector3 = x.face_dir()
		var sl := fd.cross(UP)
		var by := I.boy(x)
		var s := (0.30 + 0.115 * r) * by / 1.8 * (1.0 + 1.6 * bz)
		var a := lerpf(1.6, 0.55, ko) + 1.5 * bz                                     # parantezler sırtlarını dönüp ayrılır
		var B := Basis(sl * w, UP, (sl * w).cross(UP)) * Basis(Vector3.BACK, 0.30 * (r - 1) * ko + (PI * smoothstep(5.95, 6.2, el)))
		return [Transform3D(B * Basis.from_scale(Vector3(s, s, 1.0)), _bas(x) + fd * (0.24 + 0.05 * r) - sl * w * a * s), 0.5, ko * (0.75 + 0.25 * sin(el * 7.0 + r * 2.0)) * (1.0 - bz)])


# ------------------------------------------------------------------ 073 Ai no Muchi
static func ai_no_muchi(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 16.0)
	pj.busy(c, 1.0)
	var d: Vector3 = pj.fwd(c, tt)
	var sd := d.cross(UP).normalized()
	var ta: Vector3 = pj.gp(c.global_position - d * 1.5 + sd * 2.2)
	var ISR := {"RightUpperArm": Vector3(-0.25, 0.05, 0.96), "RightLowerArm": Vector3(0.05, 0.05, 0.99)}
	var IND := {"RightUpperArm": Vector3(-0.30, -0.45, 0.84), "RightLowerArm": Vector3(0.0, -0.80, 0.60)}
	J.poz(pj, c, 1.3, 0.12, [J.K(0.0, 0.18, -16, -6, J.C_R, J.G_L, LG.SHIFT), J.K(0.10, 0.28, 18, 14, ISR, J.C_L, LG.STEPIN), J.K(0.42, 0.18, 12, -8, J.C_R, J.C_L, LG.FIGHT), J.K(0.82, 0.42, 6, 28, IND, J.C_L, LG.LOW), J.K(1.3, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	Sfx.play("th_frog", ta, 0.8)
	_kurbaga(pj, ta, d, 2.3, "sk_yag", 1.75)
	if tt == null:
		return
	var kt := [tt]
	var mo := ta + UP * 1.18 + d * 1.05
	var son := [tt.global_position]
	var Z := {"yer": Vector3.INF, "an": -1.0, "t": 0.0}
	const M := 30
	teller(pj, 1.62, 1, func(_k: int, el: float) -> Array:
		Z["t"] = el
		var x = VFX.canli(kt)
		if x != null and el < 0.95:
			son[0] = x.global_position
		var hb := I.boy(x) if x != null else 1.75
		var kal: float = K.kenar(x) if x != null else 0.4
		var he: Vector3 = (son[0] as Vector3) + UP * hb * 0.55
		var uz := clampf(el / 0.12, 0.0, 1.0)
		uz = uz * uz * (3.0 - 2.0 * uz)
		var sar := smoothstep(0.12, 0.30, el) * (1.0 - smoothstep(0.92, 1.05, el))
		var cek := smoothstep(1.02, 1.55, el)                          # uç gecikerek geri sarılır
		cek = cek * cek
		if el < 0.02 or cek > 0.985:
			return []
		var v := he - mo
		var L := v.length()
		var yn := v / maxf(L, 0.01)
		var yan := yn.cross(UP).normalized()
		var kir := smoothstep(0.84, 0.90, el) * (1.0 - smoothstep(0.98, 1.2, el))               # yere inişte kavis kırılır
		var kem := sin(clampf((el - 0.42) / 0.42, 0.0, 1.0) * PI)
		var P := []
		for i in M:
			var s := i / float(M - 1)
			var g := s * uz * (1.0 - cek)
			var w := minf(g / 0.74, 1.0) if sar > 0.0 else g
			w = lerpf(g, minf(g / 0.74, 1.0), sar)
			var p := mo + v * w
			p += yan * sin(w * 6.6 - el * 34.0) * 0.55 * sin(w * PI) * (1.0 - smoothstep(0.08, 0.26, el)) * L / 7.0      # açılırken S çizer
			p += UP * sin(w * PI) * (L * 0.10 + kem * 1.7) * (1.0 - kir)
			if kir > 0.0:                                                      # iki düz parça ve bir köşe
				p = p.lerp(mo.lerp(mo.lerp(he, 0.6) + UP * 1.5, w / 0.6) if w < 0.6 else (mo.lerp(he, 0.6) + UP * 1.5).lerp(he, (w - 0.6) / 0.4), kir)
			if cek > 0.0:                                                       # dönüşte uç yılan gibi kıvrılır
				p += (UP * sin(s * 9.0 - el * 16.0) + yan * cos(s * 7.0 - el * 13.0)) * 0.30 * s * s
			if g > 0.74 and sar > 0.0:
				var q := (g - 0.74) / 0.26
				var a := q * 8.4
				var r := kal + 0.10
				p = p.lerp((son[0] as Vector3) + UP * hb * lerpf(0.42, 0.72, q) + (-yn * cos(a) + yan * sin(a)).normalized() * r, sar)
			P.append(p)
		return P, func(_k: int, s: float) -> float: return lerpf(0.20, 0.115, s) * (1.0 + 0.85 * smoothstep(0.86, 0.95, s)) * (1.0 - smoothstep(0.96, 1.0, s) * 0.8), tel_m([Color("7E1424"), Color("D63E4C"), Color("FFA6A0")], 1.0), Callable(), 0.36, 10)
	pj.after(0.12, func():
		var x = VFX.canli(kt)
		if pj.live(x):
			x.take_hit(pj.inf(c, "ai_no_muchi", 0.6, {"knock": 2.0, "kind": "heavy", "hitstop": 0.06}))
			pj.st(x, "bind", 0.6)
			Sfx.play("hit_heavy", x.global_position, 0.9)
			_salya(pj, x.global_position + UP * 1.1, d, 9))
	pj.after(0.45, func():
		var x0 = VFX.canli(kt)
		if not pj.live(x0):
			return
		var a0: Vector3 = x0.global_position
		var land: Vector3 = pj.gp(a0 + sd * 3.0)
		var tw: Tween = x0.create_tween()
		tw.tween_method(func(u: float):
			var x = VFX.canli(kt)
			if pj.live(x):
				x.global_position = a0.lerp(land, u) + UP * sin(u * PI) * 4.0, 0.0, 1.0, 0.4)
		tw.tween_callback(func():
			var x = VFX.canli(kt)
			if pj.live(x):
				x.take_hit(pj.inf(c, "ai_no_muchi", 0.9, {"knock": 4.0, "launch": 2.0, "kind": "heavy", "hitstop": 0.08}))
				LazyFx.g("KapiV2")._dilim(pj, land, 7, 1.1, 0.75, 1.4, sd, 2.2)
				I.leke(pj, land, 1.3, [Color("2A1A14"), Color("4A3226"), Color("6E4E3A")], 0.1, 3.0, 0.8)
				_salya(pj, land + UP * 0.3, UP, 8)
				pj.shake(0.6)))


static func _salya(pj, p: Vector3, d: Vector3, n: int) -> void:   # yassı şeritten sıçrayan birkaç iri damla
	var T := range(n).map(func(i): return (d * 0.7 + Vector3(randf_range(-1, 1), randf_range(-0.2, 1), randf_range(-1, 1))).normalized() * randf_range(2.5, 5.0))
	_damlalar(pj, [Color("8A2A34"), Color("F0A0A0"), Color("FFF4F0")], n, 0.5, func(i: int, el: float) -> Array:
		var v: Vector3 = T[i]
		var q := p + v * el + Vector3.DOWN * 7.0 * el * el
		return [Transform3D(_yb(v + Vector3.DOWN * 14.0 * el, Vector3.RIGHT) * Basis.from_scale(Vector3(0.09, 0.14, 0.09) * (1.0 - el * 1.5)), q), 0.5, 1.0])


# ------------------------------------------------------------------ 074 Gamadaira: Kageayatsuri
const SILUET_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
uniform float el = 0.0;
instance uniform float a = 1.0;
varying vec2 q;
""" + I.GUR + """
float kap(vec2 p, vec2 a_, vec2 b, float r) { vec2 k = b - a_; return length(p - a_ - k * clamp(dot(p - a_, k) / dot(k, k), 0.0, 1.0)) - r; }
void vertex() { q = UV * 2.0 - 1.0; q.y = -q.y; }
void fragment() {
	vec2 p = q; p.x += 0.05 * sin(p.y * 7.0 - el * 22.0) * (1.0 - p.y * 0.4);            // kayarken dalgalanır
	float d = length((p - vec2(0.0, 0.72)) * vec2(1.0, 0.8)) - 0.17;
	d = min(d, kap(p, vec2(0.0, 0.42), vec2(0.0, 0.0), 0.20));
	d = min(d, kap(p, vec2(0.16, 0.42), vec2(0.36, -0.02), 0.075)); d = min(d, kap(p, vec2(-0.16, 0.42), vec2(-0.36, -0.02), 0.075));
	d = min(d, kap(p, vec2(0.10, -0.05), vec2(0.17, -0.88), 0.09)); d = min(d, kap(p, vec2(-0.10, -0.05), vec2(-0.17, -0.88), 0.09));
	d += (ivn(vec3(p * 9.0, el * 2.0)) - 0.5) * 0.05;
	if (d > 0.0 || a < 0.02) { discard; }
	ALBEDO = mix(vec3(0.17, 0.12, 0.22), vec3(0.03, 0.025, 0.045), smoothstep(-0.015, -0.05, d));
	ALPHA = 0.93 * a;
}
"""


static func gamadaira_kageayatsuri(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 14.0)
	pj.busy(c, 0.6)
	if tt == null or not tt is Enemy or tt is Boss:
		if c is Player:
			Hud.msg("Gamadaira: sıradan bir düşmanın gölgesine karışabilirsin (boss'lar dirençli).", Color(0.8, 0.7, 1))
		return
	var dur := 6.0                                                # nefes tutma süresi
	if c.get("model"):                                              # beden ince bir yan çizgiye katlanır, sonra yere yatar
		var tw = c.model.create_tween()
		var b: Vector3 = c.model.scale
		tw.tween_property(c.model, "scale", Vector3(b.x * 0.05, b.y * 1.06, b.z), 0.15).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_CUBIC)
		tw.tween_property(c.model, "scale", Vector3(b.x * 0.05, b.y * 0.02, b.z), 0.10)
	Sfx.play("whoosh", c.global_position, 1.6, 0.5)
	var g: Vector3 = pj.gp(tt.global_position)
	var g0: Vector3 = pj.gp(c.global_position)
	var kc := [c]
	var kt := [tt]
	var m := ShaderMaterial.new()
	m.shader = I.cached("krb_siluet", func():
		var s := Shader.new()
		s.code = Game.sh(SILUET_SH)
		return s)
	var x: MeshInstance3D = I.mi(I.cached("krb_duz", func():
		var p := PlaneMesh.new()
		p.size = Vector2(1, 1)
		p.subdivide_depth = 6
		return p), m)
	x.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	I.koy(pj, x, g0)
	var kx := [x]
	var d := (g - g0) * Vector3(1, 0, 1)
	d = d.normalized() if d.length() > 0.05 else c.face_dir()
	x.set_instance_shader_parameter("a", 0.0)
	var tx := x.create_tween()
	tx.tween_method(func(el: float):
		var y = VFX.canli(kx)
		var h = VFX.canli(kt)
		if y == null:
			return
		var he: Vector3 = pj.gp(h.global_position) if h != null else g
		var u := smoothstep(0.10, 0.36, el)
		var gir := smoothstep(0.30, 0.48, el)                          # iki topuk arasında daralıp kaybolur
		m.set_shader_parameter("el", el)
		y.set_instance_shader_parameter("a", smoothstep(0.08, 0.16, el))
		var bo := 1.8 * (1.0 + 0.5 * sin(u * PI)) * (1.0 - 0.96 * gir)
		var p := g0.lerp(he - d * 0.25, u) + d * bo * 0.5 * (1.0 - u)
		y.global_position = pj.gp(p) + UP * 0.07
		y.global_basis = Basis(UP, atan2(-d.x, -d.z)) * Basis.from_scale(Vector3(1.5 * smoothstep(0.08, 0.2, el) * (1.0 - 0.94 * gir), 1.0, maxf(bo, 0.02))), 0.0, 0.50, 0.50)
	tx.tween_callback(x.queue_free)
	# denetim boyunca iki topuk arasında açılıp kapanan ince yarık: içeride nefesini tutan biri var
	pj.after(0.42, func():
		I.serit(pj, dur, 0.26, IS_, func(u: float) -> Array:
			var h = VFX.canli(kt)
			if h == null or not pj.live(h) or u > 0.985:
				return []
			var fd: Vector3 = h.face_dir()
			var o: Vector3 = pj.gp(h.global_position) + UP * 0.06
			var ln := (0.55 + 0.12 * sin(u * dur * 3.2)) * smoothstep(0.0, 0.04, u)
			var P := []
			for i in 9:
				var s := i / 8.0 * 2.0 - 1.0
				P.append(o - fd * (0.35 + s * ln) + fd.cross(UP) * 0.05 * sin(s * 5.0 + u * dur * 2.0))
			return P, {"mod": 1.0, "yer": true}))
	pj.after(0.3, func():
		if not pj.live(tt) or not pj.live(c):
			return
		if c.get("model"):
			c.model.visible = false
		c.global_position = g
		if c is Player and c.get("combat"):
			c.combat.invuln = dur
		if c is Player:
			c.input_locked = dur
			c.set_meta("shintenshin_t", tt)
			tt.set_meta("possessed_by", c)
		Jutsu.possess(tt, c, dur)
		tt.state = "chase"
		Combat.popup_text(tt.global_position + UP * 2.6, "Gölgesine karıştı!", Color(0.75, 0.75, 0.85)))
	pj.every(dur + 0.3, 0.2, func(_i, _k):
		var y: Node3D = VFX.canli(kc)
		var h = VFX.canli(kt)
		if pj.live(y) and pj.live(h):
			y.global_position = pj.gp(h.global_position), func():
		var y: Node3D = VFX.canli(kc)
		var h = VFX.canli(kt)
		if pj.live(h):
			Jutsu.shintenshin_release(y, h)
		if y != null and y.get("model"):                                # çizgi yerden yukarı açılır, sonra hacme döner
			var by: float = float(y.model.age_scale) if "age_scale" in y.model else 1.0
			y.model.visible = true
			y.model.scale = Vector3(by * 0.05, by * 0.02, by)
			var tw = y.model.create_tween()
			tw.tween_property(y.model, "scale", Vector3(by * 0.05, by * 1.08, by), 0.18).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
			tw.tween_property(y.model, "scale", Vector3(by * 1.10, by * 0.97, by), 0.12)
			tw.tween_property(y.model, "scale", Vector3.ONE * by, 0.08)
			if pj.live(y):
				Combat.popup_text(y.global_position + UP * 2.3, "Nefes bitti!", Color(0.85, 0.85, 0.95)))
