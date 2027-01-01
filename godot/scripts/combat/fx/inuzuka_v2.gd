class_name InuzukaV2
## Inuzuka (klan 114-125). Oynanış sayıları eskisiyle aynı. Matkap = sivri burun, en geniş omuz, dar arka; üç kürk sırtı arasında açık yarıklar.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const Y = preload("res://scripts/combat/fx/yang_v2.gd")
const S = preload("res://scripts/combat/samehada_anim.gd")
const LG = preload("res://scripts/combat/style_legs.gd")
const KopekPoz = preload("res://scripts/actors/kopek_poz.gd")
const UP := Vector3.UP
const INU := [Color("493732"), Color("A87C60"), Color("F2D9AE")]
const AKP := [Color("8A776A"), Color("D8CBBB"), Color("FFFBF2")]
const PEN := [Color("D8B98A"), Color("F2D9AE"), Color("FFF8E8")]
const TOP := [Color("2A1B12"), Color("6E4A30"), Color("B98A5E")]

const MATKAP_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque, shadows_disabled;
""" + I.RENK + """
instance uniform float fade = 1.0;
instance uniform float acik = 0.0;
instance uniform float net = 1.0;
varying vec2 uv;
varying vec3 lp;
""" + I.GUR + """
void vertex() { uv = UV; lp = VERTEX; }
void fragment() {
	float y = uv.y;
	float ph = uv.x * 5.0 + y * 4.2;
	float f = fract(ph);
	float n = ivn(vec3(f * 11.0, y * 3.2, floor(mod(ph, 5.0)) * 5.0)) * 0.6 + ivn(vec3(f * 26.0, y * 7.0, 3.0)) * 0.4;
	float yar = 0.045 + 0.02 * sin(y * 9.0) + acik * 0.50 * smoothstep(0.06, 0.20, y) * smoothstep(0.75, 0.55, y);
	float kn = f + (n - 0.5) * 0.10;
	if (kn < yar * smoothstep(0.03, 0.22, y)) { discard; }
	float ark = 1.0 - smoothstep(0.62, 1.0, y) * 0.95;
	if (n > ark + 0.12 || n > fade * 1.25) { discard; }
	vec3 w = normalize((INV_VIEW_MATRIX * vec4(normalize(NORMAL) * (FRONT_FACING ? 1.0 : -1.0), 0.0)).xyz);
	float is = clamp(w.y * 0.5 + 0.5, 0.0, 1.0);
	float t = smoothstep(0.05, 0.95, f) * 0.62 + is * 0.30 + (n - 0.5) * 0.55;
	vec3 col = mix(c0, c1, smoothstep(0.18, 0.50, t));
	col = mix(col, c2, smoothstep(0.62, 0.92, t));
	float cz = smoothstep(0.86, 0.90, f) * smoothstep(0.985, 0.95, f) * smoothstep(0.03, 0.15, y) * smoothstep(0.85, 0.6, y);
	col = mix(col, c2 * 1.35, cz);
	col = mix(col, c2 * 1.1, smoothstep(0.10, 0.0, y) * 0.8);
	if (!FRONT_FACING) { col = c0 * 0.55; }
	col = mix(mix(vec3(dot(col, vec3(0.33))), c1, 0.5), col, 0.45 + 0.55 * net);
	ALBEDO = col;
}
"""

const OLUK_SH := """
shader_type spatial;
render_mode cull_disabled, depth_draw_opaque, specular_disabled, diffuse_lambert_wrap;
""" + I.RENK + """
instance uniform float bas = 1.0;
instance uniform float fade = 1.0;
varying vec3 lp;
""" + I.GUR + """
void vertex() { lp = VERTEX; }
void fragment() {
	float x = abs(UV.x * 2.0 - 1.0);
	float n = ivn(lp * 3.0) * 0.6 + ivn(lp * 9.0) * 0.4;
	float yirt = 0.70 + 0.30 * n;
	if (x > yirt || UV.y > bas || n > fade * 1.3) { discard; }
	float t = smoothstep(0.10, 0.62, x) * 0.75 + (n - 0.5) * 0.7 - smoothstep(0.72, 0.98, x) * 0.25;
	vec3 col = mix(c0, c1, smoothstep(0.12, 0.50, t));
	col = mix(col, c2, smoothstep(0.62, 0.95, t));
	ALBEDO = col * 0.85;
	EMISSION = col * 0.10;
	ROUGHNESS = 1.0;
}
"""

const IZ_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
""" + I.RENK + """
instance uniform float gecis = 0.0;
instance uniform float fade = 0.0;
float el(vec2 p, vec2 m, vec2 r) { return length((p - m) / r) - 1.0; }
void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	p.y = -p.y;
	float pa = el(p, vec2(0.0, -0.32), vec2(0.42, 0.30));
	float ay = min(el(p, vec2(0.02, -0.62), vec2(0.20, 0.22)), el(p, vec2(-0.04, 0.08), vec2(0.27, 0.42)));
	float d = mix(pa, ay, gecis);
	vec2 A[5];
	vec2 B[5];
	A[0] = vec2(-0.52, 0.10); A[1] = vec2(-0.20, 0.38); A[2] = vec2(0.20, 0.38); A[3] = vec2(0.52, 0.10); A[4] = vec2(0.52, 0.10);
	B[0] = vec2(-0.26, 0.66); B[1] = vec2(-0.08, 0.72); B[2] = vec2(0.06, 0.68); B[3] = vec2(0.17, 0.62); B[4] = vec2(0.26, 0.54);
	for (int i = 0; i < 5; i++) {
		vec2 r = mix(vec2(0.14, 0.21), vec2(i == 0 ? 0.095 : 0.062, i == 0 ? 0.12 : 0.085), gecis);
		d = min(d, el(p, mix(A[i], B[i], gecis), r));
	}
	ALBEDO = mix(c0, c1, smoothstep(-0.55, -0.05, d));
	ALPHA = smoothstep(0.06, -0.10, d) * fade * 0.85;
}
"""


static func _mat(kod: String, ad: String, pal: Array) -> ShaderMaterial:
	return I.cached("inu_%s_%s" % [ad, pal[1].to_html()], func(): return Y._mal(kod, "inu_" + ad, pal))


static func tuy(c) -> Array:   # köpek matkabı ve tutamlar sahibinin köpeğinin renginde
	var k: Color = InuzukaModels.COATS[InuzukaModels.coat_of(c)][0]
	return [k.darkened(0.55).lerp(INU[0], 0.35), k.lerp(INU[1], 0.12), k.lightened(0.45).lerp(INU[2], 0.35)]


static func _duz(v: Vector3) -> Vector3:
	var f := Vector3(v.x, 0.0, v.z)
	return f.normalized() if f.length() > 0.01 else Vector3.FORWARD


# ------------------------------------------------------------------ parçalar
## Matkap gövdesi: -Z burun. Omuz z=-0.35'te en geniş (1), arka z=+1.55'te dar.
static func _matkap_mesh() -> ArrayMesh:
	return I.cached("inu_matkap", func():
		var pr = [[-1.95, 0.015], [-1.72, 0.10], [-1.40, 0.27], [-1.05, 0.52], [-0.70, 0.80], [-0.35, 1.0], [0.0, 0.94], [0.40, 0.72], [0.80, 0.50], [1.20, 0.33], [1.60, 0.20], [1.95, 0.10]]
		var K = pr.size() * 2 - 1
		var A = 80
		var st = SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for j in K:
			var q = j / 2.0
			var a = pr[int(q)]
			var b = pr[mini(int(q) + 1, pr.size() - 1)]
			var fr = q - int(q)
			var z = lerpf(a[0], b[0], fr)
			var r = lerpf(a[1], b[1], fr)
			var v = float(j) / (K - 1)
			for i in A + 1:
				var u = float(i) / A
				var f = fposmod(u * 5.0 + v * 4.2, 1.0)
				var rr = r * (0.88 + 0.17 * smoothstep(0.0, 0.92, f) * (1.0 if f < 0.92 else (1.0 - f) / 0.08))
				st.set_uv(Vector2(u, v))
				st.add_vertex(Vector3(cos(u * TAU) * rr, sin(u * TAU) * rr, z))
		for j in K - 1:
			for i in A:
				var a = j * (A + 1) + i
				for q in [a, a + A + 1, a + 1, a + 1, a + A + 1, a + A + 2]:
					st.add_index(q)
		st.generate_normals()
		return st.commit())


static func _pence_mesh() -> ArrayMesh:   # dış yarıçapı tarayan pençe: arkaya kıvrılan hilal bıçak
	return I.cached("inu_pence", func():
		var P = []
		var R = []
		for i in 9:
			var s = i / 8.0
			var a = s * 1.7
			var r = 1.10 + 0.16 * sin(s * PI)
			P.append(Vector3(cos(a) * r, sin(a) * r, -0.45 + s * 0.95))
			R.append(0.075 * pow(sin(clampf(0.10 + s * 0.88, 0.0, 1.0) * PI), 0.8) + 0.003)
		return I.boru(P, R, 7, 0.45))


