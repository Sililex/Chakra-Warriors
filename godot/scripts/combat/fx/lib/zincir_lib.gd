class_name ZincirLib
## Chakra zinciri (delikli baklalar, her ikincisi dik), mühür harfleri ve fırça mühürleri. Modeller plan/blender/uzumaki.
## Zincirde gerilme kökten uca yürür; mühür çizgisi koyu, kenarı sıcak altın.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const Y = preload("res://scripts/combat/fx/yang_v2.gd")
const UP := Vector3.UP
const PAL := [Color("823326"), Color("E79735"), Color("FFEAC0")]
const MUREKKEP := [Color("1A1114"), Color("823326"), Color("FFC46A")]

const ZIN_SH := """
shader_type spatial;
render_mode diffuse_lambert_wrap, specular_disabled;
uniform vec3 c0 : source_color;
uniform vec3 c1 : source_color;
uniform vec3 c2 : source_color;
varying float is;
varying float cz;
varying vec3 vp;
void vertex() { is = INSTANCE_CUSTOM.x; cz = INSTANCE_CUSTOM.y; vp = VERTEX; }
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float ust = dot(normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz), normalize(vec3(0.3, 0.85, 0.35))) * 0.5 + 0.5;
	float t = COLOR.r * 0.62 + ust * 0.45;
	vec3 c = mix(c0 * 0.75, c1, smoothstep(0.22, 0.60, t));
	c = mix(c, c2, smoothstep(0.80, 1.02, t));
	ALBEDO = c * 0.80;
	EMISSION = c * (0.16 + 0.10 * is) + c2 * is * is * 0.75;
	ROUGHNESS = 1.0;
	{ hd_k *= ((cz > 0.001) ? hd_ken((fract(sin(dot(floor(vp * 14.0), vec3(12.9, 78.2, 37.7))) * 43758.5)) - (cz)) : 1.0); }
	if (hd_k < 0.5) { discard; }
}
"""

