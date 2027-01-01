class_name SomaV2
## Sōma ikizleri (klan 621-624): ortak omuz / kalça kökünden çıkan gerçek uzuvlar, kendi omurgası olan ikinci gövde, omuzda beliren yüz.
## Oynanış sayıları eskisiyle aynı.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const Y = preload("res://scripts/combat/fx/yang_v2.gd")
const J = preload("res://scripts/combat/fx/jugo_v2.gd")
const J3 = preload("res://scripts/combat/fx/jugo_v3.gd")
const IK = preload("res://scripts/combat/fx/lib/ikiz_lib.gd")
const LG = preload("res://scripts/combat/style_legs.gd")
const UP := Vector3.UP
const PAL := [Color("564450"), Color("B48D80"), Color("E8C3AB")]
const YOK := 0.001


static func _ses(p: Vector3, g := 1.0, t := 1.0) -> void:   # kısa kasılma + kumaş gerilmesi
	Sfx.play("th_flesh", p, 1.25 * t, 0.7 * g)
	Sfx.play("whoosh", p, 0.55 * t, 0.35 * g)


static func _yumruk(pj, c: Node3D, L: Array, sn: float) -> void:   # parmaklar gerçekten kapanır
	var o = Y._ov(c)
	if o == null:
		return
	for t in L:
		o.fist[t] = 1.0
	var ko := [o]
	pj.after(sn, func():
		var x = VFX.canli(ko)
		if x != null:
			for t in L:
				x.fist.erase(t))


static func _carp(pj, p: Vector3, d: Vector3, s: float) -> void:   # temas: iki kesik yay + yöne savrulan kısa kıymık
	var sd := d.cross(UP).normalized()
	for k in 2:
		LazyFx.g("IntonV2").yay(pj, 0.20, 0.11 * s, PAL, func(): return p + d * 0.12 * k, sd, UP, func(u: float): return [lerpf(0.10, 0.48 + 0.16 * k, 1.0 - pow(1.0 - u, 2.0)) * s, 0.5 + k * 3.0, 0.5 + k * 3.0 + 1.35, 1.0 - smoothstep(0.35, 1.0, u)])
	I.sac(pj, I.kiymik_mesh(), PAL, p, 6, 5.0 * s, 0.35, 0.18 * s, {"yon": d * 1.6, "uzun": 1.5, "dus": 3.0})


