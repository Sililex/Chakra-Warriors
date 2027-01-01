class_name MitarashiV2
## Mitarashi (klan 213-219). Oynanış sayıları eskisiyle aynı. Yılan: S eğrisiyle toplanır, saldırıda düz kamaya açılır,
## çene yalnız son yaklaşmada açılır; gölge mürekkep kenarlı, zehir hardal-mor.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const Y = preload("res://scripts/combat/fx/yang_v2.gd")
const J = preload("res://scripts/combat/fx/jugo_v2.gd")
const YL = preload("res://scripts/combat/fx/lib/yilan_v2.gd")
const LG = preload("res://scripts/combat/style_legs.gd")
const UP := Vector3.UP
const PAL := [Color("342E42"), Color("817286"), Color("C7C186")]
const GLG := [Color("0E0B16"), Color("342E42"), Color("5C4E68")]
const ZHR := [Color("3E2550"), Color("8A6A3E"), Color("D9D66A")]
const DER := [Color("7C6E5C"), Color("C2B48E"), Color("EFE7C6")]
const CLK := [Color("5E6878"), Color("C6CEDA"), Color("FFFFFF")]
const HAVA := [Color("8E8494"), Color("D9D2CE"), Color("FFFBEF")]


static func _duz(v: Vector3) -> Vector3:
	var f := Vector3(v.x, 0.0, v.z)
	return f.normalized() if f.length() > 0.01 else Vector3.FORWARD


static func ses(p: Vector3, g := 1.0) -> void:
	Sfx.play("th_snake", p, 1.0, g)


static func yilan(pj, c: Node3D, sag: bool, e: Node3D, i: int, n: int, bos: Vector3, sar := true) -> SleeveSnake:   # yenden çıkan
	var s: SleeveSnake = pj.sleeve_snake(c, sag, e, i, n, bos)
	s.sarma = sar
	s.boya(PAL)
	return s


static func yer_yilani(pj, p0: Vector3, e: Node3D, y0: float, y1: float, tur: float, faz: float, yan := 0.0, kalk := 0.3, r := 0.075) -> SleeveSnake:   # yerdeki gölgeden
	var s = SleeveSnake.new()
	s.anchor = func(): return p0
	s.aim_dir = (_duz(e.global_position - p0) + UP * 0.6)
	s.target = e
	s.free_to = e.global_position + UP
	s.side = yan
	s.lift = kalk
	s.phase = faz
	s.coil_y0 = y0
	s.coil_y1 = y1
	s.coil_turns = tur
	s.radius = r
	pj.get_tree().current_scene.add_child(s)
	s.set_head(pj.snake_head(Color(0.24, 0.26, 0.17), 0.28))
	s.boya(PAL)
	return s


static func geri(s, sn: float) -> void:
	if is_instance_valid(s):
		s.retract(sn)


static func isirik(pj, p: Vector3, s := 1.0, derin := false) -> void:   # iki diş izi + kısa zehir püskülü
	var pal = ZHR if not derin else [Color("2A1640"), Color("6E3E8E"), Color("D9D66A")]
	for q in [-1.0, 1.0]:
		LazyFx.g("IntonV2").ciz(pj, p + Vector3(q * 0.07, 0.16, 0) * s, p + Vector3(q * 0.05, -0.12, 0) * s, 0.16, 0.045 * s, [Color("5E1420"), Color("D9D66A"), Color("FFFBE0")])
	I.sac(pj, I.cached("mtr_damla", func(): return I.boru([Vector3.ZERO, Vector3(0, 0.35, 0), Vector3(0, 0.75, 0), Vector3(0, 1.0, 0)], [0.02, 0.10, 0.19, 0.07], 7)), pal, p, int(8 * s), 3.2, 0.6, 0.09 * s, {"dus": 9.0})


static func zehir(pj, x: Node3D, derin: bool, dur := 1.6) -> void:   # bacaktan yukarı yürüyen damar çizgileri
	var kx := [x]
	var bs = ClanJutsu.body_scale(x)
	var pal = ZHR if not derin else [Color("2A1640"), Color("8E4EB0"), Color("E6C8FF")]
	for q in (5 if derin else 3):
		var yan = -1.0 if q % 2 == 0 else 1.0
		var ust = (1.45 if derin else 0.95) * bs
		var a0 = q * 1.9
		I.serit(pj, dur, 0.030 * bs, pal, func(u: float) -> Array:
			var e = VFX.canli(kx)
			if e == null:
				return []
			var k = smoothstep(0.0, 0.55, u)
			var o = []
			var f: Vector3 = _duz(e.face_dir())
			var r = f.cross(UP)
			for i in 16:
				var s = i / 15.0 * k
				var y = 0.20 * bs + ust * s
				var ge = lerpf(0.11, 0.17, smoothstep(0.35, 0.7, s)) * bs
				var a = a0 + sin(s * 13.0 + q) * 0.35 + s * 0.8
				var m = r * yan * 0.10 * bs * (1.0 - smoothstep(0.35, 0.6, s))
				o.append(e.global_position + m + (f * cos(a) + r * sin(a)) * ge + UP * y)
			return o, {"sa": func(u: float, s: float): return (1.0 - smoothstep(0.75, 1.0, u)) * (0.55 + 0.45 * sin(s * 18.0 - u * 20.0))})


static func zehir_vur(pj, c: Node3D, x: Node3D, id: String, mul: float, dur: float) -> void:
	pj.hit(c, x.global_position + UP * x.height * 0.6, x.radius + 0.6, pj.inf(c, id, mul, {"knock": 1.0, "kind": "light", "burn": dur, "hitstop": 0.03}))


