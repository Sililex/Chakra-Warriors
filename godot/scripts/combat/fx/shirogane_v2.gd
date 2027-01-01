class_name ShiroganeV2
## Shirogane kukla teknikleri (klan 275-285). Kukla eklemli gerçek model (KuklaLib); her tel bir parmak ucundan bir ekleme.
## Parmak bükülür, tel gerilir, kuklanın eklemi yarım vuruş sonra kilitlenir. Oynanış sayıları eskisiyle aynı.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const Y = preload("res://scripts/combat/fx/yang_v2.gd")
const J = preload("res://scripts/combat/fx/jugo_v2.gd")
const K = preload("res://scripts/combat/fx/lib/kukla_lib.gd")
const LG = preload("res://scripts/combat/style_legs.gd")
const UP := Vector3.UP
const PAL := [Color("493332"), Color("97674C"), Color("D9B184")]
const CELIK := [Color("4A525F"), Color("AEBAC4"), Color("F6FBFF")]
const ZHR := [Color("3A1E4E"), Color("8449A0"), Color("D9A8EC")]
const ATES := [Color("7A2C10"), Color("F07A1E"), Color("FFE9A8")]
const IS := [Color("2A2220"), Color("5A4A42"), Color("93806F")]


static func _bak(d: Vector3) -> Basis:
	return Basis.looking_at(d, UP if absf(d.normalized().y) < 0.98 else Vector3.RIGHT)


static func _saplan(d: Vector3) -> Basis:   # bıçağın ucu (-Y) d yönüne
	var y := -d.normalized()
	var x := y.cross(UP if absf(y.y) < 0.95 else Vector3.RIGHT).normalized()
	return Basis(x, y, x.cross(y))


static func _patla01(k: float) -> float:
	return smoothstep(0.0, 0.10, k) * (1.0 - smoothstep(0.10, 0.45, k))


## Kuklacının elleri: kollar önde, parmaklar tel emrinde; emir(gecikme) parmakları sertçe büker
static func yonet(pj, c: Node3D, sure: float) -> void:
	var o = Y._ov(c)
	if o == null:
		return
	o.set_pose("puppeteer", 1.0)
	var ko := [o]
	pj.after(sure, func():
		var x = VFX.canli(ko)
		if x != null:
			x.set_pose("puppeteer", 0.0))


static func emir(pj, c: Node3D, t := 0.0) -> void:
	var kc := [c]
	var g = func():
		var x = VFX.canli(kc)
		var o = Y._ov(x) if x != null else null
		if o != null:
			o.pup_pull = 1.0
	if t <= 0.0:
		g.call()
	else:
		pj.after(t, g)


## Teller: [[parmak, kukla, parça]...]; emirler = gerilme anları
static func teller(pj, c: Node3D, L: Array, sure: float, emirler := []) -> void:
	for q in L:
		var n = K.p(q[1], q[2])
		if n == null:
			continue
		var son: float = sure
		K.tel(pj, K.parmak(c, q[0]), K.nokta(q[1], q[2], q[3] if q.size() > 3 else Vector3.ZERO), son, {"ger": func(el: float) -> float:
			var g := 0.0
			for e in emirler:
				g = maxf(g, smoothstep(e - 0.10, e, el) * (1.0 - smoothstep(e + 0.06, e + 0.30, el)))
			return g})


static func _bicak(pj, ad: String, p: Vector3, d: Vector3, s := 1.0) -> MeshInstance3D:
	var b = K.parca(ad)
	I.koy(pj, b, p)
	b.global_basis = _saplan(d).scaled(Vector3.ONE * s)
	return b


static func _kesik(pj, p: Vector3, d: Vector3, s := 1.0) -> void:   # tek yönlü çelik kesik + iki kıymık
	var x := d.cross(UP).normalized() if absf(d.y) < 0.95 else Vector3.RIGHT
	LazyFx.g("IntonV2").ciz(pj, p - x * 0.42 * s + UP * 0.22 * s, p + x * 0.42 * s - UP * 0.18 * s, 0.15, 0.06 * s, CELIK)
	I.sac(pj, I.kiymik_mesh(), CELIK, p, 3, 3.6, 0.22, 0.04 * s, {"yon": d, "dus": 6.0})


# ------------------------------------------------------------------ oyundaki savaş kuklasının vuruşu (ClanConstruct)
static func kes(pj, u, k: Node3D, degdi: bool) -> void:
	var tur: int = randi() % 3
	var A: Dictionary = [
		{"ustR0": Vector3(105, 0, 62), "onR0": Vector3(35, 0, 0), "ustL0": Vector3(35, 0, -18), "govde": Vector3(-4, 22, 0)},
		{"ustL0": Vector3(105, 0, -62), "onL0": Vector3(35, 0, 0), "ustR0": Vector3(35, 0, 18), "govde": Vector3(-4, -22, 0)},
		{"ustR0": Vector3(150, 0, 24), "onR0": Vector3(40, 0, 0), "ustL0": Vector3(150, 0, -24), "onL0": Vector3(40, 0, 0), "govde": Vector3(14, 0, 0)}][tur]
	var B: Dictionary = [
		{"ustR0": Vector3(74, 0, -34), "onR0": Vector3(8, 0, 0), "govde": Vector3(-14, -26, 0)},
		{"ustL0": Vector3(74, 0, 34), "onL0": Vector3(8, 0, 0), "govde": Vector3(-14, 26, 0)},
		{"ustR0": Vector3(52, 0, -10), "onR0": Vector3(6, 0, 0), "ustL0": Vector3(52, 0, 10), "onL0": Vector3(6, 0, 0), "govde": Vector3(-26, 0, 0)}][tur]
	K.poz(k, A, 0.07, 0.01)
	K.poz(k, B, 0.09, 0.03, 0.08)
	K.poz(k, K.DUR, 0.22, 0.05, 0.34)
	for sd in (["R0"] if tur == 0 else (["L0"] if tur == 1 else ["R0", "L0"])):
		var bl = K.parca("bicak")   # ön koldaki pimden açılan bıçak
		var on = K.p(k, "on" + sd)
		if on == null:
			continue
		on.add_child(bl)
		bl.position = Vector3(0, -0.20, 0)
		bl.rotation = Vector3(PI * 0.96, 0, 0)
		var tw = bl.create_tween()
		tw.tween_property(bl, "rotation:x", 0.12, 0.09).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		tw.tween_interval(0.22)
		tw.tween_property(bl, "rotation:x", PI * 0.96, 0.12)
		tw.tween_callback(bl.queue_free)
		iz(pj, bl, Vector3(0, -0.66, 0), Vector3(0, -0.25, 0), 0.30)
	K.ses(u.global_position + UP, 1.25, 0.5)
	if degdi:
		_kesik(pj, u.global_position + UP * 0.95 + u.face_dir() * 1.25, u.face_dir())


## Bıçak ucunun gerçek yolundan ince çelik iz
static func iz(pj, n: Node3D, uc: Vector3, _dip: Vector3, sn: float, en := 0.07, pal := CELIK) -> void:
	var kn := [n]
	var H := []
	I.serit(pj, sn, en, pal, func(u: float) -> Array:
		var x = VFX.canli(kn)
		if x != null and x.is_inside_tree() and u < 0.7:
			var p: Vector3 = x.global_transform * uc
			if H.is_empty() or (H[-1] as Vector3).distance_to(p) > 0.03:
				H.append(p)
		if H.size() > 9 or (u >= 0.7 and H.size() > 1):
			H.pop_front()
		return H.duplicate() if H.size() > 2 else [])


# ------------------------------------------------------------------ kapaklar
static func kapak(k: Node3D, ac: float, sn: float, gec := 0.05) -> void:   # derece; sağ kapak önce, sol yarım vuruş sonra oturur
	for q in [["kapakR", -1.0, 0.0], ["kapakL", 1.0, gec]]:
		var n = K.p(k, q[0])
		if n == null:
			continue
		var tw = n.create_tween()
		tw.tween_interval(maxf(0.001, q[2]))
		tw.tween_property(n, "rotation:y", deg_to_rad(ac) * q[1], sn).set_trans(Tween.TRANS_QUART).set_ease(Tween.EASE_IN if ac < 5.0 else Tween.EASE_OUT)


const YUVA := [[118.0, 0.85], [-118.0, 1.15], [150.0, 1.5], [-150.0, 0.70], [92.0, 1.25], [-92.0, 1.62]]


static func _yuva(k: int) -> Array:   # modelin bıçak yuvası: [dış yön, yükseklik, yarıçap]
	var a := deg_to_rad(YUVA[k % 6][0])
	var y: float = YUVA[k % 6][1]
	return [Vector3(sin(a), 0, -cos(a)), y, 0.50 + 0.22 * pow(sin(PI * clampf((y - 0.28) / 2.25, 0.0, 1.0)), 0.8)]