# ------------------------------------------------------------------ 621 Sōma no Kō
static func soma_no_ko(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 7.0)
	pj.busy(c, 1.0)
	pj._jump_at(c, tt, 0.0, 9.0)
	var sag := {"RightUpperArm": Vector3(-0.05, 0.02, 1.0), "RightLowerArm": Vector3(0.05, 0.02, 1.0)}
	var kur := {"RightUpperArm": Vector3(-0.50, -0.30, -0.60), "RightLowerArm": Vector3(-0.10, 0.20, 0.97)}
	var kor := {"LeftUpperArm": Vector3(0.35, -0.65, 0.45), "LeftLowerArm": Vector3(-0.30, 0.45, 0.80)}
	# yük ortak köprücükte: ikizin çıktığı omuz çöker, asıl gövde öbür yana denge kurar
	J.poz(pj, c, 1.30, 0.35, [J.K(0.0, 0.35, 0, 18, J.G_R, J.G_L, LG.FIGHT), J.K(0.18, 0.62, 26, 34, kur, kor, LG.LOW), J.K(0.30, 0.55, -34, 14, kur, kor, LG.SHIFT), J.K(0.36, 0.50, 34, 20, sag, kor, LG.PIVOT), J.K(0.49, 0.55, -20, 22, kur, kor, LG.SHIFT), J.K(0.60, 0.56, -28, 18, kur, kor, LG.SHIFT), J.K(0.66, 0.50, 36, 24, sag, kor, LG.PIVOT), J.K(0.88, 0.48, 30, 18, sag, kor, LG.PIVOT), J.K(1.30, 0.15, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	const DUR := 1.34
	_yumruk(pj, c, ["Right", "Left"], 1.1)
	var son := []
	var ek := func(el: float) -> Dictionary:
		var ac := smoothstep(0.06, 0.26, el)
		ac += 0.10 * sin(ac * PI)
		var kp := 1.0 - smoothstep(1.00, 1.28, el)
		var a := ac * kp
		var kol := IK.ac_kapa(el, 0.12, 0.18, 0.92, 0.22)
		# ikizin omurgası: asıl gövdenin sol omzunun arkasından kendi kavisiyle dışarı
		var yy := {"Spine": [Vector3(0.62, 0.70, -0.42), a * 0.85], "Chest": [Vector3(0.62, 0.86, -0.16), a * 0.9], "UpperChest": [Vector3(0.34, 0.96, 0.18), a * 0.9], "Neck": [Vector3(0.10, 0.95, 0.32), a * 0.8]}
		var v1 := smoothstep(0.44, 0.50, el) * (1.0 - smoothstep(0.56, 0.62, el)) + smoothstep(0.61, 0.66, el) * (1.0 - smoothstep(0.86, 0.98, el))   # ikizin yumruğu: ikinci ve üçüncü vuruş
		var kr := Vector3(0.70, 0.05, -0.40).lerp(Vector3(-0.18, 0.04, 0.98), v1)
		var ko := Vector3(0.25, 0.65, 0.60).lerp(Vector3(-0.22, -0.02, 0.98), v1)
		yy["LeftUpperArm"] = [kr, 1.0]
		yy["LeftLowerArm"] = [ko, 1.0]
		yy["RightUpperArm"] = [Vector3(-0.10, -0.55, 0.60), 1.0]
		yy["RightLowerArm"] = [Vector3(0.35, -0.10, 0.90), 1.0]
		return {"yon": yy, "bas": [lerpf(48.0, -14.0, smoothstep(0.24, 0.42, el)) * a, -10.0 * a + 8.0 * sin(el * 9.0) * a], "yumruk": ["Left"],
			"olc": {"LeftUpperLeg": YOK, "RightUpperLeg": YOK, "Neck": maxf(YOK, smoothstep(0.08, 0.24, el) * kp), "LeftUpperArm": kol[0], "LeftLowerArm": minf(1.0, kol[1] * 1.2), "LeftHand": minf(1.0, kol[2] * 1.2), "RightUpperArm": kol[0]}}
	son.append(IK.ikiz(pj, c, DUR, ek))
	# çıkış yeri: omuz arkasında gerilen deri şeritleri
	var gg: Callable = J.kon(pj, c, "UpperChest", DUR)
	var kc := [c]
	for k in 4:
		J3.hortum(pj, 1.25, func(el: float) -> Array:
			var x = VFX.canli(kc)
			if x == null or not is_instance_valid(son[0]):
				return []
			var f: Vector3 = x.face_dir()
			var l := UP.cross(f)
			var A: Vector3 = (gg.call() as Transform3D).origin + l * 0.07 - f * 0.07 + UP * (0.10 - 0.07 * k)
			var B: Vector3 = IK.son_kemik(son[0], "UpperChest") - l * 0.05 + UP * (0.10 - 0.07 * k)
			var o := []
			for i in 9:
				var s := i / 8.0
				o.append(A.lerp(B, s) + (UP * -0.05 - f * 0.03) * sin(s * PI) * (1.0 + 0.3 * k))
			return o, func(s: float): return lerpf(0.030, 0.012, sin(s * PI)), func(el: float, s: float): return 0.25 * sin(s * 7.0 + el * 9.0) + 0.2, func(el: float): return smoothstep(0.06, 0.14, el) * (1.0 - smoothstep(0.95, 1.2, el)), PAL)
	_ses(c.global_position, 1.1)
	for k in 3:
		pj.after(0.35 + k * 0.15, func():
			if pj.live(c):
				var d: Vector3 = c.face_dir()
				var at: Vector3 = c.global_position + UP * 1.2 + d * 1.2
				var hs: Array = pj.hit(c, at, 1.8, pj.inf(c, "soma_no_ko", 0.9, {"knock": 6.0 + k * 4.0, "kind": "heavy"}))
				if not hs.is_empty():
					var l := UP.cross(d)
					if k != 1:
						_carp(pj, hs[0].global_position + UP * 1.25 - d * 0.25 - l * 0.12, d, 1.0 + 0.2 * k)
					if k != 0:
						_carp(pj, hs[0].global_position + UP * 1.45 - d * 0.25 + l * 0.20, d, 1.0 + 0.2 * k)
				Sfx.play("punch", at, 0.95 - 0.08 * k))
	Sfx.play("punch", c.global_position, 0.9)


# ------------------------------------------------------------------ 622 Tarenken
static func tarenken(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.55)
	var tt = pj.tg(c, t, 4.0)
	if tt and "facing" in c:
		var dd: Vector3 = tt.global_position - c.global_position
		c.facing = atan2(-dd.x, -dd.z)
	var ana := {"RightUpperArm": Vector3(-0.04, 0.02, 1.0), "RightLowerArm": Vector3(0.04, 0.02, 1.0)}
	var kur := {"RightUpperArm": Vector3(-0.48, -0.25, -0.65), "RightLowerArm": Vector3(-0.10, 0.10, 0.98)}
	var kor := {"LeftUpperArm": Vector3(0.30, -0.70, -0.30), "LeftLowerArm": Vector3(0.10, 0.10, 0.98)}
	J.poz(pj, c, 0.80, 0.12, [J.K(0.0, 0.45, -44, 6, kur, J.G_L, LG.SHIFT), J.K(0.06, 0.46, -48, 6, kur, J.G_L, LG.SHIFT), J.K(0.12, 0.44, 42, 20, ana, kor, LG.PIVOT), J.K(0.34, 0.42, 38, 16, ana, kor, LG.PIVOT), J.K(0.80, 0.12, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	_yumruk(pj, c, ["Right", "Left"], 0.62)
	# aynı omuz kökünden iki yardımcı kol: biri üstte, biri altta; kapanışta ana kolun arkasına toplanır
	for k in 2:
		var yk := 0.44 if k == 0 else -0.52
		var yn := -0.16 if k == 0 else -0.20
		IK.ikiz(pj, c, 0.72, func(el: float) -> Dictionary:
			var o := IK.ac_kapa(el, 0.015 + 0.015 * k, 0.12, 0.42, 0.24)
			var v := smoothstep(0.055 + 0.012 * k, 0.135 + 0.012 * k, el)
			var top := smoothstep(0.34, 0.58, el)
			var u := Vector3(-0.60, yk * 0.6, -0.45).lerp(Vector3(yn, yk, 0.90), v).lerp(Vector3(-0.06, 0.0, 1.0), top)
			var a := Vector3(-0.10, yk * 0.8, 0.95).lerp(Vector3(-0.02, yk * 0.42, 0.98), v).lerp(Vector3(0.02, 0.0, 1.0), top)
			return {"yon": {"RightUpperArm": [u, 1.0], "RightLowerArm": [a, 1.0]}, "yumruk": ["Right"], "olc": {"Neck": YOK, "LeftUpperArm": YOK, "LeftUpperLeg": YOK, "RightUpperLeg": YOK, "RightUpperArm": o[0] * 0.98, "RightLowerArm": minf(1.0, o[1]), "RightHand": minf(1.0, o[2] * 1.1)}})
	_ses(c.global_position, 0.9, 1.2)
	pj.after(0.12, func():
		if not pj.live(c):
			return
		Sfx.play("punch", c.global_position, 0.85)
		var d: Vector3 = c.face_dir()
		var at: Vector3 = c.global_position + UP * 1.2 + d * 1.3
		var hs: Array = pj.hit(c, at, 1.4, pj.inf(c, "tarenken", 0.55, {"knock": 9.0, "kind": "heavy", "hitstop": 0.08}))
		if not hs.is_empty():
			for k in 3:   # üç yumruk üç ayrı yükseklikte
				_carp(pj, at + d * 0.15 + UP * (0.36 - 0.36 * k), d, 0.85 if k != 1 else 1.1))


# ------------------------------------------------------------------ 623 Tarenkyaku
static func tarenkyaku(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.75)
	var tt = pj.tg(c, t, 4.0)
	if tt:
		pj._face(c, tt)
	var ds := {"LeftUpperLeg": Vector3(0.14, -0.90, 0.30), "LeftLowerLeg": Vector3(0.05, -0.96, -0.26), "LeftFoot": Vector3(0.30, -0.35, 0.88)}   # sol ayak yerde kalır
	var kal := ds.duplicate()
	kal.merge({"RightUpperLeg": Vector3(-0.35, -0.10, 0.85), "RightLowerLeg": Vector3(-0.30, -0.80, -0.35), "RightFoot": Vector3(-0.20, -0.85, 0.40)})
	var vur := ds.duplicate()
	vur.merge({"RightUpperLeg": Vector3(-0.28, 0.10, 0.94), "RightLowerLeg": Vector3(-0.06, 0.12, 0.99), "RightFoot": Vector3(-0.15, 0.85, 0.45)})
	var kr := {"RightUpperArm": Vector3(-0.60, -0.45, -0.30), "RightLowerArm": Vector3(-0.50, 0.10, 0.60)}
	var kl := {"LeftUpperArm": Vector3(0.45, -0.55, 0.40), "LeftLowerArm": Vector3(-0.20, 0.55, 0.70)}
	J.poz(pj, c, 0.95, 0.22, [J.K(0.0, 0.25, -20, 4, J.G_R, J.G_L, LG.FIGHT), J.K(0.07, 0.30, -30, -4, kr, kl, kal), J.K(0.20, 0.28, 38, -14, kr, kl, vur), J.K(0.46, 0.28, 42, -16, kr, kl, vur), J.K(0.66, 0.30, 10, 4, J.G_R, kl, kal), J.K(0.95, 0.12, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	_yumruk(pj, c, ["Right", "Left"], 0.7)
	# kalça kökünden faz farkıyla uzanan iki bacak: önce alçak, sonra yüksek
	for k in 2:
		var vt := 0.10 if k == 0 else 0.34
		var hd := Vector3(-0.34, -0.42, 0.84) if k == 0 else Vector3(-0.20, 0.62, 0.76)
		IK.ikiz(pj, c, 0.90, func(el: float) -> Dictionary:
			var o := IK.ac_kapa(el, 0.0 + 0.10 * k, 0.12, 0.52, 0.28)
			var v := smoothstep(vt - 0.09, vt, el)
			var top := smoothstep(0.50, 0.74, el)
			var u := Vector3(-0.45, -0.35, 0.60).lerp(hd, v).lerp(Vector3(-0.28, 0.02, 0.94), top)
			var a := Vector3(-0.35, -0.70, -0.45).lerp(hd + Vector3(0.20, 0.04, 0.10), v).lerp(Vector3(-0.10, 0.05, 0.99), top)
			return {"yon": {"RightUpperLeg": [u, 1.0], "RightLowerLeg": [a, 1.0]}, "olc": {"Neck": YOK, "LeftUpperArm": YOK, "RightUpperArm": YOK, "LeftUpperLeg": YOK, "RightUpperLeg": o[0] * 0.98, "RightLowerLeg": minf(1.0, o[1]), "RightFoot": minf(1.0, o[2] * 1.1)}})
	_ses(c.global_position, 0.9, 1.1)
	for k in 3:
		pj.after(0.1 + k * 0.12, func():
			if not pj.live(c):
				return
			Sfx.play("hit_heavy" if k == 2 else "punch", c.global_position, 0.9 + k * 0.05)
			var d: Vector3 = c.face_dir()
			var at: Vector3 = c.global_position + UP * 0.9 + d * 1.4
			var hs: Array = pj.hit(c, at, 1.5, pj.inf(c, "tarenkyaku", 0.25 if k < 2 else 0.4, {"knock": 3.0 if k < 2 else 13.0, "launch": 0.0 if k < 2 else 5.0, "kind": "light" if k < 2 else "heavy", "hitstop": 0.05}))
			var l := UP.cross(d)
			var kc := [c]   # tekmenin izlediği ince yay, her biri kendi irtifasında
			LazyFx.g("IntonV2").yay(pj, 0.24, 0.12, PAL, func():
				var x = VFX.canli(kc)
				return (x.global_position if x != null else at) + UP * (0.45 + 0.50 * k), (d * 0.95 - l * 0.3).normalized(), (l + UP * 0.25).normalized(), func(u: float): return [1.15, -1.5 + 1.5 * smoothstep(0.0, 0.6, u) - 0.5, -1.5 + 1.7 * smoothstep(0.0, 0.45, u), 0.85 * (1.0 - smoothstep(0.4, 1.0, u))])
			if not hs.is_empty():
				_carp(pj, at + d * 0.1 + UP * (0.45 * (k - 1)), d, 0.8 + 0.25 * k))


# ------------------------------------------------------------------ 624 Kisei Kikai no Jutsu
const YUZ_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque;
""" + I.RENK + """
uniform vec3 deri : source_color = vec3(0.9, 0.72, 0.6);
instance uniform float cik = 0.0;
instance uniform float agz = 0.0;
instance uniform float dol = 0.0;
varying vec3 wn;
varying vec4 vc;
varying vec3 lp;
""" + I.GUR + """
void vertex() {
	vc = COLOR; lp = VERTEX;
	float k = clamp(cik * 1.7 - (1.0 - vc.b) * 0.5 - 0.25 * abs(VERTEX.y), 0.0, 1.0);   // önce orta kabarır
	VERTEX.z = mix(-0.02, VERTEX.z, k) + 0.02 * sin(TIME * 5.0 + VERTEX.y * 6.0) * k;
	VERTEX.y -= agz * 0.10 * smoothstep(-0.40, -0.60, VERTEX.y);
	VERTEX.z -= agz * 0.10 * vc.g;
	NORMAL = normalize(mix(vec3(0.0, 0.0, 1.0), NORMAL, k));
	wn = (MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz;
}
void fragment() {
	float n = ivn(lp * 6.0) * 0.6 + ivn(lp * 15.0) * 0.4;
	float k = clamp(cik * 1.7 - (1.0 - vc.b) * 0.5, 0.0, 1.0);
	if (vc.b * 0.9 + (n - 0.5) * 0.55 < 0.22 + (1.0 - k) * 0.75 || n < dol) { discard; }
	float is = clamp(dot(normalize(wn), normalize(vec3(0.5, 0.75, 0.45))) * 0.5 + 0.5, 0.0, 1.0);
	float t = vc.r * 0.75 + is * 0.45;
	vec3 c = mix(deri * vec3(0.46, 0.34, 0.36), deri * vec3(0.80, 0.70, 0.70), smoothstep(0.18, 0.46, t));
	c = mix(c, deri, smoothstep(0.50, 0.72, t));
	c = mix(c, min(deri * 1.12, vec3(1.0)), smoothstep(0.92, 1.05, t));
	c = mix(c, c0 * 0.45, smoothstep(0.35, 0.8, vc.g) * (0.55 + 0.45 * agz));
	c = mix(c, deri * vec3(0.62, 0.48, 0.50), (1.0 - smoothstep(0.0, 0.5, vc.b)) * 0.7);   // çevre deriye gölgeyle bağlanır
	ALBEDO = c;
}
"""


static func kisei_kikai_no_jutsu(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 6.0)
	pj.busy(c, 0.6)
	if tt == null:
		if c is Player:
			Hud.msg("Bitişikteki hedef yok (dokunarak girer).", Color(0.8, 0.8, 0.8))
		return
	pj._face(c, tt)
	var kt := [tt]
	var kc := [c]
	var bs: float = pj.body_scale(tt)
	var om: Callable = J.kon(pj, tt, "LeftUpperArm", 6.2)
	var omuz := func() -> Vector3: return (om.call() as Transform3D).origin + UP * 0.05
	# beden erir: kendi kopyası omza doğru çekilip incelir, et kolları köprü olur
	var a0: Vector3 = c.global_position
	var orta := func(el: float) -> float: return smoothstep(0.02, 0.36, el)
	IK.ikiz(pj, c, 0.42, func(el: float) -> Dictionary:
		var u: float = orta.call(el)
		var h: Vector3 = omuz.call()
		var B := Basis.from_scale(Vector3(1.0 - 0.93 * u, 1.0 - 0.80 * u, 1.0 - 0.93 * u))
		var M := a0 + UP * 1.1
		return {"ofs": Transform3D(B, M.lerp(h, u * u) - B * M), "yon": {"RightUpperArm": [Vector3(-0.1, 0.1, 1.0), 1.0], "RightLowerArm": [Vector3(0.0, 0.1, 1.0), 1.0], "LeftUpperArm": [Vector3(0.1, 0.1, 1.0), 1.0], "LeftLowerArm": [Vector3(0.0, 0.1, 1.0), 1.0]}, "olc": {"Head": 1.0 - 0.6 * u}})
	var der := Color(0.9, 0.72, 0.6)
	var mt = tt.get("model")
	if mt != null and mt.get("look") is Dictionary and mt.look.get("skin") is Color:
		der = mt.look["skin"]
	var ET := [PAL[0], PAL[1], der]
	var kollar := func(ters: bool):
		for k in 6:
			var ya := UP * randf_range(-0.6, 0.6) + Vector3(randf_range(-0.2, 0.2), 0, randf_range(-0.2, 0.2))
			var sv := Vector3(randf_range(-0.5, 0.5), randf_range(0.2, 0.9), randf_range(-0.5, 0.5))
			var bas0 := [a0 + UP * 1.0 + ya]
			J3.hortum(pj, 0.55, func(el: float) -> Array:
				var x = VFX.canli(kc)
				if ters and x != null:
					bas0[0] = x.global_position + UP * 1.0 + ya
				var A: Vector3 = bas0[0]
				var Bb: Vector3 = omuz.call()
				if ters:
					var z := A
					A = Bb
					Bb = z
				var u0 := smoothstep(0.02 * k + 0.12, 0.02 * k + 0.42, el)
				var u1 := smoothstep(0.02 * k, 0.02 * k + 0.24, el)
				if u1 - u0 < 0.03:
					return []
				var o := []
				for i in 12:
					var s := lerpf(u0, u1, i / 11.0)
					o.append(A.lerp(Bb, s) + sv * sin(s * PI) * 0.7)
				return o, func(s: float): return 0.075 * pow(sin(clampf(0.08 + s * 0.88, 0.0, 1.0) * PI), 0.6), func(el: float, s: float): return 0.5 * pow(maxf(0.0, sin(s * 9.0 - el * 24.0)), 2.0), func(_e: float): return 1.0, ET)
	kollar.call(false)
	Sfx.play("th_flesh", tt.global_position, 0.8)
	_ses(c.global_position, 0.8, 0.8)
	if c.get("model"):
		c.model.visible = false
		pj.after(4.86, func():
			if pj.live(c):
				kollar.call(true)
				_ses(c.global_position, 0.9, 0.9))
		pj.after(5.2, func():
			if pj.live(c) and c.get("model"):
				c.model.visible = true)
	if c is Player and c.get("combat"):
		c.combat.invuln = 5.0
	# hedefin omuz çizgisinde beliren kabartma yüz
	var ms := ShaderMaterial.new()
	ms.shader = I.cached("soma_yuz_sh", func():
		var s := Shader.new()
		s.code = Game.sh(YUZ_SH)
		return s)
	for i in 3:
		ms.set_shader_parameter("c%d" % i, PAL[i])
	ms.set_shader_parameter("deri", der)
	var y_ := I.mi(I.cached("soma_yuz", func():
		var n: Node = (load("res://assets/fx_bl/hiden/parca.glb") as PackedScene).instantiate()
		var g: MeshInstance3D = n.find_child("yuz", true, false)
		var q: Mesh = g.mesh
		n.free()
		return q), ms)
	var ky := [y_]
	J.bagla(pj, tt, "UpperChest", y_, 5.5, func(b: Transform3D, el: float) -> Transform3D:
		var x = VFX.canli(kt)
		var f: Vector3 = x.face_dir() if x != null else Vector3.FORWARD
		var l := UP.cross(f)
		var dis := (f * 0.80 + l * 0.42 + UP * 0.42).normalized()
		var s := 0.125 * bs
		var P: Vector3 = b.origin.lerp(omuz.call(), 0.80) + f * 0.055 * bs + UP * 0.050 * bs
		return Transform3D(Basis(UP.cross(dis).normalized(), dis.cross(UP.cross(dis)).normalized(), dis) * Basis(Vector3.BACK, -0.22 + 0.05 * sin(el * 2.3)) * Basis.from_scale(Vector3(s, s, s * 1.15)), P))
	I.git(y_, "cik", 0.0, 1.0, 0.9, 0.30).set_trans(Tween.TRANS_SINE)
	I.git(y_, "cik", 1.0, 0.0, 0.35, 5.0)
	pj.st(tt, "slow", 5.0)
	pj.every(5.0, 0.5, func(_i, _k):
		var x = VFX.canli(kt)
		if pj.live(x):
			var y = VFX.canli(ky)
			if y != null:   # ağız gerilir, omuz çevresinde deri yarılır
				var tw = y.create_tween()
				tw.tween_method(func(v: float): y.set_instance_shader_parameter("agz", v), 0.0, 1.0, 0.09)
				tw.tween_method(func(v: float): y.set_instance_shader_parameter("agz", v), 1.0, 0.0, 0.22)
				I.sac(pj, I.kiymik_mesh(), [Color("4A1420"), Color("A83A3A"), Color("E08A6A")], y.global_position, 5, 2.6, 0.40, 0.10, {"dus": 8.0, "yon": UP * 0.4})
			x.take_hit(pj.inf(c, "kisei_kikai_no_jutsu", 0.16, {"knock": 0.0, "kind": "light", "pierce_guard": true}))
			if randf() < 0.4:
				Combat.popup_text(x.global_position + UP * 2.3, "Hücreler yıkılıyor!", Color(0.85, 0.35, 0.35)), Callable())
