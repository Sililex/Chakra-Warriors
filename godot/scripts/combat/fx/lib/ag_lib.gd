class_name AgLib
## Örümcek ağı: kalın ana ipler + aralarında sarkan ince bağlar (ağ düzlemi yerel XY, ön yüz +Z). Açılma, kubbe, ayak altında sarkma,
## gövdeye sarılma ve çözülme gölgelendiricide. Küçük toprak modelleri (örümcek, kapan kapağı, taş kelepçe) plan/blender/kukla/hako.py'den.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const Y = preload("res://scripts/combat/fx/yang_v2.gd")
const UP := Vector3.UP
const PAL := [Color("523F38"), Color("B58C63"), Color("F5EAD1")]

const SH := """
shader_type spatial;
render_mode diffuse_lambert_wrap, specular_disabled, cull_disabled, shadows_disabled;
uniform vec3 c0 : source_color;
uniform vec3 c1 : source_color;
uniform vec3 c2 : source_color;
uniform float ip = 0.020;
instance uniform float acil = 1.0;
instance uniform float kabar = 0.0;
instance uniform float sar = 0.0;
instance uniform vec3 govde = vec3(0.34, 0.95, 0.27);
instance uniform float coz = 0.0;
instance uniform float nabiz = -1.0;
instance uniform vec4 a0 = vec4(0.0);
instance uniform vec4 a1 = vec4(0.0);
instance uniform vec4 a2 = vec4(0.0);
varying vec3 vb;
varying vec3 vn;
float h1(float x) { uint krm_h = floatBitsToUint(x) * 1597334677u; krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
vec3 bas_(vec3 p, vec4 a) {
	if (a.z < 0.001) { return p; }
	vec2 d = p.xy - a.xy;
	float g = exp(-dot(d, d) / (a.w * a.w));
	p.z -= a.z * g;
	p.xy -= d * 0.30 * g;
	return p;
}
void vertex() {
	float r = UV.x;
	vec3 p = VERTEX;
	float o = clamp(acil * 1.4 - r * 0.4, 0.0, 1.0);
	p.xy *= o;
	p.z += (1.0 - o) * 0.30 * sin(UV2.x * 37.7 + r * 5.0) * r;
	p.z += kabar * (1.0 - r * r * r);
	p = bas_(bas_(bas_(p, a0), a1), a2);
	float s = clamp(sar * 1.7 - r * 0.7, 0.0, 1.0);
	if (s > 0.0) {
		s = s * s * (3.0 - 2.0 * s);
		float an = clamp(p.x / govde.x, -2.9, 2.9);
		float y = govde.y * clamp(p.y / (govde.y * 1.25), -1.0, 1.0);
		float yy = y / govde.y;
		float da = 1.0 - 0.50 * smoothstep(0.45, 1.0, yy) - 0.42 * smoothstep(0.15, 1.0, -yy) + 0.05 * sin(UV2.x * 25.1);
		vec3 q = vec3(sin(an) * govde.x * da, y, (cos(an) * da - 1.0) * govde.z);
		p = mix(p, q, s);
		p.y -= coz * coz * 0.7;
	}
	float uz = distance((MODEL_MATRIX * vec4(p, 1.0)).xyz, CAMERA_POSITION_WORLD);
	float k = ip * (UV.y < 0.5 ? mix(1.35, 0.80, r) : 0.52);
	k = max(k, uz * 0.00085);
	VERTEX = p + NORMAL * k;
	vb = vec3(r, UV.y, UV2.y);
	vn = NORMAL;
}
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	{ hd_k *= ((coz > 0.001) ? hd_ken((h1(floor(vb.z * 211.0) + floor(vb.x * 9.0))) - (coz * 1.05)) : 1.0); }
	float t = 0.5 + 0.5 * dot(normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz), normalize(vec3(0.3, 0.8, 0.4)));
	vec3 c = mix(c1, c2, smoothstep(0.15, 0.62, t));
	c = mix(c, c0, smoothstep(0.28, 0.02, t) * 0.8);
	c = mix(c, c1, vb.y * 0.18);
	float n = nabiz < 0.0 ? 0.0 : hd_sm(0.12, 0.0, abs(vb.x - nabiz));
	ALBEDO = c * 0.82;
	EMISSION = c * 0.20 + c2 * n * 0.7;
	ROUGHNESS = 1.0;
	if (hd_k < 0.5) { discard; }
}
"""

