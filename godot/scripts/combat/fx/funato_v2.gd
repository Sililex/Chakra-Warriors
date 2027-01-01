class_name FunatoV2
## Funato (klan 043-046). Oynanış sayıları eskisiyle aynı. Kıskaç: iki farklı kalınlıkta çene, geride koyu menteşe pimi.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const K = preload("res://scripts/combat/fx/lib/kum_lib.gd")
const Y = preload("res://scripts/combat/fx/yang_v2.gd")
const UP := Vector3.UP
const FUN := [Color("283E54"), Color("508C9E"), Color("E58E64")]
const KABUK := [Color("1C2B3C"), Color("3C6C80"), Color("9CCBD0")]
const PIM := [Color("0C1219"), Color("1A2836"), Color("3C5468")]
const DIS := [Color("8A4630"), Color("E58E64"), Color("FFE0C4")]
const SISP := [Color("06080C"), Color("131A24"), Color("33485A")]
const SUP := [Color("283E54"), Color("7FC0CC"), Color("F2FFFF")]
const KAGIT := [Color("A58B60"), Color("E6D6AC"), Color("FFF8E2")]

const YANKI_SH := """
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_never, shadows_disabled;
""" + I.RENK + """
uniform float guc = 1.0;
varying float yy;
void vertex() { yy = VERTEX.y; VERTEX += NORMAL * 0.006; }
void fragment() {
	float k = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.4);
	float b = fract(yy * 1.6 - TIME * 0.7);
	float dalga = smoothstep(0.80, 0.94, b) * (1.0 - smoothstep(0.94, 1.0, b));
	ALBEDO = mix(c1, c2, clamp(k + dalga, 0.0, 1.0));
	ALPHA = clamp(k * 0.9 + dalga * 0.35, 0.0, 1.0) * guc;
}
"""


static func _duz(d: Vector3) -> Vector3:
	var q = Vector3(d.x, 0, d.z)
	return q.normalized() if q.length() > 0.01 else Vector3.FORWARD


## Kıskaç +Z'ye uzanır. jaw = kalın kısa alt çene, ust = ince uzun orak çene; ikisi de gerideki pimden döner
static func kiskac(pal := KABUK) -> Dictionary:
	var root = Node3D.new()
	var kb = I.mat("govde", pal)
	var pm = I.mat("govde", PIM)
	var ds = I.mat("govde", DIS)
	root.add_child(I.mi(I.cached("fun_avuc", func(): return I.boru([Vector3(0, 0, -0.24), Vector3(0, 0.01, -0.12), Vector3(0, 0.03, 0.06), Vector3(0, 0.03, 0.22), Vector3(0, 0.01, 0.33)], [0.085, 0.13, 0.20, 0.19, 0.09], 11, 1.12, true)), kb))
	root.add_child(I.mi(I.cached("fun_pim", func(): return I.boru([Vector3(-0.215, 0, 0.16), Vector3(-0.20, 0, 0.16), Vector3(0.20, 0, 0.16), Vector3(0.215, 0, 0.16)], [0.050, 0.075, 0.075, 0.050], 8, 1.0, true)), pm))
	for q in [[Vector3(0, 0.18, 0.02), Vector3(0, 0.34, -0.07)], [Vector3(0.10, 0.16, 0.14), Vector3(0.17, 0.28, 0.08)], [Vector3(-0.11, 0.15, 0.10), Vector3(-0.19, 0.25, 0.02)]]:
		root.add_child(I.mi(I.boru([q[0], q[0].lerp(q[1], 0.5), q[1]], [0.045, 0.028, 0.003], 6, 1.0, true), kb))
	var ust = Node3D.new()
	ust.position = Vector3(0, 0.03, 0.16)
	root.add_child(ust)
	ust.add_child(I.mi(I.cached("fun_ust", func(): return I.boru([Vector3(0, 0.0, 0.0), Vector3(0, 0.15, 0.22), Vector3(0, 0.21, 0.50), Vector3(0, 0.15, 0.80), Vector3(0, -0.03, 1.08)], [0.10, 0.095, 0.078, 0.050, 0.004], 9, 1.3, true)), kb))
	var jaw = Node3D.new()
	jaw.position = Vector3(0, -0.02, 0.16)
	root.add_child(jaw)
	jaw.add_child(I.mi(I.cached("fun_alt", func(): return I.boru([Vector3(0, 0.0, 0.0), Vector3(0, -0.13, 0.16), Vector3(0, -0.17, 0.38), Vector3(0, -0.10, 0.60), Vector3(0, 0.03, 0.75)], [0.12, 0.155, 0.150, 0.095, 0.006], 10, 1.1, true)), kb))
	for i in 5:   # iç ağızdaki sıcak renkli kesici dişler
		var z = 0.30 + i * 0.15
		var y = [0.10, 0.12, 0.115, 0.08, 0.02][i]
		ust.add_child(I.mi(I.boru([Vector3(0, y, z), Vector3(0, y - 0.05, z + 0.012), Vector3(0, y - 0.10 + i * 0.008, z + 0.035)], [0.036 - i * 0.003, 0.022, 0.002], 5, 1.0, true), ds))
	for i in 3:
		var z = 0.26 + i * 0.15
		jaw.add_child(I.mi(I.boru([Vector3(0, [-0.03, -0.03, 0.0][i], z), Vector3(0, [0.03, 0.03, 0.05][i], z + 0.02), Vector3(0, [0.08, 0.075, 0.09][i], z + 0.05)], [0.048, 0.030, 0.003], 5, 1.0, true), ds))
	return {"root": root, "jaw": jaw, "ust": ust}