# ================================================================== 275 Kurohigi Kiki Ippatsu
static func kurohigi_kiki_ippatsu(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 20.0)
	if tt == null:
		return
	var rig = Node3D.new()
	pj.attach(tt, rig, 2.6, Vector3.ZERO)
	var sn = K.kur(2, 1.0)
	rig.add_child(sn)
	sn.global_basis = _bak(-Y_duz(tt.global_position - c.global_position)).scaled(rig.global_basis.get_scale())   # kapaklar kuklacıya bakar
	for q in [["kapakR", -1.0], ["kapakL", 1.0]]:
		K.p(sn, q[0]).rotation.y = deg_to_rad(112.0) * q[1]
	sn.position.y = -2.4
	sn.create_tween().tween_property(sn, "position:y", 0.0, 0.11).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	Y._toz(pj, tt.global_position + UP * 0.15, 1.4, 0.6, UP * 0.3, Y.YER, 0.6)
	yonet(pj, c, 2.2)
	pj.after(0.06, func(): kapak(sn, 0.0, 0.14, 0.05))
	var kr := [rig]
	pj.after(0.24, func():   # kaburgalar iç içe oturur
		var r = VFX.canli(kr)
		if r != null:
			K.kiymik(pj, r.global_position + UP * 1.4, 8, 3.2)
			Sfx.play("th_wood", r.global_position, 1.1, 0.9)
			Y._toz(pj, r.global_position + UP * 0.9, 0.9, 0.3, UP * 0.1, IS, 0.35))
	var B := []
	var EM := []
	for i in 8:
		EM.append(0.2 * i)
	for k in 6:   # her bıçak kendi yuvasının hizasında, dışarıda bekler
		var y: Array = _yuva(k)
		var b = K.parca("uzunbicak")
		sn.add_child(b)
		b.basis = _saplan(-(y[0] as Vector3)).scaled(Vector3(1.4, 1.0, 1.4))
		var dis: Vector3 = (y[0] as Vector3) * (float(y[2]) + 1.25) + UP * float(y[1])
		b.position = dis + (y[0] as Vector3) * 1.6
		b.create_tween().tween_property(b, "position", dis, 0.16).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT).set_delay(0.03 * k)
		b.set_meta("y", y)
		b.set_meta("dis", dis)
		B.append(b)
		var kb := [b]
		var so := [tt.global_position]
		K.tel(pj, K.parmak(c, k + (0 if k < 3 else 2)), func() -> Vector3:
			var x = VFX.canli(kb)
			if x != null and x.is_inside_tree():
				so[0] = x.global_position
			return so[0], 2.2, {"ger": func(el: float) -> float: return 1.0 if fposmod(el - 0.2 * k, 1.2) < 0.22 else 0.15})
	teller(pj, c, [[4, sn, "bas"], [9, sn, "bas", Vector3(0, 0.2, 0)]], 2.2, [0.12])
	pj.st(tt, "bind", 2.2)
	Sfx.play("block", tt.global_position, 0.6)
	var kt := [tt]
	pj.every(1.6, 0.2, func(i, _k):
		var x = VFX.canli(kt)
		if x == null or not pj.live(x):
			return
		emir(pj, c)
		var b = B[i % 6]
		if is_instance_valid(b):
			var y: Array = b.get_meta("y")
			var dis: Vector3 = b.get_meta("dis")
			var ic: Vector3 = (y[0] as Vector3) * (float(y[2]) + 0.22) + UP * float(y[1])
			var w = b.create_tween()
			w.tween_property(b, "position", ic, 0.05).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT)
			w.tween_interval(0.10)
			w.tween_property(b, "position", dis, 0.14)
			var g: Vector3 = sn.global_transform * ((y[0] as Vector3) * float(y[2]) + UP * float(y[1]))
			var dy: Vector3 = (sn.global_basis * (y[0] as Vector3)).normalized()
			I.sac(pj, I.kiymik_mesh(), CELIK, g, 4, 3.4, 0.22, 0.05, {"yon": dy, "dus": 7.0})
			LazyFx.g("IntonV2").ciz(pj, g + dy * 1.0, g, 0.10, 0.05, CELIK)
			K.p(sn, "kapakR").rotation.y = -0.05   # kabuk sarsılır
			K.p(sn, "kapakR").create_tween().tween_property(K.p(sn, "kapakR"), "rotation:y", 0.0, 0.10)
		pj.hit(c, x.global_position + UP, 0.9, pj.inf(c, "kurohigi_kiki_ippatsu", 0.3, {"knock": 0.0, "kind": "light", "burn": 2.0}))
		Sfx.play("throw_kunai", x.global_position, 1.4, 0.5))
	pj.get_tree().create_timer(2.2).timeout.connect(func():
		var r = VFX.canli(kr)
		if r == null:
			return
		kapak(sn, 118.0, 0.16)
		for b in B:
			if is_instance_valid(b):
				b.create_tween().tween_property(b, "scale", Vector3.ONE * 0.02, 0.16)
		pj.after(0.14, func(): K.git(pj, sn, 0.28)))


static func Y_duz(v: Vector3) -> Vector3:
	var f := Vector3(v.x, 0, v.z)
	return f.normalized() if f.length() > 0.01 else Vector3.FORWARD


# ================================================================== 276 Kurohigi Kiki Nihatsu
static func kurohigi_kiki_nihatsu(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 20.0)
	if tt == null:
		if c == Game.player:
			Hud.msg("Kurohigi Kiki Nihatsu: Kuroari'nin yutacağı hedef yok", Color(0.75, 0.8, 0.95))
		return
	pj.busy(c, 1.3)
	var id = "kurohigi_kiki_nihatsu"
	var d: Vector3 = pj._face(c, tt)
	var cw = weakref(c)
	var tw = weakref(tt)
	var bs = ClanJutsu.body_scale(tt)
	var back: Vector3 = pj.gp(tt.global_position + d * 1.9 * bs)
	var ks = 1.05 * bs
	yonet(pj, c, 2.3)
	var pup = K.kur(2, ks)
	I.koy(pj, pup, back - UP * 2.7 * ks)
	pup.global_basis = _bak(-d)   # göğsü hedefin sırtına bakar
	pup.create_tween().tween_property(pup, "global_position", back, 0.16).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	Y._toz(pj, back + UP * 0.15, 1.5 * ks, 0.6, UP * 0.3, Y.YER, 0.6)
	pj.after(0.08, func(): kapak(pup, 138.0, 0.18, 0.03))   # göğüs iki yana açılır
	var EM := [0.12, 0.34]
	for k in 6:
		EM.append(0.62 + k * 0.17)
	teller(pj, c, [[1, pup, "bas"], [2, pup, "kapakR", Vector3(0, 1.4, 0)], [7, pup, "kapakL", Vector3(0, 1.4, 0)], [6, pup, "bas", Vector3(0, 0.2, 0)], [3, pup, "sgovde", Vector3(0, 2.4, 0.4)]], 2.6, EM)
	for e in EM:
		emir(pj, c, e - 0.05)
	Sfx.play("clink", back, 0.8)
	K.ses(back, 0.8)
	var kp := [pup]
	for k in 4:   # göğüsten hedefe uzanan çekme telleri
		var off: Vector3 = UP * (0.5 + k * 0.35) * bs
		K.tel(pj, LazyFx.g("IntonV2").yeri(pup, 1.45 * ks, d.cross(UP) * (k - 1.5) * 0.16), LazyFx.g("IntonV2").yeri(tt, 0.0, off), 0.60, {"sark": 0.02, "en": 0.022, "ger": func(el): return smoothstep(0.15, 0.3, el)})
	pj.st(tt, "bind", 2.3)
	pj.after(0.3, func():
		var x = tw.get_ref()
		var p = VFX.canli(kp)
		if x == null or p == null or not pj.live(x):
			return
		x.create_tween().tween_property(x, "global_position", p.global_position + UP * 0.05, 0.22).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		Combat.popup_text(p.global_position + UP * 3.2, "Kuroari yuttu!", Color(0.75, 0.8, 0.95))
		pj.after(0.18, func(): kapak(p, 0.0, 0.10, 0.04))
		pj.after(0.33, func():
			Sfx.play("th_wood", back, 0.9)
			K.kiymik(pj, back + UP * 1.4 * ks - d * 0.6 * ks, 9, 3.6)))
	for k in 6:
		pj.after(0.62 + k * 0.17, func():
			var cc = cw.get_ref()
			var x = tw.get_ref()
			var p = VFX.canli(kp)
			if cc == null or p == null or not pj.live(cc):
				return
			var y: Array = _yuva(k)
			var o: Vector3 = (p.global_basis * (y[0] as Vector3)).normalized()
			var son := k == 5
			var ex: Vector3 = p.global_transform * (((y[0] as Vector3) * float(y[2]) + UP * float(y[1])) * ks)
			var b = _bicak(pj, "uzunbicak", ex - o * 1.15 * ks, o, 1.15 * ks)   # içeriden kendi yuvasından dışarı fırlar
			var w = b.create_tween()
			w.tween_property(b, "global_position", ex - o * 0.10, 0.06).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT)
			w.tween_interval(0.42)
			w.tween_property(b, "global_position", ex - o * 1.2 * ks, 0.12)
			w.tween_callback(b.queue_free)
			K.kiymik(pj, ex, 6, 4.0)
			LazyFx.g("IntonV2").ciz(pj, ex, ex + o * 1.35 * ks, 0.13, 0.07, CELIK)
			Sfx.play("slash", p.global_position, 1.0 + k * 0.06)
			if son:   # kapaklar içeriden patlar, hedef dışarı savrulur
				kapak(p, 150.0, 0.12, 0.0)
				K.kiymik(pj, p.global_position + UP * 1.4 * ks - d * 0.5, 16, 6.5, 0.09)
				Y._toz(pj, p.global_position + UP * 1.0 - d * 0.6, 1.5 * ks, 0.5, -d * 1.6, IS, 0.5)
				LazyFx.g("IntonV2").yay(pj, 0.20, 0.10, CELIK, func(): return p.global_position + UP * 1.3 * ks, d.cross(UP).normalized(), d, func(tk: float): return [1.4 * ks * (0.8 + 0.3 * tk), -2.8 + 4.0 * tk, -0.4 + 4.0 * tk, 1.0 - tk])
			if x != null and pj.live(x):
				x.take_hit(pj.inf(cc, id, 1.5 if son else 0.55, {"knock": 14.0 if son else 0.0, "launch": 3.0 if son else 0.0, "kind": "heavy" if son else "light", "bleed": 3.0, "hitstop": 0.07 if son else 0.02, "dir": -o})))
	pj.get_tree().create_timer(2.6).timeout.connect(func():
		K.git(pj, VFX.canli(kp)))
	pj.free_after(3.6, pup)