const TOP_SH := """
shader_type spatial;
render_mode diffuse_lambert_wrap, specular_disabled, cull_disabled;
instance uniform vec3 toprak = vec3(0.17, 0.09, 0.04);
instance uniform float enerji = 0.0;
instance uniform float coz = 0.0;
uniform vec3 e1 : source_color = vec3(1.0, 0.78, 0.38);
varying vec3 vp;
float h2(vec2 p) { uvec2 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float n2(vec2 p) { vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(h2(i), h2(i + vec2(1.0, 0.0)), f.x), mix(h2(i + vec2(0.0, 1.0)), h2(i + vec2(1.0, 1.0)), f.x), f.y); }
void vertex() { vp = VERTEX; }
float ke_ad(float ke_a, float ke_b) {
	float ke_d = ke_b - ke_a;
	return clamp(ke_d / max(fwidth(ke_d), 0.00001) + 0.5, 0.0, 1.0);
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float g = n2(vp.xz * 7.0 + vp.y * 5.0) * 0.6 + n2(vp.xy * 17.0 + vp.z * 9.0) * 0.4;
	float t = COLOR.r + (g - 0.5) * 0.35;
	vec3 c = mix(toprak * 0.34, toprak * 0.95, smoothstep(0.05, 0.50, t));
	c = mix(c, min(toprak * 1.75 + 0.03, vec3(0.72)), smoothstep(0.55, 0.95, t));
	float dam = hd_sm(0.035, 0.0, abs(n2(vp.xy * 4.0 + vp.z * 3.0) - 0.5)) + ke_ad(0.5, COLOR.a);
	ALBEDO = c;
	EMISSION = e1 * enerji * dam * 1.3;
	ROUGHNESS = 1.0;
	{ hd_k *= ((coz > 0.001) ? hd_ken((g) - (coz * 1.05)) : 1.0); }
	if (hd_k < 0.5) { discard; }
}
"""

const ORUM_SH := """
shader_type spatial;
render_mode diffuse_lambert_wrap, specular_disabled;
uniform vec3 c0 : source_color;
uniform vec3 c1 : source_color;
uniform vec3 c2 : source_color;
uniform vec3 mor : source_color = vec3(0.66, 0.30, 0.86);
varying vec4 cs;
varying float mr;
varying vec3 vp;
void vertex() {
	cs = INSTANCE_CUSTOM;
	vp = VERTEX;
	mr = COLOR.a;
	if (COLOR.g > 0.01) {
		float id = floor(COLOR.g * 8.0 + 0.03);
		float f = cs.x + (floor(id * 0.5) + mod(id, 2.0)) * 3.14159;
		float b = COLOR.b;
		VERTEX.z += sin(f) * 0.13 * b * cs.y;
		VERTEX.y += max(0.0, cos(f)) * 0.12 * smoothstep(0.3, 1.0, b) * cs.y;
	}
}
float ke_ad(float ke_a, float ke_b) {
	float ke_d = ke_b - ke_a;
	return clamp(ke_d / max(fwidth(ke_d), 0.00001) + 0.5, 0.0, 1.0);
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
uint hd_u(vec3 hd_vp) { uvec3 hd_vq = floatBitsToUint(hd_vp + vec3(0.5)); uint hd_vh = (hd_vq.x * 1597334677u) ^ ((hd_vq.y ^ (hd_vq.y >> 15u)) * 3812015801u) ^ ((hd_vq.z ^ (hd_vq.z >> 13u)) * 2798796415u); hd_vh = (hd_vh ^ (hd_vh >> 15u)) * 2246822519u; hd_vh = (hd_vh ^ (hd_vh >> 13u)) * 3266489917u; return hd_vh ^ (hd_vh >> 16u); }
float hd_c(vec3 hd_vi) { return float(hd_u(hd_vi) >> 8u) / 16777216.0; }
float hd_g(vec3 hd_vp) { vec3 hd_vi = floor(hd_vp), hd_vf = hd_vp - hd_vi; hd_vf = hd_vf * hd_vf * (3.0 - 2.0 * hd_vf); return clamp((mix(mix(mix(hd_c(hd_vi), hd_c(hd_vi + vec3(1.0, 0.0, 0.0)), hd_vf.x), mix(hd_c(hd_vi + vec3(0.0, 1.0, 0.0)), hd_c(hd_vi + vec3(1.0, 1.0, 0.0)), hd_vf.x), hd_vf.y), mix(mix(hd_c(hd_vi + vec3(0.0, 0.0, 1.0)), hd_c(hd_vi + vec3(1.0, 0.0, 1.0)), hd_vf.x), mix(hd_c(hd_vi + vec3(0.0, 1.0, 1.0)), hd_c(hd_vi + vec3(1.0, 1.0, 1.0)), hd_vf.x), hd_vf.y), hd_vf.z) - 0.5) * 1.5 + 0.5, 0.0, 1.0); }
float hd_e3(vec3 hd_vp) { return hd_g(hd_vp) * 0.68 + hd_g(hd_vp * 2.3 + vec3(7.0)) * 0.32; }
float hd_e2(vec2 hd_vp) { return hd_e3(vec3(hd_vp, 0.37)); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float t = COLOR.r;
	vec3 c = mix(mix(c0 * 0.55, c1 * 0.75, smoothstep(0.05, 0.55, t)), c2 * 0.85, smoothstep(0.62, 0.98, t));
	float l = smoothstep(0.35, 0.65, mr) * hd_sm(0.075, 0.045, length(vec2(vp.x, vp.z - 0.17))) * ke_ad(-0.5, cs.z);   // cs.z -1: zehir beneği olmayan sıradan örümcek
	ALBEDO = mix(c, mor, l);
	EMISSION = mor * l * cs.z * 2.2;
	ROUGHNESS = 1.0;
	{ hd_k *= (hd_ken((hd_e3(vp * 33.0)) - (cs.w))); }
	if (hd_k < 0.5) { discard; }
}
"""


