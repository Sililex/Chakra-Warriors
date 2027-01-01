extends RefCounted
## Taijutsu grup 5. Görünen her şey Blender'dan: plan/blender/taijutsu/grup_5.py (kendi boyası shaders/taijutsu).
## Hasar, menzil, süre eski kayıttakiyle aynı (FinalFX1.dankoku, p_yukoju, p_suiken, TaijutsuFXA.dainamikku_entori / hayanie);
## yalnız görünüş yeni.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")
const UP := Vector3.UP


static func _duz(v: Vector3) -> Vector3:
	var f := Vector3(v.x, 0.0, v.z)
	return f.normalized() if f.length() > 0.01 else Vector3.FORWARD


# ================================================================ Dankoku
static func dankoku(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "dankoku"
	var tt = pj.tg(c, t, 14.0)
	pj.busy(c, 1.6)
	var d = pj._face(c, tt)
	var cw = weakref(c)
	var tw = weakref(tt) if tt else null
	var L = c.global_position.distance_to(tt.global_position) - 1.8 if tt else 6.0
	if c is CharacterBody3D:
		c.velocity = d * clampf(L / 0.62, 0.0, 22.0) + UP * 9.0   # sıçrayış
	KA.koy(pj, KA.kur(ID, "sicra", 1.0), pj.gp(c.global_position), _duz(d))
	Sfx.play("leap", c.global_position, 0.9)
	var hh = pj._kubi_step(c, 5, 1.1)
	pj.after(minf(hh, 0.8), func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var x = tw.get_ref() if tw else null
		if x != null and pj.live(x):
			pj._face(cc, x)
		if cc is CharacterBody3D:
			cc.velocity = Vector3.DOWN * 18.0
		var f: Vector3 = cc.face_dir()
		var at: Vector3 = pj.gp(cc.global_position + f * 2.3)
		KA.koy(pj, KA.kur(ID, "kesik", 1.0), cc.global_position, _duz(f))
		KA.koy(pj, KA.kur(ID, "levha", 1.0), at, _duz(f))
		KA.koy(pj, KA.kur(ID, "toz", 1.0), at, _duz(f))
		KA.iz(pj, ID, at, Vector2(7.0, 7.0), 4.0, _duz(f), 0.0, "iz")
		pj.shake(1.0)
		Sfx.play("boom", at, 0.7)
		var hz = Combat.hit_zone(cc, pj.gp(cc.global_position), f, 4.2, 30.0, 3.4, pj.inf(cc, ID, 2.8, {"knock": 6.0, "launch": 2.5, "kind": "heavy", "stun": 1.0, "bleed": 4.0, "hitstop": 0.14}))
		for e in pj.enemies_near(cc, at, 3.4):   # ezilen zemin çevreyi de sarsar
			if e in hz:
				continue
			e.take_hit(pj.inf(cc, ID, 0.6, {"knock": 8.0, "launch": 3.0, "kind": "heavy"})))


# ================================================================ Yūkōju
static func yukoju(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "yukoju"
	var tt = pj.tg(c, t, 7.0)
	pj.busy(c, 1.25)
	pj._jump_at(c, tt, 0.0, 12.0 if tt and tt.global_position.distance_to(c.global_position) > 2.2 else 2.0)
	var cw = weakref(c)
	var tw = weakref(tt) if tt else null
	var steps = [["hook", 0.14, 0.45], ["kick", 0.42, 0.5], ["kick", 0.7, 0.6]]
	for k in 3:
		pj.after(float(steps[k][1]), func():
			var cc = cw.get_ref()
			if cc == null or not pj.live(cc):
				return
			var x = tw.get_ref() if tw else null
			var fd: Vector3 = pj._face(cc, x) if x != null and pj.live(x) else cc.face_dir()
			if x != null and pj.live(x) and cc is CharacterBody3D:
				cc.velocity = fd * clampf((cc.global_position.distance_to(x.global_position) - 1.2) / 0.1, 0.0, 16.0)
			if String(steps[k][0]) == "kick":
				pj._kick_pose(cc, 0.22)
			else:
				pj.anim(cc, "hook", 2.0)
			var p = cc.global_position + UP * 1.1 + fd * 1.2
			if not pj.mhit(cc, p, 2.0, pj.inf(cc, ID, float(steps[k][2]), {"knock": 1.5, "kind": "light", "hitstop": 0.04, "dir": fd})).is_empty():
				KA.koy(pj, KA.kur(ID, "vurus", 1.0), p, _duz(fd))
			Sfx.play("punch", p, 1.0 + k * 0.1))
	pj.after(0.98, func():   # yapraklar yerden fışkırır
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var x = tw.get_ref() if tw else null
		var at: Vector3 = pj.gp(x.global_position) if x != null and pj.live(x) else pj.gp(cc.global_position + cc.face_dir() * 1.6)
		KA.koy(pj, KA.kur(ID, "yaprak", 1.0), at)
		KA.koy(pj, KA.kur(ID, "girdap", 1.0), at)
		Sfx.play("wind", at, 1.3)
		for e in pj.enemies_near(cc, at, 2.8):
			e.take_hit(pj.inf(cc, ID, 1.3, {"knock": 2.0, "launch": 11.0, "kind": "heavy", "hitstop": 0.07})))


# ================================================================ Suiken
static func suiken(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "suiken"
	var tt = pj.tg(c, t, 6.0)
	var d = pj._face(c, tt)
	pj.busy(c, 1.2)
	for k in 5:
		pj.after(k * 0.2, func():
			if not pj.live(c):
				return
			var wob = d.rotated(UP, randf_range(-0.8, 0.8))
			if c is CharacterBody3D:
				c.velocity = wob * 6.0 + UP * (2.0 if k == 3 else 0.0)
			pj.anim(c, ["jab", "hook", "cross", "slide", "hook"][k], 1.7)
			var at = c.global_position + UP * (0.5 if k == 3 else 1.1) + wob * 1.1
			for e in pj.mhit(c, at, 1.6, pj.inf(c, ID, 0.45, {"knock": 4.0, "kind": "heavy"})):
				var y = KA.koy(pj, KA.kur(ID, "vurus", 1.0), e.global_position + UP, -_duz(wob))
				y.rotate_object_local(Vector3(0, 0, 1), randf() * TAU)
				pj.shake(0.49)
			Sfx.play("punch", at, 1.0 + randf() * 0.3))


# ================================================================ Dainamikku Entorī
static func dainamikku_entori(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "dainamikku_entori"
	var d = pj._face(c, pj.tg(c, t, 14.0))
	pj.busy(c, 0.6)
	pj._kick_pose(c, 0.55)
	if c is CharacterBody3D:
		c.velocity = d * 22.0 + UP * 4.0
	var p0 = pj.gp(c.global_position)
	KA.koy(pj, KA.kur(ID, "kalkis", 1.0), p0, _duz(d))
	KA.iz(pj, ID, p0 - d * 0.6, Vector2(1.6, 3.2), 3.0, _duz(d), 0.0, "iz")
	var h = KA.kur(ID, "hiz", 1.0, {"omur": 0.5, "sonme": 0.08})
	h.top_level = true
	c.add_child(h)
	var done := {"v": false}
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var h_kutu := [h]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(0.5, 1.0 / 30.0, func(_fi, _k):
		var h_can = VFX.canli(h_kutu)
		var c_can: Node3D = VFX.canli(c_kutu)
		if done["v"] or not pj.live(c_can):
			return
		if is_instance_valid(h_can):
			h_can.global_position = c_can.global_position
			h_can.look_at(h_can.global_position + _duz(d), UP)
		var hs = pj.hit(c_can, c_can.global_position + UP * 0.9 + d * 0.8, 1.2, pj.inf(c_can, ID, 1.4, {"knock": 22.0, "launch": 4.0, "kind": "heavy", "dir": d}))
		if not hs.is_empty():
			done["v"] = true
			if is_instance_valid(h_can):
				h_can.bitir(0.05)
			pj.shake(0.4)
			KA.koy(pj, KA.kur(ID, "darbe", 1.0), hs[0].global_position + UP, _duz(d))
			if c_can is CharacterBody3D:
				c_can.velocity = -d * 5.0 + UP * 5.0)


# ================================================================ Hayanie
static func hayanie(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "hayanie"
	var tt = pj.tg(c, t, 4.0)
	pj.busy(c, 0.8)
	pj._face(c, tt)
	pj.anim(c, "push", 1.4)
	if tt == null:
		return
	pj.st(tt, "stun", 1.2)
	var y0 = tt.global_position
	KA.koy(pj, KA.kur(ID, "durt", 1.0), y0 + UP * 1.1, -_duz(c.face_dir()))
	var yk = KA.kur(ID, "yukari", 1.0, {"omur": 0.25, "sonme": 0.05})
	tt.add_child(yk)
	var tw = tt.create_tween()
	tw.tween_property(tt, "global_position", y0 + UP * 2.2 + c.face_dir() * 0.5, 0.25)
	tw.tween_callback(func():
		if pj.live(tt):
			KA.koy(pj, KA.kur(ID, "asagi", 1.0), tt.global_position, _duz(c.face_dir())))
	tw.tween_property(tt, "global_position", pj.gp(y0 + c.face_dir() * 1.5), 0.12)
	tw.tween_callback(func():
		if pj.live(tt):
			tt.take_hit(pj.inf(c, ID, 1.6, {"knock": 2.0, "kind": "heavy"}))
			var at = tt.global_position
			KA.iz(pj, ID, at, Vector2(3.4, 3.4), 3.0, Vector3.ZERO, 0.0, "iz")
			KA.koy(pj, KA.kur(ID, "carpma", 1.0), pj.gp(at) + UP * 0.15, Vector3.FORWARD.rotated(UP, randf() * TAU))
			pj.shake(0.5)
			Sfx.play("hit_heavy", tt.global_position, 1.0))
