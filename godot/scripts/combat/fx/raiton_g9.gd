extends RefCounted
## Raiton grup 9. Görünen her şey Blender'dan: plan/blender/raiton/grup_j.py (2. tur canlı şimşek dili; Darui'nin kara şimşeği, Bashura altın).
## Hasar, menzil, süre, sersemletme eski kayıttaki (RaitonFXB/C) değerlerle; yalnız görünüş ve ses yeni.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")
const G1 = preload("res://scripts/combat/fx/raiton_g1.gd")
const G4 = preload("res://scripts/combat/fx/raiton_g4.gd")
const MAVI := Color(0.45, 0.75, 1.0)
const KARA := Color(0.85, 0.82, 0.7)
const ALTIN := Color(1.0, 0.85, 0.45)


static func _tut(c: Node3D, id: String, sn: float, el := "Right") -> Node3D:   # oyundaki silah modeli ele (Blender silahı varsa o)
	var m = c.get("model")
	return m.hold_temp(id, sn, el) if m != null and m.has_method("hold_temp") else null


static func _ele(pj: PathJutsu, c: Node3D, id: String, ad: String, sn: float) -> void:
	var ba = pj.bone_attach(c, "RightHand")
	if ba:
		ba.add_child(KA.kur(id, ad, 1.0 / maxf(1.0, VFX.yog), {"omur": sn, "sonme": 0.08}))
		pj.free_after(sn + 0.1, ba)


# ================================================================ Raiton: Kuro Ikazuchi Uchi
static func kuro_ikazuchi(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "kaminarimon_kuro_ikazuchi"
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 28.0)
	_ele(pj, c, ID, "inis", 0.3)
	pj.after(0.3, func():
		if not pj.live(c):
			return
		var from: Vector3 = pj.hand_pos(c, true)
		var tv = tt if tt != null and is_instance_valid(tt) else null
		var end: Vector3 = (tv.global_position + Vector3.UP) if tv else from + pj.aim_at(c, tv, from) * 28.0
		var g0 := pj.gp(from)
		var g1 := pj.gp(end)
		KA.koy(pj, KA.kur(ID, "inis"), g0, G1._yassi(g1 - g0))
		G4._kopru(pj, ID, "surun", g0 + Vector3.UP * 0.02, g1 + Vector3.UP * 0.02)
		if g0.distance_to(g1) > 0.5:
			KA.iz(pj, ID, (g0 + g1) * 0.5, Vector2(1.0, g0.distance_to(g1)), 7.0, G1._yassi(g1 - g0), 1.0, "yol_iz")
		pj.after(0.25, func():
			KA.koy(pj, KA.kur(ID, "patla"), g1, G1._yassi(g1 - g0))
			KA.iz(pj, ID, g1, Vector2(4.4, 4.4) * VFX.yog, 9.0)
			G1._isik(pj, g1 + Vector3.UP * 1.5, 4.0, 9.0, 0.25, KARA))
		for e in pj.hit(c, end, 2.2, pj.inf(c, ID, 2.0, {"knock": 8.0, "kind": "heavy", "element": "raiton", "stun": 2.2})):
			G1._isabet(e, ID, 2.0)
		Combat.hit_zone(c, c.global_position, pj.aim_at(c, tv, from), from.distance_to(end), 5.0, 3.0, pj.inf(c, ID, 0.6, {"knock": 4.0, "kind": "heavy", "element": "raiton", "stun": 1.0}))
		pj.shake(0.5))
	Sfx.play("thunder", c.global_position, 0.8)


