## Kumun kendi yüzeyi: akan taneli gövde, yere serilen örtü, dökülen taneler, parmaklı kum eli. Yalnız kum tekniklerinde kullanılır.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const UP := Vector3.UP
const KUM := [Color("805437"), Color("C99F65"), Color("F4D49B")]
const TOZ := [Color("A67C50"), Color("CDA876"), Color("EFD6A6")]
const MUHUR := [Color("4E2415"), Color("C2542F"), Color("FFDFA8")]

const YUZ_SH := """
shader_type spatial;
render_mode cull_disabled, depth_draw_opaque, specular_disabled, diffuse_lambert_wrap;
""" + I.RENK + """
uniform float tabaka = 0.0;
uniform float akis = 0.6;
instance uniform float bas = 1.0;
instance uniform float kuy = 0.0;
instance uniform float fade = 1.0;
instance uniform float lob = 0.03;
instance uniform float lobf = 2.2;
instance uniform float yakin = 1.0;
instance uniform float catlak = 0.0;
instance uniform float ton = 0.0;
instance uniform float kat = 0.0;
instance uniform float kabar = 0.0;
instance uniform float halka = -1.0;
varying vec3 lp;
varying vec3 wn;
""" + I.GUR + """
float cat(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	float a = 9.0;
	float b = 9.0;
	for (int x = -1; x <= 1; x++) for (int y = -1; y <= 1; y++) for (int z = -1; z <= 1; z++) {
		vec3 o = vec3(float(x), float(y), float(z));
		vec3 r = o + vec3(ih(i + o), ih(i + o + 17.0), ih(i + o + 41.0)) - f;
		float d = dot(r, r);
		if (d < a) { b = a; a = d; } else if (d < b) { b = d; }
	}
	return sqrt(b) - sqrt(a);
}
void vertex() {
	vec3 olc = vec3(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz), length(MODEL_MATRIX[2].xyz));
	if (tabaka < 0.5) {
		float k = bas >= 1.0 ? 1.0 : smoothstep(bas, bas - 0.16, UV.x);
		if (kuy > 0.0) {
			k *= smoothstep(kuy, kuy + 0.14, UV.x);
		}
		VERTEX = mix(CUSTOM0.xyz, VERTEX, k);
	} else if (tabaka > 2.5) {
		float tl = ivn(vec3(UV.x * 34.0, UV.y * 3.0 - TIME * akis * 0.8, 3.0));
		VERTEX += NORMAL * (tl - 0.5) * 0.10 / max(olc.y, 0.6);
	} else if (tabaka < 1.5) {
		float q = UV.y * UV.y * kat * (1.0 - 0.6 * pow(abs(UV.x * 2.0 - 1.0), 2.0));
		VERTEX.z -= q * 1.25;
		VERTEX.y += q * 0.75;
	} else {
		float d = length(UV * 2.0 - 1.0);
		float g = ivn(vec3(VERTEX.xz * olc.xz * 0.9, 2.0));
		float y = kabar * 1.15 * smoothstep(0.0, 1.0, 1.0 - d) * (0.65 + 0.6 * g);
		if (halka > -0.5) {
			for (int i = 0; i < 3; i++) {
				float r = halka - float(i) * 0.30;
				float w = (d - r) / 0.075;
				y += r > 0.0 ? kabar * (0.75 * exp(-w * w) - 0.95 * exp(-(w + 1.7) * (w + 1.7))) * smoothstep(1.0, 0.75, d) : 0.0;
			}
		}
		VERTEX.y += y;
	}
	float n = ivn(VERTEX * olc * lobf + vec3(3.0, -TIME * akis * 0.5, 7.0)) - 0.5;
	VERTEX += NORMAL * n * 2.0 * lob;
	lp = VERTEX * olc;
	wn = normalize(MODEL_NORMAL_MATRIX * NORMAL);
}
void fragment() {
	if (tabaka < 0.5 && (UV.x > bas || UV.x < kuy)) {
		discard;
	}
	float uz = -VERTEX.z;
	if (ih(vec3(floor(FRAGCOORD.xy), 1.0)) > smoothstep(yakin * 0.4, yakin, uz)) {
		discard;
	}
	float er = ivn(lp * 2.6) * 0.62 + ivn(lp * 9.0) * 0.38;
	float es = fade * 1.12;
	if (tabaka > 0.5 && tabaka < 1.5) {   // havadaki örtü: kenarları yırtık, bas ile açılır
		vec2 e = min(UV, 1.0 - UV);
		es = min(es, min(e.x * 5.0, e.y * 6.0) + 0.12);
		float dk = ivn(vec3(UV.x * 26.0, UV.y * 2.4 - TIME * akis * 0.9, 3.0)) * 0.6 + ivn(vec3(UV.x * 60.0, UV.y * 4.0 - TIME * akis * 1.5, 8.0)) * 0.4;
		if (dk > 0.78 - UV.y * 0.36) {   // aşağı indikçe tellere ayrılan akış
			discard;
		}
		if (UV.y > bas) {
			discard;
		}
	}
	float tel = 0.5;
	if (tabaka > 2.5) {
		tel = ivn(vec3(UV.x * 46.0, UV.y * 3.4 - TIME * akis * 0.9, 3.0)) * 0.55 + ivn(vec3(UV.x * 120.0, UV.y * 7.0 - TIME * akis * 1.6, 8.0)) * 0.45;
		float yan = min(UV.x, 1.0 - UV.x) * 9.0;
		es = min(es, yan + 0.05);
		float dud = smoothstep(0.38, 0.52, UV.y) * (1.0 - smoothstep(0.60, 0.66, UV.y));
		if (tel < dud * 0.62) {   // dudaktan tel tel dökülür
			discard;
		}
		es = min(es, 0.62 + UV.y * 9.0);
	} else if (tabaka > 1.5) {
		float d = length(UV * 2.0 - 1.0);
		es = min(es, (bas - d) * 2.6);
		er = er * 0.55 + ih(floor(vec3(lp.xz * 26.0, 3.0))) * 0.45;
	}
	if (er > es) {
		discard;
	}
	vec3 nn = FRONT_FACING ? wn : -wn;
	float ak = ivn(vec3(lp.x * 4.2, lp.y * 1.1 + TIME * akis, lp.z * 4.2)) * 0.6 + ivn(vec3(lp.x * 11.0, lp.y * 2.6 + TIME * akis * 1.7, lp.z * 11.0)) * 0.4;
	if (tabaka > 2.5) {
		ak = tel * 1.25 - 0.10;
	} else if (tabaka > 1.5) {   // rüzgâr kırışığı
		float m = ivn(vec3(lp.xz * 0.6, 4.0));
		ak = 0.5 + 0.28 * sin(lp.x * 4.6 + lp.z * 2.8 + m * 14.0);
		ak = mix(ak, ivn(vec3(lp.xz * 5.0, 1.0)), 0.45);
	}
	float is = clamp(dot(nn, normalize(vec3(0.35, 0.85, 0.40))) * 0.5 + 0.5, 0.0, 1.0);
	float t = is * 0.80 + (ak - 0.5) * (tabaka > 2.5 ? 1.05 : 0.55) + ton - (tabaka > 1.5 && tabaka < 2.5 ? 0.16 : 0.0);
	vec3 col = mix(c0, c1, smoothstep(0.18, 0.56, t));
	col = mix(col, c2, smoothstep(0.62, 1.05, t));
	float ince = (1.0 - smoothstep(5.0, 16.0, uz));
	col *= 1.0 + (ivn(lp * 34.0) - 0.5) * 0.42 * ince;
	col = mix(col, c0 * 0.42, UV2.x * 0.88);   // dalganın gölgeli oyuğu
	if (catlak > 0.01) {
		float c = cat(lp * 2.4);
		col = mix(col, c0 * 0.55, (1.0 - smoothstep(0.02, 0.10, c)) * catlak);
	}
	col = mix(col, c2, smoothstep(es - 0.10, es, er) * step(es, 1.05) * (tabaka > 1.5 ? 0.0 : 0.6));
	ALBEDO = col * 0.80;
	EMISSION = col * 0.16;
	ROUGHNESS = 1.0;
}
"""