const HARF_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
uniform sampler2D atlas : filter_linear_mipmap, repeat_disable;
uniform vec3 c0 : source_color;
uniform vec3 c1 : source_color;
uniform vec3 c2 : source_color;
varying vec4 cs;
void vertex() { cs = INSTANCE_CUSTOM; }
void fragment() {
	float id = floor(cs.x * 16.0 + 0.5);
	vec2 u = (UV + vec2(mod(id, 4.0), floor(id / 4.0))) * 0.25;
	vec2 h = texture(atlas, u).rg;
	float a = smoothstep(0.30, 0.62, h.r);
	float hale = smoothstep(0.02, 0.45, h.r) * cs.z;
	a *= smoothstep(1.0 - cs.y * 1.35, 1.25 - cs.y * 1.35, 1.0 - h.g * 0.8);
	vec3 c = mix(mix(c1, c0, cs.y), mix(c1, c2, smoothstep(0.4, 1.0, cs.z)), smoothstep(0.0, 0.5, cs.z));
	ALBEDO = c;
	ALPHA = max(a, hale * 0.35) * cs.w;
}
"""

const MUHUR_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
uniform vec3 c0 : source_color;
uniform vec3 c1 : source_color;
uniform vec3 c2 : source_color;
instance uniform float tur = 0.0;
instance uniform float ac = 0.0;
instance uniform float isi = 0.0;
instance uniform float fade = 1.0;
instance uniform float don = 0.0;
float h1(float x) { uint krm_h = floatBitsToUint(x) * 1597334677u; krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float n1(float x) { float i = floor(x); float f = fract(x); f = f * f * (3.0 - 2.0 * f); return mix(h1(i), h1(i + 1.0), f); }
float n2(vec2 p) { vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f); float w = i.y * 57.0;
	return mix(mix(h1(i.x + w), h1(i.x + 1.0 + w), f.x), mix(h1(i.x + w + 57.0), h1(i.x + 58.0 + w), f.x), f.y); }
float ke_ad(float ke_a, float ke_b) {
	float ke_d = ke_b - ke_a;
	return clamp(ke_d / max(fwidth(ke_d), 0.00001) + 0.5, 0.0, 1.0);
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float r = UV.y;
	float a = fract(UV.x + don) * 6.28318;
	vec2 q = vec2(cos(a), sin(a)) * r;
	float w = fwidth(r) + 0.002;
	float iz = 0.0;
	float uc = 0.0;
	float orta = 0.0;
	if (tur < 0.5) {            // tek kalın fırça: dıştan içe sarmal
		float N = 2.7;
		float k = fract(a / 6.28318 + N * r + 0.5) - 0.5;
		float s = 1.0 - r;                         // yol boyunca ilerleme
		float kal = 0.105 * hd_sm(0.02, 0.12, s) * mix(1.0, 0.55, s) * (0.86 + 0.28 * n1(a * 1.6 + floor(N * r) * 7.0));
		float d = abs(k) / N;
		float kuru = n2(vec2(d * 160.0, (a + r * 30.0) * 1.4));
		iz = smoothstep(kal + w, kal - w, d) * ke_ad(s, ac) * mix(1.0, smoothstep(0.18, 0.42, kuru), smoothstep(0.35, 0.9, s) * 0.8 + 0.2);
		uc = hd_sm(0.10, 0.0, ac - s);
		orta = smoothstep(kal, kal * 0.15, d);
	} else {                    // çifte daire + sekiz üçlü darbe + göbek sarmalı; dıştan içe
		float s = 1.0 - r;
		float yv = fract(UV.x + 0.13);
		float kd = 0.026 * (0.75 + 0.5 * n1(yv * 14.0)) * hd_sm(0.0, 0.05, yv) * hd_sm(1.0, 0.93, yv);
		iz = smoothstep(kd + w, kd - w, abs(r - 0.93)) * ke_ad(yv, ac * 4.0);
		float yv2 = 1.0 - yv;
		iz = max(iz, smoothstep(kd * 0.7 + w, kd * 0.7 - w, abs(r - 0.82)) * ke_ad(yv2, ac * 4.0 - 0.5));
		float dl = a / 6.28318 * 8.0;
		float id = floor(dl);
		float x = (fract(dl) - 0.5) * 6.28318 / 8.0 * r;
		for (int j = 0; j < 3; j++) {
			float fj = float(j);
			float R = 0.70 - 0.115 * fj;
			float yb = 0.175 - 0.030 * fj;
			float bit = mod(floor(id / pow(2.0, fj)), 2.0);
			float kal = 0.036 * (1.0 - 0.75 * pow(abs(x) / yb, 2.0));
			float c = smoothstep(kal + w, kal - w, abs(r - R)) * ke_ad(abs(x), yb);
			c *= bit > 0.5 ? smoothstep(0.016, 0.016 + w, abs(x)) : 1.0;
			c *= ke_ad(x / yb * 0.5 + 0.5, (ac - 0.30 - fj * 0.13 - id * 0.012) * 8.0);
			iz = max(iz, c);
		}
		float k = fract(a / 6.28318 + 5.2 * r + 0.5) - 0.5;
		float g = smoothstep(0.034 + w, 0.034 - w, abs(k) / 5.2) * ke_ad(r, 0.36) * ke_ad(0.36 - r, (ac - 0.72) * 1.6);
		iz = max(iz, g);
		uc = hd_sm(0.9, 1.0, ac);
		orta = 0.55;
	}
	float gg = n2(q * 9.0 + 3.0);
	vec3 col = mix(c0, c1, gg * 0.35 + 0.2 * uc);
	vec3 kor = mix(c1, c2, smoothstep(0.25, 0.95, orta * isi + 0.25 * gg * isi));   // ortası beyaza yakın, kenarı koyu sıcak
	kor = mix(kor, c2 * 1.35, smoothstep(0.75, 1.0, orta * isi));
	col = mix(col, kor, smoothstep(0.0, 0.7, isi) * mix(0.35, 1.0, smoothstep(0.0, 0.45, orta)));
	ALBEDO = col;
	ALPHA = iz * fade * 0.96;
}
"""


