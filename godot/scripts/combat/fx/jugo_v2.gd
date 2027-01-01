class_name JugoV2
## Jūgo (klan 126-135). Oynanış sayıları eskisiyle aynı. Kalın organik plakalar, arada koyu yarık; plaka açılınca sıcak yarık bir an görünür,
## itki içi boş çıkışlardan plakanın ters yönüne boşalır. Dönüşüm tek (sağ) taraftan başlar.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const Y = preload("res://scripts/combat/fx/yang_v2.gd")
const S = preload("res://scripts/combat/samehada_anim.gd")
const LG = preload("res://scripts/combat/style_legs.gd")
const UP := Vector3.UP
const JUG := [Color("382D32"), Color("98583E"), Color("E69A53")]
const ISI := [Color("98583E"), Color("E69A53"), Color("FFDCA8")]
const HAVA := [Color("9C8478"), Color("E3CDBB"), Color("FFF4E6")]
const KARA := [Color("1C1418"), Color("382D32"), Color("6A4A46")]

const VOR := """
vec3 ihs(vec3 p) { uvec3 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u) ^ ((krm_q.z ^ (krm_q.z >> 13u)) * 2798796415u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; uint krm_i = (krm_h ^ 2654435769u) * 2246822519u; krm_i ^= krm_i >> 15u; uint krm_j = (krm_i ^ 1640531527u) * 3266489917u; krm_j ^= krm_j >> 14u; return vec3(float(krm_h >> 8u) / 16777216.0, float(krm_i >> 8u) / 16777216.0, float(krm_j >> 8u) / 16777216.0); }
float yarik_(vec3 x) {
	vec3 p = floor(x);
	vec3 f = fract(x);
	float a = 9.0;
	float b = 9.0;
	for (int m = -1; m <= 1; m++) for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) {
		vec3 g = vec3(float(i), float(j), float(m));
		vec3 r = g + ihs(p + g) - f;
		float d = dot(r, r);
		if (d < a) { b = a; a = d; } else if (d < b) { b = d; }
	}
	return sqrt(b) - sqrt(a);
}
"""

## et: organik plaka yüzeyi. ic: bu UV.x'ten sonrası namlu içi (karanlık)
const ET_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque;
""" + I.RENK + """
uniform float sk = 9.0;
uniform float ic = 2.0;
uniform float koyu = 0.45;
instance uniform float isi = 0.0;
instance uniform float bas = 1.0;
instance uniform float fade = 1.0;
varying vec3 lp;
varying vec3 wn;
""" + I.GUR + VOR + """
void vertex() { lp = VERTEX; wn = (MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz; }
void fragment() {
	float n = ivn(lp * sk * 1.7) * 0.6 + ivn(lp * sk * 5.0) * 0.4;
	if (UV.x > bas + (n - 0.5) * 0.12 || n > fade * 1.2) { discard; }
	float v = yarik_(lp * sk * vec3(1.0, 0.55, 1.0) + n * 0.55);
	vec3 w = normalize(wn) * (FRONT_FACING ? 1.0 : -1.0);
	float is = clamp(w.y * 0.45 + 0.55 + 0.22 * dot(w, normalize(vec3(0.5, 0.0, 0.6))), 0.0, 1.0);
	float lif = ivn(vec3(lp.x * sk * 9.0, lp.y * sk * 1.3, lp.z * sk * 9.0));
	float pk = smoothstep(koyu - 0.10, koyu + 0.12, ivn(lp * sk * 0.6 + 3.0));
	vec3 kp = mix(c0 * 0.85, mix(c0, c1, 0.55), smoothstep(0.35, 0.85, is));
	vec3 tn = mix(mix(c0, c1, 0.55), mix(c1, c2, 0.14), smoothstep(0.30, 0.85, is));
	vec3 col = mix(kp, tn, pk * 0.85);
	col *= 0.86 + 0.24 * lif;
	col = mix(col, mix(c1, c2, 0.6), smoothstep(0.80, 0.98, is) * smoothstep(0.12, 0.4, v) * 0.55);
	col *= mix(0.70, 1.0, smoothstep(0.03, 0.30, v));
	float ya = 1.0 - smoothstep(0.03, 0.08 + 0.05 * isi, v);
	float sm = smoothstep(0.50, 0.68, ivn(lp * sk * 0.7 + 9.0));
	col = mix(col, mix(c0 * 0.35, c2 * 1.7, isi * sm), ya);
	if (UV.x > ic) {
		float dr = clamp((UV.x - ic) / (1.0 - ic), 0.0, 1.0);
		col = mix(c0 * 0.30, c2 * 1.8, isi * smoothstep(0.25, 1.0, dr));
	}
	ALBEDO = col;
}
"""

const JET_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
""" + I.RENK + """
instance uniform float guc = 1.0;
instance uniform float tohum = 0.0;
instance uniform float bas = 1.0;
instance uniform float uz = 1.0;
""" + I.GUR + """
void fragment() {
	float v = UV.y;
	float a = UV.x * TAU;
	vec3 q = vec3(cos(a) * 2.2, sin(a) * 2.2, v * 3.0 * uz - TIME * 5.0 + tohum);
	float n = ivn(q) * 0.65 + ivn(q * vec3(2.3, 2.3, 1.2)) * 0.35;
	float fr = pow(abs(dot(normalize(NORMAL), normalize(VIEW))), 1.3);
	float al = fr * (1.0 - smoothstep(0.35 + 0.55 * n, 1.02, v)) * smoothstep(0.18, 0.52, n + (1.0 - v) * 0.35) * smoothstep(0.0, 0.05, v);
	al *= 1.0 - smoothstep(bas - 0.06, bas, v);
	float t = (1.0 - v) * 0.8 + n * 0.4;
	vec3 col = mix(c0, c1, smoothstep(0.25, 0.55, t));
	col = mix(col, c2 * 1.25, smoothstep(0.70, 1.0, t));
	ALBEDO = col;
	ALPHA = clamp(al * guc, 0.0, 1.0);
}
"""

const HAVA_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
""" + I.RENK + """
instance uniform float guc = 0.0;
instance uniform float sik = 0.0;
""" + I.GUR + """
void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float r = length(p);
	float a = atan(p.y, p.x);
	float n = ivn(vec3(p * 2.2, 4.0));
	float ken = 0.80 + 0.14 * ivn(vec3(cos(a) * 1.6, sin(a) * 1.6, 1.0));
	float cz = smoothstep(0.55, 0.80, ivn(vec3(cos(a) * 7.0, sin(a) * 7.0, r * 1.2 - sik * 3.0)));
	float ku = smoothstep(ken - 0.16 - 0.10 * n, ken - 0.03, r) * (1.0 - smoothstep(ken - 0.03, ken, r));
	float al = (0.10 + 0.16 * n) * (1.0 - smoothstep(ken - 0.05, ken, r)) + ku * 0.75 + cz * 0.40 * smoothstep(0.15, 0.6, r) * (1.0 - smoothstep(ken - 0.1, ken, r));
	ALBEDO = mix(c1, c2, clamp(ku + cz, 0.0, 1.0));
	ALPHA = clamp(al * guc, 0.0, 0.9);
}
"""

## yerde kara dalga + çatlak ağı (mod 0 dalga, 1 çatlak)
const YER_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
""" + I.RENK + """
uniform float mod_ = 0.0;
uniform float yuk = 0.7;
instance uniform float k = 0.0;
instance uniform float fade = 1.0;
instance uniform float isi = 0.0;
instance uniform float R = 6.0;
varying vec3 lp;
varying float on_;
""" + I.GUR + VOR + """
float cep(float a) { return 0.80 + 0.20 * ivn(vec3(cos(a) * 2.3, sin(a) * 2.3, 2.0)); }
void vertex() {
	lp = VERTEX;
	float f = k * cep(UV.x * TAU);
	on_ = f;
	if (mod_ < 0.5) { VERTEX.y += yuk * smoothstep(f - 0.24, f - 0.06, UV.y) * (1.0 - smoothstep(f - 0.06, f, UV.y)) * (1.0 - k * 0.5); }
}
void fragment() {
	float r = UV.y;
	float n = ivn(lp * 1.6) * 0.6 + ivn(lp * 5.0) * 0.4;
	if (mod_ < 0.5) {
		float a = UV.x * TAU;
		float f = k * cep(a);
		float kuy = 0.16 + 0.30 * ivn(vec3(cos(a) * 9.0, sin(a) * 9.0, 7.0));
		float b = smoothstep(f - kuy, f - 0.05, r) * (1.0 - smoothstep(f - 0.02, f, r));
		b *= smoothstep(0.16, 0.42, n + smoothstep(f - 0.2, f - 0.04, r) * 0.5);
		vec3 col = mix(c0, c1, smoothstep(0.35, 0.75, n));
		col = mix(col, vec3(0.90, 0.60, 0.33), smoothstep(f - 0.045, f - 0.02, r) * 0.9 * (1.0 - k));
		ALBEDO = col;
		ALPHA = b * fade * 0.95;
	} else {
		float v = yarik_(vec3(lp.x, 0.0, lp.z) * 0.95 + vec3(3.0, 0.5, 1.0) + n * 0.18);
		float kal = 0.11 * (1.0 - smoothstep(0.25, 1.0, r / max(k, 0.01))) * step(r, k);
		float c = 1.0 - smoothstep(kal * 0.55, kal + 0.012, v);
		if (kal <= 0.001) { c = 0.0; }
		ALBEDO = mix(c0 * 0.6, vec3(1.35, 0.80, 0.36), isi * (1.0 - smoothstep(0.0, kal * 0.5 + 0.001, v)) * (1.0 - smoothstep(0.2, 0.9, r)));
		ALPHA = c * fade;
	}
}
"""

## yanağa / kola tırmanan koyu desen: kemik uzayında, kemik bağlı (poz değişse de kaymaz)
const DESEN_SH := """
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_never, shadows_disabled;
""" + I.RENK + """
uniform mat4 kafa;
uniform mat4 gogus;
uniform mat4 kol;
uniform mat4 onkol;
uniform float bas = 0.0;
uniform float kap = 1.0;
uniform float evre = 1.0;
varying vec3 wp;
""" + I.GUR + VOR + """
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
float dal(vec3 p, float s) {
	float n = ivn(p * s * 0.9);
	return yarik_(p * s * vec3(1.0, 0.55, 1.0) + n * 0.9);
}
void fragment() {
	float al = 0.0;
	vec3 k = (kafa * vec4(wp, 1.0)).xyz;
	if (abs(k.x) < 0.16 && k.y > -0.08 && k.y < 0.26 && abs(k.z) < 0.17) {
		float yan = -k.x * 9.0;
		float sinir = (k.y + 0.06) * 7.0 - yan * 1.6 + 0.45 - (evre - 1.0) * 1.2;
		float a = 1.0 - smoothstep(0.10, 0.19, dal(k + 1.7, 21.0));
		al = max(al, a * (1.0 - smoothstep(bas * 1.5 - 0.35, bas * 1.5 - 0.12, sinir + 0.45)));
	}
	vec3 u = (kol * vec4(wp, 1.0)).xyz;
	if (length(u.xz) < 0.11 && u.y > -0.05 && u.y < 0.30) {
		al = max(al, (1.0 - smoothstep(0.10, 0.17, dal(u + 4.0, 17.0))) * step(1.0 - u.y / 0.30, bas * 1.6));
	}
	vec3 o = (onkol * vec4(wp, 1.0)).xyz;
	if (length(o.xz) < 0.10 && o.y > -0.02 && o.y < 0.32) {
		al = max(al, (1.0 - smoothstep(0.10, 0.17, dal(o + 8.0, 17.0))) * step(0.5 - o.y / 0.32, bas * 1.6 - 0.5));
	}
	vec3 g = (gogus * vec4(wp, 1.0)).xyz;
	if (abs(g.x) < 0.24 && g.y > -0.10 && g.y < 0.24 && abs(g.z) < 0.22) {
		al = max(al, (1.0 - smoothstep(0.10, 0.17, dal(g + 6.0, 14.0))) * (1.0 - smoothstep(bas * 0.30 * evre - 0.12, bas * 0.30 * evre - 0.06, g.x + 0.06)));
	}
	ALBEDO = mix(c0 * 0.55, c0, 0.4);
	ALPHA = al * kap * 0.92;
}
"""


