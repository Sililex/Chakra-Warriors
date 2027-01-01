extends RefCounted
## Raiton grup 17. Görünen her şey Blender'dan: plan/blender/raiton/grup_r.py (2. tur canlı şimşek dili).
## Hasar, menzil, süre, sersemletme eski kayıttaki (LightningFX / RaitonFXB/C) değerlerle; yalnız görünüş ve ses yeni.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")
const G1 = preload("res://scripts/combat/fx/raiton_g1.gd")
const MAVI := Color(0.6, 0.85, 1.0)
const YESIL := Color(0.6, 1.0, 0.75)
const LEYLAK := Color(0.85, 0.8, 1.0)
const ALTIN := Color(1.0, 0.9, 0.6)


static func _bag(pj: PathJutsu, c: Node3D, id: String, ad: String, kemik: String, sn: float) -> Node3D:
	var ba = pj.bone_attach(c, kemik)
	if ba == null:
		return null
	var n = KA.kur(id, ad, 1.0 / maxf(1.0, VFX.yog), {"omur": sn, "sonme": 0.1})
	ba.add_child(n)
	pj.free_after(sn + 0.1, ba)
	return n


static func _yonel(n: Node3D, v: Vector3) -> void:
	if v.length() > 0.05 and n.is_inside_tree():
		n.global_basis = Basis.looking_at(v.normalized(), Vector3.UP if absf(v.normalized().y) < 0.95 else Vector3.FORWARD).scaled(n.global_basis.get_scale())


