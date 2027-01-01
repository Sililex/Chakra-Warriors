class_name YilanYoluV2
## Efsane Yolu: Yılan (001-004, 006, 008, 010, 015, 017, 018, 026, 028). Bütün gövdeler yilan_suru ağında; hasar, süre, menzil eskisiyle aynı.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const HV = preload("res://scripts/combat/fx/hiden_v2.gd")
const Y = preload("res://scripts/combat/fx/yang_v2.gd")
const J = preload("res://scripts/combat/fx/jugo_v2.gd")
const KD = preload("res://scripts/combat/fx/kidomaru_v2.gd")
const YS = preload("res://scripts/combat/fx/lib/yilan_suru.gd")
const LG = preload("res://scripts/combat/style_legs.gd")
const UP := Vector3.UP
const TOPRAK := [Color("33231A"), Color("5A412C"), Color("7D5E40")]


## Baş cinsi karışık demet: L[k] = baş cinsi; fn(k, el)
static func _demet(pj, L: Array, sure: float, pal: Array, fn: Callable, kw := {}) -> Array:
	var o := []
	for b in 3:
		var ix := []
		for k in L.size():
			if int(L[k]) == b:
				ix.append(k)
		if ix.is_empty():
			continue
		var kk := kw.duplicate()
		kk["bas"] = b
		o.append(YS.suru(pj, ix.size(), sure, pal, func(i: int, el: float) -> Array: return fn.call(ix[i], el), kk))
	return o


static func _isir(pj, p: Vector3, d: Vector3, s := 1.0) -> void:   # iki diş izi: kısa çentik, sızan iki damla
	var yn := d.cross(UP).normalized()
	for q in [-1.0, 1.0]:
		I.sac(pj, I.kiymik_mesh(), YS.MOR, p + yn * q * 0.05 * s, 3, 2.4 * s, 0.32, 0.085 * s, {"yon": -d * 1.4 + yn * q * 0.6, "uzun": 2.6, "dus": 5.0, "r": 0.02})
	Sfx.play("bite", p, 1.1, 0.7)


static func _zehir(pj, c: Node3D, e: Node3D, id: String, mul: float, dur: float) -> void:
	pj.hit(c, e.global_position + UP * e.height * 0.6, e.radius + 0.6, pj.inf(c, id, mul, {"knock": 1.0, "kind": "light", "burn": dur, "hitstop": 0.03}))


static func _suruk(pj, a: Vector3, b: Vector3, r: float, ac: float, dur: float) -> void:   # sürüklenme oluğu
	var v := (b - a) * Vector3(1, 0, 1)
	if v.length() > 0.6:
		I.leke(pj, pj.gp((a + b) * 0.5), r, TOPRAK, ac, dur, 0.6, v.normalized() * maxf(0.05, v.length() * 0.5 / r - 1.0))


static func _fiskir(pj, g: Vector3, s: float, d := Vector3.ZERO) -> void:   # yerden çıkış: yarık, taş, alçak toz
	Y._ezik(pj, g, 0.75 * s, 1.5)
	Y._tas(pj, g + UP * 0.1, 4, 4.2 * sqrt(s), 0.10 * s, UP + d * 0.4)
	Y._toz(pj, g + UP * 0.25, 0.9 * s, 0.6, d * 1.0 * s + UP * 0.35, Y.YER, 0.5)


# ------------------------------------------------------------------ 001 Sen'ei Jashu
static func sen_ei_jashu(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 20.0)
	pj.busy(c, 1.2)
	Sfx.play("whoosh", c.global_position, 0.7)
	Sfx.play("th_snake", c.global_position, 1.1, 0.8)
	var d: Vector3 = pj.fwd(c, t)
	var right: bool = pj.fore_hand(c)
	var at := J.V_R if right else J.V_L
	var ku := J.C_R if right else J.C_L
	var bk := J.G_L if right else J.G_R
	var yn := 1.0 if right else -1.0
	var P := func(tt_: float, cr: float, yaw: float, sp: float, kol: Dictionary, lg) -> Dictionary:
		return J.K(tt_, cr, yaw * yn, sp, kol if right else bk, bk if right else kol, lg)
	var cek := {}
	for q in at:
		cek[q] = (at[q] as Vector3).lerp(ku[q], 0.55)
	J.poz(pj, c, 1.25, 0.08, [P.call(0.0, 0.25, -26, 4, ku, LG.FIGHT), P.call(0.07, 0.30, 22, 10, at, LG.STEPIN), P.call(0.34, 0.26, 20, 8, at, LG.STEPIN), P.call(0.42, 0.32, 8, -4, at, LG.STEPIN),
		P.call(0.62, 0.34, 0, -8, at, LG.STEPIN), P.call(1.0, 0.28, -24, -4, cek, LG.STEPIN), P.call(1.25, 0.12, 0, 0, at, LG.FIGHT)])
	var kc := [c]
	var kt := [tt]
	var elk: Callable = J.kon(pj, c, "RightHand" if right else "LeftHand", 2.6)
	var bos: Vector3 = c.global_position + UP * 1.2 + d * 16.0
	const HED := [[0.0, 0.70], [0.17, 0.84], [-0.17, 0.80], [0.12, 0.48]]
	const KAV := [[0.012, 0.0, 0.01], [0.30, 0.10, -0.12], [-0.27, 0.07, 0.13], [-0.13, 0.17, 0.20]]
	const KAL := [0.074, 0.056, 0.080, 0.063]
	_demet(pj, [0, 1, 2, 1], 2.42, YS.MOR, func(k: int, el: float) -> Array:
		if VFX.canli(kc) == null:
			return []
		var T := 0.32 + 0.03 * k
		var e = VFX.canli(kt)
		var h: Vector3 = (elk.call() as Transform3D).origin
		var hd: Vector3 = bos + d.cross(UP) * (k - 1.5) * 1.1 + UP * 0.25 * (k % 2)
		if e != null:
			hd = e.global_position + d.cross(UP) * float(HED[k][0]) + UP * I.boy(e) * float(HED[k][1])
		var yd := (hd - h).normalized()
		var P0 := h - yd * 0.10
		var C := hd - yd * float(KAL[k]) * 3.7
		var ger := smoothstep(T, T + 0.10, el) if e != null else 0.0
		var AB := YS.s_kavis(P0, C, float(KAV[k][0]) * (1.0 - 0.80 * ger), float(KAV[k][1]) * (1.0 - 0.6 * ger), float(KAV[k][2]) * (1.0 - 0.8 * ger))
		var ul := maxf(0.035 + 0.018 * k, YS.cik((el - 0.02 * k) / (T - 0.02 * k)))   # önce üçgen başlar yenden farklı boyda bakar
		var geri := smoothstep(2.0, 2.32, el)
		var cks := sin(clampf((el - 0.52) / 0.62, 0.0, 1.0) * PI)   # çekişte kıvrım dirseğe geri yürür
		var ag := smoothstep(0.40, 0.75, ul) * (1.0 - 0.86 * smoothstep(T, T + 0.05, el)) if e != null else smoothstep(0.4, 0.75, ul) * (1.0 - smoothstep(T + 0.1, T + 0.3, el) * 0.8)
		return [P0, AB[0], AB[1], C, KAL[k], 0.0, ul * (1.0 - geri), ag, lerpf(0.13, 0.012, ger) + 0.085 * cks, el * 13.0 if el < 0.5 else 6.5 - (el - 0.5) * 24.0, [0.0, 0.07, -0.06, 0.03][k], 0.0])
	pj.after(0.32, func():
		if tt and pj.live(tt):
			_zehir(pj, c, tt, "sen_ei_jashu", 0.45, 4.0)
			pj.st(tt, "bind", 2.4)
			Combat.popup_text(tt.global_position + UP * (tt.height + 0.8), "Yılanlar sardı!", Color(0.7, 0.75, 0.5))
			for k in 4:
				pj.after(0.03 * k, func():
					if pj.live(tt):
						_isir(pj, tt.global_position + d.cross(UP) * float(HED[k][0]) + UP * I.boy(tt) * float(HED[k][1]) - d * 0.14, d))
		else:
			Y._toz(pj, pj.gp(c.global_position + d * 16.0) + UP * 0.2, 0.9, 0.5, d * 0.8, Y.YER, 0.45))
	if tt:
		pj.after(0.55, func():
			if pj.live(tt):
				var a0: Vector3 = pj.gp(tt.global_position)
				pj.pull_to(c, tt, 0.5)
				_suruk(pj, a0, c.global_position + (a0 - c.global_position).normalized() * 1.6, 0.36, 0.5, 1.5))