## kw: dar (yanal ölçek), boy (uzunluk ölçeği), pence (sayı), hiz (tur/sn)
static func matkap(r: float, pal: Array, kw := {}) -> Node3D:
	var k = Node3D.new()
	var d = Node3D.new()
	k.add_child(d)
	k.set_meta("don", d)
	var g = I.mi(_matkap_mesh(), _mat(MATKAP_SH, "matkap", pal))
	d.add_child(g)
	g.name = "Govde"
	var n = int(kw.get("pence", 3))
	for i in n:
		var p = I.mi(_pence_mesh(), I.mat("govde", PEN))
		d.add_child(p)
		p.rotation.z = TAU * i / n
	d.scale = Vector3(r * float(kw.get("dar", 1.0)), r * float(kw.get("dar", 1.0)), r * float(kw.get("boy", 1.0)))
	var kd := [d]
	var hz = float(kw.get("hiz", 5.5)) * TAU
	k.ready.connect(func():
		var tw = Game.safe_loops(k.create_tween())
		tw.tween_callback(func():
			var dd = VFX.canli(kd)
			if dd != null:
				dd.rotation.z -= hz / 60.0)
		tw.tween_interval(1.0 / 60.0))
	return k


static func govde(k: Node3D) -> MeshInstance3D:
	return k.get_meta("don").get_node("Govde")


static func boya(k: Node3D, param: String, v: float) -> void:
	if k != null and is_instance_valid(k):
		for x in k.get_meta("don").get_children():
			(x as GeometryInstance3D).set_instance_shader_parameter(param, v)


## Gövdenin arkasında sarmal kuyruk izi. H: son konumlar (yeni sonda) [zaman, konum]
static func kuyruk(pj, H: Array, dur: float, r: float, faz: float, pal: Array, en := 0.16, egim := 0.0) -> void:
	var bas = Combat.saat_ms()
	I.serit(pj, dur, en, pal, func(u: float) -> Array:
		var now = (Combat.saat_ms() - bas) / 1000.0
		var o = []
		for i in H.size() - 1:
			var A = H[i]
			var B = H[i + 1]
			if now - B[0] > 0.34:
				continue
			var nn = clampi(int(ceil((B[0] - A[0]) * 26.0 / 0.35)), 1, 8)
			for k in nn:
				var w = float(k) / nn
				var tt = lerpf(A[0], B[0], w)
				var y = maxf(0.0, now - tt)
				if y > 0.34:
					continue
				var a = faz + tt * 26.0
				var rr = r * (0.25 + 1.0 * clampf(1.0 - y / 0.34, 0.0, 1.0))
				var yn: Vector3 = (A[2] as Vector3).lerp(B[2], w)
				var x = yn.cross(UP).normalized()
				o.append((A[1] as Vector3).lerp(B[1], w) + (x * cos(a) + UP * sin(a)) * rr + (x * sin(egim) + UP * absf(sin(egim))) * y * 3.0)
		return o, {"sa": func(u: float, s: float): return s * (1.0 - smoothstep(0.85, 1.0, u))})


## Zeminde oluk: koyu oyuk, iki yanda kabarmış toprak sırtı
static func oluk(pj, a: Vector3, b: Vector3, w: float, sn: float, kal := 3.0, yuk := 0.16) -> void:
	var L = a.distance_to(b)
	if L < 0.2:
		return
	var d = _duz(b - a)
	var x = d.cross(UP)
	var N = clampi(int(L * 1.6), 5, 40)
	var st = SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var pr = [[-1.0, 0.0], [-0.72, 1.0], [-0.42, 0.10], [0.0, 0.0], [0.42, 0.10], [0.72, 1.0], [1.0, 0.0]]
	for i in N + 1:
		var s = float(i) / N
		var uc = minf(1.0, minf(s, 1.0 - s) * 6.0 + 0.15)
		var m = a.lerp(b, s) + x * sin(s * L * 1.3) * w * 0.10
		for q in pr:
			var p = m + x * q[0] * w * (0.75 + 0.25 * uc) * (1.0 + 0.10 * sin(i * 2.1 + q[0] * 3.0))
			st.set_uv(Vector2(q[0] * 0.5 + 0.5, s))
			st.add_vertex(Vector3(p.x, Game.jutsu_floor_at(p).y + 0.03 + q[1] * yuk * uc * (0.7 + 0.5 * fposmod(sin(i * 12.9 + q[0]) * 43.7, 1.0)), p.z) - a)
	for i in N:
		for k in pr.size() - 1:
			var q = i * pr.size() + k
			for z in [q, q + pr.size(), q + 1, q + 1, q + pr.size(), q + pr.size() + 1]:
				st.add_index(z)
	st.generate_normals()
	var n = I.mi(st.commit(), _mat(OLUK_SH, "oluk", TOP))
	I.koy(pj, n, a)
	I.git(n, "bas", 0.0, 1.02, maxf(0.03, sn))
	I.git(n, "fade", 1.0, 0.0, 1.0, kal)
	I.sil(n, kal + 1.05)


static func yirtik(pj, p: Vector3, d: Vector3, s := 1.0, n := 4) -> void:   # pençe yarıkları: paralel, boyları eşitsiz
	var V = LazyFx.g("IntonV2")
	var x = d.cross(UP).normalized()
	var ek = (UP * 0.85 + x * (0.6 if randf() < 0.5 else -0.6)).normalized()
	var yn = ek.cross(d).normalized()
	for k in n:
		var o = p + yn * (k - (n - 1) * 0.5) * 0.17 * s - d * 0.15
		var L = [0.62, 0.85, 0.78, 0.50, 0.4][k % 5] * s
		V.ciz(pj, o + ek * L, o - ek * L, 0.22, 0.085 * s, PEN, 0.0, k * 0.018)
	tutam(pj, p, 5, 3.4, 0.6, d)


static func _tutam_mesh() -> ArrayMesh:
	return I.cached("inu_tutam", func(): return I.boru([Vector3.ZERO, Vector3(0.10, 0.34, 0), Vector3(0.05, 0.70, 0), Vector3(-0.14, 1.0, 0)], [0.10, 0.17, 0.11, 0.004], 7, 0.45))


static func tutam(pj, p: Vector3, n: int, hiz: float, dur: float, yon := Vector3.ZERO, pal := AKP, s := 0.13) -> void:   # savrulan kürk tutamları
	I.sac(pj, _tutam_mesh(), pal, p, n, hiz, dur, s, {"dus": 3.0, "yon": yon, "r": 0.2})


static func toz(pj, p: Vector3, d: Vector3, r := 0.7) -> void:   # iki yanal toz sırtı
	var x = d.cross(UP).normalized()
	for sg in [-1.0, 1.0]:
		Y._toz(pj, p + x * sg * r * 0.5 + UP * 0.15, r, 0.6, x * sg * r * 1.5 - d * 0.6 + UP * 0.25, Y.YER, 0.6)


static func pati_izi(pj, p: Vector3, yaw: float, r: float, kal := 1.6) -> MeshInstance3D:
	var n = I.mi(I.cached("inu_iz", func():
		var q = PlaneMesh.new()
		q.size = Vector2(2, 2)
		return q), _mat(IZ_SH, "iz", [Color("1E130D"), Color("4B3222"), Color("8E6A46")]))
	I.koy(pj, n, pj.gp(p) + UP * 0.05)
	n.rotation.y = yaw
	n.scale = Vector3.ONE * r
	I.git(n, "fade", 0.0, 1.0, 0.04)
	I.git(n, "fade", 1.0, 0.0, 0.5, kal)
	I.sil(n, kal + 0.55)
	return n


## Dört ayak duruşu: kalça omuzdan yukarıda, parmak uçları yere yay gibi basar
static func dort_ayak(c: Node3D, L: float, yay := 0.0) -> void:
	var o = Y._ov(c)
	if o == null:
		return
	var B1 = {"LeftUpperLeg": Vector3(0.28, -0.74, 0.60), "LeftLowerLeg": Vector3(0.05, -0.74, -0.67), "LeftFoot": Vector3(0.05, -0.78, 0.62),
		"RightUpperLeg": Vector3(-0.30, -0.86, 0.38), "RightLowerLeg": Vector3(-0.05, -0.70, -0.71), "RightFoot": Vector3(-0.08, -0.82, 0.57)}
	var R = {"RightUpperArm": Vector3(-0.30, -0.93, 0.18), "RightLowerArm": Vector3(-0.02, -0.97, 0.22)}
	var Lk = {"LeftUpperArm": Vector3(0.30, -0.93, 0.18), "LeftLowerArm": Vector3(0.02, -0.97, 0.22)}
	var R2 = {"RightUpperArm": Vector3(-0.52, -0.72, 0.05), "RightLowerArm": Vector3(0.18, -0.88, 0.42)}   # dirsek dışa kırılıp yayı yutar
	var L2 = {"LeftUpperArm": Vector3(0.52, -0.72, 0.05), "LeftLowerArm": Vector3(-0.18, -0.88, 0.42)}
	var u = Vector3(0, 0, 1)
	var K = [S._k(0.0, 0.30, 0, 20, u, S._a(R, Lk), LG.FIGHT), S._k(0.12, 0.90, 0, 128, u, S._a(R2, L2), B1),
		S._k(0.24, 0.72, 0, 116, u, S._a(R, Lk), B1), S._k(maxf(0.3, L - 0.10), 0.78, 0, 120, u, S._a(R, Lk), B1), S._k(L, 0.5, 0, 60, u, S._a(R, Lk), LG.SHIFT)]
	for i in range(1, 4):
		K[i]["neck"] = -115.0   # sırt yatay, bakış önde
	o.play_keys({"len": L, "hit": 0.14, "keys": K}, 1.0)
	var ko := [o]
	PathJutsu.get_pinst().after(L + 0.02, func():
		if is_instance_valid(c) and ko[0] != null:
			ko[0].stop_keys())


