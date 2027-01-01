class_name HidenV2
## Klan 568, 593, 595, 598, 599, 600, 602, 609, 610: her biri kendi malzemesiyle. Oynanış sayıları eskisiyle aynı.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const Y = preload("res://scripts/combat/fx/yang_v2.gd")
const J = preload("res://scripts/combat/fx/jugo_v2.gd")
const J3 = preload("res://scripts/combat/fx/jugo_v3.gd")
const IK = preload("res://scripts/combat/fx/lib/ikiz_lib.gd")
const LG = preload("res://scripts/combat/style_legs.gd")
const UP := Vector3.UP
const KRISTAL := [Color("732250"), Color("D74183"), Color("FFBAD8")]
const GRI := [Color("39404B"), Color("889BA7"), Color("E6ECEE")]
const LIF := [Color("0D0E12"), Color("262A32"), Color("6E7884")]
const KAN := [Color("3E0A12"), Color("9C1B22"), Color("E2604E")]
const ET := [Color("8A5A4C"), Color("D9A98C"), Color("F6D8C2")]
const TAS := [Color("3B3630"), Color("8C8070"), Color("DDD2BE")]

## Düz yüzlü parça (kristal, taş, pul): COLOR.r ton; güneşe dönen yüz parlar
const YUZLU_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque;
""" + I.RENK + """
uniform float parla = 0.6;
uniform float esik = 0.80;
instance uniform float yan = 0.0;
instance uniform float coz = 0.0;
varying vec3 lp;
varying vec3 wn;
varying vec4 vc;
""" + I.GUR + """
void vertex() { lp = VERTEX; wn = (MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz; vc = COLOR; }
void fragment() {
	vec3 w = normalize(wn) * (FRONT_FACING ? 1.0 : -1.0);
	vec3 l = normalize(vec3(0.5, 0.75, 0.45));
	float is = clamp(dot(w, l) * 0.5 + 0.5, 0.0, 1.0);
	float n = ivn(lp * 14.0);
	float t = vc.r * 0.62 + is * 0.48 + (n - 0.5) * 0.10;
	vec3 c = mix(c0 * 0.65, c0, smoothstep(0.15, 0.32, t));
	c = mix(c, c1, smoothstep(0.38, 0.60, t));
	c = mix(c, c2, smoothstep(0.78, 1.00, t));
	vec3 h = normalize(l + normalize((INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz));
	c = mix(c, c2 * 1.5, smoothstep(esik, min(1.0, esik + 0.12), max(dot(w, h), 0.0)) * parla);
	c = mix(c, c2 * 1.6, yan * (0.35 + 0.65 * smoothstep(0.3, 0.8, vc.r)));
	if (coz > 0.001 && n < coz * 1.1) { discard; }
	ALBEDO = c;
}
"""


static func _model(ad: String, dosya := "hiden/parca") -> Mesh:
	return I.cached("hid_" + ad, func():
		var n: Node = (load("res://assets/fx_bl/%s.glb" % dosya) as PackedScene).instantiate()
		var g: MeshInstance3D = n.find_child(ad, true, false)
		var q: Mesh = g.mesh
		n.free()
		return q)


static func _m(pal: Array, parla := 0.6, esik := 0.80) -> ShaderMaterial:
	return I.cached("hidm_%s_%s" % [pal[1].to_html(), parla], func():
		var m = Y._mal(YUZLU_SH, "hid_yuzlu", pal)
		m.set_shader_parameter("parla", parla)
		m.set_shader_parameter("esik", esik)
		return m)


static func _dizi(pj, mesh: Mesh, mat: Material, n: int, dur: float, fn: Callable) -> MultiMeshInstance3D:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = mesh
	mm.instance_count = n
	var x := MultiMeshInstance3D.new()
	x.multimesh = mm
	x.material_override = mat
	x.extra_cull_margin = 30.0
	I.koy(pj, x, Vector3.ZERO)
	var g := func(u: float):
		for i in n:
			mm.set_instance_transform(i, fn.call(i, u * dur))
	g.call(0.0)
	var tw := x.create_tween()
	tw.tween_method(g, 0.0, 1.0, dur)
	tw.tween_callback(x.queue_free)
	return x


static func _golge(kod: String, ad: String, pal: Array) -> ShaderMaterial:   # kişiye özel (paylaşılmayan) gölgelendirici
	var ms := ShaderMaterial.new()
	ms.shader = I.cached("hid_sh_" + ad, func():
		var s := Shader.new()
		s.code = Game.sh(kod)
		return s)
	for i in 3:
		ms.set_shader_parameter("c%d" % i, pal[i])
	return ms


## Kemiğin yerel uzayında bedenin önü: gövde darbeyle dönse de iz yerinde kalır
static func on_yerel(c: Node3D, bone: String) -> Vector3:
	var m = c.get("model")
	if m == null or m.get("skel") == null:
		return Vector3.BACK
	var i: int = m.skel.find_bone(bone)
	return m.skel.get_bone_global_rest(i).basis.orthonormalized().inverse() * Vector3.BACK if i >= 0 else Vector3.BACK


## Kemik çerçeveleri (son poz): baş ve göğüs +Z yüze bakar, uzuvlar kendi ekseninde; kaplama gölgelendiricilerine verilir
static func _kemikler(pj, c: Node3D, L: Array, dur: float) -> Callable:
	var K := []
	for a in L:
		K.append([J.kon(pj, c, a, dur + 0.2), on_yerel(c, a)])
	return func() -> Array:
		var M := []
		for i in L.size():
			var g: Transform3D = K[i][0].call()
			var olc := g.basis.get_scale().y
			g.basis = g.basis.orthonormalized()
			var f0: Vector3 = g.basis * (K[i][1] as Vector3)
			if L[i] in ["Head", "UpperChest", "Chest", "Spine"]:
				var y: Vector3 = g.basis.y
				var f := (f0 - y * f0.dot(y)).normalized()
				g.basis = Basis(y.cross(f).normalized(), y, f)
				if L[i] == "Head":
					g.basis = g.basis.scaled(Vector3.ONE * olc)   # yüz ölçüleri baş boyuyla birlikte büyür
			M.append(g.affine_inverse())
		return M


# ------------------------------------------------------------------ 568 Shishō Tenketsu
static func shisho_tenketsu(pj, c: Node3D, _t: Node3D) -> void:
	var dur := 10.0
	pj.busy(c, 0.7)
	var cost: float = float(c.max_hp) * 0.18
	c.hp = maxf(1.0, float(c.hp) - cost)
	Combat.popup_text(c.global_position + UP * 2.3, "-%d can" % int(cost), Color(1.0, 0.5, 0.45))
	if c.get("chakra") != null:
		c.chakra = minf(float(c.max_chakra), float(c.chakra) + float(c.max_chakra) * 0.45)
	var mods := {"jutsu": 1.25, "melee": 1.2, "speed": 1.12}
	if c is Player:
		var pm := mods.duplicate()
		pm["_name"] = "Shishō Tenketsu"
		pm["_desc"] = "yaşam gücü chakraya dönüştü"
		Buffs.add("shisho_tenketsu", dur, pm)
	elif c.has_method("add_buff"):
		c.add_buff("shisho_tenketsu", dur, mods)
	var bs: float = pj.body_scale(c)
	# iki parmak önce göğse, sonra karna basar; ardından gövde açılır
	var g1 := {"RightUpperArm": Vector3(-0.25, -0.55, 0.62), "RightLowerArm": Vector3(0.62, 0.48, 0.10)}
	var g2 := {"RightUpperArm": Vector3(-0.40, -0.85, 0.20), "RightLowerArm": Vector3(0.66, -0.18, 0.42)}
	var ac := {"RightUpperArm": Vector3(-0.75, -0.50, -0.20), "RightLowerArm": Vector3(-0.35, -0.55, 0.60)}
	var al := {"LeftUpperArm": Vector3(0.75, -0.50, -0.20), "LeftLowerArm": Vector3(0.35, -0.55, 0.60)}
	J.poz(pj, c, 1.45, 0.4, [J.K(0.0, 0.2, 0, 0, J.G_R, J.C_L, LG.FIGHT), J.K(0.10, 0.30, 12, 4, ac, J.C_L, LG.FIGHT), J.K(0.17, 0.35, 0, 14, g1, J.C_L, LG.FIGHT), J.K(0.28, 0.35, 0, 12, g1, J.C_L, LG.FIGHT), J.K(0.36, 0.42, 0, 24, g2, J.C_L, LG.FIGHT), J.K(0.46, 0.42, 0, 22, g2, J.C_L, LG.FIGHT), J.K(0.66, 0.50, 0, -22, ac, al, LG.LOW), J.K(1.05, 0.46, 0, -18, ac, al, LG.LOW), J.K(1.45, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var kc := [c]
	var acik := func() -> bool:
		var x = VFX.canli(kc)
		return x != null and pj.live(x)
	var od := [J.kon(pj, c, "UpperChest", dur + 0.4), J.kon(pj, c, "Spine", dur + 0.4)]
	var yer := func(i: int) -> Array:   # [nokta, dış yön]
		var g: Transform3D = od[i].call()
		var x = VFX.canli(kc)
		var f: Vector3 = x.face_dir() if x != null else Vector3.FORWARD
		var y := g.basis.y.normalized()
		f = (f - y * f.dot(y)).normalized()
		return [g.origin + y * (0.055 if i == 0 else 0.02) * bs + f * (0.115 if i == 0 else 0.110) * bs, f, y]
	for i in 2:
		var n := I.mi(_model("oz"), _m(KRISTAL, 0.9, 0.86))
		var T := 0.17 + 0.19 * i
		J.bagla(pj, c, "UpperChest", n, dur + 0.3, func(_b: Transform3D, el: float) -> Transform3D:
			var q: Array = yer.call(i)
			var u := smoothstep(T, T + 0.10, el)
			var s := (0.105 + 0.045 * sin(clampf((el - T) / 0.30, 0.0, 1.0) * PI)) * u * (1.0 - smoothstep(dur - 0.35, dur + 0.1, el)) * bs
			s *= 1.0 - 0.42 * smoothstep(1.6, 2.4, el) + 0.07 * sin(el * 5.0 + i * 2.0)
			return Transform3D(J._yon((q[1] as Vector3) + (q[2] as Vector3) * (0.25 if i == 0 else -0.10), q[2]) * Basis(UP, 0.7 + i * 1.9) * Basis.from_scale(Vector3.ONE * maxf(0.0005, s)), q[0]))
		n.set_instance_shader_parameter("yan", 0.0)
		I.git(n, "yan", 1.0, 0.12, 0.6, T)
		pj.after(T, func():
			if not acik.call():
				return
			var q: Array = yer.call(i)
			Sfx.play("clink", q[0], 1.25 + 0.25 * i, 0.7)
			I.sac(pj, I.kiymik_mesh(), KRISTAL, q[0], 7, 2.6, 0.5, 0.10, {"yon": q[1], "uzun": 1.4, "dus": 2.0}))
	# iki odak arasındaki akış: ince iplikten kalın kristal damara, basamak basamak
	var kal := func(el: float) -> float:
		var k := 0.0
		for q in 3:
			k += smoothstep(0.46 + 0.13 * q, 0.50 + 0.13 * q, el) / 3.0
		return k * (1.0 - 0.45 * smoothstep(1.6, 2.6, el)) * (1.0 - smoothstep(dur - 0.5, dur, el))
	for q in 3:
		pj.after(0.48 + 0.13 * q, func():
			if is_instance_valid(c):
				Sfx.play("clink", c.global_position, 1.1 + 0.22 * q, 0.55))
	for d in [-1.0, 0.0, 1.0]:
		var w := [1.0]
		J3.hortum(pj, dur, func(el: float) -> Array:
			if not acik.call():
				return []
			w[0] = kal.call(el)
			var A: Array = yer.call(0)
			var B: Array = yer.call(1)
			var yn: Vector3 = (A[2] as Vector3).cross(A[1])
			var u := smoothstep(0.36, 0.48, el)
			var o := []
			for i in 14:
				var s := i / 13.0 * u
				o.append((B[0] as Vector3).lerp(A[0], s) + ((A[1] as Vector3) * 0.050 + yn * d * (0.055 + 0.012 * sin(el * 3.0))) * sin(s * PI) * bs)
			return o if u > 0.05 else [], func(s: float): return (0.006 + (0.024 if d == 0.0 else 0.011) * float(w[0])) * (0.6 + 0.4 * sin(s * PI)) * bs, func(el: float, s: float): return 0.35 * pow(maxf(0.0, sin(s * 7.0 - el * 8.0)), 2.0), func(_e: float): return 1.0, KRISTAL)
	pj.after(0.74, func():
		if acik.call():
			var g: Vector3 = pj.gp(c.global_position)
			pj.shake(0.45)
			J.catlak(pj, g, 0.9, 3.5, 0.0)
			for q in 6:
				Y._toz(pj, g + UP * 0.1, 0.8, 0.6, Vector3(cos(q * 1.05), 0.12, sin(q * 1.05)) * 2.0, Y.YER, 0.45)
			I.sac(pj, I.kiymik_mesh(), KRISTAL, c.global_position + UP * 1.1 * bs, 12, 4.2, 0.6, 0.13, {"uzun": 1.4, "dus": 3.0}))
	Sfx.play("wind", c.global_position, 0.7, 0.5)
	pj.every(dur, 0.05, func(i: int, _k: float) -> void:
		var x = VFX.canli(kc)
		if pj.live(x) and i > 0 and i % 40 == 0:
			x.hp = maxf(1.0, float(x.hp) - float(x.max_hp) * 0.008), func() -> void:
		var x = VFX.canli(kc)
		if pj.live(x):
			for i in 2:
				I.sac(pj, I.kiymik_mesh(), KRISTAL, (yer.call(i) as Array)[0], 6, 1.2, 0.8, 0.10, {"dus": 7.0})
			pj.st(x, "slow", 3.0)
			Combat.popup_text(x.global_position + UP * 2.3, "Bitkin", Color(0.75, 0.82, 0.95)))


# ------------------------------------------------------------------ 593 Tomogoroshi no Haikotsu
const KUL_SH := """
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_opaque, shadows_disabled;
""" + I.RENK + """
uniform vec3 mrk = vec3(0.0);
uniform float yc = 0.0;
uniform float kap = 0.0;
varying vec3 wp;
varying vec3 wn;
varying float sn;
""" + I.GUR + J.VOR + """
void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	float d = distance(wp, mrk);
	sn = d;
	float ke = smoothstep(yc - 0.16, yc, d) * step(d, yc);   // sınırda pullar kalkar
	VERTEX += NORMAL * (0.006 + 0.022 * ke * step(0.45, ivn(wp * 28.0)));
}
void fragment() {
	float n = ivn(wp * 9.0) * 0.6 + ivn(wp * 27.0) * 0.4;
	float d = sn + (n - 0.5) * 0.18;
	float v = yarik_(wp * 13.0 + vec3(wp.y, wp.z, wp.x) * 6.0 + n * 0.5);
	if (d > yc || n * 0.6 + v * 0.8 < kap * 1.2) { discard; }
	float is = clamp(dot(normalize(wn), normalize(vec3(0.5, 0.75, 0.45))) * 0.5 + 0.5, 0.0, 1.0);
	float ke = smoothstep(yc - 0.14, yc, d);
	vec3 c = mix(c0 * 0.62, c1 * 0.86, smoothstep(0.30, 0.75, is * 0.8 + n * 0.35));
	c = mix(c, c0 * 0.30, (1.0 - smoothstep(0.015, 0.06, v)) * 0.9);                       // pulların arası
	c = mix(c, c2, ke * smoothstep(0.35, 0.6, n) * 0.8);
	ALBEDO = c;
}
"""


static func tomogoroshi_no_haikotsu(pj, c: Node3D, t: Node3D) -> void:
	var KA = LazyFx.g("KaguyaV2")
	var KUL := [Color("6E665E"), Color("B9B2A6"), Color("F2ECDF")]
	pj.busy(c, 0.9)
	var tt = pj.tg(c, t, 30.0)
	pj._face(c, tt)
	var kt := [tt]
	var avuc := {"RightUpperArm": Vector3(-0.10, 0.02, 0.98), "RightLowerArm": Vector3(0.02, 0.10, 0.99)}
	var avl := {"LeftUpperArm": Vector3(0.15, -0.20, 0.95), "LeftLowerArm": Vector3(0.0, 0.25, 0.97)}
	var tep := {"RightUpperArm": Vector3(-0.18, 0.10, 0.90), "RightLowerArm": Vector3(-0.02, 0.42, 0.88)}
	J.poz(pj, c, 1.05, 0.25, [J.K(0.0, 0.3, -20, 0, J.C_R, J.C_L, LG.FIGHT), J.K(0.20, 0.50, 6, 10, avuc, avl, LG.LOW), J.K(0.26, 0.54, 2, 2, tep, avl, LG.LOW), J.K(0.33, 0.52, 7, 9, avuc, avl, LG.LOW), J.K(0.42, 0.54, 2, 2, tep, avl, LG.LOW), J.K(0.58, 0.54, 3, 3, tep, avl, LG.LOW), J.K(0.72, 0.48, 6, 6, avuc, avl, LG.LOW), J.K(1.05, 0.12, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	# avuç içinden yarı çıkan soluk kemik uçlar; atılana dek uçlarından küle döner
	var kel: Callable = J.kon(pj, c, "RightHand", 0.9)
	var kc := [c]
	var yon := func() -> Vector3:
		var x = VFX.canli(kc)
		return x.face_dir() if x != null else Vector3.FORWARD
	var UC := [Vector2(-0.035, 0.03), Vector2(0.0, 0.045), Vector2(0.035, 0.03), Vector2(-0.018, -0.005), Vector2(0.02, -0.005)]
	_dizi(pj, _model("mermi", "kaguya/kemik"), _m([Color("927864"), Color("E2D2B4"), Color("FFF5D9")], 0.4, 0.9), 5, 0.62, func(i: int, el: float) -> Transform3D:
		var T := 0.25 + i * 0.08
		var u := smoothstep(0.05 + 0.02 * i, 0.20 + 0.02 * i, el) * (1.0 if el < T else 0.0)
		if u < 0.01:
			return Transform3D(Basis.from_scale(Vector3.ONE * 0.0001), Vector3(0, -500, 0))
		var g: Transform3D = kel.call()
		var f: Vector3 = yon.call()
		var sg := f.cross(UP)
		var e: Vector2 = UC[i]
		return Transform3D(J._yon(f + sg * e.x * 2.0 + UP * e.y * 1.5, UP) * Basis.from_scale(Vector3(0.11, 0.24 * u, 0.11)), g.origin + f * (0.06 + 0.07 * u) + sg * e.x + UP * e.y))
	for k in 5:
		pj.after(0.25 + k * 0.08, func():
			if not pj.live(c):
				return
			var from: Vector3 = pj.hand_pos(c, true)
			var d: Vector3 = (pj.aim_at(c, VFX.canli(kt), from) + Vector3(randf_range(-0.06, 0.06), randf_range(-0.03, 0.05), 0)).normalized()
			var n: Node3D = KA._dart(0.46, "mermi")
			var pr = pj.shot(c, from, d, 44.0, n, pj.inf(c, "tomogoroshi_no_haikotsu", 0.8, {"knock": 2.0, "kind": "heavy", "bleed": 3.0}), VFX.canli(kt), false, 1.0, func(p, h):
				_kul(pj, p, h, d, KUL, k))
			_iz(pj, pr, from, 0.10, 6, KUL)
			I.sac(pj, I.kiymik_mesh(), KUL, from + d * 0.15, 4, 2.0, 0.35, 0.05, {"yon": d, "dus": 2.0}))
	KA._siyir(c.global_position, 1.2, 0.7)
	Sfx.play("blade", c.global_position, 1.1)


## Kül olma: değen yerden yayılan kuru pullanma, kontur pul pul kopar
static func _kul(pj, p: Vector3, h, d: Vector3, pal: Array, tohum: int) -> void:
	I.sac(pj, _model("pul"), pal, p, 9, 2.4, 1.1, 0.075, {"yon": -d * 0.4 + UP * 0.3, "dus": 1.5, "r": 0.15})
	for q in 2:
		Y._toz(pj, p, 0.55, 0.8, Vector3(randf_range(-0.6, 0.6), 0.5, randf_range(-0.6, 0.6)) + d * 0.8, pal, 0.55)
	Sfx.play("th_bone", p, 1.35, 0.5)
	if h == null or not is_instance_valid(h) or tohum % 2 == 1:   # aynı bedene iki iz yeter
		return
	var ms := _golge(KUL_SH, "kul", pal)
	var sil: Callable = Y._kat(h, ms)
	var kh := [h]
	var yr := _yuz(h, p, d)
	var t0 := Combat.saat_ms()
	pj.every(1.7, 1.0 / 60.0, func(_i, _k):
		var x = VFX.canli(kh)
		if x == null:
			return
		var el := (Combat.saat_ms() - t0) / 1000.0
		ms.set_shader_parameter("mrk", x.global_position + yr)
		ms.set_shader_parameter("yc", 0.62 * (1.0 - pow(1.0 - clampf(el / 0.55, 0.0, 1.0), 2.0)))
		ms.set_shader_parameter("kap", smoothstep(0.75, 1.6, el)), sil)
	for q in 5:
		pj.after(0.30 + 0.22 * q, func():
			var x = VFX.canli(kh)
			if x != null:
				I.sac(pj, _model("pul"), pal, x.global_position + yr + Vector3(randf_range(-0.2, 0.2), randf_range(-0.35, 0.25), randf_range(-0.2, 0.2)), 4, 0.7, 1.2, 0.07, {"dus": 0.9, "yon": UP * 0.4}))


## Değme noktasını (çarpışma kabı) gerçek beden yüzeyine taşır; kişiye göre yer
static func _yuz(h: Node3D, p: Vector3, d: Vector3) -> Vector3:
	var o := p - h.global_position
	var y := o.y
	var yd := (d * Vector3(1, 0, 1)).normalized()
	var yan := o * Vector3(1, 0, 1)
	yan -= yd * yan.dot(yd)
	return UP * y + yan.limit_length(0.12) - yd * 0.13


static func _iz(pj, n: Node3D, p0: Vector3, en: float, uz: int, pal: Array) -> void:
	var ki := [n]
	var iz := [p0]
	I.serit(pj, 1.2, en, pal, func(_u: float) -> Array:
		var x = VFX.canli(ki)
		if x != null and x.is_inside_tree():
			iz.append(x.global_position)
		elif not iz.is_empty():
			iz.pop_front()
		if iz.size() > uz:
			iz.pop_front()
		return iz.duplicate() if iz.size() > 2 else [], {"sa": func(_u, s): return s * 0.7})


# ------------------------------------------------------------------ 595 Yasogami Kūgeki
const HAVA_SH := """
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_always, shadows_disabled;
""" + I.RENK + """
instance uniform float al = 1.0;
varying vec3 lp;
varying vec3 wn;
""" + I.GUR + """
void vertex() { lp = VERTEX; wn = NORMAL; }
void fragment() {
	float ke = 1.0 - max(dot(normalize(NORMAL), normalize(VIEW)), 0.0);
	float ak = ivn(vec3(lp.x * 5.0, lp.y * 2.2 - TIME * 5.0, lp.z * 5.0));   // geriye akan hava damarı
	float bog = smoothstep(0.35, 0.75, dot(normalize(wn), normalize(vec3(0.2, 0.75, 0.6))));   // eklem tepeleri
	vec3 c = mix(c0, c1, smoothstep(0.25, 0.65, ke + ak * 0.25));
	c = mix(c, c2 * 1.15, smoothstep(0.58, 0.92, ke) * 0.9 + bog * 0.55 * step(0.0, lp.y));
	ALBEDO = c;
	ALPHA = clamp(0.13 + smoothstep(0.30, 0.90, ke) * 0.62 + bog * 0.26 + (ak - 0.5) * 0.10, 0.0, 0.9) * al * smoothstep(-1.0, -0.15, lp.y);
}
"""


static func _hava_yumruk(s: float) -> Node3D:   # -Z ileri giden saydam yumruk
	var k := Node3D.new()
	var n := MeshInstance3D.new()
	n.mesh = J3._uzuv("yumruk")
	n.material_override = I.cached("hid_hava", func(): return Y._mal(HAVA_SH, "hid_hava", GRI))
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	k.add_child(n)
	n.basis = Basis(Vector3.RIGHT, -PI * 0.5) * Basis.from_scale(Vector3.ONE * s)
	return k


static func yasogami_kugeki(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.4)
	var d: Vector3 = pj.fwd(c, t)
	if t != null:
		pj._face(c, t)
	var side := d.cross(UP).normalized()
	LazyFx.g("SomaV2")._yumruk(pj, c, ["Right", "Left"], 1.3)
	var K := [J.K(0.0, 0.40, -30, 4, J.C_R, J.C_L, LG.FIGHT)]
	for k in 8:   # iki yumruk ardışık boşalır, gövde her birinde döner
		var sg := k % 2 == 0
		K.append(J.K(0.18 + k * 0.125, 0.46, 34 if sg else -34, 18, J.V_R if sg else J.C_R, J.C_L if sg else J.V_L, LG.PIVOT if sg else LG.PIVOT_L))
	K.append(J.K(1.30, 0.42, 6, 10, J.V_R, J.V_L, LG.LOW))
	K.append(J.K(1.70, 0.12, 0, 0, J.G_R, J.G_L, LG.FIGHT))
	J.poz(pj, c, 1.70, 0.2, K)
	for k in 24:
		pj.after(0.2 + k * 0.04, func():
			if not pj.live(c):
				return
			var der := (k % 3) * 0.55   # üç ayrı derinlik: üst üste binen saf
			var from: Vector3 = c.global_position + UP * randf_range(0.8, 2.2) + side * randf_range(-1.2, 1.2) + d * (0.8 - der)
			var s := 0.95 - 0.16 * (k % 3) + randf_range(-0.08, 0.08)
			var n := _hava_yumruk(s)
			n.rotation.z = randf_range(-0.5, 0.5)
			var g := Node3D.new()
			g.add_child(n)
			n.scale = Vector3(0.5, 0.5, 0.35)
			n.create_tween().tween_property(n, "scale", Vector3.ONE, 0.10).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
			var pr = pj.shot(c, from, (d + side * randf_range(-0.12, 0.12)).normalized(), 40.0, g, pj.inf(c, "yasogami_kugeki", 0.25, {"knock": 4.0, "kind": "light", "element": "fuuton"}), null, false, 0.6, func(p, _h):
				var a0 := randf() * TAU
				for q in 2:
					LazyFx.g("IntonV2").yay(pj, 0.20, 0.13, GRI, func(): return p, side, UP, func(u: float): return [lerpf(0.25, 1.0 + 0.25 * q, 1.0 - pow(1.0 - u, 2.0)), a0 + q * 2.6, a0 + q * 2.6 + 1.3, 0.9 * (1.0 - smoothstep(0.3, 1.0, u))])
				if k % 2 == 0:
					Y._toz(pj, p, 0.5, 0.45, d * 1.8 + UP * 0.5, GRI, 0.35))
			pr.radius = 0.8
			if k % 3 == 0:
				Sfx.play("whoosh", from, 1.3 + randf() * 0.3, 0.45)
				var a1 := randf() * TAU   # yumruğun arkasında kapanan boşluk
				LazyFx.g("IntonV2").yay(pj, 0.16, 0.09, GRI, func(): return from + d * 0.2, side, UP, func(u: float): return [lerpf(0.75, 0.25, u), a1, a1 + 2.0, 0.7 * (1.0 - u)]))
	Sfx.play("wind", c.global_position, 1.2)


# ------------------------------------------------------------------ 598 Jujutsu: Shiji Hyōketsu
const CEMBER_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
""" + I.RENK + """
instance uniform float ciz = 0.0;     // 0..1 çember, 1..4 üçgenin üç kenarı
instance uniform float atim = 0.0;
instance uniform float kap = 0.0;
varying vec2 q;
varying vec3 wp;
""" + I.GUR + """
float par(vec2 p, vec2 a, vec2 b, float u, out float s) {
	vec2 d = b - a;
	s = clamp(dot(p - a, d) / dot(d, d), 0.0, max(u, 0.0001));
	return length(p - a - d * s) + (u <= 0.0 ? 9.0 : 0.0);
}
void vertex() { q = VERTEX.xz / 2.0; wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	float n = ivn(vec3(q * 9.0, 3.0));
	float n2 = ivn(vec3(q * 34.0, 7.0));
	vec2 p = q + (vec2(n, ivn(vec3(q * 9.0, 11.0))) - 0.5) * 0.035;
	float a = fract(atan(p.x, p.y) / 6.28318 + 0.5);
	float r = length(p);
	float kal = 0.040 * (0.70 + 0.55 * ivn(vec3(cos(a * 6.283) * 2.0, sin(a * 6.283) * 2.0, 1.0)));   // fırça kalınlığı değişir
	float D = abs(r - 0.86) - kal * step(a, ciz);
	D = a > ciz ? 9.0 : D;
	float s;
	for (int i = 0; i < 3; i++) {
		float x0 = 1.5708 + float(i) * 2.0944;
		float x1 = x0 + 2.0944;
		float u = clamp(ciz - 1.0 - float(i), 0.0, 1.0);
		float m = par(p, vec2(cos(x0), sin(x0)) * 0.86, vec2(cos(x1), sin(x1)) * 0.86, u, s);
		D = min(D, m - 0.030 * (0.75 + 0.5 * n));
	}
	float al = 1.0 - smoothstep(-0.012, 0.010, D + (n2 - 0.5) * 0.030);
	float dam = smoothstep(0.80, 0.86, ivn(vec3(q * 21.0, 5.0))) * (1.0 - smoothstep(0.05, 0.12, D));   // çevre damlaları
	al = max(al, dam * 0.85);
	if (al < 0.03 || n * 0.6 + n2 * 0.4 < kap * 1.1) { discard; }
	vec3 c = mix(c0, c1, smoothstep(-0.035, 0.0, D + n * 0.02));
	c = mix(c, c2 * 1.35, atim * smoothstep(-0.005, -0.03, D));
	ALBEDO = c;
	ALPHA = al * 0.95;
}
"""

## Ayaktan başa yürüyen kara-beyaz iskelet izi. k[0] baş, k[1] üst göğüs, k[2] bel, sonra kollar ve bacaklar
const ISKELET_SH := """
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_opaque, shadows_disabled;
""" + I.RENK + """
uniform mat4 k[11];
uniform float taban = 0.0;
uniform float cik = 0.0;    // izin ulaştığı yükseklik (m)
uniform float kap = 0.0;
varying vec3 wp;
varying vec3 wn;
""" + I.GUR + """
void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	VERTEX += NORMAL * 0.005;
}
void fragment() {
	float n = ivn(wp * 16.0);
	float h = wp.y - taban + (n - 0.5) * 0.14;
	if (h > cik || ivn(wp * 30.0) < kap * 1.15) { discard; }
	float kem = 9.0;
	vec3 b = (k[0] * vec4(wp, 1.0)).xyz;
	bool kafa = abs(b.x) < 0.20 && b.y > -0.07 && length(b.xz) < 0.21;
	if (kafa) {   // yüz: göz çukurları kara, burun yarığı, diş çizgileri
		float ax = abs(b.x);
		if (b.z < 0.03 || b.y > 0.105) { discard; }
		float goz = length((vec2(ax, b.y) - vec2(0.036, 0.052)) / vec2(0.025, 0.020)) - 1.0;
		float bur = max(ax * 1.6 + (b.y - 0.022) * 0.5 - 0.006, abs(b.y - 0.022) - 0.010);
		float dis = max(abs(b.y + 0.008) - 0.013, abs(fract(ax * 62.0) - 0.5) * 0.02 - 0.0078);
		kem = (goz < 0.0 || bur < 0.0 || dis > 0.0 && abs(b.y + 0.008) < 0.015 && ax < 0.036) ? 1.0 : -1.0;
	} else {
		vec3 g = (k[1] * vec4(wp, 1.0)).xyz;
		if (abs(g.x) < 0.20 && g.y < 0.13 && g.y > -0.26) {
			float yan = abs(g.x);
			kem = abs(fract((g.y + yan * 0.55 * sign(g.z)) * 17.0) - 0.5) / 17.0 - 0.0135;        // kaburgalar
			kem = max(kem, -g.y - 0.20);
			kem = min(kem, yan - (0.013 + 0.006 * step(0.5, fract(g.y * 22.0))));                     // göğüs kemiği / omurga
			kem = max(kem, yan - 0.155);
		} else {
			vec3 s = (k[2] * vec4(wp, 1.0)).xyz;
			if (abs(s.x) < 0.2 && abs(s.y) < 0.16) { kem = abs(s.x) - (0.012 + 0.009 * step(0.45, fract(s.y * 20.0))); }
		}
		for (int i = 3; i < 11; i++) {
			vec3 q = (k[i] * vec4(wp, 1.0)).xyz;
			float L = i < 7 ? 0.24 : 0.38;
			float R = i < 7 ? 0.085 : 0.13;
			if (length(q.xz) < R && q.y > -0.03 && q.y < L + 0.03) {
				float y = q.y / L;
				float uc = 0.010 * (exp(-pow(y / 0.13, 2.0)) + exp(-pow((y - 1.0) / 0.13, 2.0)));
				float a = atan(q.x, q.z);
				kem = min(kem, abs(sin(a)) * length(q.xz) - 0.011 - uc);
			}
		}
	}
	float is = clamp(dot(normalize(wn), normalize(vec3(0.5, 0.75, 0.45))) * 0.5 + 0.5, 0.0, 1.0);
	vec3 kara = mix(vec3(0.010, 0.011, 0.015), c0 * 0.40, smoothstep(0.55, 0.95, is));
	vec3 ak = mix(c1 * 0.75, c2, smoothstep(0.30, 0.62, is));
	vec3 c = mix(ak, kara, smoothstep(-0.0025, 0.0025, kem + (n - 0.5) * 0.004));
	c = mix(c, vec3(0.75, 0.05, 0.06), smoothstep(cik - 0.05, cik, h) * step(cik, 2.3));   // yürüyen kenar kanlı
	ALBEDO = c;
}
"""


static func jujutsu_shiji_hyoketsu(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 24.0)
	# anime: lanet ancak hedefin kanı alınmışsa (tırpan/kazık) kurulur; çemberdeyken sana gelen her acı ona da gelir
	if c is Player and (tt == null or not tt.has_meta("jashin_kan") or Time.get_ticks_msec() - int(tt.get_meta("jashin_kan")) > 30000):
		Hud.msg("Lanet için önce hedefin kanını almalısın: Sanjin no Ōgama ya da Kaeri Yari ile yarala (30 sn).", Color(1, 0.5, 0.45))
		return
	pj.busy(c, 2.0)
	if tt == null:
		return
	if c is Player:
		c.set_meta("jashin_link", [tt, Time.get_ticks_msec() + 12000])
		Hud.msg("Lanet bağı kuruldu: 12 sn boyunca sana gelen her acı hedefe de gelir.", Color(0.9, 0.3, 0.3), 4.0)
	pj._face(c, tt)
	var kc := [c]
	var kt := [tt]
	var at: Vector3 = pj.gp(c.global_position)
	var HV = LazyFx.g("HyugaV2")
	var n := I.mi(HV.yer_mesh(pj, at, 2.0, 0.0, 0.05), I.cached("hid_cember", func(): return Y._mal(CEMBER_SH, "hid_cember", KAN)))
	I.koy(pj, n, at)
	var f0: Vector3 = c.face_dir()
	n.rotation.y = 0.0
	# ayak kanı sürer: önce çember, sonra üçgenin iki kenarı; son kenar ilk acıdan hemen önce kapanır
	var tw := n.create_tween()
	var ci := func(v: float): n.set_instance_shader_parameter("ciz", v)
	tw.tween_method(ci, 0.0, 1.0, 0.24)
	tw.tween_method(ci, 1.0, 2.0, 0.09)
	tw.tween_method(ci, 2.0, 3.0, 0.08)
	tw.tween_method(ci, 3.0, 4.0, 0.07)
	I.git(n, "kap", 0.0, 1.0, 0.7, 2.2)
	I.sil(n, 2.95)
	var SRK := {"RightUpperLeg": Vector3(-0.30, -0.62, 0.70), "RightLowerLeg": Vector3(-0.10, -0.90, 0.35), "RightFoot": Vector3(-0.2, -0.45, 0.85), "LeftUpperLeg": Vector3(0.18, -0.90, 0.10), "LeftLowerLeg": Vector3(0.05, -0.92, -0.35), "LeftFoot": Vector3(0.2, -0.45, 0.85)}
	var SRG := SRK.duplicate()
	SRG.merge({"RightUpperLeg": Vector3(-0.42, -0.70, -0.55), "RightLowerLeg": Vector3(-0.15, -0.85, -0.50), "RightFoot": Vector3(-0.3, -0.75, 0.55)}, true)
	var kz_r := {"RightUpperArm": Vector3(-0.45, 0.55, 0.45), "RightLowerArm": Vector3(0.35, 0.30, -0.10)}
	var kz_l := {"LeftUpperArm": Vector3(0.45, 0.55, 0.45), "LeftLowerArm": Vector3(-0.35, 0.30, -0.10)}
	var sp_r := {"RightUpperArm": Vector3(-0.50, -0.30, 0.55), "RightLowerArm": Vector3(0.72, -0.10, -0.40)}
	var sp_l := {"LeftUpperArm": Vector3(0.50, -0.30, 0.55), "LeftLowerArm": Vector3(-0.72, -0.10, -0.40)}
	var K := [J.K(0.0, 0.35, 0, 10, J.C_R, J.C_L, SRK), J.K(0.12, 0.45, 26, 16, J.C_R, J.C_L, SRG), J.K(0.24, 0.40, -26, 14, J.C_R, J.C_L, SRK), J.K(0.38, 0.30, 0, -14, kz_r, kz_l, LG.LOW)]
	for k in 3:   # kazığı kendine üç kez saplar
		var T := 0.5 + k * 0.45
		K.append(J.K(T, 0.62, 0, 30, sp_r, sp_l, LG.LOW))
		K.append(J.K(T + 0.14, 0.60, 0, 24, sp_r, sp_l, LG.LOW))
		if k < 2:
			K.append(J.K(T + 0.34, 0.34, 0, -20, kz_r, kz_l, LG.LOW))
	K.append(J.K(1.95, 0.12, 0, 0, J.G_R, J.G_L, LG.FIGHT))
	J.poz(pj, c, 1.95, 0.5, K)
	# elde kazık
	var kaz := I.mi(I.cached("hid_kazik", func():
		var m := CylinderMesh.new()
		m.top_radius = 0.004
		m.bottom_radius = 0.020
		m.height = 0.62
		m.radial_segments = 6
		return m), _m([Color("101216"), Color("3A414C"), Color("9AA6B2")], 0.7, 0.9))
	var er: Callable = J.kon(pj, c, "RightHand", 1.9)
	var el_: Callable = J.kon(pj, c, "LeftHand", 1.9)
	var gg: Callable = J.kon(pj, c, "Chest", 1.9)
	J.bagla(pj, c, "RightHand", kaz, 1.85, func(_b: Transform3D, el: float) -> Transform3D:
		var m := (er.call() as Transform3D).origin.lerp((el_.call() as Transform3D).origin, 0.5)
		var h := ((gg.call() as Transform3D).origin - m)
		var s := smoothstep(0.24, 0.34, el) * (1.0 - smoothstep(1.62, 1.82, el))
		return Transform3D(J._yon(h.normalized() if h.length() > 0.02 else UP, UP) * Basis.from_scale(Vector3.ONE * maxf(0.001, s)), m + h.normalized() * 0.14))
	# bedende ayaktan yukarı yürüyen izler
	var ms := _golge(ISKELET_SH, "iskelet", GRI)
	var sil: Callable = Y._kat(c, ms)
	var kem := _kemikler(pj, c, ["Head", "UpperChest", "Spine", "LeftUpperArm", "RightUpperArm", "LeftLowerArm", "RightLowerArm", "LeftUpperLeg", "RightUpperLeg", "LeftLowerLeg", "RightLowerLeg"], 2.9)
	var bs: float = pj.body_scale(c)
	var t0 := Combat.saat_ms()
	pj.every(2.8, 1.0 / 60.0, func(_i, _k):
		var x = VFX.canli(kc)
		if x == null:
			return
		var el := (Combat.saat_ms() - t0) / 1000.0
		ms.set_shader_parameter("k", kem.call())
		ms.set_shader_parameter("taban", x.global_position.y)
		ms.set_shader_parameter("cik", lerpf(0.0, 2.5 * bs, smoothstep(0.10, 0.52, el)) * (1.0 if el < 2.2 else 1.0))
		ms.set_shader_parameter("kap", smoothstep(2.2, 2.8, el)), sil)
	# yerden hedefe sürünen kan ipi
	var ys := randf_range(-0.35, 0.35)
	I.serit(pj, 2.2, 0.050, KAN, func(u: float) -> Array:
		var x = VFX.canli(kt)
		if x == null:
			return []
		var B: Vector3 = x.global_position
		var d := (B - at) * Vector3(1, 0, 1)
		var L := d.length()
		if L < 1.0:
			return []
		d /= L
		var sd := d.cross(UP)
		var g := smoothstep(0.02, 0.21, u)
		var o := []
		for i in 26:
			var s := i / 25.0 * g
			var p := at + d * lerpf(1.7, L, s) + sd * (sin(s * 9.0 + ys * 9.0) * 0.16 + ys * sin(s * PI))
			o.append(pj.gp(p) + UP * 0.07)
		return o, {"sa": func(u, _s): return 1.0 - smoothstep(0.88, 1.0, u)})
	for k in 3:
		pj.after(0.5 + k * 0.45, func():
			if not (pj.live(c) and pj.live(tt)):
				return
			if is_instance_valid(n):
				I.git(n, "atim", 1.0, 0.0, 0.35)
			for h in [c, tt]:   # aynı yara iki bedende aynı anda
				var f: Vector3 = h.face_dir() if h.has_method("face_dir") else -f0
				var p: Vector3 = h.global_position + UP * 1.12 * pj.body_scale(h) + f * 0.16
				var l := UP.cross(f)
				var y := (0.12 * (k - 1))
				LazyFx.g("IntonV2").ciz(pj, p + l * 0.13 + UP * (0.10 + y), p - l * 0.13 + UP * (y - 0.10), 0.34, 0.050, KAN)
				I.sac(pj, I.kiymik_mesh(), KAN, p, 9 if h == tt else 6, 3.6, 0.55, 0.08, {"yon": f, "dus": 9.0, "uzun": 1.2})
			tt.take_hit(pj.inf(c, "jujutsu_shiji_hyoketsu", 1.6, {"knock": 0.0, "kind": "heavy", "bleed": 4.0, "hitstop": 0.08}))
			if c is Player:
				c.hp = maxf(1.0, c.hp - c.max_hp * 0.03)
			Sfx.play("th_flesh", c.global_position, 1.1, 0.8))
	Sfx.play("blade", c.global_position, 0.5)
	Sfx.play("th_ink", at, 0.7, 0.6)


# ------------------------------------------------------------------ 599 Jiongu
static func jiongu(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.0)
	var targets: Array = pj.enemies_near(c, c.global_position, 12.0)
	var tt = pj.tg(c, t, 12.0)
	if tt and not targets.has(tt):
		targets.append(tt)
	if tt:
		pj._face(c, tt)
	var ac_r := {"RightUpperArm": Vector3(-0.78, -0.30, -0.25), "RightLowerArm": Vector3(-0.55, 0.10, 0.75)}
	var ac_l := {"LeftUpperArm": Vector3(0.78, -0.30, -0.25), "LeftLowerArm": Vector3(0.55, 0.10, 0.75)}
	J.poz(pj, c, 1.25, 0.25, [J.K(0.0, 0.45, 0, 24, J.C_R, J.C_L, LG.LOW), J.K(0.14, 0.55, 0, 30, J.C_R, J.C_L, LG.LOW), J.K(0.24, 0.50, 0, -20, ac_r, ac_l, LG.LOW), J.K(0.72, 0.50, 0, -14, ac_r, ac_l, LG.LOW), J.K(1.25, 0.12, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var kc := [c]
	var bs: float = pj.body_scale(c)
	var KO := [J.kon(pj, c, "UpperChest", 1.4), J.kon(pj, c, "RightUpperArm", 1.4), J.kon(pj, c, "LeftUpperArm", 1.4)]
	# dikişlerden boşalan lifler: hedefe gidenler + boşta kıvrılanlar
	var uclar := []
	for e in targets.slice(0, 4):
		for q in 3:
			uclar.append([e, q])
	while uclar.size() < 13:
		uclar.append([null, uclar.size()])
	for k in uclar.size():
		var ke := [uclar[k][0]]
		var q: int = uclar[k][1]
		var a := q * 2.4 + 0.7
		var bos := Vector3(cos(a), randf_range(-0.15, 0.75), sin(a)).normalized() * randf_range(1.6, 3.0)
		var f1 := randf() * TAU
		var kk: int = k % 3
		var R := 0.034 if uclar[k][0] != null else randf_range(0.016, 0.028)
		J3.hortum(pj, 1.15, func(el: float) -> Array:
			var x = VFX.canli(kc)
			if x == null:
				return []
			var A: Vector3 = (KO[kk].call() as Transform3D).origin
			var f: Vector3 = x.face_dir()
			A += (f * 0.10 if kk == 0 else UP * 0.03)
			var h = VFX.canli(ke)
			var B: Vector3 = (h.global_position + UP * (1.0 + 0.16 * (q - 1)) * pj.body_scale(h)) if h != null else A + bos
			var u := smoothstep(0.05 + 0.008 * k, 0.25, el) * (1.0 - smoothstep(0.72, 1.12, el))
			var d := B - A
			var L := d.length()
			var s1 := d.cross(UP).normalized()
			var s2 := s1.cross(d).normalized()
			var ger := smoothstep(0.22, 0.30, el) if h != null else 0.0
			var o := []
			for i in 24:
				var s := i / 23.0 * maxf(u, 0.03)
				var w := sin(s * PI) * L * 0.10 * (1.0 - 0.75 * ger)
				o.append(A + d * s + s1 * w * sin(s * 6.0 + f1 - el * 5.0) * 1.6 + s2 * w * (cos(s * 5.0 + f1 + el * 4.0) + 0.6))
			return o, func(s: float): return R * lerpf(1.0, 0.35, s) * bs, func(el: float, s: float): return 0.16 + 0.12 * sin(s * 60.0) + 0.5 * pow(maxf(0.0, sin(s * 6.0 + el * 14.0)), 4.0) * smoothstep(0.3, 0.4, el), func(_e: float): return 1.0, LIF)
	pj.after(0.25, func():
		if pj.live(c):
			dikis(pj, c, 1.6, 0.0, 0.10))   # emdiği canla kendi yarası dikilir
	for e in targets:
		pj.after(0.25, func():
			if not (pj.live(c) and pj.live(e)):
				return
			var f: Vector3 = (c.global_position - e.global_position) * Vector3(1, 0, 1)
			f = f.normalized() if f.length() > 0.1 else -c.face_dir()
			I.sac(pj, I.kiymik_mesh(), KAN, e.global_position + UP * 1.05 + f * 0.2, 8, 3.4, 0.5, 0.08, {"yon": f, "dus": 9.0})
			pj.st(e, "bind", 0.9)
			e.take_hit(pj.inf(c, "jiongu", 1.2, {"knock": 2.0, "kind": "heavy", "bleed": 4.0}))
			dikis(pj, e, 1.5, 0.3, 0.12)
			pj.heal(c, c.max_hp * 0.06))
	Sfx.play("blade", c.global_position, 0.6)
	Sfx.play("th_flesh", c.global_position, 0.75, 0.7)


## Yaranın üstünde çapraz dikiş: lif bir yandan öbür yana geçer, sıkılınca yara kapanır, ucu düğümün altına girer
static func dikis(pj, h: Node3D, sure: float, yan: float, L: float) -> void:
	var bs: float = pj.body_scale(h)
	var g: Callable = J.kon(pj, h, "UpperChest", sure + 0.4)
	var fl := on_yerel(h, "UpperChest")
	var yz := func(u: float, v: float) -> Vector3:   # göğüs yüzeyi: u boy (0 alt .. 1 üst), v yan
		var T: Transform3D = g.call()
		var f: Vector3 = T.basis.orthonormalized() * fl
		var y := T.basis.y.normalized()
		f = (f - y * f.dot(y)).normalized()
		var l := y.cross(f)
		var xx := (lerpf(-0.10, 0.10, u) + v * 0.6) * bs
		return T.origin + y * (lerpf(-0.13, 0.09, u) - v * 0.8) * bs + l * (xx + yan * 0.0) + f * (0.150 * sqrt(maxf(0.1, 1.0 - pow(xx / (0.21 * bs), 2.0)))) * bs
	var kap := func(el: float) -> float: return 1.0 - smoothstep(sure - 0.05, sure + 0.3, el)
	J3.hortum(pj, sure + 0.35, func(_e: float) -> Array:   # yara çizgisi
		var o := []
		for i in 10:
			o.append(yz.call(i / 9.0, 0.006 * sin(i * 2.2)))
		return o, func(s: float): return 0.011 * sin(clampf(s, 0.04, 0.96) * PI) * bs, func(_e: float, _s: float): return 0.1, kap, KAN)
	J3.hortum(pj, sure + 0.35, func(el: float) -> Array:
		var u := clampf((el - 0.06) / 0.55, 0.03, 1.0)
		var sik := 1.0 - 0.45 * smoothstep(0.55, 0.72, el)
		var o := []
		for i in 57:
			var s := i / 56.0 * u
			var w := s * 7.0
			var ucg := absf(fposmod(w, 2.0) - 1.0) * 2.0 - 1.0   # zikzak
			o.append((yz.call(0.06 + s * 0.88, clampf(ucg * 1.3, -1.0, 1.0) * L * 0.42 * sik) as Vector3))
		return o, func(_s: float): return 0.012 * bs, func(_e: float, s: float): return 0.10 + 0.10 * sin(s * 120.0), kap, LIF)
	var dg := I.mi(_model("yumak", "kidomaru/ag"), _m(LIF, 0.3, 0.9))
	J.bagla(pj, h, "UpperChest", dg, sure + 0.32, func(_b: Transform3D, el: float) -> Transform3D:
		var v: float = smoothstep(0.55, 0.64, el) * (1.0 + 0.7 * (1.0 - smoothstep(0.64, 0.74, el))) * float(kap.call(el))
		return Transform3D(Basis.from_scale(Vector3.ONE * maxf(0.0005, 0.024 * v * bs)), yz.call(0.95, 0.0)))


# ------------------------------------------------------------------ 600 Kagura Shingan
const GOZ_SH := """
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_never, shadows_disabled;
""" + I.RENK + """
uniform mat4 kafa;
uniform float k = 0.0;
varying vec3 wp;
""" + I.GUR + """
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; VERTEX += NORMAL * 0.004; }
void fragment() {
	vec3 b = (kafa * vec4(wp, 1.0)).xyz;
	if (b.z < 0.02 || abs(b.x) > 0.11 || b.y > 0.115 || b.y < -0.02) { discard; }
	float ax = abs(b.x);
	vec2 e = (vec2(ax, b.y) - vec2(0.036, 0.052)) / vec2(0.034, 0.026);
	float n = ivn(b * 60.0);
	float d = length(e) + (n - 0.5) * 0.25;
	float kr = 1.0 - smoothstep(0.55, 1.75, d);                                  // göz çevresindeki koyuluk
	float kap = 1.0 - smoothstep(0.85, 1.0, length(e / vec2(0.95, 0.85)));       // inen göz kapağı gözü örter
	float ki = abs(b.y - 0.044 - 9.0 * pow(ax - 0.036, 2.0)) - 0.0022;           // kirpik kavisi
	float kir = (1.0 - smoothstep(0.0, 0.0016, ki)) * step(abs(ax - 0.036), 0.024);
	vec3 c = mix(c0 * 0.75, c0 * 0.30, kap);
	c = mix(c, c2, kir * 0.95);
	ALBEDO = c;
	ALPHA = max(kr * 0.72, max(kap * 0.97, kir)) * k;
}
"""

## Uzaktaki kişinin chakrası: kendi ritmiyle yanan boya lekesi; duvar arkasından da görünür
const CHAKRA_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, depth_test_disabled, shadows_disabled;
""" + I.RENK + """
instance uniform vec3 oz : source_color = vec3(1.0, 0.85, 0.3);
instance uniform float hz = 1.0;
instance uniform float toh = 0.0;
instance uniform float al = 0.0;
varying float vurum;
""" + I.GUR + """
void vertex() {
	float f = TIME * hz + toh;
	vurum = pow(max(0.0, sin(f * 6.283)), 5.0) + 0.55 * pow(max(0.0, sin(f * 6.283 - 1.05)), 7.0);   // çift vuruş, kişiye göre hız
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0] * length(MODEL_MATRIX[0]), INV_VIEW_MATRIX[1] * length(MODEL_MATRIX[1]), INV_VIEW_MATRIX[2], MODEL_MATRIX[3]);
}
void fragment() {
	vec2 p = (UV - 0.5) * 2.0;
	p.y = -p.y;
	float a = atan(p.x, p.y);
	float n = ivn(vec3(p * 2.6 + toh, TIME * 0.5 * hz)) * 0.6 + ivn(vec3(p * 6.5 - toh, TIME * 0.9 * hz)) * 0.4;
	float r = length(p * vec2(1.35, 0.92));
	float R = 0.58 + 0.08 * vurum + (n - 0.5) * 0.62;
	float ic = smoothstep(0.02, 0.10, R - r);
	float bos = 1.0 - smoothstep(0.10, 0.34, r + (n - 0.5) * 0.25);    // orta açık kalır, kişi görünür
	float dam = smoothstep(0.66, 0.74, ivn(vec3(p * 9.0 + toh * 3.0, 2.0))) * smoothstep(0.98, 0.6, r) * step(R, r);
	float al2 = max(ic * (1.0 - 0.72 * bos), dam * 0.7);
	float t = smoothstep(0.30, 0.0, R - r);
	vec3 c = mix(oz * 0.55, oz, smoothstep(0.25, 0.7, n));
	c = mix(c, mix(oz, c2, 0.55) * (1.0 + 0.5 * vurum), t * (0.45 + 0.55 * vurum));
	c = mix(c, c0, (1.0 - ic) * 0.6);
	ALBEDO = c;
	ALPHA = al2 * al * (0.72 + 0.28 * min(1.0, vurum));
}
"""


static func kagura(pj, c: Node3D, r: float, dur: float) -> void:
	Combat.start_sensing(c, r, dur)
	# mühür, baş hafif eğik, gözler kapalı
	var mr := {"RightUpperArm": Vector3(-0.22, -0.75, 0.45), "RightLowerArm": Vector3(0.52, 0.60, 0.50)}
	var ml := {"LeftUpperArm": Vector3(0.22, -0.75, 0.45), "LeftLowerArm": Vector3(-0.52, 0.60, 0.50)}
	J.poz(pj, c, 2.0, 0.3, [J.K(0.0, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT), J.K(0.22, 0.20, 0, 12, mr, ml, LG.FIGHT), J.K(0.50, 0.14, 0, -4, mr, ml, LG.FIGHT), J.K(1.55, 0.16, 0, -2, mr, ml, LG.FIGHT), J.K(2.0, 0.08, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var ms := _golge(GOZ_SH, "goz", GRI)
	var sil: Callable = Y._kat(c, ms)
	var kem := _kemikler(pj, c, ["Head"], 2.1)
	var t0 := Combat.saat_ms()
	pj.every(2.0, 1.0 / 60.0, func(_i, _k):
		var el := (Combat.saat_ms() - t0) / 1000.0
		ms.set_shader_parameter("kafa", (kem.call() as Array)[0])
		ms.set_shader_parameter("k", smoothstep(0.10, 0.28, el) * (1.0 - smoothstep(1.65, 1.95, el))), sil)
	Sfx.play("heartbeat", c.global_position, 0.9, 0.5)
	if not (c is Player):
		return
	var mine := float(Combat.power_of(c)) if Combat.has_method("power_of") else 1.0
	var bek := 0
	for f in LazyFx.g("SensorFX")._targets(c, r):
		var ratio := clampf(float(Combat.power_of(f)) / maxf(mine, 0.01), 0.3, 3.0) if Combat.has_method("power_of") else 1.0
		var col := Color(1.0, 0.85, 0.3).lerp(Color(1.0, 0.18, 0.12), clampf((ratio - 0.5) / 1.5, 0.0, 1.0))
		var q := QuadMesh.new()
		q.size = Vector2.ONE
		var n := I.mi(q, I.cached("hid_chakra", func(): return Y._mal(CHAKRA_SH, "hid_chakra", GRI)))
		n.extra_cull_margin = 4.0
		var kok := Node3D.new()
		f.add_child(kok)
		kok.add_child(n)
		var h := float(f.get("height") if f.get("height") != null else 1.8)
		n.position = UP * h * 0.55
		n.scale = Vector3.ONE * h * (1.05 + 0.55 * ratio)
		n.set_instance_shader_parameter("oz", Vector3(col.r, col.g, col.b))
		n.set_instance_shader_parameter("toh", fposmod(f.get_instance_id() * 0.137, 7.0))
		n.set_instance_shader_parameter("hz", lerpf(0.55, 1.35, fposmod(f.get_instance_id() * 0.317, 1.0)))   # her kişinin kendi nabzı
		n.set_instance_shader_parameter("al", 0.0)
		var g: float = 0.35 + 0.004 * f.global_position.distance_to(c.global_position) * 3.0   # yakındaki önce duyulur
		I.git(n, "al", 0.0, 0.95, 0.35, g)
		var kk := [kok]
		bek += 1
		pj.after(dur - 0.6, func():
			var x = VFX.canli(kk)
			if x != null:
				I.git(x.get_child(0), "al", 0.95, 0.0, 0.55))
		pj.after(dur, func():
			var x = VFX.canli(kk)
			if x != null:
				x.queue_free())


# ------------------------------------------------------------------ 602 Nan no Kaizō
static func nan_no_kaizo(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 0.5)
	if c is Player:
		Buffs.add("nan_no_kaizo", 15.0, {"reach": 1.8, "_name": "Lastik Beden", "_desc": "uzuvlar uzadı: yakın dövüş menzili +%80"})
	Sfx.play("th_growth", c.global_position, 1.3, 0.8)
	Sfx.play("whoosh", c.global_position, 0.7)
	var ov = Y._ov(c)
	if ov == null:
		return
	var uz_r := {"RightUpperArm": Vector3(-0.55, 0.60, 0.40), "RightLowerArm": Vector3(-0.30, 0.90, 0.10)}
	var uz_l := {"LeftUpperArm": Vector3(0.60, -0.20, 0.65), "LeftLowerArm": Vector3(0.40, -0.10, 0.90)}
	J.poz(pj, c, 1.55, 0.3, [J.K(0.0, 0.45, 0, 26, J.C_R, J.C_L, LG.LOW), J.K(0.10, 0.60, -20, 32, J.C_R, J.C_L, LG.LOW), J.K(0.34, 0.12, 30, -14, uz_r, uz_l, LG.FIGHT), J.K(0.70, 0.12, 22, -10, uz_r, uz_l, LG.FIGHT), J.K(1.20, 0.22, 0, 2, J.G_R, J.G_L, LG.FIGHT), J.K(1.55, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var ko := [ov]
	var UZ := ["LeftUpperArm", "RightUpperArm", "LeftUpperLeg", "RightUpperLeg"]
	var OM := ["Spine", "Chest", "UpperChest", "Neck", "Head"]
	var t0 := Combat.saat_ms()
	pj.every(15.0, 1.0 / 60.0, func(_i, _k):
		var o = VFX.canli(ko)
		if o == null:
			return
		var el := (Combat.saat_ms() - t0) / 1000.0
		# uzama: hızlı gerilir, sönen yaylanmayla oturur; hacim korunur, kesit incelir
		var g := smoothstep(0.08, 0.30, el) * (1.0 + 0.30 * exp(-maxf(0.0, el - 0.30) * 5.0) * cos(maxf(0.0, el - 0.30) * 22.0))
		g *= lerpf(1.0, 0.45, smoothstep(0.75, 1.30, el)) * (1.0 - smoothstep(14.6, 15.0, el))
		for i in UZ.size():
			var b: float = 1.0 + (0.80 if i < 2 else 0.22) * g
			o.grow[UZ[i]] = Vector3(1.0 / sqrt(b), b, 1.0 / sqrt(b))
			var uc: String = String(UZ[i]).replace("UpperArm", "Hand").replace("UpperLeg", "Foot")
			o.grow[uc] = Vector3(sqrt(b), 1.0 / b, sqrt(b))   # el / ayak kendi boyunda kalır
		# omurga: uzarken S kavisi, dönüşte baştan kuyruk sokumuna doğru sırayla açılır
		var P := {}
		for i in OM.size():
			var ge := 0.13 * (OM.size() - 1 - i)   # baş (i=4) önce düzelir
			var w := smoothstep(0.06, 0.28, el) * (1.0 - smoothstep(0.70 + ge, 0.95 + ge, el))
			var yn := sin(i * 1.5 + 0.6 + el * 3.0)
			P[OM[i]] = Quaternion.from_euler(Vector3(0.16 * cos(i * 1.3), 0.12 * yn, 0.34 * yn) * w)
		o.poses["nan_kaizo"] = P
		o.snap("nan_kaizo", 1.0 if el < 1.7 else 0.0), func():
		var o = VFX.canli(ko)
		if o == null:
			return
		for b in UZ:
			o.grow.erase(b)
			o.grow.erase(String(b).replace("UpperArm", "Hand").replace("UpperLeg", "Foot"))
		o.snap("nan_kaizo", 0.0)
		o.poses.erase("nan_kaizo"))
	# gerilen deride boydan boya kısa çekme çizgileri
	for q in [["RightUpperArm", "RightHand"], ["LeftUpperArm", "LeftHand"]]:
		var A: Callable = J.kon(pj, c, q[0], 1.4)
		var B: Callable = J.kon(pj, c, q[1], 1.4)
		for k in 2:
			I.serit(pj, 0.55, 0.030, ET, func(u: float) -> Array:
				var a: Vector3 = (A.call() as Transform3D).origin
				var b: Vector3 = (B.call() as Transform3D).origin
				var s1 := (b - a).cross(UP).normalized() * (0.07 if k == 0 else -0.07)
				var o := []
				for i in 10:
					var s := lerpf(clampf(u * 1.6 - 0.6, 0.0, 1.0), clampf(u * 1.8, 0.0, 1.0), i / 9.0)
					o.append(a.lerp(b, s) + s1 + UP * 0.02 * sin(s * 9.0))
				return o, {"sa": func(u, _s): return 0.8 * (1.0 - smoothstep(0.6, 1.0, u))})


# ------------------------------------------------------------------ 609 Hiden: Rinpungakure
const PUL_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque, shadows_disabled;
""" + I.RENK + """
uniform float el = 0.0;
uniform float dur = 5.8;
uniform vec3 agiz = vec3(0.0);
uniform vec3 mrk = vec3(0.0);
varying vec3 wn;
varying float ton;
varying float gor;
varying vec4 vc;
float h1(float x) { uint krm_h = floatBitsToUint(x) * 1597334677u; krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
void vertex() {
	float i = float(INSTANCE_ID);
	float a = h1(i) * 6.28318;
	float r = sqrt(h1(i + 11.0));
	float g = h1(i + 23.0) * 0.55;
	float t = max(0.0, el - g);
	vec3 h = mrk + vec3(cos(a) * r * 4.2, mix(0.3, 3.1, h1(i + 37.0)), sin(a) * r * 4.2);
	float u = 1.0 - pow(1.0 - clamp(t / 0.75, 0.0, 1.0), 2.5);
	vec3 p = mix(agiz, h, u);
	p.y += 0.5 * sin(u * 3.14159) * (h1(i + 5.0) - 0.2);
	float sal = t * (0.8 + h1(i + 41.0));
	p += vec3(sin(sal * 1.7 + a), sin(sal * 2.3 + a * 3.0) * 0.35, cos(sal * 1.4 + a * 2.0)) * 0.22 * u;
	float in_ = max(0.0, el - (dur - 1.7) - h1(i + 53.0) * 0.5);
	p.y = max(mrk.y + 0.04, p.y - in_ * in_ * 1.9 - t * 0.10);
	float dus = step(p.y, mrk.y + 0.06);
	// her pul kendi ekseninde, kendi hızında döner; yere inince yatar
	float w = (h1(i + 61.0) - 0.5) * 9.0 * (1.0 - dus);
	float b = t * w + a * 5.0;
	vec3 e = normalize(vec3(h1(i + 71.0) - 0.5, h1(i + 73.0) - 0.5, h1(i + 79.0) - 0.5) + 0.001);
	float s = sin(b), c = cos(b);
	mat3 R = mat3(vec3(c) + (1.0 - c) * e.x * e + s * vec3(0.0, e.z, -e.y) - vec3(0.0, c, c), vec3(c) + (1.0 - c) * e.y * e + s * vec3(-e.z, 0.0, e.x) - vec3(c, 0.0, c), vec3(c) + (1.0 - c) * e.z * e + s * vec3(e.y, -e.x, 0.0) - vec3(c, c, 0.0));
	if (dus > 0.5) { R = mat3(vec3(cos(a), 0.0, sin(a)), vec3(-sin(a), 0.0, cos(a)), vec3(0.0, 1.0, 0.0)); }
	gor = smoothstep(0.0, 0.06, el - g) * (1.0 - smoothstep(dur - 0.45, dur, el));
	float by = mix(0.075, 0.150, h1(i + 83.0)) * (0.45 + 0.55 * u) * gor;
	VERTEX = R * VERTEX * by + p;
	wn = R * NORMAL;
	ton = h1(i + 97.0);
	vc = COLOR;
	NORMAL = wn;
}
void fragment() {
	if (gor < 0.02) { discard; }
	vec3 w = normalize(wn) * (FRONT_FACING ? 1.0 : -1.0);
	vec3 l = normalize(vec3(0.5, 0.75, 0.45));
	float yz = max(dot(w, l), 0.0);
	vec3 c = mix(c0 * 0.9, c1, smoothstep(0.2, 0.75, vc.r * 0.6 + ton * 0.35 + yz * 0.25));
	c = mix(c, c1 * vec3(0.85, 1.05, 0.95), 0.35 * ton);
	c = mix(c, c2 * 1.9, smoothstep(0.86, 0.95, yz));      // yalnız ışığa dönen yüz parlar
	ALBEDO = c;
}
"""


static func hiden_rinpungakure_no_jutsu(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.7)
	var at: Vector3 = c.global_position + pj.fwd(c, t) * 4.0
	if t != null:
		pj._face(c, t)
	var gir := {"RightUpperArm": Vector3(-0.35, -0.55, 0.55), "RightLowerArm": Vector3(0.40, 0.75, 0.35)}
	J.poz(pj, c, 1.05, 0.2, [J.K(0.0, 0.2, 0, -8, gir, J.C_L, LG.FIGHT), J.K(0.14, 0.25, 0, -20, gir, J.C_L, LG.SHIFT), J.K(0.26, 0.42, 0, 26, gir, J.C_L, LG.STEPIN), J.K(0.68, 0.40, 14, 22, gir, J.C_L, LG.STEPIN), J.K(1.05, 0.12, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var g: Vector3 = pj.gp(at)
	var kf: Callable = J.kon(pj, c, "Head", 1.0)
	const DUR := 5.8
	var ms := _golge(PUL_SH, "pul", GRI)
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = _model("pul")
	mm.instance_count = 420
	for i in 420:
		mm.set_instance_transform(i, Transform3D.IDENTITY)
	var x := MultiMeshInstance3D.new()
	x.multimesh = mm
	x.material_override = ms
	x.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	x.custom_aabb = AABB(g - Vector3(9, 2, 9), Vector3(18, 9, 18))
	I.koy(pj, x, Vector3.ZERO)
	ms.set_shader_parameter("mrk", g)
	ms.set_shader_parameter("dur", DUR)
	var kc := [c]
	var t0 := Combat.saat_ms()
	var gun := func():
		var y = VFX.canli(kc)
		var el := (Combat.saat_ms() - t0) / 1000.0
		ms.set_shader_parameter("el", maxf(0.0, el - 0.20))
		if y != null and el < 0.9:
			ms.set_shader_parameter("agiz", (kf.call() as Transform3D).origin + y.face_dir() * 0.14 - UP * 0.05)
	gun.call()
	var kx := [x]
	pj.every(DUR + 0.2, 1.0 / 60.0, func(_i, _k): gun.call(), func():
		var y = VFX.canli(kx)
		if y != null:
			y.queue_free())
	pj.every(4.0, 0.15, func(_i, _k):
		var y = VFX.canli(kc)
		if y == null:
			return
		for e in pj.enemies_near(y, at, 6.0):
			pj.st(e, "slow", 0.5)
			if e.has_method("lose_target"):
				e.lose_target(1.0), Callable())
	Sfx.play("wind", at, 1.5, 0.5)
	Sfx.play("th_leaves", at, 1.5, 0.35)


# ------------------------------------------------------------------ 610 Hijutsu: Ishibari
static func hijutsu_ishibari(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 22.0)
	pj.busy(c, 0.5)
	pj._face(c, tt)
	var kur := {"RightUpperArm": Vector3(0.45, 0.05, 0.75), "RightLowerArm": Vector3(0.62, 0.55, 0.20)}
	var sav := {"RightUpperArm": Vector3(-0.55, -0.05, 0.80), "RightLowerArm": Vector3(-0.62, 0.02, 0.78)}
	J.poz(pj, c, 0.95, 0.1, [J.K(0.0, 0.42, 34, 6, kur, J.C_L, LG.SHIFT), J.K(0.09, 0.45, 40, 8, kur, J.C_L, LG.SHIFT), J.K(0.20, 0.42, -6, 16, J.V_R, J.C_L, LG.STEPIN), J.K(0.42, 0.44, -38, 14, sav, J.C_L, LG.PIVOT), J.K(0.62, 0.42, -34, 10, sav, J.C_L, LG.PIVOT), J.K(0.95, 0.12, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var from: Vector3 = pj.hand_pos(c, true)
	var kt := [tt]
	var KUM := [Color("7A6A50"), Color("C2AD86"), Color("EEDFBE")]
	for k in 10:
		pj.after(0.1 + k * 0.035, func():
			if not is_instance_valid(c):
				return
			var g := Node3D.new()
			var n := I.mi(_model("igne"), _m(TAS, 0.35, 0.86))
			g.add_child(n)
			n.basis = Basis(Vector3.RIGHT, -PI * 0.5) * Basis(UP, k * 1.3) * Basis.from_scale(Vector3(0.42, 0.52, 0.42) * randf_range(0.8, 1.15))
			var d: Vector3 = pj.aim_at(c, VFX.canli(kt), from).rotated(UP, randf_range(-0.06, 0.06))
			var pr = pj.shot(c, from, d, 50.0, g, pj.inf(c, "hijutsu_ishibari", 0.12, {"knock": 0.6, "kind": "light", "bleed": 1.0}), null, false, 0.8, func(p, h):
				_taban(pj, p, d, h, KUM, k))
			_iz(pj, pr, from, 0.055, 4, KUM)   # kısa kum çizgisi
			if k % 2 == 0:
				I.sac(pj, I.kiymik_mesh(), KUM, from + d * 0.3, 3, 2.4, 0.30, 0.035, {"yon": -d, "dus": 5.0}))
	Sfx.play("throw_kunai", from, 1.7, 0.4)
	Sfx.play("th_sand", from, 1.5, 0.4)


static func _taban(pj, p: Vector3, d: Vector3, h, kum: Array, k: int) -> void:   # iğne saplanır, taş kırıntısı ve kum bırakır
	I.sac(pj, I.kiymik_mesh(), TAS, p, 3, 3.0, 0.40, 0.055, {"yon": -d, "dus": 9.0})
	if k % 3 == 0:
		Y._toz(pj, p, 0.28, 0.4, -d * 0.7 + UP * 0.3, kum, 0.55)
	Sfx.play("clink", p, 1.7, 0.18)
	if h == null or not is_instance_valid(h):
		return
	var kh := [h]
	var yr := _yuz(h, p, d) - d * 0.12 + Vector3(randf_range(-0.09, 0.09), randf_range(-0.16, 0.16), randf_range(-0.09, 0.09))
	var fy: float = h.rotation.y
	var n := I.mi(_model("igne"), _m(TAS, 0.35, 0.86))
	I.koy(pj, n, p)
	n.global_basis = J._yon(d, UP) * Basis.from_scale(Vector3(0.36, 0.40, 0.36))
	n.global_position = h.global_position + yr
	var kn := [n]
	pj.every(1.6, 1.0 / 60.0, func(_i, q):
		var x = VFX.canli(kh)
		var y = VFX.canli(kn)
		if x != null and y != null:
			y.global_position = x.global_position + yr.rotated(UP, x.rotation.y - fy) - UP * 0.5 * pow(maxf(0.0, q * 1.6 - 1.25), 2.0) * 9.0
			y.set_instance_shader_parameter("coz", smoothstep(0.82, 1.0, q)), func():
		var y = VFX.canli(kn)
		if y != null:
			y.queue_free())