static func _model(ad: String) -> Mesh:
	return I.cached("zin_" + ad, func():
		var n: Node = (load("res://assets/fx_bl/uzumaki/zincir.glb") as PackedScene).instantiate()
		var g: MeshInstance3D = n.find_child(ad, true, false)
		var q: Mesh = g.mesh
		n.free()
		return q)


static func boya(ad: String, kod: String, pal: Array) -> ShaderMaterial:
	return I.cached("zinm_%s_%s" % [ad, pal[1].to_html()], func():
		var m = Y._mal(kod, "zin_" + ad, pal)
		if ad == "harf":
			m.set_shader_parameter("atlas", load("res://assets/fx_bl/uzumaki/harf.png"))
		return m)


## Zincir. yol(el) -> dünya noktaları (kökten uca). kw: olc bakla boyu, uz(el) 0..1 uzama, ger(el) 0..1 gerginlik, isi(el, s) parlama,
## kay(el) baklaların yol boyunca kayması (m), coz(el) dağılma, uc mızrak uç, maks bakla sınırı, pal
static func zincir(pj, sure: float, yol: Callable, kw := {}) -> void:
	var olc: float = kw.get("olc", 0.26)
	var maks: int = kw.get("maks", 110)
	var uz: Callable = kw.get("uz", func(e): return clampf(e / 0.2, 0.0, 1.0))
	var ger: Callable = kw.get("ger", func(_e): return 1.0)
	var isi: Callable = kw.get("isi", func(_e, _s): return 0.0)
	var kay: Callable = kw.get("kay", func(_e): return 0.0)
	var coz: Callable = kw.get("coz", func(e): return smoothstep(sure - 0.4, sure, e))
	var kap: bool = kw.get("kapali", false)
	var bag: Array = kw.get("bag", [])   # bağlı olduğu kişi yok olursa zincir hemen dağılır
	var kopus := [-1.0]
	var pal: Array = kw.get("pal", PAL)
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.mesh = kw["mesh"] if kw.has("mesh") else _model("bakla")
	mm.instance_count = maks + 1
	var x := MultiMeshInstance3D.new()
	x.multimesh = mm
	x.material_override = kw["mal"] if kw.has("mal") else boya("zin", ZIN_SH, pal)
	x.extra_cull_margin = 40.0
	x.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	pj.get_tree().current_scene.add_child(x)
	x.global_transform = Transform3D.IDENTITY
	var ucm: MultiMeshInstance3D = null
	if kw.get("uc", true):
		var um := MultiMesh.new()
		um.transform_format = MultiMesh.TRANSFORM_3D
		um.use_custom_data = true
		um.mesh = kw["ucmesh"] if kw.has("ucmesh") else _model("uc")
		um.instance_count = 1
		ucm = MultiMeshInstance3D.new()
		ucm.multimesh = um
		ucm.material_override = x.material_override
		ucm.extra_cull_margin = 40.0
		ucm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		x.add_child(ucm)
	var yok := Transform3D(Basis.IDENTITY.scaled(Vector3.ONE * 0.0001), Vector3(0, -500, 0))
	var g := func(u: float):
		var el := u * sure
		var P: Array = yol.call(el)
		var m := P.size()
		if m < 2:
			for i in maks + 1:
				mm.set_instance_transform(i, yok)
			if ucm != null:
				ucm.multimesh.set_instance_transform(0, yok)
			return
		var S := PackedFloat32Array()   # yay uzunluğu ve kaymayan çatı
		S.resize(m)
		var X := []
		var t0: Vector3 = (P[1] - P[0]).normalized()
		var xe: Vector3 = t0.cross(UP) if absf(t0.y) < 0.95 else t0.cross(Vector3.RIGHT)
		xe = xe.normalized()
		var top := 0.0
		for i in m:
			if i > 0:
				top += (P[i] as Vector3).distance_to(P[i - 1])
			S[i] = top
			var t: Vector3 = (P[mini(i + 1, m - 1)] - P[maxi(i - 1, 0)])
			t = t.normalized() if t.length() > 0.0001 else t0
			xe = xe - t * xe.dot(t)
			xe = xe.normalized() if xe.length() > 0.001 else t.cross(UP).normalized()
			X.append(xe)
		var gr: float = ger.call(el)
		var adim := olc * (float(kw["adim"]) * lerpf(0.92, 1.0, gr) if kw.has("adim") else lerpf(0.53, 0.60, gr))
		var gos: float = top * float(uz.call(el))
		var cz: float = coz.call(el)
		if not bag.is_empty():
			if kopus[0] < 0.0 and VFX.canli(bag) == null:
				kopus[0] = el
			if kopus[0] >= 0.0:
				cz = maxf(cz, smoothstep(0.0, 0.35, el - kopus[0]))
		var n := mini(maks, int(gos / adim) + 1)
		var of: float = fposmod(float(kay.call(el)), adim * 2.0) if kap else 0.0
		var j := 0
		var son := Transform3D.IDENTITY
		for i in maks + 1:
			if i >= n:
				mm.set_instance_transform(i, yok)
				continue
			var s := minf(i * adim + of, top)
			if kap and i * adim + of > gos:
				s = i * adim + of - top
				if s < 0.0:
					s = gos
				j = 0
			while j < m - 2 and S[j + 1] < s:
				j += 1
			var k := clampf((s - S[j]) / maxf(0.0001, S[j + 1] - S[j]), 0.0, 1.0)
			var p: Vector3 = (P[j] as Vector3).lerp(P[j + 1], k)
			var y: Vector3 = ((P[j + 1] as Vector3) - P[j]).normalized()
			var xx: Vector3 = (X[j] as Vector3).lerp(X[j + 1], k)
			xx = (xx - y * xx.dot(y)).normalized()
			var don := (float(kw.get("tekdon", PI * 0.5)) if i % 2 == 1 else 0.0) + PI * 0.25 + (1.0 - gr) * 0.55 * sin(i * 1.9 + el * 9.0)
			xx = xx.rotated(y, don)
			var b := Basis(xx, y, xx.cross(y)).scaled(Vector3.ONE * olc)
			mm.set_instance_transform(i, Transform3D(b, p))
			var so := s / maxf(0.001, top)
			mm.set_instance_custom_data(i, Color(clampf(float(isi.call(el, so)), 0.0, 1.5), clampf(cz * 1.6 - (1.0 - so) * 0.6, 0.0, 1.1), 0, 0))
			son = Transform3D(Basis(xx, y, xx.cross(y)), p + y * olc * 0.40)
		if ucm != null:
			ucm.multimesh.set_instance_transform(0, Transform3D(son.basis.scaled(Vector3.ONE * olc * 1.25), son.origin) if n > 0 and gos > adim else yok)
			ucm.multimesh.set_instance_custom_data(0, Color(clampf(float(isi.call(el, 1.0)), 0.0, 1.5), clampf(cz * 1.6, 0.0, 1.1), 0, 0))
	g.call(0.0)
	var tw := x.create_tween()
	tw.tween_method(g, 0.0, 1.0, sure)
	tw.tween_callback(x.queue_free)


