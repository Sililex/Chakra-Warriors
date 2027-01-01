class_name HyugaV2
## Hyūga (klan 096-103). Oynanış sayıları eskisiyle aynı. Ortak kalite: iki parmak ucunda kısa mavi akış, avuç tabanında ince hilal.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const Y = preload("res://scripts/combat/fx/yang_v2.gd")
const S = preload("res://scripts/combat/samehada_anim.gd")
const F = preload("res://scripts/combat/style_legs.gd")
const UP := Vector3.UP
const HY := [Color("657293"), Color("B9DCF2"), Color("F2FBFF")]
const AK := [Color("B9DCF2"), Color("F2FBFF"), Color("FFFFFF")]
const R_V := {"RightUpperArm": Vector3(-0.20, -0.20, 0.96), "RightLowerArm": Vector3(0.10, 0.10, 0.99)}
const L_V := {"LeftUpperArm": Vector3(0.20, -0.20, 0.96), "LeftLowerArm": Vector3(-0.10, 0.10, 0.99)}
const R_G := {"RightUpperArm": Vector3(-0.26, -0.90, -0.34), "RightLowerArm": Vector3(0.10, 0.22, 0.97)}
const L_G := {"LeftUpperArm": Vector3(0.26, -0.90, -0.34), "LeftLowerArm": Vector3(-0.10, 0.22, 0.97)}

const ALAN_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
""" + I.RENK + """
uniform float mod_ = 0.0;
uniform float yr = 5.0;
instance uniform float bas = 0.0;
instance uniform float fade = 1.0;
instance uniform float esik = 0.0;
instance uniform float yuk = 0.0;
varying vec2 pk;
""" + I.GUR + """
void vertex() { pk = UV; }
void fragment() {
	float a = pk.x * 8.0;
	float s = mod(floor(a), 8.0);
	float f = fract(a);
	float r = pk.y;
	float w = r * yr * 0.7854;
	float kn = min(f, 1.0 - f) * w;
	vec3 np = vec3(cos(pk.x * TAU), sin(pk.x * TAU), 0.0) * r * yr;
	float n = ivn(np * 2.2) * 0.6 + ivn(np * 7.0) * 0.4;
	float k = 0.0;
	float dol = 0.0;
	if (mod_ < 1.5) {
		float bos = 0.10 + 0.05 * yr * 0.2;
		float ic = smoothstep(bos, bos + 0.03, kn);
		float kenar = (1.0 - smoothstep(0.012, 0.045, abs(kn - bos - 0.05))) * step(0.30, r) * step(r, 0.96) * step(bos * 0.7, kn);
		float dis = (1.0 - smoothstep(0.006, 0.013, abs(r - 0.955) * 1.0)) * ic;
		float gov = ic * smoothstep(0.30, 0.31, r) * smoothstep(0.96, 0.95, r);
		float cz = 0.0;
		float hl = 0.0;
		for (int i = 0; i < 3; i++) {
			float rr = 0.50 + float(i) * 0.145;
			float bit = mod(floor(s / exp2(float(i))), 2.0);
			float yar = smoothstep(0.30, 0.285, abs(f - 0.5));
			float orta = bit > 0.5 ? 1.0 : smoothstep(0.045, 0.06, abs(f - 0.5));
			float ds = abs(r - rr) + (n - 0.5) * 0.012;
			cz = max(cz, (1.0 - smoothstep(0.010, 0.016, ds)) * yar * orta);
			hl = max(hl, (1.0 - smoothstep(0.012, 0.050, ds)) * yar * orta);
		}
		float sira = mod(s * 3.0, 8.0);
		float yan = smoothstep(sira - 0.2, sira + 0.6, esik * 8.0);
		float ag = smoothstep(-0.2, 0.9, dot(vec2(cos(pk.x * TAU), sin(pk.x * TAU)), vec2(yuk, 0.0)));
		k = max(cz, max(kenar * 0.85, dis));
		float dk = smoothstep(0.30, 0.96, r);
		dol = gov * (mod_ < 0.5 ? (0.22 + yan * 0.26 + ag * 0.16) : 0.10 + ag * 0.12) * (0.35 + dk * 0.9) * (0.6 + n * 0.7);
		dol = max(dol, hl * (0.30 + 0.50 * yan));
		float ac = smoothstep(bas + 0.02, bas - 0.10, r + (n - 0.5) * 0.10);
		float ton = clamp(yan * 0.65 + ag * 0.35 + n * 0.25, 0.0, 1.0);
		vec3 mv = mix(c0 * vec3(0.30, 0.52, 0.95), c0 * vec3(0.62, 1.05, 1.75), clamp(n * 0.7 + yan * 0.5, 0.0, 1.0));
		mv = mix(mv, c1, hl * (0.35 + 0.45 * yan));
		ALBEDO = mix(mv, mix(c1, c2 * 1.35, ton), k);
		ALPHA = clamp(max(k * (0.62 + 0.38 * yan), dol), 0.0, 1.0) * ac * smoothstep(n * 0.8, n * 0.8 + 0.25, fade * 1.1);
	} else {
		float cz = ivn(vec3(np.xy * 0.7, r * yr * 9.0));
		float bnt = smoothstep(0.0, 0.20, (r - 0.55) / 0.45) * smoothstep(1.0, 0.72, r);
		float ck = smoothstep(0.42, 0.75, cz) * bnt;
		ALBEDO = mix(c0, c1, smoothstep(0.55, 0.9, cz));
		ALPHA = ck * 0.75 * smoothstep(0.0, 0.3, fade - n * 0.5) * smoothstep(bas + 0.02, bas - 0.05, pk.x);
	}
}
"""

const KABUK_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
""" + I.RENK + """
uniform float mod_ = 0.0;
instance uniform float bas = 1.0;
instance uniform float kuy = 0.0;
instance uniform float fade = 1.0;
instance uniform float don = 0.0;
varying vec3 lp;
""" + I.GUR + """
void vertex() { lp = VERTEX; }
void fragment() {
	float fr = 1.0 - abs(dot(normalize(NORMAL), VIEW));
	if (mod_ < 0.5) {
		float a = don + lp.y * 1.9;
		vec2 q = mat2(vec2(cos(a), -sin(a)), vec2(sin(a), cos(a))) * normalize(lp.xz + vec2(0.0001));
		float n = ivn(vec3(q * 1.1, lp.y * 9.0)) * 0.55 + ivn(vec3(q * 2.2, lp.y * 27.0 + 5.0)) * 0.45;
		float mr = abs(q.x) + (n - 0.5) * 0.010;
		float mer = smoothstep(0.990, 0.9975, mr) + smoothstep(0.955, 0.990, mr) * 0.35;
		float iz = smoothstep(0.44, 0.66, n);
		float goz = smoothstep(0.965, 0.93, lp.y);
		float kg = smoothstep(0.93, 0.90, abs(lp.y - 0.94) * 14.0) * 0.8;
		float tel = smoothstep(0.62, 0.70, n);
		float al = 0.14 + fr * fr * 0.40 + iz * 0.34 + tel * 0.40 + mer * 0.6 + kg;
		vec3 col = mix(c0 * vec3(0.45, 0.72, 1.25), c1 * vec3(0.72, 0.92, 1.05), clamp(fr * 0.6 + iz * 0.75 + lp.y * 0.25, 0.0, 1.0));
		col = mix(col, c2 * 1.2, clamp(mer + kg + tel, 0.0, 1.0));
		float dg = smoothstep(n * 0.75, n * 0.75 + 0.2, fade * 1.05);
		ALBEDO = col;
		ALPHA = clamp(al, 0.0, 0.92) * goz * smoothstep(0.0, 0.12, lp.y) * dg * smoothstep(lp.y - 0.05, lp.y + 0.1, bas * 1.15);
	} else if (mod_ > 1.5) {
		float n = ivn(vec3(lp.x * 26.0, lp.y * 3.0 - TIME * 9.0, lp.z * 26.0)) * 0.6 + ivn(vec3(lp.x * 60.0, lp.y * 6.0 - TIME * 14.0, lp.z * 60.0)) * 0.4;
		float kn = 1.0 - fr;
		float u = UV.x;
		float yirt = n + (0.35 - kn) * 0.5 + u * u * 0.45;
		float oz = smoothstep(0.55, 0.95, kn) * (1.0 - u * 0.8);
		ALBEDO = mix(mix(c0 * vec3(0.7, 0.95, 1.4), c1, smoothstep(0.15, 0.55, kn + n * 0.3)), c2 * 1.35, clamp(oz + smoothstep(0.66, 0.8, n) * 0.6, 0.0, 1.0));
		ALPHA = smoothstep(0.02, 0.35, kn) * smoothstep(0.74, 0.50, yirt) * smoothstep(u - 0.08, u + 0.02, bas * 1.1) * smoothstep(kuy - 0.02, kuy + 0.20, u + 0.02) * 0.95;
	} else {
		float a = UV.x * TAU;
		vec2 q = vec2(cos(a), sin(a));
		float n = ivn(vec3(q * 5.0, UV.y * 1.4 - TIME * 2.2)) * 0.6 + ivn(vec3(q * 14.0, UV.y * 2.6 - TIME * 3.4)) * 0.4;
		float dis = 0.80 + 0.20 * ivn(vec3(q * 2.6, 3.0));
		float on = smoothstep(0.0, 0.10, bas * dis - UV.y);
		float ark = smoothstep(kuy - 0.05, kuy + 0.28, UV.y + (n - 0.5) * 0.4);
		float uc = smoothstep(0.22, 0.02, bas * dis - UV.y) * on;
		float iz = smoothstep(0.42, 0.72, n);
		ALBEDO = mix(mix(c0, c1, iz), c2 * 1.15, clamp(uc + smoothstep(0.7, 0.85, n), 0.0, 1.0));
		ALPHA = clamp(0.10 + iz * 0.5 + uc * 0.7 + fr * 0.2, 0.0, 0.95) * on * ark * fade * smoothstep(0.02, 0.16, UV.y);
	}
}
"""