static func _cene(k: Dictionary, alt: float, ust: float) -> void:   # derece, + açar
	if is_instance_valid(k.get("jaw")):
		k["jaw"].rotation.x = deg_to_rad(alt)
	if is_instance_valid(k.get("ust")):
		k["ust"].rotation.x = -deg_to_rad(ust)


static func _damla(pj, p: Vector3, n: int, hiz: float, s := 0.10, yon := Vector3.ZERO) -> void:
	I.sac(pj, I.cached("fun_damla", func(): return I.boru([Vector3(0, -0.5, 0), Vector3(0, -0.2, 0), Vector3(0, 0.1, 0), Vector3(0, 0.5, 0)], [0.10, 0.22, 0.16, 0.01], 7)), SUP, p, n, hiz, 0.55, s, {"dus": 15.0, "yon": yon})


# ================================================================== 043 Kokumu Gakure
static func kokumu_gakure_no_jutsu(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 0.5)
	var id = "kokumu_gakure_no_jutsu"
	pj.anim(c, "seal", 1.4)
	var cw = weakref(c)
	Sfx.play("wind", c.global_position, 0.6, 0.6)
	var DUR = 6.0
	var mods = {"speed": 1.2, "_name": "Kokumu Gakure", "_desc": "kara siste gizlisin: rakipler seni kaybeder"}
	if c is Player:
		Buffs.add(id, DUR, mods)
	elif c.has_method("add_buff"):
		c.add_buff(id, DUR, mods)
	# omuzlardan sızan iki akıntı + sırttan başlayıp yere sarkan, gövdeyi gecikmeli izleyen lob zinciri
	var N = 9
	var P = []
	var L = []
	var bas0: Vector3 = I.kemik(c, "UpperChest", 0.75)
	for i in N:
		P.append(bas0)
		for y in 2:
			var r = 0.42 + i * 0.105
			var n = I.nokta(pj, bas0, r, SISP, 0.25 + i * 0.07, DUR - 1.0 + (N - i) * 0.04, 0.8, {"sis": 1.0, "a": 1.25 - i * 0.06})
			n.scale = Vector3(r, r * 0.86, r)
			L.append([n, i, -1.0 if y == 0 else 1.0, randf() * TAU])
	var on = []
	for q in 3:   # yüzü ve göğsü örten ince önü kesik tutam
		on.append([I.nokta(pj, bas0, 0.42, SISP, 0.5, DUR - 1.3, 0.7, {"sis": 1.0, "a": 0.85}), q * 2.1])
	pj.every(DUR + 0.6, 1.0 / 60.0, func(i: int, _k):
		var cc = cw.get_ref()
		if cc == null or not is_instance_valid(cc):
			return
		var f = _duz(cc.face_dir())
		var sg = f.cross(UP)
		var t = i / 60.0
		P[0] = P[0].lerp(I.kemik(cc, "UpperChest", 0.75) - f * 0.26, 0.55)
		for q in range(1, N):
			var hd = P[q - 1] - f * 0.17 + Vector3.DOWN * (0.10 if q < 6 else 0.02)
			hd.y = maxf(hd.y, cc.global_position.y + 0.35)
			P[q] = P[q].lerp(hd, 0.26 - q * 0.013)   # geride kalan parça dönüşte yeni yöne sürüklenir
		for w in L:
			if is_instance_valid(w[0]):
				var q: int = w[1]
				w[0].global_position = P[q] + sg * w[2] * (0.10 + q * 0.055) + UP * sin(t * 1.7 + w[3]) * 0.07 + sg * sin(t * 1.2 + w[3]) * 0.05
		for w in on:
			if is_instance_valid(w[0]):
				var a = t * 0.9 + w[1]
				w[0].global_position = I.kemik(cc, "UpperChest", 0.75) + (f * cos(a) + sg * sin(a)) * 0.42 + UP * (0.05 + 0.22 * sin(a * 1.3)))
	for q in 6:   # salımda ayak dibinden yayılan alçak dil
		var a = TAU * q / 6.0 + 0.3
		Y._toz(pj, c.global_position + UP * 0.25, 1.3 + 0.3 * (q % 2), 1.6, Vector3(cos(a), 0.05, sin(a)) * (1.8 + 0.6 * (q % 3)), SISP, 1.0)
	pj.every(DUR, 0.1, func(_i, _k):
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		for e in pj.enemies_near(cc, cc.global_position, 9.0):
			if e.has_method("lose_target") and e.get("target") == cc:
				e.lose_target(0.6))


