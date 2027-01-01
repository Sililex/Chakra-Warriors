extends RefCounted
## Fūton grup 9 — Kazahana (oyunun tarzı, anime karesine bakılarak: refs/futon/<id>). Görünen her şey Blender'dan: plan/blender/futon/grup_i.py.
## Kamaitachi Rendan Temari yelpazesini, Fūjin-ya yayı (oyundaki modeller) tutar. Mekanik eski kayıttakiyle aynı.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")


static func _yatay(d: Vector3) -> Vector3:
	var y := Vector3(d.x, 0.0, d.z)
	return y.normalized() if y.length() > 0.05 else Vector3.FORWARD


static func _tut(c: Node3D, id: String, sn: float, el := "Right") -> Node3D:
	var m = c.get("model")
	return m.hold_temp(id, sn, el) if m != null and m.has_method("hold_temp") else null


static func _mermi(id: String, ad: String, dir: Vector3, roll := 0.0) -> Node3D:
	var n := Node3D.new()
	var d = KA.kur(id, ad)
	n.add_child(d)
	d.basis = Basis.looking_at(dir, Vector3.UP if absf(dir.normalized().y) < 0.98 else Vector3.RIGHT) * Basis(Vector3.BACK, roll)
	return n


# ================================================================ Kazekiri Mai — dönerek dans, her dönüşte sekiz yöne rüzgâr bıçağı
static func kazahana_kazekiri_mai(pj: PathJutsu, c: Node3D, _t: Node3D) -> void:
	const ID := "kazahana_kazekiri_mai"
	pj.busy(c, 1.0)
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(1.0, 0.25, func(i, _k):
		var c_can: Node3D = VFX.canli(c_kutu)
		if not pj.live(c_can):
			return
		if c_can.get("model"):
			c_can.model.rotation.y += PI * 0.5
		KA.koy(pj, KA.kur(ID, "etek"), c_can.global_position + Vector3.UP * 1.0, Vector3.FORWARD.rotated(Vector3.UP, i * 0.4))
		for k in 8:
			var d = Vector3(cos(k * TAU / 8.0 + i * 0.4), 0, sin(k * TAU / 8.0 + i * 0.4))
			var pr = pj.shot(c_can, c_can.global_position + Vector3.UP * 1.1 + d * 0.8, d, 24.0, _mermi(ID, "bicak", d), pj.inf(c_can, ID, 0.1, {"knock": 4.0, "kind": "light", "element": "fuuton"}), null, true, 0.5)
			pr.spin = Vector3(0, 22, 0)
		Sfx.play("wind", c_can.global_position, 1.6, 0.6), Callable())


# ================================================================ Sabaku Arashi — kişiyi saran kum fırtınası: görüş kaybı, yavaşlatma, hız
static func kazahana_sabaku_arashi(pj: PathJutsu, c: Node3D, _t: Node3D) -> void:
	const ID := "kazahana_sabaku_arashi"
	var center = c.global_position
	KA.koy(pj, KA.kur(ID, "perde", 1.0, {"omur": 8.0, "sonme": 1.0, "dogus": 0.8}), pj.gp(center), Vector3.FORWARD)
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(8.0, 0.4, func(_i, _k):
		var c_can: Node3D = VFX.canli(c_kutu)
		if pj.live(c_can):
			var a = randf() * TAU
			KA.koy(pj, KA.kur(ID, "ufur"), c_can.global_position + Vector3(cos(a) * 5.0, 1.0, sin(a) * 5.0), Vector3(-sin(a), 0.1, cos(a))), Callable())
	if c is Player:
		Buffs.add("sabaku_arashi", 8.0, {"speed": 1.3})
	elif c.has_method("add_buff"):
		c.add_buff("sabaku_arashi", 8.0, {"speed": 1.3})
	pj.every(8.0, 0.5, func(i, _k):
		for e in pj.enemies_near(c, center, 14.0):
			if not pj.live(e):
				continue
			pj.st(e, "slow", 0.6)
			if i % 2 == 0 and e.has_method("lose_target"):
				e.lose_target(0.8)
			if i % 4 == 0:
				pj.hit(c, e.global_position + Vector3.UP, 0.8, pj.inf(c, ID, 0.1, {"knock": 0.0, "element": "fuuton"})))
	Sfx.play("wind", center, 0.4)
	pj.shake(0.4)