static func bez3(a: Vector3, b: Vector3, c: Vector3, d: Vector3, n: int) -> Array:
	var o := []
	for i in n:
		o.append(a.bezier_interpolate(b, c, d, i / float(n - 1)))
	return o


## Mühür harfleri: fn(i, el) -> [Transform3D (kart XY, yüzü +Z), harf 0..15, koyuluk 0..1, sıcaklık, alfa]
static func harfler(pj, n: int, sure: float, fn: Callable, pal := MUREKKEP) -> MultiMeshInstance3D:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.mesh = I.cached("zin_kart", func():
		var q := QuadMesh.new()
		q.size = Vector2.ONE
		return q)
	mm.instance_count = n
	var x := MultiMeshInstance3D.new()
	x.multimesh = mm
	x.material_override = boya("harf", HARF_SH, pal)
	x.extra_cull_margin = 40.0
	x.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	pj.get_tree().current_scene.add_child(x)
	x.global_transform = Transform3D.IDENTITY
	var g := func(u: float):
		for i in n:
			var r: Array = fn.call(i, u * sure)
			mm.set_instance_transform(i, r[0])
			mm.set_instance_custom_data(i, Color((int(r[1]) % 16) / 16.0, r[2], r[3], r[4]))
	g.call(0.0)
	var tw := x.create_tween()
	tw.tween_method(g, 0.0, 1.0, sure)
	tw.tween_callback(x.queue_free)
	return x