# ================================================================== 044 Hankyōtei
static func hankyotei_no_jutsu(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 0.6)
	pj.anim(c, "throw", 1.2)
	var cw = weakref(c)
	var f = _duz(c.face_dir())
	var sg = f.cross(UP)
	Sfx.play("clink", c.global_position, 0.6)
	# yay: koyu gövde, sıcak renkli uçlar; tel çekilir, bırakılınca titreşir
	var m: Vector3 = c.global_position + UP * I.boy(c) * 0.70 + f * 0.72
	var y = Node3D.new()
	I.koy(pj, y, m)
	y.global_basis = Basis(sg, UP, sg.cross(UP))
	y.add_child(I.mi(I.cached("fun_yay", func(): return I.boru([Vector3(0, -0.80, 0.30), Vector3(0, -0.66, 0.08), Vector3(0, -0.36, -0.06), Vector3(0, 0, 0.0), Vector3(0, 0.36, -0.06), Vector3(0, 0.66, 0.08), Vector3(0, 0.80, 0.30)], [0.012, 0.022, 0.032, 0.026, 0.032, 0.022, 0.012], 8, 1.4)), I.mat("govde", [Color("1A2836"), Color("3A6476"), Color("8FC2CB")])))
	for s in [-1.0, 1.0]:
		y.add_child(I.mi(I.boru([Vector3(0, 0.70 * s, 0.14), Vector3(0, 0.80 * s, 0.30), Vector3(0, 0.88 * s, 0.33)], [0.024, 0.022, 0.004], 6), I.mat("govde", DIS)))
	y.scale = Vector3(1, 0.05, 1)
	y.create_tween().tween_property(y, "scale:y", 1.0, 0.09).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	I.son(y, 0.75, 0.25)
	var ar = y.global_basis.z * (1.0 if y.global_basis.z.dot(f) < 0.0 else -1.0)
	var uca = y.global_basis.z * 0.30
	I.serit(pj, 0.95, 0.028, SUP, func(u: float) -> Array:
		var t = u * 0.95
		var o = []
		for i in 21:
			var s = i / 20.0
			var g = sin(s * PI)
			var ot = Vector3.ZERO
			if t < 0.14:
				ot = ar * 0.34 * (1.0 - absf(s - 0.5) * 2.0) * smoothstep(0.0, 0.12, t)
			else:
				ot = sg * (g * 0.13 * sin(t * 95.0) + sin(s * TAU) * 0.05 * sin(t * 140.0)) * exp(-(t - 0.14) * 4.5)
			o.append(m + uca + UP * lerpf(-0.80, 0.80, s) + ot)
		return o, {"incel": 0.0})
	var V = LazyFx.g("IntonV2")
	var yagis = CanonRules.rainy()
	var R = 10.0 if yagis else 40.0
	var o0: Vector3 = c.global_position + UP * 1.2
	for w in 3:   # telin önünde boyuna titreşim yayları: kapalı halka değil, eşitsiz parçalar
		pj.after(0.14 + w * 0.07, func():
			for q in 2:
				var a0 = 0.4 + w * 1.1 + q * PI
				V.yay(pj, 0.34, 0.05 - w * 0.01, SUP, func(): return m + f * 0.15, sg, UP, func(t: float): return [lerpf(0.15, 1.35 + w * 0.2, 1.0 - pow(1.0 - t, 2.0)), a0, a0 + 1.5 + 0.5 * q, 1.0 - t]))
	for w in 3:
		pj.after(0.18 + w * 0.13, func():
			for q in 3:
				var a0 = TAU * q / 3.0 + w * 0.7
				var gn = [1.5, 0.8, 1.15][q]
				V.yay(pj, 0.62, [0.30, 0.20, 0.13][w], [FUN[0], FUN[1], Color("DDF4F4")], func(): return o0, f, sg, func(t: float): return [lerpf(0.8, R, t), a0, a0 + gn * (1.0 if not yagis else 0.45), (1.0 - smoothstep(0.55, 1.0, t)) * 0.9]))
	if yagis:   # gök gürültüsü yankıyı bozar
		if c == Game.player:
			Hud.msg("Gök gürültüsü yankıları bozuyor: algı tutmadı.", Color(0.7, 0.8, 0.9))
		return
	pj.after(0.45, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var n = 0
		for e in pj.enemies_near(cc, cc.global_position, 40.0):
			n += 1
			pj.st(e, "marked", 10.0)
			_yanki(pj, V, e, cc)
			Combat.popup_text(e.global_position + UP * 2.6, "Yankı!", Color(0.6, 0.9, 1.0))
		if cc == Game.player:
			Hud.msg("Yankı: %d hedefin yeri belli." % n, Color(0.6, 0.9, 1.0)))