static func et(ic := 2.0, sk := 9.0, koyu := 0.45) -> ShaderMaterial:
	return I.cached("jug_et_%s_%s_%s" % [ic, sk, koyu], func():
		var m = Y._mal(ET_SH, "jug_et", JUG)
		m.set_shader_parameter("ic", ic)
		m.set_shader_parameter("sk", sk)
		m.set_shader_parameter("koyu", koyu)
		return m)


static func _duz(v: Vector3) -> Vector3:
	var f := Vector3(v.x, 0.0, v.z)
	return f.normalized() if f.length() > 0.01 else Vector3.FORWARD


static func kasil(p: Vector3, s := 1.0) -> void:   # derin kasılma
	Sfx.play("th_flesh", p, 0.6 * s)
	Sfx.play("th_growth", p, 0.55 * s, 0.5)


static func bosal(p: Vector3, s := 1.0) -> void:   # basınç boşalması
	Sfx.play("th_steam", p, 0.7 * s)
	Sfx.play("whoosh", p, 0.6 * s, 0.7)


# ------------------------------------------------------------------ geometri
## Kalın kavisli plaka: UV.x boyunca (kök→uç). en, boy, kalınlık; -Z iç, +Z dış; +Y uca
static func plaka(en := 0.5, kal := 0.12, bomb := 0.28, sivri := 1.0) -> ArrayMesh:
	return I.cached("jug_plaka_%s_%s_%s_%s" % [en, kal, bomb, sivri], func():
		var st = SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var U = 10
		var V = 12
		for yz in 2:
			for j in V + 1:
				for i in U + 1:
					var u = float(i) / U * 2.0 - 1.0
					var v = float(j) / V
					var w = en * pow(sin(PI * clampf(0.16 + v * (0.84 if sivri > 0.5 else 0.62), 0.0, 1.0)), 0.75) + 0.004
					var kn = 1.0 - pow(absf(u), 3.0)
					var z = bomb * (1.0 - u * u) * sin(PI * clampf(0.2 + v * 0.75, 0.0, 1.0)) + bomb * 0.6 * v * v
					if yz == 1:
						z -= kal * kn * (0.35 + 0.65 * sin(PI * clampf(v * 0.9 + 0.1, 0.0, 1.0)))
					st.set_uv(Vector2(v, 0.0))
					st.add_vertex(Vector3(u * w, v, z))
		var W = U + 1
		for yz in 2:
			var b = yz * W * (V + 1)
			for j in V:
				for i in U:
					var a = b + j * W + i
					var q = [a, a + W, a + 1, a + 1, a + W, a + W + 1]
					if yz == 1:
						q.reverse()
					for x in q:
						st.add_index(x)
		st.generate_normals()
		return st.commit())


## İçi boş meme: dıştan ağza, kalın dudaktan içeri döner. +Y yönünde ~1 boy
static func meme(r := 0.22, dud := 0.30) -> ArrayMesh:
	return I.cached("jug_meme_%s_%s" % [r, dud], func():
		var pr = [[0.0, r * 0.75], [0.18, r * 1.02], [0.42, r * 0.92], [0.70, r * 1.18], [0.92, dud], [1.0, dud * 0.94], [0.99, dud * 0.72], [0.85, dud * 0.60], [0.55, dud * 0.46], [0.30, dud * 0.20]]
		return doner(pr, 20, 0.07))


static func doner(pr: Array, A: int, girinti: float) -> ArrayMesh:
	var st = SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n = pr.size()
	for j in n:
		for i in A + 1:
			var a = TAU * i / A
			var rr = pr[j][1] * (1.0 + girinti * sin(a * 3.0 + j * 0.7) + girinti * 0.5 * sin(a * 7.0))
			st.set_uv(Vector2(float(j) / (n - 1), float(i) / A))
			st.add_vertex(Vector3(cos(a) * rr, pr[j][0] + girinti * 0.5 * sin(a * 2.0 + 1.0) * pr[j][0], sin(a) * rr))
	for j in n - 1:
		for i in A:
			var a = j * (A + 1) + i
			for q in [a, a + 1, a + A + 1, a + 1, a + A + 2, a + A + 1]:
				st.add_index(q)
	st.generate_normals()
	return st.commit()


static func _jet_mesh() -> ArrayMesh:
	return I.cached("jug_jet", func():
		var st = SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for j in 15:
			var v = j / 14.0
			var r = 0.55 + 0.45 * pow(v, 0.55)
			for i in 25:
				var a = TAU * i / 24.0
				st.set_uv(Vector2(i / 24.0, v))
				st.set_normal(Vector3(cos(a), -0.15, sin(a)).normalized())
				st.add_vertex(Vector3(cos(a) * r, v, sin(a) * r))
		for j in 14:
			for i in 24:
				var a = j * 25 + i
				for q in [a, a + 1, a + 25, a + 1, a + 26, a + 25]:
					st.add_index(q)
		return st.commit())


static func jet(r: float, L: float, pal := ISI) -> MeshInstance3D:   # basınç boşalması; +Y yönü
	var n = I.mi(_jet_mesh(), I.cached("jug_jetm_" + pal[1].to_html(), func(): return Y._mal(JET_SH, "jug_jet", pal)))
	n.scale = Vector3(r, L, r)
	n.set_instance_shader_parameter("tohum", randf() * 40.0)
	return n


static func _yon(y: Vector3, z: Vector3) -> Basis:   # Y verilen yöne, Z ona dik düzlemde istenen yöne
	y = y.normalized()
	var x = y.cross(z)
	if x.length() < 0.01:
		x = y.cross(Vector3(0.3, 0.2, 0.9))
	x = x.normalized()
	return Basis(x, y, x.cross(y))


## Kemiğe bağlar; dis: istenen dış yönü (dünya) veren çağrı, uzay(ba, el) -> Transform3D verirse tam denetim
static func bagla(pj, c: Node3D, bone: String, n: Node3D, dur: float, uzay: Callable) -> Node3D:
	var ba = pj.bone_attach(c, bone)
	if ba == null:
		n.queue_free()
		return null
	ba.add_child(n)
	var kb := [ba]
	var kn := [n]
	var t0 = Combat.saat_ms()
	var f = func():
		var b = VFX.canli(kb)
		var x = VFX.canli(kn)
		if b != null and x != null and b.is_inside_tree():
			x.global_transform = uzay.call(b.global_transform, (Combat.saat_ms() - t0) / 1000.0)
	f.call()
	pj.every(dur, 1.0 / 60.0, func(_i, _k): f.call())
	pj.free_after(dur + 0.03, ba)
	return ba


## Katmanlı (son) kemik konumunu veren bağ: dışarıdan okunan iskelet pozu büyüme ve elle pozu içermez
static func kon(pj, c: Node3D, bone: String, dur: float) -> Callable:
	var ba = pj.bone_attach(c, bone)
	if ba == null:
		return func() -> Transform3D: return Transform3D(Basis.IDENTITY, I.kemik(c, bone, 0.7) if is_instance_valid(c) else Vector3.ZERO)
	var kb := [ba]
	var son := [ba.global_transform]
	pj.free_after(dur, ba)
	return func() -> Transform3D:
		var b = VFX.canli(kb)
		if b != null and b.is_inside_tree():
			son[0] = b.global_transform
		return son[0]


static func _ac(el: float, dur: float, ac := 0.12, kp := 0.18) -> float:   # açılıp kapanma (taşmalı)
	var u = clampf(el / ac, 0.0, 1.0)
	var o = 1.0 + 1.9 * pow(u - 1.0, 3.0) + 0.9 * pow(u - 1.0, 2.0)
	return maxf(0.01, o * (1.0 - smoothstep(dur - kp, dur, el)))


static func isit(n: GeometryInstance3D, bekle: float, sn := 0.35) -> void:   # sıcak yarık bir an görünür, sonra eklem çizgisi geri gelir
	I.git(n, "isi", 0.0, 1.0, 0.07, bekle)
	I.git(n, "isi", 1.0, 0.0, sn, bekle + 0.12)


# ------------------------------------------------------------------ duruş
const G_R := {"RightUpperArm": Vector3(-0.35, -0.62, 0.70), "RightLowerArm": Vector3(0.25, 0.55, 0.80)}
const G_L := {"LeftUpperArm": Vector3(0.35, -0.62, 0.70), "LeftLowerArm": Vector3(-0.25, 0.55, 0.80)}
const C_R := {"RightUpperArm": Vector3(-0.50, -0.25, -0.83), "RightLowerArm": Vector3(-0.05, -0.15, 0.98)}   # dirsek geride
const C_L := {"LeftUpperArm": Vector3(0.50, -0.25, -0.83), "LeftLowerArm": Vector3(0.05, -0.15, 0.98)}
const V_R := {"RightUpperArm": Vector3(0.05, -0.06, 1.0), "RightLowerArm": Vector3(0.06, 0.0, 1.0)}   # tam uzanma
const V_L := {"LeftUpperArm": Vector3(-0.05, -0.06, 1.0), "LeftLowerArm": Vector3(-0.06, 0.0, 1.0)}


static func poz(pj, c: Node3D, L: float, vur: float, K: Array) -> void:
	var o = Y._ov(c)
	if o == null:
		return
	o.play_keys({"len": L, "hit": vur, "keys": K}, 1.0)
	var ko := [o]
	pj.after(L + 0.02, func():
		var x = VFX.canli(ko)
		if x != null:
			x.stop_keys())


static func K(t: float, cr: float, yaw: float, sp: float, r: Dictionary, l: Dictionary, b: Dictionary, bl := Vector3(0, 0, 1)) -> Dictionary:
	return S._k(t, cr, yaw, sp, bl, S._a(r, l), b)


# ------------------------------------------------------------------ ortak Jūgo parçaları
## Sağ omuz plakaları: hareketi bir an geriden izler
static func omuz(pj, c: Node3D, dur: float, s := 1.0, sol := false) -> void:
	for k in 3:
		var n = I.mi(plaka(0.52, 0.16, 0.30), et(2.0, 2.6))
		var son := [Vector3.ZERO, Vector3.ZERO]
		var kc := [c]
		var sg = -1.0 if not sol else 1.0
		bagla(pj, c, "LeftUpperArm" if sol else "RightUpperArm", n, dur, func(b: Transform3D, el: float) -> Transform3D:
			var cc = VFX.canli(kc)
			if cc == null:
				return b
			var y: Vector3 = b.basis.y.normalized()
			var g = 0.16 + k * 0.05   # gecikme
			son[0] = y if son[0] == Vector3.ZERO else (son[0] as Vector3).lerp(y, g).normalized()
			var f: Vector3 = cc.face_dir()
			var ds: Vector3 = UP * 0.9 - f.cross(UP) * sg * 0.8 + f * (k - 1) * 0.8
			var B = _yon(son[0], ds)
			var sc = s * _ac(el - k * 0.03, dur, 0.13)
			return Transform3D(B * Basis.from_scale(Vector3(0.24, 0.23, 0.24) * sc), b.origin + B.z * 0.045 * s + son[0] * (-0.06 + k * 0.055) * s))
		isit(n, 0.05 + k * 0.03, 0.4)