const EL_SH := """
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_opaque, shadows_disabled;
""" + I.RENK + """
instance uniform float fade = 1.0;
instance uniform float bas = 1.0;
instance uniform float ters = 0.0;
varying vec3 lp;
""" + I.GUR + """
void vertex() { lp = VERTEX; }
void fragment() {
	float fr = 1.0 - clamp(dot(normalize(NORMAL), VIEW), 0.0, 1.0);
	float n = ivn(lp * 26.0);
	if (n * 0.8 > fade * 1.05 - 0.05) { discard; }
	float u = ters > 0.5 ? 1.0 - lp.y : lp.y;
	if (u + (n - 0.5) * 0.16 > bas * 1.2) { discard; }
	vec3 vn = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	float is = clamp(dot(vn, normalize(vec3(0.3, 0.8, 0.4))) * 0.5 + 0.5, 0.0, 1.0);
	vec3 col = mix(c0, c1, smoothstep(0.25, 0.65, is + (n - 0.5) * 0.2));
	ALBEDO = mix(col, c2, smoothstep(0.55, 0.85, fr) * 0.8 + smoothstep(0.75, 0.95, is) * 0.6);
}
"""


static func mal(kod: String, ad: String, pal: Array, m := 0.0) -> ShaderMaterial:
	return I.cached("hyu_%s_%s_%s" % [ad, m, pal[1].to_html()], func():
		var x = Y._mal(kod, "hyu_" + ad, pal)
		if kod.contains("mod_"):
			x.set_shader_parameter("mod_", m)
		return x)


# ------------------------------------------------------------------ parçalar
## Zemine oturan kutupsal örtü (UV.x açı, UV.y yarıçap)
static func yer_mesh(pj, m: Vector3, r: float, r0 := 0.0, dy := 0.05) -> ArrayMesh:
	var st = SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var A = 56
	var R = 6
	for j in R + 1:
		for i in A + 1:
			var u = float(i) / A
			var v = lerpf(r0, 1.0, float(j) / R)
			var p = m + Vector3(cos(u * TAU), 0, sin(u * TAU)) * r * v
			p = Vector3(p.x, Game.jutsu_floor_at(p).y + dy, p.z)
			st.set_uv(Vector2(u, v))
			st.set_normal(UP)
			st.add_vertex(p - m)
	for j in R:
		for i in A:
			var a = j * (A + 1) + i
			for q in [a, a + 1, a + A + 1, a + 1, a + A + 2, a + A + 1]:
				st.add_index(q)
	return st.commit()


static func alan(pj, m: Vector3, r: float, dur: float, tur := 0.0) -> MeshInstance3D:
	var mt = Y._mal(ALAN_SH, "hyu_alan", HY)
	mt.set_shader_parameter("mod_", tur)
	mt.set_shader_parameter("yr", r)
	mt.render_priority = -1
	var n = I.mi(yer_mesh(pj, m, r, 0.25), mt)
	I.koy(pj, n, m)
	n.set_instance_shader_parameter("bas", 0.0)
	I.git(n, "bas", 0.0, 1.15, 0.24)
	I.git(n, "fade", 1.0, 0.0, 0.45, dur)
	I.sil(n, dur + 0.5)
	return n


static func canak(pj, p: Vector3, yon: Vector3, r: float, sn: float, acik := 0.75) -> void:   # içi boş açılan çanak
	var ms = I.cached("hyu_canak%.2f" % acik, func():
		var st = SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for j in 11:
			for i in 41:
				var v = j / 10.0
				var a = TAU * i / 40.0
				st.set_uv(Vector2(i / 40.0, v))
				var rr = sin(v * PI * 0.5 * acik * 1.25)
				st.set_normal(Vector3(cos(a), sin(a), 0.4).normalized())
				st.add_vertex(Vector3(cos(a) * rr, sin(a) * rr, -(1.0 - cos(v * PI * 0.5 * acik * 1.25)) * 0.9))
		for j in 10:
			for i in 40:
				var a = j * 41 + i
				for q in [a, a + 1, a + 41, a + 1, a + 42, a + 41]:
					st.add_index(q)
		return st.commit())
	var n = I.mi(ms, mal(KABUK_SH, "kabuk", HY, 1.0))
	I.koy(pj, n, p)
	n.global_basis = Basis.looking_at(yon, UP if absf(yon.y) < 0.95 else Vector3.RIGHT).scaled(Vector3.ONE * r)
	I.git(n, "bas", 0.1, 1.05, sn * 0.35)
	I.git(n, "kuy", 0.0, 1.35, sn * 0.75, sn * 0.25)
	var tw = n.create_tween()
	tw.tween_property(n, "scale", Vector3.ONE * r * 1.35, sn).from(Vector3.ONE * r * 0.6).set_trans(Tween.TRANS_QUART).set_ease(Tween.EASE_OUT)
	I.sil(n, sn + 0.05)