# ================================================================ Rairyū no Tatsumaki
static func rairyu_no_tatsumaki(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "rairyu_no_tatsumaki"
	pj.busy(c, 1.0)
	var d: Vector3 = pj.fwd(c, t)
	var start := pj.gp(c.global_position + d * 3.0)
	var head = KA.kur(ID, "ejder", 1.0, {"omur": 3.0, "sonme": 0.2})
	var tw = KA.kur(ID, "hortum", 1.0, {"omur": 3.0, "sonme": 0.3, "dogus": 0.3})
	pj.add_child(head)
	pj.add_child(tw)
	head.global_position = start + Vector3.UP * 2.0
	tw.global_position = start
	G1._isik(pj, start + Vector3.UP * 1.5, 6.0, 10.0, 0.3, MAVI)
	var hw: WeakRef = weakref(head)
	var tww: WeakRef = weakref(tw)
	pj.every(3.0, 1.0 / 30.0, func(i, k):
		var h = hw.get_ref()
		if h == null or not h.is_inside_tree():
			return
		var base := pj.gp(start + d * k * 22.0)
		var a: float = k * TAU * 8.0
		var p: Vector3 = base + Vector3(cos(a) * 3.0, 2.0 + sin(k * PI * 6.0) * 4.0 + 4.0, sin(a) * 3.0)
		_yonel(h, p - h.global_position)
		h.global_position = p
		var hn = tww.get_ref()
		if hn != null:
			hn.global_position = base
		if i % 6 == 0:
			for e in pj.enemies_near(c, base, 4.0):
				if pj.live(e):
					var q: Vector3 = e.global_position + Vector3.UP
					KA.koy(pj, KA.kur(ID, "carp", maxf(0.3, p.distance_to(q) / 4.0)), p, q - p)
					pj.hit(c, q, e.radius + 0.4, pj.inf(c, ID, 0.3, {"knock": 3.0, "launch": 6.0, "kind": "heavy", "element": "raiton", "stun": 0.5}))
					G1._isabet(e, ID, 0.4)
		if i % 15 == 0:
			KA.iz(pj, ID, base, Vector2(5.2, 5.2), 6.0, d), func():
		pass)
	Sfx.play("thunder", start, 1.0)


# ================================================================ Ranshinshō
static func ranshinsho(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "ranshinsho"
	var tt = pj.tg(c, t, 6.0)
	pj.busy(c, 0.6)
	pj.anim(c, "jab", 1.6)
	var p: Vector3 = pj.hand_pos(c, true)
	KA.koy(pj, KA.kur(ID, "igne"), p, c.face_dir())
	G1._isik(pj, p + c.face_dir() * 0.4, 3.0, 5.0, 0.12, YESIL)
	Sfx.play("chidori", p, 1.6, 0.4)
	if tt and tt.global_position.distance_to(c.global_position) < 4.0:
		tt.take_hit(pj.inf(c, ID, 0.6, {"knock": 1.0, "kind": "light"}))
		pj.st(tt, "stun", 3.0)
		var olc: float = ClanJutsu.body_scale(tt)
		var s = KA.kur(ID, "sinir", olc, {"omur": 3.0, "sonme": 0.2})
		tt.add_child(s)
		G1._isabet(tt, ID, 0.5)
		var tw: WeakRef = weakref(tt)
		pj.after(3.0, func():
			var e = tw.get_ref()
			if e == null or not is_instance_valid(e):
				return
			pj.st(e, "slow", 4.0)
			e.add_child(KA.kur(ID, "titre", ClanJutsu.body_scale(e), {"omur": 4.0, "sonme": 0.2})))
		Combat.popup_text(tt.global_position + Vector3.UP * 2.4, "Sinirler karıştı!", Color(0.6, 1, 0.7))


# ================================================================ Raiton: Daburu Kuropansā
static func daburu_kuropansa(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "daburu_kuropansa"
	pj.busy(c, 0.9)
	var tt = pj.tg(c, t, 30.0)
	var pair = []
	for sgn in [-1.0, 1.0]:
		pj.after(0.25, func():
			if not pj.live(c):
				return
			var side: Vector3 = c.face_dir().cross(Vector3.UP).normalized() * sgn
			var from: Vector3 = pj.gp(c.global_position + c.face_dir() + side * 2.0) + Vector3.UP * 0.9
			var dir: Vector3 = (pj.aim_at(c, tt if tt and is_instance_valid(tt) else null, from) + side * 0.5)
			dir.y = 0.0
			var pan := Node3D.new()
			var k = KA.kur(ID, "kos", 2.1)
			k.position.y = -0.9
			pan.add_child(k)
			KA.koy(pj, KA.kur(ID, "isabet", 0.6), from, dir)   # doğuş çakması
			# 2026-12-10 "tek atıyor": iki panter x1.5 + iki sersemletme -> panter başı x0.75
			var pr = pj.shot(c, from, dir.normalized(), 24.0, pan, pj.inf(c, ID, 0.75, {"knock": 14.0, "kind": "heavy", "element": "raiton", "stun": 0.7, "hitstop": 0.1}), tt, false, 2.0, func(q, h):
				KA.koy(pj, KA.kur(ID, "patla"), q, Vector3.FORWARD)
				KA.iz(pj, ID, pj.gp(q), Vector2(4.8, 4.8), 8.0)
				G1._isik(pj, q, 7.0, 10.0, 0.2, LEYLAK)
				if h is Node3D and h.has_method("take_hit"):
					G1._isabet(h, ID, 0.7)
				pj.shake(0.5))
			pr.homing_turn = 4.0
			pr.radius = 1.2
			var prw: WeakRef = weakref(pr)
			pr.on_tick = func(q, _dt):
				q.global_position.y = Game.jutsu_floor_at(q.global_position).y + 0.9
			k.tik = func(n, _dt):
				var p2 = prw.get_ref()
				if p2 != null:
					_yonel(n, G1._yassi(p2.vel))
			pair.append(pr)
			if pair.size() == 2:   # iki panter arasında gerilen bağ (4 m üretildi, eşit ölçek)
				var aw: WeakRef = weakref(pair[0])
				var bw: WeakRef = weakref(pair[1])
				var bg = KA.kur(ID, "bag", 1.0, {"omur": 2.0, "sonme": 0.1})
				pj.add_child(bg)
				bg.tik = func(n, _dt):
					var a = aw.get_ref()
					var b = bw.get_ref()
					if a == null or b == null or not is_instance_valid(a) or not is_instance_valid(b) or not a.is_inside_tree() or not b.is_inside_tree():
						n.visible = false
						return
					var v: Vector3 = b.global_position - a.global_position
					if v.length() < 0.2:
						return
					n.visible = true
					n.global_position = a.global_position
					n.global_basis = Basis.looking_at(v.normalized(), Vector3.UP).scaled(Vector3.ONE * (v.length() / 4.0)))
	Sfx.play("roar", c.global_position, 1.0)


# ================================================================ Raiton: Tenrai Chū
static func tenrai(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "kaminarimon_tenrai"
	pj.busy(c, 1.1)
	var tt = pj.tg(c, t, 30.0)
	var at := pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 12.0)
	KA.koy(pj, KA.kur(ID, "muhur", 1.0, {"omur": 0.8, "sonme": 0.1}), at)
	KA.koy(pj, KA.kur(ID, "bulut", 1.0, {"omur": 1.6, "sonme": 0.4, "dogus": 0.3}), at + Vector3.UP * 40.0)
	pj.after(0.7, func():
		KA.koy(pj, KA.kur(ID, "sutun"), at)
		KA.koy(pj, KA.kur(ID, "kesek"), at)
		KA.iz(pj, ID, at, Vector2(10.0, 10.0) * VFX.yog, 12.0)
		G1._isik(pj, at + Vector3.UP * 2.0, 12.0, 22.0, 0.4, ALTIN)
		for e in pj.hit(c, at + Vector3.UP, 5.0, pj.inf(c, ID, 3.0, {"knock": 14.0, "launch": 8.0, "kind": "heavy", "element": "raiton", "stun": 1.0, "hitstop": 0.15})):
			if e is Node3D:
				G1._isabet(e, ID, 1.0)
		pj.shake(1.2))
	Sfx.play("thunder", at, 0.6)


# ================================================================ Raiton: Sandāgēto
static func sandageto(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "raiton_sandageto"
	pj.busy(c, 1.6)
	var tt = pj.tg(c, t, 34.0)
	for side in ["RightHand", "LeftHand"]:
		_bag(pj, c, ID, "cubuk", side, 1.5)
		var b = _bag(pj, c, ID, "bag", side, 1.5)
		if b:   # göğe dik kalır (kemik dönse de)
			b.tik = func(n, _dt):
				if n.is_inside_tree():
					n.global_basis = Basis.IDENTITY
	for k in 5:
		pj.after(0.35 + k * 0.22, func():
			if not pj.live(c):
				return
			var at := pj.gp((tt.global_position if tt and pj.live(tt) else c.global_position + c.face_dir() * 14.0) + Vector3(randf_range(-2.5, 2.5), 0, randf_range(-2.5, 2.5)))
			KA.koy(pj, KA.kur(ID, "kapi"), at, Vector3.FORWARD.rotated(Vector3.UP, randf() * TAU))
			KA.iz(pj, ID, at, Vector2(6.0, 6.0), 9.0)
			G1._isik(pj, at + Vector3.UP * 2.0, 8.0, 14.0, 0.2, ALTIN)
			for e in pj.hit(c, at + Vector3.UP, 4.0, pj.inf(c, ID, 1.0, {"knock": 8.0, "launch": 6.0, "kind": "heavy", "element": "raiton", "stun": 0.5})):
				if e is Node3D:
					G1._isabet(e, ID, 0.5)
			pj.shake(0.8))
	Sfx.play("thunder", c.global_position, 0.7)
