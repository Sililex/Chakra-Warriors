class_name BocekLib
## Kikaichū sürüsünün kendi malzemesi: yakında baş, oval kanat kapağı ve altı bacak; uzakta içi delikli koyu akıntı. Yalnız böcek tekniklerinde.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const K = preload("res://scripts/combat/fx/lib/kum_lib.gd")
const UP := Vector3.UP
const ABU := [Color("181B21"), Color("373C45"), Color("77928A")]
const ZEHIR := [Color("26122F"), Color("5B2F6B"), Color("B888CE")]
const IPEK := [Color("4A5650"), Color("8FA79D"), Color("E2EDE4")]
const CAKRA := [Color("1F4F88"), Color("4FA8E8"), Color("D8F4FF")]

const BOC_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
""" + I.RENK + """
uniform float ara = 0.0;
uniform float ucus = 1.0;
varying float kn;
void vertex() {
	kn = UV2.x;
	float ph = float(INSTANCE_ID) * 1.7;
	if (UV2.x > 0.5) {   // kanat çırpışı
		float a = (sin(TIME * 75.0 + ph) * 0.9 + 0.35) * ucus;
		VERTEX.z += abs(VERTEX.x) * a;
		VERTEX.x *= ucus;
	} else if (UV2.x > 0.2) {   // bacaklar üçerli yürür
		VERTEX.y += sin(TIME * 26.0 + ph + UV2.y * 3.14159) * 0.10 * abs(VERTEX.x) * 2.0 * (1.0 - ucus);
	} else {   // iri türde kabuk plakaları aralanır
		VERTEX.y += (UV2.y - 1.5) * ara * 0.30;
		VERTEX.z += abs(UV2.y - 1.5) * ara * 0.05;
	}
}
void fragment() {
	if (COLOR.a < 0.02) {
		discard;
	}
	vec3 n = normalize(NORMAL);
	float t = clamp(dot(n, normalize((VIEW_MATRIX * vec4(0.3, 0.9, 0.3, 0.0)).xyz)) * 0.5 + 0.5, 0.0, 1.0);
	vec3 c = mix(c0, c1, smoothstep(0.35, 0.75, t));
	c = mix(c, c2, smoothstep(0.80, 0.93, t) * 0.85);
	c = mix(c, c2 * 1.05, step(0.5, kn) * 0.75);
	ALBEDO = c * (0.85 + 0.3 * COLOR.r);
}
"""

## Uzak sürü yüzeyi: içi delikli boyalı kütle. tip 0 = boru (UV.x boyunca bas / kuy), 1 = yüzey (UV.y ile alttan açılır), 2 = beden (taban / boy)
const AKIS_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque, shadows_disabled;
""" + I.RENK + """
uniform float tip = 0.0;
uniform vec3 yon = vec3(0.0, 1.0, 0.0);
uniform float hiz = 3.0;
uniform float sik = 4.0;
instance uniform float bas = 1.0;
instance uniform float kuy = 0.0;
instance uniform float dol = 0.62;
instance uniform float lob = 0.05;
instance uniform float yakin = 1.6;
instance uniform float etek = 0.0;      // tip 1: alt kenar daha hızlı döner
instance uniform vec4 yut = vec4(0.0);  // darbe yeri: sürü boşluğa akar
instance uniform float dalga = 0.0;     // üst kenar dalgası
instance uniform vec3 taban = vec3(0.0);
instance uniform float boy = 1.8;
varying vec3 lp;
varying vec3 wp;
""" + I.GUR + """
vec3 don(vec3 p, float a) {
	float s = sin(a);
	float c = cos(a);
	return vec3(p.x * c - p.z * s, p.y, p.x * s + p.z * c);
}
void vertex() {
	vec3 olc = vec3(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz), length(MODEL_MATRIX[2].xyz));
	if (tip < 0.5) {
		float k = bas >= 1.0 ? 1.0 : smoothstep(bas, bas - 0.16, UV.x);
		if (kuy > 0.0) {
			k *= smoothstep(kuy, kuy + 0.14, UV.x);
		}
		VERTEX = mix(CUSTOM0.xyz, VERTEX, k);
	}
	VERTEX.y += dalga * UV.y * UV.y * (sin(UV.x * 19.0 + TIME * 5.0) * 0.6 + sin(UV.x * 43.0 - TIME * 8.0) * 0.4) / max(olc.y, 0.01);
	float n = ivn(VERTEX * olc * 2.4 - yon * TIME * hiz * 0.8);
	VERTEX += NORMAL * (n - 0.5) * 2.0 * lob / max(olc.x, 0.01);
	lp = VERTEX * olc;
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
void fragment() {
	if (tip < 0.5 && (UV.x > bas || UV.x < kuy)) {
		discard;
	}
	float d = dol;
	vec3 q = lp;
	vec3 q2 = lp;
	float ek = 0.0;
	vec3 y = yon * TIME * hiz;
	if (tip > 0.5 && tip < 1.5) {
		d -= smoothstep(bas - 0.12, bas, UV.y) * 1.2 * step(bas, 1.4);
		y *= mix(1.0, 2.2, etek * (1.0 - UV.y));
		if (etek > 0.0) {   // küre: dönüş yönünde aç
			q = don(lp, TIME * hiz * 0.45) * vec3(1.0, 2.0, 1.0);
			q2 = don(lp, TIME * hiz * 1.05) * vec3(1.0, 2.6, 1.0);   // etek katı daha hızlı döner
			ek = (1.0 - UV.y) * etek;
			y = vec3(0.0);
		}
	}
	if (tip > 1.5) {
		vec3 g = wp - taban;
		float h = clamp(g.y / boy, 0.0, 1.0);
		q = g;
		d -= (h * 1.15 + sign(g.x) * 0.12) * (1.0 - bas) * 1.9;
	}
	float ko = 0.0;
	if (yut.w > 0.001) {
		float r = distance(wp, yut.xyz) / yut.w;
		d -= (1.0 - smoothstep(0.25, 0.8, r)) * 0.8;
		ko = smoothstep(1.4, 0.8, r) * smoothstep(0.3, 0.7, r);
		q += normalize(wp - yut.xyz + vec3(0.001)) * TIME * 3.0 * (1.0 - smoothstep(0.6, 1.6, r));
	}
	float n = ivn(q * sik - y * sik * 0.5) * 0.52 + ivn(q * sik * 3.1 - y * sik * 0.9) * 0.48;
	if (ek > 0.0) {
		n = mix(n, ivn(q2 * sik) * 0.52 + ivn(q2 * sik * 3.1) * 0.48, smoothstep(0.35, 0.75, ek));
	}
	float uz = -VERTEX.z;
	d -= (1.0 - smoothstep(yakin * 0.4, yakin, uz)) * 1.2;
	if (n > d) {
		discard;
	}
	float le = ivn(q * sik * 0.45 - y * 0.6);
	vec3 col = mix(c0, c1, smoothstep(0.42, 0.70, le));
	float tn = ivn(q * sik * 7.0 - y * sik * 1.4);   // yakında tek tek sırtlar
	col = mix(col, c2 * 0.8, smoothstep(0.70, 0.82, tn) * (1.0 - smoothstep(6.0, 20.0, uz)));
	col = mix(col, c2, smoothstep(d - 0.055, d - 0.01, n) * 0.55 + ko * 0.4);
	ALBEDO = col;
}
"""

