extends RefCounted
## Raiton grup 15. Görünen her şey Blender'dan: plan/blender/raiton/grup_p.py (2. tur canlı şimşek dili).
## Hasar, menzil, süre, sersemletme eski kayıttaki (LightningFX / RaitonFXE) değerlerle; yalnız görünüş ve ses yeni.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")
const G1 = preload("res://scripts/combat/fx/raiton_g1.gd")
const YESIL := Color(0.5, 1.0, 0.7)
const BEYAZ := Color(0.85, 0.95, 1.0)
const MAVI := Color(0.6, 0.85, 1.0)
const ALTIN := Color(1.0, 0.92, 0.6)


static func _vur(pj: PathJutsu, c: Node3D, id: String, at: Vector3, r: float, info: Dictionary, sn: float) -> Array:
	var hs = pj.hit(c, at, r, info)
	for e in hs:
		if e is Node3D:
			G1._isabet(e, id, sn)
	return hs


# ================================================================ Senpō: Daijarai (sennin modu)
static func senpo_daijarai(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "senpo_daijarai"
	var tt = pj.tg(c, t, 22.0)
	pj.busy(c, 1.2)
	var ttw: WeakRef = weakref(tt) if tt else weakref(null)
	for k in 3:
		pj.after(0.35 + k * 0.15, func():
			if not pj.live(c):
				return
			var a: Vector3 = pj.hand_pos(c, k != 1)
			var hdf = ttw.get_ref()
			var b: Vector3 = (hdf.global_position + Vector3.UP) if hdf != null and is_instance_valid(hdf) else c.global_position + pj.fwd(c, t) * 18.0 + Vector3.UP
			var side: Vector3 = (b - a).cross(Vector3.UP).normalized()
			var ph := randf() * TAU
			var path = func(q: float) -> Vector3: return a.lerp(b, q) + side * sin(q * TAU * 1.5 + ph) * 1.4 * (1.0 - q * 0.6) + Vector3.UP * sin(q * PI) * 1.2
			var y = KA.kur(ID, "yilan", 1.0, {"omur": 0.36, "sonme": 0.06})
			pj.add_child(y)
			y.global_position = a
			var yw: WeakRef = weakref(y)
			var tw = y.create_tween()
			tw.tween_method(func(q: float):
				var n = yw.get_ref()
				if n == null or not n.is_inside_tree():
					return
				var p: Vector3 = path.call(q)
				var ileri: Vector3 = path.call(minf(1.0, q + 0.03)) - p
				n.global_position = p
				if ileri.length() > 0.01:
					n.global_basis = Basis.looking_at(ileri.normalized(), Vector3.UP), 0.0, 1.0, 0.3)
			pj.after(0.3, func():
				var g := pj.gp(b)
				KA.koy(pj, KA.kur(ID, "in"), g, Vector3.FORWARD)
				KA.iz(pj, ID, g, Vector2(4.8, 4.8), 8.0, side)
				G1._isik(pj, b, 6.0, 9.0, 0.2, YESIL)
				_vur(pj, c, ID, b, 1.8, pj.inf(c, ID, 0.8, {"knock": 6.0, "kind": "heavy", "element": "raiton", "stun": 0.6}), 0.6)))
	Sfx.play("lightning", c.global_position, 0.9)


# ================================================================ Senrai no Senshu (sennin modu)
static func senrai_no_senshu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "senrai_no_senshu"
	var tt = pj.tg(c, t, 9.0)
	pj.busy(c, 0.9)
	var ba = pj.bone_attach(c, "RightHand")
	if ba:
		ba.add_child(KA.kur(ID, "el", 1.0 / maxf(1.0, VFX.yog), {"omur": 0.8, "sonme": 0.1}))
		pj.free_after(0.9, ba)
	pj.after(0.35, func():
		if not pj.live(c):
			return
		var d0: Vector3 = pj._face(c, tt)   # tek hamlede hedefin dibine atılır (en çok 9 m)
		var gap: float = c.global_position.distance_to(tt.global_position) if is_instance_valid(tt) else 3.0
		var dist: float = minf(maxf(0.0, gap - 1.4), MsArts._free_dist(c.global_position + Vector3.UP, d0, 9.0))
		MsArts._dash_to(c, Jutsu._ground(c.global_position + d0 * dist) + Vector3.UP * 0.05, 0.14)
		pj.after(0.16, func():
			if pj.live(c):
				_senrai_vur(pj, c, tt)))


static func _senrai_vur(pj: PathJutsu, c: Node3D, tt: Node3D) -> void:
	const ID := "senrai_no_senshu"
	var d: Vector3 = pj._face(c, tt if is_instance_valid(tt) else null)
	var at: Vector3 = c.global_position + Vector3.UP * 1.1 + d * 1.3
	KA.koy(pj, KA.kur(ID, "delis"), at, d)
	G1._isik(pj, at + d * 0.5, 7.0, 9.0, 0.2, BEYAZ)
	_vur(pj, c, ID, at, 1.6, pj.inf(c, ID, 2.2, {"knock": 16.0, "kind": "heavy", "element": "raiton", "hitstop": 0.12, "stun": 0.8}), 0.8)
	Sfx.play("chidori", at, 1.1)


# ================================================================ Uchiha Ryū Shurikenjutsu "Ikazuchi": Sanren
static func ikazuchi_sanren(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "uchiha_ryu_shurikenjutsu_ikazuchi_sanren"
	var tt = pj.tg(c, t, 30.0)
	pj.busy(c, 0.6)
	var aim: Vector3 = pj._aim_tt(c, t, tt, Jutsu._hand(c))
	for k in 3:
		pj.after(k * 0.11, func():
			if not is_instance_valid(c):
				return
			pj.anim(c, ["throw", "slash_a", "throw"][k], 2.2)
			var d: Vector3 = aim.rotated(Vector3.UP, [-0.55, 0.55, 0.0][k]) + Vector3.UP * [0.05, 0.05, 0.12][k]
			var root := Node3D.new()
			root.add_child(KA.kur(ID, "ucus"))
			var pr = pj.shot(c, Jutsu._hand(c), d.normalized(), 34.0, root, pj.inf(c, ID, 0.4, {"knock": 3.0, "element": "raiton", "stun": 0.45}), tt, false, 1.8, func(p, h):
				KA.koy(pj, KA.kur(ID, "carp"), p, Vector3.FORWARD)
				if h is Node3D and h.has_method("take_hit"):
					G1._isabet(h, ID, 0.5))
			pr.homing_turn = 5.0
			pr.spin = Vector3(0, 30, 0)
			Sfx.play("throw_kunai", c.global_position, 1.3))


# ================================================================ Bijū no Rairai Netsutō (Gyūki canavar modu)
static func biju_rairai_netsuto(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "biju_rairai_netsuto"
	pj.busy(c, 1.0)
	var d: Vector3 = pj.fwd(c, t)
	var m = KA.kur(ID, "manto", 1.0, {"omur": 1.0, "sonme": 0.15})
	c.add_child(m)
	pj.after(0.2, func():
		if not pj.live(c):
			return
		var a: Vector3 = c.global_position
		var b: Vector3 = pj.gp(a + d * 16.0)
		KA.koy(pj, KA.kur(ID, "hat"), pj.gp(a), d)
		KA.iz(pj, ID, pj.gp(a.lerp(b, 0.5)), Vector2(3.0, 16.0), 9.0, d, 1.0, "yol")
		c.global_position = b
		var ip: Vector3 = b + d
		KA.koy(pj, KA.kur(ID, "carp", 1.3), pj.gp(ip), d)
		G1._isik(pj, ip + Vector3.UP, 9.0, 14.0, 0.25, MAVI)
		pj.shake(0.5)
		for e in Combat.hit_zone(c, a, d, 16.0, 30.0, 3.5, pj.inf(c, ID, 2.4, {"knock": 22.0, "launch": 6.0, "kind": "heavy", "element": "raiton", "stun": 1.0, "dir": d})):
			if e is Node3D:
				G1._isabet(e, ID, 1.0))
	Sfx.play("thunder", c.global_position, 1.0)


# ================================================================ Raiton: Rariatto
static func raiton_rariatto(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "raiton_rariatto"
	var d: Vector3 = pj.fwd(c, t)
	var ba = pj.bone_attach(c, "RightHand")
	if ba:
		ba.add_child(KA.kur(ID, "kol", 1.0 / maxf(1.0, VFX.yog), {"omur": 0.8, "sonme": 0.1}))
		pj.free_after(0.9, ba)
	var g0 := pj.gp(c.global_position)
	var hits = []
	# kaymadan koşar: koşu animasyonu, sağ kol yana açık (lariat); gövde koşu yönüne bakar
	var tick = func(pt):
		if is_instance_valid(c) and c.get("model"):
			c.model.play("run", 0.06, 2.1)
		for h in pj.hit(c, pt + c.global_transform.basis.x * 0.6, 1.8, pj.inf(c, ID, 1.8, {"knock": 18.0, "launch": 9.0, "kind": "heavy", "element": "raiton", "hitstop": 0.08}), hits):
			hits.append(h)
			if h is Node3D:
				KA.koy(pj, KA.kur(ID, "carp"), h.global_position + Vector3.UP * 1.5, c.face_dir())
				G1._isik(pj, h.global_position + Vector3.UP * 1.5, 6.0, 9.0, 0.15, ALTIN)
				G1._isabet(h, ID, 0.8)
	Jutsu._dash(c, t, 0.6, 30.0, tick)
	pj.after(0.62, func():   # koşunun yerde bıraktığı iki kayma çizgisi
		if not is_instance_valid(c):
			return
		var g1 := pj.gp(c.global_position)
		var L := g0.distance_to(g1)
		if L > 1.0:
			KA.iz(pj, ID, (g0 + g1) * 0.5, Vector2(1.2, L), 6.0, G1._yassi(g1 - g0), 1.0, "kayma"))
	Sfx.play("chidori", c.global_position, 1.2)