## El (+Y parmak yönü, 1 birim ≈ bilek→orta parmak ucu); kapali = yumruk
static func el_mesh(kapali := false) -> ArrayMesh:
	return I.cached("hyu_el%s" % kapali, func():
		var st = SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var ek = func(m: ArrayMesh): st.append_from(m, 0, Transform3D.IDENTITY)
		ek.call(I.boru([Vector3(0, -0.02, 0), Vector3(0, 0.16, 0), Vector3(0, 0.36, 0), Vector3(0, 0.50, 0)], [0.15, 0.20, 0.235, 0.20], 12, 0.42))
		for k in 4:
			var x = -0.165 + k * 0.11
			var L = [0.34, 0.44, 0.47, 0.40][k]
			if kapali:
				ek.call(I.boru([Vector3(x, 0.46, 0), Vector3(x, 0.60, 0.05), Vector3(x, 0.58, 0.20), Vector3(x * 0.95, 0.42, 0.21), Vector3(x * 0.92, 0.36, 0.12)], [0.062, 0.070, 0.066, 0.060, 0.045], 8))
			else:
				ek.call(I.boru([Vector3(x, 0.46, 0), Vector3(x * 1.08, 0.46 + L * 0.5, -0.012), Vector3(x * 1.12, 0.46 + L, 0.012)], [0.058, 0.052, 0.036], 8))
		if kapali:
			ek.call(I.boru([Vector3(-0.17, 0.16, 0.04), Vector3(-0.24, 0.32, 0.16), Vector3(-0.08, 0.42, 0.27)], [0.075, 0.066, 0.048], 8))
		else:
			ek.call(I.boru([Vector3(-0.15, 0.12, 0.02), Vector3(-0.27, 0.28, 0.06), Vector3(-0.26, 0.45, 0.07)], [0.075, 0.062, 0.040], 8))
		return st.commit())


static func hayalet_el(pj, p: Vector3, yon: Vector3, sag: bool, sn: float) -> void:   # avuç içi yöne dönük, parmaklar yukarı
	var n = I.mi(el_mesh(), mal(EL_SH, "el", HY))
	I.koy(pj, n, p)
	var z = yon.normalized()
	var x = UP.cross(z).normalized()
	n.global_basis = Basis(x, z.cross(x), z).scaled(Vector3(0.20 * (1.0 if sag else -1.0), 0.20, 0.20)) if sag else Basis(-x, z.cross(x), z).scaled(Vector3.ONE * 0.20)
	I.git(n, "fade", 0.85, 0.0, sn)
	n.create_tween().tween_property(n, "global_position", p + z * 0.10, sn)
	I.sil(n, sn + 0.02)


## İki parmak ucunda kısa mavi akış
static func parmak(pj, c: Node3D, dur: float) -> void:
	var kc := [c]
	for sd in ["Right", "Left"]:
		for q in 2:
			I.serit(pj, dur, 0.050, AK, func(u: float) -> Array:
				var cc = VFX.canli(kc)
				if cc == null:
					return []
				var e = I.kemik(cc, sd + "LowerArm", 0.6)
				var b = I.kemik(cc, sd + "Hand", 0.6)
				var d = (b - e).normalized()
				var x = d.cross(UP).normalized()
				var y = d.cross(x)
				var o = []
				for i in 9:
					var s = i / 8.0
					var a = s * 5.0 + u * dur * 16.0 + q * PI
					var r = lerpf(0.055, 0.004, s * s)
					o.append(b + d * lerpf(-0.10, 0.19, s) + x * (cos(a) * r + (0.012 if q else -0.012)) + y * sin(a) * r)
				return o, {"sa": func(u: float, s: float): return minf(1.0, u * 9.0) * (1.0 - smoothstep(0.85, 1.0, u)) * s})


static func byaku(c: Node3D, dur: float) -> void:   # _byakugan_on'un el efekti
	parmak(PathJutsu.get_pinst(), c, minf(dur, 6.0))


## Avuç tabanında hilal: bilek dönüşüyle bir karede tam boy, sonrakinden önce söner
static func hilal(pj, c: Node3D, sag: bool, r := 0.15, sn := 0.13) -> void:
	var V = LazyFx.g("IntonV2")
	var kc := [c]
	var d: Vector3 = c.face_dir()
	var x = d.cross(UP).normalized()
	var ad = "RightHand" if sag else "LeftHand"
	var y0 = 1.0 if sag else -1.0
	var p0 = I.kemik(c, ad, 0.7)
	V.yay(pj, sn * 1.25, 0.10, AK, func():
		var cc = VFX.canli(kc)
		return I.kemik(cc, ad, 0.7) + d * 0.08 if cc != null else p0, x, UP, func(u: float):
			var a = -1.7 + u * 0.7 * y0
			return [r * (1.0 + u * 0.35), a - 1.45, a + 1.45, (1.0 - u) * (1.0 if u < 0.25 else 0.7)])


static func nok(pj, p: Vector3, d: Vector3, s := 1.0) -> void:   # dokunuş: küçük ışık noktası + ince tık çizgisi
	I.nokta(pj, p, 0.085 * s, AK, 0.01, 0.03, 0.10)
	LazyFx.g("IntonV2").ciz(pj, p - d * 0.02, p - d * 0.17 * s + UP * randf_range(-0.05, 0.05), 0.12, 0.022, HY)


const KEM := [["UpperChest", 0.72, 0.13], ["Chest", 0.62, 0.13], ["Spine", 0.54, 0.12], ["Hips", 0.48, 0.13], ["LeftUpperArm", 0.7, 0.06], ["RightUpperArm", 0.7, 0.06],
	["LeftLowerArm", 0.6, 0.045], ["RightLowerArm", 0.6, 0.045], ["LeftUpperLeg", 0.4, 0.08], ["RightUpperLeg", 0.4, 0.08], ["LeftLowerLeg", 0.25, 0.055], ["RightLowerLeg", 0.25, 0.055]]


## Kapanan tenketsular: bedende tek tek yanan boncuklar. D["n"] = açık sayı; D["bit"] = süre sonu
static func tenketsu(pj, v: Node3D, n: int, dur: float, hepsi := false) -> Dictionary:
	var D := {"n": n if hepsi else 0, "bit": false}
	if v == null or not is_instance_valid(v):
		return D
	var kv := [v]
	var fd: Vector3 = v.face_dir() if v.has_method("face_dir") else Vector3.FORWARD
	var B = Basis.looking_at(fd, UP)
	var T = []
	for i in n:
		var k = KEM[(i * 7) % KEM.size()]
		var a = i * 2.39996
		T.append([k, Vector3(cos(a) * k[2], fmod(i * 0.37, 1.0) * 0.16 - 0.08, sin(a) * k[2]), randf()])
	var son = [0]
	I.suru(pj, I.cached("hyu_boncuk", func():
		var s = SphereMesh.new()
		s.radius = 0.018
		s.height = 0.036
		s.radial_segments = 8
		s.rings = 4
		return s), AK, n, dur, func(i: int, u: float) -> Array:
			var x = VFX.canli(kv)
			if x == null or i >= D["n"]:
				return [Transform3D(Basis.from_scale(Vector3.ONE * 0.001), Vector3.ZERO), 0.0, 0.0]
			var q = T[i]
			var e = u * dur
			var sn = 1.0 - smoothstep(0.9, 1.0, u)
			var p = I.kemik(x, q[0][0], q[0][1]) + B * q[1]
			var s = (0.75 + 0.35 * sin(e * 3.0 + q[2] * TAU)) * sn + (1.6 if D["bit"] else 0.0) * sn
			return [Transform3D(Basis.from_scale(Vector3.ONE * maxf(s, 0.01)), p), 0.9, sn])
	return D


static func kapa(pj, v: Node3D, dur: float) -> void:   # seal_points'in görünüşü
	tenketsu(pj, v, 14, dur, true)