static func havla(p: Vector3, pit := 1.0) -> void:
	Sfx.play("growl", p, pit)
	Sfx.play("whoosh", p, 1.5 * pit, 0.5)


# ================================================================== 114 Ninken Kuchiyose
static func ninken(pj, c: Node3D, _t: Node3D) -> void:
	for n in c.get_tree().get_nodes_in_group("ninken"):
		if n.get("owner_f") != c:
			continue
		if n.has_meta("jujin"):                         # köpek şu an senin klonun: çağrı yeni köpek doğurmaz
			if c is Player:
				Hud.msg("Ninkenin şu an Jūjin Bunshin klonu; klon bitince yanına döner.", Color(0.95, 0.75, 0.6))
			return
		n.queue_free()
	var K = LazyFx.g("KuchiFX").al(LazyFx.g("KuchiFX").CAGRI).K   # bütün çağrılar aynı eski mührü kullanır
	var p: Vector3 = pj.gp(c.global_position + c.global_transform.basis.x * 2.0)
	K.muhur(pj, K.avuc(pj, c), c.facing, 2.2)
	Sfx.play("poof", p, 1.1)
	var d = LazyFx.g("Ninken").new()
	d.owner_f = c
	c.get_tree().current_scene.add_child(d)
	d.global_position = p
	d.facing = c.facing
	d.vis.rotation.y = c.facing
	inis(pj, d)
	if c is Player:
		Hud.msg("Ninken yanında! Düşmanlara birlikte saldırırsınız.", Color(0.9, 0.8, 0.6))


## Köpek kısa bir yayla iner: ön pati basar, bilek geriye esner, göğüs alçalır, kalça yukarıda; sonra boyun öne uzanıp koklar
static func inis(pj, d: Node3D) -> void:
	var kv := [d.vis]
	var kd := [d]
	var IN = 0.26
	d.vis.position = Vector3(0, 0.9, 0)
	var geri = Basis(UP, d.facing) * Vector3(0, 0, 1.1)
	d.vis.create_tween().tween_method(func(u: float):
		var v = VFX.canli(kv)
		if v != null:
			v.position = geri * (1.0 - u) + UP * (0.15 * (1.0 - u) + sin(u * PI * 0.9 + 0.3) * 0.62 * (1.0 - u)), 0.0, 1.0, IN)
	KopekPoz.tak(d.vis, func(t: float) -> Dictionary:
		var e = t - IN
		var hv = 1.0 - smoothstep(-0.06, 0.04, e)   # havada: ön ayaklar uzanmış, arka itişte
		var bs = smoothstep(-0.02, 0.05, e) * (1.0 - smoothstep(0.16, 0.42, e))   # basış
		var kk = smoothstep(0.42, 0.62, e) * (1.0 - smoothstep(1.25, 1.5, e))   # koklama
		var ty = sin(e * 7.0) * 0.32 * kk
		var h = d.height if is_instance_valid(d) else 0.4
		var o = {"root": [Vector3(hv * 0.18 - bs * 0.24 - kk * 0.12, 0, 0), UP * -0.03 * bs * h], "chest": Vector3(-bs * 0.22 - kk * 0.10, ty * 0.25, 0),
			"neck_1": Vector3(-kk * 0.72 + bs * 0.25, ty * 0.5, 0), "neck_2": Vector3(kk * 0.10, ty * 0.6, 0), "head": Vector3(kk * 0.26 + bs * 0.10, ty * 0.4, 0), "tail_1": Vector3(bs * 0.6 + hv * 0.2, -ty * 1.6 + bs * 0.5, 0), "tail_2": Vector3(bs * 0.3, -ty * 1.3, 0), "tail_3": Vector3(0, -ty * 1.1, 0)}
		for sd in ["L", "R"]:
			o["fl_scap." + sd] = [Vector3(hv * 0.5, 0, 0), UP * 0.05 * bs * h]   # yüklenirken kürek kemiği yukarı kayar
			o["fl_upper." + sd] = Vector3(hv * 0.35 - bs * 0.10, 0, 0)
			o["fl_meta." + sd] = Vector3(bs * 0.45, 0, 0)
			o["fl_paw." + sd] = Vector3(bs * 0.55 - hv * 0.5, 0, 0)
			o["hl_thigh." + sd] = Vector3(-hv * 0.7, 0, 0)
			o["hl_shin." + sd] = Vector3(-hv * 0.3, 0, 0)
		return o, IN + 1.5)
	pj.after(IN, func():
		var x = VFX.canli(kd)
		if x == null:
			return
		var f = x.face_dir()
		var sd = f.cross(UP)
		var h = maxf(0.35, x.height)
		for k in 2:
			var q = x.global_position + f * 0.42 * h + sd * (0.13 if k else -0.13) * h
			pati_izi(pj, q, x.facing, 0.085 + 0.06 * h, 2.2)
			Y._toz(pj, pj.gp(q) + UP * 0.08, 0.35, 0.45, f * 0.4 + UP * 0.1, Y.YER, 0.6)
		tutam(pj, x.global_position + UP * 0.4 * h, 5, 1.4, 0.7, UP, tuy(x.owner_f), 0.08)
		Sfx.play("growl", x.global_position, 1.25))


# ================================================================== 115 Gatsūga
static func gatsuga(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 22.0)
	var aim = Jutsu._aim_flat(c, t)
	var p: Vector3 = tt.global_position if tt else c.global_position + aim * 12.0
	var B = []   # iki matkap birbirini görür: önde olanın rengi net kalır
	_kosu(pj, c, p, 1.0, 1.35, 1.0, null, B)
	for n in pj.get_tree().get_nodes_in_group("ninken"):
		if n.get("owner_f") == c and not n.dead:
			_kosu(pj, n, p, -1.0, 1.2, 0.6, c, B)
	Sfx.play("wind", c.global_position, 1.6)
	havla(c.global_position, 1.0)


static func _kosu(pj, node: Node3D, p: Vector3, side: float, size: float, mul: float, owner_c: Node3D, B: Array) -> void:
	var jid = "gatsuga"
	var c: Node3D = owner_c if owner_c else node
	var form = 0.22
	var pal = tuy(owner_c) if owner_c != null else INU
	var drill = matkap(0.92 * size, pal, {"hiz": 5.5 * side, "dar": 0.92 if owner_c else 1.0})
	drill.top_level = true
	node.add_child(drill)
	boya(drill, "fade", 0.0)
	B.append([drill, 0.0])
	var ben = B.size() - 1
	var vis: Node3D = node.get("model") if node.get("model") else node.get("vis")
	var start: Vector3 = node.global_position
	var yn0 = _duz(p - start)
	var egim = side * 0.26   # iki silüet ayrı eğik
	drill.global_position = start + UP * 1.0 * size
	drill.look_at(drill.global_position + yn0, UP)
	# itişi arka bacak başlatır: çömel → burun eksene yatar → matkap burundan arkaya kapanır
	if owner_c == null:
		dort_ayak(node, form)
	var kv := [vis]
	var kdr := [drill]
	var rx0 = vis.rotation.x if vis != null else 0.0
	node.create_tween().tween_method(func(u: float):
		var v = VFX.canli(kv)
		if v != null and u > 0.45:
			v.rotation.x = rx0 - (u - 0.45) * 1.1
		boya(VFX.canli(kdr), "fade", smoothstep(0.35, 1.0, u)), 0.0, 1.0, form)
	pj.after(form, func():
		if is_instance_valid(vis):
			vis.visible = false
			vis.rotation.x = rx0
		Y._tas(pj, pj.gp(start), 6, 4.5, 0.07, -yn0)
		Y._toz(pj, pj.gp(start) + UP * 0.2, 0.9, 0.6, -yn0 * 1.6 + UP * 0.3))
	var d0: Vector3 = (p - start)
	d0.y = 0
	d0 = d0.normalized() if d0.length() > 0.1 else Vector3.FORWARD
	# yol: başlangıç -> hedefin 5 m ötesi -> çapraz geri dönüş -> yeniden geçiş
	var pts = [start, p + d0 * 5.0, p + d0.rotated(UP, side * 2.5) * 5.0, p + d0.rotated(UP, -side * 0.6) * 5.5]
	var lens = []
	var total = 0.0
	for i in pts.size() - 1:
		var Ln = (pts[i + 1] as Vector3).distance_to(pts[i])
		lens.append(Ln)
		total += Ln
	var hitd = {}
	var dur = 0.95
	for i in pts.size() - 1:   # geçiş başına oluk
		var on = 0.0
		for q in i:
			on += lens[q]
		pj.after(form + dur * on / total, func():
			oluk(pj, pj.gp(pts[i]), pj.gp(pts[i + 1]), 0.62 * size, dur * lens[i] / total, 3.0, 0.14)
			var dd = _duz(pts[i + 1] - pts[i])
			toz(pj, pj.gp(pts[i]), dd, 0.7 * size))
	var H = []
	var t0 = Combat.saat_ms()
	kuyruk(pj, H, form + dur + 0.25, 0.75 * size, 0.0, PEN, 0.15, side * 0.5)
	kuyruk(pj, H, form + dur + 0.25, 0.55 * size, PI, pal, 0.26, side * 0.5)
	var kn := [node]
	var tw = node.create_tween()
	tw.tween_interval(form)
	tw.tween_method(func(u: float):
		var dr = VFX.canli(kdr)
		var nd = VFX.canli(kn)
		if nd == null or dr == null:
			return
		var dist = u * total
		var i = 0
		while i < lens.size() - 1 and dist > lens[i]:
			dist -= lens[i]
			i += 1
		var a: Vector3 = pts[i]
		var b: Vector3 = pts[i + 1]
		var q = a.lerp(b, clampf(dist / maxf(0.01, lens[i]), 0.0, 1.0))
		q.y = pj.gp(q).y
		nd.global_position = q
		var dv = (b - a)
		dv.y = 0
		dr.global_position = q + UP * 1.0 * size
		if dv.length() > 0.01:
			dr.look_at(dr.global_position + dv.normalized() + UP * sin(u * 18.0 + side) * 0.10, UP)
			dr.rotate_object_local(Vector3(0, 0, 1), egim)
		H.append([(Combat.saat_ms() - t0) / 1000.0, dr.global_position + _duz(dv) * -0.9 * size, _duz(dv)])
		if H.size() > 40:
			H.pop_front()
		B[ben][1] = -q.distance_to(p)   # kesişmede hedefe yakın olan önde
		var en = true
		for w in B.size():
			if w != ben and is_instance_valid(B[w][0]) and B[w][1] > B[ben][1]:
				en = false
		dr.get_meta("don").get_node("Govde").set_instance_shader_parameter("net", 1.0 if en or B.size() < 2 else 0.35)
		for f in pj.get_tree().get_nodes_in_group("fighters"):
			if Combat.hostile(c, f) and not f.is_dead() and f.global_position.distance_to(q) < 1.6 * size + f.radius:
				var key = "%d_%d" % [f.get_instance_id(), i]   # her geçişte bir kez çarpar
				if not hitd.has(key):
					hitd[key] = true
					f.take_hit(pj.inf(c, jid, 0.55 * mul, {"knock": 8.0, "launch": 3.0, "kind": "heavy", "hitstop": 0.04, "dir": dv.normalized() if dv.length() > 0.01 else Vector3.FORWARD, "attacker": c}))
					yirtik(pj, f.global_position + UP * 1.1, _duz(dv), 1.0, 4), 0.0, 1.0, dur)
	tw.tween_callback(func():
		var dr = VFX.canli(kdr)
		if dr != null:
			tutam(pj, dr.global_position, 9, 3.0, 0.7, UP, pal)
			dr.queue_free()
		if is_instance_valid(vis):
			vis.visible = true
		var nd = VFX.canli(kn)
		if nd != null:   # iniş ayak / pati temasıyla
			Y._toz(pj, pj.gp(nd.global_position) + UP * 0.15, 0.8, 0.5, _duz(pts[3] - pts[2]) * 0.8)
			if owner_c == null:
				dort_ayak(nd, 0.30)
		if node is Player:
			node.combat.action = "")
	if node is Player:
		node.combat.action = "cast"
		node.combat.t = -10.0