# ================================================================== patlama: yağlı alev topakları + kesik kıvılcım, is
static func patla(pj, p: Vector3, s: float) -> void:
	var T := []
	for i in 20:
		var v := Vector3(randf_range(-1, 1), randf_range(-0.2, 1.0), randf_range(-1, 1)).normalized()
		T.append([v, randf_range(0.45, 1.0), randf_range(0.75, 1.25), randf_range(0.0, 0.06)])
	var IB = LazyFx.g("IburiV2")
	IB.duman(pj, 20, 0.62, func(i: int, el: float) -> Array:   # sıcak topaklar: öne fırlar, yavaşlar, içten sönerek is olur
		var q = T[i]
		var u := clampf((el - q[3]) / 0.52, 0.0, 1.0)
		var k := 1.0 - pow(1.0 - u, 3.2)
		return [p + (q[0] as Vector3) * s * q[1] * 0.95 * k + UP * 0.35 * s * u, Vector3.ONE * s * 0.40 * q[2] * smoothstep(0.0, 0.10, u + 0.02) * (1.0 + 0.35 * k), q[0], clampf(1.15 - 1.5 * u + 0.2 * q[1], 0.0, 1.0), smoothstep(0.45, 1.0, u), 0.0], ATES)
	var D := []
	for i in 9:
		D.append([Vector3(randf_range(-1, 1), randf_range(0.2, 1.0), randf_range(-1, 1)).normalized(), randf_range(0.7, 1.2)])
	IB.duman(pj, 9, 1.15, func(i: int, el: float) -> Array:
		var q = D[i]
		var u := clampf((el - 0.10) / 1.0, 0.0, 1.0)
		return [p + (q[0] as Vector3) * s * (0.35 + 0.55 * u) + UP * s * 0.9 * u, Vector3.ONE * s * 0.36 * q[1] * (0.5 + 0.8 * u) * smoothstep(0.0, 0.1, u), UP, 0.30 + 0.25 * (1.0 - u), smoothstep(0.25, 1.0, u) if u > 0.0 else 1.0, 0.0], IS)
	for i in 7:
		var v := Vector3(randf_range(-1, 1), randf_range(0.0, 1.0), randf_range(-1, 1)).normalized()
		LazyFx.g("IntonV2").ciz(pj, p + v * 0.45 * s, p + v * randf_range(1.2, 2.0) * s, 0.16, 0.07 * s, ATES)
	I.sac(pj, I.kiymik_mesh(), CELIK, p, 7, 7.0 * s, 0.5, 0.06, {"dus": 10.0})
	var g: Vector3 = pj.gp(p)
	if absf(p.y - g.y) < 1.4:
		I.leke(pj, g, 0.95 * s, [Color("14100E"), Color("2E2019"), Color("6E3A1C")], 0.05, 2.4, 0.7)
		preload("res://scripts/world/yer_izi.gd").ekle(g, 0.9 * s, 2, 20.0, Vector3.ZERO)


# ================================================================== 277 Kugutsu: Samidare
static func kugutsu_samidare(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.1)
	var id = "kugutsu_samidare"
	var tt = pj.tg(c, t, 24.0)
	var d: Vector3 = pj._face(c, tt)
	var cen: Vector3 = tt.global_position if tt else c.global_position + d * 10.0
	var sd := d.cross(UP).normalized()
	var cw = weakref(c)
	yonet(pj, c, 2.3)
	var PU := []
	var EM := []
	for k in 16:
		EM.append(0.3 + k * 0.1)
	for k in 2:
		var pu = K.kur(k, 1.0)
		I.koy(pj, pu, cen - d * 3.5 + sd * (4.0 if k == 0 else -4.0) + UP * (6.6 if k == 0 else 4.2))
		K.belir(pj, pu, 0.22, false)
		var o := 0 if k == 0 else 5
		teller(pj, c, [[o + 1, pu, "bas"], [o + 2, pu, "elR0"], [o + 3, pu, "elL0"], [o, pu, "ustR0"], [o + 4, pu, "govde"]], 2.4, EM.filter(func(e): return int(round((e - 0.3) * 10.0)) % 2 == k))
		PU.append(pu)
	# iki kukla iki ayrı yükseklikte hedefin çevresinde yer değiştirir; her dönüşte yüzünü ortaya kilitler
	var kk := [PU[0], PU[1]]
	pj.every(2.3, 1.0 / 60.0, func(i, _k):
		var el: float = i / 60.0
		for q in 2:
			var pu = kk[q]
			if not is_instance_valid(pu):
				continue
			var ad := floorf(el / 0.40)
			var ku := smoothstep(0.0, 0.7, fposmod(el, 0.40) / 0.40)
			var a := (ad + ku) * 0.62 + q * PI
			var yv := (sd * cos(a) - d * sin(a)) * (4.0 - 0.4 * sin(el * 2.0))
			var p: Vector3 = cen + yv - d * 0.6 + UP * ((6.4 if q == 0 else 4.0) + 0.5 * sin(el * 3.0 + q))
			pu.global_position = (pu.global_position as Vector3).lerp(p, 0.22)
			pu.global_basis = _bak(Y_duz(cen - pu.global_position)).rotated(UP, TAU * ku * (1.0 if q == 0 else -1.0) * (0.0 if ad < 0.5 else 1.0) * smoothstep(0.0, 1.0, 1.0 - ku) * 0.35))
	K.ses(c.global_position, 1.0)
	for k in 16:
		pj.after(0.3 + k * 0.1, func():
			var cc = cw.get_ref()
			var pu = PU[k % 2]
			if cc == null or not is_instance_valid(pu) or not pj.live(cc):
				return
			var sg := "R0" if (k / 2) % 2 == 0 else "L0"
			var from: Vector3 = K.p(pu, "el" + sg).global_position
			var aim: Vector3 = pj.gp(cen + Vector3(randf_range(-3.2, 3.2), 0, randf_range(-3.2, 3.2)))
			if k % 4 == 0:
				aim = pj.gp(cen)
			emir(pj, cc)
			K.poz(pu, {"ust" + sg: Vector3(78, 0, 0), "on" + sg: Vector3(4, 0, 0), "govde": Vector3(-20, 14 if sg == "R0" else -14, 0)}, 0.07, 0.012)
			K.poz(pu, {"ust" + sg: Vector3(118, 0, 16 if sg == "R0" else -16), "on" + sg: Vector3(66, 0, 0), "govde": Vector3(8, 0, 0)}, 0.10, 0.02, 0.09)
			var hitf = func(pp, _h):
				patla(pj, pp, 0.85)
				var c2 = cw.get_ref()
				if c2 != null and pj.live(c2):
					pj.hit(c2, pp + UP * 0.5, 2.5, pj.inf(c2, id, 0.5, {"knock": 5.0, "launch": 1.5, "kind": "heavy", "element": "katon", "burn": 2.0}))
				Sfx.play("boom", pp, 1.3, 0.6)
			var bo = Node3D.new()
			var bm = K.parca("bomba")
			bo.add_child(bm)
			bm.rotation = Vector3(randf() * TAU, randf() * TAU, 0)
			var pr = pj.shot(cc, from, (aim - from).normalized(), 19.0, bo, pj.inf(cc, id, 0.1, {"knock": 0.0, "kind": "light"}), null, false, 1.6, hitf)
			pr.gravity = 5.0
			var kp := [pr]
			var H := []
			I.serit(pj, 0.95, 0.20, ATES, func(_u: float) -> Array:   # fitilin çizdiği ateş çizgisi: iki yandan gelenler ortada çaprazlanır
				var x = VFX.canli(kp)
				if x != null and x.is_inside_tree() and not x.dead:
					H.append(x.global_position)
				elif H.size() > 0:
					H.pop_front()
				if H.size() > 16:
					H.pop_front()
				return H.duplicate() if H.size() > 2 else []))
	pj.after(2.35, func():
		for pu in PU:
			K.git(pj, pu if is_instance_valid(pu) else null))