## Dirsek kanalları: içi boş açılı üç çıkış, itki geriye
static func dirsek(pj, c: Node3D, dur: float, bosalma: float, s := 1.0, sn := 0.28) -> void:
	for k in 3:
		var kok = Node3D.new()
		var m = I.mi(meme(0.20, 0.30), et(0.66, 3.4))
		kok.add_child(m)
		var j = jet(0.26, 3.6)
		kok.add_child(j)
		j.position.y = 0.8
		j.set_instance_shader_parameter("guc", 0.0)
		I.git(j, "guc", 0.0, 1.0, 0.03, bosalma)
		I.git(j, "guc", 1.0, 0.0, sn * 0.6, bosalma + sn * 0.5)
		isit(m, maxf(0.0, bosalma - 0.05), sn + 0.1)
		var a = (k - 1) * 0.75
		bagla(pj, c, "RightLowerArm", kok, dur, func(b: Transform3D, el: float) -> Transform3D:
			var y: Vector3 = b.basis.y.normalized()
			var yan = y.cross(UP).normalized()
			var ust = yan.cross(y).normalized()
			var ds = (yan * sin(a) + ust * cos(a) * (1.0 if ust.y > 0 else -1.0)).normalized()
			var e = (-y * 0.90 + ds * 0.55).normalized()   # dirseğin arkasına açılı
			var v = _ac(el, dur, 0.13) * s
			return Transform3D(_yon(e, ds) * Basis.from_scale(Vector3(0.20, 0.23, 0.20) * v), b.origin + ds * 0.035 * s + y * 0.03))


## Önkol plakaları: dışta üst üste binen iki kalın plaka
static func onkol(pj, c: Node3D, dur: float, s := 1.0, bekle := 0.0) -> void:
	for k in 4:
		var n = I.mi(plaka(0.50, 0.14, 0.26), et(2.0, 2.6))
		bagla(pj, c, "RightLowerArm", n, dur, func(b: Transform3D, el: float) -> Transform3D:
			var y: Vector3 = b.basis.y.normalized()
			var yan = y.cross(UP).normalized()
			var ust = yan.cross(y)
			var a = [0.3, 1.7, -1.4, 3.0][k]
			var ds = ust * cos(a) + yan * sin(a)
			var B = _yon(y, ds)
			var L = b.basis.y.length()
			return Transform3D(B * Basis(Vector3.RIGHT, 0.16) * Basis.from_scale(Vector3(0.15, 0.17, 0.17) * s * _ac(el - k * 0.025, dur, 0.13)), b.origin + y * (0.02 + 0.045 * (k % 2)) * L + ds * 0.028 * s))
		isit(n, bekle + k * 0.02, 0.35)


## Sırt memeleri. yon(k) -> itki yönü (dünya). Memeler gövdeden çıkar, ağızlarını itkiye çevirir
static func sirt(pj, c: Node3D, dur: float, n: int, yon: Callable, kes := Callable(), izler = null) -> void:
	for k in n:
		var kok = Node3D.new()
		var m = I.mi(meme(0.20, 0.30), et(0.66, 3.4))
		kok.add_child(m)
		var js = []
		for q in 2:
			var j = jet([0.27, 0.16][q], [4.2, 2.4][q], ISI if q == 0 else [ISI[1], ISI[2], Color("FFF6E4")])
			kok.add_child(j)
			j.position.y = 0.8
			j.set_instance_shader_parameter("guc", 0.0)
			js.append(j)
		isit(m, 0.04, dur)
		var kc := [c]
		var kj = js
		var sg = -1.0 if k % 2 == 0 else 1.0
		var kat = k / 2
		var e0 := [Vector3.ZERO]
		bagla(pj, c, "UpperChest", kok, dur, func(b: Transform3D, el: float) -> Transform3D:
			var cc = VFX.canli(kc)
			if cc == null:
				return b
			var f: Vector3 = cc.face_dir()
			var x = f.cross(UP)
			var gy: Vector3 = b.basis.y.normalized()
			var ge = x.cross(gy).normalized()   # gövdenin arkası
			if ge.dot(f) > 0.0:
				ge = -ge
			var ist: Vector3 = (yon.call(el) as Vector3).normalized()
			var ilk = (ge + x * sg * 0.5 + gy * 0.3).normalized()
			var hed = (ist + ge * 0.25 + x * sg * 0.10).normalized()
			var d = ilk.slerp(hed, smoothstep(0.05, 0.16, el)) if ilk.dot(hed) > -0.98 else hed
			e0[0] = d if e0[0] == Vector3.ZERO else (e0[0] as Vector3).lerp(d, 0.35).normalized()
			var gc = (kes.call(el) if kes.is_valid() else 1.0) * smoothstep(0.08, 0.14, el) * (1.0 - smoothstep(dur - 0.16, dur - 0.04, el))
			for j in kj:
				if is_instance_valid(j):
					j.set_instance_shader_parameter("guc", gc)
			var v = _ac(el - kat * 0.03, dur, 0.14) * (1.0 - 0.14 * kat)
			var o = b.origin + ge * 0.10 + x * sg * (0.075 + 0.045 * (kat % 2)) + gy * (0.10 - kat * 0.085)
			if izler != null:
				izler[k] = o + (e0[0] as Vector3) * 0.3
			return Transform3D(_yon(e0[0], x * sg) * Basis.from_scale(Vector3(0.24, 0.30, 0.24) * v), o))


## Temas: yumruk yönüne dik kopuk basınç yayları, kopan plaka kıymıkları; yer yakınsa öne süpürülen toz
static func carp(pj, at: Vector3, d: Vector3, s: float, degdi := true) -> void:
	var V = LazyFx.g("IntonV2")
	var u = d.cross(UP).normalized()
	if u.length() < 0.5:
		u = Vector3.RIGHT
	var v = u.cross(d).normalized()
	for k in 3:
		var a0 = randf() * TAU
		var gn = [1.7, 1.1, 0.8][k]
		var r1 = [1.25, 0.95, 1.6][k] * s
		V.yay(pj, 0.30 + k * 0.05, [0.20, 0.13, 0.08][k] * s, ISI if k < 2 else HAVA, func(): return at, u, v, func(t: float):
			var q = 1.0 - pow(1.0 - t, 3.0)
			return [lerpf(0.15, r1, q), a0 + t * 0.4, a0 + gn + t * 0.4, 1.0 - smoothstep(0.35, 1.0, t)])
	if degdi:
		I.nokta(pj, at, 0.55 * s, ISI, 0.02, 0.03, 0.10, {"yildiz": 1.0})
		I.sac(pj, plaka(0.5, 0.14, 0.26), JUG, at, int(8 * s) + 3, 6.5 * s, 0.7, 0.13 * s, {"dus": 12.0, "yon": d * 1.4 + UP * 0.4})
	var g = pj.gp(at)
	if at.y - g.y < 1.9:
		for q in 3:
			Y._toz(pj, g + d * (0.3 + q * 0.5) + UP * 0.2, (0.7 + q * 0.2) * s, 0.55, d * (1.6 + q) * s + UP * 0.25, Y.YER, 0.55)


static func catlak(pj, p: Vector3, r: float, kal := 3.5, sicak := 1.0) -> void:
	var n = I.mi(LazyFx.g("HyugaV2").yer_mesh(pj, p, r, 0.0, 0.05), I.cached("jug_catlak", func():
		var m = Y._mal(YER_SH, "jug_yer", KARA)
		m.set_shader_parameter("mod_", 1.0)
		return m))
	I.koy(pj, n, p)
	I.git(n, "k", 0.05, 1.0, 0.14)
	I.git(n, "isi", sicak, 0.0, 0.9, 0.1)
	I.git(n, "fade", 1.0, 0.0, 0.8, kal)
	I.sil(n, kal + 0.85)


static func dalga(pj, p: Vector3, r: float, sn: float, yuk := 0.7) -> void:   # yeri dolaşan kara basınç dalgası
	var n = I.mi(LazyFx.g("HyugaV2").yer_mesh(pj, p, r, 0.0, 0.07), I.cached("jug_dalga_%s" % yuk, func():
		var m = Y._mal(YER_SH, "jug_yer", KARA)
		m.set_shader_parameter("mod_", 0.0)
		m.set_shader_parameter("yuk", yuk)
		return m))
	I.koy(pj, n, p)
	var kn := [n]
	n.create_tween().tween_method(func(u: float):
		var x = VFX.canli(kn)
		if x != null:
			x.set_instance_shader_parameter("k", 1.0 - pow(1.0 - u, 2.2))
			x.set_instance_shader_parameter("fade", 1.0 - smoothstep(0.5, 1.0, u)), 0.02, 1.0, sn)
	I.sil(n, sn + 0.02)


# ================================================================== 126 Juin: Bakusatsu Kyō
static func juin_bakusatsu_kyo(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 14.0)
	pj.busy(c, 1.15)
	var id = "juin_bakusatsu_kyo"
	c.set_meta("inis_sade", Time.get_ticks_msec() + 1300)
	var d = pj._face(c, tt)
	var cw = weakref(c)
	var tw = weakref(tt) if tt else null
	var L = c.global_position.distance_to(tt.global_position) if tt else 5.0
	if c is CharacterBody3D:
		c.velocity = d * clampf(L / 0.5, 4.0, 26.0) * 0.8 + UP * 13.0
	var dal := [Vector3.DOWN, false]
	sirt(pj, c, 0.80, 4, func(_el): return dal[0])   # yükselişte aşağı, dalışta geriye
	pj._aki_arm(c, true, [1.25, 1.7, 1.9], 0.25, 0.55, 0.3, true)
	omuz(pj, c, 1.0, 1.35)
	onkol(pj, c, 1.0, 1.1, 0.35)
	var ya = {"RightUpperArm": Vector3(-0.45, 0.72, -0.52), "RightLowerArm": Vector3(0.05, 0.75, 0.65)}
	var in_ = {"RightUpperArm": Vector3(-0.05, -0.80, 0.60), "RightLowerArm": Vector3(0.05, -0.92, 0.38)}
	poz(pj, c, 1.12, 0.62, [K(0.0, 0.75, -10, 25, G_R, G_L, LG.LOW), K(0.12, 0.15, -20, -8, C_R, G_L, LG.HOP), K(0.36, 0.45, -48, -18, ya, V_L, LG.HOP), K(0.50, 0.35, -40, 6, ya, V_L, LG.HOP),
		K(0.62, 0.95, 34, 62, in_, C_L, LG.LOW), K(0.88, 0.90, 30, 56, in_, C_L, LG.LOW), K(1.12, 0.3, 0, 12, G_R, G_L, LG.FIGHT)])
	kasil(c.global_position)
	bosal(c.global_position, 0.8)
	var V = LazyFx.g("IntonV2")
	var x0 = d.cross(UP).normalized()
	var kaf = kon(pj, c, "Head", 0.6)
	for k in 4:   # çene çevresinde titreşen hava katları
		var f = randf() * TAU
		V.yay(pj, 0.44, 0.045 - k * 0.006, HAVA, func():
			return (kaf.call() as Transform3D).origin + UP * (0.05 - k * 0.055), x0, d, func(u: float):
				var tt2 = u * 0.44
				var r = 0.20 + k * 0.055 + 0.018 * sin(tt2 * 150.0 + k * 2.0) + u * 0.05
				return [r, 0.35 + 0.15 * sin(f + tt2 * 60.0), PI - 0.35 + 0.15 * cos(f + tt2 * 47.0), smoothstep(0.05, 0.2, u) * (1.0 - smoothstep(0.75, 1.0, u)) * (0.95 - k * 0.15)])
	var g0 = pj.gp(c.global_position)
	for q in 5:
		var a = q * 1.26
		Y._toz(pj, g0 + UP * 0.15, 0.8, 0.6, Vector3(cos(a), 0.05, sin(a)) * 2.0, Y.YER, 0.6)
	pj.after(0.42, func():   # tepeden dalış
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var x = tw.get_ref() if tw else null
		var to: Vector3 = pj.gp(cc.global_position + cc.face_dir() * 1.5)
		if x and pj.live(x):
			to = x.global_position
		var v: Vector3 = to - cc.global_position
		if cc is CharacterBody3D:
			cc.velocity = v.normalized() * maxf(v.length() / 0.16, 22.0)
		dal[0] = -v.normalized()
		bosal(cc.global_position, 1.1))
	pj.after(0.62, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		if cc is CharacterBody3D:
			cc.velocity = Vector3.ZERO
		var at: Vector3 = pj.gp(cc.global_position + cc.face_dir() * 1.0)
		var x = tw.get_ref() if tw else null
		if x and pj.live(x) and x.global_position.distance_to(cc.global_position) < 4.5:
			at = pj.gp(x.global_position)
		dalga(pj, at, 8.0, 0.62, 1.0)
		pj.after(0.10, func(): dalga(pj, at, 6.0, 0.55, 0.6))
		catlak(pj, at, 5.2, 5.0)
		carp(pj, at + UP * 0.6, UP, 1.5)
		Y._tas(pj, at, 18, 9.0, 0.24)
		for q in 9:
			var a = q * TAU / 9.0 + randf() * 0.4
			Y._toz(pj, at + UP * 0.3, 1.5, 0.8, Vector3(cos(a), 0.12, sin(a)) * randf_range(3.0, 4.6), KARA, 0.55)
		pj.shake(1.0)
		Sfx.play("boom", at, 0.6)
		pj.hit(cc, at + UP * 0.8, 5.2, pj.inf(cc, id, 3.6, {"knock": 22.0, "launch": 7.0, "kind": "heavy", "hitstop": 0.12})))


