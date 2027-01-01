extends RefCounted
## Taijutsu grup 11. Görünen her şey Blender'dan: plan/blender/taijutsu/grup_11.py (kendi boyası shaders/taijutsu).
## Hasar, menzil, süre eski kayıttakiyle aynı (p_yojinbo, FinalFX3.uchiha_ryu_kenjutsu, TaijutsuFXB.tsukikage / konoha_otoshi /
## soshuga); yalnız görünüş yeni. Uchiha kılıcı oyuncunun gerçek silah modeli (hold_temp), efekt değil.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")
const UP := Vector3.UP


## silahlı teknik: oyunda o silahın modeli var, onu ele verir (oyuncu kendi silahını tutuyorsa o kalır)
static func _silah(c: Node3D, id: String, sn: float, side := "Right") -> void:
	if c is Player and not Gear.held_ids(Game.profile).is_empty():
		return
	if c.get("model"):
		c.model.hold_temp(id, sn, side)


static func _duz(v: Vector3) -> Vector3:
	var f := Vector3(v.x, 0.0, v.z)
	return f.normalized() if f.length() > 0.01 else Vector3.FORWARD


static func _bag(pj: Node, c: Node3D, id: String, ad: String, kemik: String, sn: float) -> Node3D:
	var ba = pj.bone_attach(c, kemik)
	if ba == null:
		return null
	var n = KA.kur(id, ad, 1.0 / maxf(1.0, VFX.yog), {"omur": sn, "sonme": 0.15})
	ba.add_child(n)
	pj.free_after(sn + 0.2, ba)
	return n


## yol boyunca uzayan parça (Blender +Y 0..1 → a'dan b'ye)
static func _hat(pj: Node, id: String, ad: String, a: Vector3, b: Vector3) -> void:
	var L = a.distance_to(b)
	if L < 0.3:
		return
	var n = KA.kur(id, ad, 1.0, {"boy": Vector3(1, 1, L)})
	KatonLib.put(pj, n, a)
	var d = (b - a) / L
	n.look_at(b, UP if absf(d.y) < 0.98 else Vector3.RIGHT)