# ================================================================== 116 Jūjin Bunshin
static func jujin_bunshin(pj, c: Node3D, _t: Node3D) -> void:
	var dg = ClanMech.jujin_take(c)   # yalnız kendi köpeği; yoksa klon yok
	if dg == null:
		if c is Player:
			Hud.msg("Jūjin Bunshin için ninkenin yanında olmalı.", Color(0.95, 0.75, 0.6))
		return
	var g: Vector3 = pj.gp(dg.global_position)
	var yaw = float(c.facing)
	var f = c.face_dir()
	var sd = f.cross(UP)
	# pati izleri insan ayağına dönüşür
	for k in 4:
		var q = g + f * (0.34 if k < 2 else -0.22) + sd * (0.17 if k % 2 else -0.17)
		pj.after(k * 0.035, func():
			var n = pati_izi(pj, q, yaw, 0.17, 1.5)
			I.git(n, "gecis", 0.0, 1.0, 0.24, 0.14)
			if k < 2:
				n.create_tween().tween_property(n, "scale", Vector3(0.21, 0.21, 0.25), 0.3)
			else:
				I.git(n, "fade", 1.0, 0.0, 0.2, 0.18))
	# köpeğin kendi silüeti ayağa kalkarken kürkü sarmal halinde soyulur
	var sil = InuzukaModels.bl_dog("small" if dg.height < 0.45 else "big", dg.height * 1.3, InuzukaModels.coat_of(c))
	var sr: Node3D = sil["root"]
	pj.get_tree().current_scene.add_child(sr)
	sr.global_position = g
	sr.rotation.y = yaw
	KopekPoz.tak(sr, func(t: float) -> Dictionary:
		var k = smoothstep(0.05, 0.34, t)
		return {"root": [Vector3(k * 1.15, 0, 0), UP * k * 0.25], "neck_1": Vector3(-k * 0.6, 0, 0), "head": Vector3(-k * 0.5, 0, 0), "fl_upper.L": Vector3(-k * 0.6, 0, 0), "fl_upper.R": Vector3(-k * 0.6, 0, 0)}, 0.6)
	sr.create_tween().tween_property(sr, "scale", Vector3(0.55, 1.15, 0.55), 0.12).set_delay(0.26)
	pj.free_after(0.38, sr)
	var T = []
	for i in 34:
		T.append([i * TAU / 34.0 * 3.0 + randf() * 0.5, randf(), randf_range(0.8, 1.3)])
	I.suru(pj, _tutam_mesh(), tuy(c), 34, 0.85, func(i: int, u: float) -> Array:
		var q = T[i]
		var h = q[1]
		var a = q[0] + u * 7.0
		var ac = smoothstep(0.42, 1.0, u)
		var r = lerpf(0.55, 0.34, smoothstep(0.0, 0.4, u)) + ac * 1.2 * q[2]
		var dr = Vector3(cos(a), 0, sin(a))
		var y = (Vector3(-sin(a), 0, cos(a)) * 0.8 + UP * 0.7 * (1.0 - ac * 1.4)).normalized()
		var b = Basis(Quaternion(UP, y)) if y.y > -0.99 else Basis.IDENTITY
		return [Transform3D(b * Basis.from_scale(Vector3(0.22, 0.34, 0.22) * q[2] * minf(1.0, u * 8.0)), g + dr * r + UP * (0.15 + h * 1.55 * smoothstep(0.0, 0.45, u) - ac * ac * 0.7)), fmod(i * 0.37, 1.0), 1.0 - smoothstep(0.7, 1.0, u)])
	Y._toz(pj, g + UP * 0.15, 0.8, 0.55, UP * 0.2)
	var cl = ShadowClone.new()
	cl.team = c.team
	cl.look = c.model.look.duplicate()
	cl.life = 20.0
	cl.set_meta("no_smoke", true)
	pj.get_tree().current_scene.add_child(cl)
	cl.global_position = g
	ClanMech.jujin_watch(dg, cl, 20.0)
	var kc := [c]
	var kk := [cl]
	if cl.get("model"):
		cl.model.visible = false
	pj.after(0.32, func():
		var x = VFX.canli(kk)
		var cc = VFX.canli(kc)
		if x != null and x.get("model"):
			x.model.visible = true
		for q in [x, cc]:   # iki kopya aynı çömelmede buluşur
			if q != null:
				dort_ayak(q, 0.75))
	pj.after(0.20, func():
		var x = VFX.canli(kk)
		if x != null:
			LazyFx.g("Clan4FXA")._claws(pj, x, 19.7, 0.08))
	havla(g, 1.1)
	Hud.msg("Jūjin Bunshin: ninken sana dönüştü", Color(0.95, 0.75, 0.6))


# ================================================================== 117 Shikyaku no Jutsu
static func shikyaku_no_jutsu(pj, c: Node3D, _t: Node3D) -> void:
	if c is Player:
		Buffs.add("shikyaku", 20.0, {"speed": 1.18, "melee": 1.18})
	dort_ayak(c, 0.95)
	LazyFx.g("Clan4FXA")._claws(pj, c, 20.0, 0.075)
	var kc := [c]
	pj.after(0.14, func():   # parmak uçları yere yay gibi basar: beş kısa çizik, küçük toz
		var cc = VFX.canli(kc)
		if cc == null:
			return
		var f = cc.face_dir()
		var sd = f.cross(UP)
		for h in ["RightHand", "LeftHand"]:
			var p = pj.gp(I.kemik(cc, h, 0.1) + f * 0.10)
			for k in 4:
				var o = p + sd * (k - 1.5) * 0.045
				oluk(pj, pj.gp(o), pj.gp(o - f * 0.34 - sd * (k - 1.5) * 0.02), 0.022, 0.08, 3.0, 0.02)
			Y._toz(pj, p + UP * 0.06, 0.34, 0.45, f * 0.5 + UP * 0.12, Y.YER, 0.6)
		tutam(pj, cc.global_position + UP * 0.8, 6, 1.6, 0.6, UP, INU, 0.07))
	var o = Y._ov(c)
	var st0 = float(o.stoop) if o != null else 0.0
	var son := [c.global_position]
	pj.every(20.0, 0.12, func(i, _k):   # koşarken gövde öne kapanır, eller sırayla yere değer
		var cc = VFX.canli(kc)
		if cc == null or not pj.live(cc):
			return
		var v = (cc.global_position - son[0]) / 0.12
		son[0] = cc.global_position
		v.y = 0.0
		var hizli = v.length() > 3.0 and i > 8
		if o != null and is_instance_valid(cc):
			o.stoop = lerpf(o.stoop, st0 + (0.62 if hizli else 0.22), 0.35)
		if hizli and i % 2 == 0:
			var f = _duz(v)
			var q = pj.gp(cc.global_position + f * 0.55 + f.cross(UP) * (0.18 if i % 4 == 0 else -0.18))
			Y._toz(pj, q + UP * 0.05, 0.28, 0.35, -f * 0.5 + UP * 0.1, Y.YER, 0.5)
			I.sac(pj, I.kiymik_mesh(), TOP, q, 3, 2.2, 0.35, 0.03, {"dus": 9.0, "yon": -f + UP}), func():
		if o != null and VFX.canli(kc) != null:
			o.stoop = st0)
	havla(c.global_position, 1.3)