## Yere serilen ince kum: kenarı taneli dağılır; donme > 0 içe çekilen sarmal, halka yürüyen çökme çizgisi
const ZEMIN_SH := """
shader_type spatial;
render_mode cull_disabled, depth_draw_never, specular_disabled, diffuse_lambert_wrap;
""" + I.RENK + """
instance uniform float bas = 1.0;
instance uniform float fade = 1.0;
instance uniform float donme = 0.0;
instance uniform vec2 yon = vec2(0.0, 1.0);
varying vec3 wp;
""" + I.GUR + """
void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz - MODEL_MATRIX[3].xyz;
}
void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float d = length(p);
	float a = atan(p.y, p.x);
	float n = ivn(vec3(wp.xz * 0.9, 1.0)) * 0.55 + ivn(vec3(wp.xz * 4.5, 5.0)) * 0.45;
	float ic = smoothstep(0.0, 0.30, bas * (1.02 - d) + (n - 0.5) * 0.42);
	ic *= smoothstep(1.0, 0.92, d);
	float m = ivn(vec3(wp.xz * 0.5, 9.0));
	float kr = 0.5 + 0.22 * sin(dot(wp.xz, yon) * 7.5 + dot(wp.xz, yon.yx * vec2(1.0, -1.0)) * 1.2 + m * 14.0) * smoothstep(0.35, 0.65, ivn(vec3(wp.xz * 0.45, 21.0)));
	float sp = 0.5 + 0.5 * sin(a * 4.0 + log(d + 0.04) * 9.0 + TIME * 5.0 * donme + m * 2.0);
	float t = mix(kr, sp, min(1.0, abs(donme)));
	vec3 col = mix(c0, c1, smoothstep(0.05, 0.55, t * 0.75 + n * 0.45));
	col = mix(col, c2, smoothstep(0.78, 1.15, t * 0.8 + n * 0.4));
	col = mix(col, c0 * 0.55, min(1.0, abs(donme)) * smoothstep(0.62, 0.05, d) * 0.75);
	col *= 1.0 + (ivn(vec3(wp.xz * 30.0, 2.0)) - 0.5) * 0.4 * (1.0 - smoothstep(5.0, 16.0, -VERTEX.z));
	ALBEDO = col * 0.80;
	EMISSION = col * 0.14;
	ROUGHNESS = 1.0;
	ALPHA = ic * fade * 0.96 * smoothstep(0.3, 1.0, -VERTEX.z);
}
"""