## Bedende sürünen adacıklar (material_overlay)
const BEDEN_SH := """
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_opaque, shadows_disabled;
""" + I.RENK + """
uniform float fade = 1.0;
uniform float cover = 0.45;
uniform float grow = 0.02;
uniform float edge = 0.8;
uniform float boy = 1.8;
varying vec3 g;
""" + I.GUR + """
void vertex() {
	g = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz - MODEL_MATRIX[3].xyz;
	float n = ivn(g * 9.0 + vec3(TIME * 1.5, -TIME, TIME * 0.7));
	VERTEX += NORMAL * grow * (0.4 + n);
}
void fragment() {
	float h = g.y / boy;
	float a1 = (h - 0.80) / 0.13;
	float a2 = (h - 0.52) / 0.12;
	float ada = max(exp(-a1 * a1), exp(-a2 * a2));   // omuz ve bel çevresinde iki yoğun ada
	float d = mix(0.18 + 0.50 * ada, 0.74, smoothstep(0.6, 1.0, cover)) * fade + (fade - 1.0) * 0.3;
	vec3 yy = vec3(0.7, 0.9, -0.5) * TIME * 0.6 + vec3(sin(g.y * 7.0 + TIME), 0.0, cos(g.y * 7.0 - TIME)) * 0.5;
	float n = ivn(g * 11.0 + yy) * 0.55 + ivn(g * 34.0 - yy * 2.0) * 0.45;
	if (n > d) {
		discard;
	}
	vec3 col = mix(c0, c1, smoothstep(0.45, 0.7, ivn(g * 6.0 + yy)));
	float s = ivn(g * 70.0 - yy * 4.0);
	col = mix(col, c2, smoothstep(0.66, 0.8, s) * 0.7);
	col = mix(col, c2, smoothstep(d - 0.05, d, n) * 0.5);
	ALBEDO = col;
}
"""