# ================================================================== 278 Kugutsu: Kaijin Tensen
static func kugutsu_kaijin_tensen(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.25)
	var id = "kugutsu_kaijin_tensen"
	var tt = pj.tg(c, t, 22.0)
	var d: Vector3 = pj._face(c, tt)
	var cw = weakref(c)
	var tw = weakref(tt) if tt else null
	var start: Vector3 = c.global_position + d * 1.8 + UP * 0.5
	yonet(pj, c, 1.2)
	var kok = Node3D.new()   # kök: burun ekseni gidiş yönünde; kukla içinde yatık döner
	I.koy(pj, kok, start)
	kok.global_basis = _bak(d)
	var pup = K.kur(0, 1.0)
	kok.add_child(pup)
	K.belir(pj, pup, 0.18, false)
	pj.after(0.12, func():
		K.poz(pup, {"ustR0": Vector3(0, 0, 92), "onR0": Vector3(0, 0, 0), "ustL0": Vector3(0, 0, -92), "onL0": Vector3.ZERO, "ustR1": Vector3(92, 0, 0), "onR1": Vector3.ZERO, "ustL1": Vector3(-92, 0, 0), "onL1": Vector3.ZERO,
			"butR": Vector3(0, 0, 3), "baldirR": Vector3(-6, 0, 0), "butL": Vector3(0, 0, -3), "baldirL": Vector3(-6, 0, 0), "bas": Vector3(30, 0, 0), "govde": Vector3.ZERO}, 0.12, 0.02))
	teller(pj, c, [[1, pup, "bas"], [2, pup, "ustR0"], [3, pup, "ustL0"], [6, pup, "govde"], [7, pup, "bel"]], 0.95, [0.12, 0.3])
	emir(pj, c, 0.08)
	for q in [["onR0", 0], ["onL0", 1], ["onR1", 2], ["onL1", 3]]:   # her dirsek pininden yelpaze gibi üç bıçak
		for w in 3:
			var b = K.parca("bicak")
			K.p(pup, q[0]).add_child(b)
			b.scale = Vector3.ONE * 0.95
			b.rotation = Vector3(PI, 0, 0)
			var bt = b.create_tween()
			bt.tween_interval(0.14 + 0.02 * w)
			bt.tween_property(b, "rotation:x", deg_to_rad([-42.0, 0.0, 42.0][w]), 0.10).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	var s = {"p": start, "done": false, "a": 0.0, "v": d}
	Sfx.play("swing_heavy", start, 1.3)
	var kp := [kok]
	for q in 2:   # bıçak uçlarının burun ekseni çevresinde süpürdüğü yaylar
		pj.after(0.20, func():
			I.serit(pj, 0.72, 0.13, CELIK, func(u: float) -> Array:
				var v: Vector3 = s["v"]
				var x := v.cross(UP).normalized()
				var m: Vector3 = s["p"] + UP * 0.62 + v * 0.15
				var o := []
				for i2 in 16:
					var a: float = -s["a"] + q * PI + 1.7 * i2 / 15.0
					o.append(m + (x * cos(a) + UP * sin(a)) * 1.28 - v * 0.012 * (15 - i2))
				return o, {"sa": func(u: float, _s): return smoothstep(0.0, 0.1, u) * (1.0 - smoothstep(0.85, 1.0, u))}))
	pj.every(1.25, 1.0 / 60.0, func(i, _k):   # burun ekseninde dönüş
		var p = VFX.canli(kp)
		if p == null:
			return
		var yat := smoothstep(6.0, 14.0, float(i))
		s["a"] += (0.62 if not s["done"] else 0.20) * yat
		p.global_position = (p.global_position as Vector3).lerp(s["p"] + UP * 0.55 * yat, 0.5)
		p.global_basis = _bak(s["v"]) * Basis(Vector3.RIGHT, -PI * 0.5 * yat) * Basis(UP, s["a"]))
	pj.every(0.9, 0.03, func(i, _k):
		var cc = cw.get_ref()
		if VFX.canli(kp) == null or cc == null or s["done"]:
			return
		var x = tw.get_ref() if tw else null
		var goal: Vector3 = (x.global_position + UP * 0.3) if x != null and pj.live(x) else start + d * 12.0
		var v: Vector3 = goal - s["p"]
		s["p"] += v.normalized() * minf(v.length(), 30.0 * 0.03)
		if v.length() > 1.0:
			s["v"] = Y_duz(v)
		if i % 4 == 1:
			var g: Vector3 = pj.gp(s["p"])
			Y._toz(pj, g + UP * 0.15, 0.55, 0.35, Vector3(randf_range(-1, 1), 0.4, randf_range(-1, 1)) - (s["v"] as Vector3) * 1.2, Y.YER, 0.5)
		if i % 4 == 3 and i > 6:
			for e in pj.enemies_near(cc, s["p"], 2.2):
				e.take_hit(pj.inf(cc, id, 0.3, {"knock": 0.0, "kind": "light", "poison": 3.0, "bleed": 2.0, "hitstop": 0.02}))
				Sfx.play("slash", s["p"], 1.2)
				_kesik(pj, e.global_position + UP * randf_range(0.7, 1.3), s["v"]), func():
		s["done"] = true
		var cc = cw.get_ref()
		if VFX.canli(kp) == null or cc == null or not pj.live(cc):
			return
		for e in pj.enemies_near(cc, s["p"], 2.6):
			e.take_hit(pj.inf(cc, id, 0.5, {"knock": 0.0, "launch": 10.0, "kind": "heavy", "poison": 3.0}))
		for q in 2:   # yukarı savuran iki kesik
			var ax: Vector3 = (s["v"] as Vector3).rotated(UP, -0.7 + 1.4 * q)
			LazyFx.g("IntonV2").yay(pj, 0.22, 0.12, CELIK, func(): return s["p"] + UP * 0.7, ax, UP, func(tk: float): return [1.35, -1.2 + 1.6 * tk, 0.2 + 1.8 * tk, 1.0 - tk])
		pj.after(0.28, func():
			var c2 = cw.get_ref()
			if c2 == null or not pj.live(c2):
				return
			var p2 = VFX.canli(kp)
			var at: Vector3 = (p2.global_position if p2 != null else s["p"]) + UP * 1.1
			patla(pj, at, 1.7)
			K.kiymik(pj, at, 14, 7.0, 0.10)
			pj.shake(0.6)
			Sfx.play("boom", at, 0.9)
			pj.hit(c2, at, 4.0, pj.inf(c2, id, 1.5, {"knock": 14.0, "launch": 2.0, "kind": "heavy", "element": "katon", "burn": 2.5, "hitstop": 0.08}))
			if p2 != null:
				p2.queue_free()))
	pj.free_after(1.6, kok)


# ================================================================== 279 Kugutsu: Fundan
static func kugutsu_fundan(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.75)
	var id = "kugutsu_fundan"
	var tt = pj.tg(c, t, 9.0)
	var d: Vector3 = pj._face(c, tt)
	var cw = weakref(c)
	var tw = weakref(tt) if tt else null
	yonet(pj, c, 0.95)
	var x0 := d.cross(UP).normalized()
	var pup = K.kur(0, 1.0)
	I.koy(pj, pup, pj.gp(c.global_position + d * 0.9 + x0 * 0.75) + UP * 0.12)
	pup.global_basis = _bak(d)
	K.dur(pup, K.DUR)
	Y._toz(pj, pup.global_position + UP * 0.1, 0.5, 0.35, UP * 0.2, Y.YER, 0.5)
	var bas: Node3D = K.p(pup, "bas")
	var yv: Vector3 = bas.global_position
	var kok = Node3D.new()
	I.koy(pj, kok, yv)
	kok.global_basis = _bak(d)
	bas.reparent(kok)
	bas.position = Vector3(0, -0.15, 0)
	bas.basis = Basis.IDENTITY
	# yuvadaki kısa geri tepme: gövde geri yaylanır, boyun yuvasından pim ve kıymık atar
	K.poz(pup, {"govde": Vector3(26, 0, 0), "ustR0": Vector3(-30, 0, 34), "ustL0": Vector3(-30, 0, -34), "onR0": Vector3(30, 0, 0), "onL0": Vector3(30, 0, 0)}, 0.06, 0.008)
	K.poz(pup, K.DUR, 0.22, 0.04, 0.14)
	K.kiymik(pj, yv, 6, 3.6)
	I.sac(pj, I.kiymik_mesh(), CELIK, yv, 3, 4.4, 0.3, 0.05, {"yon": UP, "dus": 9.0})
	LazyFx.g("IntonV2").ciz(pj, yv, yv - d * 0.6 + UP * 0.05, 0.12, 0.07, PAL)
	emir(pj, c)
	K.ses(yv, 1.4)
	var kk := [kok]
	for k in 3:
		var off := Vector3((k - 1) * 0.10, 0.22, 0.06)
		var so := [yv]
		K.tel(pj, K.parmak(c, 1 + k), func() -> Vector3:
			var h = VFX.canli(kk)
			if h != null and h.is_inside_tree():
				so[0] = h.global_transform * off
			return so[0], 0.9, {"ger": func(el): return 1.0 - smoothstep(0.2, 0.5, el)})
	var stop: Vector3 = yv + d * 4.0 + UP * 0.25
	if tt:
		var sd := x0 * (1.0 if randf() < 0.5 else -1.0)
		stop = tt.global_position + sd * 1.5 - d * 0.3 + UP * 1.4
	var mid: Vector3 = yv.lerp(stop, 0.5) + UP * 1.2
	var H := []
	pj.every(0.17, 1.0 / 60.0, func(_i, u: float):   # dönerek fırlatılır
		var h = VFX.canli(kk)
		if h == null:
			return
		var k: float = clampf(u * 1.08, 0.0, 1.0)
		h.global_position = yv.lerp(mid, k).lerp(mid.lerp(stop, k), k)
		h.global_basis = _bak(d) * Basis(Vector3.RIGHT, -k * TAU) * Basis(UP, k * 5.0)
		H.append(h.global_position))
	I.serit(pj, 0.32, 0.12, PAL, func(u: float) -> Array:
		if u > 0.5 and H.size() > 0:
			H.pop_front()
		return H.duplicate() if H.size() > 2 else [])
	pj.after(0.17, func():
		var h = VFX.canli(kk)
		var cc = cw.get_ref()
		if h == null or cc == null or not pj.live(cc):
			return
		h.global_position = stop
		var x = tw.get_ref() if tw else null
		var dv: Vector3 = d
		if x != null and pj.live(x):
			dv = (x.global_position + UP * 1.1 - h.global_position).normalized()
		h.global_basis = _bak(dv)
		var ce: Node3D = K.p(pup, "cene")
		if ce != null and is_instance_valid(ce):
			ce.create_tween().tween_property(ce, "rotation:x", -0.85, 0.05)
		var ag: Vector3 = h.global_position - UP * 0.10 + dv * 0.05
		var sp = _bicak(pj, "uzunbicak", ag - dv * 0.9, dv, 1.5)   # ağızdan çıkan sivri
		var w = sp.create_tween()
		w.tween_property(sp, "global_position", ag, 0.06).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT)
		w.tween_interval(0.3)
		w.tween_property(sp, "global_position", ag - dv * 1.2, 0.10)
		w.tween_callback(sp.queue_free)
		zehir_bulut(pj, ag + dv * 0.3, dv, 7, 0.7, 0.30, 1.3, 0.25)
		Sfx.play("slash", h.global_position, 1.4)
		if x != null and pj.live(x):
			_kesik(pj, x.global_position + UP * 1.1 - dv * 0.2, dv, 1.2)
		Combat.hit_zone(cc, h.global_position - UP * 1.4, dv, 2.6, 30.0, 2.6, pj.inf(cc, id, 2.1, {"knock": 6.0, "kind": "heavy", "poison": 5.0, "stun": 0.9, "pierce_guard": true, "hitstop": 0.08, "dir": dv})))
	pj.after(0.75, func():   # tel geri sarılır: baş yuvasına oturur, sonra kukla katlanır
		var h = VFX.canli(kk)
		if h == null or not is_instance_valid(pup):
			return
		var gv: Node3D = K.p(pup, "govde")
		var a: Vector3 = h.global_position
		var kg := [gv]
		var rt = h.create_tween()
		rt.tween_method(func(u: float):
			var q = VFX.canli(kg)
			if q != null and q.is_inside_tree():
				h.global_position = a.lerp(q.global_transform * Vector3(0, 0.62, 0), u), 0.0, 1.0, 0.16).set_ease(Tween.EASE_IN)
		rt.tween_callback(func():
			if is_instance_valid(gv) and is_instance_valid(bas):
				bas.reparent(gv)
				bas.position = Vector3(0, 0.615, 0)
				bas.basis = Basis.IDENTITY
				Sfx.play("clink", h.global_position, 1.1, 0.5)
				K.git(pj, pup)
			h.queue_free()))
	pj.free_after(1.8, kok)
	pj.free_after(1.8, pup)