# ================================================================== 127 Kaatsu
static func _hava_mesh() -> ArrayMesh:   # avuç önünde bastırılmış hava: hafif bombeli düz levha (+Z ileri)
	return I.cached("jug_hava", func():
		var st = SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for j in 13:
			for i in 13:
				var p = Vector2(i / 6.0 - 1.0, j / 6.0 - 1.0)
				st.set_uv(Vector2(i / 12.0, j / 12.0))
				st.add_vertex(Vector3(p.x, p.y, -0.16 * p.length_squared()))
		for j in 12:
			for i in 12:
				var a = j * 13 + i
				for q in [a, a + 1, a + 13, a + 1, a + 14, a + 13]:
					st.add_index(q)
		return st.commit())


static func kaatsu(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 7.0)
	pj.busy(c, 1.0)
	var id = "kaatsu"
	var _d = pj._jump_at(c, tt, 0.0, 9.0 if tt and tt.global_position.distance_to(c.global_position) > 3.5 else 2.0)
	pj._aki_arm(c, true, [1.35, 1.6, 4.2], 0.26, 0.62, 0.35, false, true)   # açık dev avuç (gerçek kemik)
	omuz(pj, c, 1.05, 1.5)
	onkol(pj, c, 1.05, 1.2, 0.1)
	var ger = {"RightUpperArm": Vector3(-0.92, -0.02, -0.38), "RightLowerArm": Vector3(-0.62, 0.50, 0.30)}
	var orta = {"RightUpperArm": Vector3(-0.60, -0.02, 0.80), "RightLowerArm": Vector3(-0.25, 0.10, 0.97)}
	var son_ = {"RightUpperArm": Vector3(0.35, -0.12, 0.93), "RightLowerArm": Vector3(0.62, -0.05, 0.78)}
	poz(pj, c, 1.10, 0.52, [K(0.0, 0.2, 0, 5, G_R, G_L, LG.FIGHT), K(0.28, 0.62, -58, -8, ger, V_L, LG.SHIFT), K(0.42, 0.55, -20, 8, orta, G_L, LG.STEPIN), K(0.52, 0.6, 30, 18, orta, C_L, LG.PIVOT),
		K(0.68, 0.6, 58, 24, son_, C_L, LG.PIVOT), K(1.10, 0.25, 0, 5, G_R, G_L, LG.FIGHT)])
	var cw = weakref(c)
	kasil(c.global_position, 0.8)
	# avucun önündeki hava düz yüzeye bastırılır
	var hv = I.mi(_hava_mesh(), I.cached("jug_havam", func(): return Y._mal(HAVA_SH, "jug_hava", HAVA)))
	I.koy(pj, hv, c.global_position)
	var kh := [hv]
	var bir := [Vector3.ZERO, false]
	var elk = kon(pj, c, "RightHand", 1.1)
	pj.every(0.80, 1.0 / 60.0, func(_i, k):
		var h = VFX.canli(kh)
		var cc = cw.get_ref()
		if h == null or cc == null or bir[1]:
			return
		var el = k * 0.80
		var fd: Vector3 = cc.face_dir()
		var et_: Transform3D = elk.call()
		var hp: Vector3 = et_.origin + et_.basis.y * 0.09   # avucun ortası
		var y = smoothstep(0.24, 0.50, el)
		var ds = (fd * 1.0 + (hp - cc.global_position - UP * 1.2).normalized() * 0.4).normalized()
		h.global_transform = Transform3D(Basis.looking_at(-ds, UP) * Basis.from_scale(Vector3(lerpf(0.5, 1.55, y), lerpf(0.5, 1.30, y), lerpf(1.6, 0.35, y))), hp + ds * (0.40 + 0.30 * y) + UP * 0.1)
		h.set_instance_shader_parameter("guc", smoothstep(0.18, 0.40, el) * 0.95)
		h.set_instance_shader_parameter("sik", el * 1.6))
	I.sil(hv, 1.05)
	pj.after(0.3, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var fd: Vector3 = cc.face_dir()
		var sd = fd.cross(UP).normalized()
		var V = LazyFx.g("IntonV2")
		for k in 4:   # el kenarından sızan savruluş izleri
			V.yay(pj, 0.34, 0.16 - k * 0.03, HAVA if k % 2 else ISI, func():
				var q = cw.get_ref()
				return (q.global_position if q != null else cc.global_position) + UP * (0.55 + k * 0.42), sd, fd, func(u: float):
					var b = lerpf(0.0, 2.6, smoothstep(0.0, 0.75, u))
					return [2.5 + 0.35 * (k % 2), maxf(0.0, b - 1.1), b, smoothstep(0.0, 0.1, u) * (1.0 - smoothstep(0.6, 1.0, u))])
		pj.after(0.22, func():
			var c2 = cw.get_ref()
			if c2 == null or not pj.live(c2):
				return
			var hits = Combat.hit_zone(c2, c2.global_position, fd, 5.6, 72.0, 3.4, pj.inf(c2, id, 2.9, {"knock": 24.0, "launch": 4.0, "kind": "heavy", "hitstop": 0.1, "dir": (fd - sd * 0.7).normalized()}))
			bir[1] = true
			var h = VFX.canli(kh)
			if h != null:   # basılan levha ileri itilir, düz kalıp yanlara yayılır
				var p1 = h.global_position + fd * 3.6
				h.create_tween().tween_property(h, "global_position", p1, 0.32).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
				h.create_tween().tween_property(h, "scale", Vector3(3.1, 1.75, 0.12), 0.32).set_ease(Tween.EASE_OUT)
				I.git(h, "guc", 1.0, 0.0, 0.26, 0.10)
			var g = pj.gp(c2.global_position + fd * 2.2)
			for q in 6:   # ezilen hava tozu iki yana keser
				var yy = sd * (q - 2.5) * 0.7
				Y._toz(pj, g + yy + UP * 0.2, 0.9, 0.6, fd * 2.6 + yy * 0.9 + UP * 0.1, Y.YER, 0.6)
			for h2 in hits:
				if is_instance_valid(h2):
					carp(pj, h2.global_position + UP * 1.1, fd, 1.2)
			bosal(c2.global_position, 0.8)
			pj.shake(0.6 if hits else 0.3)
			Sfx.play("punch", c2.global_position, 0.55)))


# ================================================================== 128 Funsai
static func funsai(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 22.0)
	pj.busy(c, 1.7)
	var id = "funsai"
	var d = pj._face(c, tt)
	var cw = weakref(c)
	var tw = weakref(tt) if tt else null
	sirt(pj, c, 1.62, 6, func(_el):
		var q = cw.get_ref()
		return -(q.face_dir()) if q != null else -d, func(el): return 0.85 + 0.15 * sin(el * 37.0))   # itiş hiç kesilmez
	pj._jugo_piston(c, 1.7, 1.5)
	omuz(pj, c, 1.65, 1.15)
	omuz(pj, c, 1.65, 0.85, true)
	onkol(pj, c, 1.65, 1.0, 0.1)
	if c is CharacterBody3D:
		c.velocity = d * 30.0 + UP * 1.0
	kasil(c.global_position)
	bosal(c.global_position)
	# omuzlar karşılıklı öne savrulur: her yumrukta bir omuz önde, öteki dirsek geride
	var Q = [K(0.0, 0.4, 0, 20, G_R, G_L, LG.FIGHT), K(0.16, 0.5, -45, 34, C_R, G_L, LG.STEPIN)]
	for k in 6:
		var th = 0.3 + k * 0.17
		var sag = k % 2 == 0
		if k == 5:
			Q.append(K(th - 0.07, 0.75, -58, 14, C_R, V_L, LG.SHIFT))
			Q.append(K(th, 0.55, 58, 44, V_R, C_L, LG.PIVOT))
			Q.append(K(th + 0.24, 0.6, 54, 40, V_R, C_L, LG.PIVOT))
		else:
			Q.append(K(th, 0.5, 50 if sag else -50, 32, V_R if sag else C_R, C_L if sag else V_L, LG.PIVOT if sag else LG.PIVOT_L))
	Q[Q.size() - 3] = K(0.3 + 5 * 0.17 - 0.07, 0.75, -58, 14, C_R, V_L, LG.SHIFT)
	Q.append(K(1.62, 0.25, 0, 5, G_R, G_L, LG.FIGHT))
	poz(pj, c, 1.62, 0.3, Q)
	for k in 6:
		pj.after(0.3 + k * 0.17, func():
			var cc = cw.get_ref()
			if cc == null or not pj.live(cc):
				return
			var x = tw.get_ref() if tw else null
			var fd: Vector3 = cc.face_dir()
			if x and pj.live(x):
				fd = pj._face(cc, x)
				var gap = cc.global_position.distance_to(x.global_position)
				if cc is CharacterBody3D:
					cc.velocity = fd * clampf((gap - 1.3) / 0.12, 0.0, 30.0)   # jetler arayı kapatır
			var at = cc.global_position + UP * 1.1 + fd * 1.3
			var last = k == 5
			if last:
				pj.shake(0.7)
			var hs = pj.hit(cc, at, 2.2, pj.inf(cc, id, 1.7 if last else 0.42, {"knock": 22.0 if last else 1.0, "launch": 3.0 if last else 0.0, "kind": "heavy" if last else "light", "hitstop": 0.09 if last else 0.03}))
			var sd = fd.cross(UP) * (0.18 if k % 2 == 0 else -0.18)
			if last or not hs.is_empty():
				carp(pj, at + sd, fd, 1.5 if last else 0.55, not hs.is_empty())
			LazyFx.g("IntonV2").ciz(pj, at + sd - fd * 1.5, at + sd * 0.4 + fd * 0.2, 0.16, 0.10 if not last else 0.2, ISI)
			Sfx.play("punch", at, 0.7 if last else 1.1 + k * 0.05))


# ================================================================== 129 Kassokuken: Reishiki
static func piston(pj, c: Node3D, dur: float, vur: float, s := 1.0) -> void:   # iç içe geçen etten piston: temas anında sonuna kadar uzar
	for k in 2:
		var n = I.mi(I.cached("jug_piston_%d" % k, func(): return doner([[0.0, 0.5], [0.10, 0.62], [0.22, 0.52], [0.45, 0.50], [0.55, 0.60], [0.80, 0.52], [0.94, 0.62], [1.0, 0.50]], 18, 0.05)), et(2.0, 2.6, 0.25 if k == 0 else 0.7))
		bagla(pj, c, "RightLowerArm", n, dur, func(b: Transform3D, el: float) -> Transform3D:
			var y: Vector3 = b.basis.y.normalized()
			var uz = smoothstep(vur - 0.05, vur, el) * (1.0 - smoothstep(vur + 0.10, vur + 0.30, el))
			var v = _ac(el, dur, 0.10) * s
			var L = b.basis.y.length()
			return Transform3D(_yon(y, UP) * Basis.from_scale(Vector3((0.15 - k * 0.035) * v, lerpf(0.13, 0.20, uz) * v * L, (0.15 - k * 0.035) * v)), b.origin + y * (0.02 + k * lerpf(0.05, 0.17, uz)) * L))
		isit(n, vur - 0.06, 0.3)