## Avuç serisi: T zamanları; kalça ayaklar arasında gidip gelir, dirsek yakın
static func seri(c: Node3D, T: Array, egim: Callable, son := 0.25) -> void:
	var o = Y._ov(c)
	if o == null:
		return
	o.fist = {"Right": -1.0, "Left": -1.0}
	var K = [S._k(0.0, 0.42, 0, 5, Vector3(0, 0, 1), S._a(R_G, L_G), F.LOW)]
	for i in T.size():
		var sg = i % 2 == 0
		K.append(S._k(T[i], 0.40, 26.0 if sg else -26.0, egim.call(i), Vector3(0, 0, 1), S._a(R_V if sg else R_G, L_G if sg else L_V), F.PIVOT if sg else F.PIVOT_L))
	var L = float(T[-1]) + son
	K.append(S._k(L, 0.30, 0, 4, Vector3(0, 0, 1), S._a(R_G, L_G), F.FIGHT))
	o.play_keys({"len": L, "hit": T[0], "keys": K}, 1.0)
	var ko := [o]
	PathJutsu.get_pinst().after(L + 0.05, func():
		if ko[0] != null and is_instance_valid(c):
			ko[0].stop_keys()
			ko[0].fist = {})


static func tik(p: Vector3, g := 1.0) -> void:   # kuru avuç + ince tık
	Sfx.play("th_palm", p, 1.15 * g)
	Sfx.play("blade", p, 2.4, 0.12)


static func _halka(pj, m: Vector3, r0: float, r1: float, sn: float, en: float) -> void:   # eşitsiz tek dış halka
	var f = randf() * TAU
	I.serit(pj, sn, en, HY, func(u: float) -> Array:
		var r = lerpf(r0, r1, 1.0 - pow(1.0 - u, 3.0))
		var o = []
		for i in 57:
			var a = TAU * i / 56.0
			var p = m + Vector3(cos(a), 0, sin(a)) * r * (1.0 + 0.025 * sin(a * 3.0 + f))
			p.y = Game.jutsu_floor_at(p).y + 0.10
			o.append(p)
		return o, {"incel": 0.0, "sa": func(u: float, s: float): return (0.55 + 0.45 * sin(s * TAU * 2.0 + f)) * (1.0 - smoothstep(0.45, 1.0, u))})


# ================================================================== 097 Hakkeshō Kaiten
static func kaiten(j, c: Node3D, _t: Node3D) -> void:
	var pj = PathJutsu.get_pinst()
	var m = j._mult(c)
	var R = 3.2
	var g0: Vector3 = pj.gp(c.global_position)
	var kc := [c]
	var o = Y._ov(c)
	if o != null:   # kollar iki yana; bir ayak pivot, öbürü çevresinde kayar
		var RO = {"RightUpperArm": Vector3(-0.97, 0.12, 0.2), "RightLowerArm": Vector3(-0.95, 0.15, 0.25)}
		var LO = {"LeftUpperArm": Vector3(0.97, 0.12, 0.2), "LeftLowerArm": Vector3(0.95, 0.15, 0.25)}
		var RI = {"RightUpperArm": Vector3(-0.35, -0.85, 0.35), "RightLowerArm": Vector3(0.1, 0.3, 0.95)}
		var LI = {"LeftUpperArm": Vector3(0.35, -0.85, 0.35), "LeftLowerArm": Vector3(-0.1, 0.3, 0.95)}
		o.fist = {"Right": -1.0, "Left": -1.0}
		var ks = [S._k(0.0, 0.35, 0, 4, Vector3(0, 0, 1), S._a(RI, LI), F.FIGHT), S._k(0.1, 0.45, 0, 2, Vector3(0, 0, 1), S._a(RO, LO), F.LOW)]
		for k in 4:
			ks.append(S._k(0.35 + k * 0.22, 0.45 if k % 2 else 0.38, 0, 2, Vector3(0, 0, 1), S._a(RO, LO), F.PIVOT if k % 2 == 0 else F.LOW))
		ks.append(S._k(1.35, 0.35, 0, 4, Vector3(0, 0, 1), S._a(RI, LI), F.FIGHT))
		o.play_keys({"len": 1.35, "hit": 0.1, "keys": ks}, 1.0)
		pj.after(1.4, func():
			if is_instance_valid(c) and o != null:
				o.fist = {})
	var f0 = float(c.get("facing")) if c.get("facing") != null else 0.0
	j._ticks(44, 0.025, func(i):
		var cc = VFX.canli(kc)
		if cc != null and cc.get("facing") != null:
			cc.facing = f0 + TAU * 3.0 * float(i + 1) / 44.0
			if cc.get("model") and not cc is Player:
				cc.model.rotation.y = cc.facing)
	# iki el iki ayrı meridyen çizer; kapanınca kubbe olur
	for q in 2:
		I.serit(pj, 0.42, 0.13, AK, func(u: float) -> Array:
			var cc = VFX.canli(kc)
			if cc == null:
				return []
			var e = u * 0.42
			var k = smoothstep(0.0, 0.22, e)
			var out = []
			for i in 25:
				var s = i / 24.0 * minf(1.0, e / 0.16)
				var a = f0 + q * PI + e * 14.0 - s * 2.2
				var el = lerpf(0.10, 1.35, s)
				var r = lerpf(0.75, R, k)
				out.append(cc.global_position + Vector3(cos(a) * cos(el) * r, 0.15 + sin(el) * r * 0.86, sin(a) * cos(el) * r))
			return out, {"sa": func(u: float, _s: float): return 1.0 - smoothstep(0.6, 1.0, u)})
	var km = I.cached("hyu_kubbe", func():
		var s = SphereMesh.new()
		s.radius = 1.0
		s.height = 1.0
		s.is_hemisphere = true
		s.radial_segments = 48
		s.rings = 20
		return s)
	var dome = I.mi(km, mal(KABUK_SH, "kabuk", HY, 0.0))
	I.koy(pj, dome, c.global_position)
	dome.scale = Vector3.ONE * 0.6
	I.git(dome, "bas", 0.0, 1.0, 0.16, 0.05)
	I.git(dome, "don", 0.0, TAU * 3.4, 1.4)
	I.git(dome, "fade", 1.0, 0.0, 0.22, 1.12)
	var tw = dome.create_tween()
	tw.tween_property(dome, "scale", Vector3(R, R * 0.86, R), 0.17).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_interval(0.92)
	tw.tween_property(dome, "scale", Vector3(R * 1.14, R * 0.70, R * 1.14), 0.24)
	I.sil(dome, 1.42)
	# tepede ince girdap gözü
	I.serit(pj, 1.45, 0.07, AK, func(u: float) -> Array:
		var cc = VFX.canli(kc)
		if cc == null or u < 0.1:
			return []
		var e = u * 1.45
		var out = []
		for i in 25:
			var s = i / 24.0
			var a = s * 9.0 - e * 15.0
			var r = lerpf(0.95, 0.06, s)
			out.append(cc.global_position + Vector3(cos(a) * r, R * 0.86 * lerpf(0.95, 1.14, s) + smoothstep(0.8, 1.0, u) * 0.4, sin(a) * r))
		return out, {"sa": func(u: float, s: float): return smoothstep(0.1, 0.2, u) * (1.0 - smoothstep(0.82, 1.0, u)) * (0.35 + s * 0.65)})
	# yerde sıyrılan halka + savrulan toz
	var sy = Y._mal(ALAN_SH, "hyu_alan", [Color("3A281C"), Color("6A4A33"), Color("9C7450")])
	sy.set_shader_parameter("mod_", 2.0)
	sy.set_shader_parameter("yr", R * 1.25)
	sy.render_priority = -1
	var iz = I.mi(yer_mesh(pj, g0, R * 1.25, 0.5, 0.03), sy)
	I.koy(pj, iz, g0)
	I.git(iz, "bas", 0.0, 1.05, 0.5)
	I.git(iz, "fade", 1.0, 0.0, 1.5, 4.5)
	I.sil(iz, 6.1)
	var toz = func(n: int, hiz: float):
		var b = randf() * TAU
		for k in n:
			var a = b + TAU * k / n + randf_range(-0.2, 0.2)
			var d = Vector3(cos(a), 0, sin(a))
			Y._toz(pj, pj.gp(c.global_position + d * R * 0.98) + UP * 0.2, randf_range(0.5, 0.9), 0.65, d * hiz * 0.5 + d.cross(UP) * -hiz + UP * 0.25, Y.YER, 0.55)
	toz.call(7, 1.4)
	Y._tas(pj, g0, 10, 5.0, 0.07)
	if c is Player:
		c.combat.invuln = 1.1
		c.combat.action = "cast"
		c.combat.t = -10.0
	Sfx.play("wind", c.global_position, 1.2)
	j._ticks(10, 0.1, func(_i):
		var cc = VFX.canli(kc)
		if cc == null:
			return
		cc.model.rotation.y += 1.4
		if _i % 3 == 0:
			toz.call(4, 1.7)
			Sfx.play("th_palm", cc.global_position, 1.5, 0.4)
		for pr in j.get_tree().get_nodes_in_group("projectiles"):
			if pr.shooter != cc and not pr.dead and pr.global_position.distance_to(cc.global_position + UP) < 4.0:
				# mermiyi geri savur (sahibine döner)
				var out = (pr.global_position - cc.global_position - UP).normalized()
				pr.vel = out * maxf(14.0, pr.vel.length())
				pr.shooter = cc
				pr.homing = null
				var yt = out.cross(UP).normalized()
				LazyFx.g("IntonV2").ciz(pj, pr.global_position - yt * 0.8, pr.global_position + yt * 0.8, 0.2, 0.10, AK, 0.15)
				I.nokta(pj, pr.global_position, 0.28, AK, 0.01, 0.03, 0.12)
		Combat.hit_sphere(cc, cc.global_position + UP, 3.4, {"dmg": 3.0 * m, "knock": 22.0, "launch": 4.0, "kind": "heavy"}), func():
		var cc = VFX.canli(kc)
		if cc is Player:
			cc.combat.action = ""
		if cc != null:
			toz.call(8, 1.0))