const TANE_SH := """
shader_type spatial;
render_mode cull_disabled, specular_disabled, diffuse_lambert_wrap, shadows_disabled;
""" + I.RENK + """
void fragment() {
	vec3 col = mix(c0, c1, smoothstep(0.0, 0.4, COLOR.r));
	col = mix(col, c2, smoothstep(0.45, 1.0, COLOR.r));
	ALBEDO = col * 0.8;
	EMISSION = col * 0.18;
	ROUGHNESS = 1.0;
	if (COLOR.a < 0.02) {
		discard;
	}
}
"""


static func mat(tur := "yuz", kw := {}, pal := KUM) -> ShaderMaterial:
	return I.cached("km_%s_%s_%s" % [tur, pal[1].to_html(), str(kw)], func():
		var kod = {"yuz": YUZ_SH, "zemin": ZEMIN_SH, "tane": TANE_SH}[tur]
		var m = ShaderMaterial.new()
		m.shader = I.cached("ksh_" + tur, func():
			var s = Shader.new()
			s.code = Game.sh(kod)
			return s)
		for i in 3:
			m.set_shader_parameter("c%d" % i, pal[i])
		for q in kw:
			m.set_shader_parameter(q, kw[q])
		return m)


## Kum gövdesi: mesh + ayarlar (lob kabartı, lobf sıklık, yakin, catlak, ton...)
static func yuz(mesh: Mesh, kw := {}, mk := {}) -> MeshInstance3D:
	var n = I.mi(mesh, mat("yuz", mk))
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	n.extra_cull_margin = 4.0
	for k in kw:
		n.set_instance_shader_parameter(k, float(kw[k]))
	return n


static func par(n: Node3D, ad: String, v) -> void:
	if not is_instance_valid(n):
		return
	if n is MeshInstance3D:
		n.set_instance_shader_parameter(ad, v)
	for e in n.find_children("*", "MeshInstance3D", true, false):
		e.set_instance_shader_parameter(ad, v)


## Bütün parçalar tane tane aşınıp silinir
static func dagit(n: Node3D, bekle: float, sn: float) -> void:
	if not is_instance_valid(n):
		return
	var tw = n.create_tween()
	if bekle > 0.0:
		tw.tween_interval(bekle)
	tw.tween_method(func(v: float): par(n, "fade", v), 1.0, 0.0, sn)
	tw.tween_callback(n.queue_free)


## Uçtan büyüyen kum kolu
static func kol(pj: Node, pts: Array, radii: Array, sn: float, bekle := 0.0, kw := {}, yan := 12) -> MeshInstance3D:
	var o: Vector3 = pts[0]
	var P = []
	for q in pts:
		P.append(q - o)
	var n = yuz(I.boru(P, radii, yan), kw)
	I.koy(pj, n, o)
	n.set_instance_shader_parameter("bas", 0.0)
	I.git(n, "bas", 0.0, 1.0, sn, bekle).set_ease(Tween.EASE_OUT)
	return n