static func kassokuken_reishiki(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 9.0)
	pj.busy(c, 1.25)
	var id = "kassokuken_reishiki"
	var _d = pj._jump_at(c, tt, 0.2, 14.0)
	var cw = weakref(c)
	var tw = weakref(tt) if tt else null
	pj._jugo_piston(c, 0.5, 1.6)
	piston(pj, c, 1.15, 0.2)
	dirsek(pj, c, 0.50, 0.14, 1.0)
	omuz(pj, c, 1.15, 1.2)
	poz(pj, c, 1.22, 0.2, [K(0.0, 0.5, -40, 10, C_R, G_L, LG.SHIFT), K(0.10, 0.6, -55, 6, C_R, V_L, LG.SHIFT), K(0.20, 0.4, 52, 20, V_R, C_L, LG.PIVOT), K(0.34, 0.4, 50, 18, V_R, C_L, LG.PIVOT),
		K(0.50, 0.75, -52, 52, C_R, G_L, LG.STEPIN), K(0.68, 0.7, -56, 56, C_R, V_L, LG.STEPIN), K(0.76, 0.6, 58, 50, V_R, C_L, LG.PIVOT), K(0.98, 0.65, 55, 46, V_R, C_L, LG.PIVOT), K(1.22, 0.25, 0, 5, G_R, G_L, LG.FIGHT)])
	kasil(c.global_position, 1.1)
	Sfx.play("punch", c.global_position, 0.9)
	pj.after(0.2, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var fd: Vector3 = cc.face_dir()
		var at = cc.global_position + UP * 1.1 + fd * 1.3
		var hs = pj.hit(cc, at, 2.3, pj.inf(cc, id, 1.1, {"knock": 15.0, "launch": 2.0, "kind": "heavy", "hitstop": 0.07, "dir": fd}))
		bosal(at, 1.1)
		carp(pj, at, fd, 0.85, not hs.is_empty()))
	pj.after(0.42, func():   # peşinden atılış: gövde öne kapanır, kol devleşir
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var x = tw.get_ref() if tw else null
		var fd: Vector3 = pj._face(cc, x) if x and pj.live(x) else cc.face_dir()
		pj._aki_arm(cc, true, [1.3, 1.75, 2.3], 0.2, 0.42, 0.3, true)
		sirt(pj, cc, 0.52, 4, func(_el):
			var q = cw.get_ref()
			return -(q.face_dir()) if q != null else -fd)
		dirsek(pj, cc, 0.62, 0.28, 1.3, 0.34)
		onkol(pj, cc, 0.70, 1.0, 0.1)
		var gap = cc.global_position.distance_to(x.global_position) if x and pj.live(x) else 6.0
		if cc is CharacterBody3D:
			cc.velocity = fd * clampf((gap - 1.6) / 0.3, 8.0, 34.0) + UP * 0.5
		var g = pj.gp(cc.global_position)
		for q in 3:
			Y._toz(pj, g + UP * 0.15, 0.8, 0.55, -fd * (1.5 + q) + UP * 0.3, Y.YER, 0.55))
	pj.after(0.76, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var fd: Vector3 = cc.face_dir()
		if cc is CharacterBody3D:
			cc.velocity = fd * 3.0
		var at = cc.global_position + UP * 1.1 + fd * 1.7
		var hs = pj.hit(cc, at, 3.0, pj.inf(cc, id, 2.8, {"knock": 28.0, "launch": 3.5, "kind": "heavy", "hitstop": 0.12, "dir": fd}))
		carp(pj, at, fd, 1.9, not hs.is_empty())
		var j = jet(0.75, 4.2, HAVA)   # yumruğun önünden boşalan basınç
		I.koy(pj, j, at)
		j.global_basis = _yon(fd, UP) * Basis.from_scale(Vector3(0.75, 4.2, 0.75))
		I.git(j, "bas", 0.1, 1.1, 0.10)
		I.git(j, "guc", 0.9, 0.0, 0.22, 0.08)
		I.sil(j, 0.34)
		if at.y - pj.gp(at).y < 2.0:
			Y._tas(pj, pj.gp(at), 9, 7.0, 0.15, fd)
		bosal(at, 0.7)
		pj.shake(0.8)
		Sfx.play("boom", at, 0.9))


# ================================================================== 130 Kassokuken
static func jugo_jet_yumruk(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 10.0)
	pj.busy(c, 0.7)
	pj._jugo_piston(c, 0.7, 1.6)
	dirsek(pj, c, 0.70, 0.15, 1.25, 0.30)
	onkol(pj, c, 0.70, 1.05, 0.05)
	omuz(pj, c, 0.75, 1.45)
	poz(pj, c, 0.72, 0.25, [K(0.0, 0.3, -20, 6, G_R, G_L, LG.FIGHT), K(0.13, 0.65, -58, 8, C_R, V_L, LG.SHIFT), K(0.25, 0.5, 56, 30, V_R, C_L, LG.PIVOT), K(0.33, 0.5, 48, 18, V_R, C_L, LG.PIVOT),
		K(0.48, 0.5, 52, 22, V_R, C_L, LG.PIVOT), K(0.72, 0.2, 0, 5, G_R, G_L, LG.FIGHT)])   # 0.33: geri tepme göğse iletilir
	var d = pj._jump_at(c, tt, 0.3, 12.0)
	kasil(c.global_position, 1.2)
	pj.after(0.15, func(): bosal(c.global_position if is_instance_valid(c) else Vector3.ZERO, 1.2))
	pj.after(0.25, func():
		if pj.live(c):
			var at = c.global_position + UP * 1.1 + d * 1.3
			var hs = pj.hit(c, at, 2.4, pj.inf(c, "jugo_jet_yumruk", 1.8, {"knock": 22.0, "kind": "heavy", "hitstop": 0.1}))
			carp(pj, at, d, 1.35, not hs.is_empty()))
	Sfx.play("punch", c.global_position, 0.7)


# ================================================================== 131 Saibō Kyūin
static func _hucre() -> ArrayMesh:   # boğumlu hücre kümesi: birbirine gömülü eşitsiz loblar
	return I.cached("jug_hucre", func():
		var st = SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for q in [[Vector3.ZERO, 0.62], [Vector3(0.45, 0.22, 0.1), 0.42], [Vector3(-0.38, 0.30, -0.18), 0.38], [Vector3(0.05, -0.42, 0.30), 0.36], [Vector3(-0.10, 0.15, 0.50), 0.30], [Vector3(0.18, 0.55, -0.20), 0.27]]:
			var sp = SphereMesh.new()
			sp.radius = q[1]
			sp.height = q[1] * 2.0
			sp.radial_segments = 12
			sp.rings = 7
			st.append_from(sp, 0, Transform3D(Basis.IDENTITY, q[0]))
		return st.commit())


static func jugo_cekim(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.2)
	var bd = pj.tg(c, t, 4.0)
	var kc := [c]
	var kt := [bd]
	var f0: Vector3 = pj._face(c, bd) if bd else c.face_dir()
	var uz = {"RightUpperArm": Vector3(-0.10, -0.22, 0.97), "RightLowerArm": Vector3(0.05, -0.05, 1.0)}
	poz(pj, c, 1.25, 0.2, [K(0.0, 0.2, 0, 5, G_R, G_L, LG.FIGHT), K(0.18, 0.35, 34, 16, uz, C_L, LG.STEPIN), K(0.86, 0.35, 26, 8, uz, {"LeftUpperArm": Vector3(0.40, -0.80, 0.20), "LeftLowerArm": Vector3(-0.72, 0.35, 0.60)}, LG.FIGHT),
		K(1.02, 0.12, 0, -10, C_R, C_L, LG.FIGHT), K(1.25, 0.1, 0, 0, G_R, G_L, LG.FIGHT)])
	onkol(pj, c, 1.15, 0.75, 0.15)
	kasil(c.global_position, 1.3)
	var KO = {}
	for b in ["RightHand", "RightLowerArm", "RightUpperArm", "UpperChest", "Spine"]:
		KO[b] = kon(pj, c, b, 1.3)
	# yol: temas bölgesi → el → dirsek → omuz → yaralı doku (sol kaburga)
	var yol = func() -> Array:
		var cc = VFX.canli(kc)
		if cc == null:
			return []
		var el: Vector3 = (KO["RightHand"].call() as Transform3D).origin
		var te = el + f0 * 0.25
		var b = VFX.canli(kt)
		if b != null and el.distance_to(b.global_position + UP * 1.1) < 3.5:
			te = b.global_position + UP * 1.15 - f0 * 0.18
		var s = f0.cross(UP)
		return [te, te.lerp(el, 0.5) - UP * 0.10 * te.distance_to(el), el, (KO["RightLowerArm"].call() as Transform3D).origin + UP * 0.05, (KO["RightUpperArm"].call() as Transform3D).origin + UP * 0.07, (KO["UpperChest"].call() as Transform3D).origin + f0 * 0.13, (KO["Spine"].call() as Transform3D).origin + f0 * 0.13 - s * 0.09]
	var ara = func(P: Array, u: float) -> Vector3:
		var q = clampf(u, 0.0, 1.0) * (P.size() - 1)
		var i = mini(int(q), P.size() - 2)
		var k = q - i
		var a: Vector3 = P[maxi(i - 1, 0)]
		var d: Vector3 = P[mini(i + 2, P.size() - 1)]
		return (P[i] as Vector3).cubic_interpolate(P[i + 1], a, d, k)
	var N = 26
	var T = []
	for i in N:
		T.append([randf(), randf_range(0.75, 1.25), randf() * TAU])
	var DR = 1.10
	var cn = I.suru(pj, _hucre(), JUG, N, DR, func(i: int, u: float) -> Array:
		var P: Array = yol.call()
		if P.is_empty():
			return [Transform3D(Basis.from_scale(Vector3.ONE * 0.0001), Vector3.ZERO), 0.5, 0.0]
		var el = u * DR
		var kum = i / 5   # kümeler hâlinde yürür: duraklayıp ilerleyen boğum dalgası
		var h = el * 1.35 - kum * 0.13 - T[i][0] * 0.07 - 0.12
		h += sin(h * 26.0) * 0.022
		if h <= 0.0:
			return [Transform3D(Basis.from_scale(Vector3.ONE * 0.0001), P[0]), 0.5, 0.0]
		var p: Vector3 = ara.call(P, h)
		var y = (ara.call(P, h + 0.03) - p).normalized() if h < 0.96 else UP
		var nb = 1.0 + 0.30 * sin(h * 26.0)
		var son = smoothstep(0.93, 1.06, h)   # yarada yassılıp dokuya karışır
		var b = Basis(Quaternion(UP, y)) if absf(y.y) < 0.99 else Basis.IDENTITY
		var yan = b * Vector3(cos(T[i][2]), 0, sin(T[i][2])) * 0.035
		return [Transform3D(b * Basis.from_scale(Vector3(nb, 1.35 / nb, nb) * 0.062 * T[i][1] * (1.0 - son * 0.85) * minf(1.0, h * 12.0)), p + yan), 0.35 + 0.6 * T[i][0], 1.0 - son])
	cn.extra_cull_margin = 60.0
	# kümelerin altındaki et sapı
	I.serit(pj, 0.92, 0.075, JUG, func(u: float) -> Array:
		var P: Array = yol.call()
		if P.is_empty() or (P[0] as Vector3).distance_to(P[2]) < 0.35:
			return []
		var o = []
		var k = smoothstep(0.08, 0.22, u) * (1.0 - smoothstep(0.86, 1.0, u))
		if k < 0.05:
			return o
		for i in 13:
			o.append(ara.call(P, lerpf(0.334, 0.334 * (1.0 - k), i / 12.0)))
		return o, {"mod": 1.0, "incel": 0.3})
	pj.after(0.9, func():
		if pj.live(c):
			pj.heal(c, c.max_hp * 0.4)
			# eksik doku kapanır: iki plaka dudağı yaranın üstünde buluşur, aradaki sıcak yarık söner
			for sg in [-1.0, 1.0]:
				var n = I.mi(plaka(0.62, 0.12, 0.20), et(2.0, 2.4))
				bagla(pj, c, "Spine", n, 0.95, func(b: Transform3D, el: float) -> Transform3D:
					var cc = VFX.canli(kc)
					if cc == null:
						return b
					var f: Vector3 = cc.face_dir()
					var x = f.cross(UP)
					var ka = 1.0 - smoothstep(0.0, 0.22, el)
					var o = b.origin + f * 0.115 - x * 0.09 + UP * (0.03 + sg * (0.012 + ka * 0.07))
					return Transform3D(_yon(UP * sg, f) * Basis.from_scale(Vector3(0.10, 0.095, 0.07) * _ac(el, 0.95, 0.10, 0.45)), o))
				isit(n, 0.05, 0.6)
			bosal(c.global_position, 1.3))
	Sfx.play("heal", c.global_position, 0.8)