# ================================================================== 098 Jūken
static func juken(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 6.0)
	if tt and is_instance_valid(tt):
		c.global_position = pj.gp(tt.global_position - (tt.global_position - c.global_position).normalized() * (tt.radius + 1.0))
		if c is Player:
			c.combat.face_to(tt)
	pj.busy(c, 0.7)
	pj._byakugan_on(c, 1.2)
	seri(c, [0.05, 0.25, 0.45], func(i): return [5.0, 8.0, 12.0][i])
	var kc := [c]
	pj.every(0.6, 0.2, func(i, _k):
		var cc = VFX.canli(kc)
		if cc == null:
			return
		var d: Vector3 = cc.face_dir()
		var p = cc.global_position + UP * 1.1 + d * 1.1
		pj.after(0.05, func():
			var c2 = VFX.canli(kc)
			if c2 != null:
				_parmak_hilal(pj, c2, i % 2 == 0, d))
		for h in pj.hit(cc, p, 1.0, pj.inf(cc, "juken", 0.55, {"knock": 1.0, "kind": "light", "pierce_guard": true})):
			pj.seal_points(h, 1.5 * (i + 1))
			_cokuk(pj, h, cc, 1.35 - i * 0.14)
		tik(p, 1.0 - i * 0.06))


static func _parmak_hilal(pj, c: Node3D, sag: bool, d: Vector3) -> void:   # işaret ve orta parmak arasına gerilen ince hilal
	var kc := [c]
	var sd = "Right" if sag else "Left"
	var x = d.cross(UP).normalized()
	I.serit(pj, 0.26, 0.065, AK, func(u: float) -> Array:
		var cc = VFX.canli(kc)
		if cc == null:
			return []
		var b = I.kemik(cc, sd + "Hand", 0.65)
		var e = I.kemik(cc, sd + "LowerArm", 0.65)
		var f = (b - e).normalized()
		var uc = b + f * 0.18
		var g = 0.075 * minf(1.0, u * 8.0)
		var out = []
		for i in 11:
			var s = i / 10.0 * 2.0 - 1.0
			out.append(uc + x * s * g * 1.6 + UP * s * g + f * (1.0 - s * s) * 0.075 * (1.0 + u))
		return out, {"sa": func(u: float, _s: float): return 1.0 - smoothstep(0.35, 1.0, u)})


static func _cokuk(pj, h: Node3D, c: Node3D, y: float) -> void:   # tende nokta kadar çöküntü: koyu çukur, yarım parlak dudak
	var d = (h.global_position - c.global_position).normalized()
	var x = d.cross(UP).normalized()
	var kh := [h]
	var of = UP * y - d * (h.radius * 0.45 + 0.05) + x * randf_range(-0.08, 0.08)
	var n = I.nokta(pj, h.global_position + of, 0.055, [Color("20263A"), Color("3A4462"), Color("657293")], 0.02, 0.16, 0.2)
	var kn := [n]
	LazyFx.g("IntonV2").yay(pj, 0.40, 0.032, AK, func():
		var hh = VFX.canli(kh)
		var p = (hh.global_position if hh != null else h.global_position) + of
		var nn = VFX.canli(kn)
		if nn != null:
			nn.global_position = p
		return p, x, UP, func(u: float): return [0.065 + 0.05 * u, 0.5, 0.5 + 3.4 * (1.0 - u * 0.4), 1.0 - smoothstep(0.5, 1.0, u)])


# ================================================================== 099 Jūkenhō Ichigekishin
static func jukenho_ichigekishin(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 0.5)
	pj._byakugan_on(c, 0.9)
	pj.anim(c, "crouch", 2.4)
	var col = Color(0.78, 0.9, 1.0)
	for k in ["bind", "mud", "slow", "chilled"]:   # bağı çözer (kanon: bütün beden chakra basıncı)
		if c.get("statuses") != null:
			c.statuses.erase(k)
	if c is Player:
		c.input_locked = 0.0
	var kc := [c]
	var fd: Vector3 = c.face_dir()
	var x = fd.cross(UP).normalized()
	# omuz, sırt, kalça: dokuz ağız (kemik, oran, yön)
	var A = [["RightUpperArm", 0.75, (x + UP * 0.35)], ["LeftUpperArm", 0.75, (-x + UP * 0.35)], ["RightUpperArm", 0.75, (x * 0.6 + UP * 0.9 + fd * 0.3)], ["LeftUpperArm", 0.75, (-x * 0.6 + UP * 0.9 + fd * 0.3)],
		["UpperChest", 0.72, (-fd + UP * 0.45)], ["Chest", 0.62, (-fd + x * 0.5)], ["Chest", 0.62, (-fd - x * 0.5)], ["Hips", 0.48, (x - fd * 0.3 - UP * 0.15)], ["Hips", 0.48, (-x - fd * 0.3 - UP * 0.15)], ["Chest", 0.62, (fd + UP * 0.1)]]
	for k in A.size():   # toplanma: ağızlarda kısa ışıltı
		var q = A[k]
		I.nokta(pj, I.kemik(c, q[0], q[1]) + q[2].normalized() * 0.12, 0.07, AK, 0.10, 0.03, 0.05)
	pj.after(0.16, func():
		var cc = VFX.canli(kc)
		if not pj.live(cc):
			return
		pj.anim(cc, "cast_out", 2.0)
		var cp = cc.global_position + UP * 1.0
		for k in A.size():
			var q = A[k]
			var d: Vector3 = q[2].normalized()
			_puskul(pj, I.kemik(cc, q[0], q[1]) + d * 0.05, d, randf_range(0.95, 1.45), 0.42)
		var g: Vector3 = pj.gp(cc.global_position)
		for k in 6:
			var a = k * TAU / 6.0 + 0.4
			var d = Vector3(cos(a), 0, sin(a))
			Y._toz(pj, g + d * 0.5 + UP * 0.15, 0.6, 0.55, d * 1.6 + UP * 0.2, Y.YER, 0.55)
		# yakındaki mermiler/teknik parçaları basınçla söner
		for n in pj.get_tree().current_scene.get_children():
			if n is Projectile and not n.dead and n.shooter != cc and n.global_position.distance_to(cp) < 3.0:
				n.block()
		for e in pj.enemies_near(cc, cc.global_position, 3.4):
			var v = e.global_position - cc.global_position
			v.y = 0.0
			v = v.normalized() if v.length() > 0.05 else cc.face_dir()
			pj.hit(cc, e.global_position + UP, 0.9, pj.inf(cc, "jukenho_ichigekishin", 0.7, {"knock": 18.0, "launch": 3.0, "kind": "heavy", "dir": v, "hitstop": 0.06}))
			nok(pj, e.global_position + UP * 1.1 - v * 0.2, v, 2.0)
		Combat.popup_text(cc.global_position + UP * 2.6, "Ichigekishin!", col)
		Sfx.play("wind", cc.global_position, 1.3)
		tik(cc.global_position, 0.8)
		pj.shake(0.35))