static func _yanki(pj, V, e: Node3D, cc: Node3D) -> void:
	var p: Vector3 = e.global_position + UP * I.boy(e) * 0.6
	var b: Vector3 = cc.global_position + UP * 1.2
	var g = b - p
	var L = g.length()
	var d = _duz(g)
	var sg = d.cross(UP)
	for s in [-1.0, 1.0]:   # gelen yay engelde ikiye kırılır
		V.ciz(pj, p + d * 0.55, p + d * 0.05 + sg * s * 1.25, 0.24, 0.12, SUP)
	for w in 2:   # kırılan yay kaynağa geri döner
		pj.after(0.05 + w * 0.10, func():
			V.yay(pj, 0.45, 0.16 - w * 0.06, [FUN[1], FUN[2], Color("FFF1E2")], func(): return b, -d, sg, func(t: float):
				var r = maxf(0.5, L * (1.0 - t * t))
				var gn = minf(0.9 / r, 0.9)
				return [r, -gn, gn, 1.0 - smoothstep(0.8, 1.0, t)]))
	var m = Y._mal(YANKI_SH, "yanki", [FUN[0], FUN[1], Color("E8FCFF")])
	var geri = Y._kat(e, m)
	var tw = pj.create_tween()
	tw.tween_method(func(v: float): m.set_shader_parameter("guc", v), 1.6, 0.55, 1.2)
	tw.tween_interval(8.3)
	tw.tween_method(func(v: float): m.set_shader_parameter("guc", v), 0.55, 0.0, 0.5)
	tw.tween_callback(geri)