# ================================================================== 118 Tsūga
static func tsuga(pj, c: Node3D, t: Node3D) -> void:
	const ID := "tsuga"
	var chain = []
	var tt = pj.tg(c, t, 14.0)
	var kc := [c]
	var V = LazyFx.g("IntonV2")
	var drill = matkap(0.52, INU, {"boy": 1.45, "pence": 2, "hiz": 7.0})
	c.add_child(drill)
	drill.top_level = true
	boya(drill, "fade", 0.0)
	# burgunun önünde bir an açılan tek pençe dizisi
	var diz = Node3D.new()
	drill.add_child(diz)
	diz.position = Vector3(0, 0, -0.85)
	for k in 4:
		var m = I.mi(I.cached("inu_tirnak", func(): return I.boru([Vector3(0, 0.02, 0.25), Vector3(0, 0.16, -0.02), Vector3(0, 0.17, -0.34), Vector3(0, 0.05, -0.66), Vector3(0, -0.10, -0.82)], [0.030, 0.055, 0.048, 0.024, 0.002], 8, 0.55)), I.mat("govde", PEN))
		diz.add_child(m)
		m.rotation = Vector3(0, 0, (k - 1.5) * -0.42)
		m.scale = Vector3.ONE * (1.25 - absf(k - 1.4) * 0.14)
	var kd := [drill]
	var kz := [diz]
	var H = []
	var t0 = Combat.saat_ms()
	kuyruk(pj, H, 1.6, 0.42, 0.0, PEN, 0.10, 0.25)
	var follow = Game.safe_loops(drill.create_tween())
	follow.tween_callback(func():
		var cc = VFX.canli(kc)
		var dr = VFX.canli(kd)
		if cc == null or dr == null:
			return
		dr.global_position = cc.global_position + UP * 1.0
		var v: Vector3 = cc.velocity if "velocity" in cc else Vector3.ZERO
		v.y = 0
		var hz = v.length()
		if hz < 1.0:
			v = cc.face_dir()
		dr.look_at(dr.global_position + v.normalized(), UP)
		if hz > 4.0:
			H.append([(Combat.saat_ms() - t0) / 1000.0, dr.global_position - v.normalized() * 0.7, v.normalized()])
			if H.size() > 40:
				H.pop_front())
	follow.tween_interval(0.016)
	var st = {"done": false}
	var reveal = func():
		if not st["done"]:
			st["done"] = true
			var dr = VFX.canli(kd)
			if dr != null:
				tutam(pj, dr.global_position, 7, 2.6, 0.6, UP, INU, 0.10)
				dr.queue_free()
			var cc = VFX.canli(kc)
			if cc != null:
				Y._toz(pj, pj.gp(cc.global_position) + UP * 0.12, 0.6, 0.45, cc.face_dir() * 0.6)
		var c2 = VFX.canli(kc)
		if c2 != null and c2.get("model"):
			c2.model.visible = true
	c.get_tree().create_timer(2.0).timeout.connect(reveal)   # emniyet: kombo kesilse de beden en geç 2 sn sonra görünür
	var step = func(next_t):
		var cc = VFX.canli(kc)
		var dr = VFX.canli(kd)
		if cc == null:
			return
		var p0 = pj.gp(cc.global_position)
		if dr != null:
			for x in dr.get_meta("don").get_children():
				I.git(x, "fade", 0.0, 1.0, 0.10, 0.06)
			var dz = VFX.canli(kz)
			dz.scale = Vector3.ONE * 0.2
			var tw = dz.create_tween()
			tw.tween_property(dz, "scale", Vector3.ONE, 0.05)   # bir an açık durur
			tw.tween_interval(0.13)
			tw.tween_property(dz, "scale", Vector3(0.25, 0.25, 1.1), 0.10)
		var son := [p0, 0]
		Jutsu._dash(cc, next_t, 0.45, 26.0, func(pt):
			var c3 = VFX.canli(kc)
			if c3 == null:
				return
			if not st["done"]:
				c3.model.visible = false   # kanon: beden matkabın içinde görünmez
			var g = pj.gp(c3.global_position)
			if g.distance_to(son[0]) > 2.6:
				oluk(pj, son[0], g, 0.26, 0.06, 1.8, 0.07)
				son[0] = g
			for h in pj.hit(c3, pt, 1.4, pj.inf(c3, ID, 1.0, {"knock": 10.0, "launch": 4.0, "kind": "heavy"}), chain):
				chain.append(h)
				yirtik(pj, h.global_position + UP * 1.1, _duz(c3.face_dir()), 1.15, 4))
	step.call(tt)
	pj.every(1.4, 0.47, func(i, _k):
		var cc = VFX.canli(kc)
		if i == 0 or cc == null:
			return
		var nxt = null
		for e in pj.enemies_near(cc, cc.global_position, 9.0):
			if not e in chain:
				nxt = e
		if nxt:
			step.call(nxt), reveal)
	Sfx.play("wind", c.global_position, 1.8)
	havla(c.global_position, 1.2)


# ================================================================== 119 Garōga / 122 Chō Garōga
static func _mermi(pj, c: Node3D, id: String, from: Vector3, dir: Vector3, homing: Node3D, olcek: float, mul: float, pal: Array, sg: float) -> Projectile:
	var g := Node3D.new()
	var R = 1.45 * olcek
	var m = matkap(R / maxf(1.0, VFX.yog), pal, {"hiz": 4.4 * sg, "boy": 1.12})
	g.add_child(m)
	m.name = "M"
	# açık kesit: dönen çizgilerin içinde kurdun başı kısa süre seçilir
	var kt = InuzukaModels.bl_dog("big", 2.3 * olcek, InuzukaModels.coat_of(c))
	var kr: Node3D = kt["root"]
	m.add_child(kr)
	kr.position = Vector3(0, -1.55 * olcek, 0.15)
	if kt["anim"]:
		kt["anim"].play("run")
		kt["anim"].speed_scale = 2.0
	KopekPoz.tak(kr, func(_t: float) -> Dictionary: return {"neck_1": Vector3(-0.35, 0, 0), "head": Vector3(0.15, 0, 0), "jaw": Vector3(-0.45, 0, 0), "tail_1": Vector3(0.5, 0, 0)})
	var pr = pj.shot(c, from, dir, 30.0, g, pj.inf(c, id, mul, {"knock": 18.0, "launch": 7.0, "kind": "heavy", "pierce_guard": true, "bleed": 2.0}), homing, true, 1.4,
		func(pos: Vector3, _e):
			yirtik(pj, pos, _duz(dir), 1.7 * olcek, 5)
			toz(pj, pj.gp(pos), _duz(dir), 1.3 * olcek)
			Y._tas(pj, pj.gp(pos), 9, 7.0, 0.13))
	var gv = govde(m)
	gv.set_instance_shader_parameter("acik", 1.0)
	I.git(gv, "acik", 1.0, 0.0, 0.16, 0.30)
	pj.free_after(0.48, kr)
	if pr:
		pr.radius = 1.6 * olcek
	return pr


