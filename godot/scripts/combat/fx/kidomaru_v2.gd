class_name KidomaruV2
## Örümcek ipeği ve sertleşen altın (klan 596, 603-607, 615-617). Kalın ana ip + ince bağ; yük düğümden düğüme geçer.
## Oynanış sayıları eskisiyle aynı. Duruşlarda gövde dönüşü ve eğim derece cinsindendir.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const Y = preload("res://scripts/combat/fx/yang_v2.gd")
const J = preload("res://scripts/combat/fx/jugo_v2.gd")
const J3 = preload("res://scripts/combat/fx/jugo_v3.gd")
const A = preload("res://scripts/combat/fx/lib/ag_lib.gd")
const H = preload("res://scripts/combat/fx/hiden_v2.gd")
const LG = preload("res://scripts/combat/style_legs.gd")
const UP := Vector3.UP
const PAL := [Color("523F38"), Color("B58C63"), Color("F5EAD1")]
const IPEK := [Color("8A705C"), Color("DCC7A6"), Color("FFF8E8")]
const ALTIN := [Color("5E3A1C"), Color("C98A3A"), Color("FFE2A0")]
const WEB := Color(0.95, 0.95, 0.9)

const IPEK_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque;
""" + I.RENK + """
instance uniform float kos = -1.0;    // sırt çizgisinde koşan dar parıltı (yerel y)
instance uniform float islak = 0.0;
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
	float n = ivn(lp * vec3(18.0, 5.0, 18.0)) * 0.6 + ivn(lp * 31.0) * 0.4;
	float t = vc.r * 0.55 + is * 0.55 + (n - 0.5) * 0.14 * (1.0 - vc.a);
	vec3 c = mix(c0 * 0.8, c0, smoothstep(0.12, 0.30, t));
	c = mix(c, c1, smoothstep(0.34, 0.62, t));
	c = mix(c, c2, smoothstep(0.74, 1.02, t));
	vec3 h = normalize(l + normalize((INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz));
	float par = pow(max(dot(w, h), 0.0), mix(12.0, 46.0, vc.a));
	c = mix(c, c2 * 1.3, par * max(vc.a, islak) * 0.9);
	float d = exp(-pow((lp.y - kos) / 0.13, 2.0)) * vc.g * step(-0.99, kos);
	c = mix(c, vec3(1.0, 0.97, 0.88) * 1.5, clamp(d, 0.0, 1.0));
	if (coz > 0.001 && n < coz * 1.1) { discard; }
	ALBEDO = c;
}
"""

## Ağızdan akan altın: bedene yapışan ince kabuk. m[0] kafa, m[1] göğüs, sonra kollar ve uyluklar. bas akış, don donma
const ZIRH_SH := """
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_opaque, shadows_disabled;
""" + I.RENK + """
uniform mat4 kemikler[8];
uniform float bas = 0.0;
uniform float don = 0.0;
uniform float kap = 0.0;
varying vec3 wp;
varying vec3 wn;
varying float ka;
varying float kes;
""" + I.GUR + J.VOR + """
float alan(vec3 p) {   // altının oraya varma anı (0..1), 2 = hiç
	float t = 2.0;
	vec3 k = (kemikler[0] * vec4(p, 1.0)).xyz;
	if (abs(k.x) < 0.10 && k.y < 0.010 && k.y > -0.12 && k.z > 0.0) {   // dudaktan çeneye akan dil
		float g = abs(k.x) - 0.018 - 0.016 * ivn(k * 40.0) - max(0.0, -0.01 - k.y) * 0.35;
		if (g < 0.0) { t = 0.05 + clamp((0.01 - k.y) * 1.3, 0.0, 0.16); }
	}
	bool bas_ = abs(k.x) < 0.17 && k.y > -0.060 && length(k.xz) < 0.19 && k.y < 0.4;   // yüz açık kalır, yalnız dudaktan akan dil
	vec3 g = (kemikler[1] * vec4(p, 1.0)).xyz;
	if (!bas_ && abs(g.x) < 0.27 && g.y < 0.21 && g.y > -0.42 && abs(g.z) < 0.24) {
		float as = clamp((0.17 - g.y) / 0.5, 0.0, 1.0);
		float dal = 0.02 + 0.30 * as * (1.0 - 0.55 * as);                // çatal: iki kola ayrılır
		float u = abs(abs(g.x) - dal * step(0.06, as));
		float n = ivn(vec3(g.x * 15.0, g.y * 7.0, g.z * 15.0));
		float ark = smoothstep(0.02, -0.12, g.z);
		t = min(t, 0.20 + as * 0.34 + u * 1.7 + (n - 0.5) * 0.12 + ark * 0.24);
	}
	for (int i = 2; i < 8; i++) {
		vec3 q = (kemikler[i] * vec4(p, 1.0)).xyz;
		float L = i < 6 ? 0.27 : 0.40;
		float R = i < 6 ? 0.085 : 0.135;
		if (length(q.xz) < R && q.y > -0.03 && q.y < L) {
			float a = atan(q.x, q.z);
			float n = ivn(vec3(cos(a) * 2.2, sin(a) * 2.2, q.y * 7.0 + float(i)));
			float b0 = i < 4 ? 0.42 : (i < 6 ? 0.58 : 0.56);
			t = min(t, b0 + (q.y / L) * 0.22 + (n - 0.5) * 0.20);
		}
	}
	return t;
}
void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	float a = alan(wp);
	ka = smoothstep(0.0, 0.10, bas * 1.15 - a) * step(a, 1.5);
	VERTEX += NORMAL * (0.004 + 0.016 * ka * (1.0 + 0.5 * (1.0 - don) * sin(a * 40.0 - bas * 22.0)));
}
void fragment() {
	float a = alan(wp);
	float o = bas * 1.15 - a;
	float n = ivn(wp * 34.0);
	if (a > 1.5 || o < 0.0 || n < kap * 1.15) { discard; }
	vec3 p1 = (kemikler[1] * vec4(wp, 1.0)).xyz;
	vec3 w = normalize(wn);
	vec3 l = normalize(vec3(0.5, 0.75, 0.45));
	float is = clamp(dot(w, l) * 0.5 + 0.5, 0.0, 1.0);
	float v = yarik_(p1 * 9.0 + n * 0.25);                        // donunca plaka plaka çatlar
	float ku = 1.0 - smoothstep(0.012, 0.045, v);
	float ak = ivn(vec3(p1.x * 24.0, p1.y * 5.0 + bas * 3.0, p1.z * 24.0));
	float t = is * 0.85 + mix((ak - 0.5) * 0.55, (yarik_(p1 * 9.0 + 5.0) - 0.4) * 0.35, don);
	vec3 c = mix(c0, c1, smoothstep(0.18, 0.52, t));
	c = mix(c, c2, smoothstep(0.72, 1.0, t) * 0.8);
	vec3 h = normalize(l + normalize((INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz));
	float par = max(dot(w, h), 0.0);
	c = mix(c, c2 * 1.35, mix(smoothstep(0.70, 1.0, par) * 0.45, smoothstep(0.90, 0.93, par + (v - 0.4) * 0.10), don));   // donarken geniş ıslak ışık dar ve keskin yansımaya döner
	c = mix(c, c0, ku * don * 0.75);
	c = mix(c, c2 * 1.2, smoothstep(0.09, 0.14, v) * (1.0 - smoothstep(0.14, 0.20, v)) * don * 0.55 * is);   // plaka kenarı
	float uc = 1.0 - smoothstep(0.0, 0.05, o);
	c = mix(c, c2 * 1.25, uc * (1.0 - don) * 0.9);
	c = mix(c, c0 * 0.6, smoothstep(0.020, 0.0, o) * don);
	ALBEDO = c;
}
"""


static func _model(ad: String) -> Mesh:
	return I.cached("kid_" + ad, func():
		var n: Node = (load("res://assets/fx_bl/kidomaru/ag.glb") as PackedScene).instantiate()
		var g: MeshInstance3D = n.find_child(ad, true, false)
		var q: Mesh = g.mesh
		n.free()
		return q)


static func _m(pal := IPEK) -> ShaderMaterial:
	return I.cached("kidm_" + pal[1].to_html(), func(): return Y._mal(IPEK_SH, "kid_ipek", pal))


static func _p(ad: String, pal := IPEK) -> MeshInstance3D:
	var n := I.mi(_model(ad), _m(pal))
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	return n


static func _dizi(pj, ad: String, n: int, dur: float, fn: Callable, pal := IPEK) -> MultiMeshInstance3D:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = _model(ad)
	mm.instance_count = n
	var x := MultiMeshInstance3D.new()
	x.multimesh = mm
	x.material_override = _m(pal)
	x.extra_cull_margin = 40.0
	I.koy(pj, x, Vector3.ZERO)
	var g := func(u: float):
		for i in n:
			mm.set_instance_transform(i, fn.call(i, u * dur))
	g.call(0.0)
	var tw := x.create_tween()
	tw.tween_method(g, 0.0, 1.0, dur)
	tw.tween_callback(x.queue_free)
	return x


static func _ses(p: Vector3, g := 1.0, t := 1.0) -> void:   # gergin tel + derin rezonans
	Sfx.play("clink", p, 0.45 * t, 0.30 * g)
	Sfx.play("th_shadow", p, 0.70 * t, 0.55 * g)


static func _el(pj, c: Node3D, sag := true) -> Callable:
	var kc := [c]
	var son := [pj.hand_pos(c, sag)]
	return func() -> Vector3:
		var x = VFX.canli(kc)
		if x != null:
			son[0] = pj.hand_pos(x, sag)
		return son[0]


static func _agiz(pj, c: Node3D) -> Callable:   # gerçek kafa kemiğinden dudak noktası (çocuk bedende de yüze oturur)
	var kc := [c]
	var bs: float = pj.body_scale(c)
	var kf: Callable = J.kon(pj, c, "Head", 3.0)
	return func() -> Vector3:
		var g: Transform3D = kf.call()
		var x = VFX.canli(kc)
		var f: Vector3 = x.face_dir() if x != null else Vector3.FORWARD
		var y := g.basis.y.normalized()
		f = (f - y * f.dot(y)).normalized()
		return g.origin + y * 0.002 * bs + f * 0.10 * bs


static func _yer(n: Node3D, h: float) -> Callable:
	var k := [n]
	var son := [n.global_position + UP * h]
	return func() -> Vector3:
		var x = VFX.canli(k)
		if x != null and x.is_inside_tree():
			son[0] = x.global_position + UP * h
		return son[0]


static func _tuy(pj, p: Vector3, n: int, pal := IPEK) -> void:   # kopan kısa lifler
	I.sac(pj, _model("tel"), pal, p, n, 3.0, 0.7, 0.014, {"uzun": 14.0, "dus": 3.0})


# ------------------------------------------------------------------ 596 Nenkin no Yoroi
static func nenkin_no_yoroi(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 0.6)
	if c is Player:
		Buffs.add("nenkin_yoroi", 15.0, {"armor": 0.68, "_name": "Altın Zırh", "_desc": "yapışkan altın zırh: gelen hasar çok azalır"})
	var ac_r := {"RightUpperArm": Vector3(-0.60, -0.70, 0.20), "RightLowerArm": Vector3(-0.35, -0.60, 0.65)}
	var ac_l := {"LeftUpperArm": Vector3(0.60, -0.70, 0.20), "LeftLowerArm": Vector3(0.35, -0.60, 0.65)}
	var yay_r := {"RightUpperArm": Vector3(-0.15, -0.60, 0.72), "RightLowerArm": Vector3(0.72, 0.10, 0.60)}   # eller göğüste altını yana sürer
	var yay_l := {"LeftUpperArm": Vector3(0.15, -0.60, 0.72), "LeftLowerArm": Vector3(-0.72, 0.10, 0.60)}
	J.poz(pj, c, 1.55, 0.3, [J.K(0.0, 0.15, 0, 0, J.G_R, J.G_L, LG.FIGHT), J.K(0.14, 0.40, 0, -22, ac_r, ac_l, LG.FIGHT), J.K(0.32, 0.42, 0, 16, yay_r, yay_l, LG.FIGHT), J.K(0.62, 0.38, 0, 8, ac_r, ac_l, LG.FIGHT), J.K(1.15, 0.30, 0, -8, ac_r, ac_l, LG.FIGHT), J.K(1.55, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var ms := ShaderMaterial.new()
	ms.shader = I.cached("kid_zirh_sh", func():
		var s := Shader.new()
		s.code = Game.sh(ZIRH_SH)
		return s)
	for i in 3:
		ms.set_shader_parameter("c%d" % i, ALTIN[i])
	var sil: Callable = Y._kat(c, ms)
	var mdl = c.get("model")
	if mdl == null or mdl.get("skel") == null:
		pj.after(15.0, sil)
	else:
		var kc := [c]
		var KB := ["Head", "UpperChest", "LeftUpperArm", "RightUpperArm", "LeftLowerArm", "RightLowerArm", "LeftUpperLeg", "RightUpperLeg"]
		var kem := H._kemikler(pj, c, KB, 15.0)   # son poz (gövde duruşu uygulandıktan sonra)
		var t0 := Combat.saat_ms()
		pj.every(15.0, 1.0 / 60.0, func(_i, _k):
			var x = VFX.canli(kc)
			if x == null:
				return
			var el := (Combat.saat_ms() - t0) / 1000.0
			ms.set_shader_parameter("kemikler", kem.call())
			ms.set_shader_parameter("bas", smoothstep(0.02, 0.95, el * 0.95))
			ms.set_shader_parameter("don", smoothstep(0.75, 1.25, el))
			ms.set_shader_parameter("kap", smoothstep(14.4, 15.0, el)), sil)
	# ağızdan sarkan kalın akış: donmadan önce göğse bağlı
	var ag := _agiz(pj, c)
	var gg: Callable = J.kon(pj, c, "Chest", 1.0)
	var kc2 := [c]
	for k in 2:
		var yn := 1.0 if k == 0 else -1.0
		J3.hortum(pj, 0.75, func(el: float) -> Array:
			var x = VFX.canli(kc2)
			var f: Vector3 = x.face_dir() if x != null else Vector3.FORWARD
			var P0: Vector3 = ag.call()
			var P1: Vector3 = (gg.call() as Transform3D).origin + f * 0.14 + f.cross(UP) * yn * 0.09
			var u := smoothstep(0.02, 0.22, el)
			var o := []
			for i in 14:
				var s := i / 13.0 * maxf(0.05, u)
				o.append(P0.lerp(P1, s) + f * 0.07 * sin(s * PI) - UP * 0.03 * sin(s * PI) + f.cross(UP) * yn * 0.03 * sin(s * 5.0))
			return o, func(s: float): return lerpf(0.013, 0.021, s), func(el: float, s: float): return 0.5 * pow(maxf(0.0, sin(s * 9.0 - el * 26.0)), 2.0), func(el: float): return smoothstep(0.0, 0.05, el) * (1.0 - smoothstep(0.45, 0.72, el)), ALTIN)
	pj.after(0.95, func():
		if is_instance_valid(c):
			_ses(c.global_position, 1.3, 1.3)
			I.sac(pj, _model("ok"), ALTIN, c.global_position + UP * 1.1, 5, 2.5, 0.6, 0.05, {"dus": 9.0, "r": 0.3}))
	pj.after(14.5, func():
		if is_instance_valid(c):
			I.sac(pj, J.plaka(0.5, 0.14, 0.26), ALTIN, c.global_position + UP * 1.1, 14, 2.6, 0.8, 0.10, {"dus": 9.0, "r": 0.3})
			_ses(c.global_position, 0.8, 0.8))
	Sfx.play("th_ink", c.global_position, 0.7, 0.6)
	Sfx.play("clink", c.global_position, 0.8)


# ------------------------------------------------------------------ 603 Kumo Shibari
static func kumo_shibari(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 18.0)
	pj.busy(c, 0.5)
	pj._face(c, tt)
	J.poz(pj, c, 0.95, 0.1, [J.K(0.0, 0.40, -36, 4, {"RightUpperArm": Vector3(-0.55, 0.15, -0.45), "RightLowerArm": Vector3(-0.10, 0.80, 0.45)}, J.V_L, LG.SHIFT), J.K(0.10, 0.42, 36, 20, J.V_R, J.C_L, LG.STEPIN), J.K(0.35, 0.40, 30, 16, J.V_R, J.C_L, LG.STEPIN),
		J.K(0.55, 0.60, -26, -12, {"RightUpperArm": Vector3(-0.40, -0.50, 0.10), "RightLowerArm": Vector3(0.10, 0.20, 0.95)}, J.C_L, LG.SHIFT), J.K(0.95, 0.15, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var from: Vector3 = pj.hand_pos(c, true)
	var ball := Node3D.new()
	var w := A.ag(0.42, 9, 4, 1)
	ball.add_child(w)
	Game.safe_loops(ball.create_tween()).tween_property(ball, "rotation:z", TAU, 0.35).from(0.0)
	I.git(w, "acil", 0.25, 1.0, 0.3)
	w.set_instance_shader_parameter("kabar", 0.25)
	var el := _el(pj, c)
	var pr = pj.shot(c, from, pj.aim_at(c, tt, from), 30.0, ball, pj.inf(c, "kumo_shibari", 0.3, {"knock": 0.0, "kind": "light"}), tt, false, 1.0, func(p, h):
		_tuy(pj, p, 7)
		if h and pj.live(h):
			pj.st(h, "bind", 3.0)
			Combat.popup_text(h.global_position + UP * 2.3, "Ağa takıldı!", PathJutsu.WEB)
			_dola(pj, h, 3.0)
		else:
			A.yerde(pj, pj.gp(p), 0.9, 0.7, 0.12, 3, A.PAL, 0.1))
	A.tel(pj, el, _yer(pr, 0.0), 0.9, {"en": 0.045})
	_ses(from, 0.7)
	Sfx.play("whoosh", from, 1.6, 0.5)


## Dirsek ve dizlerden çapraz geçen kalın ip: önde X kurar, her eklemi bir kez sarar, son düğüm sırtta sıkılır
static func _dola(pj, h: Node3D, sure: float) -> void:
	var bs: float = pj.body_scale(h)
	var B := {}
	for b in ["RightLowerArm", "LeftLowerArm", "RightLowerLeg", "LeftLowerLeg", "Chest"]:
		B[b] = J.kon(pj, h, b, sure + 0.8)
	var kh := [h]
	var son := [h.face_dir() if h.has_method("face_dir") else Vector3.FORWARD, h.global_position]
	var yol := func(kat: int, el: float) -> Array:
		var x = VFX.canli(kh)
		if x != null:
			son[1] = x.global_position
			if x.has_method("face_dir"):
				son[0] = x.face_dir()
		var f: Vector3 = son[0]
		var sg := f.cross(UP)
		var g: Vector3 = (B["Chest"].call() as Transform3D).origin
		var sira := ["RightLowerArm", "LeftLowerLeg", "RightLowerLeg", "LeftLowerArm"] if kat == 0 else ["LeftLowerArm", "RightLowerLeg", "LeftLowerLeg", "RightLowerArm"]
		var sik := 1.0 - 0.22 * smoothstep(0.42, 0.56, el)   # düğüm sıkılınca bütün ip gerilir
		var kn := g - f * 0.155 * bs + UP * 0.02 * kat
		var P := [kn]
		for i in 4:
			var o: Vector3 = (B[sira[i]].call() as Transform3D).origin
			var kol: bool = String(sira[i]).ends_with("Arm")
			var dis := ((o - g) * Vector3(1, 0, 1))
			var yan := signf(dis.dot(sg)) if absf(dis.dot(sg)) > 0.02 else (1.0 if String(sira[i]).begins_with("Right") else -1.0)
			var r := (0.075 if kol else 0.095) * bs * (0.88 + 0.12 * sik)
			for q in 9:   # eklemi bir tur sar
				var a := -0.6 + q / 8.0 * (TAU + 0.9)
				P.append(o + (f * cos(a) + sg * yan * sin(a)) * r + UP * (q / 8.0 - 0.5) * 0.09 * bs)
			if i < 3:   # karşı ekleme önden (0, 2) ya da arkadan (1) çapraz geçiş
				var o2: Vector3 = (B[sira[i + 1]].call() as Transform3D).origin
				var orta := o.lerp(o2, 0.5)
				var on := 1.0 if i != 1 else -1.0
				orta = Vector3(son[1].x, orta.y, son[1].z) + f * on * (0.20 if i != 1 else 0.13) * bs * sik
				P.append(o.lerp(orta, 0.5) + f * on * 0.09 * bs)
				P.append(orta)
				P.append(orta.lerp(o2, 0.5) + f * on * 0.09 * bs)
		P.append(g - f * 0.13 * bs + sg * (0.10 if kat == 0 else -0.10) * bs)
		P.append(kn)
		# yumuşat ve büyüme payı kadarını ver
		var u := clampf(el / 0.42 - 0.12 * kat, 0.02, 1.0)
		var o3 := []
		var n := P.size() - 1
		for i in 72:
			var s := i / 71.0 * u * n
			var j := mini(int(s), n - 1)
			var p0: Vector3 = P[maxi(j - 1, 0)]
			var p1: Vector3 = P[j]
			var p2: Vector3 = P[j + 1]
			var p3: Vector3 = P[mini(j + 2, n)]
			o3.append(p1.cubic_interpolate(p2, p0, p3, s - j))
		return o3
	var sar := func(el: float): return 1.0 - smoothstep(sure, sure + 0.4, el)
	for kat in 2:
		J3.hortum(pj, sure + 0.45, func(el: float) -> Array: return yol.call(kat, el), func(_s: float): return (0.027 if kat == 0 else 0.019) * bs, func(el: float, s: float): return 0.12 + 0.20 * sin(s * 190.0) + 0.6 * exp(-pow((s - (el - 0.45) * 3.0) / 0.05, 2.0)), sar, PAL if kat == 0 else IPEK)
	# sırttaki düğüm: iki ilmek + sarkan uçlar
	var dg := _p("yumak", PAL)
	I.koy(pj, dg, h.global_position)
	var kd := [dg]
	pj.every(sure + 0.4, 1.0 / 60.0, func(_i, k):
		var x = VFX.canli(kd)
		if x == null:
			return
		var el: float = k * (sure + 0.4)
		var g: Vector3 = (B["Chest"].call() as Transform3D).origin
		var v := smoothstep(0.34, 0.44, el) * (1.0 + 0.9 * (1.0 - smoothstep(0.44, 0.58, el))) * (1.0 - smoothstep(sure, sure + 0.35, el))
		x.global_transform = Transform3D(J._yon(UP, son[0]) * Basis.from_scale(Vector3(0.075, 0.055, 0.055) * bs * maxf(0.001, v)), g - (son[0] as Vector3) * 0.165 * bs), dg.queue_free)
	for k in 2:
		A.tel(pj, func() -> Vector3: return (B["Chest"].call() as Transform3D).origin - (son[0] as Vector3) * 0.17 * bs, func() -> Vector3: return (B["Chest"].call() as Transform3D).origin - (son[0] as Vector3) * (0.24 + 0.05 * k) * bs - UP * (0.30 + 0.08 * k) * bs + (son[0] as Vector3).cross(UP) * (0.08 if k == 0 else -0.06) * bs, sure, {"en": 0.030, "uz": func(e): return clampf((e - 0.42) / 0.1, 0.0, 1.0), "ger": func(_e): return 0.6})
	pj.after(0.44, func(): _ses(son[1], 1.2, 1.25))


# ------------------------------------------------------------------ 604 Kumo Nenkin
static func kumo_nenkin(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 30.0)
	pj.busy(c, 0.8)
	pj._face(c, tt)
	var from: Vector3 = pj.hand_pos(c, true)
	var kc := [c]
	var kt := [tt]
	var bs: float = pj.body_scale(c)
	var ger_r := {"RightUpperArm": Vector3(-0.35, -0.25, 0.80), "RightLowerArm": Vector3(-0.35, 0.35, 0.80)}
	var ger_l := {"LeftUpperArm": Vector3(0.35, -0.25, 0.80), "LeftLowerArm": Vector3(0.35, 0.35, 0.80)}
	var ort_r := {"RightUpperArm": Vector3(-0.30, -0.35, 0.35), "RightLowerArm": Vector3(0.45, 0.20, 0.80)}
	var ort_l := {"LeftUpperArm": Vector3(-0.05, -0.15, 0.98), "LeftLowerArm": Vector3(-0.05, 0.05, 1.0)}
	J.poz(pj, c, 1.0, 0.35, [J.K(0.0, 0.30, 0, -8, J.C_R, J.C_L, LG.FIGHT), J.K(0.13, 0.42, 0, 8, ger_r, ger_l, LG.STEPIN), J.K(0.30, 0.55, -34, 4, ort_r, ort_l, LG.SHIFT), J.K(0.37, 0.42, 34, 22, J.V_R, J.C_L, LG.STEPIN), J.K(0.62, 0.42, 30, 16, J.V_R, J.C_L, LG.STEPIN), J.K(1.0, 0.15, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	# avuçların arasında açılan altın ağ tek eksene büzülür
	var w := A.ag(0.62 * bs, 11, 6, 4, ALTIN)
	I.koy(pj, w, from)
	var o_ := _p("ok", ALTIN)
	I.koy(pj, o_, from)
	var kw := [w]
	var ko := [o_]
	var er := _el(pj, c)
	var es := _el(pj, c, false)
	var ag := _agiz(pj, c)
	pj.every(0.36, 1.0 / 60.0, func(_i, k):
		var x = VFX.canli(kw)
		var q = VFX.canli(ko)
		var y = VFX.canli(kc)
		if x == null or q == null or y == null:
			return
		var el: float = k * 0.36
		var m := (er.call() as Vector3).lerp(es.call(), 0.5)
		var d: Vector3 = pj.aim_at(y, VFX.canli(kt), m)
		var bz := smoothstep(0.14, 0.30, el)
		var ac := smoothstep(0.0, 0.12, el)
		var B := Basis.looking_at(-d, UP)
		x.global_transform = Transform3D(B * Basis(Vector3.BACK, bz * 4.5) * Basis.from_scale(Vector3(maxf(0.02, ac * (1.0 - 0.95 * bz)), maxf(0.02, ac * (1.0 - 0.95 * bz)), 1.0 + 1.5 * bz)), m + d * 0.25)
		x.set_instance_shader_parameter("kabar", 0.10 + 0.9 * bz)
		q.global_transform = Transform3D(J._yon(d, UP) * Basis(UP, bz * 3.0) * Basis.from_scale(Vector3(1.0, 1.0, 1.0) * 0.72 * bs * maxf(0.001, smoothstep(0.20, 0.34, el))), m + d * 0.30), func():
		for z in [VFX.canli(kw), VFX.canli(ko)]:
			if z != null:
				z.queue_free())
	for q in [er, es]:
		A.tel(pj, ag, q, 0.26, {"en": 0.075, "pal": ALTIN, "ger": func(e): return clampf(e * 5.0, 0.0, 1.0), "sark": 0.35})
	_ses(from, 0.8)
	pj.after(0.35, func():
		if not pj.live(c):
			return
		from = pj.hand_pos(c, true)
		var arrow := Node3D.new()
		var n := _p("ok", ALTIN)
		arrow.add_child(n)
		n.basis = Basis(Vector3.RIGHT, -PI * 0.5) * Basis.from_scale(Vector3.ONE * 0.80)
		var pr = pj.shot(c, from, pj.aim_at(c, VFX.canli(kt), from), 60.0, arrow, pj.inf(c, "kumo_nenkin", 1.4, {"knock": 8.0, "kind": "heavy", "bleed": 3.0, "hitstop": 0.06}), null, true, 1.0, func(p, _h):
			I.sac(pj, J.plaka(0.45, 0.12, 0.22), ALTIN, p, 7, 5.0, 0.7, 0.09, {"dus": 10.0})
			_tuy(pj, p, 6, ALTIN)
			_ses(p, 1.0, 1.4))
		_kuyruk(pj, pr, from, 0.11, 8, ALTIN)
		Sfx.play("whoosh", from, 1.8, 0.6))


static func _kuyruk(pj, n: Node3D, p0: Vector3, en: float, uz: int, pal: Array) -> void:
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
		return iz.duplicate() if iz.size() > 2 else [], {"sa": func(_u, s): return s * 0.9})


# ------------------------------------------------------------------ 605 Kumo Senkyū: Suzaku
static func kumo_senkyu_suzaku(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.2)
	var tt = pj.tg(c, t, 40.0)
	pj._face(c, tt)
	var kc := [c]
	var kt := [tt]
	var bs: float = pj.body_scale(c)
	var er := _el(pj, c)
	var es := _el(pj, c, false)
	var tut := {"LeftUpperArm": Vector3(-0.02, 0.02, 1.0), "LeftLowerArm": Vector3(-0.02, 0.02, 1.0)}
	var tak := {"RightUpperArm": Vector3(-0.10, -0.10, 0.95), "RightLowerArm": Vector3(0.25, 0.05, 0.95)}
	var cek := {"RightUpperArm": Vector3(-0.70, 0.10, -0.55), "RightLowerArm": Vector3(0.45, 0.05, 0.88)}
	var bir := {"RightUpperArm": Vector3(-0.85, 0.15, -0.45), "RightLowerArm": Vector3(-0.65, 0.35, -0.60)}
	J.poz(pj, c, 1.45, 0.6, [J.K(0.0, 0.25, 0, 0, J.G_R, J.G_L, LG.FIGHT), J.K(0.14, 0.45, 20, 6, tak, tut, LG.STEPIN), J.K(0.50, 0.72, -62, -6, cek, tut, LG.SHIFT), J.K(0.59, 0.74, -64, -8, cek, tut, LG.SHIFT), J.K(0.64, 0.68, -58, -14, bir, tut, LG.SHIFT), J.K(1.05, 0.62, -52, -8, bir, tut, LG.SHIFT), J.K(1.45, 0.15, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var yon := func() -> Vector3:
		var x = VFX.canli(kc)
		return pj.aim_at(x, VFX.canli(kt), es.call()) if x != null else Vector3.FORWARD
	const DUR := 1.32
	var t0 := Combat.saat_ms()
	var ger := func(el: float) -> float:   # yayın gerginliği: çekiş, boşalma, sönen titreşim
		if el < 0.6:
			return smoothstep(0.16, 0.52, el)
		return -0.30 * exp(-(el - 0.6) * 6.0) * cos((el - 0.6) * 60.0)
	var kol := func(yn: float, s: float, el: float) -> Vector3:   # s 0 kabza .. 1 yay ucu
		var d: Vector3 = yon.call()
		var g: float = ger.call(el)
		var yk := (UP - d * UP.dot(d)).normalized()
		var L := 1.22 * bs
		return (es.call() as Vector3) + d * (0.05 + 0.16 * sin(s * 2.2) - (0.20 + 0.62 * g) * s * s + 0.16 * pow(s, 6.0)) * bs + yk * yn * L * s * (1.0 - 0.20 * maxf(0.0, g) * s)
	for yn in [1.0, -1.0]:
		J3.hortum(pj, DUR, func(el: float) -> Array:
			var u := maxf(0.06, smoothstep(0.0, 0.18, el))
			var o := []
			for i in 18:
				o.append(kol.call(yn, i / 17.0 * u, el))
			return o, func(s: float): return lerpf(0.060, 0.016, pow(s, 1.3)) * bs, func(_el: float, s: float): return 0.10 + 0.45 * exp(-pow((s - 0.12) / 0.05, 2.0)) + 0.35 * exp(-pow((s - 0.55) / 0.04, 2.0)), func(el: float): return 1.0 - smoothstep(1.05, 1.30, el), ALTIN)
		A.tel(pj, func() -> Vector3: return kol.call(yn, 0.97, (Combat.saat_ms() - t0) / 1000.0), func() -> Vector3:
			var el := (Combat.saat_ms() - t0) / 1000.0
			var orta: Vector3 = (kol.call(1.0, 0.97, el) as Vector3).lerp(kol.call(-1.0, 0.97, el), 0.5)
			return (er.call() as Vector3) if el < 0.6 and el > 0.16 else orta, DUR - 0.2, {"en": 0.030, "pal": IPEK})
	# ağır ok: kirişte şekillenir, sırtında dar parıltı koşar
	var o_ := _p("agirok", ALTIN)
	I.koy(pj, o_, er.call())
	var ko := [o_]
	pj.every(0.6, 1.0 / 60.0, func(_i, k):
		var x = VFX.canli(ko)
		if x == null:
			return
		var el: float = k * 0.6
		var d: Vector3 = yon.call()
		var v := smoothstep(0.10, 0.34, el)
		x.global_transform = Transform3D(J._yon(d, UP) * Basis.from_scale(Vector3(v, 0.35 + 0.65 * v, v) * 0.82 * bs * maxf(0.001, v)), (er.call() as Vector3) + d * 0.80 * bs)
		x.set_instance_shader_parameter("kos", -1.0 + 2.3 * clampf((el - 0.34) / 0.22, 0.0, 1.0)), func():
		var x = VFX.canli(ko)
		if x != null:
			x.queue_free())
	_ses(c.global_position, 0.9, 0.8)
	pj.after(0.36, func():
		if is_instance_valid(c):
			_ses(c.global_position, 1.1, 0.65))
	pj.after(0.6, func():
		if not pj.live(c):
			return
		var from: Vector3 = pj.hand_pos(c, true)
		var ad: Vector3 = pj.aim_at(c, VFX.canli(kt), from)
		var arrow := Node3D.new()
		var am := _p("agirok", ALTIN)
		arrow.add_child(am)
		am.basis = Basis(Vector3.RIGHT, -PI * 0.5) * Basis.from_scale(Vector3.ONE * 0.95)
		Game.safe_loops(arrow.create_tween(), 6).tween_method(func(v: float): am.set_instance_shader_parameter("kos", v), -0.95, 1.2, 0.16)
		var pr = pj.shot(c, from, ad, 70.0, arrow, pj.inf(c, "kumo_senkyu_suzaku", 2.6, {"knock": 20.0, "kind": "heavy", "bleed": 5.0, "hitstop": 0.12}), null, true, 1.0, func(p, _h):
			I.sac(pj, J.plaka(0.45, 0.14, 0.24), ALTIN, p, 12, 7.0, 0.8, 0.13, {"dus": 10.0, "yon": ad})
			for k in 3:
				LazyFx.g("IntonV2").yay(pj, 0.26, 0.15 - 0.03 * k, ALTIN, func(): return p + ad * 0.35 * k, ad.cross(UP).normalized(), UP, func(u: float): return [lerpf(0.3, 1.0 + 0.3 * k, 1.0 - pow(1.0 - u, 2.0)), k * 2.0, k * 2.0 + 1.5, 1.0 - smoothstep(0.3, 1.0, u)])
			_ses(p, 1.3, 0.8))
		pr.radius = 0.6
		_kuyruk(pj, pr, from, 0.26, 9, ALTIN)
		A.tel(pj, es, _yer(pr, 0.0), 0.9, {"en": 0.030})
		var g: Vector3 = pj.gp(c.global_position)
		for q in 5:
			Y._toz(pj, g + UP * 0.12, 0.8, 0.6, (Vector3(cos(q * 1.26), 0.1, sin(q * 1.26)) - ad * 0.7) * 1.8, Y.YER, 0.55)
		pj.shake(0.25)
		Sfx.play("whoosh", from, 1.2))


# ------------------------------------------------------------------ 606 Kumo Sōkei
static func kumo_sokei(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.6)
	var at: Vector3 = pj.gp(c.global_position + pj.fwd(c, t) * 4.0)
	const R := 5.0
	const DUR := 10.4
	var w := A.yerde(pj, at, R, DUR - 0.4, 0.4, 11, A.PAL, 0.18)
	var yere_r := {"RightUpperArm": Vector3(-0.15, -0.55, 0.78), "RightLowerArm": Vector3(-0.10, -0.75, 0.62)}
	var yere_l := {"LeftUpperArm": Vector3(0.15, -0.55, 0.78), "LeftLowerArm": Vector3(0.10, -0.75, 0.62)}
	J.poz(pj, c, 1.05, 0.2, [J.K(0.0, 0.3, 0, -6, J.C_R, J.C_L, LG.FIGHT), J.K(0.20, 0.85, 0, 42, yere_r, yere_l, LG.LOW), J.K(0.62, 0.88, 0, 40, yere_r, yere_l, LG.LOW), J.K(1.05, 0.15, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var er := _el(pj, c)
	var es := _el(pj, c, false)
	var A0 := randf() * TAU
	for k in 8:   # parmaklardan dış düğümlere giden teller; yük tek tek devralınır
		var a := A0 + k * TAU / 8.0
		var uc: Vector3 = pj.gp(at + Vector3(cos(a), 0, sin(a)) * R * 0.92) + UP * 0.05
		A.tel(pj, er if k % 2 == 0 else es, func() -> Vector3: return uc, 0.75, {"en": 0.032, "uz": func(e): return clampf((e - 0.02 * k) / 0.22, 0.0, 1.0), "ger": func(e): return smoothstep(0.2 + 0.03 * k, 0.45 + 0.03 * k, e)})
	var kw := [w]
	var kc := [c]
	var son := {}
	var sayac := [0]
	pj.every(DUR, 0.05, func(i, _k):
		var L: Array = pj.enemies_near(VFX.canli(kc), at, R) if VFX.canli(kc) != null else []
		var x = VFX.canli(kw)
		if x != null:
			A.bastir(x, L, R)
		if i % 5 == 0:
			for e in L:
				pj.st(e, "bind", 0.5)
				if randf() < 0.1:
					Combat.popup_text(e.global_position + UP * 2.2, "Ağa bastı!", PathJutsu.WEB)
		for e in L:   # basılan noktadan çevreye taşınan titreşim
			var id: int = e.get_instance_id()
			var yeni: bool = not son.has(id)
			var yurudu: bool = not yeni and (e.global_position - (son[id][0] as Vector3)).length() > 0.35
			if yeni or yurudu or i - int(son[id][1]) > 24:
				son[id] = [e.global_position, i]
				_titre(pj, at, e.global_position, R, kc if yeni else [], 1.0 if yeni or yurudu else 0.55)
				sayac[0] += 1
				if yeni or sayac[0] % 3 == 0:
					_ses(e.global_position, 0.9 if yeni else 0.45, 1.2 if yeni else 1.5), Callable())
	Sfx.play("whoosh", at, 1.3)
	_ses(at, 0.9)


## Titreşim: basılan yerden ipler boyunca dışa koşan kısa dalgalar; ilk basışta biri kurana ulaşır
static func _titre(pj, at: Vector3, p0: Vector3, R: float, kc: Array, g: float) -> void:
	var n := 7
	var f := randf() * TAU
	for k in n:
		var a := f + k * TAU / n + randf_range(-0.2, 0.2)
		var d := Vector3(cos(a), 0, sin(a))
		var v := (p0 - at) * Vector3(1, 0, 1)   # daireden çıkış uzaklığı
		var b := v.dot(d)
		var L := -b + sqrt(maxf(0.1, b * b - v.length_squared() + R * R * 0.88))
		_dalga(pj, func() -> Vector3: return Vector3(p0.x, 0, p0.z), func() -> Vector3: return Vector3(p0.x, 0, p0.z) + d * L, true, g, 0.35 + L * 0.05)
	if not kc.is_empty() and VFX.canli(kc) != null:
		_dalga(pj, func() -> Vector3: return p0 + UP * 0.15, _el(pj, VFX.canli(kc)), false, g, 0.45)


static func _dalga(pj, a: Callable, b: Callable, yer: bool, g: float, sn: float) -> void:
	I.serit(pj, sn, 0.075 * g, IPEK, func(u: float) -> Array:
		var P: Vector3 = a.call()
		var Q: Vector3 = b.call()
		var sd := (Q - P).cross(UP).normalized()
		var o := []
		for i in 15:
			var s := clampf(u * 1.25 - 0.25 + i / 14.0 * 0.25, 0.0, 1.0)
			var p := P.lerp(Q, s)
			var gen := sin(i / 14.0 * PI) * 0.11 * g * (1.0 - 0.6 * u)
			p += sd * sin(i * 1.5 - u * 30.0) * gen
			if yer:
				p = pj.gp(p) + UP * (0.12 + absf(sin(i * 1.5 - u * 30.0)) * gen * 0.8)
			o.append(p)
		return o, {"sa": func(u, _s): return 1.0 - smoothstep(0.55, 1.0, u)})


# ------------------------------------------------------------------ 607 Kumo Sōka
static func kumo_soka(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 22.0)
	pj.busy(c, 0.7)
	pj._face(c, tt)
	var kt := [tt]
	var sav := {"RightUpperArm": Vector3(0.35, 0.10, 0.92), "RightLowerArm": Vector3(0.65, 0.10, 0.75)}
	var kur := {"RightUpperArm": Vector3(-0.75, 0.25, -0.20), "RightLowerArm": Vector3(-0.35, 0.80, 0.30)}
	J.poz(pj, c, 1.0, 0.1, [J.K(0.0, 0.45, -50, 2, kur, J.V_L, LG.SHIFT), J.K(0.08, 0.42, -10, 14, J.V_R, J.C_L, LG.STEPIN), J.K(0.20, 0.42, 26, 18, J.V_R, J.C_L, LG.STEPIN), J.K(0.32, 0.44, 52, 20, sav, J.C_L, LG.PIVOT), J.K(0.60, 0.42, 48, 16, sav, J.C_L, LG.PIVOT), J.K(1.0, 0.15, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var from: Vector3 = pj.hand_pos(c, true)
	for k in 3:
		pj.after(k * 0.12, func():
			if not pj.live(c):
				return
			var g := Node3D.new()
			var ic := Node3D.new()
			g.add_child(ic)
			var Y_ := []
			for q in 6:   # uçuşta yarı kapalı tomurcuk
				var n := _p("tac")
				ic.add_child(n)
				Y_.append(n)
			ic.rotation.x = -PI * 0.5
			var ac := func(u: float):
				for q in 6:
					if is_instance_valid(Y_[q]):
						Y_[q].basis = Basis(UP, q * TAU / 6.0) * Basis(Vector3.RIGHT, lerpf(0.12, 1.05, u)) * Basis.from_scale(Vector3.ONE * lerpf(0.35, 0.95, u))
			ac.call(0.0)
			ic.create_tween().tween_method(ac, 0.0, 1.0, 0.55)
			Game.safe_loops(g.create_tween()).tween_property(g, "rotation:z", TAU, 0.5).from(0.0)
			var pr = pj.shot(c, from, pj.aim_at(c, VFX.canli(kt), from).rotated(UP, (k - 1) * 0.15), 26.0, g, pj.inf(c, "kumo_soka", 0.3, {"knock": 0.0, "kind": "light"}), null, false, 1.1, func(p, _h):
				_cicek(pj, pj.gp(p), 2.6, 3.5, k)
				_tuy(pj, pj.gp(p) + UP * 0.3, 6)
				if not is_instance_valid(c):
					return
				for e in pj.enemies_near(c, p, 2.8):
					pj.st(e, "bind", 3.5)
					Combat.popup_text(e.global_position + UP * 2.3, "Ağa takıldı!", PathJutsu.WEB))
			if k == 1:
				A.tel(pj, _el(pj, c), _yer(pr, 0.0), 0.8, {"en": 0.030})
			_ses(from, 0.5, 1.1 + 0.15 * k))
	Sfx.play("whoosh", from, 1.1)


## Yerde açılan ağ çiçeği: iç kat dik kalır, dış katlar sırayla üstünden devrilir; kenar düğümleri son anda gerilir
static func _cicek(pj, p: Vector3, R: float, sure: float, tohum: int) -> void:
	var f := tohum * 1.3 + randf()
	var KT := [[5, 0.42, 0.62, 0.00], [7, 0.70, 1.12, 0.05], [9, 1.0, 1.46, 0.10]]   # yaprak sayısı, boy, yatış, gecikme
	for ki in 3:
		var q: Array = KT[ki]
		var n: int = q[0]
		_dizi(pj, "tac", n, sure + 0.45, func(i: int, el: float) -> Transform3D:
			var a := f + (i + 0.5 * (ki % 2)) * TAU / n + 0.06 * sin(i * 2.7)
			var e := el - float(q[3]) - 0.012 * i
			var u := smoothstep(0.0, 0.18, e)
			var ger := 0.10 * sin(clampf((e - 0.16) / 0.20, 0.0, 1.0) * PI) * exp(-e)   # uçtaki düğüm gerilince yaprak bir an uzar
			var kap := smoothstep(sure, sure + 0.4, el)
			var yat := lerpf(0.10, float(q[2]), u) + 0.06 * sin(clampf((e - 0.15) / 0.3, 0.0, 1.0) * TAU) + 0.02 * sin(el * 2.0 + i)
			var L := R * float(q[1]) * lerpf(0.25, 1.0, u) * (1.0 + ger) * (1.0 - kap)
			var B := Basis(UP, a) * Basis(Vector3.RIGHT, yat) * Basis.from_scale(Vector3(maxf(0.001, L) * (0.85 if ki == 2 else 1.0), maxf(0.001, L), maxf(0.001, L) * 0.7))
			var uc := p + Basis(UP, a) * Vector3(0, 0, 1) * L * sin(yat)
			var yk: float = clampf(pj.gp(uc).y - p.y, -0.6, 0.8) * 0.5
			return Transform3D(B, p + UP * (0.06 + 0.02 * ki + yk * 0.5)), IPEK if ki != 1 else PAL)
	pj.after(0.22, func(): _ses(p, 0.8, 1.2))


# ------------------------------------------------------------------ 615 Amagumo
static func amagumo(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.8)
	pj.anim(c, "seal", 1.0)
	var tt = pj.tg(c, t, 26.0)
	var at: Vector3 = pj.gp(tt.global_position if tt else c.global_position + c.face_dir() * 10.0)
	const YUK := 9.0
	var top := at + UP * YUK
	const DUR := 3.0
	# tavan ağı ve beş kalın bağ
	var w := A.ag(5.2, 15, 8, 5)
	I.koy(pj, w, top)
	w.global_basis = Basis(Vector3.RIGHT, PI * 0.5)
	I.git(w, "acil", 0.0, 1.0, 0.30).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	w.set_instance_shader_parameter("kabar", 0.6)
	I.git(w, "coz", 0.0, 1.0, 0.5, DUR - 0.5)
	I.sil(w, DUR + 0.05)
	for k in 5:
		var a := k * TAU / 5.0 + 0.3
		var rim := top + Vector3(cos(a), 0, sin(a)) * 4.9
		var gnd: Vector3 = pj.gp(at + Vector3(cos(a), 0, sin(a)) * 8.0)
		A.tel(pj, func() -> Vector3: return gnd, func() -> Vector3: return rim, DUR, {"en": 0.085, "sark": 0.05, "uz": func(e): return clampf((e - 0.02 * k) / 0.16, 0.0, 1.0)})
	# dev ana örümcek ağın altında baş aşağı; keseyi bırakıp geri çekilir
	A.orumcekler(pj, 1, DUR, func(_i, el: float):
		var v := smoothstep(0.05, 0.25, el) * (1.0 - smoothstep(DUR - 0.5, DUR - 0.05, el))
		var cek := 0.35 * smoothstep(0.35, 0.8, el)
		var bs := 5.0 * maxf(0.001, v)
		return [Transform3D(Basis(Vector3.RIGHT, PI) * Basis(UP, 0.6 + 0.2 * sin(el * 2.0)) * Basis.from_scale(Vector3.ONE * bs), top - UP * (0.35 - cek * 0.5)), el * 7.0, 0.35, -1.0, 0.0])
	# kese: altından yarılır, altı dilim yukarı kıvrılıp boşalır
	var ks := top - UP * 1.75
	_dizi(pj, "dilim", 6, 2.2, func(i: int, el: float) -> Transform3D:
		var sis := 1.0 + 0.14 * smoothstep(0.22, 0.36, el) * (1.0 - smoothstep(0.38, 0.46, el)) + 0.03 * sin(el * 30.0) * smoothstep(0.1, 0.35, el) * (1.0 - smoothstep(0.36, 0.42, el))
		var ac := smoothstep(0.36 + 0.02 * i, 0.60 + 0.03 * i, el)
		ac += 0.12 * sin(ac * PI)
		var son := 1.0 - smoothstep(1.7, 2.15, el)
		var a := i * TAU / 6.0
		return Transform3D(Basis(UP, a) * Basis(Vector3.RIGHT, -ac * (1.25 + 0.15 * sin(i * 2.0))) * Basis.from_scale(Vector3(1.0 - 0.35 * ac, 1.0, 1.0) * 1.7 * sis * maxf(0.001, smoothstep(0.02, 0.20, el) * son)), ks), IPEK)
	pj.after(0.38, func():
		_tuy(pj, ks - UP * 1.4, 14)
		_ses(ks, 1.4, 0.8))
	Sfx.play("th_bugs", at, 0.7)
	# yavrular: her biri kendi boyundaki telde sarkar, bir an sallanır, sonra yere iner
	const N := 40
	var V := []
	var hits := []
	for k in N:
		var land: Vector3 = pj.gp(at + Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)).normalized() * randf_range(0.0, 6.0))
		var a := randf() * TAU
		var ust := ks - UP * randf_range(0.8, 1.8) + Vector3(cos(a), 0, sin(a)) * randf_range(0.0, 0.5)
		V.append([ust, land, 0.4 + k * 0.03, randf_range(0.25, 0.80), randf() * TAU, randf_range(0.8, 1.25)])
		pj.after(0.4 + k * 0.03, func():
			if k % 3 == 0:
				pj.after(0.55, func():
					if not is_instance_valid(c):
						return
					for h in pj.hit(c, land + UP * 0.6, 1.8, pj.inf(c, "amagumo", 0.06, {"knock": 0.0, "kind": "light"}), hits):
						hits.append(h)
						pj.st(h, "bind", 2.8)
						A.sarili(pj, h, (h.global_position - at) if (h.global_position - at).length() > 0.3 else h.face_dir(), 2.6, 9)
						Combat.popup_text(h.global_position + UP * 2.3, "İplere sarıldı!", WEB)))
	var yer := func(i: int, el: float) -> Vector3:
		var v: Array = V[i]
		var e: float = el - float(v[2])
		if e <= 0.0:
			return v[0]
		var ust: Vector3 = v[0]
		var inis: Vector3 = v[1]
		var yay := ust.lerp(Vector3(inis.x, ust.y, inis.z), 0.75)   # dışa savrulan sarkış
		var u1 := smoothstep(0.0, 0.26, e)
		var ask := ust.lerp(Vector3(yay.x, lerpf(ust.y, inis.y, float(v[3])), yay.z), u1) + Vector3(cos(v[4]), 0, sin(v[4])) * 0.22 * sin(e * 11.0) * u1
		return ask.lerp(inis + UP * 0.05, pow(clampf((e - 0.30) / 0.28, 0.0, 1.0), 1.6))
	var TS := 2.9
	A.orumcekler(pj, N, TS, func(i: int, el: float):
		var e: float = el - float(V[i][2])
		if e < 0.0:
			return null
		var p: Vector3 = yer.call(i, el)
		var in_ := e > 0.58
		var kos := Vector3(cos(V[i][4]), 0, sin(V[i][4]))
		if in_:
			p = pj.gp(p + kos * minf(e - 0.58, 0.9) * 1.1) + UP * 0.03
		var B := J._yon(UP, kos) if in_ else J._yon((ks - p).normalized() * -1.0 if e < 0.30 else UP, kos)
		return [Transform3D(B * Basis.from_scale(Vector3.ONE * 0.85 * float(V[i][5]) * (1.0 - smoothstep(TS - 0.45, TS - 0.05, el))), p), el * 16.0 + i, 1.0 if in_ else 0.3, -1.0, 0.0])
	_dizi(pj, "tel", N, TS, func(i: int, el: float) -> Transform3D:
		var e: float = el - float(V[i][2])
		if e < 0.02:
			return Transform3D(Basis.from_scale(Vector3.ONE * 0.0001), ks)
		var p: Vector3 = yer.call(i, el)
		var kop := smoothstep(0.9, 1.4, e)   # iner inmez tel üstten kopup yığılır
		var ust: Vector3 = (V[i][0] as Vector3).lerp(p, kop)
		var L := p.distance_to(ust)
		if L < 0.02:
			return Transform3D(Basis.from_scale(Vector3.ONE * 0.0001), p)
		return Transform3D(J._yon((ust - p) / L, Vector3.RIGHT) * Basis.from_scale(Vector3(0.016, L, 0.016)), p))


# ------------------------------------------------------------------ 616 Kumosōkai
static func kumosokai(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 22.0)
	pj.busy(c, 0.5)
	pj._face(c, tt)
	J.poz(pj, c, 0.90, 0.1, [J.K(0.0, 0.50, -52, -6, {"RightUpperArm": Vector3(-0.55, 0.55, -0.50), "RightLowerArm": Vector3(-0.10, 0.90, -0.30)}, J.V_L, LG.SHIFT), J.K(0.10, 0.44, 40, 28, J.V_R, J.C_L, LG.STEPIN), J.K(0.40, 0.46, 44, 26, {"RightUpperArm": Vector3(0.25, -0.30, 0.90), "RightLowerArm": Vector3(0.40, -0.45, 0.80)}, J.C_L, LG.STEPIN), J.K(0.90, 0.15, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var from: Vector3 = pj.hand_pos(c, true)
	var ball := Node3D.new()
	var y_ := _p("yumak")
	ball.add_child(y_)
	y_.scale = Vector3.ONE * 0.20
	Game.safe_loops(y_.create_tween()).tween_property(y_, "rotation:x", -TAU, 0.3).from(0.0)
	var el := _el(pj, c)
	var pr = pj.shot(c, from, pj.aim_at(c, tt, from), 28.0, ball, pj.inf(c, "kumosokai", 0.2, {"knock": 0.0, "kind": "light"}), tt, false, 1.0, func(p, _h):
		var d: Vector3 = ((p - c.global_position) * Vector3(1, 0, 1)).normalized() if is_instance_valid(c) else Vector3.FORWARD
		if d.length() < 0.1:
			d = Vector3.FORWARD
		var g: Vector3 = pj.gp(p)
		var o := Vector3(p.x, maxf(p.y, g.y + 1.45), p.z) + d * 0.25
		var sd := d.cross(UP)
		# merkezden dışa: önce ana teller fırlar, ağ ardından açılır
		var w := A.ag(2.35, 13, 8, 13)
		I.koy(pj, w, o)
		w.global_basis = Basis.looking_at(d, UP)   # ön yüz geldiği yöne
		w.set_instance_shader_parameter("acil", 0.0)
		I.git(w, "acil", 0.06, 1.0, 0.20, 0.05).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		I.git(w, "kabar", 0.0, -0.45, 0.16, 0.18).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		I.git(w, "nabiz", 0.0, 1.2, 0.35, 0.22)
		I.git(w, "coz", 0.0, 1.0, 0.45, 3.4)
		I.sil(w, 3.9)
		for k in 8:
			var a := k * TAU / 8.0 + 0.26
			var v := sd * cos(a) + UP * sin(a)
			var uc: Vector3 = o + v * (3.1 + 0.5 * (k % 2)) + d * 0.35
			if v.y < 0.35:
				uc = pj.gp(o + sd * cos(a) * (2.6 + 0.6 * (k % 2)) + d * (0.8 if k % 2 == 0 else -0.6))
			A.tel(pj, func() -> Vector3: return o, func() -> Vector3: return uc, 3.65, {"en": 0.075, "sark": 0.05, "uz": func(e): return clampf(e / 0.11, 0.0, 1.0), "ger": func(e): return smoothstep(0.08, 0.22, e)})
		var cek := _p("yumak")
		I.koy(pj, cek, o - d * 0.1)
		cek.scale = Vector3.ONE * 0.22
		var tw := cek.create_tween()
		tw.tween_property(cek, "scale", Vector3.ONE * 0.10, 0.22).set_ease(Tween.EASE_IN)
		tw.tween_interval(3.1)
		tw.tween_property(cek, "scale", Vector3.ONE * 0.001, 0.3)
		tw.tween_callback(cek.queue_free)
		_tuy(pj, p, 8)
		_ses(p, 1.3, 0.9)
		if not is_instance_valid(c):
			return
		for e in pj.enemies_near(c, p, 3.0):
			pj.st(e, "bind", 3.4)
			if e is CharacterBody3D:
				e.velocity = Vector3.ZERO
			A.sarili(pj, e, -d, 3.2, 21)
			J.poz(pj, e, 3.3, 0.2, [J.K(0.0, 0.2, 0, 0, J.G_R, J.G_L, LG.FIGHT), J.K(0.20, 0.10, 0, -14, {"RightUpperArm": Vector3(-0.85, 0.45, -0.20), "RightLowerArm": Vector3(-0.60, 0.70, -0.10)}, {"LeftUpperArm": Vector3(0.90, 0.20, -0.20), "LeftLowerArm": Vector3(0.75, 0.55, -0.10)}, LG.FIGHT),
				J.K(3.0, 0.14, 0, 6, {"RightUpperArm": Vector3(-0.85, 0.35, -0.15), "RightLowerArm": Vector3(-0.60, 0.70, -0.10)}, {"LeftUpperArm": Vector3(0.90, 0.12, -0.15), "LeftLowerArm": Vector3(0.75, 0.55, -0.10)}, LG.FIGHT), J.K(3.3, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
			Combat.popup_text(e.global_position + UP * 2.3, "Ağa asıldı!", WEB))
	A.tel(pj, el, _yer(pr, 0.0), 0.8, {"en": 0.040})
	Sfx.play("whoosh", from, 1.4, 0.5)
	_ses(from, 0.6, 1.2)


# ------------------------------------------------------------------ 617 Kumonendo
static func kumonendo(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 18.0)
	pj.busy(c, 0.9)
	pj._face(c, tt)
	var ag := _agiz(pj, c)
	var mo: Vector3 = ag.call()
	var tut_r := {"RightUpperArm": Vector3(-0.15, -0.35, 0.85), "RightLowerArm": Vector3(0.40, 0.40, 0.80)}
	var tut_l := {"LeftUpperArm": Vector3(0.10, -0.25, 0.92), "LeftLowerArm": Vector3(-0.25, 0.30, 0.90)}
	J.poz(pj, c, 0.60, 0.08, [J.K(0.0, 0.35, 0, -20, J.C_R, J.C_L, LG.FIGHT), J.K(0.08, 0.48, 0, 30, J.C_R, J.C_L, LG.STEPIN), J.K(0.30, 0.46, 0, 22, tut_r, tut_l, LG.STEPIN), J.K(0.60, 0.50, 0, 6, tut_r, tut_l, LG.SHIFT)])
	var ball := Node3D.new()
	var uc := _p("yapisik", PAL)
	ball.add_child(uc)
	uc.set_instance_shader_parameter("islak", 0.8)
	uc.basis = Basis(Vector3.RIGHT, PI * 0.5) * Basis.from_scale(Vector3(0.35, 1.5, 0.35))   # uçta giderek yassılaşır (+Y geriye, ipe)
	uc.create_tween().tween_property(uc, "scale", Vector3(0.62, 0.9, 0.62), 0.35)
	var pr = pj.shot(c, mo, pj.aim_at(c, tt, mo), 34.0, ball, pj.inf(c, "kumonendo", 0.25, {"knock": 0.0, "kind": "light"}), tt, false, 0.8, func(p, h):
		_tuy(pj, p, 7, PAL)
		if h == null or not pj.live(h) or not pj.live(c):
			return
		pj.st(h, "bind", 1.2)
		var kh := [h]
		var bs: float = pj.body_scale(h)
		var gg: Callable = J.kon(pj, h, "Chest", 1.6)
		var yp := _p("yapisik", PAL)
		yp.set_instance_shader_parameter("islak", 0.8)
		I.koy(pj, yp, p)
		var ky := [yp]
		var ip_uc := [p]
		pj.every(1.32, 1.0 / 60.0, func(_i, k):   # yassı uç göğse yapışır, ip gerildikçe ona doğru uzar
			var y = VFX.canli(ky)
			if y == null:
				return
			var el: float = k * 1.32
			var g: Vector3 = (gg.call() as Transform3D).origin
			var d := ((ag.call() as Vector3) - g).normalized()
			var u := smoothstep(0.0, 0.08, el)
			y.global_transform = Transform3D(J._yon(d, UP) * Basis.from_scale(Vector3(lerpf(0.4, 0.62, u), 0.55 + 0.30 * smoothstep(0.25, 0.45, el), lerpf(0.4, 0.62, u)) * bs * (1.0 - smoothstep(1.15, 1.30, el))), g + d * 0.10 * bs)
			ip_uc[0] = g + d * (0.10 + 0.36 * (0.55 + 0.30 * smoothstep(0.25, 0.45, el))) * bs, yp.queue_free)
		J3.hortum(pj, 1.32, func(_el_: float) -> Array:
			var a0: Vector3 = ag.call()
			var b0: Vector3 = ip_uc[0]
			var L := a0.distance_to(b0)
			var o := []
			for i in 26:
				var s := i / 25.0
				o.append(a0.lerp(b0, s) - UP * L * 0.03 * sin(s * PI))
			return o, func(s: float): return lerpf(0.045, 0.062, s), func(_e: float, s: float): return 0.18 + 0.22 * sin(s * 95.0), func(el: float): return 1.0 - smoothstep(1.02, 1.30, el), PAL)
		A.sarili(pj, h, (c.global_position - h.global_position), 1.2, 17)
		_ses(p, 1.0, 0.8)
		pj.after(0.35, func():
			var hh = VFX.canli(kh)
			if hh == null or not pj.live(hh) or not pj.live(c):
				return
			# savur: yana yay çizerek kaldır, yere çarp
			var yn := 1.0 if randf() < 0.5 else -1.0
			var side: Vector3 = c.face_dir().cross(UP).normalized() * yn
			var a0: Vector3 = hh.global_position
			var land: Vector3 = pj.gp(c.global_position + side * 4.0 + c.face_dir() * 2.0)
			J.poz(pj, c, 0.95, 0.5, [J.K(0.0, 0.55, -34 * yn, -10, tut_r, tut_l, LG.SHIFT), J.K(0.22, 0.25, 0, -26, {"RightUpperArm": Vector3(-0.15, 0.55, 0.65), "RightLowerArm": Vector3(0.30, 0.80, 0.40)}, {"LeftUpperArm": Vector3(0.10, 0.60, 0.62), "LeftLowerArm": Vector3(-0.20, 0.85, 0.40)}, LG.FIGHT),
				J.K(0.48, 0.80, 52 * yn, 40, tut_r, tut_l, LG.LOW), J.K(0.70, 0.80, 50 * yn, 38, tut_r, tut_l, LG.LOW), J.K(0.95, 0.15, 0, 0, J.G_R, J.G_L, LG.FIGHT)])   # bütün gövde ipi savurur
			_ses(c.global_position, 1.2, 0.6)
			var tw = hh.create_tween()
			tw.tween_method(func(u: float):
				var x = VFX.canli(kh)
				if x != null and pj.live(x):
					x.global_position = a0.lerp(land, u) + UP * sin(u * PI) * 5.0, 0.0, 1.0, 0.5).set_trans(Tween.TRANS_SINE)
			tw.tween_callback(func():
				var x = VFX.canli(kh)
				if x != null and pj.live(x) and is_instance_valid(c):
					x.take_hit(pj.inf(c, "kumonendo", 0.55, {"knock": 4.0, "launch": 3.0, "kind": "heavy", "hitstop": 0.06}))
					Y._ezik(pj, land, 1.1, 5.0)
					Y._tas(pj, land + UP * 0.1, 7, 5.0, 0.16)
					for q in 6:
						Y._toz(pj, land + UP * 0.15, 0.9, 0.65, Vector3(cos(q * 1.05), 0.2, sin(q * 1.05)) * 2.1, Y.YER, 0.6)
					Sfx.play("hit_heavy", land, 0.8)
					pj.shake(0.4))))
	# uçan ip: dudaktan uca
	var iu := _yer(pr, 0.0)
	var vur := [false]
	var kp := [pr]
	J3.hortum(pj, 0.8, func(_e: float) -> Array:
		if VFX.canli(kp) == null:
			vur[0] = true
		var a0: Vector3 = ag.call()
		var b0: Vector3 = iu.call()
		if vur[0] or a0.distance_to(b0) < 0.2:
			return []
		var o := []
		for i in 20:
			var s := i / 19.0
			o.append(a0.lerp(b0, s) + UP * 0.05 * sin(s * 14.0 - _e * 40.0) * sin(s * PI))
		return o, func(s: float): return lerpf(0.040, 0.060, s), func(_e: float, s: float): return 0.18 + 0.22 * sin(s * 80.0), func(_e: float): return 1.0, PAL)
	Sfx.play("th_ink", mo, 0.8, 0.6)
	_ses(mo, 0.7, 0.9)
