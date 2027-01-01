extends RefCounted
## Raiton grup 7. Görünen her şey Blender'dan: plan/blender/raiton/grup_h.py (2. tur canlı şimşek dili; Kuropansā kara şimşek).
## Hasar, menzil, süre, sersemletme eski kayıttaki (RaitonFXD) değerlerle; yalnız görünüş ve ses yeni.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")
const G1 = preload("res://scripts/combat/fx/raiton_g1.gd")
const G4 = preload("res://scripts/combat/fx/raiton_g4.gd")
const G6 = preload("res://scripts/combat/fx/raiton_g6.gd")
const MAVI := Color(0.45, 0.75, 1.0)


# ================================================================ Raijin Kenbu
static func raijin_kenbu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "raijin_kenbu"
	var tt = pj.tg(c, t, 10.0)
	pj.busy(c, 1.2)
	pj._jump_at(c, tt, 0.0, 12.0 if tt and tt.global_position.distance_to(c.global_position) > 2.4 else 1.0)
	var cw: WeakRef = weakref(c)
	var tw = weakref(tt) if tt else null
	for hand in ["RightHand", "LeftHand"]:   # avuçlardan uzayan şimşek kılıçları
		var ba = pj.bone_attach(c, hand)
		if ba:
			var k = KA.kur(ID, "kilic", 1.0 / maxf(1.0, VFX.yog), {"omur": 1.2, "sonme": 0.1, "dogus": 0.08})
			ba.add_child(k)
			k.position = Vector3(0, 0.1, 0)
			pj.free_after(1.2, ba)
	for k in 3:
		pj.after(0.25 + k * 0.28, func():
			var cc = cw.get_ref()
			if cc == null or not pj.live(cc):
				return
			var x = tw.get_ref() if tw else null
			var f: Vector3 = pj._face(cc, x) if x != null and pj.live(x) else cc.face_dir()
			pj.anim(cc, ["slash_a", "slash_b", "slash_c"][k], 2.2)
			if x != null and pj.live(x) and cc is CharacterBody3D:   # her kesikte rakibe doğru atılır
				cc.velocity = f * clampf((cc.global_position.distance_to(x.global_position) - 1.6) / 0.15, 0.0, 16.0)
			var base: Vector3 = cc.global_position + Vector3.UP * 1.1 + f * 1.2
			var s = KA.koy(pj, KA.kur(ID, "kesik"), base, f)
			if k % 2 == 1:
				s.scale.x = -1.0   # ters yönden kesik
			var last = k == 2
			Sfx.play("rai_eda_vurus" if last else "zap", cc.global_position, 1.0 + k * 0.1)
			for e in Combat.hit_zone(cc, pj.gp(cc.global_position), f, 2.8, 60.0, 2.4, pj.inf(cc, ID, 1.1 if last else 0.5, {"knock": 12.0 if last else 2.0, "launch": 3.0 if last else 0.0, "kind": "heavy", "element": "raiton", "stun": 0.4 if last else 0.15, "hitstop": 0.07 if last else 0.03})):
				if e is Node3D:
					G1._isabet(e, ID, 0.4)
			if last:   # çarpı: ters yönde ikinci kesik + öne patlama
				var s2 = KA.koy(pj, KA.kur(ID, "kesik"), base, f)
				s2.scale.x = -1.0
				KA.koy(pj, KA.kur(ID, "carpi"), base, f)
				G1._isik(pj, base, 3.0, 7.0, 0.15, MAVI))