static func mat(tur: String, pal := ABU, kw := {}) -> ShaderMaterial:
	return I.cached("bm_%s_%s_%s" % [tur, pal[1].to_html(), str(kw)], func():
		return yeni(tur, pal, kw))


static func yeni(tur: String, pal := ABU, kw := {}) -> ShaderMaterial:
	var m = ShaderMaterial.new()
	m.shader = I.cached("bsh_" + tur, func():
		var s = Shader.new()
		s.code = Game.sh({"bocek": BOC_SH, "akis": AKIS_SH, "beden": BEDEN_SH}[tur])
		return s)
	for i in 3:
		m.set_shader_parameter("c%d" % i, pal[i])
	for q in kw:
		m.set_shader_parameter(q, kw[q])
	return m


static func _yumru(st: SurfaceTool, p: Vector3, r: Vector3, uv2: Vector2, NX := 7, NY := 4) -> void:
	var v = func(i: int, j: int) -> Vector3:
		var a = TAU * i / NX
		var e = -PI * 0.5 + PI * j / NY
		return Vector3(cos(e) * cos(a), sin(e), cos(e) * sin(a))
	for j in NY:
		for i in NX:
			for q in [[i, j], [i + 1, j + 1], [i + 1, j], [i, j], [i, j + 1], [i + 1, j + 1]]:
				var n: Vector3 = v.call(q[0], q[1])
				st.set_normal((n / r).normalized())
				st.set_uv2(uv2)
				st.set_color(Color.WHITE)
				st.add_vertex(p + n * r)


static func _bacaklar(st: SurfaceTool, bo: float, kal: float) -> void:
	for s in [-1.0, 1.0]:
		for k in 3:
			var y = 0.22 - k * 0.20
			var a = Vector3(s * 0.14, y, -0.04)
			var b = Vector3(s * 0.40 * bo, y + (0.12 - k * 0.12), 0.10)
			var c = Vector3(s * 0.58 * bo, y + (0.22 - k * 0.22), -0.20)
			for q in [[a, b], [b, c]]:
				var w = Vector3(0, kal, 0)
				for p in [q[0] - w, q[1] - w * 0.7, q[1] + w * 0.7, q[0] - w, q[1] + w * 0.7, q[0] + w]:
					st.set_normal(Vector3(0, 0, 1))
					st.set_uv2(Vector2(0.3, float((k + (1 if s > 0 else 0)) % 2)))
					st.set_color(Color.WHITE)
					st.add_vertex(p)


## Küçük kikaichū: +Y ileri, +Z sırt, boy ~1
static func bocek() -> ArrayMesh:
	return I.cached("bocek_kikai", func():
		var st = SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for s in [-1.0, 1.0]:
			_yumru(st, Vector3(s * 0.105, -0.14, 0.03), Vector3(0.15, 0.34, 0.15), Vector2(0, 1.5))
			for q in [[Vector3(0, 0.10, 0.16), Vector3(s * 0.62, 0.22, 0.16), Vector3(s * 0.52, -0.22, 0.16)], [Vector3(0, 0.10, 0.16), Vector3(s * 0.52, -0.22, 0.16), Vector3(s * 0.10, -0.30, 0.16)]]:
				for p in q:
					st.set_normal(Vector3(0, 0, 1))
					st.set_uv2(Vector2(1, 0))
					st.set_color(Color.WHITE)
					st.add_vertex(p)
		_yumru(st, Vector3(0, 0.25, 0.0), Vector3(0.17, 0.13, 0.13), Vector2(0, 1.5))
		_yumru(st, Vector3(0, 0.42, -0.02), Vector3(0.11, 0.09, 0.09), Vector2(0, 1.5), 6, 3)
		_bacaklar(st, 1.0, 0.022)
		return st.commit())


## İri kidaichū: üst üste binen dört kabuk plakası + kıskaç
static func kidai() -> ArrayMesh:
	return I.cached("bocek_kidai", func():
		var st = SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for k in 4:
			var y = -0.36 + k * 0.20
			_yumru(st, Vector3(0, y, 0.02 + 0.03 * sin(k * 1.1)), Vector3([0.20, 0.27, 0.27, 0.21][k], 0.155, [0.13, 0.18, 0.18, 0.14][k]), Vector2(0, float(k)), 10, 5)
		_yumru(st, Vector3(0, 0.40, -0.02), Vector3(0.13, 0.10, 0.10), Vector2(0, 3.4), 8, 4)
		for s in [-1.0, 1.0]:
			for q in [Vector3(s * 0.05, 0.46, -0.02), Vector3(s * 0.15, 0.56, -0.03), Vector3(s * 0.03, 0.66, -0.03), Vector3(s * 0.05, 0.46, -0.02), Vector3(s * 0.03, 0.66, -0.03), Vector3(s * 0.09, 0.55, -0.03)]:
				st.set_normal(Vector3(0, 0, 1))
				st.set_uv2(Vector2(0, 3.4))
				st.set_color(Color.WHITE)
				st.add_vertex(q)
		_bacaklar(st, 1.1, 0.03)
		return st.commit())