# ================================================================ Kamaitachi Rendan — yelpazeyle art arda beş orak rüzgâr
static func kazahana_kamaitachi_rendan(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "kazahana_kamaitachi_rendan"
	pj.busy(c, 0.9)
	_tut(c, "temari_ogi_3", 1.0)
	var tt = pj.tg(c, t, 26.0)
	for k in 5:
		pj.after(0.15 + k * 0.1, func():
			if not pj.live(c):
				return
			pj.anim(c, ["slash_a", "slash_b"][k % 2], 2.0)
			var from = pj.hand_pos(c, k % 2 == 0)
			var dir: Vector3 = pj.aim_at(c, tt, from)
			pj.shot(c, from, dir, 34.0, _mermi(ID, "orak", dir, 1.0 if k % 2 == 0 else -1.0), pj.inf(c, ID, 0.35, {"knock": 3.0, "kind": "light", "bleed": 1.5, "element": "fuuton"}), tt, false, 1.0, func(p, _h):
				KA.koy(pj, KA.kur(ID, "kesik"), p, dir)))
	Sfx.play("wind", c.global_position, 1.5)


# ================================================================ Kaze no Yaiba — elden uzanan rüzgâr kılıcı, 200 derecelik savuruş
static func kazahana_kaze_no_yaiba(pj: PathJutsu, c: Node3D, _t: Node3D) -> void:
	const ID := "kazahana_kaze_no_yaiba"
	pj.busy(c, 0.8)
	var ba = pj.bone_attach(c, "RightHand")
	if ba:
		var k = KA.kur(ID, "el", 1.0, {"omur": 0.8, "sonme": 0.1, "dogus": 0.1})
		k.rotation_degrees = Vector3(90, 0, 0)
		ba.add_child(k)
		pj.free_after(0.8, ba)
	pj.after(0.3, func():
		if not pj.live(c):
			return
		var d = c.face_dir()
		pj.anim(c, "slash_b", 1.6)
		KA.koy(pj, KA.kur(ID, "yay"), c.global_position + Vector3.UP * 1.1, _yatay(d))
		KA.koy(pj, KA.kur(ID, "kum"), pj.gp(c.global_position), _yatay(d))
		Combat.hit_zone(c, c.global_position, d, 7.0, 100.0, 2.5, pj.inf(c, ID, 1.6, {"knock": 14.0, "kind": "heavy", "bleed": 2.0, "element": "fuuton"})))
	Sfx.play("wind", c.global_position, 1.0)


# ================================================================ Tatsumaki Kabe — çevrede dönen hortum sütunları: mermiyi savurur, yaklaşanı keser
static func kazahana_tatsumaki_kabe(pj: PathJutsu, c: Node3D, _t: Node3D) -> void:
	const ID := "kazahana_tatsumaki_kabe"
	pj.busy(c, 0.6)
	c.add_child(KA.kur(ID, "duvar", 1.0, {"omur": 6.0, "sonme": 0.5, "dogus": 0.4}))
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(6.0, 0.1, func(i, _k):
		var c_can: Node3D = VFX.canli(c_kutu)
		if not pj.live(c_can):
			return
		for p in pj.get_tree().get_nodes_in_group("projectiles"):
			if p.get("shooter") != c_can and p.global_position.distance_to(c_can.global_position + Vector3.UP) < 4.5:
				KA.koy(pj, KA.kur(ID, "sav"), p.global_position, (p.global_position - c_can.global_position).normalized())
				p.queue_free()
		if i % 4 == 0:
			for e in pj.enemies_near(c_can, c_can.global_position, 4.5):
				if pj.live(e):
					e.take_hit(pj.inf(c_can, ID, 0.2, {"knock": 8.0, "kind": "light", "element": "fuuton", "bleed": 1.0})), Callable())
	if c is Player:
		Buffs.add("tatsumaki_kabe", 6.0, {"armor": 0.5, "_name": "Hortum Duvarı", "_desc": "mermiler savrulur"})
	elif c.has_method("add_buff"):
		c.add_buff("tatsumaki_kabe", 6.0, {"armor": 0.5})
	Sfx.play("wind", c.global_position, 0.8)


# ================================================================ Fūjin-ya — yaydan üç rüzgâr oku
static func kazahana_fujin_ya(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "kazahana_fujin_ya"
	pj.busy(c, 0.6)
	_tut(c, "yumi", 0.8, "Left")
	pj.every(0.6, 0.2, func(_i, _k):
		var d = Jutsu._aim(c, t)
		var from = Jutsu._hand(c)
		Dangle.gust(from + d * 13.0, d * 28.0, 15.6, 0.7)
		pj.shot(c, from, d, 60.0, _mermi(ID, "ok", d), pj.inf(c, ID, 0.45, {"knock": 7.0, "kind": "heavy", "element": "fuuton"}), null, true, 1.0)
		KA.koy(pj, KA.kur(ID, "birak"), from, d)
		Sfx.play("wind", c.global_position, 2.0, 0.6), Callable())