static func izgara(NX: int, NY: int, fn: Callable, oyuk := Callable()) -> ArrayMesh:
	var st = SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for j in NY + 1:
		for i in NX + 1:
			var u = float(i) / NX
			var v = float(j) / NY
			st.set_uv(Vector2(u, v))
			st.set_uv2(Vector2(float(oyuk.call(u, v)) if oyuk.is_valid() else 0.0, 0.0))
			st.add_vertex(fn.call(u, v))
	for j in NY:
		for i in NX:
			var a = j * (NX + 1) + i
			for k in [a, a + 1, a + NX + 2, a, a + NX + 2, a + NX + 1]:
				st.add_index(k)
	st.generate_normals()
	return st.commit()


## Pürüzlü topak
static func topak(k := 0) -> ArrayMesh:
	return I.cached("topak%d" % k, func():
		var st = SurfaceTool.new()
		var sm = SphereMesh.new()
		sm.radius = 1.0
		sm.height = 2.0
		sm.radial_segments = 48
		sm.rings = 28
		var ar = sm.get_mesh_arrays()
		var V: PackedVector3Array = ar[Mesh.ARRAY_VERTEX]
		var nz = FastNoiseLite.new()
		nz.seed = 11 + k
		nz.frequency = 0.9
		for i in V.size():
			V[i] = V[i] * (1.0 + nz.get_noise_3dv(V[i]) * 0.30 + nz.get_noise_3dv(V[i] * 4.0) * 0.06)
		var UVS = PackedVector2Array()
		UVS.resize(V.size())
		UVS.fill(Vector2(0.5, 0.5))
		ar[Mesh.ARRAY_VERTEX] = V
		ar[Mesh.ARRAY_TEX_UV] = UVS
		ar[Mesh.ARRAY_TANGENT] = null
		var am = ArrayMesh.new()
		am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ar)
		st.create_from(am, 0)
		st.generate_normals()
		return st.commit())


## İleri (-Z) devrilen dalga sırtı: genişlik 2, yükseklik 1; altında gölgeli oyuk
static func dalga(k := 0) -> ArrayMesh:
	return I.cached("dalga%d" % k, func():
		var pr = I._sik([Vector3(0, 0, 1.5), Vector3(0, 0.35, 0.85), Vector3(0, 0.80, 0.28), Vector3(0, 1.0, -0.16), Vector3(0, 0.93, -0.56), Vector3(0, 0.66, -0.80),
			Vector3(0, 0.62, -0.60), Vector3(0, 0.70, -0.30), Vector3(0, 0.45, -0.02), Vector3(0, 0.16, -0.06), Vector3(0, -0.03, -0.35)], 4)
		var nz = FastNoiseLite.new()
		nz.seed = 40 + k * 7
		nz.frequency = 1.1
		var m = pr.size() - 1
		return izgara(44, m, func(u, v):
			var x = u * 2.0 - 1.0
			var q: Vector3 = pr[int(round(v * m))]
			var h = pow(maxf(0.0, 1.0 - pow(absf(x), 2.6)), 0.8) * (0.86 + 0.34 * nz.get_noise_2d(x * 2.2, 3.0))
			var one = nz.get_noise_2d(x * 1.8, 9.0) * 0.35 - x * x * 0.45
			return Vector3(x + nz.get_noise_2d(x * 5.0, v * 3.0) * 0.03, q.y * h, q.z * (0.35 + 0.65 * h) - one * (0.4 + 0.6 * q.y)),
			func(_u, v): return smoothstep(0.50, 0.62, v)))


## Yere oturan örtü ızgarası (kabar / halka gölgelendiricide)
static func _ortu_mesh(pj: Node, p: Vector3, r: float) -> ArrayMesh:
	var N = 34 if r > 4.0 else 18
	var y0 = Game.ground_height(p.x, p.z)
	var duz = absf(y0 - p.y) > 0.6   # köprü / çatı: arazi yüksekliği geçersiz
	return izgara(N, N, func(u, v):
		var x = (u * 2.0 - 1.0) * r
		var z = (v * 2.0 - 1.0) * r
		var y = 0.0 if duz else clampf(Game.ground_height(p.x + x, p.z + z) - y0, -r * 0.7, r * 0.7)
		return Vector3(x, y, z))