# ================================================================== 132 Masakari
## +Y kol boyunca, +Z kesen ağız, X kalınlık
static func _balta() -> ArrayMesh:
	return I.cached("jug_balta", func():
		var dis = []   # geniş kavisli ağız
		var ic_ = []   # kısa kalın sırt
		var N = 22
		for i in N + 1:
			var s = float(i) / N
			var a = lerpf(-1.12, 1.12, s)
			dis.append(Vector2(sin(a) * 0.62 + 0.30, 0.16 + cos(a) * 0.52 + 0.05 * sin(s * 9.0)))
			ic_.append(Vector2(lerpf(0.02, 0.62, s), -0.10 - 0.05 * sin(s * PI)))
		var st = SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var M = 9
		for yz in 2:
			var sg = 1.0 if yz == 0 else -1.0
			for i in N + 1:
				for j in M + 1:
					var q = float(j) / M
					var p: Vector2 = (ic_[i] as Vector2).lerp(dis[i], q)
					var th = lerpf(0.115, 0.004, pow(q, 1.35)) * (0.55 + 0.45 * sin(PI * clampf(float(i) / N, 0.04, 0.96))) * (0.35 if j == 0 else 1.0)
					st.set_uv(Vector2(q * 0.98, float(i) / N))
					st.add_vertex(Vector3(sg * th, p.x, p.y))
			var b = yz * (N + 1) * (M + 1)
			for i in N:
				for j in M:
					var a = b + i * (M + 1) + j
					var x = [a, a + 1, a + M + 1, a + 1, a + M + 2, a + M + 1]
					if yz == 1:
						x.reverse()
					for z in x:
						st.add_index(z)
		st.generate_normals()
		return st.commit())


static func jugo_balta_kol(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.9)
	pj._jugo_piston(c, 0.9, 1.5)
	var kc := [c]
	var n = I.mi(_balta(), et(2.0, 3.0, 0.5))
	bagla(pj, c, "RightLowerArm", n, 0.92, func(b: Transform3D, el: float) -> Transform3D:
		var cc = VFX.canli(kc)
		if cc == null:
			return b
		var y: Vector3 = b.basis.y.normalized()
		var f: Vector3 = cc.face_dir()
		var ag = UP.cross(y)   # kol sağdan sola savrulur: ağız savuruş yönünde
		if ag.length() < 0.2:
			ag = f
		var bu = smoothstep(0.02, 0.24, el)
		var v = _ac(el, 0.92, 0.22, 0.16)
		return Transform3D(_yon(y, ag) * Basis.from_scale(Vector3(0.74 * v, 1.0 * (0.5 + 0.5 * bu) * v, 0.98 * lerpf(0.25, 1.0, bu) * v)), b.origin + y * 0.02))
	isit(n, 0.10, 0.35)
	# keskin ağız çizgisi
	var ke = I.mi(I.cached("jug_balta_ag", func():
		var P = []
		var R = []
		for i in 15:
			var s = i / 14.0
			var a = lerpf(-1.08, 1.08, s)
			P.append(Vector3(0, sin(a) * 0.62 + 0.30, 0.165 + cos(a) * 0.52 + 0.05 * sin(s * 9.0)))
			R.append(0.012 * sin(PI * clampf(s, 0.03, 0.97)) + 0.003)
		return I.boru(P, R, 5)), I.mat("govde", ISI))
	n.add_child(ke)
	omuz(pj, c, 0.95, 1.4)
	var ger = {"RightUpperArm": Vector3(-0.72, -0.45, -0.52), "RightLowerArm": Vector3(-0.80, -0.35, -0.48)}   # ağırlık omzu düşürür
	var yan = {"RightUpperArm": Vector3(-0.95, -0.16, 0.25), "RightLowerArm": Vector3(-0.96, -0.08, 0.25)}
	var on_ = {"RightUpperArm": Vector3(-0.10, -0.10, 0.99), "RightLowerArm": Vector3(0.02, -0.05, 1.0)}
	var son_ = {"RightUpperArm": Vector3(0.62, -0.28, 0.72), "RightLowerArm": Vector3(0.90, -0.22, 0.30)}
	poz(pj, c, 0.92, 0.37, [K(0.0, 0.3, 0, 10, G_R, G_L, LG.FIGHT), K(0.24, 0.80, -56, 22, ger, V_L, LG.SHIFT, Vector3(-0.9, -0.4, 0)), K(0.31, 0.7, -30, 20, yan, G_L, LG.STEPIN, Vector3(-0.7, 0, 0.7)),
		K(0.37, 0.65, 18, 22, on_, C_L, LG.PIVOT), K(0.45, 0.75, 56, 26, son_, C_L, LG.LOW, Vector3(0.9, -0.3, 0.3)), K(0.66, 0.85, 58, 34, son_, C_L, LG.LOW, Vector3(0.9, -0.4, 0.2)), K(0.92, 0.2, 0, 5, G_R, G_L, LG.FIGHT)])
	kasil(c.global_position, 0.9)
	pj.after(0.35, func():
		if not pj.live(c):
			return
		var d = c.face_dir()
		var sd = d.cross(UP)
		var V = LazyFx.g("IntonV2")
		var ky := [c.global_position]
		for k in 3:   # ağzın geçtiği yay: kalın dış iz, iç yarık, kırıntı
			var rr = [3.3, 2.7, 3.75][k]
			V.yay(pj, 0.34, [0.62, 0.26, 0.10][k], [JUG, ISI, HAVA][k], func():
				var q = VFX.canli(kc)
				if q != null:
					ky[0] = q.global_position
				return ky[0] + UP * (1.05 - 0.05 * k), sd, d - UP * 0.10, func(u: float):
					var b = lerpf(-0.45, PI + 0.35, 1.0 - pow(1.0 - minf(1.0, u * 2.0), 1.7))
					return [rr, maxf(-0.45, b - lerpf(2.4, 0.9, u)), b, 1.0 - smoothstep(0.45, 1.0, u)])
		var g = pj.gp(c.global_position)
		for k in 2:   # yerde balta oluğu: sürülerek açılan tek yay, yanında ince dudak
			I.serit(pj, 2.8, [0.20, 0.07][k], KARA if k == 0 else Y.YER, func(u: float) -> Array:
				var o = []
				var b = lerpf(-0.35, PI + 0.30, smoothstep(0.0, 0.05, u))
				for i in 33:
					var a = lerpf(-0.35, b, i / 32.0)
					var r = 3.0 + k * 0.17 + 0.05 * sin(a * 9.0)
					o.append(pj.gp(g + (sd * cos(a) + d * sin(a)) * r) + UP * 0.06)
				return o, {"mod": 1.0 - k, "yer": true, "sa": func(u: float, s: float): return (1.0 - smoothstep(0.75, 1.0, u)) * smoothstep(0.0, 0.08, s)})
		for k in 7:
			var a1 = lerpf(0.0, PI, k / 6.0)
			Y._tas(pj, pj.gp(g + (sd * cos(a1) + d * sin(a1)) * 3.1), 2, 5.0, 0.10, (sd * cos(a1) + d * sin(a1)))
		var hs = Combat.hit_zone(c, c.global_position, d, 4.0, 220.0, 2.5, pj.inf(c, "jugo_balta_kol", 2.0, {"knock": 16.0, "kind": "heavy", "bleed": 3.0, "hitstop": 0.1}))
		for h in hs:
			if is_instance_valid(h):
				var p = h.global_position + UP * 1.1
				V.ciz(pj, p + sd * 1.0 + UP * 0.25, p - sd * 1.0 - UP * 0.2, 0.22, 0.20, ISI)
				I.sac(pj, plaka(0.5, 0.14, 0.26), JUG, p, 7, 5.5, 0.6, 0.10, {"dus": 12.0, "yon": -sd + d})
		bosal(c.global_position, 0.9)
		pj.shake(0.6))
	Sfx.play("blade", c.global_position, 0.6)


# ================================================================== 133 Taren Fujizuho
static func _namlu() -> ArrayMesh:   # kalın cidarlı organik namlu; konik değil: bel verip ağızda kalınlaşır, içi boş
	return I.cached("jug_namlu", func(): return doner([[0.0, 0.17], [0.10, 0.26], [0.28, 0.24], [0.45, 0.285], [0.62, 0.255], [0.82, 0.31], [0.95, 0.33], [1.0, 0.30], [0.99, 0.215], [0.92, 0.185], [0.70, 0.17], [0.45, 0.155], [0.25, 0.08]], 26, 0.055))


