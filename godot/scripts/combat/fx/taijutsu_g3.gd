extends RefCounted
## Taijutsu grup 3. Görünen her şey Blender'dan: plan/blender/taijutsu/grup_3.py (kendi boyası shaders/taijutsu).
## Hasar, menzil, süre, zehir, bağlama eski kayıttakiyle aynı (TaijutsuFXA.bunshin_taiatari, WeaponFX.hagoromo_tennyo_no_mai,
## ClanFX.konoha_kanransha / jarangeki / shunraijin); yalnız görünüş yeni.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")
const UP := Vector3.UP


static func _duz(v: Vector3) -> Vector3:
	var f := Vector3(v.x, 0.0, v.z)
	return f.normalized() if f.length() > 0.01 else Vector3.FORWARD


static func _isik(pj: Node, p: Vector3, guc: float, menzil: float, sn: float, renk: Color) -> void:
	KA.isik(pj, p, guc, menzil, sn).light_color = renk


# ================================================================ Bunshin Taiatari
static func bunshin_taiatari(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "bunshin_taiatari"
	var tt = pj.tg(c, t, 16.0)
	pj.busy(c, 0.8)
	if tt == null:
		return
	var d = (tt.global_position - c.global_position)
	d.y = 0
	d = d.normalized()
	for k in 4:
		var q = pj.gp(c.global_position + d.cross(UP) * (k - 1.5) * 0.9)
		KA.koy(pj, KA.kur(ID, "pof", 1.0), q + UP * 0.6, d)
		var cl = pj.decoy(c, q, 1.2)
		if cl:
			var tw = cl.create_tween()
			tw.tween_interval(0.1 + k * 0.06)
			tw.tween_callback(func():
				if is_instance_valid(cl) and pj.live(tt):
					var h = KA.kur(ID, "hiz", 1.0, {"omur": 0.3, "sonme": 0.05})
					h.top_level = true
					cl.add_child(h)
					h.global_position = cl.global_position + UP
					h.look_at(h.global_position + _duz(tt.global_position - cl.global_position), UP))
			tw.tween_property(cl, "global_position", tt.global_position + UP * (0.3 + k * 0.3), 0.3).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
			tw.tween_callback(func():
				if pj.live(tt):
					KA.koy(pj, KA.kur(ID, "yigin", 1.0 + k * 0.3), tt.global_position + UP * (0.6 + k * 0.25), -d)
					if k == 3:
						KA.iz(pj, ID, tt.global_position, Vector2(2.8, 2.8), 2.5, Vector3.ZERO, 0.0, "iz")
					pj.shake(0.5 if k == 3 else 0.15)
					tt.take_hit(pj.inf(c, "bunshin_taiatari", 0.45, {"knock": 6.0 + k * 3.0, "kind": "heavy"}))
				KA.koy(pj, KA.kur(ID, "pof", 1.0), cl.global_position + UP, d)
				cl.queue_free())
	Sfx.play("poof", c.global_position, 1.1)


# ================================================================ Hagoromo: Tennyo no Mai
static func hagoromo_tennyo_no_mai(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "hagoromo_tennyo_no_mai"
	var tt = pj.tg(c, t, 10.0)
	pj.busy(c, 1.2)
	var d = pj._face(c, tt)
	var cw = weakref(c)
	var f0 = c.facing if "facing" in c else 0.0
	var hitk = {}
	var km = KA.kur(ID, "kumas", 1.0, {"omur": 1.1, "sonme": 0.2})   # bedenle gider, kendi döner
	c.add_child(km)
	var tick = func(i, k):
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		if "facing" in cc:
			cc.facing = f0 + k * TAU * 3.0
		if cc is CharacterBody3D:
			cc.velocity = d * 6.0
		if i % 5 == 0:
			var a = randf() * TAU
			var p: Vector3 = cc.global_position + UP * randf_range(0.7, 1.6)
			KA.koy(pj, KA.kur(ID, "tuy", 1.0), p, Vector3(cos(a), 0, sin(a)))
		for e in pj.enemies_near(cc, cc.global_position, 2.4):
			var key = "%d_%d" % [e.get_instance_id(), i / 20]
			if hitk.has(key):
				continue
			hitk[key] = true
			e.take_hit(pj.inf(cc, ID, 0.5, {"knock": 3.0, "kind": "heavy", "bleed": 1.0, "hitstop": 0.03}))
			var ep: Vector3 = e.global_position + UP * 1.0
			KA.koy(pj, KA.kur(ID, "cizik", 1.0), ep, _duz(ep - cc.global_position))
			for m in 3:
				KA.koy(pj, KA.kur(ID, "tuy", 0.5), ep, Vector3(randf_range(-1, 1), randf_range(0.0, 0.6), randf_range(-1, 1)).normalized())
	var fin = func():
		var cc = cw.get_ref()
		if cc != null and is_instance_valid(cc) and cc is CharacterBody3D:
			cc.velocity = Vector3.ZERO
	pj.every(1.1, 1.0 / 60.0, tick, fin)
	Sfx.play("whoosh", c.global_position, 1.1)


# ================================================================ Konoha Kanransha
static func _tekme(pj: PathJutsu, cc: Node3D, sg: float) -> void:
	var fd: Vector3 = cc.face_dir()
	var sd = fd.cross(UP).normalized()
	KA.koy(pj, KA.kur("konoha_kanransha", "tekme", 1.0), cc.global_position + UP * 1.0 + sd * 0.15 * sg, fd)


static func konoha_kanransha(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "konoha_kanransha"
	var tt = pj.tg(c, t, 6.0)
	pj.busy(c, 1.65)
	pj._jump_at(c, tt, 0.0, 11.0 if tt and tt.global_position.distance_to(c.global_position) > 2.0 else 1.0)
	var cw = weakref(c)
	var tw = weakref(tt) if tt else null
	pj._kick_pose(c, 0.25)
	pj.after(0.14, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		Sfx.play("punch", cc.global_position, 1.0)
		var hp = cc.global_position + UP * 1.0 + cc.face_dir() * 1.1
		_tekme(pj, cc, 1.0)
		var hs = pj.hit(cc, hp, 2.0, pj.inf(cc, ID, 0.45, {"knock": 0.0, "launch": 9.0, "kind": "heavy", "hitstop": 0.05}))
		if hs.size() > 0:
			KA.koy(pj, KA.kur(ID, "carpma", 0.8), hs[0].global_position + UP * 0.9, cc.face_dir()))
	pj.after(0.38, func():   # ikinci tekme: daha yükseğe
		var cc = cw.get_ref()
		var x = tw.get_ref() if tw else null
		if cc == null or not pj.live(cc):
			return
		if cc is CharacterBody3D:
			cc.velocity = UP * 9.0
		pj._kick_pose(cc, 0.25)
		_tekme(pj, cc, -1.0)
		if x != null and pj.live(x):
			Sfx.play("punch", x.global_position, 1.1)
			x.take_hit(pj.inf(cc, ID, 0.45, {"knock": 0.0, "launch": 12.0, "kind": "heavy", "hitstop": 0.05}))
			KA.koy(pj, KA.kur(ID, "carpma", 1.0), x.global_position + UP * 0.9, cc.face_dir())
			KA.koy(pj, KA.kur(ID, "cizgi", 1.0), x.global_position, cc.face_dir()))
	var ride = {"on": false, "w": null}
	pj.after(0.62, func():   # omuzlarına atlar
		var cc = cw.get_ref()
		var x = tw.get_ref() if tw else null
		if cc == null or x == null or not pj.live(cc) or not pj.live(x):
			return
		ride["on"] = true
		pj.st(x, "bind", 1.0)
		pj.anim(cc, "crouch", 1.4))
	var flip = func(_i, k):   # taklalarla yere çakar: ikisi birlikte döner, alçalır
		var cc = cw.get_ref()
		var x = tw.get_ref() if tw else null
		if cc == null or x == null or not pj.live(cc) or not pj.live(x) or not ride["on"]:
			return
		var g: Vector3 = pj.gp(x.global_position)
		var h = lerpf(4.5, 0.6, k)
		x.global_position = Vector3(x.global_position.x, g.y + h, x.global_position.z)
		cc.global_position = x.global_position + UP * (float(x.height) if "height" in x else 1.7) * 0.85
		for n in [cc, x]:
			if n is CharacterBody3D:
				n.velocity = Vector3.ZERO
		if x.get("model"):
			x.model.rotation.x = k * TAU * 2.0
		if cc.get("model"):
			cc.model.rotation.x = k * TAU * 2.0
		if ride["w"] == null:   # dönme dolap: ikisinin çevresinde dikey çember + yapraklar
			var w = KA.kur(ID, "tekerlek", 1.0, {"omur": 0.6, "sonme": 0.1})
			w.top_level = true
			x.add_child(w)
			ride["w"] = weakref(w)
		var wn = (ride["w"] as WeakRef).get_ref()
		if wn != null:
			wn.global_position = x.global_position + UP * 1.3
			wn.look_at(wn.global_position + _duz(cc.face_dir()), UP)
	pj.after(0.64, func(): pj.every(0.6, 0.03, flip, func():
		var cc = cw.get_ref()
		var x = tw.get_ref() if tw else null
		ride["on"] = false
		for n in [cc, x]:
			if n != null and is_instance_valid(n) and n.get("model"):
				n.model.rotation.x = 0.0
		if cc == null or not pj.live(cc):
			return
		if x != null and pj.live(x):
			var at: Vector3 = pj.gp(x.global_position)
			cc.global_position = at - cc.face_dir() * 1.3   # üstünden iner
			# baş aşağı çakılış: çatlak, toz duvarı, kaya, yaprak, çarpma çizgileri
			KA.iz(pj, ID, at, Vector2(7.0, 7.0), 4.0, Vector3.ZERO, 0.0, "iz")
			KA.koy(pj, KA.kur(ID, "cakilis", 1.0), at, cc.face_dir())
			KA.koy(pj, KA.kur(ID, "yaprak", 1.0), at, cc.face_dir())
			KA.koy(pj, KA.kur(ID, "carpma", 1.5), at + UP * 0.8, cc.face_dir())
			pj.shake(0.8)
			Sfx.play("boom", at, 1.0)
			x.take_hit(pj.inf(cc, ID, 2.2, {"knock": 2.0, "launch": 0.0, "kind": "heavy", "stun": 1.2, "hitstop": 0.12}))))


# ================================================================ Jarangeki
static func jarangeki(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "jarangeki"
	var tt = pj.tg(c, t, 7.0)
	pj.busy(c, 1.6)
	pj._jump_at(c, tt, 0.0, 12.0 if tt and tt.global_position.distance_to(c.global_position) > 2.0 else 1.0)
	var cw = weakref(c)
	var tw = weakref(tt) if tt else null
	var seq = [["slash_a", 0.1, 0.3], ["slash_b", 0.26, 0.3], ["knee", 0.46, 0.45], ["slash_a", 0.7, 0.3], ["slash_c", 0.86, 0.5]]
	for k in seq.size():
		pj.after(float(seq[k][1]), func():
			var cc = cw.get_ref()
			if cc == null or not pj.live(cc):
				return
			var x = tw.get_ref() if tw else null
			var f: Vector3 = pj._face(cc, x) if x != null and pj.live(x) else cc.face_dir()
			if x != null and pj.live(x) and cc is CharacterBody3D:
				cc.velocity = f * clampf((cc.global_position.distance_to(x.global_position) - 1.2) / 0.12, 0.0, 14.0)
			var knee = String(seq[k][0]) == "knee"
			if knee:   # çift diz: sıçrayıp iki dizle
				if cc is CharacterBody3D:
					cc.velocity += UP * 6.0
				pj.anim(cc, "crouch", 2.2)
				Sfx.play("punch", cc.global_position, 0.95)
			else:
				pj.anim(cc, String(seq[k][0]), 2.6)
				var sg = 1.0 if k % 2 == 0 else -1.0
				var y = KA.koy(pj, KA.kur(ID, "kesik", 1.0), cc.global_position + UP * 1.1, f)
				if sg < 0.0:
					y.rotate_object_local(Vector3(0, 0, 1), PI)
				var m = KA.koy(pj, KA.kur(ID, "mavi", 1.0), cc.global_position + UP * 1.1 + f * 1.2, f)
				m.rotate_object_local(Vector3(0, 0, 1), randf_range(-0.25, 0.25) * sg)
				Sfx.play("slash", cc.global_position, 1.2 + k * 0.05)
			var hs = pj.hit(cc, cc.global_position + UP * (1.3 if knee else 1.1) + f * 1.1, 2.0, pj.inf(cc, ID, float(seq[k][2]), {"knock": 1.5, "launch": 3.0 if knee else 0.0, "kind": "light", "bleed": 0.0 if knee else 2.0, "hitstop": 0.04}))
			if hs.size() > 0:   # altın parlama yıldızı (ref)
				var hp = hs[0].global_position + UP * (1.2 if knee else 1.0)
				KA.koy(pj, KA.kur(ID, "parilti", 1.3 if knee else 1.0), hp, -f)
				if knee:
					KA.koy(pj, KA.kur(ID, "halka", 1.0), hp, f))
	pj.after(1.08, func():   # iki bilekten yılanlar
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var x = tw.get_ref() if tw else null
		var fd: Vector3 = cc.face_dir()
		pj.anim(cc, "push", 1.8)
		for k in 6:
			var el: Vector3 = pj.live_hand(cc, k % 2 == 0)
			var hedef: Vector3 = (x.global_position + UP * 1.0) if x != null and pj.live(x) else el + fd * 9.0
			var yon := (hedef - el).normalized().rotated(UP, (k - 2.5) * 0.06)
			var L := clampf(el.distance_to(hedef), 2.0, 12.0)
			var sn = KA.kur(ID, "yilan", 1.0, {"boy": Vector3(1, 1, L / 9.0), "hiz": randf_range(0.95, 1.05)})
			KA.koy(pj, sn, el, yon)
		Sfx.play("whoosh", cc.global_position, 0.7)
		pj.after(0.22, func():
			var c2 = cw.get_ref()
			var x2 = tw.get_ref() if tw else null
			if c2 == null or x2 == null or not pj.live(c2) or not pj.live(x2):
				return
			Sfx.play("bite", x2.global_position, 0.8)
			var at = x2.global_position + UP * x2.height * 0.6
			pj.hit(c2, at, x2.radius + 0.6, pj.inf(c2, ID, 1.5, {"knock": 1.0, "kind": "light", "burn": 5.0, "hitstop": 0.03}))   # zehir
			KA.koy(pj, KA.kur(ID, "zehir", 1.0), x2.global_position + UP * 1.2, fd)
			x2.take_hit(pj.inf(c2, ID, 0.6, {"knock": 14.0, "launch": 2.0, "kind": "heavy", "hitstop": 0.08, "dir": fd}))))


# ================================================================ Shunraijin
static func shunraijin(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "shunraijin"
	var tt = pj.tg(c, t, 14.0)
	pj.busy(c, 0.85)
	var d = pj._face(c, tt)
	var cw = weakref(c)
	var tw = weakref(tt) if tt else null
	var a: Vector3 = c.global_position
	var b: Vector3 = (tt.global_position + d * 2.2) if tt else a + d * 9.0
	b = pj.gp(b)
	KA.koy(pj, KA.kur(ID, "kama", 1.0, {"boy": Vector3(1, 1, maxf(1.0, a.distance_to(b)))}), a, _duz(b - a))   # hız kaması
	c.global_position = b
	if c is CharacterBody3D:
		c.velocity = Vector3.ZERO
	KA.koy(pj, KA.kur(ID, "toz", 1.0), pj.gp(a), d)
	KA.koy(pj, KA.kur(ID, "toz", 0.8), pj.gp(b), d)
	Sfx.play("whoosh", b, 1.5)
	if tt and pj.live(tt):
		var hp = tt.global_position + UP * 1.1
		_isik(pj, hp, 7.0, 9.0, 0.18, Color(1, 0.97, 0.85))
		KA.koy(pj, KA.kur(ID, "x", 1.0), hp, -d)   # kırmızı X kesik izi
		tt.take_hit(pj.inf(c, ID, 0.6, {"knock": 3.0, "kind": "heavy", "hitstop": 0.05, "dir": d}))
	pj.after(0.22, func():   # arkasında döner, keser
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var x = tw.get_ref() if tw else null
		if x != null and pj.live(x):
			pj._face(cc, x)
		pj.anim(cc, "slash_b", 2.2)
		var fd: Vector3 = cc.face_dir()
		var q = cc.global_position + UP * 1.1 + fd * 1.3
		KA.koy(pj, KA.kur(ID, "kesik", 1.0), cc.global_position + UP * 1.15, fd)
		Sfx.play("slash", q, 1.1)
		var hs = pj.hit(cc, q, 2.0, pj.inf(cc, ID, 1.8, {"knock": 9.0, "kind": "heavy", "bleed": 3.0, "hitstop": 0.09, "pierce_guard": true}))
		if hs.size() > 0:
			KA.koy(pj, KA.kur(ID, "x", 0.7), hs[0].global_position + UP * 1.1, -fd))
