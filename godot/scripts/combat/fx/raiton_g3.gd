extends RefCounted
## Raiton grup 3. Görünen her şey Blender'dan: plan/blender/raiton/grup_d.py (2. tur canlı şimşek dili).
## Hasar, menzil, süre, sersemletme eski kayıttaki (RaitonFXA/B) değerlerle; yalnız görünüş ve ses yeni.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")
const G1 = preload("res://scripts/combat/fx/raiton_g1.gd")
const G2 = preload("res://scripts/combat/fx/raiton_g2.gd")
const MAVI := Color(0.45, 0.75, 1.0)


static func _mermi(id: String, ad: String, dir: Vector3, olcek := 1.0) -> Node3D:
	var n := Node3D.new()
	var d = KA.kur(id, ad, olcek)
	n.add_child(d)
	d.basis = Basis.looking_at(dir, Vector3.UP if absf(dir.normalized().y) < 0.98 else Vector3.RIGHT)
	return n


# ================================================================ Raiton: Hebi Ikazuchi
static func hebi_ikazuchi(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "raiton_hebi_ikazuchi"
	pj.busy(c, 0.7)
	var tt = pj.tg(c, t, 28.0)
	var from: Vector3 = pj.hand_pos(c, true)
	G2._el_yuk(pj, c, ID, 0.25)
	pj.after(0.2, func():
		if not pj.live(c):
			return
		var head := Node3D.new()
		var y = KA.kur(ID, "yilan", 1.6)
		head.add_child(y)
		var pr = pj.shot(c, from, pj.aim_at(c, tt, from), 22.0, head, pj.inf(c, ID, 1.4, {"knock": 10.0, "kind": "heavy", "element": "raiton", "stun": 0.8}), tt, false, 2.4, func(p, h):
			KA.koy(pj, KA.kur(ID, "isir", 1.1), p, Vector3.FORWARD)
			G1._isik(pj, p, 4.0, 8.0, 0.25, MAVI)
			var g := pj.gp(p)
			if p.y - g.y < 2.5:
				KA.iz(pj, ID, g, Vector2(3.2, 3.2) * VFX.yog, 5.0)
			RaitonLib.wet_shock(p, 1.0)
			if h is Node3D and h.has_method("take_hit"):
				G1._isabet(h, ID, 0.8))
		pr.homing_turn = 5.0
		var age = {"t": 0.0}
		pr.on_tick = func(p: Projectile, dt: float) -> void:
			age["t"] += dt
			p.vel = p.vel.rotated(Vector3.UP, sin(age["t"] * 14.0) * 0.08)
		var prw: WeakRef = weakref(pr)
		y.tik = func(n, _dt):   # başı gidiş yönüne
			var p2 = prw.get_ref()
			if p2 == null or p2.vel.length() < 0.1:
				return
			n.global_basis = Basis.looking_at(p2.vel, Vector3.UP if absf(p2.vel.normalized().y) < 0.98 else Vector3.RIGHT))
	Sfx.play("chidori", from, 1.2)


# ================================================================ Raiton: Hiraishin
static func hiraishin(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "raiton_hiraishin"
	pj.busy(c, 0.6)
	var tt = pj.tg(c, t, 24.0)
	var from: Vector3 = pj.hand_pos(c, true)
	var ad: Vector3 = pj.aim_at(c, tt, from)
	pj.shot(c, from, ad, 44.0, _mermi(ID, "ucus", ad), pj.inf(c, ID, 1.0, {"knock": 4.0, "kind": "heavy", "element": "raiton", "stun": 0.6}), null, false, 1.0, func(p, h):
		var hedef: bool = h is Node3D and pj.live(h)
		var g := pj.gp(p)
		var cb = KA.kur(ID, "cubuk", 1.0, {"omur": 1.6, "sonme": 0.2})
		if hedef:
			h.add_child(cb)
			cb.position = Vector3(0, 1.1, 0)
		else:
			KatonLib.put(pj, cb, p)
		cb.look_at(cb.global_position + ad, Vector3.UP if absf(ad.normalized().y) < 0.95 else Vector3.RIGHT)
		pj.after(0.12, func():   # çubuk yıldırımı çeker
			var q: Vector3 = h.global_position + Vector3.UP * 1.1 if hedef and pj.live(h) else p
			KA.koy(pj, KA.kur(ID, "cakma"), q, ad)
			G1._isik(pj, q + Vector3.UP * 2.0, 6.0, 12.0, 0.25, MAVI)
			if q.y - pj.gp(q).y < 2.5:
				KA.iz(pj, ID, pj.gp(q), Vector2(4.0, 4.0) * VFX.yog, 8.0)
			pj.shake(0.3)
			Sfx.play("thunder", q, 1.2))
		if hedef:
			pj.st(h, "stun", 1.5)
			G1._isabet(h, ID, 1.5)
		RaitonLib.wet_shock(p, 1.0))
	Sfx.play("thunder", from, 1.5, 0.5)


# ================================================================ Raiton: Jinraisen
static func jinraisen(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "raiton_jinraisen"
	pj.busy(c, 0.5)
	var tt = pj.tg(c, t, 30.0)
	var from: Vector3 = pj.hand_pos(c, true)
	G2._el_yuk(pj, c, ID, 0.18)
	pj.after(0.15, func():
		if not pj.live(c):
			return
		var ad: Vector3 = pj.aim_at(c, tt, from)
		var o = KA.kur(ID, "ok")
		KatonLib.put(pj, o, from)
		o.look_at(from + ad, Vector3.UP if absf(ad.normalized().y) < 0.98 else Vector3.RIGHT)
		G1._isik(pj, from, 6.0, 10.0, 0.15, MAVI)
		Combat.hit_zone(c, c.global_position, ad, 26.0, 5.0, 2.5, pj.inf(c, ID, 1.3, {"knock": 8.0, "kind": "heavy", "element": "raiton", "stun": 0.5}))
		if tt:
			var ip: Vector3 = tt.global_position + Vector3.UP
			KA.koy(pj, KA.kur(ID, "delik"), ip, ad)
			G1._isabet(tt, ID, 0.5)
			RaitonLib.wet_shock(ip, 1.0)
		Sfx.play("thunder", from, 1.8, 0.6))


# ================================================================ Raitoningu Sutorēto
static func raitoningu_sutoreto(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "raitoningu_sutoreto"
	var tt = pj.tg(c, t, 7.0)
	G2._el_yuk(pj, c, ID, 0.2)
	var d: Vector3 = pj._jump_at(c, tt, 0.0, 20.0 if tt else 5.0)
	pj.busy(c, 0.5)
	var g0 := pj.gp(c.global_position)
	pj.after(0.18, func():
		if not pj.live(c):
			return
		pj.anim(c, "cross", 2.0)
		var at: Vector3 = c.global_position + Vector3.UP * 1.2 + d * 1.3
		KA.koy(pj, KA.kur(ID, "yumruk"), pj.live_hand(c, true), d)
		var g1 := pj.gp(c.global_position)
		var yd := G1._yassi(g1 - g0)
		if g0.distance_to(g1) > 0.5:   # atılış boyunca yerde iki ince yanık çizgi
			KA.iz(pj, ID, (g0 + g1) * 0.5, Vector2(1.6, g0.distance_to(g1)), 5.0, yd)
		G1._isik(pj, at, 4.0, 7.0, 0.15, MAVI)
		RaitonLib.wet_shock(at, 1.0)
		for e in pj.hit(c, at, 1.8, pj.inf(c, ID, 1.5, {"knock": 18.0, "kind": "heavy", "element": "raiton", "stun": 0.5})):
			G1._isabet(e, ID, 0.5)
		pj.shake(0.25)
		Sfx.play("rai_eda_vurus", at))


# ================================================================ Raiton: Shichū Shibari
static func four_pillar_bind(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "four_pillar_bind"
	var tt = pj.tg(c, t, 20.0)
	pj.busy(c, 0.9)
	if tt == null:
		return
	var at := pj.gp(tt.global_position)
	var pts := []
	for k in 4:
		var a := k * TAU / 4.0 + PI * 0.25
		var q := pj.gp(at + Vector3(cos(a), 0, sin(a)) * 3.0)
		pts.append(q)
		var s = KA.kur(ID, "sutun", 1.0, {"omur": 4.8, "sonme": 0.3})
		KatonLib.put(pj, s, q - Vector3.UP * 5.5)
		var tw = s.create_tween()
		tw.tween_property(s, "global_position", q, 0.3).set_trans(Tween.TRANS_BACK)
		tw.tween_interval(4.0)
		tw.tween_property(s, "global_position", q - Vector3.UP * 5.5, 0.5)
		KA.koy(pj, KA.kur(ID, "kalk"), q, Vector3.FORWARD)
	pj.st(tt, "bind", 4.0)
	pj.after(0.3, func():   # sütunlar oturunca aralarında perde gerilir, tepelerde çatırtı
		for k in 4:
			var a: Vector3 = pts[k]
			var b: Vector3 = pts[(k + 1) % 4]
			var p = KA.kur(ID, "perde", 1.0 / maxf(1.0, VFX.yog), {"omur": 4.0, "sonme": 0.3, "boy": Vector3(1.0, 1.0, a.distance_to(b))})
			KatonLib.put(pj, p, a)
			p.look_at(Vector3(b.x, a.y, b.z), Vector3.UP)
			KA.koy(pj, KA.kur(ID, "tepe", 1.0, {"omur": 4.0, "sonme": 0.3}), a + Vector3.UP * 5.0, Vector3.FORWARD))
	var tw2: WeakRef = weakref(tt)
	var cw: WeakRef = weakref(c)
	pj.every(4.0, 0.5, func(_i, _k):
		var tx = tw2.get_ref()
		var cx = cw.get_ref()
		if tx != null and cx != null and pj.live(tx):
			tx.take_hit(pj.inf(cx, ID, 0.2, {"knock": 0.0, "kind": "light", "element": "raiton"}))
			G1._isabet(tx, ID, 0.45), Callable())
	pj.shake(0.5)
	Sfx.play("thunder", at, 0.8)