# ------------------------------------------------------------------ mor zehir: ağızdan çıkar, ağırlaşıp aşağı çöker
static func zehir_bulut(pj, p: Vector3, d: Vector3, n: int, sn: float, r: float, yol: float, cok: float) -> void:
	var T := []
	for i in n:
		T.append([(d + Vector3(randf_range(-0.35, 0.35), randf_range(-0.2, 0.3), randf_range(-0.35, 0.35))).normalized(), randf_range(0.5, 1.0), randf_range(0.75, 1.25), sn * 0.28 * i / n])
	LazyFx.g("IburiV2").duman(pj, n, sn, func(i: int, el: float) -> Array:
		var q = T[i]
		var u := clampf((el - q[3]) / (sn * 0.72), 0.0, 1.0)
		var k := 1.0 - pow(1.0 - u, 2.2)
		return [p + (q[0] as Vector3) * yol * q[1] * k + Vector3.DOWN * cok * u * u, Vector3(1.15, 0.85, 1.15) * r * q[2] * (0.35 + 0.95 * k), Vector3.ZERO, clampf(0.75 - 0.55 * u + 0.1 * q[1], 0.0, 1.0), (smoothstep(0.45, 1.0, u) if u > 0.0 else 1.0), 0.0], ZHR)


# ================================================================== 280 Kikō Junbū
static func kiko_junbu(pj, c: Node3D, t: Node3D) -> void:
	var d: Vector3 = pj.fwd(c, t)
	var root = Node3D.new()
	pj.scene_add(root, pj.gp(c.global_position + d * 1.6))
	root.global_basis = _bak(d)
	yonet(pj, c, 6.0)
	var KO := []
	for k in 2:   # iki iri ön kol yan yana kalkar; ikincisi yarım vuruş sonra kilitlenir
		var sg := 1.0 if k == 0 else -1.0
		var ko = Node3D.new()
		root.add_child(ko)
		var m = K.parca("kalkanR" if k == 0 else "kalkanL")
		ko.add_child(m)
		ko.position = Vector3(sg * 0.95, -1.9, 0)
		ko.rotation = Vector3(-1.2, 0, -sg * 0.5)
		var tw = ko.create_tween()
		tw.tween_interval(0.06 * k + 0.001)
		tw.tween_property(ko, "position", Vector3(sg * 0.30, -0.05, 0), 0.15).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		tw.parallel().tween_property(ko, "rotation", Vector3.ZERO, 0.17).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		KO.append(ko)
	var PN := []
	for q in [[0.0, 0.98, 0], [-0.66, 0.98, 1], [0.66, 0.98, 2], [0.0, 1.78, 3]]:   # açılan paneller: önce ortadaki aralık, sonra yanlar
		var me = Node3D.new()
		root.add_child(me)
		me.position = Vector3(float(q[0]) - 0.23, q[1], -0.24)
		var pa = K.parca("panel")
		me.add_child(pa)
		pa.position.x = 0.23
		if q[2] == 3:
			me.scale = Vector3(1.0, 0.62, 1.0)
		var h: Vector3 = me.scale
		me.rotation.y = 2.7
		me.scale = h * 0.02
		var tw = me.create_tween()
		tw.tween_interval(0.20 + 0.06 * int(q[2]))
		tw.tween_property(me, "scale", h, 0.03)
		tw.tween_property(me, "rotation:y", [0.0, -0.45, 0.45, 0.0][q[2]], 0.14).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		tw.tween_callback(func(): Sfx.play("th_wood", root.global_position, 1.3 + 0.1 * int(q[2]), 0.4))
		PN.append(me)
	pj.after(0.24, func():
		if is_instance_valid(root):
			K.kiymik(pj, root.to_global(Vector3(0, 1.2, -0.3)), 9, 3.4)
			Y._toz(pj, root.global_position + UP * 0.15, 1.3, 0.5, UP * 0.2, Y.YER, 0.6))
	var B := []
	for k in 4:   # panel aralarından açılan bıçaklar (kapalıyken görünmez)
		var b = K.parca("bicak")
		root.add_child(b)
		b.position = Vector3([-0.62, 0.62, -0.32, 0.32][k], [0.75, 0.75, 1.35, 1.35][k], -0.22)
		b.basis = _saplan(Vector3([-0.8, 0.8, -0.25, 0.25][k], 0.05, -1.0))
		b.visible = false
		B.append(b)
	var EM := [0.05, 0.15]
	for k in 6:
		var ko: Node3D = KO[k % 2]
		var kk := [ko]
		var so := [root.global_position + UP]
		var yy := 0.35 + 0.55 * (k / 2)
		K.tel(pj, K.parmak(c, k + 1 if k < 4 else k + 2), func() -> Vector3:
			var x = VFX.canli(kk)
			if x != null and x.is_inside_tree():
				so[0] = x.global_transform * Vector3(0, yy, 0.15)
			return so[0], 6.0, {"ger": func(el): return 1.0 - 0.6 * smoothstep(0.3, 0.8, el)})
	emir(pj, c, 0.02)
	emir(pj, c, 0.2)
	var rw = weakref(root)
	pj.every(6.0, 0.1, func(i, _k):
		var r = rw.get_ref()
		if r == null:
			return
		for n in pj.get_tree().current_scene.get_children():
			if n is Projectile and not n.dead and Combat.hostile(c, n.shooter) and n.global_position.distance_to(r.global_position + UP * 1.5) < 2.8:
				var gp_: Vector3 = n.global_position
				var yk: Vector3 = r.to_global(Vector3(clampf(r.to_local(gp_).x, -0.8, 0.8), clampf(r.to_local(gp_).y, 0.4, 2.0), -0.32))
				I.nokta(pj, yk, 0.22, CELIK, 0.02, 0.02, 0.12, {"yildiz": 1.0})
				K.kiymik(pj, yk, 5, 3.2)
				for me in PN:   # çarpılan panel içe esner
					if is_instance_valid(me) and me.global_position.distance_to(yk) < 0.9:
						var z0: float = me.position.z
						var w = me.create_tween()
						w.tween_property(me, "position:z", -0.16, 0.03)
						w.tween_property(me, "position:z", -0.24, 0.14)
				Sfx.play("block", gp_, 1.2, 0.5)
				n.queue_free()
		if i % 6 == 0:
			var near = pj.enemies_near(c, r.global_position, 2.6)
			if not near.is_empty():
				emir(pj, c)
				for b in B:
					if is_instance_valid(b):
						b.visible = true
						b.scale = Vector3(1, 0.05, 1)
						var w = b.create_tween()
						w.tween_property(b, "scale", Vector3.ONE * 1.35, 0.05).set_trans(Tween.TRANS_EXPO)
						w.tween_interval(0.18)
						w.tween_property(b, "scale", Vector3(1, 0.05, 1), 0.10)
						w.tween_callback(func(): b.visible = false)
			for e in near:
				pj.hit(c, e.global_position + UP, 0.9, pj.inf(c, "kiko_junbu", 0.3, {"knock": 8.0, "kind": "heavy", "burn": 1.5})), func():
		var r = rw.get_ref()
		if r == null:
			return
		for me in PN:
			if is_instance_valid(me):
				me.create_tween().tween_property(me, "rotation:y", 2.7, 0.14)
		for k in 2:
			var ko: Node3D = KO[k]
			if is_instance_valid(ko):
				var tw = ko.create_tween().set_parallel()
				tw.tween_property(ko, "position", Vector3((0.95 if k == 0 else -0.95), -2.1, 0), 0.26).set_delay(0.08).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
				tw.tween_property(ko, "rotation:x", -1.2, 0.26).set_delay(0.08)
		pj.after(0.18, func():
			for me in PN:
				if is_instance_valid(me):
					me.queue_free())
		Y._toz(pj, r.global_position + UP * 0.15, 1.1, 0.5, UP * 0.2, Y.YER, 0.5))
	pj.free_after(6.5, root)
	K.ses(c.global_position, 0.8)