## Tek tek böcekler: fn(i, u, t) -> [yer, gidiş yönü, boy, sırt yönü (isteğe bağlı)]; uc: 1 uçan, 0 yürüyen
static func suru(pj: Node, n: int, dur: float, fn: Callable, pal := ABU, uc := 1.0) -> MultiMeshInstance3D:
	var x = I.suru(pj, bocek(), pal, n, dur, func(i: int, u: float) -> Array:
		var r = fn.call(i, u, u * dur)
		var y: Vector3 = r[1]
		y = y.normalized() if y.length() > 0.001 else Vector3.FORWARD
		var z: Vector3 = r[3] if r.size() > 3 else UP
		z = z - y * z.dot(y)
		z = z.normalized() if z.length() > 0.01 else y.cross(Vector3.RIGHT).normalized()
		var b = Basis(y.cross(z), y, z)
		return [Transform3D(b * Basis.from_scale(Vector3.ONE * maxf(0.0005, r[2])), r[0]), 0.5, 1.0 if r[2] > 0.002 else 0.0])
	x.material_override = mat("bocek", pal, {"ucus": uc})
	return x


static func yuzey(mesh: Mesh, pal := ABU, kw := {}, mk := {}) -> MeshInstance3D:
	var n = I.mi(mesh, mat("akis", pal, mk))
	n.extra_cull_margin = 4.0
	for k in kw:
		n.set_instance_shader_parameter(k, kw[k])
	return n


static func egri(pts: Array, u: float) -> Vector3:
	var f = clampf(u, 0.0, 1.0) * (pts.size() - 1)
	var i = mini(int(f), pts.size() - 2)
	var a: Vector3 = pts[maxi(i - 1, 0)]
	var b: Vector3 = pts[i]
	var c: Vector3 = pts[i + 1]
	var d: Vector3 = pts[mini(i + 2, pts.size() - 1)]
	return b.cubic_interpolate(c, a, d, f - i)


## Akıntı: öncü böcekler → delikli kalın gövde → kopuk kuyruk. pts dünya noktaları; sn varış süresi
static func akinti(pj: Node, pts: Array, r: float, sn: float, bekle := 0.0, kal := 0.12, pal := ABU, nb := 26) -> void:
	var o: Vector3 = pts[0]
	var P = []
	var R = []
	for i in 15:
		var u = i / 14.0
		P.append(egri(pts, u) - o)
		R.append(r * (0.35 + 0.75 * sin(PI * pow(u, 0.75))) * (1.0 + 0.22 * sin(i * 2.3)))
	var n = yuzey(I.boru(P, R, 12), pal, {"bas": 0.0, "lob": r * 0.35, "dol": 0.60}, {"hiz": 5.0, "sik": 1.3 / maxf(0.12, r)})
	I.koy(pj, n, o)
	I.git(n, "bas", 0.0, 1.0, sn, bekle + sn * 0.12)
	I.git(n, "kuy", 0.0, 1.0, sn * 0.9, bekle + sn * 0.55 + kal)
	I.sil(n, bekle + sn * 1.5 + kal + 0.05)
	var T = []
	for i in nb:
		T.append([randf(), randf_range(-1, 1), randf_range(-1, 1), randf_range(0.7, 1.25), randf() * TAU])
	var don = sn * 1.55 + kal + bekle
	suru(pj, nb, don, func(i: int, _u: float, t: float) -> Array:
		var e = T[i]
		var once = i < nb / 4
		var f = (t - bekle) / sn * (1.18 if once else 1.0) + (0.10 if once else -e[0] * 0.55)
		if f <= 0.0 or f >= 1.0:
			return [o, UP, 0.0]
		var p = egri(pts, f)
		var q = egri(pts, minf(1.0, f + 0.02))
		var d = (q - p).normalized() if q.distance_to(p) > 0.0001 else UP
		var sg = d.cross(UP).normalized()
		var ge = r * (0.7 if once else 1.35) * (1.0 + 0.3 * sin(t * 9.0 + e[4]))
		var of = sg * e[1] * ge + sg.cross(d) * e[2] * ge
		return [p + of, d + sg * sin(t * 11.0 + e[4]) * 0.35, 0.085 * e[3] * smoothstep(0.0, 0.06, f)], pal)