# ================================================================== 045 Shiomaneki
static func funato_shiomaneki(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 0.6)
	var old = pj._crab_of(c)
	if not old.is_empty():
		old["ba"].queue_free()
	var g: Vector3 = pj.gp(c.global_position)
	LazyFx.g("KuchiFX").muhur(pj, g, c.facing, 1.8)        # bütün çağrılar oyunun eski mührü
	Sfx.play("poof", g, 0.8)
	var ba = pj.bone_attach(c, "RightHand")
	if ba == null:
		return
	var st = kiskac()
	st["ba"] = ba
	ba.add_child(st["root"])
	st["root"].scale = Vector3.ONE * 0.95
	st["root"].visible = false
	c.set_meta("shiomaneki", st)
	var f = _duz(c.face_dir())
	var sg = f.cross(UP)
	_parsomen(pj, st, g + f * 1.35 + sg * 0.25, f)
	if c is Player:
		Buffs.add("shiomaneki", 25.0, {"melee": 1.25, "_name": "Shiomaneki", "_desc": "Kemancı yengeç kıskacı: yakın dövüş +%25"})
	elif c.has_method("add_buff"):
		c.add_buff("shiomaneki", 25.0, {"melee": 1.25})
	var cw = weakref(c)
	pj.after(25.0, func():
		if is_instance_valid(st.get("ba")):
			_coz(pj, st)
		var cc = cw.get_ref()
		if cc != null and cc.has_meta("shiomaneki") and cc.get_meta("shiomaneki") == st:
			cc.remove_meta("shiomaneki"))
	Sfx.play("summon", c.global_position, 1.2)


static func _parsomen(pj, st: Dictionary, p: Vector3, f: Vector3) -> void:
	var sg = f.cross(UP)
	var r = Node3D.new()
	I.koy(pj, r, pj.gp(p) + UP * 0.10)
	r.global_basis = Basis(UP.cross(f), UP, f)
	var kg = I.mi(I.cached("fun_kagit", func(): return K.izgara(4, 24, func(u, v): return Vector3((u - 0.5) * 1.0, 0.02 + 0.03 * sin(v * 9.0) * (1.0 - v), (v - 0.5) * 2.1))), I.mat("duz", KAGIT))
	kg.material_override = K.mat("tane", {}, KAGIT)
	r.add_child(kg)
	var ru = []
	for s in [-1.0, 1.0]:
		var n = I.mi(I.cached("fun_rulo", func(): return I.boru([Vector3(-0.62, 0, 0), Vector3(-0.60, 0, 0), Vector3(-0.51, 0, 0), Vector3(0.51, 0, 0), Vector3(0.60, 0, 0), Vector3(0.62, 0, 0)], [0.03, 0.045, 0.075, 0.075, 0.045, 0.03], 10)), I.mat("govde", [Color("6B5434"), Color("C9B384"), Color("F4E7C4")]))
		n.position = Vector3(0, 0.05, 1.05 * s)
		r.add_child(n)
		ru.append(n)
	r.scale = Vector3(1, 1, 0.05)
	r.create_tween().tween_property(r, "scale:z", 1.0, 0.12).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	# kâğıttaki yassı mürekkep çizimi: kıskacın kendisi, yan yatmış ve ezilmiş
	var mk = kiskac([Color("0E1218"), Color("1B2430"), Color("2E3C4C")])
	r.add_child(mk["root"])
	mk["root"].transform = Transform3D(Basis(Vector3(0, 0, 1), PI * 0.5) * Basis.from_scale(Vector3(0.03, 1, 1)), Vector3(0, 0.07, -0.42))
	_cene(mk, 24.0, 20.0)
	# çizimden kalkan kütle: önce yassı, kalktıkça hacim alır, sonra kola uçup kilitlenir
	var kk = kiskac()
	var w: Node3D = kk["root"]
	I.koy(pj, w, r.global_position)
	w.visible = false
	var b0: Basis = r.global_basis * Basis(Vector3(0, 0, 1), PI * 0.5)
	var p0: Vector3 = r.global_position + f * -0.42 + UP * 0.08
	pj.after(0.12, func():
		if is_instance_valid(w):
			w.visible = true
		for q in 4:
			_damla(pj, r.global_position + f * randf_range(-0.6, 0.6), 4, 3.0, 0.08, UP * 1.5) if is_instance_valid(r) else null)
	pj.every(0.50, 1.0 / 60.0, func(_i, k):
		var t = k * 0.50
		if t < 0.12 or not is_instance_valid(w):
			return
		var root = st.get("root")
		if t < 0.34:
			var u = (t - 0.12) / 0.22
			var e = 1.0 - pow(1.0 - u, 3.0)
			w.global_transform = Transform3D(b0.rotated(sg, -e * 0.5) * Basis.from_scale(Vector3(lerpf(0.03, 1.15, e), 1.15, 1.15)), p0 + UP * 1.15 * e)
			_cene(kk, 24.0 + 26.0 * e, 20.0 + 14.0 * e)
			return
		if not is_instance_valid(root):
			return
		var u = clampf((t - 0.34) / 0.15, 0.0, 1.0)
		var hd: Transform3D = root.global_transform
		w.global_position = (p0 + UP * 1.15).lerp(hd.origin, u * u)
		w.global_basis = Basis(b0.rotated(sg, -0.5).get_rotation_quaternion().slerp(hd.basis.get_rotation_quaternion(), u)).scaled(Vector3.ONE * lerpf(1.15, 0.95, u))
		_cene(kk, 50.0 * (1.0 - u * 0.4), 34.0 * (1.0 - u * 0.4)), func():
		if is_instance_valid(w):
			w.queue_free()
		var root = st.get("root")
		if not is_instance_valid(root):
			return
		root.visible = true
		_cene(st, 30.0, 20.0)
		var tw = root.create_tween().set_parallel()   # menteşe geride kilitlenir: ince çene önce, kalın çene ağır kapanır
		tw.tween_property(st["ust"], "rotation:x", 0.0, 0.07).set_ease(Tween.EASE_IN)
		tw.tween_property(st["jaw"], "rotation:x", 0.0, 0.16).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
		tw.tween_property(root, "scale", Vector3.ONE * 0.95, 0.18).from(Vector3.ONE * 1.12)
		_damla(pj, root.global_position, 10, 3.5, 0.09)
		I.nokta(pj, root.global_position, 0.6, DIS, 0.02, 0.03, 0.14, {"yildiz": 0.6})
		Sfx.play("clink", root.global_position, 0.6))
	pj.after(0.62, func():   # kâğıt kendi üstüne sarılıp söner
		if is_instance_valid(r):
			var tw = r.create_tween()
			tw.tween_property(r, "scale", Vector3(1, 1, 0.05), 0.28).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
			tw.tween_property(r, "scale", Vector3(0.02, 0.02, 0.02), 0.12)
			tw.tween_callback(r.queue_free))