# ------------------------------------------------------------------ 002 Jagei Jubaku
static func jagei_jubaku(pj, c: Node3D, t: Node3D) -> void:
	var d: Vector3 = pj.fwd(c, t)
	pj.busy(c, 0.8)
	var L: Array = pj.cone_enemies(c, d, 18.0, 110.0)
	var ac := {"RightUpperArm": Vector3(-0.55, -0.80, -0.10), "RightLowerArm": Vector3(-0.35, -0.90, 0.25)}
	var al := {"LeftUpperArm": Vector3(0.55, -0.80, -0.10), "LeftLowerArm": Vector3(0.35, -0.90, 0.25)}
	J.poz(pj, c, 1.0, 0.3, [J.K(0.0, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT), J.K(0.22, 0.30, 0, 24, ac, al, LG.FIGHT), J.K(0.32, 0.34, 0, 12, ac, al, LG.FIGHT), J.K(0.75, 0.30, 0, 14, ac, al, LG.FIGHT), J.K(1.0, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	Sfx.play("genjutsu", c.global_position, 0.6)
	Sfx.play("th_snake", c.global_position, 0.6, 0.9)
	var n := 0
	for e in L:
		pj.st(e, "stun", 3.5)
		pj.st(e, "fear", 3.5)
		Combat.popup_text(e.global_position + UP * (e.height + 0.8), "Dehşet!", Color(0.85, 0.6, 1.0))
		pj.hit(c, e.global_position + UP, e.radius + 0.4, pj.inf(c, "jagei_jubaku", 0.2, {"knock": 0.0, "kind": "light"}))
		n += 1
		if n <= 3:   # yakındaki üç kurbanın arkasında tam hayal, ötekiler yalnız donar
			_cene_hayali(pj, c, e)


static func _cene_hayali(pj, c: Node3D, e: Node3D) -> void:
	var ke := [e]
	var o: Vector3 = c.global_position
	var bs := I.boy(e) / 1.75
	var yon := func() -> Vector3:   # hayal kurbanın arkasından atana bakar
		var x = VFX.canli(ke)
		var v: Vector3 = (o - x.global_position) * Vector3(1, 0, 1) if x != null else Vector3.FORWARD
		return v.normalized() if v.length() > 0.1 else Vector3.FORWARD
	# iki koyu parantez kurbanın iki yanında büyür, sonra çene hattına oturur
	for q in [-1.0, 1.0]:
		LazyFx.g("IntonV2").yay(pj, 0.62, 0.20 * bs, YS.KARA, func() -> Vector3:
			var x = VFX.canli(ke)
			return (x.global_position if x != null else o) + UP * 1.0 * bs - (yon.call() as Vector3) * 0.5, (yon.call() as Vector3).cross(UP) * q, UP, func(s: float) -> Array:
				var k := YS.cik(s / 0.45)
				return [lerpf(0.75, 1.35, k) * bs, -1.05 * k, 1.05 * k, 1.0 - smoothstep(0.72, 1.0, s)])
	var r := 0.66 * bs
	var kn := []
	kn.append(YS.suru(pj, 1, 2.1, YS.KARA, func(_i: int, el: float) -> Array:
		var x = VFX.canli(ke)
		if x == null:
			return []
		var y: Vector3 = yon.call()
		var g: Vector3 = x.global_position
		var ot := smoothstep(0.18, 0.40, el)
		var mt := kn[0].material_override as ShaderMaterial if not kn.is_empty() and is_instance_valid(kn[0]) else null
		if mt:
			mt.set_shader_parameter("coz", maxf(1.0 - smoothstep(0.16, 0.42, el), smoothstep(1.45, 2.05, el)))
		var C: Vector3 = g - y * (1.75 * bs + 0.35 * (1.0 - ot)) + UP * 1.18 * bs
		var P0 := C - y * 4.2 * bs - UP * 1.2 * bs
		return [P0, P0 + UP * 3.4 * bs + y * 0.4, C - y * 1.7 * bs + UP * 0.8 * bs, C, r, 0.05, 1.0, 1.0 - 0.38 * smoothstep(0.36, 0.44, el) + 0.02 * sin(el * 19.0), 0.03, el * 3.0, -0.10], {"bas": 2, "ozel": true, "m": {"goz": Color("EEE1BB"), "coz": 1.0}}))
	pj.after(0.40, func():
		Sfx.play("bite", o, 0.5, 1.0))
	pj.after(1.45, func():   # pullar perde gibi aşağı soyulur
		var x = VFX.canli(ke)
		if x != null:
			var y: Vector3 = yon.call()
			for q in 3:
				I.sac(pj, I.kiymik_mesh(), YS.KARA, x.global_position - y * 1.2 * bs + y.cross(UP) * (q - 1) * 0.7 * bs + UP * 2.0 * bs, 8, 0.7, 0.75, 0.22 * bs, {"yon": Vector3.DOWN * 1.5, "dus": 7.0, "r": 0.5}))


# ------------------------------------------------------------------ 003 Hebi Bunshin
static func hebi_bunshin_no_jutsu(pj, c: Node3D, t: Node3D) -> void:
	var d: Vector3 = pj.fwd(c, t)
	var at: Vector3 = c.global_position
	var bs: float = pj.body_scale(c)
	pj.decoy(c, at, 12.0, func(pos: Vector3): _bunshin_coz(pj, c, pos, bs))
	# topuktan yükselen kıvrımlar klonun dış çizgisinde birleşir; yakada bir sıra ters akar
	YS.suru(pj, 5, 1.35, YS.MOR, func(i: int, el: float) -> Array:
		var a := i * 1.31
		var yk := lerpf(0.05, 1.15, i / 4.0) * bs
		var rr := lerpf(0.42, 0.27, i / 4.0) * bs
		var kal := (0.040 if i < 4 else 0.026) * bs
		var u := YS.cik((el - 0.05 * i) / 0.42)
		var sn := smoothstep(0.62, 0.95, el) if i < 4 else smoothstep(1.0, 1.3, el)
		var P0 := at + Vector3(cos(a) * rr * 1.7, -0.05, sin(a) * rr * 1.7)
		var ak := el * (3.0 if i < 4 else -6.0)
		var C := at + Vector3(cos(a + ak) * rr, yk, sin(a + ak) * rr)
		return [P0, P0 + UP * yk * 0.5, at + UP * (yk + 0.28 * bs), C, kal * (1.0 - sn), maxf(0.0, u - 0.62), maxf(0.02, u), 0.15, 0.02, el * 9.0, 0.05 * (i % 2), 1.25], {"bas": 1})
	Sfx.play("th_snake", at, 0.9)
	c.global_position = pj.gp(at - d * 6.0)
	if c is Player:
		c.combat.invuln = 0.4
	# geri kayan beden: yere yatık tek kıvrım + iz
	var kr := func(u: float) -> Vector3:
		var p: Vector3 = at - d * 6.0 * u + d.cross(UP) * sin(u * 9.0) * 0.42 * sin(u * PI)
		p.y = pj.gp(p + UP).y + 0.07
		return p
	I.serit(pj, 1.3, 0.34, TOPRAK, func(u: float) -> Array:
		var o := []
		var s := YS.cik(u * 5.0)
		for i in 25:
			o.append(kr.call(i / 24.0 * s))
		return o, {"mod": 1.0, "yer": true, "sa": func(u: float, _s: float): return 1.0 - smoothstep(0.6, 1.0, u)})
	YS.suru(pj, 1, 0.42, YS.MOR, func(_i: int, el: float) -> Array:
		var u := YS.cik(el / 0.36)
		return [at + UP * 0.1, at - d * 2.0 + d.cross(UP) * 1.0 + UP * 0.12, at - d * 4.0 - d.cross(UP) * 1.0 + UP * 0.12, at - d * 6.0 + UP * 0.1, 0.10, clampf(u * 1.4 - 0.75, 0.0, 0.98), u, 0.0, 0.10, el * 20.0], {"bas": 1})


static func _bunshin_coz(pj, c: Node3D, pos: Vector3, bs: float) -> void:
	if pj == null or not is_instance_valid(pj):
		return
	var near: Array = pj.enemies_near(c, pos, 11.0)
	var E := []
	for k in 8:
		var e = near[k % near.size()] if not near.is_empty() else null
		var son: Vector3 = e.global_position + UP * 0.6 if e else pos + Vector3(cos(k * 0.785), 0, sin(k * 0.785)) * 7.0
		E.append([[e], son])
		if e:
			pj.after(0.35 + k * 0.03, func():
				if pj.live(e):
					pj.hit(c, e.global_position + UP * e.height * 0.6, e.radius + 0.6, pj.inf(c, "hebi_bunshin_no_jutsu", 0.25, {"knock": 1.0, "kind": "light", "burn": 3.0, "hitstop": 0.03}))
					_isir(pj, e.global_position + UP * e.height * (0.35 + 0.06 * k), (e.global_position - pos).normalized()))
	Sfx.play("th_snake", pos, 1.0)
	Sfx.play("th_flesh", pos, 1.2, 0.6)
	# beden dikişlerinden çözülür: dik duran sekiz gövde bir an insan boyunda kalır, sonra başlar yere değmeden dışa atılır
	_demet(pj, [0, 1, 2, 1, 0, 1, 2, 1], 1.35, YS.MOR, func(k: int, el: float) -> Array:
		var a := k * 0.785 + 0.3
		var kk := pos + Vector3(cos(a), 0, sin(a)) * 0.15 * bs
		var T := 0.35 + k * 0.03
		var son: Vector3 = E[k][1]
		var e = VFX.canli(E[k][0])
		if e != null:
			son = e.global_position + UP * I.boy(e) * (0.35 + 0.06 * k)
		var yd := (son - kk).normalized()
		var u := YS.cik((el - 0.09) / (T - 0.09))
		var tep := kk + UP * (1.35 + 0.05 * (k % 3)) * bs
		var C := tep.lerp(son - yd * 0.22, u)
		var A := (kk + UP * 0.45 * bs).lerp(kk + yd * 1.0 + UP * 1.2, u)
		var B := (kk + UP * 0.9 * bs).lerp(kk.lerp(son, 0.62) + UP * 1.0 + yd.cross(UP) * (0.9 if k % 2 == 0 else -0.9), u)
		var gr := smoothstep(0.80, 1.30, el)
		return [kk, A, B, C, 0.060 * bs, lerpf(0.0, 0.98, gr), 1.0, smoothstep(0.3, 0.8, u) * (1.0 - smoothstep(T, T + 0.05, el)), 0.10 * smoothstep(0.0, 0.4, u) * (1.0 - u * 0.6), el * 16.0, 0.06 * (k % 3 - 1)])
	I.sac(pj, I.kiymik_mesh(), YS.MOR, pos + UP * 0.9 * bs, 18, 2.6, 0.6, 0.09, {"r": 0.25, "dus": 4.0})


# ------------------------------------------------------------------ 004 Sen'ei Tajashu
static func sen_ei_tajashu(pj, c: Node3D, t: Node3D) -> void:
	var d: Vector3 = pj.fwd(c, t)
	pj.busy(c, 1.4)
	var vic: Array = pj.cone_enemies(c, d, 24.0, 140.0).slice(0, 6)
	Sfx.play("whoosh", c.global_position, 0.6)
	Sfx.play("th_snake", c.global_position, 0.8)
	# dirsekler dışarı, bilekler içte çapraz → iki kol birden açılır
	var cr := {"RightUpperArm": Vector3(-0.72, -0.40, 0.45), "RightLowerArm": Vector3(0.86, 0.12, 0.50)}
	var cl := {"LeftUpperArm": Vector3(0.72, -0.40, 0.45), "LeftLowerArm": Vector3(-0.86, 0.06, 0.55)}
	var ar := {"RightUpperArm": Vector3(-0.34, -0.10, 0.93), "RightLowerArm": Vector3(-0.22, 0.04, 0.97)}
	var al := {"LeftUpperArm": Vector3(0.34, -0.10, 0.93), "LeftLowerArm": Vector3(0.22, 0.04, 0.97)}
	J.poz(pj, c, 1.45, 0.1, [J.K(0.0, 0.30, 0, 14, cr, cl, LG.FIGHT), J.K(0.09, 0.40, 0, 8, ar, al, LG.LOW), J.K(0.45, 0.42, 0, 4, ar, al, LG.LOW), J.K(1.15, 0.38, 0, 0, ar, al, LG.LOW), J.K(1.45, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var kc := [c]
	var EL := [J.kon(pj, c, "RightHand", 3.4), J.kon(pj, c, "LeftHand", 3.4)]
	var yn := d.cross(UP)
	var N := 12
	var H := []
	var B := []
	for k in N:
		var e = vic[k % vic.size()] if not vic.is_empty() and k < vic.size() * 2 else null
		var ang := deg_to_rad(-55.0 + 110.0 * float(k) / (N - 1))
		var bos: Vector3 = c.global_position + UP * 1.2 + d.rotated(UP, ang) * 18.0
		H.append([[e], bos, int(k / maxi(1, vic.size()))])
		B.append([0, 1, 2, 1][k % 4])
		pj.after(k * 0.03 + 0.38, func():
			if e and pj.live(e):
				_zehir(pj, c, e, "sen_ei_tajashu", 0.22, 4.0)
				_isir(pj, e.global_position + UP * I.boy(e) * 0.7, d)
				pj.st(e, "bind", 3.0)
			elif pj.live(c):
				pj.hit(c, bos, 1.5, pj.inf(c, "sen_ei_tajashu", 0.25, {"knock": 3.0, "kind": "light"})))
	_demet(pj, B, 3.25, YS.MOR, func(k: int, el: float) -> Array:
		if VFX.canli(kc) == null:
			return []
		var tb := k * 0.03
		if el < tb:
			return []
		var h: Vector3 = (EL[k % 2].call() as Transform3D).origin
		var e = VFX.canli(H[k][0])
		var u := YS.cik((el - tb) / 0.38)
		var gr := smoothstep(2.8, 3.15, el)
		var kal := 0.066 + 0.010 * (k % 3)
		var P0 := h - d * 0.08
		var orgu := h + d * 4.2 + yn * (-0.5 if k % 2 == 0 else 0.5) + UP * 0.25   # yassı örgünün çözüldüğü yer
		if e != null:   # yakalanan: ayrı düğüm
			var rr := 0.27 + kal
			var g: Vector3 = e.global_position
			var by := I.boy(e)
			var yk := (0.30 + 0.24 * int(H[k][2])) * by
			var v: Vector3 = (h - g) * Vector3(1, 0, 1)
			v = v.normalized().rotated(UP, 0.9 if int(H[k][2]) == 0 else -0.9)
			var sk := 1.0 - 0.22 * smoothstep(tb + 0.42, tb + 0.55, el) + 0.02 * sin(el * 7.0 + k)
			var C := g + v * rr * sk + UP * yk
			return [P0, orgu.lerp((h + C) * 0.5, 0.35), g + UP * (yk + 0.26 * by), C, kal, 0.0, u * (1.0 - gr), smoothstep(0.35, 0.6, u) * (1.0 - smoothstep(0.92, 1.0, u)) + 0.5 * gr, 0.14 * (1.0 - u) + 0.012, el * 15.0 + k * PI, 0.05 * (k % 3 - 1), 1.35 * (1.0 if k % 2 == 0 else -1.0) * (1.0 if k % 2 == 0 else -1.0)]
		var son: Vector3 = H[k][1]   # boş kalan: açılır, sonra omuz üstünden geri kaçar
		var ge := smoothstep(1.0, 1.7, el)
		var C2 := son
		return [P0, orgu.lerp(h + UP * 2.6, ge), h.lerp(son, 0.62) + UP * lerpf(0.5, 3.4, ge) + yn * sin(k * 2.0) * 0.8, C2, kal, 0.0, u * (1.0 - ge), smoothstep(0.5, 0.8, u) * (1.0 - 0.6 * ge), 0.20 * (1.0 - 0.5 * u), el * 15.0 + k * PI, 0.05 * (k % 3 - 1)], {"m": {"dal": 2.2}})
	for e in vic:
		Combat.popup_text(e.global_position + UP * (e.height + 0.8), "Yılan ağı!", Color(0.7, 0.75, 0.5))


# ------------------------------------------------------------------ 006 Kusanagi no Tsurugi: Kuchiyose
static func kusanagi_kuchi(pj, c: Node3D, t: Node3D) -> void:
	var d: Vector3 = Jutsu._aim(c, t)
	pj.busy(c, 1.1)
	if c is Player and t:
		c.combat.face_to(t)
	var mouth: Vector3 = Jutsu._mouth(c)
	var gr := {"RightUpperArm": Vector3(-0.60, -0.55, -0.55), "RightLowerArm": Vector3(-0.30, -0.80, 0.30)}
	var gl := {"LeftUpperArm": Vector3(0.60, -0.55, -0.55), "LeftLowerArm": Vector3(0.30, -0.80, 0.30)}
	J.poz(pj, c, 1.15, 0.28, [J.K(0.0, 0.1, 0, -6, J.G_R, J.G_L, LG.FIGHT), J.K(0.22, 0.32, 0, 20, gr, gl, LG.STEPIN), J.K(0.30, 0.36, 0, 26, gr, gl, LG.STEPIN), J.K(0.75, 0.32, 0, 20, gr, gl, LG.STEPIN), J.K(1.15, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var ag: Callable = _agiz(pj, c, 10.0)
	var kc := [c]
	var bic := Node3D.new()   # dişlerin arasındaki kılıç
	pj.scene_add(bic, mouth)
	var blade: MeshInstance3D = pj.kusanagi_blade(1.0)
	bic.add_child(blade)
	var kb := [bic]
	var kbl := [blade]
	var yan := d.cross(UP).normalized()
	Sfx.play("clink", mouth, 0.7)
	Sfx.play("th_snake", mouth, 0.9)
	YS.suru(pj, 1, 1.2, YS.MOR, func(_i: int, el: float) -> Array:
		var x = VFX.canli(kc)
		var b = VFX.canli(kb)
		if x == null or b == null:
			return []
		var m: Vector3 = ag.call()
		var u := YS.cik(el / 0.25) * (1.0 - smoothstep(0.95, 1.15, el))
		var ger := 1.0 + 0.14 * sin(clampf((el - 0.28) / 0.30, 0.0, 1.0) * PI)
		var C := m + d * 0.95 * ger + UP * 0.10 - yan * 0.08
		var A := m + d * 0.45 - UP * 0.30 + yan * 0.34
		var B := C - d * 0.42 + UP * 0.26 - yan * 0.18
		b.global_position = m.lerp(C, u) + d * 0.18
		b.visible = u > 0.25
		pj.toward(b, d)
		return [m - d * 0.06, A, B, C, 0.052, 0.0, maxf(0.02, u), 0.42, 0.035, el * 9.0, 0.02], {"bas": 1, "m": {"dal": 1.1}})
	pj.free_after(1.2, bic)
	var hits := []
	pj.after(0.28, func():
		var b = VFX.canli(kbl)
		if b == null or not pj.live(c):
			return
		var tw: Tween = b.create_tween()   # cetvel gibi uzar
		tw.tween_property(b, "scale", Vector3(1.6, 1.6, 25.0), 0.16).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT)
		tw.tween_interval(0.25)
		tw.tween_property(b, "scale", Vector3(1, 1, 0.6), 0.2)
		Sfx.play("whoosh", mouth, 1.4)
		Sfx.play("blade", mouth, 1.5, 0.8)
		I.serit(pj, 0.30, 0.13, [Color("8964AB"), Color("EEE1BB"), Color("FFFFFF")], func(u: float) -> Array:   # parlak sırt uca yetişir
			var s := YS.cik(u * 1.5) * 25.0
			var a := maxf(0.6, s - lerpf(7.0, 1.2, u))
			var o := []
			for i in 9:
				o.append(mouth + d * lerpf(a, maxf(a + 0.2, s), i / 8.0) + UP * 0.05)
			return o, {"sa": func(u: float, _s: float): return 1.0 - smoothstep(0.7, 1.0, u)})
		pj.after(0.12, func():
			for k in 17:
				var p := mouth + d * (1.5 + k * 1.5)
				for h in pj.hit(c, p, 0.9, pj.inf(c, "kusanagi_kuchi", 1.6, {"knock": 6.0, "kind": "heavy", "pierce_guard": true, "burn": 2.0, "hitstop": 0.08}), hits):
					hits.append(h)
					_centik(pj, h.global_position + UP * I.boy(h) * 0.66, d)
			pj.shake(0.4)))
	# kılıç ele geçmez: yılanın dişlerinde kalır, 8 sn boyunca yakındaki düşmana kendi uzanıp saplanır
	pj.after(1.15, func():
		if pj.live(c):
			_kusa_nobet(pj, c, ag))


static func _agiz(pj, c: Node3D, dur: float) -> Callable:
	var kc := [c]
	var bs: float = pj.body_scale(c)
	var kf: Callable = J.kon(pj, c, "Head", dur)
	var fl := HV.on_yerel(c, "Head")
	return func() -> Vector3:
		var g: Transform3D = kf.call()
		var y := g.basis.y.normalized()
		var f: Vector3 = g.basis.orthonormalized() * fl
		f = (f - y * f.dot(y)).normalized()
		return g.origin + y * 0.002 * bs + f * 0.10 * bs


static func _centik(pj, p: Vector3, d: Vector3) -> void:   # delinen yerde tek çentik
	var y := (UP + d.cross(UP) * 0.5).normalized()
	LazyFx.g("IntonV2").ciz(pj, p + y * 0.34 - d * 0.12, p - y * 0.34 - d * 0.12, 0.26, 0.09, [Color("261C35"), Color("EEE1BB"), Color("FFFFFF")], 0.0, 0.0)
	Sfx.play("slash", p, 1.3, 0.7)


static func _kusa_nobet(pj, c: Node3D, ag: Callable) -> void:
	var h2 := Node3D.new()
	pj.scene_add(h2, ag.call())
	var b2: MeshInstance3D = pj.kusanagi_blade(1.1)
	h2.add_child(b2)
	b2.position = Vector3(0, 0, -0.18)
	var st := {"ph": "idle", "t": 0.0, "cd": 0.35, "tgt": null, "to": h2.global_position}
	var step := 1.0 / 30.0
	var kc := [c]
	var kh := [h2]
	YS.suru(pj, 1, 8.2, YS.MOR, func(_i: int, el: float) -> Array:
		var x = VFX.canli(kc)
		var h = VFX.canli(kh)
		if x == null or h == null:
			return []
		var m: Vector3 = ag.call()
		var C: Vector3 = h.global_position
		var y: Vector3 = -h.global_basis.z.normalized()
		var L := m.distance_to(C)
		var sd := y.cross(UP).normalized()
		var vur := clampf((L - 1.1) / 3.0, 0.0, 1.0)
		return [m, m + y * (0.35 + L * 0.2) + sd * lerpf(0.30, 0.12 * L, vur) - UP * 0.25, C - y * (0.40 + 0.16 * L) + UP * 0.24 - sd * 0.16, C, 0.048, 0.0, minf(1.0, el * 5.0) * (1.0 - smoothstep(7.95, 8.15, el)), 0.42, 0.04 + 0.05 * vur, el * 6.0, 0.02], {"bas": 1, "m": {"dal": 1.2}})
	var tick := func(_i, _k):
		var x: Node3D = VFX.canli(kc)
		var h = VFX.canli(kh)
		if h == null:
			return
		if not pj.live(x):
			h.queue_free()
			return
		var mo: Vector3 = Jutsu._mouth(x)
		var fw: Vector3 = x.face_dir() if x.has_method("face_dir") else Vector3.FORWARD
		var rest: Vector3 = mo + fw * 0.95 + UP * 0.05
		st["t"] = float(st["t"]) + step
		var ph := String(st["ph"])
		if ph == "idle":
			h.global_position = h.global_position.lerp(rest + x.global_basis.x * 0.10 * sin(Combat.saat_ms() * 0.004), 0.5)
			pj.toward(h, fw)
			st["cd"] = float(st["cd"]) - step
			if float(st["cd"]) <= 0.0:
				var best = null
				var bd := 11.0
				for e in pj.enemies_near(x, x.global_position, 11.0):
					var de: float = e.global_position.distance_to(x.global_position)
					if de < bd:
						bd = de
						best = e
				if best != null:
					st["tgt"] = best
					st["ph"] = "out"
					st["t"] = 0.0
					Sfx.play("whoosh", mo, 1.6, 0.5)
		elif ph == "out":
			var tg = st["tgt"]
			if tg != null and is_instance_valid(tg):
				st["to"] = tg.global_position + UP * 1.0
			var to: Vector3 = st["to"]
			var q := minf(1.0, float(st["t"]) / 0.16)
			h.global_position = rest.lerp(to - (to - rest).normalized() * 0.55, q)
			pj.toward(h, to - rest)
			if q >= 1.0:
				for e in pj.hit(x, to, 1.0, pj.inf(x, "kusanagi_kuchi", 0.5, {"knock": 3.0, "kind": "light", "pierce_guard": true, "hitstop": 0.05})):
					_centik(pj, e.global_position + UP * I.boy(e) * 0.62, (to - rest).normalized())
				st["ph"] = "back"
				st["t"] = 0.0
		elif ph == "back":
			var q2 := minf(1.0, float(st["t"]) / 0.22)
			h.global_position = (st["to"] as Vector3).lerp(rest, q2)
			if q2 >= 1.0:
				st["ph"] = "idle"
				st["cd"] = 0.75
	pj.every(8.0, step, tick, func():
		var h = VFX.canli(kh)
		if h != null:
			var tw: Tween = h.create_tween()
			tw.tween_property(b2, "scale", Vector3.ONE * 0.01, 0.15)
			tw.tween_callback(h.queue_free))


# ------------------------------------------------------------------ 008 Sen'ei Ranjashu
static func sen_ei_ranjashu(pj, c: Node3D, t: Node3D) -> void:
	var d: Vector3 = pj.fwd(c, t)
	pj.busy(c, 0.7)
	var ar := {"RightUpperArm": Vector3(-0.42, -0.72, 0.55), "RightLowerArm": Vector3(-0.10, -0.62, 0.78)}
	var al := {"LeftUpperArm": Vector3(0.42, -0.72, 0.55), "LeftLowerArm": Vector3(0.10, -0.62, 0.78)}
	J.poz(pj, c, 0.95, 0.08, [J.K(0.0, 0.30, 26, 0, J.C_R, J.C_L, LG.STEPIN), J.K(0.08, 0.62, -8, 30, ar, al, LG.STEPIN), J.K(0.50, 0.58, -8, 26, ar, al, LG.STEPIN), J.K(0.95, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var hits := {}
	var V := []
	var B := []
	for w in 3:
		for k in 7:
			var ang := deg_to_rad(-26.0 + 52.0 * float(k) / 6.0 + randf_range(-4, 4))
			var g: Vector3 = pj.gp(c.global_position + d.rotated(UP, ang) * (6.0 + w * 7.0 + randf_range(-1.5, 1.5)))
			var t0 := 0.1 + w * 0.22 + k * 0.02
			var yk: float = [1.7, 2.6, 3.6][w] * randf_range(0.85, 1.2)   # önden arkaya büyüyen tarak dişleri
			var dd := d.rotated(UP, ang)
			V.append([g, t0, yk, dd, randf(), [-1.0], pj.gp(g + dd * 3.4)])
			B.append([0, 1, 0, 2, 0, 1, 2][k])
			var vi: int = V.size() - 1
			pj.after(t0, func():
				_fiskir(pj, g, 0.85 + 0.25 * w, dd)
				if k % 3 == 0:
					Sfx.play("th_snake", g, randf_range(0.8, 1.1), 0.6)
				for e in pj.enemies_near(c, g, 2.6):
					if not hits.has(e):
						hits[e] = true
						_zehir(pj, c, e, "sen_ei_ranjashu", 0.55, 4.0)
						pj.st(e, "slow", 4.0)
						pj.hit(c, e.global_position + UP, e.radius + 0.4, pj.inf(c, "sen_ei_ranjashu", 0.25, {"knock": 3.0, "launch": 7.0, "kind": "heavy"}))
						V[vi][5][0] = t0
						_isir(pj, e.global_position + UP * 1.1, UP, 1.4))
	_demet(pj, B, 2.1, YS.MOR, func(i: int, el: float) -> Array:
		var q: Array = V[i]
		var e: float = el - float(q[1])
		if e < 0.0 or e > 1.45:
			return []
		var g: Vector3 = q[0]
		var dd: Vector3 = q[3]
		var u := YS.cik(e / 0.30)
		var in_ := smoothstep(0.30, 0.62, e)
		var ka := 1.0 if q[5][0] >= 0.0 else 0.0   # ısıran boyun katlanır
		var yn := dd.cross(UP) * (float(q[4]) - 0.5) * 1.6
		var P0 := g - UP * 0.8
		var C: Vector3 = (g + UP * float(q[2]) + dd * 0.9).lerp((q[6] as Vector3) - UP * 0.25, in_ * (1.0 - 0.55 * ka))
		var A := P0 + UP * float(q[2]) * lerpf(0.5, 1.15, in_) + yn * 0.5
		var BB := C + UP * lerpf(-0.7, 1.25, in_) - dd * lerpf(0.55, 0.45, in_) + yn * 0.4
		var gir := smoothstep(0.75, 1.40, e)
		return [P0, A, BB, C - UP * gir * 1.0, 0.135 + 0.05 * float(q[4]), gir * 0.97, maxf(0.03, u), smoothstep(0.10, 0.28, e) * (1.0 - smoothstep(0.55, 0.65, e)), 0.10 + 0.16 * ka * sin(clampf(e * 4.0, 0.0, PI)), e * 12.0 + i, 0.10 * (float(q[4]) - 0.5)], {"golge": true})
	pj.shake(0.4)
	Sfx.play("earth", c.global_position, 0.8)


# ------------------------------------------------------------------ 010 Mandara no Jin
static func mandara_no_jin(pj, c: Node3D, t: Node3D) -> void:
	var d: Vector3 = pj.fwd(c, t)
	pj.busy(c, 1.6)
	var mouth: Vector3 = Jutsu._mouth(c)
	var ar := {"RightUpperArm": Vector3(-0.80, -0.30, -0.50), "RightLowerArm": Vector3(-0.60, -0.55, 0.40)}
	var al := {"LeftUpperArm": Vector3(0.80, -0.30, -0.50), "LeftLowerArm": Vector3(0.60, -0.55, 0.40)}
	J.poz(pj, c, 1.75, 0.1, [J.K(0.0, 0.20, 0, -22, ar, al, LG.FIGHT), J.K(0.10, 0.45, 0, 26, ar, al, LG.LOW), J.K(1.25, 0.42, 0, 20, ar, al, LG.LOW), J.K(1.75, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	pj.shake(0.6)
	Sfx.play("roar", mouth, 0.6)
	Sfx.play("th_snake", mouth, 0.55)
	var o: Vector3 = c.global_position
	var YL := []   # on altı kulvar: [yön, bitiş, zemin yükseklikleri]
	for k in 16:
		var dd := d.rotated(UP, deg_to_rad(-35.0 + 70.0 * float(k) / 15.0))
		var son := randf_range(30.0, 38.0)
		var ys := []
		for i in 11:
			ys.append(pj.gp(o + dd * (i * 3.9)).y)
		YL.append([dd, son, ys])
	var yer := func(k: int, m: float, h: float) -> Vector3:
		var q: Array = YL[k]
		var f := clampf(m / 3.9, 0.0, 9.99)
		var p: Vector3 = o + (q[0] as Vector3) * m
		p.y = lerpf(q[2][int(f)], q[2][int(f) + 1], f - int(f)) + h
		return p
	# ağız önündeki dar örgü
	var ag: Callable = _agiz(pj, c, 1.9)
	_demet(pj, [1, 0, 1, 2, 1, 0], 1.55, YS.BOZ, func(k: int, el: float) -> Array:
		var m: Vector3 = ag.call()
		var u := YS.cik((el - 0.012 * k) / 0.14)
		var C: Vector3 = yer.call(5 + k, 3.4 + 0.3 * (k % 3), 0.18)
		return [m, m + d * 0.9 + UP * 0.12, m + d * 2.3 - UP * 0.05, C, 0.080, smoothstep(1.05, 1.45, el) * 0.98, maxf(0.03, u), 0.55, 0.11, el * 18.0 + k * TAU / 6.0, 0.05 * (k % 3 - 1)], {"m": {"dal": 1.8}})
	# sel: beş sıra; öndekiler alçak, arkadakiler üstlerinden aşar
	var S := []
	var B := []
	for k in 16:
		for r in 5:
			S.append([k, r, randf(), randf_range(-0.8, 0.8)])
			B.append([0, 1, 0, 2, 1][(k + r * 2) % 5])
	var hits := {}
	var kon := func(k: int, el: float) -> float:
		return lerpf(0.8, 3.0, clampf(el / 0.12, 0.0, 1.0)) if el < 0.12 else lerpf(3.0, float(YL[k][1]), clampf((el - 0.12) / 1.4, 0.0, 1.0))
	_demet(pj, B, 3.1, YS.BOZ, func(i: int, el: float) -> Array:
		var q: Array = S[i]
		var k: int = q[0]
		var r: int = q[1]
		var e := el - k * 0.04 - 0.02
		if e < 0.03 + r * 0.035 or el > 3.05:
			return []
		var m: float = maxf(0.9, float(kon.call(k, e)) - r * 1.9 - float(q[2]) * 1.3)
		var bat := smoothstep(2.15 + 0.12 * r + 0.2 * float(q[2]), 3.0, el)
		var sr := (YL[k][0] as Vector3).cross(UP) * (float(q[3]) + 0.35 * sin(e * 9.0 + i))
		var tep := (0.30 + 0.36 * r) * (0.75 + 0.5 * float(q[2])) * (1.0 - bat) * (0.85 + 0.25 * sin(e * 13.0 + i * 1.7))
		var L := 4.4 + 1.2 * float(q[2])
		var C: Vector3 = yer.call(k, m, 0.20 + tep * 0.75 - bat * 0.9) + sr
		var A: Vector3 = yer.call(k, maxf(0.4, m - L * 0.62), 0.16 + tep * 0.4 - bat * 0.9) + sr * 0.6
		var BB: Vector3 = yer.call(k, maxf(0.6, m - L * 0.26), 0.25 + tep * 1.7 - bat * 0.9) + sr
		return [yer.call(k, maxf(0.2, m - L), 0.02 - bat * 0.9), A, BB, C, 0.13 + 0.05 * float(q[2]), 0.0, 1.0, 0.45 + 0.4 * sin(e * 11.0 + i * 2.1) if el < 1.7 else 0.1, 0.22, e * 14.0 + i, 0.14 * (float(q[2]) - 0.5)])
	for k in 16:
		pj.after(k * 0.04, func():
			var t0 := [0.0]
			pj.every(1.6, 0.1, func(_i, _u):
				var m: float = kon.call(k, t0[0])
				t0[0] += 0.1
				var dd: Vector3 = YL[k][0]
				for e in pj.enemies_near(c, yer.call(k, m, 0.5), 2.4):
					if not hits.has(e):
						hits[e] = true
						_zehir(pj, c, e, "mandara_no_jin", 0.7, 5.0)
						pj.st(e, "slow", 5.0)
						_isir(pj, e.global_position + UP * 0.8, dd, 1.5)
					if pj.live(e):
						e.global_position = pj.gp(e.global_position + dd * 0.6)
				if _i % 5 == 1 and k % 2 == 0:
					Y._toz(pj, yer.call(k, m, 0.3), 1.5, 0.7, dd * 1.4 + UP * 0.4, Y.YER, 0.45), Callable()))
	pj.after(2.45, func():   # kuru pul izleri
		for k in range(1, 16, 3):
			for q in 3:
				var p: Vector3 = yer.call(k, 7.0 + q * 9.0 + (k % 2) * 3.0, 0.02)
				I.leke(pj, p, 1.0, TOPRAK, 0.3, 2.6, 0.8, (YL[k][0] as Vector3) * 1.8)
				I.sac(pj, I.kiymik_mesh(), YS.BOZ, p + UP * 0.15, 7, 0.9, 1.1, 0.16, {"r": 0.8, "dus": 1.2}))


# ------------------------------------------------------------------ 015 Yamata no Jutsu
static func yamata_no_jutsu(pj, c: Node3D, _t: Node3D) -> void:
	var dur := 16.0
	var m = c.get("model")
	pj.shake(1.2)
	Sfx.play("roar", c.global_position, 0.5)
	Sfx.play("th_snake", c.global_position, 0.4, 1.2)
	if m:
		m.visible = false
	if c is Player:
		Buffs.add("yamata", dur, {"armor": 0.7, "speed": 0.85})
		var cd0 = c.cam_dist
		c.cam_dist = 26.0
		pj.after(dur, func():
			if is_instance_valid(c):
				c.cam_dist = cd0)
	var kc := [c]
	var g0: Vector3 = pj.gp(c.global_position)
	for k in 9:
		var a := k * TAU / 9.0
		_fiskir(pj, pj.gp(g0 + Vector3(cos(a), 0, sin(a)) * 4.6), 3.0, Vector3(cos(a), 0, sin(a)))
	J.catlak(pj, g0 + UP * 0.05, 7.0, 6.0, 0.0)
	# bel çevresinde düğüm olan kalın gövde
	YS.suru(pj, 4, dur + 0.75, YS.AK, func(i: int, el: float) -> Array:
		var x = VFX.canli(kc)
		if x == null:
			return []
		var g: Vector3 = x.global_position
		var a := i * TAU / 4.0 + 0.4 + el * 0.05 * (1 if i % 2 == 0 else -1)
		var rr := [4.3, 3.4, 3.9, 2.6][i] as float
		var yk := [0.9, 1.9, 1.4, 2.7][i] as float
		var ac := YS.cik((el - 0.05 * i) / 0.6)
		var bt := smoothstep(dur + 0.05, dur + 0.7, el)
		var C := g + Vector3(cos(a), 0, sin(a)) * rr + UP * (yk * ac - 4.0 * bt)
		return [C - UP * 2.0, C - UP, g + UP * (yk + 0.9 - 4.0 * bt), C, 1.45 * (1.0 + 0.03 * sin(el * 2.0 + i)), 0.5, 1.0 * ac + 0.5 * (1.0 - ac), 0.0, 0.0, 0.0, -0.08, 0.93], {"bas": 0, "golge": true, "m": {"bas_k": 0.05, "pul_k": 2.6}})
	var H := []
	for k in 8:
		var ang := TAU * k / 8.0
		var n := Node3D.new()
		pj.scene_add(n, c.global_position + UP * 3.0)
		H.append({"n": n, "ang": ang, "cd": 0.6 + k * 0.22, "busy": 0.0, "y": randf_range(9.0, 14.0), "f": Vector3(cos(ang), 0.0, sin(ang)), "ag": 0.0})
	YS.suru(pj, 8, dur + 0.75, YS.AK, func(k: int, el: float) -> Array:
		var x = VFX.canli(kc)
		var hd: Dictionary = H[k]
		if x == null or not is_instance_valid(hd["n"]):
			return []
		var g: Vector3 = x.global_position
		var C: Vector3 = hd["n"].global_position
		var yf: Vector3 = -hd["n"].global_basis.z.normalized()
		hd["f"] = (hd["f"] as Vector3).lerp(yf, 0.25).normalized()
		var bas_: float = hd["busy"]
		hd["ag"] = lerpf(hd["ag"], 1.0 if bas_ > 0.40 else (0.0 if bas_ > 0.0 else 0.22 + 0.18 * sin(el * 1.7 + k)), 0.30)
		var a: float = hd["ang"]
		var dy := Vector3(cos(a), 0, sin(a))
		var P0 := g + dy * 1.7 + UP * 1.6
		var tr := 1.0 if k % 2 == 0 else -1.0   # komşu boyunların kıvrımı ters
		var A := P0 + dy * 2.6 + UP * (5.0 + 3.0 * (k % 3)) + dy.cross(UP) * tr * 3.2
		var f: Vector3 = hd["f"]
		var B := C - f * 5.0 + UP * 1.8 - dy.cross(UP) * tr * 1.6
		var dis := absf(fposmod(k + 0.5, 8.0) - 4.0) / 4.0   # çözülme dıştan başlar
		var bt := smoothstep(dur + 0.28 * (1.0 - dis), dur + 0.42 + 0.28 * (1.0 - dis), el)
		return [P0, A, B, C, 0.98 + 0.10 * (k % 3), 0.0, YS.cik((el - 0.05 * k) / 0.7) * (1.0 - bt), hd["ag"], 0.55, el * 1.8 + k, 0.03 * (k % 3 - 1)], {"bas": 2, "golge": true, "m": {"dal": 1.3, "pul_k": 2.0, "goz": Color("F2B32E")}})
	var tick := func(_i, _k):
		var x: Node3D = VFX.canli(kc)
		if x == null:
			return
		for hd in H:
			var h: Node3D = hd["n"] if is_instance_valid(hd["n"]) else null
			if h == null:
				continue
			hd["cd"] -= 1.0 / 30.0
			if hd["busy"] > 0.0:
				hd["busy"] -= 1.0 / 30.0
				continue
			var tt := Time.get_ticks_msec() * 0.001
			var a2: float = hd["ang"] + sin(tt * 0.7) * 0.2
			var rest: Vector3 = x.global_position + Vector3(cos(a2) * 6.0, float(hd["y"]) + sin(tt * 1.3 + float(hd["ang"])) * 0.8, sin(a2) * 6.0)
			h.global_position = h.global_position.lerp(rest, 0.12)
			pj.toward(h, (rest - x.global_position).normalized() * Vector3(1, 0.2, 1) + Vector3.DOWN * 0.3)
			if hd["cd"] <= 0.0:
				var near: Array = pj.enemies_near(x, x.global_position, 40.0)
				if not near.is_empty():
					var e = near[randi() % near.size()]
					hd["cd"] = randf_range(1.4, 2.2)
					hd["busy"] = 0.75
					var from := h.global_position
					var to: Vector3 = e.global_position + UP * e.height * 0.5
					pj.slither(h, from, to - (to - from).normalized() * 2.2, 0.28, 1.0, func():
						if pj.live(e):
							pj.hit(x, e.global_position + UP, e.radius + 2.2, pj.inf(x, "yamata_no_jutsu", 1.1, {"knock": 14.0, "launch": 7.0, "kind": "heavy", "burn": 3.0, "hitstop": 0.08}))
							var gg: Vector3 = pj.gp(e.global_position)
							_fiskir(pj, gg, 2.6)
							J.catlak(pj, gg + UP * 0.05, 2.6, 4.0, 0.0)
							Sfx.play("bite", gg, 0.5, 1.2)
							pj.shake(0.35))
	pj.every(dur, 1.0 / 30.0, tick, func():
		var x = VFX.canli(kc)
		for hd in H:
			if is_instance_valid(hd["n"]):
				pj.free_after(0.8, hd["n"])
		if m and is_instance_valid(m):
			m.visible = true
		if x != null:
			for k in 8:
				var a := k * TAU / 8.0
				I.sac(pj, I.kiymik_mesh(), YS.AK, x.global_position + Vector3(cos(a), 0, sin(a)) * 3.0 + UP * 1.5, 8, 4.0, 1.0, 0.35, {"r": 1.0, "dus": 6.0}))


# ------------------------------------------------------------------ 017 Sōjasōsai
static func sojasosai_no_jutsu(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 14.0)
	if tt == null:
		Hud.msg("Sōjasōsai: hedef en fazla 14 metrede olmalı", Color(0.85, 0.7, 1.0))
		return
	pj.busy(c, 1.6)
	if c is Player:
		c.combat.invuln = 1.6
	pj.st(tt, "bind", 1.6)
	Sfx.play("genjutsu", c.global_position, 0.4)
	Sfx.play("th_snake", c.global_position, 0.6)
	var mr := {"RightUpperArm": Vector3(-0.25, -0.45, 0.85), "RightLowerArm": Vector3(0.45, 0.25, 0.86)}
	var ml := {"LeftUpperArm": Vector3(0.25, -0.45, 0.85), "LeftLowerArm": Vector3(-0.45, 0.25, 0.86)}
	J.poz(pj, c, 2.0, 0.3, [J.K(0.0, 0.15, 0, 8, mr, ml, LG.FIGHT), J.K(0.30, 0.30, 0, 14, mr, ml, LG.LOW), J.K(1.38, 0.34, 0, -6, mr, ml, LG.LOW), J.K(1.46, 0.55, 0, 30, mr, ml, LG.LOW), J.K(2.0, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var kc := [c]
	var kt := [tt]
	var e0: Callable = J.kon(pj, c, "RightHand", 2.2)
	var e1: Callable = J.kon(pj, c, "LeftHand", 2.2)
	# iki ince boyun eller arasında ters sekiz çizer, biri hedefin biri atanın boynunda aynı anda gerilir; bedelde düğüm kesilir
	YS.suru(pj, 4, 2.05, YS.MOR, func(i: int, el: float) -> Array:
		var x = VFX.canli(kc)
		var e = VFX.canli(kt)
		if x == null or e == null:
			return []
		var kes := el > 1.40
		if (i >= 2) != kes:
			return []
		var q := i % 2
		var el_o: Vector3 = ((e0.call() as Transform3D).origin + (e1.call() as Transform3D).origin) * 0.5
		var a: Vector3 = x.global_position + UP * I.boy(x) * 0.80
		var b: Vector3 = e.global_position + UP * I.boy(e) * 0.80
		var yd := ((b - a) * Vector3(1, 0, 1)).normalized()
		var sd := yd.cross(UP)
		var s := 1.0 if q == 0 else -1.0
		var on := el_o + yd * 0.30
		var k := smoothstep(0.28, 0.62, el)
		var ger := smoothstep(0.95, 1.38, el)
		var yayk := lerpf(1.25, 0.30, ger)
		# 0: ellerden hedefe, 1: ellerden çıkıp geri atana döner; ikisi ortada çaprazlanır
		var kal := 0.062
		if not kes:
			var u := YS.cik(el / 0.55)
			if k < 0.02:
				return [el_o - UP * 0.10 * s, el_o + sd * 0.30 * s + UP * 0.2, on + sd * -0.28 * s + UP * 0.25, on + UP * 0.34 * s + yd * 0.12, kal * 0.7, 0.0, u, 0.1, 0.05, el * 12.0 + q * PI, 0.05 * s]
			var bas_ := a - yd * 0.02 if q == 0 else b + yd * 0.02
			var son := b - yd * 0.30 if q == 0 else a + yd * 0.30
			var P0 := el_o.lerp(bas_ + UP * 0.15 * s, k)
			var C := on.lerp(son, k)
			return [P0, P0.lerp(C, 0.30) + (sd * s * 1.5 + UP * 0.5) * yayk * k, P0.lerp(C, 0.70) + (-sd * s * 1.5 * -1.0 * (1.0 if q == 0 else 1.0) - UP * 0.3) * yayk * k * -1.0, C, kal, 0.0, 1.0, smoothstep(0.75, 0.95, el) * (1.0 - smoothstep(1.0, 1.06, el)) + 0.12, 0.05, el * 10.0 + q * PI, 0.05 * s]
		var r := YS.cik((el - 1.40) / 0.5)   # kesilen iki yarı ayrı yönlere söner
		var bas2 := a if q == 0 else b
		var orta := (a + b) * 0.5
		var ucu := orta.lerp(bas2, r * 0.75) + UP * r * 1.1 + sd * s * r * 1.6
		return [bas2, bas2.lerp(orta, 0.35) + sd * s * 0.7 * r, ucu - UP * 0.4, ucu, kal * (1.0 - r), 0.0, 1.0 - r * 0.6, 0.9, 0.12, el * 20.0, 0.05 * s], {"bas": 1, "m": {"dal": 1.0}})
	for k in 2:
		var w: Node3D = [c, tt][k]
		I.leke(pj, pj.gp(w.global_position), 1.1 if k == 0 else 1.7, YS.KARA, 0.6, 1.4, 0.35)
	pj.after(1.4, func():
		if not pj.live(tt):
			return
		var p: Vector3 = tt.global_position + UP
		pj.shake(1.0)
		pj.hit(c, p, tt.radius + 1.0, pj.inf(c, "sojasosai_no_jutsu", 6.0, {"knock": 4.0, "kind": "heavy", "pierce_guard": true, "hitstop": 0.2}))
		Sfx.play("slash", p, 0.6)
		Sfx.play("bite", p, 0.6)
		if is_instance_valid(c):
			var o: Vector3 = (c.global_position + tt.global_position) * 0.5 + UP * 1.3
			var yd: Vector3 = (tt.global_position - c.global_position).normalized()
			LazyFx.g("IntonV2").ciz(pj, o + UP * 0.9 + yd * 0.2, o - UP * 0.9 - yd * 0.2, 0.30, 0.16, [Color("261C35"), Color("EEE1BB"), Color("FFFFFF")], 0.0, 0.0)
			_isir(pj, p + UP * 0.4 - yd * 0.15, yd, 1.8)
			_isir(pj, c.global_position + UP * 1.4 + yd * 0.15, -yd, 1.4)
			c.hp = maxf(1.0, c.hp * 0.5)
			Combat.popup_text(c.global_position + UP * 2.4, "Bedel: canının yarısı", Color(0.85, 0.55, 0.9)))


# ------------------------------------------------------------------ 018 Ribāshiburu
static func ribashiburu(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.9)
	var tt = pj.tg(c, t, 14.0)
	var at: Vector3 = pj.gp(tt.global_position if pj.live(tt) else c.global_position + pj.fwd(c, tt) * 6.0)
	var d: Vector3 = pj.fwd(c, t)
	var yn := (d + d.cross(UP) * 0.30).normalized()   # yutunca başın uzanacağı yön
	var sd := yn
	d = -yn.cross(UP).normalized()
	var ar := {"RightUpperArm": Vector3(-0.30, -0.80, 0.50), "RightLowerArm": Vector3(-0.05, 0.10, 0.99)}
	var ay := {"RightUpperArm": Vector3(-0.30, 0.55, 0.78), "RightLowerArm": Vector3(0.0, 0.85, 0.50)}
	J.poz(pj, c, 1.0, 0.3, [J.K(0.0, 0.40, 8, 18, ar, J.G_L, LG.LOW), J.K(0.24, 0.44, 8, 20, ar, J.G_L, LG.LOW), J.K(0.42, 0.12, -6, -10, ay, J.G_L, LG.FIGHT), J.K(1.0, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	Sfx.play("roar", at, 1.5, 0.6)
	Sfx.play("earth", at, 0.7)
	for k in 6:
		_fiskir(pj, pj.gp(at + Vector3(cos(k * 1.05), 0, sin(k * 1.05)) * 1.6), 1.6, Vector3(cos(k * 1.05), 0, sin(k * 1.05)))
	var D := {"yut": false, "bit": -1.0, "kab": null}
	var r := 0.62
	var kn := []
	kn.append(YS.suru(pj, 1, 6.4, YS.PEMBE, func(_i: int, el: float) -> Array:
		var mt := kn[0].material_override as ShaderMaterial if not kn.is_empty() and is_instance_valid(kn[0]) else null
		var P0 := at - UP * 6.0
		var ck := YS.cik(el / 0.40)
		var kpn := smoothstep(0.40, 0.50, el)
		if not D["yut"]:   # aşağıdan geniş çene; yutulmuyorsa kısa ısırık ve geri
			var gr := smoothstep(0.77, 1.17, el) if el > 0.45 else 0.0
			if gr >= 1.0:
				return []
			var C := at + UP * (lerpf(-4.2, -0.55, ck) + 0.5 * kpn - 6.0 * gr)
			return [P0, P0 + UP * 1.6 - d * 0.5, C - UP * 1.6 + sd * 0.3, C, r, 0.0, 1.0, 1.0 - kpn, 0.0, 0.0, 0.0]
		var e := el - 0.42
		var kal := smoothstep(0.02, 0.62, e)
		var bt: float = 0.0 if float(D["bit"]) < 0.0 else smoothstep(0.0, 0.8, el - float(D["bit"]))
		if bt >= 1.0:
			return []
		var C2 := (at - UP * 0.05).lerp(at + sd * 4.6 + UP * 1.5 + d * 0.6 + UP * 0.12 * sin(el * 3.0), kal)
		var A := (at - UP * 3.0).lerp(at + UP * 7.4 - sd * 1.2, kal)
		var B := (at - UP * 1.5).lerp(at + sd * 4.4 + UP * 5.4, kal)
		if mt:   # tek şişkinlik gövde boyunca iner
			mt.set_shader_parameter("sis_a", 1.15 * smoothstep(0.05, 0.30, e) * (1.0 - smoothstep(2.2, 2.5, e)) * (1.0 + 0.10 * sin(e * 15.0)))
			mt.set_shader_parameter("sis_q", lerpf(0.96, 0.55, smoothstep(0.10, 2.3, e)))
		return [at - UP * 5.0, A, B, C2, r, 0.0, 1.0 - bt, 0.05 + 0.10 * absf(sin(el * 4.0)) * (1.0 - bt), 0.10, el * 3.0, 0.0], {"bas": 2, "ozel": true, "golge": true, "m": {"dal": 1.2}}))
	pj.after(0.42, func() -> void:
		if not pj.live(c):
			return
		Sfx.play("bite", at, 0.45, 1.2)
		pj.shake(0.35)
		var can = pj.live(tt) and tt.has_method("has_status") and tt.global_position.distance_to(at) < 2.6 and not (tt is Boss)
		pj.hit(c, at + UP, 1.5, pj.inf(c, "ribashiburu", 0.35, {"knock": 1.0, "melee": false}))
		if not can:
			return
		D["yut"] = true
		var hold := 2.4
		pj.st(tt, "bind", hold)
		var mdl = tt.get("model")
		if mdl != null:
			mdl.visible = false
		var t0 := Combat.saat_ms()
		var don := {"v": false}
		var bosalt := func() -> void:
			if don["v"]:
				return
			don["v"] = true
			if is_instance_valid(mdl):
				mdl.visible = true
			if pj.live(tt):
				pj.st(tt, "stun", 0.35)
			var el := 0.42 + (Combat.saat_ms() - t0) / 1000.0
			D["bit"] = el
			_kilif(pj, at, sd, d, r)
		var c_kutu := [c]
		var tt_kutu := [tt]
		pj.every(hold, 0.4, func(_i: int, _u: float) -> void:
			var x: Node3D = VFX.canli(c_kutu)
			var e: Node3D = VFX.canli(tt_kutu)
			if don["v"]:
				return
			if not pj.live(e) or not e.has_status("bind") or not pj.live(x):
				bosalt.call()
				return
			e.global_position = at + UP * 0.1
			Sfx.play("th_flesh", at, 0.5, 0.6)
			pj.hit(x, at + UP, 0.8, pj.inf(x, "ribashiburu", 0.17, {"knock": 0.0, "kind": "light", "hitstop": 0.0, "pierce_guard": true, "melee": false})), bosalt))


static func _kilif(pj, at: Vector3, sd: Vector3, d: Vector3, r: float) -> void:   # soyulan boş kılıf: yılan içinden çekilir, kılıf çöker
	Sfx.play("th_paper", at, 0.6, 0.9)
	var kn := []
	kn.append(YS.suru(pj, 1, 2.2, [Color("8D7A84"), Color("DCCBD0"), Color("FFF4EE")], func(_i: int, el: float) -> Array:
		if not kn.is_empty() and is_instance_valid(kn[0]):
			(kn[0].material_override as ShaderMaterial).set_shader_parameter("coz", 0.30 * smoothstep(0.0, 0.4, el) + 0.75 * smoothstep(1.1, 2.1, el))
		var ck := smoothstep(0.15, 1.0, el)
		var k := 1.0 - ck
		return [at - UP * 1.0, at + UP * (7.4 * k + 0.3) - sd * 1.2, at + sd * 4.4 + UP * (5.4 * k + 0.25), at + sd * (4.6 + 0.5 * ck) + UP * (1.5 * k + 0.12) + d * 0.6, r * lerpf(1.04, 0.62, ck), 0.0, 1.0, 0.5, 0.10 + 0.35 * ck, 1.2, 0.05], {"bas": 2, "ozel": true, "m": {"dal": 1.2, "goz": Color("DCCBD0")}}))


# ------------------------------------------------------------------ 026 Hakuja Shintai
static func hakuja_shintai(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 1.4)
	var kc := [c]
	var head := Node3D.new()
	pj.scene_add(head, c.global_position + UP * 1.0)
	var kh := [head]
	var ar := {"RightUpperArm": Vector3(-0.55, -0.75, 0.30), "RightLowerArm": Vector3(-0.20, -0.70, 0.68)}
	var al := {"LeftUpperArm": Vector3(0.55, -0.75, 0.30), "LeftLowerArm": Vector3(0.20, -0.70, 0.68)}
	J.poz(pj, c, 1.4, 0.4, [J.K(0.0, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT), J.K(0.35, 0.62, 0, 26, ar, al, LG.LOW), J.K(0.9, 0.50, 0, 6, ar, al, LG.LOW), J.K(1.4, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	if c is Player:
		Buffs.add("hakuja_shintai", 12.0, {"melee": 1.4, "armor": 0.75, "_name": "Gerçek Form", "_desc": "binlerce yılandan dev beyaz yılan"})
	var D := {"hp": float(c.get("hp")) if c.get("hp") != null else 0.0, "dr": 0.0, "vur": 0.0, "mt": 0.0}
	var kn := []
	kn.append(YS.suru(pj, 1, 12.9, YS.AK, func(_i: int, el: float) -> Array:
		var x = VFX.canli(kc)
		var h = VFX.canli(kh)
		if x == null or h == null:
			return []
		var bt := smoothstep(12.0, 12.8, el)
		D["mt"] += 0.045 + 0.35 * float(D["dr"])
		D["dr"] = maxf(0.0, float(D["dr"]) - 0.03)
		D["vur"] = maxf(0.0, float(D["vur"]) - 0.035)
		if not kn.is_empty() and is_instance_valid(kn[0]):
			var mt := kn[0].material_override as ShaderMaterial
			mt.set_shader_parameter("mt", D["mt"])
			mt.set_shader_parameter("mikro", 1.0 + 1.6 * float(D["dr"]))
			mt.set_shader_parameter("coz", bt)
		var f: Vector3 = -h.global_basis.z.normalized()
		var g: Vector3 = x.global_position
		var C: Vector3 = h.global_position + f * 0.6 * float(D["vur"])
		var sd := f.cross(UP).normalized()
		var P0 := g - f * 5.6 + UP * 0.25 + sd * 1.5
		return [P0, g - f * 3.4 + UP * 0.5 - sd * 3.2, C - f * 3.2 + UP * 0.9 + sd * 1.1, C, 0.78, 0.0, YS.cik(el / 0.9), 0.18 + 0.15 * sin(el * 2.0) + 0.8 * float(D["vur"]), 0.30, el * 2.2, 0.02], {"bas": 2, "ozel": true, "golge": true, "m": {"mikro": 1.0, "dal": 1.4, "goz": Color("E8B83A")}}))
	# bedeni ören küçük beyaz yılanlar: kalkışta halka halka, sonra tabanda gezinir; bitişte omuzdan dışa açılır
	_demet(pj, [1, 1, 0, 1, 1, 0, 1, 1, 1, 0, 1, 1], 13.2, YS.AK, func(i: int, el: float) -> Array:
		var x = VFX.canli(kc)
		if x == null:
			return []
		var g: Vector3 = x.global_position
		var a := i * TAU / 12.0 + el * (1.5 if i % 2 == 0 else -1.1)
		var bt := smoothstep(12.0 + 0.03 * i, 12.7 + 0.03 * i, el)
		var kp := smoothstep(0.03 * i, 0.03 * i + 0.4, el)
		var otur := smoothstep(0.9, 1.6, el)
		var yk := lerpf(0.25 + 0.13 * i, 0.16 + 0.10 * (i % 3), otur)
		var rr := lerpf(0.55, 1.5 + 0.35 * (i % 3), otur)
		if bt > 0.0:
			var dy := Vector3(cos(a), 0, sin(a))
			var h0 := g + UP * 1.35
			return [h0, h0 + dy * 0.6 + UP * 0.7, h0 + dy * 1.8 + UP * 0.5, h0 + dy * 2.6 - UP * 1.2, 0.055 * (1.0 - smoothstep(12.9, 13.15, el)), bt * 0.6, maxf(0.1, bt), 0.3, 0.12, el * 14.0, 0.0]
		if otur > 0.5:   # kendi yolunda sürünen S gövde: her biri başka uzaklık, kalınlık ve kavis
			var yr := 0.9 + 0.75 * fposmod(i * 0.618, 1.0)
			var tr := 1.0 if i % 2 == 0 else -1.0
			var nk := func(q: float, k: float) -> Vector3: return g + Vector3(cos(a + q * tr), 0, sin(a + q * tr)) * yr * k + UP * 0.10
			var ac := smoothstep(0.5, 0.9, otur)
			return [nk.call(-1.25, 1.25), nk.call(-0.95, 0.35), nk.call(-0.35, 1.75) + UP * 0.12, nk.call(0.0, 0.95 + 0.12 * sin(el * 3.0 + i)) + UP * 0.10, (0.060 + 0.030 * (i % 3)) * ac, 0.0, 1.0, 0.25 * maxf(0.0, sin(el * 2.3 + i * 1.7)), 0.14, el * 9.0, 0.03 * (i % 3)]
		var C := g + Vector3(cos(a), 0, sin(a)) * rr + UP * yk
		return [C, C, g + UP * (yk + 0.05), C, 0.06 * (1.0 - 0.9 * smoothstep(0.3, 0.5, otur)), 0.5, 0.5 + 0.32 * kp, 0.1, 0.0, 0.0, 0.03 * (i % 3), 1.0])
	pj.every(12.0, 0.03, func(_i, _k):
		var h = VFX.canli(kh)
		var x: Node3D = VFX.canli(kc)
		if pj.live(x) and h != null:
			var want: Vector3 = x.global_position + UP * (3.2 + sin(_k * 20.0) * 0.4) - x.face_dir() * 1.0
			h.global_position = h.global_position.lerp(want, 0.2)
			h.look_at(h.global_position + x.face_dir() - UP * 0.12, UP)
			if x.get("hp") != null:
				if float(x.hp) < float(D["hp"]) - 0.5:   # darbe pulların arasında yayılır
					D["dr"] = 1.0
				D["hp"] = float(x.hp)
			if _i % 20 == 0:
				for e in pj.enemies_near(x, x.global_position + x.face_dir() * 2.5, 3.0):
					D["vur"] = 1.0
					_isir(pj, e.global_position + UP * 1.2, x.face_dir(), 2.0)
					e.take_hit(pj.inf(x, "hakuja_shintai", 0.6, {"knock": 10.0, "kind": "heavy"})), func():
		var h = VFX.canli(kh)
		if h != null:
			pj.free_after(0.9, h))
	Sfx.play("roar", c.global_position, 0.6)
	Sfx.play("th_snake", c.global_position, 0.5)


# ------------------------------------------------------------------ 028 Makitsuki
static func makitsuki(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 18.0)
	pj.busy(c, 0.8)
	if tt == null:
		if c is Player:
			Hud.msg("Hedef yok.", Color(0.8, 0.8, 0.8))
		return
	var fit: float = pj._tgt_fit(tt)
	var g: Vector3 = pj.gp(tt.global_position)
	var d: Vector3 = pj.fwd(c, tt)
	Sfx.play("th_snake", g, 0.8)
	Sfx.play("earth", g, 0.9, 0.7)
	var K = LazyFx.g("KuchiFX").al(LazyFx.g("KuchiFX").CAGRI).K
	K.muhur(pj, K.avuc(pj, c), c.facing, 2.6)
	var ark: Vector3 = pj.gp(g + d * 2.6 * fit)   # baş hedefin arkasında doğrulur
	_fiskir(pj, ark, 1.8 * fit, -d)
	pj.st(tt, "bind", 3.2)
	var S := {"sik": 0.0}
	var r := 0.21 * fit
	YS.suru(pj, 1, 3.95, YS.MOR, func(_i: int, el: float) -> Array:
		var P0 := ark - UP * 0.8 * fit
		S["sik"] = maxf(0.0, float(S["sik"]) - 0.055)
		var sk := 1.0 - 0.16 * float(S["sik"]) - 0.10 * smoothstep(0.5, 3.0, el)   # halkalar arasındaki açıklık küçülür
		var rr := (0.34 * fit + r * 0.85) * sk
		var v := d.rotated(UP, 0.7)
		var C := g + v * rr + UP * 0.22 * fit
		var u := 0.0
		if el < 0.16:
			u = 0.28 * YS.cik(el / 0.16)
		else:
			u = lerpf(0.28, 1.0, smoothstep(0.16, 0.50, el))
		var cz := smoothstep(3.05, 3.75, el)   # en üst sargı önce gevşer
		return [P0, P0 + UP * 2.6 * fit * (1.0 - smoothstep(0.16, 0.45, el) * 0.45), g + UP * (0.22 + 1.28 * (0.93 + 0.07 * sk)) * fit, C, r * (1.0 + 0.05 * float(S["sik"])), 0.0, u * (1.0 - cz), 0.75 * (1.0 - smoothstep(0.40, 0.55, el)) + 0.45 * float(S["sik"]), 0.05, el * 5.0, 0.0, 2.05], {"bas": 0, "golge": true})
	var kt := [tt]
	pj.every(3.0, 0.5, func(_i, _k):
		var e = VFX.canli(kt)
		if pj.live(e):
			S["sik"] = 1.0
			e.global_position = Vector3(g.x, e.global_position.y, g.z)
			e.take_hit(pj.inf(c, "makitsuki", 0.2, {"knock": 0.0, "kind": "crush", "pierce_guard": true}))
			Sfx.play("th_flesh", g, 0.6, 0.6)
			Y._toz(pj, g + UP * 0.15, 0.9 * fit, 0.45, UP * 0.2, Y.YER, 0.35))