## Kaynayan delikli küme: iki ters akan kabuk. ölçek r metre
static func kume(pj: Node, p: Vector3, r: Vector3, pal := ABU, dol := 0.55) -> Node3D:
	var k = Node3D.new()
	if pj != null:
		I.koy(pj, k, p)
	for i in 2:
		var n = yuzey(K.topak(i), pal, {"dol": dol - i * 0.06, "lob": 0.12 * r.x}, {"hiz": 2.2, "sik": 2.5 / maxf(0.25, r.x), "yon": Vector3(1, 0.3, 0.4) if i == 0 else Vector3(-0.7, 0.4, -1)})
		n.scale = r * (1.0 - i * 0.22)
		k.add_child(n)
	return k


static func par(n: Node3D, ad: String, v) -> void:
	if not is_instance_valid(n):
		return
	if n is MeshInstance3D:
		n.set_instance_shader_parameter(ad, v)
	for e in n.find_children("*", "MeshInstance3D", true, false):
		e.set_instance_shader_parameter(ad, v)


## Ortasında boşluk açılarak dağılır
static func coz(n: Node3D, bekle: float, sn: float, d0 := 0.6) -> void:
	if not is_instance_valid(n):
		return
	var tw = n.create_tween()
	if bekle > 0.0:
		tw.tween_interval(bekle)
	tw.tween_method(func(v: float): par(n, "dol", v), d0, 0.0, sn)
	tw.tween_callback(n.queue_free)


## Dışa kaçışan tek tek böcekler
static func kacis(pj: Node, p: Vector3, n: int, r: float, hiz: float, dur: float, pal := ABU, s := 0.08) -> void:
	var T = []
	for i in n:
		T.append([Vector3(randf_range(-1, 1), randf_range(-0.5, 1), randf_range(-1, 1)).normalized(), randf_range(0.4, 1.0), randf() * TAU])
	suru(pj, n, dur, func(i: int, u: float, t: float) -> Array:
		var e = T[i]
		var k = 1.0 - pow(1.0 - u, 1.8)
		var d: Vector3 = e[0].rotated(UP, u * 1.6 * (1.0 if i % 2 else -1.0))
		return [p + d * (r + hiz * dur * 0.5 * k * e[1]) + UP * sin(t * 6.0 + e[2]) * 0.12, d + d.cross(UP) * 0.6, s * smoothstep(0.0, 0.05, u) * (1.0 - smoothstep(0.7, 1.0, u))], pal)


## Kişinin üstünde sürünen / çevresinde dönen böcekler
static func bedende(pj: Node, e: Node3D, dur: float, n := 34, pal := ABU, s := 0.065) -> void:
	var h = I.boy(e)
	var ol = maxf(1.0, h / 1.8)
	var ke := [e]
	var T = []
	for i in n:
		T.append([0.80 if i % 2 else 0.52, randf_range(-0.10, 0.10), randf() * TAU, randf_range(1.4, 3.0) * (1.0 if i % 3 else -1.0), randf_range(0.85, 1.6)])
	suru(pj, n, dur, func(i: int, u: float, t: float) -> Array:
		var x = VFX.canli(ke)
		if x == null or not x.is_inside_tree():
			return [Vector3.ZERO, UP, 0.0]
		var q = T[i]
		var a = q[2] + t * q[3]
		var d = Vector3(cos(a), 0, sin(a))
		var r = 0.24 * ol * (q[4] if i % 4 == 0 else 1.0) * (1.0 + 2.2 * smoothstep(0.9, 1.0, u))
		return [x.global_position + UP * h * (q[0] + q[1] * sin(t * 1.7 + i)) + d * r, d.cross(UP) * signf(-q[3]), s * ol * smoothstep(0.0, 0.05, u) * (1.0 - smoothstep(0.94, 1.0, u)), d], pal)


## Chakra emilir: hedeften içeri çekilen üç kısa açık çizgi
static func emis(pj: Node, e: Node3D) -> void:
	if e == null or not is_instance_valid(e) or not e.is_inside_tree():
		return
	var h = I.boy(e)
	var m = e.global_position + UP * h * 0.62
	for k in 3:
		var a = randf() * TAU
		var d = Vector3(cos(a), randf_range(-0.4, 0.5), sin(a)).normalized()
		LazyFx.g("IntonV2").ciz(pj, m + d * h * 0.42, m + d * h * 0.08, 0.26, 0.035 * h, CAKRA, 0.0, k * 0.03)
