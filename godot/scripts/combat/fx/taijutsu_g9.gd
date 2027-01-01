extends RefCounted
## Taijutsu grup 9. Görünen her şey Blender'dan: plan/blender/taijutsu/grup_9.py (kendi boyası shaders/taijutsu).
## Hasar, menzil, süre eski kayıttakiyle aynı (p_tsuga = _beast_flames + c_tsuga, p_kage_buyo, TaijutsuFXB.gekito_yokaku / goken,
## AkijugoFXA.nikudan_hari_sensha); yalnız görünüş yeni.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")
const UP := Vector3.UP
const LEAF := Color(0.55, 0.85, 0.35)


static func _duz(v: Vector3) -> Vector3:
	var f := Vector3(v.x, 0.0, v.z)
	return f.normalized() if f.length() > 0.01 else Vector3.FORWARD


static func _bag(pj: Node, c: Node3D, id: String, ad: String, kemik: String, sn: float, olc := 1.0) -> Node3D:
	var ba = pj.bone_attach(c, kemik)
	if ba == null:
		return null
	var n = KA.kur(id, ad, olc / maxf(1.0, VFX.yog), {"omur": sn, "sonme": 0.15})
	ba.add_child(n)
	pj.free_after(sn + 0.2, ba)
	return n


# ================================================================ Tsūga
static func tsuga(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "tsuga"
	for side in ["RightHand", "LeftHand", "RightFoot", "LeftFoot"]:   # canavar chakrası el ve ayaklarda
		_bag(pj, c, ID, "pence", side, 1.6)
	var chain = []
	var tt = pj.tg(c, t, 14.0)
	var drill = KA.kur(ID, "matkap", 0.75, {"omur": 99.0, "dogus": 0.1})
	c.add_child(drill)
	drill.top_level = true
	var follow = Game.safe_loops(drill.create_tween())
	follow.tween_callback(func():
		if not is_instance_valid(c):
			return
		drill.global_position = c.global_position + UP * 1.0
		var v: Vector3 = c.velocity if "velocity" in c else Vector3.ZERO
		v.y = 0
		if v.length() < 1.0:
			v = c.face_dir()
		drill.look_at(drill.global_position + v.normalized(), UP))
	follow.tween_interval(0.016)
	var st = {"done": false}
	var reveal = func():
		st["done"] = true
		if is_instance_valid(drill):
			drill.queue_free()
		if is_instance_valid(c) and c.get("model"):
			c.model.visible = true
	c.get_tree().create_timer(2.0).timeout.connect(reveal)   # emniyet: kombo kesilse de beden en geç 2 sn sonra görünür
	var step = func(next_t):
		var p0 = pj.gp(c.global_position)
		KA.iz(pj, ID, p0, Vector2(1.6, 3.0), 1.6, _duz(c.face_dir()), 0.0, "iz")
		Jutsu._dash(c, next_t, 0.45, 26.0, func(pt):
			if not st["done"]:
				c.model.visible = false   # kanon: beden matkabın içinde görünmez
			for h in pj.hit(c, pt, 1.4, pj.inf(c, ID, 1.0, {"knock": 10.0, "launch": 4.0, "kind": "heavy"}), chain):
				chain.append(h)
				KA.koy(pj, KA.kur(ID, "carpma", 1.0), h.global_position + UP, -_duz(c.face_dir())))
	step.call(tt)
	pj.every(1.4, 0.47, func(i, _k):
		if i == 0:
			return
		var nxt = null
		for e in pj.enemies_near(c, c.global_position, 9.0):
			if not e in chain:
				nxt = e
		if nxt:
			step.call(nxt), reveal)
	Sfx.play("wind", c.global_position, 1.8)


# ================================================================ Kage Buyō
static func kage_buyo(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "kage_buyo"
	var tt = pj.tg(c, t, 5.0)
	pj.busy(c, 1.0)
	pj._face(c, tt)
	pj._kick_pose(c, 0.25)
	if tt == null:   # hedef yok: aynı hareket boşa yapılır (havaya kaldıran tekme, peşinden sıçrayış, tepede vuruş)
		KA.koy(pj, KA.kur(ID, "yaprak", 1.0), pj.gp(c.global_position + c.face_dir()), _duz(c.face_dir()))
		pj.after(0.25, func():
			if not pj.live(c):
				return
			pj._jump_at(c, null, 9.0, 3.0)
			KA.koy(pj, KA.kur(ID, "golge", 1.0), c.global_position, _duz(c.face_dir()))
			pj.after(0.25, func():
				if pj.live(c):
					pj.anim(c, "hook", 1.6)
					for h in pj.hit(c, c.global_position + UP + c.face_dir() * 1.1, 1.3, pj.inf(c, ID, 0.9, {"knock": 8.0, "launch": -8.0, "kind": "heavy"})):
						KA.koy(pj, KA.kur(ID, "vurus", 1.0), h.global_position + UP, _duz(c.face_dir()))))
		return
	tt.take_hit(pj.inf(c, ID, 0.4, {"knock": 0.0, "launch": 13.0, "kind": "heavy"}))
	KA.koy(pj, KA.kur(ID, "yaprak", 1.0), pj.gp(tt.global_position), _duz(c.face_dir()))
	pj.after(0.3, func():
		if not pj.live(c) or not pj.live(tt):
			return
		c.global_position = tt.global_position - c.face_dir() * 0.8 - UP * 0.6
		if c is CharacterBody3D:
			c.velocity = UP * 3.0
		KA.koy(pj, KA.kur(ID, "golge", 1.0), c.global_position, _duz(c.face_dir()))
		Combat.popup_text(c.global_position + UP * 2.2, "Kage Buyō!", LEAF)
		pj.after(0.2, func():
			if pj.live(tt):
				pj.anim(c, "hook", 1.6)
				tt.take_hit(pj.inf(c, ID, 0.9, {"knock": 8.0, "launch": -8.0, "kind": "heavy"}))
				KA.koy(pj, KA.kur(ID, "vurus", 1.0), tt.global_position + UP, _duz(c.face_dir()))))


# ================================================================ Gekitō Yōkaku
static func gekito_yokaku(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "gekito_yokaku"
	var tt = pj.tg(c, t, 10.0)
	pj.busy(c, 0.7)
	var hn = _bag(pj, c, ID, "boynuz", "RightHand", 0.8)
	if hn:
		hn.dogus = 0.2
	pj.after(0.2, func():
		if not pj.live(c):
			return
		var d = pj._jump_at(c, tt, 0.0, 26.0 if tt else 12.0)
		var y = KA.kur(ID, "yagmur", 1.0)
		c.add_child(y)
		y.top_level = true
		y.global_position = c.global_position + UP * 1.1
		y.look_at(y.global_position + _duz(d), UP)
		pj.after(0.12, func():
			if pj.live(c):
				var hs = pj.hit(c, c.global_position + UP * 1.1 + d * 1.4, 1.6, pj.inf(c, ID, 1.6, {"knock": 14.0, "kind": "heavy", "bleed": 4.0, "hitstop": 0.08}))
				if not hs.is_empty():
					KA.koy(pj, KA.kur(ID, "del", 1.0), hs[0].global_position + UP * 1.0, _duz(d))
					pj.shake(0.25)))
	Sfx.play("whoosh", c.global_position, 1.0)


# ================================================================ Nikudan Hari Sensha
static func nikudan_hari_sensha(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "nikudan_hari_sensha"
	var ball = KA.kur(ID, "top", 1.0, {"omur": 99.0, "dogus": 0.15})
	c.add_child(ball)
	ball.position = Vector3(0, 1.6, 0)
	c.model.visible = false
	var last = {}
	var n = {"i": 0}
	Jutsu._dash(c, t, 1.6, 24.0, func(pt):
		if is_instance_valid(ball):
			var v: Vector3 = c.velocity if "velocity" in c else Vector3.ZERO
			if Vector2(v.x, v.z).length() > 1.0:
				ball.look_at(ball.global_position + _duz(v), UP)
		n["i"] += 1
		if n["i"] % 4 == 0:
			var g = pj.gp(c.global_position)
			KA.iz(pj, ID, g, Vector2(3.2, 3.2), 2.5, _duz(c.face_dir()), 0.0, "iz")
			KA.koy(pj, KA.kur(ID, "oluk", 1.0), g, _duz(c.face_dir()))
		for e in pj.enemies_near(c, pt, 2.4):
			if not last.has(e.get_instance_id()):   # hedef başına tek, tam darbe
				last[e.get_instance_id()] = true
				var dv = _duz(e.global_position - c.global_position)
				KA.koy(pj, KA.kur(ID, "carpma", 1.2), e.global_position + UP, dv)
				pj.hit(c, e.global_position + UP, 1.0, pj.inf(c, ID, 2.0, {"knock": 9.0, "launch": 3.0, "kind": "heavy", "bleed": 3.0})), func():
		ball.queue_free()
		if is_instance_valid(c):
			c.model.visible = true)
	Sfx.play("earth", c.global_position, 0.8)


# ================================================================ Gōken
static func goken(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "goken"
	var tt = pj.tg(c, t, 7.0)
	var d = pj._jump_at(c, tt, 0.0, 16.0 if tt else 4.0)
	pj.busy(c, 0.5)
	var h = KA.kur(ID, "hiz", 1.0)
	c.add_child(h)
	h.position = UP
	h.top_level = false
	h.look_at(c.global_position + UP + _duz(d), UP)
	pj.after(0.18, func():
		if not pj.live(c):
			return
		pj.anim(c, "cross", 1.8)
		var fist = c.global_position + UP * 1.2 + d * 1.3
		KA.koy(pj, KA.kur(ID, "halka", 1.0), fist, _duz(d))
		var hs = pj.hit(c, fist, 1.8, pj.inf(c, ID, 1.5, {"knock": 16.0, "kind": "heavy", "hitstop": 0.08}))
		if not hs.is_empty():
			KA.koy(pj, KA.kur(ID, "fon", 1.0), hs[0].global_position + UP * 1.2, _duz(d))
			pj.shake(0.35)
		Sfx.play("punch", c.global_position, 0.9))