static func iz(pj, c: Node3D, kemik: String, sn: float, en: float, pal: Array, uzat := 0.0, boy_ := 9) -> void:   # uzvun gerçek yolundan iz
	var k = J.kon(pj, c, kemik, sn + 0.1)
	var H = []
	I.serit(pj, sn, en, pal, func(u: float) -> Array:
		if u < 0.75:
			var b: Transform3D = k.call()
			var p = b.origin + b.basis.y.normalized() * uzat
			if H.is_empty() or (H[-1] as Vector3).distance_to(p) > 0.03:
				H.append(p)
		if H.size() > boy_ or (u >= 0.75 and H.size() > 1):
			H.pop_front()
		if H.size() < 3:
			return []
		var o = []
		for i in H.size() - 1:   # ara noktalar: köşesiz yay
			var a: Vector3 = H[maxi(i - 1, 0)]
			var b2: Vector3 = H[mini(i + 2, H.size() - 1)]
			for q in 3:
				o.append((H[i] as Vector3).cubic_interpolate(H[i + 1], a, b2, q / 3.0))
		return o, {"incel": 0.7})


static func vurus(pj, p: Vector3, d: Vector3, s := 1.0, pal := HAVA) -> void:   # kütlesel temas: eşitsiz kısa kama yıldızı
	I.nokta(pj, p, 0.42 * s, pal, 0.02, 0.03, 0.10, {"yildiz": 1.0})
	var x = d.cross(UP).normalized()
	for q in 5:
		var a = q * 1.35 + 0.4
		var v = (x * cos(a) + UP * sin(a)) * [1.0, 0.6, 0.85, 0.5, 0.75][q] - d * 0.25
		LazyFx.g("IntonV2").ciz(pj, p + v * 0.22 * s, p + v * 0.85 * s, 0.14, 0.07 * s, pal)


static func golge(pj, p: Vector3, r: float, dur: float) -> void:
	I.leke(pj, p, r, GLG, 0.14, dur, 0.4)