## beden matkabın içinde; iki matkabın iz, oluk ve yanal toz sırtları burada sürülür
static func _bin(pj, c: Node3D, id: String, prs: Array, dur: float, olcek: float) -> void:
	var wolf = c.get_meta("inu_wolf") if c.has_meta("inu_wolf") else null
	if is_instance_valid(wolf):
		wolf.visible = false
	c.set_meta("inu_drilling", true)
	if c.get("model"):
		c.model.visible = false
	var kc := [c]
	var kw := [wolf]
	var cho = id == "cho_garoga"
	var pw = tuy(c)
	var HH = [[], []]
	var t0 = Combat.saat_ms()
	for q in 2:
		kuyruk(pj, HH[q], dur + 0.25, 1.15 * olcek, q * PI, PEN, 0.24 * olcek, 0.4 * (1 - q * 2))
		kuyruk(pj, HH[q], dur + 0.25, 0.9 * olcek, q * PI + 1.6, INU if q == 0 else tuy(c), 0.40 * olcek, 0.4 * (1 - q * 2))
	var son := [pj.gp(c.global_position)]
	var yn := [_duz(c.face_dir())]
	pj.every(dur, 1.0 / 60.0, func(k, _kk):
		var cc = VFX.canli(kc)
		var sum = Vector3.ZERO
		var n = 0
		for pr in prs:
			if is_instance_valid(pr):
				sum += pr.global_position
				n += 1
				yn[0] = pr.vel.normalized() if pr.vel.length() > 0.1 else yn[0]
		if n == 0:
			return
		var m = sum / n
		var x = yn[0].cross(UP).normalized()
		var y = x.cross(yn[0])
		var el = (Combat.saat_ms() - t0) / 1000.0
		for q in prs.size():
			var pr = prs[q]
			if not is_instance_valid(pr):
				continue
			var g = pr.find_child("M", true, false)
			var p: Vector3 = pr.global_position
			if cho and g != null:   # iki burun aynı eksene sarılır, uçlar sırayla öne geçer
				var kap = smoothstep(0.0, 0.18, el)
				var a = el * 9.0 + q * PI
				p = p.lerp(m + (x * cos(a) + y * sin(a)) * 1.05 * olcek + yn[0] * sin(el * 12.0 + q * PI) * 1.4, kap)
				g.global_position = p
			HH[q].append([el, p - yn[0] * 1.6 * olcek, yn[0]])
			if HH[q].size() > 40:
				HH[q].pop_front()
		if cc != null and pj.live(cc):
			cc.global_position = pj.gp(m)
			if cc is Player:
				cc.velocity = Vector3.ZERO
		var g2 = pj.gp(m)
		if g2.distance_to(son[0]) > 3.4:
			if m.y - g2.y < 4.5:
				oluk(pj, son[0], g2, 1.7 * olcek, 0.08, 3.5, 0.34)
				toz(pj, g2, _duz(yn[0]), 1.25 * olcek)
				if k % 2 == 0:
					Y._tas(pj, g2, 4, 5.0, 0.12, -yn[0])
			son[0] = g2, func():
		var wf = VFX.canli(kw)
		var cc = VFX.canli(kc)
		for pr in prs:
			if is_instance_valid(pr):
				tutam(pj, pr.global_position, 10, 4.0, 0.8, UP, pw, 0.22)
				pr.life = 0.0
		if cc != null:
			cc.remove_meta("inu_drilling")
			var g = pj.gp(cc.global_position)
			for q in 4:
				Y._toz(pj, g + UP * 0.2, 1.2, 0.7, Vector3(cos(q * 1.7), 0.2, sin(q * 1.7)) * 1.8)
			if wf != null:
				wf.visible = true
				KopekPoz.tak(wf, func(t: float) -> Dictionary:   # ön patiye yüklenip durur
					var b = 1.0 - smoothstep(0.12, 0.5, t)
					return {"root": Vector3(-0.22 * b, 0, 0), "chest": Vector3(-0.2 * b, 0, 0), "tail_1": Vector3(0.6 * b, 0.4 * b, 0)}, 0.6)
			elif cc.get("model"):
				cc.model.visible = true)


static func garoga(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 28.0)
	pj.busy(c, 0.8)
	var d = pj.fwd(c, t)
	var scented = tt != null and tt.has_meta("inu_scent") and float(tt.get_meta("inu_scent")) > Time.get_ticks_msec() / 1000.0
	if c is Player and tt and not scented:
		Hud.msg("Hedef kokuyla işaretli değil — dönerken göremezsiniz, düz gidiyor.", Color(1, 0.85, 0.4))
	var side = d.cross(UP).normalized()
	var prs = []
	for k in 2:
		var start = c.global_position + UP * 1.5 + side * (1.6 if k == 0 else -1.6)
		var aim = ((tt.global_position + UP - start).normalized()) if tt else d
		prs.append(_mermi(pj, c, "garoga", start, aim, tt if scented else null, 1.0, 1.3, INU if k == 0 else tuy(c), 1.0 - k * 2.0))
	_bin(pj, c, "garoga", prs, 1.3, 1.0)
	Sfx.play("roar", c.global_position, 0.9)


static func cho_garoga(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 32.0)
	pj.busy(c, 1.0)
	var d = pj.fwd(c, t)
	var side = d.cross(UP).normalized()
	var prs = []
	for k in 2:
		var start = c.global_position + UP * 1.8 + side * (1.4 if k == 0 else -1.4)
		var aim = ((tt.global_position + UP - start).normalized()) if tt else d
		prs.append(_mermi(pj, c, "cho_garoga", start, aim, tt, 1.35, 2.0, INU if k == 0 else tuy(c), 1.0 - k * 2.0))
	_bin(pj, c, "cho_garoga", prs, 1.3, 1.35)
	pj.shake(0.8)
	Sfx.play("roar", c.global_position, 0.7)


# ================================================================== 120 Dainamikku Mākingu
const DML := [Color("A87C60"), Color("E8C46A"), Color("FFF3C4")]


static func _koku(pj, p: Vector3, s := 1.0, dur := 1.0) -> void:   # küçük koku dalgası: yükselen ince S
	var f = randf() * TAU
	I.serit(pj, dur, 0.035 * s, DML, func(u: float) -> Array:
		var o = []
		for i in 13:
			var q = i / 12.0
			var a = q * 6.5 - u * 5.0 + f
			o.append(p + UP * (q * 0.38 * s + u * 0.40) + Vector3(cos(f), 0, sin(f)) * sin(a) * 0.055 * s * (0.4 + q))
		return o, {"sa": func(u: float, _s: float): return minf(1.0, u * 5.0) * (1.0 - smoothstep(0.55, 1.0, u)) * 0.9})


static func dainamikku_makingu(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 18.0)
	var dg: Node3D = null
	for n in pj.get_tree().get_nodes_in_group("ninken"):
		if n.get("owner_f") == c and not n.dead and n.visible:
			dg = n
	var kay: Vector3 = Jutsu._hand(c)
	if dg != null:   # köpek havada döner: burun kuyruğa yaklaşır, su yayı dönüşten savrulur
		kay = dg.global_position + UP * 1.6
		var kv := [dg.vis]
		dg.vis.create_tween().tween_method(func(u: float):
			var v = VFX.canli(kv)
			if v != null:
				v.position.y = sin(u * PI) * 1.9
				v.rotation.z = -TAU * 2.0 * smoothstep(0.05, 0.92, u), 0.0, 1.0, 0.62)
		pj.after(0.63, func():
			var v = VFX.canli(kv)
			if v != null:
				v.position.y = 0.0
				v.rotation.z = 0.0)
		KopekPoz.tak(dg.vis, func(t2: float) -> Dictionary:
			var k = sin(clampf(t2 / 0.62, 0.0, 1.0) * PI)
			return {"spine1": Vector3(-0.35 * k, 0, 0), "neck_1": Vector3(-0.35 * k, 0, 0), "tail_1": Vector3(-0.5 * k, 0, 0), "hl_thigh.R": Vector3(0.5 * k, 0, -0.9 * k), "fl_upper.L": Vector3(0.4 * k, 0, 0), "fl_upper.R": Vector3(0.4 * k, 0, 0)}, 0.7)
		Sfx.play("whoosh", kay, 1.4)
	if tt != null:
		var hz: Vector3 = tt.global_position + UP
		var bos = Node3D.new()
		pj.shot(c, kay, (hz - kay).normalized(), 30.0, bos, {"dmg": 1.0, "knock": 0.0}, tt, false, 1.5, func(_p, target):
			if pj.live(target):
				target.set_meta("inu_scent", Time.get_ticks_msec() / 1000.0 + 60.0)   # kanon: koku izi — Garōga onu dönerken bile bulur
				var tp: Vector3 = target.global_position
				I.sac(pj, I.kiymik_mesh(), DML, tp + UP * 1.1, 9, 2.4, 0.5, 0.028, {"dus": 9.0})
				for k in 3:
					pj.after(k * 0.10, func(): _koku(pj, tp + UP * (0.9 + k * 0.25) + Vector3(cos(k * 2.1), 0, sin(k * 2.1)) * 0.35, 1.3))
				Combat.popup_text(target.global_position + UP * 2.4, "İşaretlendi!", Color(1, 0.85, 0.3)))
		var sd = _duz(hz - kay).cross(UP)
		var uc = maxf(0.10, kay.distance_to(hz) / 30.0)
		var T = []
		for i in 26:
			T.append([i / 26.0, randf_range(0.5, 1.2), randf_range(-1, 1)])
		I.suru(pj, I.cached("inu_damla", func(): return I.boru([Vector3.ZERO, Vector3(0, 0.35, 0), Vector3(0, 0.72, 0), Vector3(0, 1.0, 0)], [0.02, 0.16, 0.24, 0.10], 8)), DML, 26, uc + 0.42, func(i: int, u: float) -> Array:
			var q = T[i]
			var e = (u * (uc + 0.42) - q[0] * 0.26) / uc
			if e <= 0.0 or e >= 1.15:
				return [Transform3D(Basis.from_scale(Vector3.ONE * 0.0001), kay), 0.0, 0.0]
			var yer = func(s: float) -> Vector3: return kay.lerp(hz, s) + UP * sin(s * PI) * (0.9 + q[2] * 0.12) + sd * (sin(s * PI) * 0.55 + q[2] * 0.06 * s) - UP * maxf(0.0, s - 1.0) * 5.0
			var p: Vector3 = yer.call(e)
			var y: Vector3 = (yer.call(e + 0.03) - p).normalized()
			return [Transform3D(Basis(Quaternion(UP, y)) * Basis.from_scale(Vector3(0.07, 0.17, 0.07) * q[1]), p), 0.4 + 0.5 * q[0], 1.0])
		I.serit(pj, uc + 0.30, 0.05, DML, func(u: float) -> Array:   # damlaları bağlayan ince yay
			var e = u * (uc + 0.30) / uc
			var a = clampf(e - 0.75, 0.0, 1.0)
			var b = clampf(e, 0.0, 1.0)
			var o = []
			if b - a < 0.03:
				return o
			for i in 19:
				var s = lerpf(a, b, i / 18.0)
				o.append(kay.lerp(hz, s) + UP * sin(s * PI) * 0.9 + sd * sin(s * PI) * 0.55)
			return o, {"sa": func(_u, s): return s * 0.8})
		for n in pj.get_tree().get_nodes_in_group("ninken"):
			n.tgt = tt
		var kt := [tt]
		pj.after(0.5, func():
			pj.every(20.0, 0.5, func(i, _k):   # hedefte sürüp giden küçük koku dalgaları
				var x = VFX.canli(kt)
				if x != null and pj.live(x):
					_koku(pj, x.global_position + Vector3(randf_range(-0.3, 0.3), 0.6 + 0.5 * (i % 3), randf_range(-0.3, 0.3)), 0.9, 0.9)))