static func _boya(ad: String, kod: String, pal: Array, kw := {}) -> ShaderMaterial:
	return I.cached("agm_%s_%s" % [ad, pal[1].to_html()], func():
		var m = Y._mal(kod, "ag_" + ad, pal)
		for q in kw:
			m.set_shader_parameter(q, kw[q])
		return m)


## Ağ örgüsü: R yarıçap, kol ana ip sayısı, halka bağ sırası
static func ag_mesh(R: float, kol := 13, halka := 7, tohum := 3) -> ArrayMesh:
	return I.cached("agmesh_%.2f_%d_%d_%d" % [R, kol, halka, tohum], func():
		var rng := RandomNumberGenerator.new()
		rng.seed = tohum
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var ip := func(P: Array, tur: float, aci: float) -> void:
			var no := rng.randf()
			var n := P.size()
			for i in n - 1:
				var kose := []
				for w in [i, i + 1]:
					var d: Vector3 = (P[mini(w + 1, n - 1)] - P[maxi(w - 1, 0)]).normalized()
					var sd := d.cross(Vector3.BACK).normalized()
					var h := []
					for q in 5:
						var a: float = q * TAU / 4.0
						h.append([P[w], sd * cos(a) + Vector3.BACK * sin(a)])
					kose.append(h)
				for q in 4:
					for z in [kose[0][q], kose[1][q + 1], kose[1][q], kose[0][q], kose[0][q + 1], kose[1][q + 1]]:
						st.set_normal(z[1])
						st.set_uv(Vector2((z[0] as Vector3).length() / R, tur))
						st.set_uv2(Vector2(aci, no))
						st.add_vertex(z[0])
		var A := []
		for i in kol:
			A.append((i + rng.randf_range(-0.22, 0.22)) * TAU / kol)
		for i in kol:
			var P := []
			for k in 11:
				P.append(Vector3(cos(A[i]), sin(A[i]), 0) * R * k / 10.0)
			ip.call(P, 0.0, A[i] / TAU)
			for uc in [-1.0, 1.0]:   # ana ipin ucu iki tutunma lifine ayrılır
				var o: Vector3 = P[8]
				var a2: float = A[i] + uc * 0.10
				ip.call([o, o.lerp(Vector3(cos(a2), sin(a2), 0) * R, 0.5), Vector3(cos(a2), sin(a2), 0) * R], 1.0, A[i] / TAU)
		for j in halka:
			var rj := 0.13 + 0.70 * pow((j + 0.4) / halka, 1.05)
			for i in kol:
				if rng.randf() < 0.07:
					continue
				var b: float = A[(i + 1) % kol] + (TAU if i == kol - 1 else 0.0)
				var ra := rj * rng.randf_range(0.95, 1.05)
				var rb := rj * rng.randf_range(0.95, 1.05)
				var p := Vector3(cos(A[i]), sin(A[i]), 0) * ra * R
				var q2 := Vector3(cos(b), sin(b), 0) * rb * R
				var P := []
				for k in 6:
					var s := k / 5.0
					P.append(p.lerp(q2, s) * (1.0 - 0.13 * 4.0 * s * (1.0 - s)))
				ip.call(P, 1.0, A[i] / TAU)
		return st.commit())