static func jugo_top_kol(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.0)
	var tt = pj.tg(c, t, 34.0)
	var d0: Vector3 = pj._face(c, tt)
	pj._jugo_piston(c, 1.0, 1.7)
	pj._aki_arm(c, true, [1.2, 1.35, 1.0], 0.2, 0.6, 0.2, true)
	var kc := [c]
	var kt := [tt]
	var ag := [c.global_position + UP + d0, d0]   # namlu ağzı, yön
	var nis = func(b: Transform3D) -> Vector3:   # dirsekten hedefe
		var x = VFX.canli(kt)
		return ((x.global_position + UP * 1.1 - b.origin).normalized() if x != null else d0)
	var n = I.mi(_namlu(), et(0.60, 3.4, 0.5))
	bagla(pj, c, "RightLowerArm", n, 1.05, func(b: Transform3D, el: float) -> Transform3D:
		var y: Vector3 = nis.call(b)
		var v = _ac(el, 1.05, 0.22, 0.18)
		var tep = 0.16 * smoothstep(0.49, 0.53, el) * (1.0 - smoothstep(0.53, 0.80, el))   # geri tepme
		var o = b.origin - y * (0.06 + tep)
		ag[0] = o + y * 1.02 * v
		ag[1] = y
		return Transform3D(_yon(y, UP) * Basis.from_scale(Vector3(0.62, 1.0, 0.62) * v), o))
	isit(n, 0.42, 0.55)
	for k in 5:   # dışarı ayrılan plakalar
		var p = I.mi(plaka(0.46, 0.15, 0.24), et(2.0, 2.6))
		var a = k * TAU / 5.0 + 0.4 + 0.25 * sin(k * 2.0)
		var by = [1.0, 0.8, 1.1, 0.75, 0.95][k]
		bagla(pj, c, "RightLowerArm", p, 1.05, func(b: Transform3D, el: float) -> Transform3D:
			var y: Vector3 = nis.call(b)
			var B0 = _yon(y, UP)
			var ds = B0 * Vector3(cos(a), 0, sin(a))
			var ay = smoothstep(0.22, 0.42, el) * (1.0 - smoothstep(0.75, 0.95, el)) + 0.35 * smoothstep(0.49, 0.52, el) * (1.0 - smoothstep(0.52, 0.75, el))
			var e = (y + ds * ay * 0.75).normalized()
			var tep = 0.16 * smoothstep(0.49, 0.53, el) * (1.0 - smoothstep(0.53, 0.80, el))
			return Transform3D(_yon(e, ds) * Basis.from_scale(Vector3(0.30, 0.42 * by, 0.30) * _ac(el - 0.08, 0.97, 0.18, 0.18)), b.origin + y * (0.36 - tep) + ds * 0.155))
		isit(p, 0.30 + k * 0.02, 0.5)
	var kk = weakref(c)
	sirt(pj, c, 1.0, 6, func(_el):
		var q = kk.get_ref()
		return -(q.face_dir()) - UP * 0.35 if q != null else -d0, func(el): return 0.35 + 0.65 * smoothstep(0.46, 0.52, el))
	omuz(pj, c, 1.0, 1.3)
	var ni = {"RightUpperArm": Vector3(-0.25, -0.45, 0.60), "RightLowerArm": Vector3(0.02, -0.02, 1.0)}
	var te_ = {"RightUpperArm": Vector3(-0.35, -0.55, 0.10), "RightLowerArm": Vector3(0.02, 0.10, 1.0)}
	var des = {"LeftUpperArm": Vector3(-0.15, -0.60, 0.78), "LeftLowerArm": Vector3(-0.62, 0.10, 0.78)}   # sol el namluyu destekler
	poz(pj, c, 1.05, 0.5, [K(0.0, 0.2, 0, 5, G_R, G_L, LG.FIGHT), K(0.24, 0.70, 18, 8, ni, des, LG.SHIFT), K(0.49, 0.75, 20, 14, ni, des, LG.SHIFT), K(0.55, 0.85, 6, -20, te_, des, LG.LOW), K(0.80, 0.6, 14, 2, ni, des, LG.SHIFT), K(1.05, 0.2, 0, 5, G_R, G_L, LG.FIGHT)])
	kasil(c.global_position, 0.8)
	# doğa enerjisi karanlık ağza çekilir
	var T = []
	for i in 30:
		T.append([Vector3(randf_range(-1, 1), randf_range(-0.7, 1), randf_range(-0.2, 1)).normalized() * randf_range(1.6, 2.8), randf_range(0.0, 0.30), randf_range(0.6, 1.2)])
	I.suru(pj, I.kiymik_mesh(), ISI, 30, 0.50, func(i: int, u: float) -> Array:
		var el = u * 0.50 - T[i][1]
		if el <= 0.0 or el > 0.20:
			return [Transform3D(Basis.from_scale(Vector3.ONE * 0.0001), ag[0]), 0.5, 0.0]
		var k = pow(el / 0.20, 1.8)
		var of: Vector3 = _yon(ag[1], UP) * Vector3(T[i][0].x, T[i][0].z, T[i][0].y)
		of = of.rotated((ag[1] as Vector3).normalized(), k * 1.5)
		var y = (-of).normalized()
		return [Transform3D(_yon(y, UP) * Basis.from_scale(Vector3(0.030, 0.16, 0.030) * T[i][2]), (ag[0] as Vector3) + of * (1.0 - k)), 0.75, 1.0])
	pj.after(0.5, func():
		if not pj.live(c):
			return
		var from = pj.hand_pos(c, true)
		var d = pj.aim_at(c, tt, from)
		_fujizuho(pj, ag[0], d, 28.0)
		Combat.hit_zone(c, from - UP * 1.1, d, 28.0, 10.0, 2.5, pj.inf(c, "jugo_top_kol", 2.6, {"knock": 18.0, "kind": "heavy", "hitstop": 0.1}))
		bosal(c.global_position, 0.6)
		pj.shake(0.8))
	Sfx.play("boom", c.global_position, 1.0)


static func _fujizuho(pj, from: Vector3, d: Vector3, L: float) -> void:
	var dd = d.normalized()
	var B = _yon(dd, UP)
	var par = [[0.85, 1.0, [KARA[1], JUG[1], ISI[1]], 1.0], [0.48, 1.0, ISI, 1.0], [0.24, 0.96, [ISI[1], ISI[2], Color("FFF8EA")], 1.0]]
	for q in par:
		var j = jet(1.0, 1.0, q[2])
		I.koy(pj, j, from)
		j.global_basis = B * Basis.from_scale(Vector3(q[0], L * q[1], q[0]))
		j.set_instance_shader_parameter("uz", 5.0)
		j.set_instance_shader_parameter("bas", 0.0)
		I.git(j, "bas", 0.02, 1.1, 0.11)
		I.git(j, "guc", 1.6, 0.0, 0.26, 0.24)
		var kj := [j]
		var sc0: Vector3 = Vector3(q[0], L * q[1], q[0])
		j.create_tween().tween_method(func(u: float):
			var x = VFX.canli(kj)
			if x != null:
				var g = 0.75 + 0.45 * smoothstep(0.0, 0.25, u) - 0.75 * smoothstep(0.45, 1.0, u)
				x.global_basis = B * Basis.from_scale(Vector3(sc0.x * g, sc0.y, sc0.z * g)), 0.0, 1.0, 0.52)
		I.sil(j, 0.54)
	var V = LazyFx.g("IntonV2")
	var u = B.x
	var v = B.z
	for k in 5:   # yol boyunca kopuk basınç yayları
		var m = from + dd * (1.0 + k * 5.6)
		var a0 = k * 2.1
		pj.after(k * 0.025, func():
			V.yay(pj, 0.34, 0.16, HAVA if k % 2 else ISI, func(): return m, u, v, func(t: float):
				return [lerpf(0.5, 1.9 + 0.2 * k, 1.0 - pow(1.0 - t, 2.5)), a0, a0 + 2.0 + t, 1.0 - smoothstep(0.3, 1.0, t)]))
	var g0 = pj.gp(from)
	if from.y - g0.y < 2.6:
		LazyFx.g("InuzukaV2").oluk(pj, pj.gp(from + dd * 2.0), pj.gp(from + dd * (L - 2.0)), 0.75, 0.12, 4.0, 0.16)
		for k in 9:
			var p = pj.gp(from + dd * (1.5 + k * 3.0))
			for sg in [-1.0, 1.0]:
				Y._toz(pj, p + UP * 0.25, 1.1, 0.7, u * sg * 1.8 + UP * 0.3, Y.YER, 0.55)
	pj.after(0.12, func():
		var e = from + dd * L
		carp(pj, e, dd, 2.0)
		var g = pj.gp(e)
		if e.y - g.y < 3.0:
			catlak(pj, g, 4.0, 4.0)
			Y._tas(pj, g, 12, 8.0, 0.2))


# ================================================================== 134 Jet Booster Jump
static func jugo_kanat(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 26.0)
	pj.busy(c, 0.8)
	c.set_meta("inis_sade", Time.get_ticks_msec() + 1100)
	var cw = weakref(c)
	var f0: Vector3 = c.face_dir()
	var iz = [null, null, null, null]
	sirt(pj, c, 0.80, 4, func(_el):
		var q = cw.get_ref()
		return -(q.face_dir()) if q != null else -f0, func(el): return 1.0 - 0.85 * smoothstep(0.56, 0.62, el), iz)
	omuz(pj, c, 0.80, 1.1)
	kasil(c.global_position, 1.1)
	bosal(c.global_position, 0.9)
	Sfx.play("wind", c.global_position, 1.0)
	var ar = {"RightUpperArm": Vector3(-0.42, -0.62, -0.66), "RightLowerArm": Vector3(-0.18, -0.50, -0.85), "LeftUpperArm": Vector3(0.42, -0.62, -0.66), "LeftLowerArm": Vector3(0.18, -0.50, -0.85)}
	if tt == null:
		return
	var uc = {"LeftUpperLeg": Vector3(0.10, -0.75, -0.65), "LeftLowerLeg": Vector3(0.05, -0.55, -0.83), "LeftFoot": Vector3(0.05, -0.85, -0.5), "RightUpperLeg": Vector3(-0.10, -0.60, -0.80), "RightLowerLeg": Vector3(-0.05, -0.40, -0.92), "RightFoot": Vector3(-0.05, -0.8, -0.6)}
	poz(pj, c, 0.95, 0.6, [K(0.0, 0.7, 0, 24, G_R, G_L, LG.LOW), K(0.10, 0.2, 0, 62, ar, {}, uc), K(0.50, 0.15, 0, 66, ar, {}, uc), K(0.62, 0.95, 18, 48, {"RightUpperArm": Vector3(-0.2, -0.85, 0.5), "RightLowerArm": Vector3(0.0, -0.95, 0.3)}, C_L, LG.LOW), K(0.95, 0.25, 0, 5, G_R, G_L, LG.FIGHT)])
	var d = pj._jump_at(c, tt, 3.0, 22.0)
	# dört memeden paralel jet izleri
	for k in 4:
		var H = []
		var bas = Combat.saat_ms()
		I.serit(pj, 1.05, [0.20, 0.20, 0.11, 0.11][k], ISI if k < 2 else HAVA, func(_u: float) -> Array:
			var now = (Combat.saat_ms() - bas) / 1000.0
			if iz[k] != null and now < 0.60 and now > 0.10:
				if H.is_empty() or (H[-1][1] as Vector3).distance_to(iz[k]) > 0.12:
					H.append([now, iz[k]])
			while not H.is_empty() and now - H[0][0] > 0.42:
				H.pop_front()
			return H.map(func(q): return q[1]), {"sa": func(u: float, s: float): return s * (1.0 - smoothstep(0.80, 1.0, u)), "incel": 0.5})
	var g0 = pj.gp(c.global_position)
	for q in 4:
		Y._toz(pj, g0 + UP * 0.2, 1.0, 0.6, -d * (1.5 + q * 0.8) + d.cross(UP) * (q - 1.5) * 0.7 + UP * 0.2, Y.YER, 0.6)
	pj.after(0.6, func():
		if pj.live(c):
			var g = pj.gp(c.global_position)
			catlak(pj, g, 2.6, 3.0, 0.6)
			Y._tas(pj, g, 9, 6.5, 0.15)
			for q in 7:
				var a = q * TAU / 7.0
				Y._toz(pj, g + UP * 0.2, 1.0, 0.6, Vector3(cos(a), 0.1, sin(a)) * 2.4, Y.YER, 0.6)
			var hs = pj.hit(c, c.global_position + UP, 3.0, pj.inf(c, "jugo_kanat", 1.8, {"knock": 16.0, "launch": 5.0, "kind": "heavy"}))
			if not hs.is_empty():
				carp(pj, c.global_position + UP + d * 0.8, d, 1.1)
			Sfx.play("boom", g, 1.2))