# ================================================================== 121 / 124 birleşme
static func birles(pj, at: Vector3, yon: float, bas: int, c = null) -> void:
	var g = pj.gp(at)
	var N = 46
	I.suru(pj, _tutam_mesh(), tuy(c), N, 0.95, func(i: int, u: float) -> Array:   # iki (üç) kol kürk sarmalı ortak göğüste birleşir, sonra yana taranıp açılır
		var kol = i % bas
		var s = float(i) / N
		var a = yon + TAU * kol / bas + s * 2.6 + u * 5.0
		var k = smoothstep(0.0, 0.42, u)
		var ac = smoothstep(0.42, 1.0, u)
		var r = lerpf(3.4, 0.9, k) + ac * 2.6 * (0.6 + fmod(i * 0.61, 1.0) * 0.6)
		var y = Vector3(-sin(a), 0.45, cos(a)).lerp(Vector3(cos(a), 0.2 - ac, sin(a)), ac).normalized()
		var b = Basis(Quaternion(UP, y)) if y.y > -0.99 else Basis.IDENTITY
		return [Transform3D(b * Basis.from_scale(Vector3(0.75, 1.25, 0.75) * minf(1.0, u * 7.0)), g + Vector3(cos(a), 0, sin(a)) * r + UP * (0.4 + s * 3.2 * k - ac * ac * 1.0)), fmod(i * 0.37, 1.0), 1.0 - smoothstep(0.72, 1.0, u)])
	for q in 7:
		var a = q * TAU / 7.0
		Y._toz(pj, g + UP * 0.3, 1.5, 0.8, Vector3(cos(a), 0.15, sin(a)) * 2.8)
	Sfx.play("poof", at, 0.7)
	havla(at, 0.7)


static func dagil(pj, at: Vector3, _yon: float, c = null) -> void:
	tutam(pj, at + UP * 1.8, 34, 4.2, 1.1, UP * 0.4, tuy(c), 0.42)
	for q in 5:
		var a = q * TAU / 5.0
		Y._toz(pj, pj.gp(at) + UP * 0.3, 1.3, 0.8, Vector3(cos(a), 0.2, sin(a)) * 2.2)
	Sfx.play("poof", at, 0.9)


## Birleşik kurdun kalıcı duruşu: boyunlar ortak göğüsten ayrılır; Santōrō'da orta baş yarım burun önde, yan çeneler dışa açık
static func kurt_poz(pj, mdl: Node3D, bas: int, c = null) -> void:
	var sk = mdl.find_children("*", "Skeleton3D", true, false)
	if sk.is_empty():
		return
	var s0: Skeleton3D = sk[0]
	var X = {}
	for h in ["a", "b", "c"]:
		var i = s0.find_bone("head_" + h)
		if i >= 0:
			X[h] = s0.get_bone_global_rest(i).origin
	var bi = s0.find_bone("head_a")
	var bn = s0.find_bone("neck_1_a")
	var brn = (X["a"] - s0.get_bone_global_rest(bn).origin).length() if bi >= 0 and bn >= 0 else 0.5
	KopekPoz.tak(mdl, func(t: float) -> Dictionary:
		var ac = smoothstep(0.12, 0.62, t)
		var tas = sin(smoothstep(0.12, 0.62, t) * PI) * 0.18
		var o = {}
		for h in X:
			var sg = signf(X[h].x) if absf(X[h].x) > brn * 0.15 else 0.0
			var ns = sin(t * 1.7 + (0.0 if sg > 0 else 2.0)) * 0.05
			if sg == 0.0:
				o["neck_1_" + h] = [Vector3(-0.10 + ns, 0, 0), Vector3(0, -0.02, -0.42) * brn * ac]   # orta baş öne
				o["head_" + h] = Vector3(0.06, 0, 0)
			else:
				var ay = (1.0 - ac) * 0.45 - tas - (0.14 if bas == 3 else 0.10) * ac   # önce iç içe, sonra dışa
				o["neck_1_" + h] = Vector3(ns, sg * ay, 0)
				o["neck_2_" + h] = Vector3(0, sg * ay * 0.6, 0)
				o["head_" + h] = Vector3(ns, -sg * 0.10 * ac, 0)
				o["jaw_" + h] = Vector3(-0.10 - 0.12 * maxf(0.0, sin(t * 1.1 + sg)), -sg * (0.16 if bas == 3 else 0.05), 0)
		return o)
	# yeleler zıt yönlere taranır
	var km := [mdl]
	var pw = tuy(c)
	pj.after(0.35, func():
		var m = VFX.canli(km)
		if m == null:
			return
		var bz: Basis = m.global_basis.orthonormalized()
		for sg in [-1.0, 1.0]:
			var p0: Vector3 = m.global_position + bz * Vector3(sg * 0.7, 3.3, -0.6)
			for k in 7:
				pj.after(k * 0.03, func():
					I.serit(pj, 0.42, 0.20, pw, func(u: float) -> Array:
						var o = []
						for i in 11:
							var q = i / 10.0
							o.append(p0 + bz * Vector3(sg * (q * 1.5 * minf(1.0, u * 3.0) + 0.1), 0.5 * sin(q * 2.4) - k * 0.20 - q * 0.25, k * 0.26 + q * 0.7))
						return o, {"sa": func(u: float, q: float): return minf(1.0, u * 8.0) * (1.0 - smoothstep(0.5, 1.0, u)) * (1.0 - q * 0.6)})))


# ================================================================== 123 Gatenga
static func _testere_mesh() -> ArrayMesh:   # kıvrılmış beden: başı kuyruğa yetişen açık halka, dışa pençe dişleri (dönme ekseni X)
	return I.cached("inu_testere", func():
		var st = SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var P = []
		var R = []
		for i in 21:
			var s = i / 20.0
			var a = s * 5.35
			P.append(Vector3(0, sin(a), -cos(a)) * (0.62 + 0.04 * sin(s * PI)))
			R.append(0.10 + 0.20 * pow(sin(clampf(0.12 + s * 0.80, 0.0, 1.0) * PI), 0.7))
		st.append_from(I.boru(P, R, 12, 0.85), 0, Transform3D.IDENTITY)
		for k in 9:
			var a = k * 0.56 + 0.3
			var e = Vector3(0, sin(a), -cos(a))
			var tg = Vector3(0, cos(a), sin(a))
			var bz = 0.86 + 0.05 * (k % 2)
			st.append_from(I.boru([e * (bz - 0.10), e * (bz + 0.14) + tg * 0.05, e * (bz + 0.30) + tg * 0.20], [0.085, 0.055, 0.004], 6, 0.5), 0, Transform3D(Basis.IDENTITY, Vector3((k % 3 - 1) * 0.10, 0, 0)))
		return st.commit())


