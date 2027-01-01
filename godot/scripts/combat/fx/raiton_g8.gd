extends RefCounted
## Raiton grup 8. Görünen her şey Blender'dan: plan/blender/raiton/grup_i.py (2. tur canlı şimşek dili; Raido Hashiri kara şimşek).
## Hasar, menzil, süre, sersemletme eski kayıttaki (RaitonFXB/D) değerlerle; yalnız görünüş ve ses yeni.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")
const G1 = preload("res://scripts/combat/fx/raiton_g1.gd")
const G2 = preload("res://scripts/combat/fx/raiton_g2.gd")
const G4 = preload("res://scripts/combat/fx/raiton_g4.gd")
const G6 = preload("res://scripts/combat/fx/raiton_g6.gd")
const MAVI := Color(0.45, 0.75, 1.0)
const KARA := Color(0.7, 0.7, 0.9)


# ================================================================ Doroppu Kikku
static func doroppu_kikku(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "doroppu_kikku"
	var tt = pj.tg(c, t, 10.0)
	pj.busy(c, 0.7)
	G6.zirh(c, 0.8)
	pj._jump_at(c, tt, 3.0, 18.0 if tt else 4.0)
	for foot in ["RightFoot", "LeftFoot"]:   # topuklarda geri savrulan kıl
		var ba = pj.bone_attach(c, foot)
		if ba:
			ba.add_child(KA.kur(ID, "topuk", 1.0 / maxf(1.0, VFX.yog), {"omur": 0.4, "sonme": 0.08}))
			pj.free_after(0.5, ba)
	pj.after(0.3, func():
		if not pj.live(c):
			return
		var at: Vector3 = c.global_position + Vector3.UP + c.face_dir()
		var g := pj.gp(at)
		KA.koy(pj, KA.kur(ID, "cakil"), g + Vector3.UP, c.face_dir())
		if at.y - g.y < 2.5:   # yerde: kırık zemin, kesek, iz
			KA.koy(pj, KA.kur(ID, "kaya"), g, c.face_dir())
			KA.iz(pj, ID, g, Vector2(3.2, 3.2) * VFX.yog, 8.0, c.face_dir())
		G1._isik(pj, at, 4.0, 8.0, 0.15, MAVI)
		for e in pj.hit(c, at, 2.0, pj.inf(c, ID, 1.5, {"knock": 18.0, "launch": 4.0, "kind": "heavy", "element": "raiton", "stun": 0.8})):
			if e is Node3D:
				G1._isabet(e, ID, 0.8)
		pj.shake(0.35)
		Sfx.play("punch", at, 0.8))


# ================================================================ Raiton: Iwa Nadare
static func iwa_nadare(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "iwa_nadare"
	pj.busy(c, 1.0)
	var tt = pj.tg(c, t, 26.0)
	pj._face(c, tt)
	pj.anim(c, "push", 1.4)
	var cw: WeakRef = weakref(c)
	var up: Vector3 = CanonRules.uphill_dir(c)
	var top: Vector3 = pj.gp(c.global_position + up * 16.0)
	var from: Vector3 = pj.hand_pos(c)
	G4._kopru(pj, ID, "dalga", from, top + Vector3.UP * 0.5)   # yamaca giden şimşek dalgası
	Sfx.play("thunder", top, 1.1)
	pj.after(0.3, func():
		KA.koy(pj, KA.kur(ID, "kopus"), top, G1._yassi(top - from))
		KA.iz(pj, ID, top, Vector2(6.0, 6.0) * VFX.yog, 10.0)
		G1._isik(pj, top + Vector3.UP, 4.0, 10.0, 0.15, MAVI)
		pj.shake(0.6)
		Sfx.play("earth", top, 0.6))
	var goal: Vector3 = pj.gp(tt.global_position) if tt else pj.gp(c.global_position + c.face_dir() * 10.0)
	for k in 14:   # kayalar yamaçtan yuvarlanarak iner
		var off = Vector3(randf_range(-4.0, 4.0), 0, randf_range(-4.0, 4.0))
		var s = randf_range(0.9, 1.8)
		pj.after(0.4 + k * 0.08, func():
			var cc = cw.get_ref()
			if cc == null or not pj.live(cc):
				return
			var a: Vector3 = top + off * 0.5 + Vector3.UP * s
			var b: Vector3 = goal + off + Vector3.UP * s * 0.5
			var rk := Node3D.new()
			var gv = KA.kur(ID, "kaya%d" % (k % 3), s / maxf(1.0, VFX.yog), {"omur": 1.0, "sonme": 0.05})
			rk.add_child(gv)
			if k % 3 == 0:   # kayaların arasında ince şimşek telleri
				rk.add_child(KA.kur(ID, "tel", s / maxf(1.0, VFX.yog), {"omur": 0.9, "sonme": 0.1}))
			pj.scene_add(rk, a)
			var ek: Vector3 = (b - a).cross(Vector3.UP).normalized()
			if ek.length() < 0.5:
				ek = Vector3.RIGHT
			var rw: WeakRef = weakref(rk)
			var roll = func(_i, u):
				var r = rw.get_ref()
				if r == null:
					return
				r.global_position = pj.gp(a.lerp(b, u)) + Vector3.UP * s * 0.5
				r.rotate(ek, -0.35)
				var c2 = cw.get_ref()
				if c2 != null and _i % 4 == 0:
					for e in pj.enemies_near(c2, r.global_position, s + 0.6):
						if is_instance_valid(e) and not e.is_dead():
							e.take_hit(pj.inf(c2, ID, 0.35, {"knock": 9.0, "launch": 2.5, "kind": "heavy", "hitstop": 0.02, "dir": (b - a).normalized()}))
			pj.every(0.9, 0.03, roll, func():
				var r = rw.get_ref()
				if r != null:
					KA.koy(pj, KA.kur(ID, "kirik", s), pj.gp(r.global_position), G1._yassi(b - a))
					r.queue_free()))


# ================================================================ Raido Hashiri (kara şimşek)
static func raido_hashiri(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "raido_hashiri"
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 22.0)
	var d: Vector3 = pj._face(c, tt)
	pj.anim(c, "crouch", 1.6)
	var cw: WeakRef = weakref(c)
	var tw = weakref(tt) if tt else null
	var start: Vector3 = pj.gp(c.global_position + d * 1.0)
	var prev = {"p": start}
	Sfx.play("zap", start, 0.7)
	G1._isik(pj, start + Vector3.UP * 0.3, 3.0, 6.0, 0.1, KARA)
	pj.every(0.5, 0.04, func(_i, k):
		var x = tw.get_ref() if tw else null
		var end: Vector3 = pj.gp(x.global_position) if x != null and is_instance_valid(x) else start + d * 12.0
		var p: Vector3 = pj.gp(start.lerp(end, k)) + Vector3(randf_range(-0.3, 0.3), 0.05, randf_range(-0.3, 0.3))
		var L: float = (prev["p"] as Vector3).distance_to(p)
		if L > 0.1:
			G4._kopru(pj, ID, "oluk", prev["p"], p)
		if L > 0.2:
			KA.iz(pj, ID, (prev["p"] + p) * 0.5, Vector2(0.8, L * 1.1), 6.0, G1._yassi(p - prev["p"]), 1.0, "oluk_iz")
		prev["p"] = p, func():
		var cc = cw.get_ref()
		var x = tw.get_ref() if tw else null
		var at: Vector3 = pj.gp(x.global_position) if x != null and is_instance_valid(x) else start + d * 12.0
		KA.koy(pj, KA.kur(ID, "dis"), at, d)
		KA.koy(pj, KA.kur(ID, "kaya"), at, d)
		KA.iz(pj, ID, at, Vector2(3.6, 3.6) * VFX.yog, 8.0, d)
		G1._isik(pj, at + Vector3.UP * 3.0, 6.0, 12.0, 0.2, KARA)
		Sfx.play("thunder", at, 0.9)
		if cc == null or not pj.live(cc):
			return
		for e in pj.enemies_near(cc, at, 2.2):
			if is_instance_valid(e) and not e.is_dead():
				e.take_hit(pj.inf(cc, ID, 1.5, {"knock": 1.0, "launch": 9.0, "kind": "heavy", "element": "raiton", "stun": 0.6, "hitstop": 0.08, "dir": Vector3.UP}))
				G1._isabet(e, ID, 0.6))


# ================================================================ Sorei no Kane
static func sorei_no_kane(pj: PathJutsu, c: Node3D, _t: Node3D) -> void:
	const ID := "sorei_no_kane"
	pj.busy(c, 0.9)
	pj.anim(c, "crouch", 1.5)
	var cw: WeakRef = weakref(c)
	var cen: Vector3 = pj.gp(c.global_position)
	var hitk = {}
	for k in 3:
		pj.after(0.2 + k * 0.32, func():
			var cc = cw.get_ref()
			if cc == null or not pj.live(cc):
				return
			Sfx.play("thunder", cen, 1.6 - k * 0.2)
			var span := 5.0 + k * 1.5   # çan her vuruşta daha geniş yayılır
			var yon := Vector3.FORWARD.rotated(Vector3.UP, k * 0.7)
			KA.koy(pj, KA.kur(ID, "vurus"), cen, yon)
			KA.koy(pj, KA.kur(ID, "halka", (0.8 + span) / 5.0), cen, yon)
			if k == 2:
				KA.iz(pj, ID, cen, Vector2(13.0, 13.0), 10.0, yon)
			G1._isik(pj, cen + Vector3.UP * 0.5, 4.0, 10.0, 0.15, MAVI)
			pj.every(0.3, 0.03, func(_i, kk):
				var c2 = cw.get_ref()
				if c2 == null or not pj.live(c2):
					return
				var r = 0.8 + kk * span
				for e in pj.enemies_near(c2, cen, r + 0.5):
					if not is_instance_valid(e) or e.is_dead():
						continue
					var key = "%d_%d" % [e.get_instance_id(), k]
					var dd = Vector2(e.global_position.x - cen.x, e.global_position.z - cen.z).length()
					if hitk.has(key) or dd < r - 1.2:
						continue
					hitk[key] = true
					e.take_hit(pj.inf(c2, ID, 0.55, {"knock": 3.0, "kind": "heavy", "element": "raiton", "stun": 0.5, "hitstop": 0.04}))
					G1._isabet(e, ID, 0.4)))


# ================================================================ Chidori Senbon
static func chidori_senbon(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "chidori_senbon"
	pj.busy(c, 0.6)
	var tt = pj.tg(c, t, 24.0)
	var from = pj.hand_pos(c, true)
	G2._el_yuk(pj, c, ID, 0.3)
	pj.after(0.2, func():
		if not pj.live(c):
			return
		for k in 16:
			var dir: Vector3 = pj.aim_at(c, tt, from).rotated(Vector3.UP, deg_to_rad((k - 7.5) * 3.2)).rotated(Vector3.RIGHT, deg_to_rad(randf_range(-3.0, 3.0)))
			var nd := G1._mermi(KA.kur(ID, "igne", 1.0 / maxf(1.0, VFX.yog), {"omur": 0.9, "sonme": 0.05}), dir)
			pj.shot(c, from, dir, 50.0, nd, pj.inf(c, ID, 0.12, {"knock": 0.5, "kind": "light", "element": "raiton", "stun": 0.3}), null, false, 0.8, func(p, _h):
				KA.koy(pj, KA.kur(ID, "vur", 1.0), p, dir))
		G1._isik(pj, from, 4.0, 10.0, 0.1, MAVI)
		Sfx.play("chidori", from, 1.5, 0.6))