# ================================================================== 281 Kugutsu no Jutsu
static func kugutsu_no_jutsu(pj, c: Node3D, _t: Node3D) -> void:
	var L = ClanConstruct.spawn(c, "puppet", 1, Jutsu._jd("kugutsu_no_jutsu"))
	if not (L is Array) or L.is_empty():
		return
	var u = L[0]
	var k: Node3D = u.kukla
	# teller kuklanın kendi sisteminden: her parmak ayrı eklem (baş, bilek, omuz, bilek, omuz). Parmaklar sırayla kapanır, eklem bir an sonra cevap verir
	var S := [["bas", Vector3(18, 26, 0)], ["ustR0", Vector3(112, 0, 40)], ["onR0", Vector3(96, 0, 0)], ["elR0", Vector3(-40, 0, 0)], ["ustL0", Vector3(112, 0, -40)], ["onL0", Vector3(96, 0, 0)]]
	var ku := [k]
	for i in S.size():
		var t0 := 0.42 + i * 0.07
		emir(pj, c, t0)
		pj.after(t0 + 0.06, func():
			var x = VFX.canli(ku)
			if x != null:
				K.poz(x, {S[i][0]: S[i][1]}, 0.12, 0.0)
				Sfx.play("clink", x.global_position + UP, 1.5 + 0.1 * i, 0.22))
	pj.after(1.0, func():
		var x = VFX.canli(ku)
		if x != null:
			K.poz(x, K.DUR, 0.22, 0.05))


# ================================================================== 282 Shirohigi: Jikki Chikamatsu no Shū
static func shirohigi_jikki_chikamatsu_no_shu(pj, c: Node3D, _t: Node3D) -> void:
	var d: Vector3 = pj.fwd(c, _t)
	var x := d.cross(UP).normalized()
	var o: Vector3 = c.global_position
	# elden açılan uzun beyaz parşömen: yay çizip önde gerilir, onlar bunun iki kıyısından doğar
	for k in 2:
		var sg := 1.0 if k == 0 else -1.0
		I.serit(pj, 0.95, 0.24, [Color("8E8272"), Color("E9E1CF"), Color("FFFDF4")], func(u: float) -> Array:
			var a := smoothstep(0.0, 0.32, u)
			var b := smoothstep(0.62, 1.0, u)
			var q := []
			for i in 24:
				var s := lerpf(b, a, i / 23.0)
				q.append(o + UP * (1.15 + 0.55 * s + 0.10 * sin(s * 11.0 + u * 7.0)) + d * (0.5 + 1.3 * sin(s * PI * 0.55)) + x * sg * 3.4 * s)
			return q if a - b > 0.04 else [], {"incel": 0.0, "mod": 1.0})
	Sfx.play("th_paper", o, 1.0)
	var L = ClanConstruct.spawn(c, "puppet", 4, Jutsu._jd("shirohigi_jikki_chikamatsu_no_shu"))
	for u in L:
		K.par(u.kukla, "kumas", 1.0)
	var tt = pj.tg(c, _t, 26.0)
	var cen: Vector3 = tt.global_position if tt else o + d * 9.0
	yonet(pj, c, 1.5)
	for i in 6:   # on silüetin kalan altısı: iki yükseklikte saldırıp kapanır (vuruşu dördü yapar)
		pj.after(0.10 + 0.05 * i, func():
			var k = K.kur(i % 2, 0.96)
			var ust := i % 2 == 0
			var sag := (float(i) - 2.5) / 2.5
			var p0: Vector3 = o + d * 1.6 + x * sag * 3.6 + UP * (3.0 if ust else 0.15)
			I.koy(pj, k, p0)
			k.global_basis = _bak(Y_duz(cen - p0))
			K.par(k, "kumas", 1.0)
			K.belir(pj, k, 0.18, not ust)
			teller(pj, c, [[[0, 1, 2, 7, 8, 9][i], k, "bas"]], 1.15, [0.42])
			emir(pj, c, 0.36)
			var yan := x * sag * 2.4
			var son: Vector3 = cen + yan * 0.55 - Y_duz(cen - p0) * 0.9 + UP * (1.5 if ust else 0.1)
			var kk := [k]
			pj.after(0.40, func():
				var q = VFX.canli(kk)
				if q == null:
					return
				K.poz(q, {"ustR0": Vector3(150, 0, 30), "ustL0": Vector3(150, 0, -30), "govde": Vector3(12, 0, 0), "butR": Vector3(-30, 0, 4), "butL": Vector3(-46, 0, -4)}, 0.10, 0.01)
				var tw = q.create_tween()
				tw.tween_method(func(u: float): q.global_position = p0.lerp(son, u) + UP * (0.6 if ust else 0.25) * sin(u * PI), 0.0, 1.0, 0.20).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
				tw.tween_callback(func():
					K.poz(q, {"ustR0": Vector3(56, 0, -22), "onR0": Vector3(6, 0, 0), "ustL0": Vector3(56, 0, 22), "onL0": Vector3(6, 0, 0), "govde": Vector3(-26, 0, 0)}, 0.08, 0.02)
					_kesik(pj, son + UP * 1.0 + (cen - son).normalized() * 0.5, (cen - son).normalized(), 1.1)
					Sfx.play("slash", son, 1.1 + 0.08 * i, 0.35))
				pj.after(0.52, func(): K.git(pj, VFX.canli(kk)))))


# ================================================================== 283 Doku Kiri
## c'nin ayakta savaşan kuklası; birden çoksa hedefe en yakını
static func savas_kuklasi(c: Node3D, t):
	var en = null
	var ed := INF
	var m: Vector3 = t.global_position if t != null and is_instance_valid(t) else c.global_position
	for u in c.get_tree().get_nodes_in_group("clan_construct"):
		if u.kind != "puppet" or u.owner_f != c or u.dead or u.limp_t > 0.0 or u.kukla == null or not is_instance_valid(u.kukla):
			continue
		var l: float = u.global_position.distance_squared_to(m)
		if l < ed:
			ed = l
			en = u
	return en