static func gatenga(pj, c: Node3D, t: Node3D) -> void:
	const ID := "gatenga"
	var partner: Node3D = ClanMech.dog() if c is Player else null
	if c is Player and (partner == null or partner.global_position.distance_to(c.global_position) > 20.0):
		Hud.msg("Gatenga ninkenle birlikte yapılır — ninkenin yakında olmalı.", Color(0.9, 0.9, 0.95))
		return
	var tt = pj.tg(c, t, 12.0)
	pj.busy(c, 1.2)
	var users = [c] if partner == null else [c, partner]
	var kc := [c]
	var V = LazyFx.g("IntonV2")
	for u in users:
		var olc = 1.2 if u == c else 1.0
		var pal = INU if u == c else tuy(c)
		var saw = Node3D.new()
		var don = Node3D.new()
		saw.add_child(don)
		var g = I.mi(_testere_mesh(), I.mat("govde", pal, {"lif": 1.0}))
		don.add_child(g)
		don.scale = Vector3.ONE * olc * 0.86
		pj.get_tree().current_scene.add_child(saw)
		var start = u.global_position + UP * 0.9
		var goal = (tt.global_position + UP * 0.9) if tt else start + pj.fwd(c, t) * 10.0
		saw.global_position = start
		if u.get("model"):
			u.model.visible = false
		elif u != c:
			u.visible = false
		var hitd = {}
		var ks := [saw]
		var kd := [don]
		var ku := [u]
		var son := [pj.gp(start)]
		for q in 2:   # dış yarıçapı tarayan açık pençe çizgisi
			V.yay(pj, 1.0, 0.10 * olc, PEN, func():
				var s = VFX.canli(ks)
				return s.global_position if s != null else start, (goal - start).normalized(), UP, func(uu: float):
					var a = -uu * 34.0 + q * PI
					return [1.06 * olc, a, a + 1.5, minf(1.0, uu * 9.0) * (1.0 - smoothstep(0.9, 1.0, uu))])
		pj.every(1.0, 1.0 / 30.0, func(k, kk):
			var s = VFX.canli(ks)
			var uu = VFX.canli(ku)
			var cc = VFX.canli(kc)
			if s == null or cc == null:
				return
			VFX.canli(kd).rotation.x -= 1.15
			var np = start.lerp(goal, minf(1.0, kk * 1.4)) + Vector3(sin(kk * 30.0), 0, cos(kk * 30.0)) * 0.4
			var mv = np - s.global_position
			s.global_position = np
			if mv.length() > 0.01:
				s.look_at(np + (goal - start).normalized() + mv.normalized() * 0.3, UP)
			if uu != null:
				uu.global_position = pj.gp(np)
			var gz = pj.gp(np)
			if gz.distance_to(son[0]) > 1.2:
				oluk(pj, son[0], gz, 0.34 * olc, 0.04, 2.6, 0.12)
				son[0] = gz
			if k % 2 == 0:   # alt kenar toprağı arkaya kaldırır
				var ar = -_duz(goal - start)
				I.sac(pj, I.kiymik_mesh(), TOP, gz + ar * 0.3, 6, 6.5, 0.6, 0.085 * olc, {"dus": 13.0, "yon": ar * 1.4 + UP * 1.8, "r": 0.1})
				if k % 4 == 0:
					Y._toz(pj, gz + ar * 0.5 + UP * 0.2, 0.65 * olc, 0.5, ar * 1.5 + UP * 0.6, Y.YER, 0.6)
			for e in pj.enemies_near(cc, np, 1.6):
				if pj.live(e) and Time.get_ticks_msec() - int(hitd.get(e.get_instance_id(), 0)) > 150:
					hitd[e.get_instance_id()] = Time.get_ticks_msec()
					yirtik(pj, e.global_position + UP * randf_range(0.8, 1.4), _duz(goal - start), 0.75, 3)
					pj.hit(cc, e.global_position + UP, e.radius + 0.4, pj.inf(cc, ID, 0.18, {"knock": 2.0, "launch": 0.0, "kind": "light", "bleed": 1.0})), func():
			var s = VFX.canli(ks)
			var uu = VFX.canli(ku)
			if s != null:
				tutam(pj, s.global_position, 7, 2.6, 0.6, UP, pal, 0.10)
				s.queue_free()
			if uu != null:
				if uu.get("model"):
					uu.model.visible = true
					dort_ayak(uu, 0.32)
				else:
					uu.visible = true
				Y._toz(pj, pj.gp(uu.global_position) + UP * 0.12, 0.6, 0.45, UP * 0.1))
	Sfx.play("whoosh", c.global_position, 0.8)
	havla(c.global_position, 1.0)


# ================================================================== 125 Ooiga Gatenga
static func ooiga_gatenga(pj, c: Node3D, t: Node3D) -> void:
	const ID := "ooiga_gatenga"
	var pw = tuy(c)
	pj.busy(c, 1.6)
	var tt = pj.tg(c, t, 26.0)
	var d = pj.fwd(c, t)
	var start = c.global_position + UP * 2.6
	var goal = (tt.global_position + UP * 2.6 + d * 6.0) if tt else start + d * 22.0
	var dh = _duz(d)
	var sd = dh.cross(UP)
	var ball = Node3D.new()
	var don = Node3D.new()
	ball.add_child(don)
	pj.get_tree().current_scene.add_child(ball)
	ball.global_position = start
	ball.look_at(start + dh, UP)
	# kurdun kendisi top gibi kıvrılır: burunlar kuyruğa, ayaklar göğse
	var kt = InuzukaModels.bl_dog("santoro", 4.3, InuzukaModels.coat_of(c))
	var kr: Node3D = kt["root"]
	don.add_child(kr)
	kr.position = Vector3(0, -2.35, 0)
	KopekPoz.tak(kr, func(t2: float) -> Dictionary:
		var k = smoothstep(0.0, 0.16, t2)
		var o = {"hips": Vector3(0.55 * k, 0, 0), "spine1": Vector3(-0.35 * k, 0, 0), "chest": Vector3(-0.55 * k, 0, 0), "tail_1": Vector3(-1.1 * k, 0, 0), "tail_2": Vector3(-0.6 * k, 0, 0), "tail_3": Vector3(-0.5 * k, 0, 0)}
		for h in ["a", "b", "c"]:
			o["neck_1_" + h] = Vector3(-0.75 * k, 0, 0)
			o["neck_2_" + h] = Vector3(-0.55 * k, 0, 0)
			o["head_" + h] = Vector3(-0.35 * k, 0, 0)
		for s in ["L", "R"]:
			o["fl_upper." + s] = Vector3(-0.9 * k, 0, 0)
			o["fl_fore." + s] = Vector3(1.1 * k, 0, 0)
			o["hl_thigh." + s] = Vector3(0.9 * k, 0, 0)
			o["hl_shin." + s] = Vector3(-0.8 * k, 0, 0)
		return o)
	# üç yele sırta yatar: dışta üç kürk kuşağı, ortadaki geniş
	for q in 3:
		var b = I.mi(I.cached("inu_yele", func():
			var st = SurfaceTool.new()
			st.begin(Mesh.PRIMITIVE_TRIANGLES)
			for k in 22:
				var a = k * 0.215
				var e = Vector3(0, sin(a), -cos(a))
				var tg = Vector3(0, cos(a), sin(a))
				var sx = [0.0, 0.16, -0.14][k % 3]
				st.append_from(I.boru([e * 0.80 + Vector3(sx, 0, 0), e * 1.02 + tg * 0.12 + Vector3(sx * 1.2, 0, 0), e * 1.10 + tg * 0.34 + Vector3(sx * 1.4, 0, 0), e * 1.05 + tg * 0.52 + Vector3(sx * 1.5, 0, 0)], [0.13, 0.11, 0.06, 0.004], 6, 0.5), 0, Transform3D.IDENTITY)
			return st.commit()), I.mat("govde", pw, {"lif": 1.0}))
		don.add_child(b)
		b.position.x = (q - 1) * 1.15
		b.scale = Vector3(1.9, 2.75, 2.75) * (1.0 if q == 1 else 0.86)
	don.scale = Vector3.ONE * 0.5
	don.create_tween().tween_property(don, "scale", Vector3.ONE, 0.16).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	var wolf = c.get_meta("inu_wolf") if c.has_meta("inu_wolf") else null
	if is_instance_valid(wolf):
		wolf.visible = false
	c.set_meta("inu_drilling", true)   # biçim döngüsü yuvarlanırken kurdu yeniden açmasın
	var V = LazyFx.g("IntonV2")
	var kb := [ball]
	var ko := [don]
	var kc := [c]
	var kw := [wolf]
	for q in 3:   # dönüşte üç ayrı tarak izi
		V.yay(pj, 1.3, 0.24, PEN if q == 1 else tuy(c), func():
			var b = VFX.canli(kb)
			return (b.global_position if b != null else start) + sd * (q - 1) * 1.25, dh, UP, func(u: float):
				var a = -u * 30.0 + q * 2.1
				return [2.75 if q == 1 else 2.4, a, a + 1.7, minf(1.0, u * 9.0) * (1.0 - smoothstep(0.9, 1.0, u))])
	var hitd = {}
	var son := [pj.gp(start)]
	pj.every(1.3, 1.0 / 30.0, func(k, kk):
		var b = VFX.canli(kb)
		var cc = VFX.canli(kc)
		if b == null:
			return
		VFX.canli(ko).rotation.x -= 0.62
		b.global_position = start.lerp(goal, kk)
		if cc != null and pj.live(cc):
			cc.global_position = pj.gp(b.global_position)
		if k % 6 == 0:
			var g = pj.gp(b.global_position)
			if g.distance_to(son[0]) > 0.3:
				for q in 3:
					oluk(pj, pj.gp(son[0] + sd * (q - 1) * 1.35), pj.gp(g + sd * (q - 1) * 1.35), 0.62 if q == 1 else 0.48, 0.12, 3.5, 0.24)
				Y._tas(pj, g, 7, 7.0, 0.16, -dh)
				toz(pj, g, dh, 1.7)
			son[0] = g
		if cc == null:
			return
		for e in pj.enemies_near(cc, b.global_position, 3.4):
			if pj.live(e) and Time.get_ticks_msec() - int(hitd.get(e.get_instance_id(), 0)) > 250:
				hitd[e.get_instance_id()] = Time.get_ticks_msec()
				pj.hit(cc, e.global_position + UP, e.radius + 0.5, pj.inf(cc, ID, 0.5, {"knock": 12.0, "launch": 5.0, "kind": "heavy", "bleed": 3.0, "pierce_guard": true}))
				yirtik(pj, e.global_position + UP * 1.2, dh, 1.6, 5), func():
		var b = VFX.canli(kb)
		var wf = VFX.canli(kw)
		if b != null:
			tutam(pj, b.global_position, 18, 4.5, 0.9, UP, pw, 0.3)
			for q in 4:
				Y._toz(pj, pj.gp(b.global_position) + UP * 0.3, 1.5, 0.8, Vector3(cos(q * 1.6), 0.2, sin(q * 1.6)) * 2.4)
			b.queue_free()
		var cs = VFX.canli(kc)
		if cs != null:
			cs.remove_meta("inu_drilling")
		if wf != null:
			wf.visible = true)
	pj.shake(0.8)
	Sfx.play("roar", c.global_position, 0.8)