static func _coz(pj, st: Dictionary) -> void:   # süre bitti: çeneler gevşer, kıskaç aşağı damlar
	var root = st.get("root")
	var ba = st["ba"]
	if is_instance_valid(root):
		var tw = root.create_tween().set_parallel()
		tw.tween_property(st["jaw"], "rotation:x", deg_to_rad(38.0), 0.25)
		tw.tween_property(root, "scale", Vector3(0.05, 0.05, 1.0), 0.42).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
		for q in 3:
			_damla(pj, root.global_position + root.global_basis.z.normalized() * q * 0.35, 6, 0.9, 0.12)
	pj.free_after(0.45, ba)


# ================================================================== 046 Isō Ryōdan
static func funato_iso_ryodan(pj, c: Node3D, t: Node3D) -> void:
	const ID := "funato_iso_ryodan"
	var st = pj._crab_of(c)
	if st.is_empty():
		if c is Player:
			Hud.msg("Önce Kuchiyose: Shiomaneki ile kıskacı çağır.", Color(1, 0.75, 0.45))
		return
	var tt = pj.tg(c, t, 12.0)
	pj.busy(c, 0.7)
	var d: Vector3 = pj.fwd(c, t)
	var start: Vector3 = c.global_position
	var end: Vector3 = pj.gp((tt.global_position - d * 1.2) if tt else start + d * 7.0)
	pj.anim(c, "cross", 1.4)
	var kc := [c]
	var kt := [tt]
	# kol kıskacı bir anlığına büyüyüp baş hizasına uzanır: aynı kıskaç, dünya uzayında sürülür
	var bk = kiskac()
	var w: Node3D = bk["root"]
	var kol: Node3D = st["root"]
	I.koy(pj, w, kol.global_position)
	w.global_transform = kol.global_transform
	kol.visible = false
	var b1 = Basis(UP.cross(d), UP, d)
	var bas_y = I.boy(tt) * 0.86 if tt else 1.5
	pj.every(0.2, 1.0 / 60.0, func(_i, k):
		var cc = VFX.canli(kc)
		if pj.live(cc):
			cc.global_position = pj.gp(start.lerp(end, k))
			if is_instance_valid(w):
				var u = smoothstep(0.0, 0.75, k)
				var hd: Vector3 = cc.global_position + UP * bas_y - d * 0.12
				w.global_position = pj.hand_pos(cc, true).lerp(hd, u)
				w.global_basis = Basis(w.global_basis.get_rotation_quaternion().slerp(b1.get_rotation_quaternion(), 0.35)).scaled(Vector3.ONE * lerpf(0.95, 1.45, u))
				_cene(bk, 46.0 * u, 40.0 * u), func():
		var cc = VFX.canli(kc)
		var x = VFX.canli(kt)
		if not pj.live(cc):
			if is_instance_valid(w):
				w.queue_free()
			if is_instance_valid(kol):
				kol.visible = true
			return
		var at: Vector3 = (x.global_position + UP * x.height * 0.85) if x and pj.live(x) else end + UP * 1.5
		if is_instance_valid(w):
			w.look_at(at + d * 0.8, UP, true)
			w.scale = Vector3.ONE * 1.45
			var tw = w.create_tween().set_parallel()   # ince üst ağız şimşek gibi, kalın alt ağız ağır
			tw.tween_property(bk["ust"], "rotation:x", deg_to_rad(6.0), 0.045)
			tw.tween_property(bk["jaw"], "rotation:x", deg_to_rad(-8.0), 0.13).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
		_makas(pj, at, d, pj.body_scale(x) if x and pj.live(x) else 1.0)
		pj.hit(cc, at, 1.6, pj.inf(cc, ID, 2.4, {"knock": 8.0, "kind": "heavy", "bleed": 4.0, "hitstop": 0.12}))
		Sfx.play("clink", at, 0.7)
		pj.after(0.34, func():
			var c2 = VFX.canli(kc)
			if not is_instance_valid(w):
				return
			if c2 == null or not is_instance_valid(kol):
				w.queue_free()
				return
			var p1: Vector3 = w.global_position
			pj.every(0.14, 1.0 / 60.0, func(_i, k):
				if is_instance_valid(w) and is_instance_valid(kol):
					w.global_position = p1.lerp(kol.global_position, k)
					w.global_basis = Basis(w.global_basis.get_rotation_quaternion().slerp(kol.global_basis.get_rotation_quaternion(), k)).scaled(Vector3.ONE * lerpf(1.45, 0.95, k)), func():
				if is_instance_valid(w):
					w.queue_free()
				if is_instance_valid(kol):
					kol.visible = true)))