static func ag(R: float, kol := 13, halka := 7, tohum := 3, pal := PAL) -> MeshInstance3D:
	var n = I.mi(ag_mesh(R, kol, halka, tohum), _boya("ag", SH, pal))
	n.extra_cull_margin = R
	return n


## Kişiye sarılan ağ: temas yüzünden arkaya katlanır, sure sonunda lifler tek tek kopup kayar
static func sarili(pj, h: Node3D, yon: Vector3, sure: float, tohum := 5, pal := PAL) -> MeshInstance3D:
	var bs: float = pj.body_scale(h)
	var w = ag(1.35 * bs, 15, 10, tohum, pal)
	I.koy(pj, w, h.global_position + UP * 0.92 * bs)
	yon.y = 0.0
	if yon.length() < 0.05:
		yon = Vector3.FORWARD
	yon = yon.normalized()
	var g := Vector3(0.33, 0.88, 0.27) * bs
	w.set_instance_shader_parameter("govde", g)
	var kw := [w]
	var kh := [h]
	var yb := Basis.looking_at(yon, UP)
	pj.every(sure + 0.5, 1.0 / 60.0, func(_i, _k):
		var x = VFX.canli(kw)
		var y = VFX.canli(kh)
		if x != null and y != null:
			x.global_transform = Transform3D(yb, y.global_position + UP * 0.92 * bs - yon * g.z))
	I.git(w, "sar", 0.0, 1.0, 0.24).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	I.git(w, "nabiz", 0.0, 1.2, 0.35, 0.10)
	I.git(w, "coz", 0.0, 1.0, 0.45, sure)
	I.sil(w, sure + 0.5)
	return w


## Yere serili ağ: dış ipler toprağa çakılı, orta hafif havada; basan ayakların altında sarkar
static func yerde(pj, at: Vector3, R: float, sure: float, ac := 0.30, tohum := 7, pal := PAL, yuk := 0.26) -> MeshInstance3D:
	var w = ag(R, 15, 9, tohum, pal)
	I.koy(pj, w, at + UP * 0.05)
	w.global_basis = Basis(Vector3.RIGHT, -PI * 0.5)
	var g: Vector3 = Vector3(at.x, 0, at.z)
	var gx: float = Game.jutsu_floor_at(at + Vector3.RIGHT * R * 0.7).y - Game.jutsu_floor_at(at - Vector3.RIGHT * R * 0.7).y
	var gz: float = Game.jutsu_floor_at(at + Vector3.BACK * R * 0.7).y - Game.jutsu_floor_at(at - Vector3.BACK * R * 0.7).y
	var nr := Vector3(-gx / (1.4 * R), 1.0, -gz / (1.4 * R)).normalized()
	w.global_basis = Basis(Quaternion(UP, nr)) * w.global_basis
	I.git(w, "acil", 0.0, 1.0, ac).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	I.git(w, "kabar", 0.75, yuk, 0.22, ac * 0.8).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	I.git(w, "nabiz", 0.0, 1.2, 0.45, ac)
	I.git(w, "coz", 0.0, 1.0, 0.7, sure)
	I.sil(w, sure + 0.75)
	return w