static func zemin(pj: Node, p: Vector3, r: float, ac: float, dur: float, kw := {}) -> MeshInstance3D:
	var n = I.mi(_ortu_mesh(pj, p, r), mat("zemin"))
	I.koy(pj, n, p + UP * 0.07)
	n.set_instance_shader_parameter("donme", float(kw.get("donme", 0.0)))
	var y: Vector3 = kw.get("yon", Vector3(0.4, 0, 0.9))
	n.set_instance_shader_parameter("yon", Vector2(y.x, y.z).normalized())
	n.set_instance_shader_parameter("bas", 0.0)
	var tw = n.create_tween()
	tw.tween_method(func(v: float): n.set_instance_shader_parameter("bas", v), 0.0, 1.0, ac).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tw.tween_interval(maxf(0.01, dur - ac))
	tw.tween_method(func(v: float): n.set_instance_shader_parameter("bas", v), 1.0, 0.0, float(kw.get("kapan", 1.0))).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN)
	tw.tween_callback(n.queue_free)
	return n


## Kabaran kalın örtü (kabar metre cinsinden)
static func ortu(pj: Node, p: Vector3, r: float) -> MeshInstance3D:
	var n = yuz(_ortu_mesh(pj, p, r), {"bas": 0.0, "kabar": 0.0, "lob": 0.02}, {"tabaka": 2.0, "akis": 0.2})
	I.koy(pj, n, p + UP * 0.02)
	n.extra_cull_margin = 10.0
	return n


## Sürekli tane akışı: fn(i) -> [yer, hız]; g yerçekimi. Taneler hareket yönünde ince uzar
static func _tane_mesh() -> ArrayMesh:
	return I.cached("kum_tane", func():
		var st = SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var H = [Vector3(0.5, 0, 0), Vector3(0, 0, 0.42), Vector3(-0.45, 0, 0), Vector3(0, 0, -0.5)]
		for i in 4:
			var a = H[i]
			var b = H[(i + 1) % 4]
			for v in [a, b, Vector3(0, 0.55, 0), b, a, Vector3(0, -0.5, 0)]:
				st.add_vertex(v)
		st.generate_normals()
		return st.commit())


static func tane(pj: Node, n: int, dur: float, omur: float, fn: Callable, kw := {}) -> void:
	var P = []
	var V = []
	var T = []
	var D = []
	var S = []
	var g = float(kw.get("g", 9.0))
	var bo = float(kw.get("s", 0.05)) * 0.42
	n = mini(420, int(n * 3.0))
	var tek = bool(kw.get("tek", false))   # tek püskürme
	for i in n:
		P.append(Vector3.ZERO)
		V.append(Vector3.ZERO)
		D.append(-1)
		T.append(randf() * (0.12 if tek else omur))
		S.append(randf_range(0.5, 1.5) * bo)
	var x = I.suru(pj, _tane_mesh(), KUM, n, dur, func(i: int, u: float) -> Array:
		var el = u * dur - T[i]
		if el < 0.0:
			return [Transform3D(Basis.from_scale(Vector3.ONE * 0.001), P[i]), 0.5, 0.0]
		var tur = int(el / omur)
		if tek and tur > 0:
			return [Transform3D(Basis.from_scale(Vector3.ONE * 0.001), P[i]), 0.5, 0.0]
		if tur != D[i]:
			D[i] = tur
			var r = fn.call(i)
			P[i] = r[0]
			V[i] = r[1]
		var t = el - tur * omur
		var v: Vector3 = V[i] + Vector3.DOWN * g * t
		var q: Vector3 = P[i] + V[i] * t + Vector3.DOWN * g * t * t * 0.5
		var L = v.length()
		var k = smoothstep(0.0, 0.08, t) * smoothstep(omur, omur * 0.65, t) * (1.0 if tek else smoothstep(1.0, 0.94, u))
		var b = Basis(Quaternion(UP, v / L)) if L > 0.05 and absf(v.y / L + 1.0) > 0.0001 else Basis.IDENTITY
		return [Transform3D(b * Basis.from_scale(Vector3(1.0, 1.0 + minf(1.1, L * 0.10), 1.0) * S[i] * maxf(0.02, k)), q), 0.25 + 0.75 * fposmod(i * 0.618, 1.0), 1.0 if k > 0.03 else 0.0])
	x.material_override = mat("tane")


