extends RefCounted
## Raiton grup 16. Görünen her şey Blender'dan: plan/blender/raiton/grup_q.py (2. tur canlı şimşek dili).
## Hasar, menzil, süre, sersemletme eski kayıttaki (RaitonFXE/F) değerlerle; yalnız görünüş ve ses yeni.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")
const G1 = preload("res://scripts/combat/fx/raiton_g1.gd")
const MOR := Color(0.75, 0.55, 1.0)
const MAVI := Color(0.65, 0.8, 1.0)
const BEYAZ := Color(0.85, 0.95, 1.0)


static func _tut(c: Node3D, id: String, sn: float, el := "Right") -> Node3D:   # oyundaki silah modeli ele (Blender silahı varsa o)
	var m = c.get("model")
	return m.hold_temp(id, sn, el) if m != null and m.has_method("hold_temp") else null


static func _bag(pj: PathJutsu, c: Node3D, id: String, ad: String, kemik: String, sn: float) -> void:
	var ba = pj.bone_attach(c, kemik)
	if ba:
		ba.add_child(KA.kur(id, ad, 1.0 / maxf(1.0, VFX.yog), {"omur": sn, "sonme": 0.1}))
		pj.free_after(sn + 0.1, ba)


# ================================================================ Raiton: Shiden (Hatake)
static func hatake_shiden(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "hatake_shiden"
	pj.busy(c, 0.9)
	var tt = pj.tg(c, t, 34.0)
	_bag(pj, c, ID, "topla", "RightHand", 0.6)
	pj.after(0.4, func():
		if not pj.live(c):
			return
		var from: Vector3 = pj.hand_pos(c, true)
		var d: Vector3 = pj.aim_at(c, tt, from)
		KA.koy(pj, KA.kur(ID, "orgu"), from, d)   # gerçek boy 30 m
		KA.koy(pj, KA.kur(ID, "catal"), from + d * 30.0, d)
		G1._isik(pj, from + d * 2.0, 6.0, 10.0, 0.3, MOR)
		for e in Combat.hit_zone(c, from - Vector3.UP * 1.2, d, 30.0, 8.0, 2.0, pj.inf(c, ID, 1.8, {"knock": 10.0, "kind": "heavy", "element": "raiton", "stun": 0.8})):
			if e is Node3D:
				G1._isabet(e, ID, 0.8))
	Sfx.play("chidori", c.global_position, 1.0)


# ================================================================ Raiton: Ikazuchi no Kiba (Raiga Kurosuki)
static func kurosuki_ikazuchi_kiba(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "kurosuki_ikazuchi_kiba"
	pj.busy(c, 0.8)
	if pj._held_or(c, "") != "kiba":   # elde gerçek Kiba yoksa iki Kiba belirir
		_tut(c, "kiba", 0.9, "Right")   # oyundaki Kiba modeli
		_tut(c, "kiba", 0.9, "Left")
	var tt = pj.tg(c, t, 24.0)
	var at: Vector3 = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 9.0)
	var top: Vector3 = at + Vector3.UP * 12.0
	for sag in [true, false]:   # iki namludan göğe dişli akım
		KA.koy(pj, KA.kur(ID, "yuksel", 1.0, {"omur": 0.9, "sonme": 0.1}), pj.hand_pos(c, sag), Vector3.FORWARD)
	KA.koy(pj, KA.kur(ID, "bulut", 1.0, {"omur": 1.3, "sonme": 0.25}), top, Vector3.FORWARD)
	for k in 5:
		pj.after(0.35 + k * 0.12, func():
			var p: Vector3 = pj.gp(at + Vector3(randf_range(-2.5, 2.5), 0, randf_range(-2.5, 2.5)))
			KA.koy(pj, KA.kur(ID, "dis"), p, Vector3.FORWARD.rotated(Vector3.UP, randf() * TAU))
			KA.iz(pj, ID, p, Vector2(4.4, 4.4), 8.0)
			G1._isik(pj, p + Vector3.UP * 2.0, 6.0, 10.0, 0.15, MAVI)
			RaitonLib.wet_shock(p + Vector3.UP * 0.4, 0.9)
			for e in pj.hit(c, p + Vector3.UP, 2.0, pj.inf(c, ID, 0.55, {"knock": 4.0, "kind": "heavy", "element": "raiton", "stun": 0.3})):
				if e is Node3D:
					G1._isabet(e, ID, 0.4))
	Sfx.play("thunder", at, 1.0)


# ================================================================ Raiton: Shiden Kago
static func shiden_kago(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "shiden_kago"
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 20.0)
	var d: Vector3 = pj._face(c, tt)
	pj.anim(c, "cast", 1.3)
	var cw: WeakRef = weakref(c)
	var at: Vector3 = pj.gp(tt.global_position if tt else c.global_position + d * 7.0)
	var olc: float = ClanJutsu.body_scale(tt) if tt else 1.0   # kafes 1.6 m yarıçapla üretildi, bedene göre eşit ölçek
	KA.koy(pj, KA.kur(ID, "in", olc), at, d)
	KA.koy(pj, KA.kur(ID, "kafes", olc, {"omur": 2.2, "sonme": 0.1}), at, d)
	KA.iz(pj, ID, at, Vector2(4.8, 4.8) * olc, 9.0, d)
	G1._isik(pj, at + Vector3.UP * 1.5, 6.0, 9.0, 2.2, MOR)
	Sfx.play("thunder", at, 1.0)
	var caught = []
	for e in pj.enemies_near(c, at, 1.6 * olc):
		caught.append(weakref(e))
		pj.st(e, "bind", 2.2)
	var tick = func(i, _k):
		var cc = cw.get_ref()
		if i % 6 == 0 and cc != null and pj.live(cc):
			for w in caught:
				var e = w.get_ref()
				if e != null and pj.live(e):
					e.take_hit(pj.inf(cc, ID, 0.2, {"knock": 0.0, "kind": "light", "element": "raiton", "hitstop": 0.0}))
	var close = func():
		var cc = cw.get_ref()
		KA.koy(pj, KA.kur(ID, "kapan", olc), at, d)
		Sfx.play("thunder", at, 1.3)
		if cc == null or not pj.live(cc):
			return
		for w in caught:
			var e = w.get_ref()
			if e != null and pj.live(e):
				e.take_hit(pj.inf(cc, ID, 0.7, {"knock": 6.0, "launch": 3.0, "kind": "heavy", "element": "raiton", "stun": 0.5, "hitstop": 0.08}))
				G1._isabet(e, ID, 0.8)
	pj.every(2.2, 0.12, tick, close)


# ================================================================ Kiri Ikazuchi
static func kiri_ikazuchi(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "kiri_ikazuchi"
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 20.0)
	var d: Vector3 = pj._face(c, tt)
	pj._yama_seal(c)
	var cw: WeakRef = weakref(c)
	var at: Vector3 = pj.gp(tt.global_position if tt else c.global_position + d * 7.0)
	const R := 6.0
	const DUR := 4.5
	KA.koy(pj, KA.kur(ID, "dogus"), at, d)
	KA.koy(pj, KA.kur(ID, "sis", 1.0, {"omur": DUR, "sonme": 0.4, "dogus": 0.4}), at, d)
	pj.every(DUR, 0.3, func(i, _k):
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var foes = pj.enemies_near(cc, at, R)
		for f in foes:
			if f.has_method("lose_target"):
				f.lose_target(0.5)
		if i % 2 == 0 and not foes.is_empty():   # sisin içinde birine yıldırım iner
			var e = foes[randi() % foes.size()]
			var p: Vector3 = e.global_position + Vector3.UP
			KA.koy(pj, KA.kur(ID, "in"), p, d)
			G1._isik(pj, p, 6.0, 9.0, 0.15, MAVI)
			Sfx.play("thunder", p, 1.1)
			e.take_hit(pj.inf(cc, ID, 0.45, {"knock": 1.0, "kind": "heavy", "element": "raiton", "stun": 0.3, "hitstop": 0.04}))
			G1._isabet(e, ID, 0.4)
		elif i % 3 == 1:
			var a := randf() * TAU
			KA.koy(pj, KA.kur(ID, "cak", 1.0, {"omur": 0.2, "sonme": 0.05}), at + Vector3(cos(a), 0.0, sin(a)) * randf_range(1.0, R * 0.8) + Vector3.UP * randf_range(0.5, 1.5), d))


# ================================================================ Raiden
static func raiden(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "raiden"
	pj.busy(c, 1.2)
	var tt = pj.tg(c, t, 18.0)
	var d: Vector3 = pj.fwd(c, t)
	var side: Vector3 = d.cross(Vector3.UP).normalized()
	var center: Vector3 = pj.gp(tt.global_position if tt else c.global_position + d * 7.0)
	_bag(pj, c, ID, "el", "RightHand", 1.2)
	var cl = pj.decoy(c, pj.gp(c.global_position + side * 1.5), 1.6)   # gölge klon
	if cl and cl.get("model"):
		cl.model.play("cast", 0.05, 1.0)
	if cl:
		_bag(pj, cl, ID, "el", "RightHand", 1.6)
	Sfx.play("chidori", c.global_position, 0.9)
	var cw: WeakRef = weakref(c)
	var clw: WeakRef = weakref(cl) if cl else weakref(null)
	var el = func(n) -> Vector3:
		return n.global_position + Vector3.UP * 1.2 + (n.face_dir() if n.has_method("face_dir") else d) * 0.4
	# ip: iki el arasında gerilen şimşek (4 m üretildi, boya göre eşit ölçek)
	var ip = KA.kur(ID, "ip", 1.0, {"omur": 1.4, "sonme": 0.1})
	pj.add_child(ip)
	ip.global_position = el.call(c)
	ip.tik = func(n, _dt):
		var a = cw.get_ref()
		var b = clw.get_ref()
		if a == null or b == null or not is_instance_valid(a) or not is_instance_valid(b) or not n.is_inside_tree():
			n.visible = false
			return
		var p0: Vector3 = el.call(a)
		var p1: Vector3 = el.call(b)
		var v := p1 - p0
		if v.length() < 0.2:
			return
		n.visible = true
		n.global_position = p0
		var up := Vector3.UP if absf(v.normalized().y) < 0.95 else Vector3.FORWARD
		n.global_basis = Basis.looking_at(v.normalized(), up).scaled(Vector3.ONE * (v.length() / 4.0))
	# ikisi hedefin iki yanından geçer
	pj.after(0.35, func():
		if not pj.live(c):
			return
		var a_end := pj.gp(center - side * 2.2 + d * 3.0)
		var b_end := pj.gp(center + side * 2.2 + d * 3.0)
		c.create_tween().tween_property(c, "global_position", a_end, 0.3).set_trans(Tween.TRANS_QUAD)
		pj.anim(c, "dash", 1.4)
		if cl and is_instance_valid(cl):
			cl.create_tween().tween_property(cl, "global_position", b_end, 0.3).set_trans(Tween.TRANS_QUAD)
		pj.after(0.18, func():
			var hit_any := false
			for e in pj.enemies_near(c, center, 3.2):
				hit_any = true
				pj.st(e, "bind", 2.2)
				e.take_hit(pj.inf(c, ID, 1.6, {"knock": 0.0, "kind": "heavy", "element": "raiton", "stun": 0.5, "bleed": 3.0}))
				KA.koy(pj, KA.kur(ID, "sar", 1.0, {"omur": 2.0, "sonme": 0.2}), pj.gp(e.global_position), d)   # ip hedefe sarılır
				G1._isabet(e, ID, 1.0)
			if hit_any:
				G1._isik(pj, center + Vector3.UP, 7.0, 10.0, 0.2, BEYAZ)
				RaitonLib.wet_shock(center + Vector3.UP, 1.4)
				pj.shake(0.5)
			Sfx.play("thunder", center, 1.2)))