static func _makas(pj, at: Vector3, d: Vector3, s: float) -> void:
	var V = LazyFx.g("IntonV2")
	var sg = d.cross(UP)
	# üst ağzın ince uzun, alt ağzın kalın kısa izi; aralarından incelerek sızan su
	V.yay(pj, 0.22, 0.10 * s, SUP, func(): return at - d * 0.55 * s, UP, d, func(t: float): return [1.05 * s, -0.4, lerpf(-0.4, 1.45, minf(1.0, t * 4.0)), 1.0 - smoothstep(0.4, 1.0, t)])
	V.yay(pj, 0.30, 0.22 * s, FUN, func(): return at - d * 0.45 * s, -UP, d, func(t: float): return [0.85 * s, -0.3, lerpf(-0.3, 1.45, minf(1.0, t * 2.2)), 1.0 - smoothstep(0.5, 1.0, t)])
	pj.after(0.10, func():
		for q in [-1.0, 1.0]:
			V.ciz(pj, at, at + sg * q * 1.5 * s + UP * 0.12 * q, 0.22, 0.10 * s, SUP, 0.10)
		_damla(pj, at, 12, 5.5, 0.11 * s, d * 0.4)
		I.nokta(pj, at, 0.8 * s, DIS, 0.02, 0.03, 0.12, {"yildiz": 0.7}))