## Tek püskürme: p çevresinden dışa
static func puskur(pj: Node, p: Vector3, n: int, hiz: float, r := 0.3, yon := Vector3.UP, kw := {}) -> void:
	var o = float(kw.get("omur", 0.8))
	var k2 = kw.duplicate()
	k2["tek"] = true
	var ac = float(kw.get("ac", 0.8))
	tane(pj, n, o + 0.15, o, func(_i):
		var d = Vector3(randf_range(-1, 1), randf_range(-0.6, 1), randf_range(-1, 1)).normalized()
		return [p + d * r * randf(), (yon + d * ac).normalized() * hiz * randf_range(0.45, 1.0)], k2)


static func toz(pj: Node, p: Vector3, r: float, dur: float, v := Vector3.ZERO, a := 0.8) -> void:
	var n = I.nokta(pj, p, r, TOZ, dur * 0.18, dur * 0.22, dur * 0.60, {"sis": 1.0, "a": a})
	r *= 1.35
	n.scale = Vector3(r, r * 0.65, r) * 0.6
	var tw = n.create_tween().set_parallel()
	tw.tween_property(n, "scale", Vector3(r * 1.25, r * 0.80, r), dur).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tw.tween_property(n, "global_position", p + v, dur).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)


## Üç boğumlu parmak: +Y uzanır, bük(k) +Z'ye kıvırır
static func parmak(L: float, r: float, kw := {}) -> Node3D:
	var kok = Node3D.new()
	var ust: Node3D = kok
	var ek = []
	var oran = [0.42, 0.33, 0.30]
	for i in 3:
		var n = Node3D.new()
		ust.add_child(n)
		if i > 0:
			n.position = UP * L * oran[i - 1]
		var l = L * oran[i]
		var r0 = r * [1.0, 0.90, 0.80][i]
		var r1 = r * [0.86, 0.76, 0.42][i]
		var m = yuz(I.boru([Vector3(0, -r0 * 0.45, 0), Vector3(0, l * 0.10, -r * 0.06), Vector3(0, l * 0.55, 0), Vector3(0, l, 0)], [r0 * 0.92, r0 * 1.06, r0 * 0.88, r1], 12), kw)
		n.add_child(m)
		ek.append(n)
		ust = n
	kok.set_meta("ek", ek)
	return kok


static func buk(p: Node3D, a: float, b: float, c: float) -> void:
	if is_instance_valid(p):
		var e = p.get_meta("ek")
		e[0].rotation.x = a
		e[1].rotation.x = b
		e[2].rotation.x = c


## Dev kum eli: kol -Y'den gelir, parmaklar +Y, avuç +Z'ye bakar; başparmak avucun dibinden karşıya döner
static func el(kw := {}) -> Node3D:
	var root = Node3D.new()
	root.add_child(yuz(I.cached("kum_avuc", func(): return I.boru([Vector3(0, -1.15, 0), Vector3(0, -0.75, 0), Vector3(0, -0.25, 0.02), Vector3(0, 0.35, 0.03), Vector3(0, 0.72, 0.0), Vector3(0, 0.88, -0.02)],
		[0.46, 0.48, 0.70, 0.82, 0.78, 0.52], 20, 0.44)), kw))
	var ps = []
	for f in 4:
		var p = parmak([1.35, 1.52, 1.45, 1.18][f], 0.215, kw)
		root.add_child(p)
		p.position = Vector3(0.58 - f * 0.385, 0.72 - absf(f - 1.4) * 0.05, 0.0)
		p.rotation.z = -0.12 + f * 0.08
		ps.append(p)
	var bp = parmak(1.25, 0.25, kw)
	root.add_child(bp)
	bp.position = Vector3(0.62, -0.30, 0.12)
	bp.rotation = Vector3(0.55, 0, -0.85)
	ps.append(bp)
	root.set_meta("parmak", ps)
	return root


static func el_kapa(n: Node3D, k: float) -> void:
	if not is_instance_valid(n):
		return
	var ps = n.get_meta("parmak")
	for f in 4:
		var g = clampf(k * 1.3 - f * 0.08, -0.25, 1.0)
		buk(ps[f], g * 0.85, g * 1.15, g * 0.80)
	var b = clampf(k * 1.2, -0.2, 1.0)
	ps[4].rotation = Vector3(lerpf(0.55, 1.15, b), 0, lerpf(-0.85, 0.10, b))   # başparmak dört parmağın karşısına döner
	buk(ps[4], b * 0.10, -b * 0.55, -b * 0.60)