# ================================================================ Raiton: Raisō Tomurai
static func raiso_tomurai(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "raiso_tomurai"
	pj.busy(c, 0.7)
	var tt = pj.tg(c, t, 18.0)
	pj._face(c, tt)
	pj.anim(c, "push", 1.8)
	if tt == null:
		return
	var cw: WeakRef = weakref(c)
	var chain = [tt]
	var cur = tt
	for k in 4:   # en yakın vurulmamış rakibe sıçrar
		var best = null
		var bd = 9.0
		for e in pj.enemies_near(c, cur.global_position, 9.0):
			if e in chain:
				continue
			var dd = e.global_position.distance_to(cur.global_position)
			if dd < bd:
				bd = dd
				best = e
		if best == null:
			break
		chain.append(best)
		cur = best
	var prev: Vector3 = pj.hand_pos(c)
	for k in chain.size():
		var ew: WeakRef = weakref(chain[k])
		var from: Vector3 = prev
		prev = chain[k].global_position + Vector3.UP * 1.1
		pj.after(0.1 + k * 0.1, func():
			var cc = cw.get_ref()
			var e = ew.get_ref()
			if cc == null or e == null or not pj.live(cc) or not pj.live(e):
				return
			var to: Vector3 = e.global_position + Vector3.UP * 1.1
			G4._kopru(pj, ID, "kemer", from, to)
			var h = e.get("height")
			e.add_child(KA.kur(ID, "yas", (float(h) / 1.75 if h != null else 1.0) / maxf(1.0, VFX.yog), {"omur": 1.2, "sonme": 0.2}))
			G1._isik(pj, to, 3.0, 6.0, 0.15, MAVI)
			Sfx.play("zap", to, 1.0 + k * 0.1)
			e.take_hit(pj.inf(cc, ID, 1.2 * pow(0.8, k), {"knock": 3.0, "kind": "heavy", "element": "raiton", "stun": 0.35, "hitstop": 0.05})))


# ================================================================ Raiton: Kuropansā (kara şimşek)
static func raiton_kuropansa(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "raiton_kuropansa"
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 26.0)
	pj.after(0.25, func():
		if not pj.live(c):
			return
		var from: Vector3 = pj.gp(c.global_position + c.face_dir() * 1.5) + Vector3.UP * 0.9
		var fd: Vector3 = G1._yassi(pj.aim_at(c, tt, from))
		KA.koy(pj, KA.kur(ID, "dogus", 1.2), pj.gp(from), fd)
		var hv := Node3D.new()
		var p = KA.kur(ID, "pars", 1.4)
		p.position.y = -0.9
		hv.add_child(p)
		var pr = pj.shot(c, from, fd, 24.0, hv, pj.inf(c, ID, 1.6, {"knock": 14.0, "kind": "heavy", "element": "raiton", "stun": 1.5, "hitstop": 0.1}), tt, false, 2.0, func(q, h):
			KA.koy(pj, KA.kur(ID, "isir", 1.2), q, fd)
			if q.y - pj.gp(q).y < 2.5:
				KA.iz(pj, ID, pj.gp(q), Vector2(4.0, 4.0) * VFX.yog, 7.0)
			G1._isik(pj, q, 4.0, 8.0, 0.25, Color(0.7, 0.7, 0.9))
			if h is Node3D and h.has_method("take_hit"):
				G1._isabet(h, ID, 1.5))
		pr.homing_turn = 4.0
		pr.radius = 1.2
		pr.on_tick = func(q, _dt):
			q.global_position.y = Game.jutsu_floor_at(q.global_position).y + 0.9
		var prw: WeakRef = weakref(pr)
		p.tik = func(n, _dt):   # burnu gidiş yönüne
			var p2 = prw.get_ref()
			if p2 == null or not n.is_inside_tree() or G1._yassi(p2.vel).length() < 0.5:
				return
			n.global_basis = Basis.looking_at(G1._yassi(p2.vel), Vector3.UP))
	Sfx.play("roar", c.global_position, 1.0)
	Sfx.play("chidori", c.global_position, 0.8)


# ================================================================ Raiton: Raiga
static func raiton_raiga(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "raiton_raiga"
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 30.0)
	var at := pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 14.0)
	var kb = KA.kur(ID, "kiba", 1.0, {"omur": 0.55, "sonme": 0.08})
	c.add_child(kb)
	pj.after(0.5, func():
		var yon := Vector3.FORWARD.rotated(Vector3.UP, randf() * TAU)
		KA.koy(pj, KA.kur(ID, "cakma"), at, yon)
		KA.koy(pj, KA.kur(ID, "kaya"), at, yon)
		pj.after(0.5, func():
			KA.koy(pj, KA.kur(ID, "yarik", 1.0, {"omur": 8.0, "sonme": 0.6}), at, yon))
		KA.iz(pj, ID, at, Vector2(6.0, 6.0) * VFX.yog, 10.0, yon)
		G1._isik(pj, at + Vector3.UP * 2.0, 8.0, 16.0, 0.3, MAVI)
		RaitonLib.wet_shock(at + Vector3.UP * 0.5, 1.8)
		if pj.live(c):
			for e in pj.hit(c, at + Vector3.UP, 3.5, pj.inf(c, ID, 1.8, {"knock": 8.0, "launch": 4.0, "kind": "heavy", "element": "raiton", "stun": 1.0})):
				G1._isabet(e, ID, 1.0)
		pj.shake(0.7))
	Sfx.play("thunder", at, 0.7)


# ================================================================ Raitoningu Sutorēto (Raikage)
static func raiton_sutoreeto(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "raiton_sutoreeto"
	G6.zirh(c, 1.0)
	pj.busy(c, 0.7)
	var tt = pj.tg(c, t, 14.0)
	var d: Vector3 = pj._jump_at(c, tt, 0.4, 16.0)
	var g0 := pj.gp(c.global_position)
	pj.after(0.2, func():
		if not pj.live(c):
			return
		var at: Vector3 = c.global_position + Vector3.UP * 1.2 + d * 1.2
		KA.koy(pj, KA.kur(ID, "patla"), pj.live_hand(c, true), d)
		var g1 := pj.gp(c.global_position)
		if g0.distance_to(g1) > 0.5:
			KA.iz(pj, ID, (g0 + g1) * 0.5, Vector2(1.6, g0.distance_to(g1)), 5.0, G1._yassi(g1 - g0))
		G1._isik(pj, at + d * 3.0, 8.0, 12.0, 0.2, MAVI)
		RaitonLib.wet_shock(at, 1.6)
		for e in Combat.hit_zone(c, c.global_position, d, 8.0, 20.0, 2.5, pj.inf(c, ID, 2.0, {"knock": 22.0, "kind": "heavy", "element": "raiton", "stun": 0.6, "hitstop": 0.12})):
			if e is Node3D:
				G1._isabet(e, ID, 0.6)
		pj.shake(0.7))
	Sfx.play("thunder", c.global_position, 1.4)