# ================================================================ Yōjinbō
static func yojinbo(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "yojinbo"
	var tt = pj.tg(c, t, 7.0)
	var d = pj._face(c, tt)
	pj.busy(c, 1.1)
	_silah(c, "wakizashi", 1.1)
	for k in 5:
		pj.after(0.1 + k * 0.17, func():
			if not pj.live(c):
				return
			var wob = d.rotated(UP, randf_range(-1.0, 1.0))
			if c is CharacterBody3D:
				c.velocity = wob * 6.0 + UP * (3.0 if k == 2 else 0.0)
			pj.anim(c, ["slash_a", "slash_c", "slash_b", "slash_a", "slash_c"][k], 2.0)
			var at = c.global_position + UP * randf_range(0.6, 1.6) + wob
			var n = KA.koy(pj, KA.kur(ID, "kesik", 1.0), at, _duz(wob))
			n.rotate_object_local(Vector3(0, 0, 1), deg_to_rad(randf_range(-60.0, 60.0)))   # sıra dışı açılar
			n.rotate_object_local(Vector3.UP, deg_to_rad(randf_range(-40.0, 40.0)))
			pj.mhit(c, at + wob * 0.5, 1.8, pj.inf(c, ID, 0.45, {"knock": 4.0, "kind": "heavy", "bleed": 2.0})))
	Sfx.play("clink", c.global_position, 1.0)


# ================================================================ Uchiha Ryū Kenjutsu
static func uchiha_ryu_kenjutsu(pj: PathJutsu, c: Node3D, t: Node3D, with_eyes := true) -> void:
	const ID := "uchiha_ryu_kenjutsu"
	if with_eyes:
		_bag(pj, c, ID, "goz", "Head", 1.5)
	var tt = pj.tg(c, t, 14.0)
	pj.busy(c, 1.0)
	if c.get("model"):
		c.model.hold_temp("katana", 1.1, "Right")   # oyundaki katana modeli
		c.model.play("crouch", 0.05, 1.0)
	_bag(pj, c, ID, "akim", "RightHand", 0.6)   # iai duruşu: kılıç boyunca mavi şimşek
	Sfx.play("chidori", c.global_position, 1.6, 0.4)
	pj.after(0.35, func():
		if not is_instance_valid(c):
			return
		var from = c.global_position
		var dist = (from.distance_to(tt.global_position) + 3.0) if pj.live(tt) else 9.0
		var dur = clampf(dist / 70.0, 0.08, 0.26)
		pj.anim(c, "slash_c", 3.0)
		if c is Player:
			c.combat.invuln = maxf(c.combat.invuln, dur + 0.1)
		var hits = []
		Sfx.play("throw_kunai", from, 1.4)
		var dd = pj._aim_tt(c, t, tt, from + UP)
		dd.y = 0.0
		dd = dd.normalized()
		if "facing" in c:
			c.facing = atan2(-dd.x, -dd.z)
		var dest = pj.gp(from + dd * dist)
		KA.koy(pj, KA.kur(ID, "toz", 1.0), pj.gp(from), dd)
		var tw = c.create_tween()
		var c_k := [c]   # kutu: kişi ölüp silinirse motor her karede hata basmasın
		tw.tween_method(func(x: float):
			var c_g: Node3D = VFX.canli(c_k)
			if not is_instance_valid(c_g):
				return
			var p = from.lerp(dest, x)
			p.y = maxf(p.y, Game.jutsu_floor_at(p).y)
			c_g.global_position = p
			if "velocity" in c_g:
				c_g.velocity = Vector3.ZERO
			var hp = p + UP * 1.0
			for e in pj.hit(c_g, hp, 1.8, pj.inf(c_g, ID, 1.4, {"knock": 4.0, "kind": "heavy", "element": "raiton", "stun": 0.7, "hitstop": 0.1}), hits):
				hits.append(e), 0.0, 1.0, dur)
		tw.tween_callback(func():
			if not is_instance_valid(c):
				return
			var to = c.global_position
			_hat(pj, ID, "iz", from + UP * 1.1, to + UP * 1.1)   # geçilen yol boyunca ince ak-mavi kesik izi
			pj.after(0.22, func():   # gecikmeli kesik: hedefin üzerinde açılır
				for e in hits:
					if pj.live(e):
						KA.koy(pj, KA.kur(ID, "kesik", 1.0), e.global_position + UP * 1.1, _duz(to - from))
				if not hits.is_empty():
					pj.shake(0.4)
					Sfx.play("thunder", to, 1.6, 0.4))))


# ================================================================ Tsukikage
static func tsukikage(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "tsukikage"
	var tt = pj.tg(c, t, 14.0)
	_silah(c, "katana", 1.0)   # elde silah yoksa oyundaki katana modeli
	pj.busy(c, 0.6)
	var d = pj.fwd(c, t)
	var start = c.global_position
	var end = pj.gp((tt.global_position + d * 1.6) if tt else start + d * 9.0)
	pj.anim(c, "slash_c", 1.7)
	Sfx.play("whoosh", start, 1.5)
	_hat(pj, ID, "iz", start, end)
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var tt_kutu := [tt]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(0.18, 1.0 / 60.0, func(_i, k):
		var c_can: Node3D = VFX.canli(c_kutu)
		if pj.live(c_can):
			c_can.global_position = pj.gp(start.lerp(end, k)), func():
		var c_can: Node3D = VFX.canli(c_kutu)
		var tt_can = VFX.canli(tt_kutu)
		if not pj.live(c_can):
			return
		var at = (tt_can.global_position if tt_can and pj.live(tt_can) else end) + UP * 1.1
		var sd = d.cross(UP).normalized() * -1.0
		KA.koy(pj, KA.kur(ID, "hilal", 1.0), at, _duz(d))
		var hs = pj.hit(c_can, at + sd * 1.9 * 0.6, 1.9 * 0.9, pj.inf(c_can, ID, 1.4, {"knock": 7.0, "kind": "heavy", "bleed": 3.0}))
		if not hs.is_empty():
			KA.koy(pj, KA.kur(ID, "vurus", 1.0), hs[0].global_position + UP, -_duz(d))
		Sfx.play("clink", at, 0.9))


# ================================================================ Konoha Otoshi
static func konoha_otoshi(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "konoha_otoshi"
	var tt = pj.tg(c, t, 7.0)
	var d = pj._face(c, tt)
	pj.busy(c, 0.8)
	if c is CharacterBody3D:
		c.velocity = d * 4.0 + UP * 9.0
	pj._kick_pose(c, 0.7)
	KA.koy(pj, KA.kur(ID, "kalkis", 1.0), pj.gp(c.global_position), _duz(d))
	pj.after(0.45, func():
		if not pj.live(c):
			return
		if c is CharacterBody3D:
			c.velocity = d * 3.0 + Vector3.DOWN * 22.0
		KA.koy(pj, KA.kur(ID, "inis", 1.0), c.global_position + UP * 1.3 + d * 0.3, _duz(d))
		pj.after(0.15, func():
			if not is_instance_valid(c):
				return
			var at = pj.gp(c.global_position + d * 0.8)
			KA.koy(pj, KA.kur(ID, "carpma", 1.0), at, _duz(d))
			KA.koy(pj, KA.kur(ID, "yaprak", 1.0), at, _duz(d))
			KA.iz(pj, ID, at, Vector2(3.6, 3.6), 3.0, _duz(d), 0.0, "iz")
			pj.shake(0.6)
			for e in pj.hit(c, at + UP, 2.4, pj.inf(c, ID, 1.5, {"knock": 4.0, "kind": "heavy"})):
				pj.st(e, "stun", 1.0)
			Sfx.play("hit_heavy", at, 0.9)))


# ================================================================ Sōshūga
static func soshuga(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "soshuga"
	var tt = pj.tg(c, t, 9.0)
	pj.busy(c, 0.9)
	_silah(c, "nunchaku", 0.9, "Right")   # oyundaki nunçaku modeli, iki elde
	_silah(c, "nunchaku", 0.9, "Left")
	var d = pj._jump_at(c, tt, 0.0, 18.0 if tt else 6.0)
	var h = KA.kur(ID, "hiz", 1.0)
	c.add_child(h)
	h.position = UP
	h.look_at(c.global_position + UP + _duz(d), UP)
	for k in 2:
		pj.after(0.15 + k * 0.15, func():
			if not pj.live(c):
				return
			pj.anim(c, "slash_a" if k == 0 else "slash_b", 2.0)
			var f = KA.koy(pj, KA.kur(ID, "firil", 1.0), c.global_position + UP * 1.1 + d, _duz(d))
			f.rotate_object_local(Vector3(0, 0, 1), deg_to_rad(k * 20.0))
			var hs = pj.hit(c, c.global_position + UP + d * 1.3, 1.8, pj.inf(c, ID, 0.8, {"knock": 6.0, "kind": "heavy", "bleed": 2.0}))
			if not hs.is_empty():
				KA.koy(pj, KA.kur(ID, "tak", 1.0), hs[0].global_position + UP * 1.1, -_duz(d)))
	pj.after(0.55, func():
		if pj.live(c):
			pj._kick_pose(c, 0.25)
			KA.koy(pj, KA.kur(ID, "tekme", 1.0), c.global_position + UP * 1.2, _duz(d))
			var hs = pj.hit(c, c.global_position + UP * 1.2 + d * 1.2, 1.8, pj.inf(c, ID, 0.9, {"knock": 16.0, "launch": 4.0, "kind": "heavy"}))
			if not hs.is_empty():
				KA.koy(pj, KA.kur(ID, "son", 1.0), hs[0].global_position + UP, _duz(d))
				pj.shake(0.3))
	Sfx.play("clink", c.global_position, 1.2)