## Ağa basan en çok üç kişinin altını sarkıtır
static func bastir(w: MeshInstance3D, L: Array, R: float) -> void:
	var ters := w.global_transform.affine_inverse()
	for q in 3:
		var v := Vector4.ZERO
		if q < L.size() and is_instance_valid(L[q]):
			var p: Vector3 = ters * (L[q] as Node3D).global_position
			var r := Vector2(p.x, p.y).length()
			if r < R and absf(p.z) < 1.2:
				v = Vector4(p.x, p.y, 0.24 * (1.0 - pow(r / R, 3.0)), 0.75)
		var es = w.get_meta("a%d" % q, Vector4.ZERO)
		es = (es as Vector4).lerp(v, 0.25) if v.w > 0.0 and (es as Vector4).w > 0.0 else (v if v.w > 0.0 else Vector4(es.x, es.y, es.z * 0.8, maxf(es.w, 0.1)))
		w.set_meta("a%d" % q, es)
		w.set_instance_shader_parameter("a%d" % q, es)


## Tek ipek tel; ger(el) 0 sarkık .. 1 gergin, uz(el) 0..1 uzanma
static func tel(pj, a: Callable, b: Callable, sure: float, kw := {}) -> MeshInstance3D:
	var ger: Callable = kw.get("ger", func(_e): return 1.0)
	var uz: Callable = kw.get("uz", func(e): return clampf(e / 0.10, 0.0, 1.0))
	var sark: float = kw.get("sark", 0.22)
	var f := randf() * 9.0
	return I.serit(pj, sure, float(kw.get("en", 0.050)), kw.get("pal", PAL), func(u: float) -> Array:
		var el := u * sure
		var A: Vector3 = a.call()
		var B: Vector3 = b.call()
		var L := A.distance_to(B)
		var k: float = uz.call(el)
		if L < 0.05 or k < 0.02:
			return []
		var g: float = ger.call(el)
		var yn := (B - A).cross(UP)
		yn = yn.normalized() if yn.length() > 0.01 else Vector3.RIGHT
		var o := []
		for i in 21:
			var s := i / 20.0 * k
			var bow := 4.0 * s * (1.0 - s)
			o.append(A.lerp(B, s) + Vector3.DOWN * L * sark * bow * (1.0 - g) + yn * bow * (0.020 * g * sin(el * 85.0 + s * 12.0 + f) + 0.10 * (1.0 - g) * sin(el * 9.0 + s * 8.0 + f)))
		return o, {"incel": 0.25, "sa": kw.get("sa", func(u: float, _s): return smoothstep(1.0, 0.90, u))})


## ad: kapan, kelepce (toprak rengi bulunduğu yerden)
static func toprak(ad: String, p: Vector3) -> MeshInstance3D:
	var n := MeshInstance3D.new()
	n.mesh = _model(ad)
	n.material_override = _boya("top", TOP_SH, PAL)
	var c: Color = preload("res://scripts/combat/fx/lib/doton_lib.gd").pal(p)["body"].srgb_to_linear()
	n.set_instance_shader_parameter("toprak", Vector3(c.r, c.g, c.b))
	return n


static func _model(ad: String) -> Mesh:
	return I.cached("orum_" + ad, func():
		var n: Node = (load("res://assets/fx_bl/kukla/orumcek.glb") as PackedScene).instantiate()
		var g: MeshInstance3D = n.find_child(ad, true, false)
		var q: Mesh = g.mesh
		n.free()
		return q)


## Örümcek sürüsü: fn(i, el) -> [Transform3D, adım açısı, yürüme gücü, mor ışık, dağılma] ya da null
static func orumcekler(pj, n: int, sure: float, fn: Callable, pal := PAL) -> MultiMeshInstance3D:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.mesh = _model("orumcek")
	mm.instance_count = n
	var x := MultiMeshInstance3D.new()
	x.multimesh = mm
	x.material_override = _boya("orum", ORUM_SH, pal)
	x.extra_cull_margin = 30.0
	pj.get_tree().current_scene.add_child(x)
	x.global_transform = Transform3D.IDENTITY
	var g := func(u: float):
		for i in n:
			var r = fn.call(i, u * sure)
			if r == null:
				mm.set_instance_transform(i, Transform3D(Basis.IDENTITY.scaled(Vector3.ONE * 0.0001), Vector3(0, -500, 0)))
				continue
			mm.set_instance_transform(i, r[0])
			mm.set_instance_custom_data(i, Color(r[1], r[2], r[3], r[4]))
	g.call(0.0)
	var tw := x.create_tween()
	tw.tween_method(g, 0.0, 1.0, sure)
	tw.tween_callback(x.queue_free)
	return x