## Yere yatık harf dönüşümü; ust: harfin tepesi hangi yöne baksın
static func yatik(p: Vector3, ust: Vector3, s: float) -> Transform3D:
	var y := Vector3(ust.x, 0, ust.z).normalized()
	return Transform3D(Basis(y.cross(UP), y, UP).scaled(Vector3.ONE * s), p)


## Yer mührü; tur 0 sarmal, 1 sekiz üçlü
static func yer(pj, p: Vector3, r: float, tur: float, pal := MUREKKEP) -> MeshInstance3D:
	var n = I.mi(LazyFx.g("HyugaV2").yer_mesh(pj, p, r, 0.0, 0.065), boya("muhur", MUHUR_SH, pal))
	I.koy(pj, n, p)
	n.set_instance_shader_parameter("tur", tur)
	return n


## Gövde eğrisine oturan mühür yaması (yarıçap 1, yüzü +Z, yanları geriye kıvrık)
static func yama(tur: float, egri := 0.42, pal := MUREKKEP) -> MeshInstance3D:
	var n = I.mi(I.cached("zin_yama_%.2f" % egri, func():
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for j in 9:
			for i in 49:
				var a := i * TAU / 48.0
				var r := j / 8.0
				var x := cos(a) * r
				var y := sin(a) * r
				st.set_uv(Vector2(i / 48.0, r))
				st.set_normal(Vector3.BACK)
				st.add_vertex(Vector3(sin(x * egri * 1.6) / (egri * 1.6), y, (cos(x * egri * 1.6) - 1.0) / (egri * 1.6) - y * y * egri * 0.22))
		for j in 8:
			for i in 48:
				var q := j * 49 + i
				for z in [q, q + 49, q + 1, q + 1, q + 49, q + 50]:
					st.add_index(z)
		return st.commit()), boya("muhur", MUHUR_SH, pal))
	n.set_instance_shader_parameter("tur", tur)
	return n


## Kemikle birlikte dönen yer: ilk andaki yöne göre (f = dış yön) dönüşüm verir
static func deri(pj, c: Node3D, bone: String, dur: float, f: Vector3, ofs: Vector3) -> Callable:
	var k: Callable = preload("res://scripts/combat/fx/jugo_v2.gd").kon(pj, c, bone, dur)
	var t0: Transform3D = k.call()
	var z := f.normalized()
	var xx := UP.cross(z).normalized() if absf(z.y) < 0.95 else Vector3.RIGHT
	var b0 := Basis(xx, z.cross(xx), z)
	var ters := t0.basis.orthonormalized().inverse()
	return func() -> Transform3D:
		var t: Transform3D = k.call()
		var b := t.basis.orthonormalized() * ters * b0
		return Transform3D(b, t.origin + b * ofs)


static func rulo() -> MeshInstance3D:
	const RSH := """
shader_type spatial;
render_mode diffuse_lambert_wrap, specular_disabled;
float ke_ad(float ke_a, float ke_b) {
	float ke_d = ke_b - ke_a;
	return clamp(ke_d / max(fwidth(ke_d), 0.00001) + 0.5, 0.0, 1.0);
}

void fragment() {
	vec3 k = mix(vec3(0.42, 0.30, 0.17), vec3(0.80, 0.68, 0.46), COLOR.r);
	vec3 w = mix(vec3(0.05, 0.018, 0.014), vec3(0.32, 0.10, 0.05), COLOR.r);
	ALBEDO = mix(k * vec3(1.05, 0.98, 0.86), w, ke_ad(0.5, COLOR.a)) * 0.95;
	EMISSION = ALBEDO * vec3(0.24, 0.18, 0.10);
	ROUGHNESS = 1.0;
}
"""
	var n = I.mi(_model("rulo"), I.cached("zinm_rulo", func(): return Y._mal(RSH, "zin_rulo", PAL)))
	return n