static func shirogane_doku_kiri(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.0)
	var d: Vector3 = pj.fwd(c, t)
	yonet(pj, c, 2.0)
	# savaşan kuklası varsa zehri O, durduğu yerden üfler (oyuncu bildirimi 2027-01-01: kukla yanıma ışınlanıp önüme atıyor)
	var sv = savas_kuklasi(c, t)
	var yer: Vector3 = c.global_position
	var uz := 6.0
	var pup
	if sv != null:
		pup = sv.kukla
		yer = sv.global_position
		var h = t if t != null and is_instance_valid(t) else sv.tgt
		if h != null and is_instance_valid(h):
			var fk: Vector3 = h.global_position - yer
			fk.y = 0.0
			if fk.length() > 0.3:
				d = fk.normalized()
				uz = clampf(fk.length(), 2.5, 6.0)
		else:
			d = sv.face_dir()
		sv.facing = atan2(-d.x, -d.z)
		sv.cd = maxf(sv.cd, 1.0)   # üflerken vurmaz
	else:
		pup = K.kur(0, 1.0)
		I.koy(pj, pup, pj.gp(c.global_position + d * 1.8) + UP * 0.12)
		pup.global_basis = _bak(d)
		K.belir(pj, pup, 0.20)
		teller(pj, c, [[1, pup, "bas"], [2, pup, "cene"], [0, pup, "ustR0"], [6, pup, "elL0"], [7, pup, "ustL0"]], 2.2, [0.16, 0.30])
	emir(pj, c, 0.12)
	emir(pj, c, 0.27)
	pj.after(0.16, func():   # çene ilk kademe: yarı açılır, durur
		K.poz(pup, {"cene": Vector3(-24, 0, 0), "bas": Vector3(10, 0, 0), "govde": Vector3(10, 0, 0)}, 0.08, 0.0)
		Sfx.play("clink", pup.global_position + UP * 1.7, 1.2, 0.5))
	pj.after(0.27, func():   # ikinci kademe: menteşeden sonuna düşer, baş öne eğilir
		K.poz(pup, {"cene": Vector3(-62, 0, 0), "bas": Vector3(-8, 0, 0), "govde": Vector3(-16, 0, 0), "ustR0": Vector3(-24, 0, 40), "ustL0": Vector3(-24, 0, -40)}, 0.09, 0.0)
		Sfx.play("clink", pup.global_position + UP * 1.7, 0.9, 0.6))
	var kp := [pup]
	pj.after(0.3, func():
		var p = VFX.canli(kp)
		var ag: Vector3 = (K.p(p, "cene").global_position + d * 0.12) if p != null else yer + UP * 1.6 + d * 1.9
		var yr: Vector3 = pj.gp(yer + d * uz)
		for k in 6:
			pj.after(k * 0.08, func():
				var q = VFX.canli(kp)
				var a: Vector3 = (K.p(q, "cene").global_position + d * 0.12) if q != null else ag
				zehir_bulut(pj, a, (yr + UP * 0.9 - a).normalized().rotated(UP, sin(k * 2.1) * 0.22), 6, 1.5, 0.42 + 0.07 * k, 3.2 + 0.5 * k, 0.55))
		# önde çöken ağır bulut: tabanı geniş, üstü alçalarak yere yatar
		var T := []
		for i in 34:
			var an := i * 2.4
			T.append([Vector3(cos(an), 0, sin(an)) * 4.4 * sqrt((i + 0.5) / 34.0), randf_range(0.7, 1.25), randf(), randf_range(0.0, 0.55)])
		var kc := [c]
		LazyFx.g("IburiV2").duman(pj, 34, 3.5, func(i: int, el: float) -> Array:
			var q = T[i]
			var u := clampf((el - 0.25 - q[3]) / 3.0, 0.0, 1.0)
			var gel := smoothstep(0.0, 0.22, u)
			var h := lerpf(1.15 * q[1], 0.22, smoothstep(0.05, 0.75, u))
			var pz: Vector3 = ag.lerp(yr + (q[0] as Vector3), gel) if gel < 1.0 else yr + (q[0] as Vector3)
			pz += Vector3(sin(el * 0.7 + i), 0, cos(el * 0.6 + i * 1.3)) * 0.18
			pz.y = lerpf(ag.y, yr.y + h, gel)
			var r: float = 0.92 * q[1] * (0.25 + 0.75 * gel)
			return [pz, Vector3(r * 1.25, r * lerpf(0.85, 0.42, smoothstep(0.1, 0.8, u)), r * 1.25), Vector3.ZERO, 0.62 - 0.40 * u + 0.18 * q[2], (smoothstep(0.62, 1.0, u - 0.12 * q[2]) if u > 0.0 else 1.0), 0.0], ZHR)
		I.leke(pj, yr, 4.2, [Color("2A1636"), Color("4E2A62"), Color("7E4E98")], 0.7, 2.2, 0.7)
		pj.every(3.0, 0.5, func(_i, _k):
			if VFX.canli(kc) == null:
				return
			for e in pj.enemies_near(c, yr, 5.0):
				if is_instance_valid(e) and not e.is_dead():
					e.take_hit(pj.inf(c, "shirogane_doku_kiri", 0.2, {"knock": 0.0, "kind": "light", "poison": 3.0})), Callable()))
	if sv == null:
		pj.after(2.2, func(): K.git(pj, VFX.canli(kp)))
	else:
		pj.after(1.1, func():
			var q = VFX.canli(kp)
			if q != null:
				K.poz(q, K.DUR, 0.2, 0.0))
	Sfx.play("smoke", yer, 0.8)


# ================================================================== 284 Sanbō Kyūkai
static func sanbo_kyukai(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.0)
	pj.anim(c, "cast", 1.0)
	var tt = pj.tg(c, t, 22.0)
	var cen: Vector3 = pj.gp(tt.global_position if tt else c.global_position + c.face_dir() * 8.0)
	var L = ClanConstruct.spawn(c, "puppet", 3, Jutsu._jd("sanbo_kyukai"))
	var U: Array = L if L is Array else []
	var KO := []
	for k in U.size():
		var a := TAU * k / 3.0 + 0.5
		KO.append(pj.gp(cen + Vector3(cos(a), 0, sin(a)) * 4.5))
		if not is_instance_valid(U[k]):
			continue
		var u = U[k]
		u.global_position = pj.gp(cen + Vector3(cos(TAU * k / 3.0), 0, sin(TAU * k / 3.0)) * 4.5)
		KO[k] = u.global_position
		u.facing = atan2(-(cen - u.global_position).x, -(cen - u.global_position).z)
		u.vis.rotation.y = u.facing
		var ku := [u.kukla]
		pj.after(0.26 + 0.05 * k, func():   # üç ağız ortaya döner, çene düşer, kollar ağzın iki yanında huni olur
			var x = VFX.canli(ku)
			if x != null:
				K.poz(x, {"cene": Vector3(-66, 0, 0), "bas": Vector3(-14, 0, 0), "govde": Vector3(-20, 0, 0), "ustR0": Vector3(96, 0, 46), "onR0": Vector3(20, 0, 0), "ustL0": Vector3(96, 0, -46), "onL0": Vector3(20, 0, 0)}, 0.12, 0.03)
				Sfx.play("clink", x.global_position + UP * 1.6, 1.0 + 0.1 * k, 0.5))
		pj.after(3.05, func():
			var x = VFX.canli(ku)
			if x != null:
				K.poz(x, K.DUR, 0.2, 0.04))
	Sfx.play("wind", cen, 0.6)
	var dur := 2.6
	const TOZ := [Color("3A281E"), Color("80583A"), Color("B98F66")]
	pj.after(0.4, func():
		# toz çizgileri: üç kenarın dışından üçgenin boşluğuna; dönerek daralır, ortada yukarı kıvrılır
		for i in 30:
			var kn := i % 3
			var f := randf()
			var h := randf_range(0.12, 1.5)
			var s0 := randf_range(0.0, dur - 0.6)
			var dk: Vector3 = (KO[kn] as Vector3).lerp(KO[(kn + 1) % 3], 0.12 + 0.76 * f) if KO.size() == 3 else cen + Vector3(cos(i), 0, sin(i)) * 4.0
			var ds: Vector3 = dk + Y_duz(dk - cen) * randf_range(1.6, 3.8)
			pj.after(s0, func():
				I.serit(pj, 0.60, randf_range(0.10, 0.24), TOZ, func(u: float) -> Array:
					var o := []
					for j in 12:
						var q := clampf(u * 1.35 - 0.35 + 0.35 * j / 11.0, 0.0, 1.0)
						var e := q * q * (1.6 - 0.6 * q)
						var v: Vector3 = (ds - cen).rotated(UP, 1.15 * e)
						o.append(cen + v * (1.0 - 0.95 * e) + UP * lerpf(h, 0.9, e))
					return o, {"sa": func(u: float, _s): return smoothstep(0.0, 0.15, u) * (1.0 - smoothstep(0.7, 1.0, u))}))
		for k in KO.size():   # her ağızdan ortaya uzanan nefes çizgisi
			var ag: Vector3 = (KO[k] as Vector3) + UP * 1.6 + Y_duz(cen - KO[k]) * 0.35
			for w in 2:
				I.serit(pj, dur, 0.09, TOZ, func(u: float) -> Array:
					var o := []
					var x := Y_duz(cen - ag).cross(UP)
					for j in 18:
						var q := j / 17.0
						o.append(ag.lerp(cen + UP * 0.9, 1.0 - q) + (x * cos(q * 8.0 + u * 26.0 + w * PI) + UP * sin(q * 8.0 + u * 26.0 + w * PI)) * 0.30 * sin(q * PI) * (0.4 + 0.6 * q))
					return o, {"sa": func(u: float, s: float): return smoothstep(0.0, 0.08, u) * (1.0 - smoothstep(0.92, 1.0, u)) * (0.35 + 0.65 * sin(PI * fposmod(s * 2.0 + u * 7.0, 1.0)))})
		preload("res://scripts/world/yer_izi.gd").ekle(cen, 4.0, 3, 12.0, Vector3.ZERO)
		pj.every(dur, 0.1, func(i, _k):
			if i % 3 == 0:
				var a := randf() * TAU
				var y := Vector3(cos(a), 0, sin(a))
				Y._toz(pj, pj.gp(cen + y * randf_range(2.0, 4.0)) + UP * 0.12, 0.5, 0.5, -y * 3.4, Y.YER, 0.5)
			for e in pj.enemies_near(c, cen, 9.0):
				var dd = cen - e.global_position
				dd.y = 0
				if dd.length() > 0.6 and e is CharacterBody3D:
					e.velocity = dd.normalized() * minf(14.0, dd.length() * 4.0) + Vector3.UP * 1.5
				if dd.length() < 1.6 and randf() < 0.25:
					e.take_hit(pj.inf(c, "sanbo_kyukai", 0.12, {"knock": 0.0, "kind": "crush", "pierce_guard": true})), func():
			var back = (cen - c.global_position)
			back.y = 0
			back = back.normalized()
			for e in pj.enemies_near(c, cen, 3.0):
				e.take_hit(pj.inf(c, "sanbo_kyukai", 0.8, {"knock": 18.0, "launch": 6.0, "dir": back, "kind": "heavy", "hitstop": 0.08}))
			for q in 5:   # toplanan toz tek yöne püskürür
				Y._toz(pj, cen + UP * (0.5 + 0.2 * q) + back * 0.4 * q, 0.9 + 0.15 * q, 0.6, back * (6.0 + q) + UP * 1.2, Y.YER, 0.6)
			for q in 7:
				var y: Vector3 = (back + Vector3(randf_range(-0.35, 0.35), randf_range(0.0, 0.45), randf_range(-0.35, 0.35))).normalized()
				LazyFx.g("IntonV2").ciz(pj, cen + UP * 0.8 + y * 0.5, cen + UP * 0.8 + y * randf_range(2.6, 4.2), 0.24, 0.12, TOZ)
			K.kiymik(pj, cen + UP * 0.7, 10, 7.0)
			pj.shake(0.6)))