static func _puskul(pj, p: Vector3, d: Vector3, L: float, sn: float) -> void:   # dar ağızdan açılıp sivrilen kısa püskül
	var ms = I.cached("hyu_puskul", func(): return I.boru([Vector3.ZERO, Vector3(0, 0.16, 0), Vector3(0.02, 0.42, 0), Vector3(-0.01, 0.72, 0), Vector3(0.03, 1.0, 0)], [0.045, 0.110, 0.150, 0.120, 0.030], 16))
	for k in 2:
		var n = I.mi(ms, mal(KABUK_SH, "kabuk", HY, 2.0))
		I.koy(pj, n, p)
		var dd = (d + Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)) * 0.22 * k).normalized()
		n.global_basis = Basis(Quaternion(UP, dd)) * Basis.from_euler(Vector3(0, randf() * TAU, 0)).scaled(Vector3(1.0 - k * 0.45, L * (1.0 - k * 0.25), 1.0 - k * 0.45))
		I.git(n, "bas", 0.0, 1.0, 0.07)
		I.git(n, "kuy", 0.0, 1.05, sn * 0.5, sn * 0.5)
		I.sil(n, sn + 0.02)


# ================================================================== 100 Hyūga Sōke no Juinjutsu
const ALIN_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
instance uniform float kar = 0.0;
instance uniform float fade = 0.0;
instance uniform float vur = 0.0;
varying vec3 lp;
void vertex() { lp = VERTEX; VERTEX.xy *= 1.0 - vur * 0.10; }
void fragment() {
	float d = clamp(length(lp.xy) / 0.105, 0.0, 1.0);
	float k = smoothstep(1.0 - kar * 1.15, 1.18 - kar * 1.15, d);
	vec3 ac = mix(vec3(0.725, 0.863, 0.949), vec3(0.95, 0.985, 1.0), smoothstep(0.5, 0.0, d) + vur);
	ALBEDO = mix(pow(ac, vec3(2.2)), vec3(0.012, 0.016, 0.035), k * 0.95);
	ALPHA = fade;
}
"""


static func hyuga_soke_no_juinjutsu(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 30.0)
	if tt == null or not pj._caged_bird(tt):
		if c is Player:
			Hud.msg("Kafes Kuş Mührü yalnız alnı mühürlü Hyūga yan aile üyelerinde işler.", Color(0.6, 1.0, 0.7))
			c.combat.cooldowns["hyuga_soke_no_juinjutsu"] = 1.0
		return
	pj.busy(c, 0.6)
	var ov = Y._ov(c)
	if ov != null:   # tek el mührü: sağ el göğüs önünde kapanır
		ov.fist = {"Right": 0.7}
		var T = {"RightUpperArm": Vector3(-0.30, -0.62, 0.72), "RightLowerArm": Vector3(0.42, 0.80, 0.42)}
		ov.play_keys({"len": 0.75, "hit": 0.2, "keys": [S._k(0.0, 0.1, 0, 0, Vector3(0, 0, 1), S._a(R_G, L_G), F.FIGHT), S._k(0.18, 0.12, 8, 2, Vector3(0, 0, 1), S._a(T, L_G), F.FIGHT), S._k(0.75, 0.12, 8, 2, Vector3(0, 0, 1), S._a(T, L_G), F.FIGHT)]}, 1.0)
		pj.after(0.8, func():
			if is_instance_valid(c):
				ov.fist = {}
				ov.stop_keys())
	pj.after(0.16, func():
		if is_instance_valid(c):
			var h = pj.hand_pos(c, true)
			for q in 2:
				var a0 = q * PI
				LazyFx.g("IntonV2").yay(pj, 0.26, 0.030, AK, func(): return h, c.face_dir().cross(UP).normalized(), UP, func(u: float): return [lerpf(0.20, 0.05, u), a0, a0 + 2.4 * (1.0 - u * 0.5), 1.0 - smoothstep(0.7, 1.0, u)])
			tik(h, 1.1))
	var alin = null
	var m = tt.get("model")
	if m != null and is_instance_valid(m):
		var fd: Vector3 = tt.face_dir() if tt.has_method("face_dir") else -m.global_transform.basis.z
		alin = I.mi(LazyFx.g("FinalFX0")._cage_mesh(), Y._mal(ALIN_SH, "hyu_alin", HY))
		var ba = pj.bone_attach(tt, "Head")
		if ba:
			var bx = m.skel.global_transform * m.skel.get_bone_global_pose(m.skel.find_bone("Head"))
			ba.add_child(alin)
			alin.transform = bx.affine_inverse() * Transform3D(Basis.looking_at(-fd, UP), bx.origin + UP * 0.12 + fd * 0.135)
		else:
			I.koy(pj, alin, m.global_position + UP * 1.74 + fd * 0.135)
		I.git(alin, "fade", 0.0, 1.0, 0.12)
	Combat.popup_text(tt.global_position + UP * (tt.height + 0.9), "Kafes Kuş Mührü!", Color(0.45, 1.0, 0.6))
	Sfx.play("seal", tt.global_position, 0.9)
	pj.st(tt, "stun", 4.0)
	var kt := [tt]
	var ka := [alin]
	pj.every(4.0, 0.4, func(i, _k):
		var a = VFX.canli(ka)
		var x = VFX.canli(kt)
		if not pj.live(x):
			return
		if x.get("model"):
			x.model.play("hit_head" if i % 2 == 0 else "hit", 0.05, 0.9, true)   # başını tutup kıvranır
		if a != null:   # uçlardan merkeze kararır: her acı dalgası bir adım daha
			I.git(a, "kar", i / 10.0, (i + 1) / 10.0, 0.16)
			I.git(a, "vur", 1.0, 0.0, 0.30)
		x.take_hit(pj.inf(c, "hyuga_soke_no_juinjutsu", 0.3, {"knock": 0.0, "kind": "light", "pierce_guard": true})), func():
		var a = VFX.canli(ka)
		if a != null:
			I.git(a, "fade", 1.0, 0.0, 0.3)
			var kok = a.get_parent() if a.get_parent() is BoneAttachment3D else a
			pj.free_after(0.35, kok))


# ================================================================== 096 / 101 / 102 Hakke
static func juuken_64(pj, c: Node3D, t: Node3D) -> void:
	_hakke(pj, c, t, "juuken_64", 64, 4.5, 8.0, false)


static func _hakke(pj, c: Node3D, t: Node3D, id: String, strikes: int, r: float, seal_dur: float, all_in_circle: bool) -> void:
	var tt = pj.tg(c, t, 9.0)
	if tt == null:
		Hud.msg("Sekiz Trigram: hedef en fazla 9 metrede olmalı", Color(0.8, 0.9, 1))
		return
	var DUR = 0.4 + strikes * 0.012
	var center = pj.gp((c.global_position + tt.global_position) * 0.5)
	pj._byakugan_on(c, 1.0 + strikes * 0.012)
	if c is Player:
		VFX.cinematic(c, 1.5, 0.4)
	c.global_position = pj.gp(tt.global_position - (tt.global_position - c.global_position).normalized() * (tt.radius + 1.0))
	if c is Player:
		c.combat.face_to(tt)
		c.combat.invuln = DUR
	pj.busy(c, DUR)
	var victims = pj.enemies_near(c, center, r) if all_in_circle else [tt]
	if not tt in victims:
		victims.append(tt)
	for v in victims:
		pj.st(v, "stun", DUR)
	var per = maxi(1, strikes / 16)
	var tn = int(strikes / per)
	var dt = (DUR - 0.26) / tn   # seri bütün duruşa yayılır (hedef zaten bu süre boyunca sersem)
	var uzun = strikes >= 100
	var orta = strikes == 64
	var ES = [2, 4, 8, 16, 32, 64]
	var al = alan(pj, center, r * (0.95 if orta else 1.15), DUR + 0.35, 1.0 if strikes == 32 else 0.0)
	var ka := [al]
	var TK = []
	for v in victims:
		TK.append(tenketsu(pj, v, 28 if victims.size() < 4 else 14, minf(seal_dur, 6.0)))
	# 32: ilk vuruş açık bir boşluk bırakır, sonra dirsek yakın kısa yollar; 128: omuz ekseni göğüs-karın arasında gezer
	var Z = []
	if uzun:
		for i in 12:
			Z.append(0.05 + i * (DUR - 0.25) / 12.0)
	elif orta:   # altı eşik: her eşikte kalça öbür ayağa geçer
		for i in 12:
			Z.append(0.04 + i * (DUR - 0.28) / 12.0)
	else:
		Z = [0.02, 0.17, 0.25, 0.33, 0.41, 0.49]
	seri(c, Z, (func(i): return [2.0, 9.0, 17.0, 24.0, 14.0, 5.0][i % 6]) if uzun else (func(i): return 6.0 + i), 0.3)
	var kc := [c]
	var kv = []
	for v in victims:
		kv.append([v])
	pj.every(tn * dt + 0.001, dt, func(i, k):
		var j = i % kv.size()
		var v = VFX.canli(kv[j])
		var cc = VFX.canli(kc)
		if cc == null or not pj.live(v):
			return
		for q in kv.size():
			TK[q]["n"] = int(28 * (float(i + 1) / tn)) if not orta else maxi(1, int(28.0 * ES[mini(5, i * 6 / tn)] / 64.0))
		var a = VFX.canli(ka)
		if a != null and orta:
			var es = mini(5, i * 6 / tn)
			if i == 0 or mini(5, (i - 1) * 6 / tn) != es:
				a.set_instance_shader_parameter("yuk", 1.0 if es % 2 == 0 else -1.0)
				I.git(a, "esik", es / 6.0, (es + 1) / 6.0, 0.08)
		elif a != null and i % 4 == 0:
			a.set_instance_shader_parameter("yuk", 1.0 if (i / 4) % 2 == 0 else -1.0)
			I.git(a, "esik", float(i) / tn, float(i + 4) / tn, 0.1)
		var pt = v.global_position + UP * randf_range(0.7, v.height - 0.2) + Vector3(randf_range(-0.2, 0.2), 0, randf_range(-0.2, 0.2))
		var d = (v.global_position - cc.global_position).normalized()
		var hy = (0.85 + 0.45 * absf(sin(i * 0.55))) if uzun else randf_range(0.85, 1.4)   # parmaklar göğüs ve karın düzlemi arasında geçer
		if i % 2 == 0:
			hilal(pj, cc, (i / 2) % 2 == 0, 0.14, 0.12)
		for w in maxi(1, per / 2):   # tıkın içindeki avuçlar aralığa yayılır
			var np = UP * (hy + randf_range(-0.12, 0.12)) - d * v.radius * 0.55 + d.cross(UP) * randf_range(-0.18, 0.18)
			pj.after(w * dt / maxf(1.0, per / 2), func():
				var vv = VFX.canli(kv[j])
				if vv != null:
					nok(pj, vv.global_position + np, d))
		if not uzun and k > 0.55 and i % 2 == 0:   # son bölüm: iki elin art izleri sırayla
			var sg = (i / 2) % 2 == 0
			hayalet_el(pj, I.kemik(cc, "RightHand" if sg else "LeftHand", 0.65) + d * 0.05 + UP * 0.02, d, sg, 0.30)
		pj.hit(cc, pt, 0.9, pj.inf(cc, id, 1.2 / (strikes / per), {"knock": 0.2, "kind": "light", "hitstop": 0.0}))
		if i % 4 == 0:
			Combat.popup_text(pt + UP * 0.6, "%d" % mini(strikes, (i + 1) * per * 2), Color(0.8, 0.9, 1))
			tik(pt, 1.0 + 0.1 * k), func():
		var cc = VFX.canli(kc)
		if cc == null:
			return
		for q in kv.size():
			var v = VFX.canli(kv[q])
			TK[q]["n"] = 28
			TK[q]["bit"] = true
			pj.after(0.15, func(): TK[q]["bit"] = false)
			if v != null and pj.live(v):
				var d = (v.global_position - cc.global_position).normalized()
				pj.hit(cc, v.global_position + UP, 1.4, pj.inf(cc, id, 0.8, {"knock": 16.0, "launch": 4.0, "kind": "heavy", "hitstop": 0.1}))
				pj.st(v, "sealed", seal_dur)
				Combat.popup_text(v.global_position + UP * (v.height + 1.0), "Chakra noktaları kapandı!", Color(0.55, 0.8, 1.0))
				pj.st(v, "slow", seal_dur * 0.5)   # kanon: tenketsu kapanınca hareket etmek de zorlaşır
				canak(pj, v.global_position + UP * 1.1 - d * 0.1, d, 1.5 if uzun else (0.75 if orta else 0.55), 0.42 if uzun else 0.30)
		hilal(pj, cc, true, 0.34 if uzun else 0.22, 0.2)
		if orta:   # seri sonu tek dış halka
			_halka(pj, center, r * 0.80, r * 1.15, 0.45, 0.16)
		if uzun:   # geniş etki yalnız bu son boşalmada
			_halka(pj, center, r * 0.5, r * 1.25, 0.55, 0.26)
			for k in 9:
				var a = k * TAU / 9.0 + randf() * 0.3
				var d = Vector3(cos(a), 0, sin(a))
				Y._toz(pj, pj.gp(center + d * r * 0.55) + UP * 0.2, 1.0, 0.7, d * 2.4 + UP * 0.3)
		Combat.popup_text(center + UP * 3.2, "%d AVUÇ!" % strikes, Color(0.75, 0.9, 1.0))
		tik(center, 0.7)
		pj.shake(0.6))


static func hakke_sanjuni_sho(pj, c: Node3D, t: Node3D) -> void:
	_hakke(pj, c, t, "hakke_sanjuni_sho", 32, 3.5, 5.0, false)


static func hakke_hyakunijuhachi_sho(pj, c: Node3D, t: Node3D) -> void:
	_hakke(pj, c, t, "hakke_hyakunijuhachi_sho", 128, 7.0, 10.0, true)


# ================================================================== 103 Hakke Hasangeki
const SIRT_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
""" + I.RENK + """
instance uniform float bas = 0.0;
instance uniform float kuy = 0.0;
instance uniform float tohum = 0.0;
varying vec2 uv;
""" + I.GUR + """
void vertex() { uv = UV; }
void fragment() {
	float x = abs(uv.x * 2.0 - 1.0);
	float n = ivn(vec3(uv.x * 22.0, uv.y * 1.2 + tohum, tohum)) * 0.6 + ivn(vec3(uv.x * 55.0, uv.y * 2.4, tohum + 4.0)) * 0.4;
	float ust = 0.62 + 0.38 * ivn(vec3(uv.x * 9.0, tohum, 2.0));
	float tac = smoothstep(ust, ust - 0.10, uv.y);
	float uc = smoothstep(ust - 0.24, ust - 0.05, uv.y) * tac;
	float iz = smoothstep(0.45, 0.72, n);
	float ac = smoothstep(bas, bas - 0.12, x);
	float si = smoothstep(n * 0.8 - 0.05, n * 0.8 + 0.22, 1.05 - kuy * 1.15);
	ALBEDO = mix(mix(c0, c1, iz), c2 * 1.15, clamp(uc + smoothstep(0.72, 0.88, n) * 0.7, 0.0, 1.0));
	ALPHA = clamp(0.14 + iz * 0.42 + uc * 0.65, 0.0, 0.95) * tac * ac * si * smoothstep(1.0, 0.82, x) * smoothstep(0.0, 0.10, uv.y);
}
"""


