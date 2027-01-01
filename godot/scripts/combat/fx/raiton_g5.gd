extends RefCounted
## Raiton grup 5. Görünen her şey Blender'dan: plan/blender/raiton/grup_f.py (2. tur canlı şimşek dili).
## Hasar, menzil, süre, sersemletme eski kayıttaki (LightningFX / RaitonFXA/B) değerlerle; yalnız görünüş ve ses yeni.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")
const G1 = preload("res://scripts/combat/fx/raiton_g1.gd")
const G4 = preload("res://scripts/combat/fx/raiton_g4.gd")
const MAVI := Color(0.45, 0.75, 1.0)


# ================================================================ Raiso Gekishin
static func raiso_gekishin(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "raiso_gekishin"
	pj.busy(c, 0.8)
	pj.after(0.25, func():
		if not pj.live(c):
			return
		var o := pj.gp(c.global_position)
		G1._isik(pj, o + Vector3.UP * 0.3, 4.0, 8.0, 0.25, MAVI)
		KA.iz(pj, ID, o, Vector2(2.4, 2.4) * VFX.yog, 4.0, Vector3.FORWARD, 1.0, "cukur")
		var targets = pj.enemies_near(c, o, 20.0)
		for k in 6:
			var dest: Vector3 = pj.gp(targets[k % targets.size()].global_position) if not targets.is_empty() else pj.gp(o + Vector3(cos(k * TAU / 6.0), 0, sin(k * TAU / 6.0)) * 10.0)
			var pts := []
			for s in 8:
				pts.append(pj.gp(o.lerp(dest, s / 7.0) + Vector3(randf_range(-0.8, 0.8), 0, randf_range(-0.8, 0.8))))
			var f = KA.kur(ID, "fare", 1.3, {"omur": 0.5 + k * 0.03, "sonme": 0.05})
			KatonLib.put(pj, f, pts[0])
			var tw = f.create_tween()
			tw.tween_interval(k * 0.03)
			for s in 7:
				var a: Vector3 = pts[s]
				var b: Vector3 = pts[s + 1]
				tw.tween_callback(func():
					if is_instance_valid(f) and a.distance_to(b) > 0.05:
						f.look_at(f.global_position + G1._yassi(b - a), Vector3.UP)
					KA.iz(pj, ID, (a + b) * 0.5, Vector2(0.5, a.distance_to(b)), 2.5, G1._yassi(b - a)))
				tw.tween_property(f, "global_position", b, 0.06)
			pj.after(0.5 + k * 0.03, func():
				KA.koy(pj, KA.kur(ID, "sutun"), dest, Vector3.FORWARD.rotated(Vector3.UP, k * 1.1))
				KA.iz(pj, ID, dest, Vector2(2.6, 2.6) * VFX.yog, 5.0, Vector3.FORWARD, 1.0, "cukur")
				G1._isik(pj, dest + Vector3.UP, 4.0, 8.0, 0.2, MAVI)
				if pj.live(c):
					for e in pj.hit(c, dest + Vector3.UP, 2.4, pj.inf(c, ID, 0.45, {"knock": 3.0, "launch": 5.0, "kind": "heavy", "element": "raiton", "stun": 0.6})):
						G1._isabet(e, ID, 0.6))
		pj.shake(0.5))
	Sfx.play("thunder", c.global_position, 1.3)


# ================================================================ Raiton: Amigumo
static func amigumo(pj: PathJutsu, c: Node3D, _t: Node3D) -> void:
	const ID := "raiton_amigumo"
	pj.busy(c, 0.7)
	var at := pj.gp(c.global_position)
	KA.koy(pj, KA.kur(ID, "ag", 1.0, {"omur": 8.4, "sonme": 0.5, "dogus": 0.2}), at, c.face_dir())
	G1._isik(pj, at + Vector3.UP * 0.3, 4.0, 10.0, 0.25, MAVI)
	var cw: WeakRef = weakref(c)
	pj.every(8.4, 0.3, func(_i, _k):
		var cx = cw.get_ref()
		if cx == null:
			return
		for e in pj.enemies_near(cx, at, 8.0):
			if randf() < 0.3:
				pj.st(e, "stun", 0.6)
				G4._kopru(pj, ID, "cak", pj.gp(e.global_position) + Vector3.UP * 0.05, e.global_position + Vector3.UP * 1.6)
				G1._isabet(e, ID, 0.6)
				e.take_hit(pj.inf(cx, ID, 0.12, {"knock": 0.0, "kind": "light", "element": "raiton"})), Callable())
	Sfx.play("thunder", at, 1.2)


# ================================================================ Raiton: Bakurai
static func raiton_bakurai(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "raiton_bakurai"
	pj.busy(c, 0.6)
	var tt = pj.tg(c, t, 24.0)
	var at := pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 10.0)
	G4._kopru(pj, ID, "at", pj.hand_pos(c, true), at)
	KA.koy(pj, KA.kur(ID, "gomul", 1.0, {"omur": 0.65, "sonme": 0.05}), at, Vector3.FORWARD)
	KA.iz(pj, ID, at, Vector2(2.2, 2.2), 1.0)
	pj.after(0.6, func():
		var yon := Vector3.FORWARD.rotated(Vector3.UP, randf() * TAU)
		KA.koy(pj, KA.kur(ID, "patla"), at, yon)
		KA.koy(pj, KA.kur(ID, "kaya"), at, yon)
		pj.after(0.5, func():
			KA.koy(pj, KA.kur(ID, "yarik", 1.0, {"omur": 8.0, "sonme": 0.6}), at, yon))
		KA.iz(pj, ID, at, Vector2(7.2, 7.2) * VFX.yog, 10.0, yon)
		G1._isik(pj, at + Vector3.UP, 10.0, 16.0, 0.3, MAVI)
		if pj.live(c):
			for e in pj.hit(c, at + Vector3.UP, 4.5, pj.inf(c, ID, 1.4, {"knock": 6.0, "launch": 10.0, "kind": "heavy", "element": "raiton", "stun": 0.8})):
				G1._isabet(e, ID, 0.8)
		pj.shake(0.8)
		Sfx.play("thunder", at, 1.0))
	Sfx.play("chidori", at, 1.4)


# ================================================================ Raiton: Raigen Raikōchū
static func raigen_raikochu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "raiton_raigen_raikochu"
	var _tt = pj.tg(c, t, 16.0)
	pj.busy(c, 0.6)
	var o: Vector3 = c.global_position
	var g := pj.gp(o)
	KA.koy(pj, KA.kur(ID, "demet"), g, c.face_dir())
	KA.iz(pj, ID, g, Vector2(4.4, 4.4) * VFX.yog, 8.0)
	G1._isik(pj, o + Vector3.UP * 2.0, 12.0, 18.0, 0.45, Color(0.9, 0.95, 1.0))
	for e in pj.enemies_near(c, c.global_position, 12.0):
		pj.st(e, "stun", 2.5)
		if e.has_method("lose_target"):
			e.lose_target(2.5)
		var h = e.get("height")
		e.add_child(KA.kur(ID, "sahte", (float(h) / 1.75 if h != null else 1.0) / maxf(1.0, VFX.yog), {"omur": 2.5, "sonme": 0.2}))
	Sfx.play("thunder", c.global_position, 1.5)


# ================================================================ Raigeki no Yoroi
static func raigeki_no_yoroi(pj: PathJutsu, c: Node3D, _t: Node3D) -> void:
	const ID := "raigeki_no_yoroi"
	pj.busy(c, 0.5)
	var g := pj.gp(c.global_position)
	KA.koy(pj, KA.kur(ID, "ates"), g, c.face_dir())
	KA.iz(pj, ID, g, Vector2(4.0, 4.0) * VFX.yog, 8.0)
	G1._isik(pj, c.global_position + Vector3.UP, 6.0, 10.0, 0.6, MAVI)
	var h = c.get("height")
	var z = KA.kur(ID, "zirh", (float(h) / 1.75 if h != null else 1.0) / maxf(1.0, VFX.yog), {"omur": 12.0, "sonme": 0.3, "dogus": 0.15})
	c.add_child(z)
	if c is Player:
		Buffs.add("raigeki_no_yoroi", 12.0, {"armor": 0.75})
	elif c.has_method("add_buff"):   # yapay zekâ da aynı zırhı alır
		c.add_buff("raigeki_no_yoroi", 12.0, {"armor": 0.75})
	var cw: WeakRef = weakref(c)
	pj.every(12.0, 0.3, func(_i, _k):
		var cx = cw.get_ref()
		if cx == null or not pj.live(cx):
			return
		for e in pj.enemies_near(cx, cx.global_position, 1.8):
			if pj.live(e):
				var v: Vector3 = e.global_position - cx.global_position
				v.y = 0
				G4._kopru(pj, ID, "carp", cx.global_position + Vector3.UP, e.global_position + Vector3.UP)
				G1._isabet(e, ID, 0.5)
				pj.hit(cx, e.global_position + Vector3.UP, e.radius + 0.3, pj.inf(cx, ID, 0.2, {"knock": 10.0, "kind": "heavy", "element": "raiton", "stun": 0.5, "dir": v.normalized()})), Callable())
	Sfx.play("chidori", c.global_position, 1.0)