# ================================================================== 213 Mōjajūrin
static func mojajurin(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 14.0)
	pj.busy(c, 1.9)
	var id = "mojajurin"
	var d = pj._face(c, tt)
	var cw = weakref(c)
	var tw = weakref(tt) if tt else null
	var geriR = {"RightUpperArm": Vector3(-0.55, -0.55, -0.40), "RightLowerArm": Vector3(-0.35, 0.10, 0.90)}
	var geriL = {"LeftUpperArm": Vector3(0.55, -0.55, -0.40), "LeftLowerArm": Vector3(0.35, 0.10, 0.90)}
	var ilR = {"RightUpperArm": Vector3(-0.18, 0.02, 1.0), "RightLowerArm": Vector3(-0.05, 0.08, 1.0)}
	var ilL = {"LeftUpperArm": Vector3(0.18, -0.08, 1.0), "LeftLowerArm": Vector3(0.05, 0.02, 1.0)}
	var acR = {"RightUpperArm": Vector3(-0.30, 0.10, 0.95), "RightLowerArm": Vector3(-0.10, 0.22, 0.97)}
	var acL = {"LeftUpperArm": Vector3(0.30, 0.10, 0.95), "LeftLowerArm": Vector3(0.10, 0.22, 0.97)}
	var usR = {"RightUpperArm": Vector3(-0.35, 0.80, 0.45), "RightLowerArm": Vector3(-0.15, 0.95, 0.25)}
	var usL = {"LeftUpperArm": Vector3(0.35, 0.80, 0.45), "LeftLowerArm": Vector3(0.15, 0.95, 0.25)}
	J.poz(pj, c, 1.95, 1.72, [J.K(0.0, 0.2, 0, 0, J.G_R, J.G_L, LG.FIGHT), J.K(0.10, 0.45, 0, -8, geriR, geriL, LG.SHIFT), J.K(0.26, 0.35, 0, 14, ilR, ilL, LG.STEPIN), J.K(0.40, 0.75, 0, -14, acR, acL, LG.LOW), J.K(1.12, 0.70, 0, -16, acR, acL, LG.LOW), J.K(1.26, 0.15, 0, -10, usR, usL, LG.FIGHT), J.K(1.48, 0.50, -18, -8, geriR, geriL, LG.SHIFT), J.K(1.66, 0.40, 10, 20, ilR, ilL, LG.STEPIN), J.K(1.95, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var right = pj.fore_hand(c)
	var Y_ = []
	for k in 2:
		var s = yilan(pj, c, right if k == 0 else not right, tt, k, 2, d * 12.0)
		s.gez = 0.55   # başlar birbirinden bağımsız bakar
		Y_.append(s)
	ses(c.global_position)
	Sfx.play("whoosh", c.global_position, 0.7)
	var tut = {"ok": false}
	Y_[0].extend(0.3, func():
		var cc = cw.get_ref()
		var x = tw.get_ref() if tw else null
		if cc == null or x == null or not pj.live(cc) or not pj.live(x):
			return
		tut["ok"] = true
		pj.st(x, "bind", 1.4)
		zehir_vur(pj, cc, x, id, 0.35, 3.0)
		if is_instance_valid(x):
			isirik(pj, x.global_position + UP * 1.1, 0.8)
		for s in Y_:   # kavrayışta gövde gerilir
			if is_instance_valid(s):
				s.gergin = 1.0
				s.gez = 0.0)
	Y_[1].extend(0.34)
	pj.after(0.35, func():
		if tw != null:
			var kx := [tw.get_ref()]
			for q in 2:   # savrulan bedenin gerçek yolundan iki hava izi
				var H = []
				I.serit(pj, 1.0, 0.22 - 0.10 * q, HAVA, func(u: float) -> Array:
					var x = VFX.canli(kx)
					if x == null or not tut["ok"]:
						return []
					if u < 0.85:
						H.append(x.global_position + UP * (1.35 - 0.7 * q))
					if H.size() > 9 or (u >= 0.85 and H.size() > 1):
						H.pop_front()
					return H.duplicate() if H.size() > 2 else [])
		pj.every(0.85, 0.03, func(i, k):   # rakibi çevresinde savurur
			var cc = cw.get_ref()
			var x = tw.get_ref() if tw else null
			if cc == null or x == null or not pj.live(cc) or not pj.live(x) or not tut["ok"]:
				return
			var a = atan2(d.z, d.x) + k * TAU * 2.0
			var r = 3.2
			x.global_position = cc.global_position + Vector3(cos(a) * r, 1.2 + sin(k * PI) * 1.2, sin(a) * r)
			if x is CharacterBody3D:
				x.velocity = Vector3.ZERO
			if cc.get("model"):
				cc.model.rotation.y = -(a - atan2(d.z, d.x))
			if i % 4 == 0:   # altından geçtiği yerde sürüklenen toz
				var g = pj.gp(x.global_position)
				var ty = Vector3(-sin(a), 0.12, cos(a))
				Y._toz(pj, g + UP * 0.2, 0.9, 0.6, ty * 1.6, Y.YER, 0.5)))
	pj.after(1.25, func():   # bırakır: havaya
		var cc = cw.get_ref()
		var x = tw.get_ref() if tw else null
		if cc != null and cc.get("model"):
			cc.model.rotation.y = 0.0
		for s in Y_:
			geri(s, 0.2)
		if cc == null or x == null or not pj.live(cc) or not pj.live(x) or not tut["ok"]:
			return
		if "statuses" in x:
			x.statuses.erase("bind")
		x.take_hit(pj.inf(cc, id, 0.6, {"knock": 0.0, "launch": 12.0, "kind": "heavy", "hitstop": 0.05}))
		var kx := [x]
		for q in 3:
			var of = Vector3(cos(q * 2.1), 0, sin(q * 2.1)) * 0.35
			var H = []
			I.serit(pj, 0.45, 0.07, HAVA, func(u: float) -> Array:
				var e = VFX.canli(kx)
				if e != null and u < 0.7:
					H.append(e.global_position + UP * 0.4 + of)
				if H.size() > 8 or (u >= 0.7 and H.size() > 1):
					H.pop_front()
				return H.duplicate() if H.size() > 2 else []))
	pj.after(1.55, func():   # yılanlarla vurup uzaklaştırır
		var cc = cw.get_ref()
		var x = tw.get_ref() if tw else null
		if cc == null or not pj.live(cc):
			return
		if x != null and pj.live(x):
			pj._face(cc, x)
		var fd: Vector3 = cc.face_dir()
		for k in 4:
			var s = yilan(pj, cc, k % 2 == 0, x if x != null and pj.live(x) else null, k, 4, fd * 10.0, false)
			s.extend(0.16)
			pj.after(0.45, func(): geri(s, 0.2))
		ses(cc.global_position, 1.1)
		pj.after(0.17, func():
			var c2 = cw.get_ref()
			var x2 = tw.get_ref() if tw else null
			if c2 == null or x2 == null or not pj.live(c2) or not pj.live(x2):
				return
			for k in 4:
				isirik(pj, x2.global_position + UP * (0.7 + 0.22 * k) + fd.cross(UP) * 0.14 * (k - 1.5), 0.8)
			vurus(pj, x2.global_position + UP * 1.0 - fd * 0.3, fd, 1.2, PAL)
			Sfx.play("bite", x2.global_position, 0.9)
			x2.take_hit(pj.inf(c2, id, 1.6, {"knock": 22.0, "launch": 3.0, "kind": "heavy", "hitstop": 0.1, "poison": 3.0, "dir": fd}))))


# ================================================================== 214 Konoha Kanransha
static func konoha_kanransha(pj, c: Node3D, t: Node3D) -> void:
	const ID := "konoha_kanransha"
	var tt = pj.tg(c, t, 6.0)
	pj.busy(c, 1.65)
	pj._jump_at(c, tt, 0.0, 11.0 if tt and tt.global_position.distance_to(c.global_position) > 2.0 else 1.0)
	var cw = weakref(c)
	var tw = weakref(tt) if tt else null
	pj._kick_pose(c, 0.25)
	iz(pj, c, "RightFoot", 0.34, 0.26, PAL, 0.05, 12)
	pj.after(0.14, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		Sfx.play("punch", cc.global_position, 1.0)
		Sfx.play("whoosh", cc.global_position, 1.1)
		var f: Vector3 = _duz(cc.face_dir())
		var kc := [cc]
		# ilk tekmenin yukarı süpüren yayı
		LazyFx.g("IntonV2").yay(pj, 0.24, 0.20, PAL, func():
			var q = VFX.canli(kc)
			return q.global_position + UP * 0.9 if q != null else Vector3.ZERO, f, UP, func(u: float): return [1.35, -1.3 + 1.2 * minf(1.0, u * 2.4), -1.0 + 2.1 * minf(1.0, u * 2.4), 1.0 - smoothstep(0.55, 1.0, u)])
		var hs = pj.hit(cc, cc.global_position + UP * 1.0 + cc.face_dir() * 1.1, 2.0, pj.inf(cc, ID, 0.45, {"knock": 0.0, "launch": 9.0, "kind": "heavy", "hitstop": 0.05}))
		if hs.size() > 0:
			vurus(pj, hs[0].global_position + UP * 0.9, f, 0.9))
	pj.after(0.38, func():   # ikinci tekme: yayı ilkinin üstünden sürer, kalça havada döner
		var cc = cw.get_ref()
		var x = tw.get_ref() if tw else null
		if cc == null or not pj.live(cc):
			return
		if cc is CharacterBody3D:
			cc.velocity = UP * 9.0
		pj._kick_pose(cc, 0.25)
		iz(pj, cc, "RightFoot", 0.34, 0.30, PAL, 0.05, 12)
		if cc.get("model"):
			var m = cc.model
			var w = m.create_tween()
			w.tween_property(m, "rotation:y", m.rotation.y - TAU, 0.24)
			w.tween_callback(func(): m.rotation.y = 0.0)
		var f: Vector3 = _duz(cc.face_dir())
		var r = f.cross(UP)
		var kc := [cc]
		LazyFx.g("IntonV2").yay(pj, 0.30, 0.26, PAL, func():
			var q = VFX.canli(kc)
			return q.global_position + UP * 1.35 if q != null else Vector3.ZERO, f, (UP * 0.85 + r * 0.5).normalized(), func(u: float): return [1.65, -0.5 + 1.6 * minf(1.0, u * 2.2), 0.1 + 3.4 * minf(1.0, u * 2.2), 1.0 - smoothstep(0.55, 1.0, u)])
		if x != null and pj.live(x):
			Sfx.play("punch", x.global_position, 1.1)
			vurus(pj, x.global_position + UP * 0.9, f, 1.15)
			x.take_hit(pj.inf(cc, ID, 0.45, {"knock": 0.0, "launch": 12.0, "kind": "heavy", "hitstop": 0.05})))
	var ride = {"on": false, "iz": false}
	pj.after(0.62, func():   # omuzlarına atlar
		var cc = cw.get_ref()
		var x = tw.get_ref() if tw else null
		if cc == null or x == null or not pj.live(cc) or not pj.live(x):
			return
		ride["on"] = true
		pj.st(x, "bind", 1.0)
		pj.anim(cc, "crouch", 1.4))
	pj.after(0.64, func(): pj.every(0.6, 0.03, func(_i, k):   # taklalarla yere çakar: ikisi birlikte döner, alçalır
		var cc = cw.get_ref()
		var x = tw.get_ref() if tw else null
		if cc == null or x == null or not pj.live(cc) or not pj.live(x) or not ride["on"]:
			return
		var g: Vector3 = pj.gp(x.global_position)
		var h = lerpf(4.5, 0.6, k)
		x.global_position = Vector3(x.global_position.x, g.y + h, x.global_position.z)
		cc.global_position = x.global_position + UP * (float(x.height) if "height" in x else 1.7) * 0.85
		for n in [cc, x]:
			if n is CharacterBody3D:
				n.velocity = Vector3.ZERO
		if x.get("model"):
			x.model.rotation.x = k * TAU * 2.0
		if cc.get("model"):
			cc.model.rotation.x = k * TAU * 2.0
		if not ride["iz"]:   # dönen çiftin baş ve ayak uçları iki ayrı yay çizer
			ride["iz"] = true
			var kx := [x]
			var f: Vector3 = _duz(cc.face_dir())
			for q in 2:
				LazyFx.g("IntonV2").yay(pj, 0.60, 0.24 - 0.09 * q, PAL if q == 0 else HAVA, func():
					var e = VFX.canli(kx)
					return e.global_position + UP * 1.4 if e != null else Vector3.ZERO, f, UP, func(u: float):
						var a = -u * TAU * 2.0 + PI * q + 0.5
						return [1.75 - 0.35 * q, a, a + 1.7 - 0.4 * q, smoothstep(0.0, 0.1, u) * (1.0 - smoothstep(0.88, 1.0, u))])
		, func():
		var cc = cw.get_ref()
		var x = tw.get_ref() if tw else null
		ride["on"] = false
		for n in [cc, x]:
			if n != null and is_instance_valid(n) and n.get("model"):
				n.model.rotation.x = 0.0
		if cc == null or not pj.live(cc):
			return
		if x != null and pj.live(x):
			var at: Vector3 = pj.gp(x.global_position)
			cc.global_position = at - cc.face_dir() * 1.3   # üstünden iner
			J.catlak(pj, at, 3.0, 4.0, 0.0)
			Y._tas(pj, at, 13, 7.5, 0.16)
			for q in 8:
				var a = q * TAU / 8.0
				Y._toz(pj, at + UP * 0.2, 1.25, 0.8, Vector3(cos(a), 0.12, sin(a)) * 2.8, Y.YER, 0.65)
			vurus(pj, at + UP * 0.5, _duz(cc.face_dir()), 1.7)
			I.sac(pj, I.yaprak_mesh(), [Color("3A4A2C"), Color("7E8E4A"), Color("C7C186")], at + UP * 0.3, 14, 4.5, 1.3, 0.14, {"dus": 2.5, "yon": UP * 0.7, "r": 0.8})
			pj.shake(0.8)
			Sfx.play("boom", at, 1.0)
			x.take_hit(pj.inf(cc, ID, 2.2, {"knock": 2.0, "launch": 0.0, "kind": "heavy", "stun": 1.2, "hitstop": 0.12}))))


# ================================================================== 215 Jarangeki
static func kunai_tut(pj, c: Node3D, dur: float, ters := false) -> void:   # oyunun kendi kunaisi elde
	var ba = pj.bone_attach(c, "RightHand")
	if ba == null:
		return
	var n: Node3D = (load("res://assets/weapons_bl/kunai.glb") as PackedScene).instantiate()
	ba.add_child(n)
	n.position = Vector3(0, 0.075, 0.02)
	n.rotation = Vector3(PI if ters else 0.0, 0, 0)
	pj.free_after(dur, ba)


static func jarangeki(pj, c: Node3D, t: Node3D) -> void:
	const ID := "jarangeki"
	var tt = pj.tg(c, t, 7.0)
	pj.busy(c, 1.6)
	pj._jump_at(c, tt, 0.0, 12.0 if tt and tt.global_position.distance_to(c.global_position) > 2.0 else 1.0)
	kunai_tut(pj, c, 1.05)
	var cw = weakref(c)
	var tw = weakref(tt) if tt else null
	var seq = [["slash_a", 0.1, 0.3], ["slash_b", 0.26, 0.3], ["knee", 0.46, 0.45], ["slash_a", 0.7, 0.3], ["slash_c", 0.86, 0.5]]
	for k in seq.size():
		pj.after(float(seq[k][1]), func():
			var cc = cw.get_ref()
			if cc == null or not pj.live(cc):
				return
			var x = tw.get_ref() if tw else null
			var f: Vector3 = pj._face(cc, x) if x != null and pj.live(x) else cc.face_dir()
			if x != null and pj.live(x) and cc is CharacterBody3D:
				cc.velocity = f * clampf((cc.global_position.distance_to(x.global_position) - 1.2) / 0.12, 0.0, 14.0)
			var knee = String(seq[k][0]) == "knee"
			var r = _duz(f).cross(UP)
			if knee:   # çift diz: sıçrayıp iki dizle
				if cc is CharacterBody3D:
					cc.velocity += UP * 6.0
				pj.anim(cc, "crouch", 2.2)
				for q in ["RightLowerLeg", "LeftLowerLeg"]:
					iz(pj, cc, q, 0.30, 0.15, HAVA, 0.0, 9)
				Sfx.play("punch", cc.global_position, 0.95)
			else:
				pj.anim(cc, String(seq[k][0]), 2.6)
				var sg = 1.0 if k % 2 == 0 else -1.0
				var m: Vector3 = cc.global_position + UP * 1.15 + f * 1.0
				var eg = [0.35, -0.25, 0.0, 0.55, -0.1][k]
				LazyFx.g("IntonV2").ciz(pj, m - r * 0.85 * sg + UP * eg, m + r * 0.85 * sg - UP * eg, 0.17, 0.085, CLK, 0.30)
				# kesiklerin arasından yılan başı çıkar, bıçakla aynı anda çekilir
				var s = yilan(pj, cc, false, null, k, 5, f * (1.75 + 0.15 * k) + r * sg * 0.45 + UP * (0.15 - 0.12 * k), false)
				s.radius = 0.055
				s.aga(0.8)
				s.extend(0.07)
				pj.after(0.10, func(): geri(s, 0.08))
				ses(cc.global_position, 0.5)
				Sfx.play("slash", cc.global_position, 1.2 + k * 0.05)
			var hs = pj.hit(cc, cc.global_position + UP * (1.3 if knee else 1.1) + f * 1.1, 2.0, pj.inf(cc, ID, float(seq[k][2]), {"knock": 1.5, "launch": 3.0 if knee else 0.0, "kind": "light", "bleed": 0.0 if knee else 2.0, "hitstop": 0.04}))
			if hs.size() > 0:
				var hp = hs[0].global_position + UP * (1.2 if knee else 1.0)
				if knee:
					vurus(pj, hp - f * 0.2, _duz(f), 1.0)
				else:
					I.sac(pj, I.kiymik_mesh(), CLK, hp - f * 0.2, 5, 3.0, 0.25, 0.05, {"yon": -f * 0.5 + UP * 0.3, "dus": 8.0}))
	pj.after(1.08, func():   # iki bilekten yılanlar
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var x = tw.get_ref() if tw else null
		var fd: Vector3 = cc.face_dir()
		var ilR = {"RightUpperArm": Vector3(-0.15, -0.02, 1.0), "RightLowerArm": Vector3(-0.02, 0.05, 1.0)}
		var ilL = {"LeftUpperArm": Vector3(0.15, -0.02, 1.0), "LeftLowerArm": Vector3(0.02, 0.05, 1.0)}
		J.poz(pj, cc, 0.55, 0.12, [J.K(0.0, 0.4, 0, -10, J.G_R, J.G_L, LG.SHIFT), J.K(0.08, 0.40, 0, 22, ilR, ilL, LG.STEPIN), J.K(0.36, 0.40, 0, 18, ilR, ilL, LG.STEPIN), J.K(0.55, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
		for k in 6:
			var s = yilan(pj, cc, k % 2 == 0, x if x != null and pj.live(x) else null, k, 6, fd * 9.0, false)
			s.radius = 0.062
			s.extend(0.18 + 0.01 * k)
			pj.after(0.40, func(): geri(s, 0.18))
		ses(cc.global_position, 1.0)
		Sfx.play("whoosh", cc.global_position, 0.7)
		pj.after(0.22, func():
			var c2 = cw.get_ref()
			var x2 = tw.get_ref() if tw else null
			if c2 == null or x2 == null or not pj.live(c2) or not pj.live(x2):
				return
			Sfx.play("bite", x2.global_position, 0.8)
			var at = x2.global_position + UP * x2.height * 0.6
			pj.hit(c2, at, x2.radius + 0.6, pj.inf(c2, ID, 1.5, {"knock": 1.0, "kind": "light", "burn": 5.0, "hitstop": 0.03}))   # zehir
			if not is_instance_valid(x2):
				return
			for k in 3:
				isirik(pj, x2.global_position + UP * (0.75 + 0.3 * k) - fd * 0.2, 0.9)
			zehir(pj, x2, false)
			x2.take_hit(pj.inf(c2, ID, 0.6, {"knock": 14.0, "launch": 2.0, "kind": "heavy", "hitstop": 0.08, "dir": fd}))))


# ================================================================== 216 Senei Dokuga
static func senei_dokuga(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.8)
	var id = "senei_dokuga"
	var tt = pj.tg(c, t, 12.0)
	var d = pj._face(c, tt)
	var ds = _duz(d)
	var r = ds.cross(UP)
	var asR = {"RightUpperArm": Vector3(-0.30, -0.72, 0.60), "RightLowerArm": Vector3(-0.10, -0.45, 0.88)}
	var asL = {"LeftUpperArm": Vector3(0.30, -0.72, 0.60), "LeftLowerArm": Vector3(0.10, -0.45, 0.88)}
	J.poz(pj, c, 0.85, 0.24, [J.K(0.0, 0.2, 0, 0, J.G_R, J.G_L, LG.FIGHT), J.K(0.10, 0.75, 0, 30, J.G_R, J.G_L, LG.LOW), J.K(0.22, 0.80, 0, 38, asR, asL, LG.LOW), J.K(0.60, 0.7, 0, 32, asR, asL, LG.LOW), J.K(0.85, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var cw = weakref(c)
	var tw = weakref(tt) if tt else null
	golge(pj, pj.gp(c.global_position + ds * 0.25), 1.15, 0.9)
	for k in 2:   # gölgenin iki kenarından çıkıp karşı bacağa çapraz sıçrar
		var yan = -1.0 if k == 0 else 1.0
		var p0 = pj.gp(c.global_position + ds * 0.7 + r * yan * 0.75) - UP * 0.04
		if tt != null and pj.live(tt):
			var s = yer_yilani(pj, p0, tt, 0.10, 0.24, 0.55, 0.0, -yan * 0.55, 0.25)
			s.bitis = -r * yan * 0.16   # ötekinin yanındaki bacak
			s.extend(0.22)
			pj.after(0.75, func(): geri(s, 0.25))
		else:
			var s = yilan(pj, c, k == 0, null, k, 2, d * 8.0)
			s.anchor = func(): return p0
			s.free_to = pj.gp(c.global_position + ds * 8.0 - r * yan * 0.6) + UP * 0.4
			s.extend(0.22)
			pj.after(0.75, func(): geri(s, 0.25))
	ses(c.global_position)
	Sfx.play("th_shadow", c.global_position, 0.9, 0.7)
	pj.after(0.25, func():
		var cc = cw.get_ref()
		var x = tw.get_ref() if tw else null
		if cc == null or x == null or not pj.live(cc) or not pj.live(x):
			return
		var deep = x.has_meta("anko_poison_until") and float(x.get_meta("anko_poison_until")) > Game.now()
		Sfx.play("bite", x.global_position, 0.9)
		var bs = ClanJutsu.body_scale(x)
		for yan in [-1.0, 1.0]:
			isirik(pj, x.global_position + UP * 0.35 * bs + r * yan * 0.12 * bs - ds * 0.12, 0.9 if not deep else 1.3, deep)
		zehir(pj, x, deep)
		zehir_vur(pj, cc, x, id, 1.0 if not deep else 1.8, 6.0)
		x.set_meta("anko_poison_until", Game.now() + 6.0)
		pj.st(x, "slow", 3.0)
		x.take_hit(pj.inf(cc, id, 0.7 if not deep else 1.2, {"knock": 2.0, "kind": "heavy", "hitstop": 0.06})))


# ================================================================== 217 Kushi Kunai
static func kushi_kunai(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.6)
	var id = "kushi_kunai"
	var tt = pj.tg(c, t, 26.0)
	pj._face(c, tt)
	var ku = {"RightUpperArm": Vector3(-0.55, 0.45, -0.35), "RightLowerArm": Vector3(0.10, 0.92, 0.10)}
	var at_ = {"RightUpperArm": Vector3(-0.05, 0.10, 1.0), "RightLowerArm": Vector3(0.10, -0.12, 1.0)}
	var on = {"LeftUpperArm": Vector3(0.20, -0.15, 0.95), "LeftLowerArm": Vector3(0.0, 0.10, 1.0)}
	J.poz(pj, c, 0.62, 0.07, [J.K(0.0, 0.3, -34, -8, ku, on, LG.SHIFT), J.K(0.05, 0.40, 30, 18, at_, J.G_L, LG.STEPIN), J.K(0.24, 0.40, 38, 24, at_, J.G_L, LG.STEPIN), J.K(0.62, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var cw = weakref(c)
	var hat = {"d": Vector3.ZERO, "p": Vector3.ZERO, "h": null}
	var sahne: PackedScene = load("res://assets/weapons_bl/kunai.glb")
	for k in 3:
		pj.after(0.05 + k * 0.07, func():
			var cc = cw.get_ref()
			if cc == null or not pj.live(cc):
				return
			var from: Vector3 = pj.hand_pos(cc)
			var kn = Node3D.new()
			var m: Node3D = sahne.instantiate()
			kn.add_child(m)
			m.rotation.y = PI   # uç ileri (-Z)
			m.scale = Vector3.ONE * 1.25
			var dv: Vector3 = pj.aim_at(cc, tt, from)
			var pr = pj.shot(cc, from, dv, 48.0, kn, pj.inf(cc, id, 0.45, {"knock": 1.0, "kind": "light", "bleed": 2.0, "hitstop": 0.03}), tt, false, 1.0, func(p, h):
				I.sac(pj, I.kiymik_mesh(), CLK, p, 5, 3.4, 0.25, 0.05, {"yon": -dv, "dus": 8.0})
				Sfx.play("clink", p, 1.2 + 0.15 * k, 0.6)
				if h == null or not is_instance_valid(h) or not pj.live(h):
					return
				if k == 0:
					pj.st(h, "bind", 0.9)   # ilki çiviler
					hat["d"] = dv
					hat["p"] = h.to_local(h.global_position + UP * 1.05 * ClanJutsu.body_scale(h) - _duz(dv) * 0.18)
					hat["h"] = weakref(h)
					J.catlak(pj, pj.gp(h.global_position), 0.8, 0.9, 0.0)
				# şiş gibi dizilme: her uç bir öncekinin halkasına hizalı saplanır
				if hat["h"] != null and hat["h"].get_ref() == h:
					var s: Node3D = sahne.instantiate()
					h.add_child(s)
					var dd: Vector3 = hat["d"]
					s.global_transform = Transform3D(Basis.looking_at(-dd, UP) * Basis.from_scale(Vector3.ONE * 1.25), h.to_global(hat["p"]) - dd * (0.02 + 0.30 * k))
					var w = s.create_tween()
					w.tween_property(s, "global_position", s.global_position + dd * 0.05, 0.03)
					w.tween_property(s, "global_position", s.global_position, 0.08)
					pj.free_after(1.6 - 0.07 * k, s))
			pr.radius = 0.3
			var kk := [kn]
			var H = []
			I.serit(pj, 0.55, 0.030, CLK, func(u: float) -> Array:   # üçünü aynı hatta bağlayan ince çelik iz
				var q = VFX.canli(kk)
				if q != null and q.is_inside_tree():
					H.append(q.global_position + q.global_basis.z * 0.2)
				elif H.size() > 1:
					H.pop_front()
				if H.size() > 5:
					H.pop_front()
				return H.duplicate() if H.size() > 1 and u < 0.95 else []))
	Sfx.play("throw_kunai", c.global_position, 1.0)


# ================================================================== 218 Jakage Shibari
static func jakage_shibari(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.8)
	var id = "jakage_shibari"
	var tt = pj.tg(c, t, 16.0)
	pj._face(c, tt)
	pj._yama_seal(c)
	if tt == null:
		return
	var cw = weakref(c)
	var tw = weakref(tt)
	var at: Vector3 = pj.gp(tt.global_position)
	var bs = ClanJutsu.body_scale(tt)
	golge(pj, at, 1.55 * bs, 2.7)
	for k in 4:   # taban gölgesinin dört köşesi
		var a = k * TAU / 4.0 + 0.785
		var o = Vector3(cos(a), 0, sin(a))
		var p0: Vector3 = pj.gp(at + o * 1.45 * bs) - UP * 0.05
		golge(pj, p0 + UP * 0.05, 0.42, 2.7)
		var baldir = k < 2
		var s = yer_yilani(pj, p0, tt, 0.10 + 0.10 * k if baldir else 0.42 + 0.12 * (k - 2), 0.22 + 0.10 * k if baldir else 0.52 + 0.12 * (k - 2), 2.0 if baldir else 1.5, k * 1.3, (k - 1.5) * 0.15, 0.55, 0.065 * bs)
		s.extend(0.3 + k * 0.05)
		pj.after(0.55, func():   # düğüm sıkışır
			if is_instance_valid(s):
				s.create_tween().tween_property(s, "sikma", 1.0, 0.12).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT))
		pj.after(2.4, func(): geri(s, 0.3))
	ses(at, 1.1)
	Sfx.play("th_shadow", at, 0.7)
	pj.after(0.4, func():
		var cc = cw.get_ref()
		var x = tw.get_ref()
		if cc == null or x == null or not pj.live(cc) or not pj.live(x):
			return
		pj.st(x, "bind", 2.0)
		zehir_vur(pj, cc, x, id, 0.8, 4.0)
		if not is_instance_valid(x):
			return
		isirik(pj, x.global_position + UP * 0.45 * bs, 1.0)
		zehir(pj, x, false, 1.8)
		x.take_hit(pj.inf(cc, id, 0.6, {"knock": 0.0, "kind": "heavy", "hitstop": 0.05})))
	pj.after(2.3, func():
		var cc = cw.get_ref()
		var x = tw.get_ref()
		if cc != null and x != null and pj.live(cc) and pj.live(x):
			Sfx.play("bite", x.global_position, 0.8)
			ses(x.global_position, 0.8)
			for q in 3:
				isirik(pj, x.global_position + UP * (0.35 + 0.4 * q) * bs, 1.1, true)
			zehir(pj, x, true, 1.3)
			x.take_hit(pj.inf(cc, id, 0.9, {"knock": 4.0, "launch": 2.0, "kind": "heavy", "hitstop": 0.08})))


# ================================================================== 219 Hebi Nukegara
const KABUK_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque, shadows_disabled;
""" + I.RENK + """
instance uniform float ac = 0.0;
instance uniform float cok = 0.0;
instance uniform float fade = 1.0;
instance uniform vec3 taban = vec3(0.0);
instance uniform vec3 sag = vec3(1.0, 0.0, 0.0);
varying vec3 lp;
varying vec3 wn;
""" + I.GUR + """
void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 p = w - taban;
	lp = p;
	wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	float x = dot(p, sag);
	// omuz dikişi iki yana sarkarak açılır
	float ust = smoothstep(0.75, 1.40, p.y);
	p += sag * sign(x - 0.10) * ac * ust * 0.12;
	p.y -= ac * ust * 0.05;
	// boş kılıf dizlere doğru büzülerek iner
	float n = ivn(vec3(p.x * 7.0, p.y * 9.0, p.z * 7.0));
	float yd = 0.42;
	if (p.y > yd) {
		float h = p.y - yd;
		p.y = yd + h * (1.0 - cok * 0.86);
		p += wn * cok * (0.05 + 0.10 * sin(h * 26.0) * 0.6 + 0.05 * n);
	}
	p.y *= 1.0 - 0.30 * cok * smoothstep(0.0, 0.42, p.y);
	p.xz += (n - 0.5) * 0.03 * (1.0 + cok * 2.0);
	VERTEX = (inverse(MODEL_MATRIX) * vec4(p + taban, 1.0)).xyz;
}
void fragment() {
	float x = dot(lp, sag);
	float dk = x - 0.10 - 0.04 * sin(lp.y * 17.0) - 0.02 * sin(lp.y * 41.0);
	float uz = ac * 0.095 * smoothstep(0.85, 1.35, lp.y);   // sağ omuzdan bele inen yırtık
	if (abs(dk) < uz) { discard; }
	float fa = ivn(lp * 5.0);
	if (fa > fade * 1.2) { discard; }
	vec2 g = vec2(lp.y * 24.0, atan(lp.z, lp.x) * 7.0);
	g.y += mod(floor(g.x), 2.0) * 0.5;
	vec2 f = fract(g) - 0.5;
	float pul = smoothstep(0.62, 0.40, abs(f.x) + abs(f.y) * 0.8);
	vec3 w = wn * (FRONT_FACING ? 1.0 : -1.0);
	float is = clamp(w.y * 0.45 + 0.5 + dot(w, normalize(vec3(0.6, 0.0, 0.5))) * 0.25, 0.0, 1.0);
	float t = is * 0.7 + pul * 0.28 + (ivn(lp * 3.0) - 0.5) * 0.4;
	vec3 col = mix(c0, c1, smoothstep(0.22, 0.45, t));
	col = mix(col, c2, smoothstep(0.68, 0.92, t));
	col = mix(col, c2 * 1.05, smoothstep(uz + 0.030, uz + 0.008, abs(dk)) * step(0.01, uz));
	if (!FRONT_FACING) { col = mix(c0 * 0.42, col * 0.85, smoothstep(0.10, 0.22, abs(dk))); }   // yırtıktan içi boş görünür
	ALBEDO = col;
}
"""


static func hebi_nukegara(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 14.0)
	pj.busy(c, 0.9)
	var id = "hebi_nukegara"
	var p0: Vector3 = c.global_position
	# eski deri: o anki pozun içi boş kabuğu
	var kab = I.kopya(pj, c, DER, {})
	var km = Y._mal(KABUK_SH, "mtr_kabuk", DER)
	for e in kab.get_children():
		if e is MeshInstance3D:
			e.material_override = km
	I.kop(kab, "taban", p0)
	I.kop(kab, "sag", _duz(c.face_dir()).cross(UP))
	I.kop_git(kab, "ac", 0.0, 1.0, 0.22)
	var shell = pj.decoy(c, p0, 3.0)
	var kk := [kab]
	var bitir = func():
		var k = VFX.canli(kk)
		if k == null or k.has_meta("coktu"):
			return
		k.set_meta("coktu", true)
		I.kop_git(k, "cok", 0.0, 1.0, 0.55)
		I.kop_git(k, "fade", 1.0, 0.0, 0.8, 1.2)
		I.sil(k, 2.1)
		I.sac(pj, I.kiymik_mesh(), DER, p0 + UP * 1.0, 9, 1.4, 1.0, 0.08, {"dus": 3.0, "r": 0.35})
		Sfx.play("th_paper", p0, 0.8, 0.7)
	if shell:
		var sm = shell.get("model")
		if sm and is_instance_valid(sm):
			sm.visible = false
		shell.set_meta("no_smoke", true)
		shell.set_physics_process(false)   # boş deri yürümez, vuruncaya / süresi dolana dek durur
		pj.after(3.0, func():
			if is_instance_valid(shell):
				shell.vanish())
		shell.tree_exiting.connect(func(): bitir.call_deferred())
	pj.after(2.95, func(): bitir.call())
	Sfx.play("th_flesh", p0, 1.2, 0.6)
	I.sac(pj, I.kiymik_mesh(), DER, p0 + UP * 1.35, 7, 1.6, 0.9, 0.06, {"dus": 4.0, "r": 0.2})
	if tt == null:
		return
	var back: Vector3 = tt.global_position - p0
	back.y = 0
	back = back.normalized()
	var p1: Vector3 = pj.gp(tt.global_position + back * 1.4)
	var sd = back.cross(UP).normalized()
	var N = 5
	for k in N:   # yerin altından kıvrılarak kayış: toprak sırtı S çizer
		var a = p0.lerp(p1, float(k) / N) + sd * sin(float(k) / N * 9.0) * 0.45
		var b = p0.lerp(p1, float(k + 1) / N) + sd * sin(float(k + 1) / N * 9.0) * 0.45
		pj.after(k * 0.02, func(): LazyFx.g("InuzukaV2").oluk(pj, pj.gp(a), pj.gp(b), 0.34, 0.05, 1.4, 0.14))
	c.global_position = p1
	if c is CharacterBody3D:
		c.velocity = Vector3.ZERO
	pj._face(c, tt)
	J.catlak(pj, p1, 0.9, 1.4, 0.0)
	Y._tas(pj, p1, 9, 5.0, 0.13)
	for q in 5:
		var a = q * TAU / 5.0
		Y._toz(pj, p1 + UP * 0.15, 0.8, 0.6, Vector3(cos(a), 0.3, sin(a)) * 1.4, Y.YER, 0.55)
	var it = {"RightUpperArm": Vector3(-0.10, 0.0, 1.0), "RightLowerArm": Vector3(0.0, 0.10, 1.0)}
	J.poz(pj, c, 0.75, 0.2, [J.K(0.0, 1.0, -20, 40, J.G_R, J.G_L, LG.LOW), J.K(0.10, 0.7, -30, 10, J.G_R, J.G_L, LG.LOW), J.K(0.20, 0.35, 32, 14, it, J.C_L, LG.STEPIN), J.K(0.45, 0.35, 28, 10, it, J.C_L, LG.STEPIN), J.K(0.75, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var cw = weakref(c)
	var tw = weakref(tt)
	pj.after(0.15, func():
		var cc = cw.get_ref()
		var x = tw.get_ref()
		if cc == null or x == null or not pj.live(cc) or not pj.live(x):
			return
		var s = yilan(pj, cc, true, x, 0, 1, cc.face_dir() * 4.0)
		s.extend(0.15)
		pj.after(0.5, func(): geri(s, 0.2))
		ses(cc.global_position)
		Sfx.play("bite", x.global_position, 0.9)
		isirik(pj, x.global_position + UP * 1.35 * ClanJutsu.body_scale(x) + back * 0.15, 1.1)
		zehir_vur(pj, cc, x, id, 1.0, 4.0)
		if is_instance_valid(x):
			zehir(pj, x, false)
		x.take_hit(pj.inf(cc, id, 1.0, {"knock": 9.0, "kind": "heavy", "hitstop": 0.08, "pierce_guard": true, "dir": -back})))
