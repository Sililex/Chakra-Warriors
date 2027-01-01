extends RefCounted
## Fūton grup 3 (Storm tarzı). Görünen her şey Blender'dan: plan/blender/futon/grup_c.py.
## Hasar, savurma, kaldırma, zemin etkileri (GroundFX) eski kayıttaki (FutonFXA) değerlerle; yalnız görünüş yeni.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")


static func _yatay(d: Vector3) -> Vector3:
	var y := Vector3(d.x, 0.0, d.z)
	return y.normalized() if y.length() > 0.05 else Vector3.FORWARD


# ================================================================ Fūton: Uzukaze — yükselen burgu, tepede durur, tersine dönüp çakılır
static func futon_uzu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "futon_uzu"
	pj.busy(c, 0.5)
	var tt = pj.tg(c, t, 22.0)
	var at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 8.0)
	KA.koy(pj, KA.kur(ID, "burgu"), at, _yatay(pj.fwd(c, t)))
	pj.after(0.2, func():
		for e in pj.enemies_near(c, at, 2.4):
			if not pj.live(e):
				continue
			pj._wind_lift(c, e, 3.0, 0.8)
			pj.hit(c, e.global_position + Vector3.UP, e.radius + 0.4, pj.inf(c, ID, 0.9, {"knock": 2.0, "launch": 4.0, "kind": "heavy", "element": "fuuton"})))
	pj.after(1.0, func():
		KA.koy(pj, KA.kur(ID, "dagil"), at, Vector3.FORWARD)
		GroundFX.wind(at + Vector3.UP * 0.3, 2.5))   # rüzgâr yanan zemini büyütür
	Sfx.play("wind", at, 1.2)