# ================================================================== 135 Senninka
static func jugo_ofke(pj, c: Node3D, _t: Node3D) -> void:
	var is_p = c is Player
	var in1 = (is_p and Buffs.has("jugo_senninka")) or (not is_p and c.get("buffs") != null and c.buffs.has("jugo_senninka"))
	var stage = 2 if in1 else 1
	pj.busy(c, 0.9)
	var key = "jugo_senninka" if stage == 1 else "jugo_senninka2"
	var DUR: float = LazyFx.g("Modes").mode_s(key)
	var snap: Dictionary = LazyFx.g("Modes").fx_begin(c)
	var p0 = pj.gp(c.global_position)
	var kc := [c]
	kasil(c.global_position, 0.7)
	pj.after(0.30, func(): bosal(p0, 0.6))
	catlak(pj, p0, 1.8 + stage * 0.8, 3.0, 0.8)
	for q in 6:
		var a = q * TAU / 6.0
		Y._toz(pj, p0 + UP * 0.2, 0.9, 0.7, Vector3(cos(a), 0.1, sin(a)) * (1.6 + stage * 0.4), Y.YER, 0.6)
	var fxn: Array = LazyFx.g("Modes").fx_new(c, snap)
	var undo := func():
		if stage == 1 and is_instance_valid(c) and is_p and Buffs.has("jugo_senninka2"):
			return   # 2. aşamaya geçildi: beden onun
		LazyFx.g("Modes").fx_kill(fxn)
	var mods = {"melee": 1.35, "speed": 1.12, "armor": 0.8} if stage == 1 else {"melee": 1.7, "speed": 1.25, "armor": 0.65}
	if is_p:
		Buffs.remove("jugo_senninka")
		Buffs.add(key, DUR, mods.merged({"_name": "Senninka %d. aşama" % stage, "_desc": "doğa enerjisiyle dönüşmüş beden; öldürme nöbetleri gelebilir"}))
	elif c.has_method("add_buff"):
		c.add_buff(key, DUR, mods)
	LazyFx.g("ModlarV3").izle(pj, c, key, "ju1" if stage == 1 else "jug", "jug", DUR)   # görünüş 2026-12-31: 1. aşama sağ kol, 2. aşama bütün gövde (Blender)
	Combat.popup_text(c.global_position + UP * 2.6, "Senninka %d" % stage, ISI[1])
	# öldürme nöbetleri: ara ara kontrol gider, en yakındakine saldırırsın
	LazyFx.g("Modes").watch(c, key, DUR, 3.0, func(_i):
		if not pj.live(c) or randf() > (0.12 if stage == 1 else 0.25):
			return
		var near: Node3D = null
		var bd = 9.0
		for f in pj.get_tree().get_nodes_in_group("fighters"):
			if f == c or f.is_dead() or f is TailedBeast:
				continue
			var dd = f.global_position.distance_to(c.global_position)
			if dd < bd:
				bd = dd
				near = f
		Combat.popup_text(c.global_position + UP * 2.8, "Öldürme dürtüsü!", Color(0.9, 0.25, 0.15))
		c.set_meta("jugo_nobet", Time.get_ticks_msec())   # plaka yarıkları kızarır
		kasil(c.global_position, 0.8)
		if is_p:
			c.input_locked = 1.6
		if near:
			var to = pj.gp(near.global_position - (near.global_position - c.global_position).normalized() * 1.0)
			var tw = c.create_tween()
			tw.tween_property(c, "global_position", to, 0.25)
			tw.tween_callback(func():
				if pj.live(near) and pj.live(c):
					poz(pj, c, 0.45, 0.10, [K(0.0, 0.6, -55, 20, C_R, V_L, LG.SHIFT), K(0.10, 0.5, 55, 34, V_R, C_L, LG.PIVOT), K(0.28, 0.5, 50, 30, V_R, C_L, LG.PIVOT), K(0.45, 0.2, 0, 5, G_R, G_L, LG.FIGHT)])
					near.take_hit(pj.inf(c, "jugo_ofke", 0.9, {"knock": 12.0, "kind": "heavy", "melee": true, "attacker": c}))
					carp(pj, near.global_position + UP * 1.1, _duz(near.global_position - c.global_position), 0.95)), undo)
	pj.shake(0.8)
	Sfx.play("roar", c.global_position, 0.7)


## Senninka bedeni: yanağa tırmanan koyu desen, sertleşen çene ve omuz plakaları. Süreyi biçimin kendi durumu belirler
static func _beden(pj, c: Node3D, DUR: float, stage: int, anahtar := "") -> void:
	var key = anahtar if anahtar != "" else ("jugo_senninka" if stage == 1 else "jugo_senninka2")
	var kc := [c]
	var t0 = Combat.saat_ms()
	var acik = func() -> bool:
		var cc = VFX.canli(kc)
		if cc == null or not pj.live(cc):
			return false
		if (Combat.saat_ms() - t0) < 300:
			return true
		return Buffs.has(key) if cc is Player else (cc.get("buffs") != null and cc.buffs.has(key))
	# [kemik, plaka eni, boy, kaydırma(yan, yukarı, arka), dış yön(yan, yukarı, arka), uç yön, gecikme]; yan: +1 = o parçanın tarafı
	var L = [["RightUpperArm", 0.27, 0.25, Vector3(0.02, 0.045, 0.0), Vector3(0.55, 1.0, 0.0), Vector3(0.9, -0.55, 0.0), 0.10], ["RightUpperArm", 0.23, 0.22, Vector3(0.0, 0.055, 0.075), Vector3(0.4, 0.9, 0.8), Vector3(0.7, -0.4, 0.75), 0.14],
		["RightUpperArm", 0.21, 0.19, Vector3(0.01, 0.045, -0.075), Vector3(0.4, 0.9, -0.8), Vector3(0.8, -0.6, -0.5), 0.17], ["RightUpperArm", 0.18, 0.21, Vector3(0.05, 0.10, 0.03), Vector3(-0.2, 1.0, 0.1), Vector3(0.75, 0.75, 0.35), 0.20]]
	var sl = [["LeftUpperArm", 0.20, 0.19, Vector3(0.02, 0.045, 0.0), Vector3(0.55, 1.0, 0.0), Vector3(0.9, -0.55, 0.0), 0.45]]
	if stage == 2:
		sl.append_array([["LeftUpperArm", 0.22, 0.22, Vector3(0.0, 0.055, 0.075), Vector3(0.4, 0.9, 0.8), Vector3(0.7, -0.4, 0.75), 0.48], ["LeftUpperArm", 0.18, 0.21, Vector3(0.05, 0.10, 0.03), Vector3(-0.2, 1.0, 0.1), Vector3(0.75, 0.75, 0.35), 0.52]])
	L.append_array(sl)
	for q in L:
		_kabuk(pj, kc, acik, q, DUR, (1.35 if stage == 2 else 1.12))
	# çene çizgisi: sağda iki, solda bir kısa plaka (2. aşamada iki yanda da)
	for q in [[-1.0, 0.0, 0.18], [-1.0, 1.0, 0.24], [1.0, 0.0, 0.5]] + ([[1.0, 1.0, 0.55]] if stage == 2 else []):
		_cene(pj, kc, acik, q, DUR)
	# desen
	var ms = ShaderMaterial.new()
	ms.shader = I.cached("jug_desen_sh", func():
		var s = Shader.new()
		s.code = Game.sh(DESEN_SH)
		return s)
	for i in 3:
		ms.set_shader_parameter("c%d" % i, JUG[i])
	ms.set_shader_parameter("evre", float(stage))
	var sil = Y._kat(c, ms)
	var mdl = c.get("model")
	if mdl == null or mdl.get("skel") == null:
		sil.call()
		return
	var sk: Skeleton3D = mdl.skel
	var ks := [sk]
	var KB = {"kafa": "Head", "gogus": "UpperChest", "kol": "RightUpperArm", "onkol": "RightLowerArm"}
	var bit := [-1.0]
	var dugum = Node.new()
	mdl.add_child(dugum)
	var kd := [dugum]
	var tw = Game.safe_loops(dugum.create_tween())
	tw.tween_callback(func():
		var s = VFX.canli(ks)
		if s == null:
			return
		var el = (Combat.saat_ms() - t0) / 1000.0
		var fb: Basis = mdl.global_basis.orthonormalized()
		for a in KB:
			var i = s.find_bone(KB[a])
			var g: Transform3D = s.global_transform * s.get_bone_global_pose(i)
			g.basis = g.basis.orthonormalized()
			if a == "kafa" or a == "gogus":   # yan ekseni karakterin sağı olsun: x- = sağ
				var y: Vector3 = g.basis.y
				var cc = VFX.canli(kc)
				var f: Vector3 = cc.face_dir() if cc != null else fb.z
				var kf: Vector3 = g.basis.z if absf(g.basis.z.dot(f)) > absf(g.basis.x.dot(f)) else g.basis.x
				if kf.dot(f) < 0.0:
					kf = -kf
				g.basis = Basis(y.cross(kf).normalized(), y, kf)
			ms.set_shader_parameter(a, g.affine_inverse())
		if bit[0] < 0.0 and not acik.call():
			bit[0] = el
		var kp = 1.0 if bit[0] < 0.0 else 1.0 - (el - bit[0]) / 0.5
		ms.set_shader_parameter("bas", smoothstep(0.15, 0.95, el))
		ms.set_shader_parameter("kap", clampf(kp, 0.0, 1.0))
		if kp <= 0.0:
			sil.call()
			var dd = VFX.canli(kd)
			if dd != null:
				dd.queue_free())
	tw.tween_interval(1.0 / 60.0)


static func _surekli(pj, kc: Array, bone: String, n: Node3D, acik: Callable, fn: Callable) -> void:
	var cc = VFX.canli(kc)
	var ba = pj.bone_attach(cc, bone) if cc != null else null
	if ba == null:
		n.queue_free()
		return
	ba.add_child(n)
	var kb := [ba]
	var kn := [n]
	var t0 = Combat.saat_ms()
	var bit := [-1.0]
	var nob := [0]
	var tw = Game.safe_loops(n.create_tween())
	tw.tween_callback(func():
		var b = VFX.canli(kb)
		var x = VFX.canli(kn)
		var c = VFX.canli(kc)
		if b == null or x == null or c == null:
			return
		var el = (Combat.saat_ms() - t0) / 1000.0
		if bit[0] < 0.0 and not acik.call():
			bit[0] = el
			x.set_instance_shader_parameter("isi", 0.0)
		var kp = 1.0 if bit[0] < 0.0 else 1.0 - (el - bit[0]) / 0.45   # sönüşte eklem çizgisi geri gelir
		if kp <= 0.0:
			b.queue_free()
			return
		var nb = int(c.get_meta("jugo_nobet", 0))
		if nb != nob[0] and nb > 0:
			nob[0] = nb
			isit(x, 0.0, 1.2)
		x.global_transform = fn.call(b.global_transform, el, kp, c))
	tw.tween_interval(1.0 / 60.0)


static func _kabuk(pj, kc: Array, acik: Callable, q: Array, _DUR: float, s: float) -> void:
	var n = I.mi(plaka(0.52, 0.17, 0.30), et(2.0, 2.6, 0.5))
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	var sg = 1.0 if String(q[0]).begins_with("Right") else -1.0
	var kol := [Vector3.ZERO]
	_surekli(pj, kc, q[0], n, acik, func(b: Transform3D, el: float, kp: float, c) -> Transform3D:
		var y: Vector3 = b.basis.y.normalized()
		kol[0] = y if kol[0] == Vector3.ZERO else (kol[0] as Vector3).lerp(y, 0.2).normalized()   # ağır plaka geriden gelir
		var f: Vector3 = c.face_dir()
		var x = f.cross(UP) * sg
		var gv: Vector3 = (UP * 1.0).lerp(-(kol[0] as Vector3), 0.35).normalized()
		var cv = func(v: Vector3) -> Vector3: return x * v.x + gv * v.y - f * v.z
		var u = clampf((el - q[6]) / 0.22, 0.0, 1.0)
		var bu = (1.0 + 1.9 * pow(u - 1.0, 3.0) + 0.9 * pow(u - 1.0, 2.0)) * kp
		var uc = ((cv.call(q[5]) as Vector3).normalized() + (kol[0] as Vector3) * 0.45).normalized()
		return Transform3D(_yon(uc, cv.call(q[4])) * Basis.from_scale(Vector3(q[1], q[2], q[1]) * s * maxf(0.01, bu)), b.origin + cv.call(q[3]) * s))
	isit(n, q[6] + 0.05, 0.5)


static func _cene(pj, kc: Array, acik: Callable, q: Array, _DUR: float) -> void:
	var n = I.mi(plaka(0.40, 0.14, 0.18), et(2.0, 2.4, 0.62))
	_surekli(pj, kc, "Head", n, acik, func(b: Transform3D, el: float, kp: float, c) -> Transform3D:
		var y: Vector3 = b.basis.y.normalized()
		var f0: Vector3 = c.face_dir()
		var x = f0.cross(y).normalized()   # sağ
		var f = y.cross(x).normalized()
		if f.dot(f0) < 0.0:
			f = -f
		var yn = x * -q[0]
		var u = clampf((el - q[2]) / 0.2, 0.0, 1.0) * kp
		var o = b.origin + yn * (0.082 - 0.012 * q[1]) + y * (0.030 - 0.022 * q[1]) + f * (-0.005 + 0.030 * q[1])
		var uc = (f * 0.95 - y * 0.42 - yn * 0.42).normalized()
		return Transform3D(_yon(uc, yn - y * 0.3) * Basis.from_scale(Vector3(0.060, 0.085, 0.045) * maxf(0.01, u)), o))
	isit(n, q[2] + 0.05, 0.4)