# ================================================================ Kuroi Kaminari: Kuro Pansā
static func kuro_pansa(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "kokuton_kuro_pansa"
	pj.busy(c, 1.0)
	var tt = pj.tg(c, t, 30.0)
	_ele(pj, c, ID, "el", 0.4)
	pj.after(0.4, func():
		if not pj.live(c):
			return
		var from: Vector3 = pj.gp(c.global_position + c.face_dir() * 1.5) + Vector3.UP * 0.9
		var fd: Vector3 = G1._yassi(pj.aim_at(c, tt, from))
		KA.koy(pj, KA.kur(ID, "dogus", 1.3), pj.gp(from), fd)   # önde yerden kara küme fışkırır, panter içinden atılır
		G1._isik(pj, from + Vector3.UP * 0.5, 5.0, 8.0, 0.15, KARA)
		var hv := Node3D.new()
		var p = KA.kur(ID, "pars", 2.6 / 1.4 * 1.1)
		p.position.y = -0.9
		hv.add_child(p)
		var pr = pj.shot(c, from, fd, 24.0, hv, pj.inf(c, ID, 2.6, {"knock": 14.0, "kind": "heavy", "element": "raiton", "stun": 1.5, "hitstop": 0.1}), tt, false, 2.0, func(q, h):
			KA.koy(pj, KA.kur(ID, "carp", 1.3), q, fd)
			if q.y - pj.gp(q).y < 2.5:
				KA.iz(pj, ID, pj.gp(q), Vector2(5.2, 5.2) * VFX.yog, 9.0)
			G1._isik(pj, q, 5.0, 10.0, 0.25, KARA)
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
			n.global_basis = Basis.looking_at(G1._yassi(p2.vel), Vector3.UP).scaled(n.global_basis.get_scale()))
	Sfx.play("thunder", c.global_position, 0.7)


# ================================================================ Raitōjutsu: Rakurai
static func rakurai(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "raitojutsu_rakurai"
	var tt = pj.tg(c, t, 10.0)
	pj._jump_at(c, tt, 9.0, 8.0 if tt else 2.0)
	pj.busy(c, 1.0)
	var k = _tut(c, "katana", 1.2)
	if k:   # oyundaki katana elde, üstünde akım
		var ak = KA.kur(ID, "akim", 1.0 / maxf(1.0, VFX.yog), {"omur": 1.1, "sonme": 0.1})
		ak.rotation_degrees = Vector3(90, 0, 0)
		k.add_child(ak)
	pj.after(0.55, func():
		if not pj.live(c):
			return
		pj.anim(c, "slash_a", 1.8)
		c.velocity = Vector3(c.velocity.x * 0.3, -40.0, c.velocity.z * 0.3)
		pj.after(0.18, func():
			if not pj.live(c):
				return
			var g: Vector3 = pj.gp(c.global_position)
			var sp: Vector3 = pj.gp(g + c.face_dir() * 0.8)
			var yon: Vector3 = c.face_dir()
			KA.koy(pj, KA.kur(ID, "carp"), sp, yon)
			KA.koy(pj, KA.kur(ID, "kaya"), sp, yon)
			pj.after(0.5, func():
				KA.koy(pj, KA.kur(ID, "yarik", 1.0, {"omur": 8.0, "sonme": 0.6}), sp, yon))
			KA.iz(pj, ID, sp, Vector2(8.0, 8.0) * VFX.yog, 10.0, yon)
			G1._isik(pj, sp + Vector3.UP * 2.0, 8.0, 14.0, 0.3, MAVI)
			for e in pj.hit(c, sp + Vector3.UP, 4.0, pj.inf(c, ID, 1.8, {"knock": 6.0, "launch": 3.0, "kind": "heavy", "element": "raiton", "stun": 0.8})):
				G1._isabet(e, ID, 0.8)
			pj.shake(1.0)))
	Sfx.play("chidori", c.global_position, 1.1)


# ================================================================ Chidori
static func raiton_chidori(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "raiton_chidori"
	var m = Jutsu._mult(c) * Jutsu._elem_bonus(c, "raiton")
	var info := {"dmg": 34.0 * m, "element": "raiton", "knock": 14.0, "launch": 3.0, "kind": "heavy", "hitstop": 0.12, "stun": 1.0}
	var hand := Node3D.new()
	Jutsu._palm(c, hand)
	hand.add_child(KA.kur(ID, "el", 1.0 / maxf(1.0, VFX.yog), {"omur": 2.0, "sonme": 0.15}))
	var yer = KA.kur(ID, "yer", 1.0 / maxf(1.0, VFX.yog), {"omur": 0.55, "sonme": 0.05})
	hand.add_child(yer)
	var isik := OmniLight3D.new()
	isik.light_color = MAVI
	isik.light_energy = 2.6
	isik.omni_range = 7.0
	hand.add_child(isik)
	Sfx.play("chidori", c.global_position)
	Jutsu._pose_chidori_charge(c)   # anime hazırlık: çömelir, sağ el yere yakın önde, sol el sağ bileği tutar
	var cw: WeakRef = weakref(c)
	var hw: WeakRef = weakref(hand)
	var tid: int = t.get_instance_id() if is_instance_valid(t) else 0
	var st := {"t": 0.0, "done": false, "ran": false, "p0": Vector3.ZERO, "iz": 0.0}
	pj.after(0.55, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		st["p0"] = pj.gp(cc.global_position)
		var timer := Timer.new()
		timer.wait_time = 1.0 / 60.0
		cc.add_child(timer)
		timer.timeout.connect(func():
			var cx = cw.get_ref()
			var tt = instance_from_id(tid) if tid != 0 and is_instance_id_valid(tid) else null
			st["t"] += 1.0 / 60.0
			if bool(st["done"]) or cx == null:
				timer.queue_free()
				return
			var d: Vector3
			if cx is Player:
				d = Jutsu._aim_flat(cx, tt)
				cx.facing = atan2(-d.x, -d.z)
			elif tt and is_instance_valid(tt) and not tt.is_dead():
				d = G1._yassi(tt.global_position - cx.global_position)
			else:
				d = cx.face_dir()
			cx.velocity = d * 30.0
			if cx is Player:
				cx.combat.action = "cast"
				cx.combat.t = -10.0
			if cx.get("model"):   # kaymadan koşar: sağ kol geride aşağıda
				if not bool(st["ran"]):
					st["ran"] = true
					Jutsu._pose_chidori_run(cx)
				cx.model.play("run", 0.08, 1.9)
			var g := pj.gp(cx.global_position)
			if (g - Vector3(st["p0"])).length() > 1.2:   # elin sürttüğü yerde dağlanmış oluk
				var p0: Vector3 = st["p0"]
				KA.iz(pj, ID, (p0 + g) * 0.5, Vector2(0.5, p0.distance_to(g)), 6.0, G1._yassi(g - p0), 1.0, "oluk_iz")
				st["p0"] = g
			var pt: Vector3 = cx.global_position + Vector3.UP * 1.1 + d * 1.0
			var hits = Combat.hit_sphere(cx, pt, 1.0, info)
			if not hits.is_empty() or float(st["t"]) > 0.6:
				st["done"] = true
				Jutsu._palm_release(cx)
				if cx.get("model") and cx.model.get("overlay"):
					cx.model.overlay.set_pose("cast", 0.0)
				if cx is Player:
					cx.combat.action = ""
				cx.velocity = Vector3.ZERO
				if not hits.is_empty():   # delip geçer: hedefin arkasına fışkıran kollar, yerde yanık
					KA.koy(pj, KA.kur(ID, "delis"), pt, d)
					KA.iz(pj, ID, pj.gp(pt), Vector2(4.8, 4.8) * VFX.yog, 9.0, d)
					G1._isik(pj, pt, 12.0, 20.0, 0.5, MAVI)
					for e in hits:
						if e is Node3D:
							G1._isabet(e, ID, 1.0)
					pj.shake(1.0)
					Sfx.play("boom", pt, 1.2)
				var h = hw.get_ref()
				if h != null:
					var tw2 = h.create_tween()
					tw2.tween_property(h, "scale", Vector3.ONE * 0.01, 0.2)
					tw2.tween_callback(h.queue_free)
				timer.queue_free())
		timer.start())
	pj.after(3.0, func():   # her ihtimale karşı (yapan öldü / iptal)
		var h = hw.get_ref()
		if h != null:
			h.queue_free())


# ================================================================ Bashura Raikyū
static func vajra_raikyu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "vajra_raikyu"
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 30.0)
	_ele(pj, c, ID, "top", 0.45)
	pj.after(0.45, func():
		if not pj.live(c):
			return
		var from: Vector3 = pj.hand_pos(c, true)
		var hv := Node3D.new()
		hv.add_child(KA.kur(ID, "top", 2.2 / maxf(1.0, VFX.yog), {"omur": 2.2, "sonme": 0.05}))
		var pr = pj.shot(c, from, pj.aim_at(c, tt, from), 28.0, hv, pj.inf(c, ID, 1.6, {"knock": 10.0, "kind": "heavy", "element": "raiton", "stun": 1.0}), tt, false, 2.0, func(p, h):
			KA.koy(pj, KA.kur(ID, "kafes"), p, Vector3.FORWARD.rotated(Vector3.UP, randf() * TAU))
			G1._isik(pj, p, 8.0, 14.0, 0.3, ALTIN)
			if h is Node3D and h.has_method("take_hit"):
				G1._isabet(h, ID, 1.0)
			pj.hit(c, p, 4.0, pj.inf(c, ID, 0.6, {"knock": 6.0, "kind": "heavy", "element": "raiton", "stun": 0.8})))
		pr.homing_turn = 3.0
		G1._isik(pj, from, 4.0, 8.0, 0.12, ALTIN))
	Sfx.play("chidori", c.global_position, 1.3)