# ================================================================ Kazanami — üst üste binen kısa sırtlardan üç halka
static func kazanami(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "kazanami"
	pj.busy(c, 0.7)
	KA.koy(pj, KA.kur(ID, "topla"), pj.hand_pos(c, true) - Vector3.UP * 0.3, c.face_dir())
	pj.after(0.25, func():
		if not pj.live(c):
			return
		var at = pj.gp(c.global_position) + Vector3.UP * 0.4
		for k in 3:
			pj.after(k * 0.16, func():
				var R = 5.0 + k * 3.0
				KA.koy(pj, KA.kur(ID, "halka%d" % k), at - Vector3.UP * 0.4, Vector3.FORWARD.rotated(Vector3.UP, randf() * TAU))
				GroundFX.wind(at, R)   # rüzgâr yanan zemini büyütür
				for e in pj.enemies_near(c, at, R):
					if pj.live(e):
						var v = e.global_position - at
						v.y = 0
						pj.hit(c, e.global_position + Vector3.UP, e.radius + 0.3, pj.inf(c, ID, 0.35, {"knock": 9.0, "launch": 1.0, "kind": "heavy", "element": "fuuton", "dir": v.normalized()})))
		pj.shake(0.4)
		Sfx.play("wind", at, 0.9))


# ================================================================ Fūjinheki — hasır gibi örülü dönen şerit duvar; mermileri saptırır
static func fujinheki(pj: PathJutsu, c: Node3D, _t: Node3D) -> void:
	const ID := "fujinheki"
	pj.busy(c, 0.5)
	var root = KA.kur(ID, "orgu", 1.0, {"omur": 4.2, "sonme": 0.2, "dogus": 0.2})
	c.add_child(root)
	KA.koy(pj, KA.kur(ID, "cikis"), pj.gp(c.global_position), Vector3.FORWARD)
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(4.0, 0.1, func(_i, _k):
		var c_can: Node3D = VFX.canli(c_kutu)
		if not pj.live(c_can):
			return
		for p in pj.get_tree().get_nodes_in_group("projectiles"):
			if p.get("shooter") != c_can and p.global_position.distance_to(c_can.global_position) < 3.0:
				KA.koy(pj, KA.kur(ID, "sapma"), p.global_position, (p.global_position - c_can.global_position).normalized())
				p.queue_free()
		for e in pj.enemies_near(c_can, c_can.global_position, 2.8):
			if e.get("velocity") != null:
				e.velocity += (e.global_position - c_can.global_position).normalized() * 6.0, Callable())
	if c is Player:
		Buffs.add("fujinheki", 4.0, {"armor": 0.6, "_name": "Rüzgâr Duvarı"})
	Sfx.play("wind", c.global_position, 0.9)


# ================================================================ Kamaitachi — tessen savuruşu, 24 m koridor boyunca kapanan makas ağızları
static func kamaitachi_no_jutsu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "kamaitachi_no_jutsu"
	pj.busy(c, 0.9)
	pj.anim(c, "slash_c", 1.2)
	var d = pj.fwd(c, t)
	var yd := _yatay(d)
	if not ["temari_ogi", "yelpaze", "bashosen", "gunbai"].has(pj._held_or(c, "")) and c.get("model") != null:   # elde yelpaze yoksa oyundaki Temari yelpazesi (üç ay açık)
		c.model.hold_temp("temari_ogi_3", 1.1, "Right")
	pj.after(0.12, func():
		var g := pj.gp(c.global_position)
		KA.koy(pj, KA.kur(ID, "savur"), g, yd)
		KA.koy(pj, KA.kur(ID, "koridor"), g, yd)
		KA.iz(pj, ID, pj.gp(c.global_position + yd * 13.0), Vector2(24.0, 24.0) * VFX.yog, 10.0, yd)
		for k in 9:
			pj.after(0.1 + k * 0.11, func():
				if not is_instance_valid(c):
					return
				if k % 2 == 0:
					GroundFX.add(pj.gp(c.global_position + d * (3.0 + k * 2.2)), "cracked", 0.9, 5.0))   # yarık zemin üstünden geçeni yavaşlatır
		Combat.hit_zone(c, c.global_position, d, 24.0, 30.0, 4.0, pj.inf(c, ID, 1.3, {"knock": 18.0, "launch": 4.0, "kind": "heavy", "element": "fuuton", "bleed": 4.0, "dir": d}))
		pj.shake(0.6))
	Sfx.play("wind", c.global_position, 0.5)


# ================================================================ Jūha Shō — belde kurulan yay, üç ters yönlü boşalma
static func juha_sho(pj: PathJutsu, c: Node3D, t: Node3D) -> void:   # ref: avuç itişiyle ileri koşan mavi canavar dalgası, yolu deler
	const ID := "juha_sho"
	pj.busy(c, 0.7)
	var tt = pj.tg(c, t, 26.0)
	var from: Vector3 = pj.hand_pos(c, true)
	var d: Vector3 = pj.aim_at(c, tt, from)
	d.y = clampf(d.y, -0.25, 0.25)
	d = d.normalized()
	KA.koy(pj, KA.kur(ID, "acil", 1.0), from, d)
	KA.koy(pj, KA.kur(ID, "toz"), pj.gp(c.global_position), d)
	var cv = KA.kur(ID, "canavar", 1.7, {"omur": 0.95, "sonme": 0.12, "dogus": 0.08})   # 22 m koşan canavar: yolundaki herkes bir kez yer
	KA.koy(pj, cv, from, d)
	var done := []
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var cv_kutu := [cv]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(0.8, 0.04, func(_i, u):
		var cv_can = VFX.canli(cv_kutu)
		var c_can: Node3D = VFX.canli(c_kutu)
		if not is_instance_valid(cv_can):
			return
		cv_can.global_position = from + d * 22.0 * u
		if pj.live(c_can):
			done.append_array(pj.hit(c_can, cv_can.global_position, 3.0, pj.inf(c_can, ID, 1.0, {"knock": 9.0, "launch": 4.0, "kind": "heavy", "element": "fuuton"}), done)), Callable())
	var at := pj.gp(c.global_position + d * 2.0)
	pj.after(0.25, func():   # pençe tırmığı yerde kalır (yol boyunca)
		KA.koy(pj, KA.kur(ID, "yarik", 1.0, {"omur": 4.0, "sonme": 1.0}), at, Vector3(d.x, 0, d.z)))
	Sfx.play("wind", from, 0.9)