static func _sirt_mesh() -> ArrayMesh:   # yelpaze yayı: dışa devrilen dalga sırtı (yarıçap 1, yay ±34°, yükseklik 1)
	return I.cached("hyu_sirt", func():
		var st = SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for j in 9:
			for i in 33:
				var u = i / 32.0
				var v = j / 8.0
				var a = lerpf(-0.6, 0.6, u)
				var yk = v * (1.0 - 0.45 * pow(absf(u * 2.0 - 1.0), 2.0))
				var rr = 1.0 + sin(v * PI * 0.62) * 0.13
				st.set_uv(Vector2(u, v))
				st.set_normal(Vector3(sin(a), 0, -cos(a)))
				st.add_vertex(Vector3(sin(a) * rr, yk, -cos(a) * rr))
		for j in 8:
			for i in 32:
				var a = j * 33 + i
				for q in [a, a + 1, a + 33, a + 1, a + 34, a + 33]:
					st.add_index(q)
		return st.commit())


static func hakke_hasangeki(pj, c: Node3D, t: Node3D) -> void:
	const ID := "hakke_hasangeki"
	var tt = pj.tg(c, t, 6.0)
	if tt and is_instance_valid(tt):
		c.global_position = pj.gp(tt.global_position - (tt.global_position - c.global_position).normalized() * (tt.radius + 0.9))
		if c is Player:
			c.combat.face_to(tt)
	var d: Vector3 = pj.fwd(c, tt if tt else t)
	d.y = 0.0
	d = d.normalized()
	pj.busy(c, 0.75)
	pj._byakugan_on(c, 1.2)
	var o = Y._ov(c)
	if o != null:   # geri çekiş beslenir, avuç dayanır ve SABİT kalır
		o.fist = {"Right": -1.0, "Left": -1.0}
		o.play_keys({"len": 0.95, "hit": 0.26, "keys": [S._k(0.0, 0.2, 0, 3, Vector3(0, 0, 1), S._a(R_G, L_G), F.FIGHT), S._k(0.18, 0.50, -34, 2, Vector3(0, 0, 1), S._a(R_G, L_V), F.SHIFT),
			S._k(0.27, 0.46, 30, 12, Vector3(0, 0, 1), S._a(R_V, L_G), F.PIVOT), S._k(0.75, 0.46, 30, 12, Vector3(0, 0, 1), S._a(R_V, L_G), F.PIVOT), S._k(0.95, 0.3, 0, 4, Vector3(0, 0, 1), S._a(R_G, L_G), F.FIGHT)]}, 1.0)
		pj.after(1.0, func():
			if is_instance_valid(c):
				o.fist = {}
				o.stop_keys())
	var kc := [c]
	pj.after(0.28, func():
		var cc = VFX.canli(kc)
		if not pj.live(cc):
			return
		var p0 = cc.global_position + UP * 1.1 + d * 0.9
		hilal(pj, cc, true, 0.24, 0.45)
		nok(pj, p0, d, 1.6)
		var on = cc.global_position + d * 0.9
		# basınç hedefin ÖBÜR yanında doğar: dışa doğru büyüyen beş yelpaze sırt, aralıkları eşitsiz
		var T = [1.3, 2.3, 3.7, 5.6, 7.9]
		for k in 5:
			pj.after(0.02 + k * 0.045, func():
				var n = I.mi(_sirt_mesh(), mal(SIRT_SH, "sirt", HY))
				I.koy(pj, n, pj.gp(on + d * T[k]) - d * T[k] - UP * 0.05)
				var hb = [0.9, 1.25, 1.75, 2.3, 2.7][k]
				n.global_basis = Basis.looking_at(d, UP)
				n.set_instance_shader_parameter("tohum", k * 7.3)
				var s0 = Vector3(T[k] * 0.72, hb * 0.35, T[k] * 0.72)
				var s1 = Vector3(T[k] * 1.12, hb, T[k] * 1.12)
				n.scale = s0
				n.create_tween().tween_property(n, "scale", s1, 0.42).set_trans(Tween.TRANS_QUART).set_ease(Tween.EASE_OUT)
				I.git(n, "bas", 0.0, 1.15, 0.12)
				I.git(n, "kuy", 0.0, 1.0, 0.30, 0.16 + k * 0.02)
				I.sil(n, 0.6)
				for q in 3:
					var a = (q - 1) * 0.42 + randf_range(-0.1, 0.1)
					var dd = d.rotated(UP, a)
					Y._toz(pj, pj.gp(on + dd * T[k]) + UP * 0.25, 0.5 + k * 0.16, 0.8, dd * 1.2 + UP * 0.5))
		# arkadaki toprak yelpaze olarak yarılır
		for k in 3:
			var dd = d.rotated(UP, (k - 1) * 0.30)
			var L = [6.0, 8.4, 5.4][k]
			var sd = dd.cross(UP)
			var g = pj.gp(on + dd * 0.7)
			var P = []
			var Rr = []
			for i in 13:
				var u = i / 12.0
				P.append(pj.gp(g + dd * L * u + sd * sin(u * 11.0 + k * 2.0) * 0.16) - g + UP * 0.03)
				Rr.append(0.24 * sin(clampf(u * 0.85 + 0.12, 0.0, 1.0) * PI) * (1.0 if k == 1 else 0.6) + 0.01)
			var n = I.mi(I.boru(P, Rr, 6, 0.30, true), I.mat("govde", [Color("1C140E"), Color("4A3524"), Color("86664A")]))
			I.koy(pj, n, g)
			I.git(n, "bas", 0.0, 1.0, 0.24)
			I.git(n, "fade", 1.0, 0.0, 1.2, 3.8)
			I.sil(n, 5.1)
		for k in 3:
			pj.after(0.05 + k * 0.07, func(): Y._tas(pj, pj.gp(on + d * (1.5 + k * 2.3)), 7, 6.0, 0.10, (d + UP).normalized()))
		var hits = []   # yakın darbe: dayanılan hedef + önündeki dar koridor
		for k in 5:
			for h in pj.hit(cc, p0 + d * (0.6 + k * 1.6), 1.2 + k * 0.15, pj.inf(cc, ID, 1.7, {"knock": 34.0, "launch": 5.0, "kind": "heavy", "dir": d, "hitstop": 0.1, "pierce_guard": true}), hits):
				hits.append(h)
		Sfx.play("wind", p0, 0.6)
		tik(p0, 0.6)
		pj.shake(0.7))