# ================================================================== 285 Kugutsu Modoki
static func kugutsu_modoki(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.5)
	var tt = pj.tg(c, t, 20.0)
	var f: Vector3 = pj.fwd(c, tt)
	var from: Vector3 = c.global_position + UP * 1.15 + f * 0.6
	var dir: Vector3 = (tt.global_position + UP * 1.15 - from).normalized() if pj.live(tt) else f
	var kn = Node3D.new()   # küçük kukla: iki kolu öne uzanmış, eli kıskaç
	var k = K.kur(1, 0.30)
	kn.add_child(k)
	k.position.y = -0.36
	K.dur(k, K.DUR)
	K.dur(k, {"ustR0": Vector3(96, 0, 14), "onR0": Vector3(12, 0, 0), "ustL0": Vector3(96, 0, -14), "onL0": Vector3(12, 0, 0), "govde": Vector3(-34, 0, 0), "bas": Vector3(26, 0, 0), "butR": Vector3(-40, 0, 3), "butL": Vector3(-52, 0, -3), "baldirR": Vector3(-14, 0, 0), "baldirL": Vector3(-20, 0, 0)})
	for sd in ["R0", "L0"]:
		K.p(k, "el" + sd).scale = Vector3.ONE * 1.8
	var kk := [k]
	var so := [from]
	K.tel(pj, K.parmak(c, 1), func() -> Vector3:
		var x = VFX.canli(kk)
		if x != null and x.is_inside_tree():
			so[0] = K.p(x, "bas").global_position
		return so[0], 1.2, {"var": func() -> bool: return VFX.canli(kk) != null, "ger": func(_e): return 0.7})
	var land = func(_p: Vector3, who: Node3D) -> void:
		if who != null and pj.live(who):
			_sac_ger(pj, c, who)
	var pr = pj.shot(c, from, dir, 21.0, kn, pj.inf(c, "kugutsu_modoki", 0.04, {"knock": 0.0, "kind": "light", "hitstop": 0.0, "melee": false}), tt if pj.live(tt) else null, false, 1.25, land)
	pr.homing_turn = 3.2
	pr.radius = 0.32
	K.ses(from, 1.6, 0.6)


## Pençe saç telini kavrayıp gerer: kukla geri çekildikçe tel uzar, kopunca elde toplanır
static func _sac_ger(pj, c: Node3D, x: Node3D) -> void:
	var bs = ClanJutsu.body_scale(x)
	var bas_: Vector3 = I.kemik(x, "Head", 0.9) + UP * 0.16 * bs
	var yn := Y_duz(c.global_position - x.global_position)
	var kn = Node3D.new()
	I.koy(pj, kn, bas_ + yn * 0.30 * bs)
	kn.global_basis = _bak(-yn)
	var k = K.kur(1, 0.30)
	kn.add_child(k)
	k.position = Vector3(0, -0.36, 0.12)
	K.dur(k, K.DUR)
	K.dur(k, {"ustR0": Vector3(110, 0, -8), "onR0": Vector3(4, 0, 0), "ustL0": Vector3(60, 0, -30), "onL0": Vector3(40, 0, 0), "govde": Vector3(-10, 0, 0)})
	K.p(k, "elR0").scale = Vector3.ONE * 2.0
	const SAC := [Color("1E1418"), Color("5A3E36"), Color("C89A74")]
	var kk := [k]
	var kx := [x]
	var s := {"u": 0.0, "uc": bas_}
	K.poz(k, {"ustR0": Vector3(58, 0, -8), "onR0": Vector3(74, 0, 0), "govde": Vector3(22, 0, 0)}, 0.20, 0.02, 0.05)
	var b0: Vector3 = kn.global_position
	kn.create_tween().tween_property(kn, "global_position", b0 + yn * 0.75 * bs + UP * 0.18, 0.28).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	I.serit(pj, 0.42, 0.026, SAC, func(u: float) -> Array:
		var q = VFX.canli(kk)
		var e = VFX.canli(kx)
		if q != null and q.is_inside_tree():
			s["uc"] = K.p(q, "elR0").global_transform * Vector3(0, -0.12, 0)
		var a: Vector3 = (I.kemik(e, "Head", 0.9) + UP * 0.16 * bs) if e != null else bas_
		a = a.lerp(s["uc"], smoothstep(0.80, 1.0, u))   # kopar, ucu pençeye döner
		var o := []
		for i in 9:
			var w := i / 8.0
			o.append(a.lerp(s["uc"], w) + Vector3.DOWN * 0.10 * sin(w * PI) * (1.0 - smoothstep(0.1, 0.5, u)))
		return o, {"incel": 0.3})
	var m = x.get("model")
	if m != null and is_instance_valid(m) and m.get("overlay") != null:
		m.overlay.hit_react(Vector3(yn.x, 0, yn.z), 0.5, 0, 0.0)
	Sfx.play("clink", bas_, 1.9, 0.5)
	pj.after(0.45, func():
		if is_instance_valid(kn):
			K.git(pj, k, 0.2)
		if pj.live(c) and pj.live(x):
			_devral(pj, c, x))
	pj.free_after(1.2, kn)


static func _devral(pj, c: Node3D, tt: Node3D) -> void:
	var dusman = tt is Enemy and not (tt is Boss)
	var dur := 7.0 if dusman else 1.8
	var sid := 0
	if dusman:
		sid = Combat.sway(tt, String(c.team), dur + 0.5)
	else:
		pj.st(tt, "bind", dur)
	pj.st(tt, "stun", 0.3)
	Combat.popup_text(tt.global_position + Vector3.UP * 2.5, "Kukla oldu!", Color(0.85, 0.72, 1.0))
	Sfx.play("seal", c.global_position, 1.3, 0.7)
	yonet(pj, c, minf(dur, 1.6))
	emir(pj, c, 0.02)
	# kuklanın duruşu hedefe geçer: dirsekler tele asılı, ön kollar ve baş boşta sallanır
	var AR = {"RightUpperArm": Vector3(-0.92, 0.32, 0.12), "RightLowerArm": Vector3(-0.15, -0.95, 0.25)}
	var AL = {"LeftUpperArm": Vector3(0.92, 0.32, 0.12), "LeftLowerArm": Vector3(0.15, -0.95, 0.25)}
	var BR = {"RightUpperArm": Vector3(-0.70, -0.45, 0.40), "RightLowerArm": Vector3(-0.10, -0.75, 0.65)}
	var BL = {"LeftUpperArm": Vector3(0.70, -0.45, 0.40), "LeftLowerArm": Vector3(0.10, -0.75, 0.65)}
	J.poz(pj, tt, 1.05, 0.3, [J.K(0.0, 0.0, 0.0, 0.0, BR, BL, LG.FIGHT), J.K(0.10, 0.05, 0.0, 14.0, AR, AL, LG.STEPIN), J.K(0.75, 0.08, 6.0, 20.0, AR, AL, LG.STEPIN), J.K(1.05, 0.0, 0.0, 0.0, BR, BL, LG.FIGHT)])
	var over := {"v": false}
	var KM := ["Head", "RightLowerArm", "LeftLowerArm", "RightLowerLeg", "LeftLowerLeg"]
	for k in 5:
		var kt := [tt]
		var so := [tt.global_position + UP]
		var bn: Callable = J.kon(pj, tt, KM[k], dur + 0.2)
		K.tel(pj, K.parmak(c, k), func() -> Vector3:
			if VFX.canli(kt) != null:
				so[0] = (bn.call() as Transform3D).origin
			return so[0], dur, {"var": func() -> bool: return not over["v"], "ger": func(el): return 1.0 - smoothstep(0.2, 0.6, el)})
	var kc := [c]
	var kt2 := [tt]
	var release = func() -> void:
		if over["v"]:
			return
		over["v"] = true
		var b = VFX.canli(kt2)
		if dusman and pj.live(b):
			Combat.unsway(b, sid)
			pj.st(b, "stun", 0.8)
	pj.every(dur, 0.1, func(_i: int, _u: float) -> void:
		var a = VFX.canli(kc)
		var b = VFX.canli(kt2)
		if over["v"]:
			return
		if not pj.live(a) or not pj.live(b) or (a.has_method("has_status") and (a.has_status("stun") or a.has_status("bind"))):
			release.call(), release)
