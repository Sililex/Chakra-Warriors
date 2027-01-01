extends RefCounted
## Fūton grup 7 (oyunun tarzı, anime karesine bakılarak: refs/futon/<id>). Görünen her şey Blender'dan: plan/blender/futon/grup_g.py.
## Kaze Gaeshi Temari'nin yelpaze modelini, Uchiha Gaeshi oyundaki Uchiha gunbai modelini tutar. Mekanik eski kayıttakiyle aynı.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")


static func _yatay(d: Vector3) -> Vector3:
	var y := Vector3(d.x, 0.0, d.z)
	return y.normalized() if y.length() > 0.05 else Vector3.FORWARD


static func _tut(c: Node3D, id: String, sn: float, scl := 1.0) -> Node3D:
	var m = c.get("model")
	return m.hold_temp(id, sn, "Right", scl) if m != null and m.has_method("hold_temp") else null


# ================================================================ Fuhakujun — önde dönen mor rüzgâr perdesi: mermileri savurur, zırh
static func futon_fuhakujun(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "futon_fuhakujun"
	pj.busy(c, 0.5)
	var p = KA.kur(ID, "perde", 1.0, {"omur": 4.3, "sonme": 0.3, "dogus": 0.15})
	c.add_child(p)
	p.position = Vector3(0, 1.1, -1.4)   # karakterin önü -Z; parça +Y zaten -Z'ye düşer
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(4.0, 0.1, func(_i, _k):
		var c_can: Node3D = VFX.canli(c_kutu)
		if not pj.live(c_can):
			return
		var on = c_can.global_position + c_can.face_dir() * 1.4 + Vector3.UP
		for pr in pj.get_tree().get_nodes_in_group("projectiles"):
			if pr.get("shooter") != c_can and pr.global_position.distance_to(on) < 2.6:
				KA.koy(pj, KA.kur(ID, "sav"), pr.global_position, c_can.face_dir())
				pr.queue_free(), Callable())
	if c is Player:
		Buffs.add("fuhakujun", 4.0, {"armor": 0.5, "_name": "Rüzgâr Kalkanı"})
	elif c.has_method("add_buff"):
		c.add_buff("fuhakujun", 4.0, {"armor": 0.5})
	Sfx.play("wind", c.global_position, 1.0)


# ================================================================ Gofū Bōheki — önde yükselen toz-rüzgâr duvarı: mermiyi yutar, yaklaşanı iter
static func futon_gofu_boheki(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "futon_gofu_boheki"
	pj.busy(c, 0.7)
	var d = _yatay(pj.fwd(c, t))
	var at = pj.gp(c.global_position + d * 4.0)
	var side = d.cross(Vector3.UP)
	KA.koy(pj, KA.kur(ID, "duvar", 1.0, {"omur": 5.0, "sonme": 0.6, "dogus": 0.4}), at, d)
	pj.every(5.0, 0.2, func(_i, _k):
		for pr in pj.get_tree().get_nodes_in_group("projectiles"):
			if pr.get("shooter") != c and absf((pr.global_position - at).dot(d)) < 2.0 and absf((pr.global_position - at).dot(side)) < 7.5:
				KA.koy(pj, KA.kur(ID, "yut"), pr.global_position, d)
				pr.queue_free()
		for e in pj.enemies_near(c, at, 6.0):
			if e.get("velocity") != null:
				e.velocity += d * 5.0, Callable())
	Sfx.play("wind", at, 0.6)


# ================================================================ Hanachiri Mai — yapraklı rüzgâr hortumu, yol boyunca kesikler
static func futon_hanachiri_mai(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "futon_hanachiri_mai"
	pj.busy(c, 1.0)
	var d = pj.fwd(c, t)
	var o = c.global_position + Vector3.UP * 1.2
	Dangle.gust(o + d * 7.0, d * 28.0, 8.4, 0.7)
	KA.koy(pj, KA.kur(ID, "tup"), o, d)
	for k in 8:
		pj.after(k * 0.07, func():
			var q = c.global_position + Vector3.UP * 1.2 + d * (2.0 + k * 1.6)
			pj.hit(c, q, 2.0 + k * 0.2, pj.inf(c, ID, 0.18, {"knock": 3.0, "kind": "light", "element": "fuuton", "bleed": 1.0})))
	pj.after(0.9, func():
		KA.koy(pj, KA.kur(ID, "kalan"), pj.gp(o + d * 9.0), _yatay(d)))
	Sfx.play("wind", c.global_position, 1.1)


# ================================================================ Kaze Gaeshi — Temari yelpazesi: gelen Fūton'u yutar, gücünü katıp geri savurur
static func kaze_gaeshi(pj, c: Node3D, t: Node3D) -> void:
	const ID := "kaze_gaeshi"
	var W = 0.9
	var d: Vector3 = pj._face(c, pj.tg(c, t, 16.0))
	pj.busy(c, W + 0.3)
	pj.anim(c, "cast", 1.0)
	_tut(c, "temari_ogi_3", W + 0.6)
	var s = {"n": 0, "done": false}
	var cw = weakref(c)
	var release = func() -> void:
		var cc = cw.get_ref()
		if bool(s["done"]) or cc == null or not pj.live(cc):
			return
		s["done"] = true
		var o: Vector3 = pj.gp(cc.global_position)
		pj.anim(cc, "slash_b", 1.4)
		var nn = mini(int(s["n"]), 3)
		KA.koy(pj, KA.kur(ID, "supur", 0.7 + 0.15 * nn), o, _yatay(d))
		Sfx.play("wind", o, 0.8, 0.9)
		pj.shake(0.2 + 0.12 * nn)
		var mul = 0.45 + 0.55 * nn
		var done = []
		for k in 5:
			done.append_array(pj.hit(cc, o + Vector3.UP * 1.2 + d * (1.8 + k * 2.9), 2.5, pj.inf(cc, ID, mul, {"knock": 9.0, "launch": 3.0, "kind": "heavy", "element": "fuuton", "hitstop": 0.05}), done))
	pj.every(W, 1.0 / 30.0, func(_i, _k):
		var cc = cw.get_ref()
		if bool(s["done"]) or cc == null or not pj.live(cc):
			return
		for n in cc.get_tree().current_scene.get_children():
			if not (n is Projectile) or n.dead or n.shooter == cc or not is_instance_valid(n.shooter) or not Combat.hostile(cc, n.shooter):
				continue
			if str((n.info as Dictionary).get("element", "")) != "fuuton" or n.global_position.distance_to(cc.global_position) > 6.0:
				continue
			n.queue_free()   # kanon: gelen rüzgâr boşa çıkar, gücü kasırgaya katılır
			s["n"] += 1
		if int(s["n"]) > 0:
			release.call(), release)


# ================================================================ Uchiha Gaeshi — gunbai ile mermiyi geri yansıtır, sonunda büyük savuruş
static func uchihagaeshi(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "uchihagaeshi"
	var d = pj.fwd(c, t)
	var dur = 2.4
	pj.busy(c, dur + 0.3)
	_tut(c, "uchiha_gunbai", dur + 0.5)
	if c.get("model"):
		c.model.play("block", 0.08, 1.0)
	if c is Player:
		c.facing = atan2(-d.x, -d.z)
	var fdir = func() -> Vector3: return c.face_dir() if c.has_method("face_dir") else d
	var center = func(): return c.global_position + Vector3.UP * 1.6 + fdir.call() * 0.9
	var gd = KA.kur(ID, "girdap", 1.0, {"omur": dur, "sonme": 0.2, "dogus": 0.2})
	c.add_child(gd)
	gd.position = Vector3(0, 1.6, -1.2)
	Sfx.play("wind", c.global_position, 0.7)
	var reflected = [0]
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(dur, 1.0 / 30.0, func(_i, _k):
		var c_can: Node3D = VFX.canli(c_kutu)
		if not is_instance_valid(c_can):
			return
		var cp: Vector3 = center.call()
		for n in pj.get_tree().current_scene.get_children():
			if n is Projectile and not n.dead and n.shooter != c_can and Combat.hostile(c_can, n.shooter) and n.global_position.distance_to(cp) < 3.2:
				var back = n.shooter
				n.shooter = c_can
				n.hit_list.clear()
				n.vel = -n.vel * 1.3
				if is_instance_valid(back):
					n.homing = back
					n.homing_turn = 4.0
				reflected[0] += 1
				var rd: Vector3 = n.vel.normalized()
				KA.koy(pj, KA.kur(ID, "yakala"), n.global_position, rd)
				Dangle.gust(cp + rd * 3.0, rd * 28.0, 3.6, 0.7)
				pj.shake(0.15)
				Sfx.play("guard", cp, 0.8)
		for e in pj.enemies_near(c_can, cp, 2.2):
			pj.hit(c_can, e.global_position + Vector3.UP, 0.8, pj.inf(c_can, ID, 0.3, {"knock": 14.0, "launch": 3.0, "kind": "heavy"}))
	, func():
		if not is_instance_valid(c):
			return
		pj.anim(c, "slash_b", 1.6)
		var fd: Vector3 = fdir.call()
		var pw = 1.0 + 0.35 * reflected[0]
		var sc = minf(pw, 2.0)
		var o = pj.gp(c.global_position)
		KA.koy(pj, KA.kur(ID, "savur", sc), o, _yatay(fd))
		KA.koy(pj, KA.kur(ID, "kaya", sc), o, _yatay(fd))
		Dangle.gust(o + fd * 6.0 * sc, fd * 28.0, maxf(7.2 * sc, 6.0 * sc), 0.7)
		for e in pj.enemies_near(c, c.global_position + fd * 5.0, 6.5 * minf(pw, 1.6)):
			var v = (e.global_position - c.global_position).normalized()
			if v.dot(fd) > 0.2:
				pj.hit(c, e.global_position + Vector3.UP, 1.0, pj.inf(c, ID, 0.9 + 0.25 * reflected[0], {"knock": 26.0, "launch": 6.0, "kind": "heavy", "dir": fd}))
		pj.shake(0.45)
		Sfx.play("wind", o, 0.5))
