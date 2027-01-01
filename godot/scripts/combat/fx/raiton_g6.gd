extends RefCounted
## Raiton grup 6. Görünen her şey Blender'dan: plan/blender/raiton/grup_g.py (2. tur canlı şimşek dili).
## Hasar, menzil, süre, sersemletme eski kayıttaki (RaitonFXD, path_jutsu p_raiton_armor) değerlerle; yalnız görünüş ve ses yeni.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")
const G1 = preload("res://scripts/combat/fx/raiton_g1.gd")
const MAVI := Color(0.45, 0.75, 1.0)


static func _tut(c: Node3D, id: String, sn: float, el := "Right") -> Node3D:   # oyundaki silah modeli ele (Blender silahı varsa o)
	var m = c.get("model")
	return m.hold_temp(id, sn, el) if m != null and m.has_method("hold_temp") else null


static func _boy(c: Node3D) -> float:
	var h = c.get("height")
	return (float(h) / 1.75 if h != null else 1.0) / maxf(1.0, VFX.yog)


## Raiton zırhı: bedenden yukarı tırmanan akım (Raiton no Yoroi ve Raiton modundaki teknikler). Bedene bağlı, sn sonra söner
static func zirh(c: Node3D, sn: float, ates := false) -> void:
	if not is_instance_valid(c):
		return
	c.add_child(KA.kur("raiton_armor", "yoroi", _boy(c), {"omur": sn, "sonme": 0.25, "dogus": 0.08}))
	if ates and c.is_inside_tree():
		var g := KatonLib.floor_at(c.global_position)
		KA.koy(c.get_parent(), KA.kur("raiton_armor", "ates"), g, Vector3.FORWARD)
		KA.iz(c.get_parent(), "raiton_armor", g, Vector2(4.4, 4.4) * VFX.yog, 6.0)


# ================================================================ Erubō
static func erubo(pj, c: Node3D, t: Node3D) -> void:
	const ID := "erubo"
	zirh(c, 0.9)
	var c_k := [c]   # kutu: kişi ölüp silinirse motor her karede hata basmasın
	var on_tick = func(_pt):
		var c_g: Node3D = VFX.canli(c_k)
		if is_instance_valid(c_g) and c_g.get("model"):
			c_g.model.play("run", 0.06, 2.0)
	var on_end = func():
		var p: Vector3 = c.global_position + Vector3.UP * 1.2 + c.face_dir() * 1.0
		pj.anim(c, "hook", 2.0)
		KA.koy(pj, KA.kur(ID, "dirsek"), p, c.face_dir())
		G1._isik(pj, p, 4.0, 8.0, 0.18, MAVI)
		for h in pj.hit(c, p, 1.6, pj.inf(c, ID, 1.4, {"knock": 6.0, "launch": 10.0, "kind": "heavy", "element": "raiton", "hitstop": 0.1})):
			pj.st(h, "stun", 1.4)
			G1._isabet(h, ID, 1.4)
		Sfx.play("thunder", p, 1.4, 0.6)
	Jutsu._dash(c, t, 0.22, 22.0, on_tick, on_end)


# ================================================================ Jigokuzuki
static func jigokuzuki(pj, c: Node3D, t: Node3D) -> void:
	const ID := "jigokuzuki"
	var d: Vector3 = pj.fwd(c, t)
	var modo = (c is Player and Buffs.has("raiton_chakura_modo")) or (not (c is Player) and c.get("buffs") != null and c.buffs.has("raiton_chakura_modo"))
	var mast = Mastery.get_v(Game.profile, "raiton") if c is Player else 50.0
	var fingers = 1 if (modo and mast >= 40.0) else (3 if modo or mast >= 25.0 else 4)
	var reach = {4: 4.0, 3: 5.5, 1: 11.0}[fingers]
	var mul = {4: 0.9, 3: 1.2, 1: 2.0}[fingers]
	zirh(c, 1.0)
	pj.busy(c, 0.5)
	pj.anim(c, "cross", 1.6)
	pj.after(0.2, func():
		if not pj.live(c):
			return
		var a: Vector3 = c.global_position + Vector3.UP * 1.2 + d * 0.6
		var b: Vector3 = a + d * reach
		var m = KA.kur(ID, {4: "yonhon", 3: "sanbon", 1: "ippon"}[fingers])
		KatonLib.put(pj, m, a)
		m.look_at(b, Vector3.UP if absf(d.normalized().y) < 0.98 else Vector3.RIGHT)
		G1._isik(pj, a.lerp(b, 0.5), 5.0, reach, 0.2, MAVI)
		for k in 6:
			for e in pj.hit(c, a.lerp(b, k / 5.0), 0.8, pj.inf(c, ID, mul / 2.0, {"knock": 8.0, "kind": "heavy", "element": "raiton", "hitstop": 0.05, "pierce_guard": fingers <= 3})):
				G1._isabet(e, ID, 0.6)
		if fingers == 3:   # Sanbon: kolu savurunca çevreye şok dalgası
			KA.koy(pj, KA.kur(ID, "supurme"), pj.gp(c.global_position), d)
			pj.hit(c, c.global_position + Vector3.UP, 4.0, pj.inf(c, ID, 0.4, {"knock": 18.0, "kind": "heavy", "element": "raiton"}))
		Combat.popup_text(c.global_position + Vector3.UP * 2.5, {4: "Yonhon Nukite", 3: "Sanbon Nukite", 1: "Ippon Nukite!"}[fingers], Color(0.75, 0.9, 1.0))
		Sfx.play("chidori", a, 1.5))


# ================================================================ Kusanagi no Tsurugi: Chidorigatana
static func chidorigatana(pj, c: Node3D, t: Node3D) -> void:
	const ID := "kusanagi_no_tsurugi_chidorigatana"
	var tt = pj.tg(c, t, 10.0)
	var d: Vector3 = pj._jump_at(c, tt, 0.0, 16.0 if tt else 4.0)
	pj.busy(c, 0.7)
	var k = _tut(c, "kusanagi", 0.7)
	if k:   # oyundaki Kusanagi elde; akım bıçağın üstünde (namlu +Z, akım parçası +Y → döndür)
		var ak = KA.kur(ID, "akim", 1.0 / maxf(1.0, VFX.yog), {"omur": 0.7, "sonme": 0.1})
		ak.rotation_degrees = Vector3(90, 0, 0)
		k.add_child(ak)
	pj.after(0.25, func():
		if not pj.live(c):
			return
		pj.anim(c, "slash_a", 1.8)
		var from: Vector3 = c.global_position + Vector3.UP * 1.2
		var dl = KA.kur(ID, "delis")
		KatonLib.put(pj, dl, from + d * 1.0)
		dl.look_at(from + d * 2.0, Vector3.UP if absf(d.normalized().y) < 0.98 else Vector3.RIGHT)
		G1._isik(pj, from + d * 4.0, 5.0, 9.0, 0.2, MAVI)
		for e in Combat.hit_zone(c, c.global_position, d, 7.5, 12.0, 2.5, pj.inf(c, ID, 1.6, {"knock": 8.0, "kind": "heavy", "element": "raiton", "stun": 0.8})):
			if e is Node3D:
				G1._isabet(e, ID, 0.8)
		RaitonLib.wet_shock(from + d * 6.0, 1.0)
		pj.shake(0.5)
		Sfx.play("chidori", from, 1.4))


# ================================================================ Raigā Bomu
static func raiga_bomu(pj, c: Node3D, t: Node3D) -> void:
	const ID := "raiga_bomu"
	zirh(c, 1.8)
	var tt = pj.tg(c, t, 16.0)
	if tt == null:
		Hud.msg("Raigā Bomu: yakında hedef yok", Color(0.8, 0.9, 1))
		return
	pj.busy(c, 1.7)
	var grab = func():
		if not (pj.live(c) and pj.live(tt)):
			return
		pj.st(tt, "bind", 1.3)
		pj.anim(c, "jump", 1.4)
		var base: Vector3 = pj.gp(tt.global_position)
		var fd: Vector3 = c.face_dir()
		tt.add_child(KA.kur(ID, "sarma", _boy(tt), {"omur": 0.9, "sonme": 0.1}))
		var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		var tt_kutu := [tt]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		pj.every(0.9, 1.0 / 30.0, func(_i, k):
			var c_can: Node3D = VFX.canli(c_kutu)
			var tt_can = VFX.canli(tt_kutu)
			var h = sin(minf(k * 1.4, 1.0) * PI * 0.5) * 7.0 if k < 0.7 else lerpf(7.0, 0.0, (k - 0.7) / 0.3)
			if pj.live(tt_can):
				tt_can.global_position = base + Vector3.UP * h
				tt_can.rotation.x = lerpf(0.0, PI, clampf((k - 0.55) / 0.2, 0.0, 1.0))   # tepede ters döner
			if is_instance_valid(c_can):
				c_can.global_position = base + Vector3.UP * (h + 1.3) - fd * 0.5
				c_can.velocity = Vector3.ZERO, func():
			var tt_can = VFX.canli(tt_kutu)
			if pj.live(tt_can):
				tt_can.global_position = base
				tt_can.rotation.x = 0.0
			pj.anim(c, "slash_c", 2.0)
			var yon := Vector3.FORWARD.rotated(Vector3.UP, randf() * TAU)
			KA.koy(pj, KA.kur(ID, "carp"), base, yon)
			KA.koy(pj, KA.kur(ID, "kaya"), base, yon)
			pj.after(0.5, func():
				KA.koy(pj, KA.kur(ID, "yarik", 1.0, {"omur": 8.0, "sonme": 0.6}), base, yon))
			KA.iz(pj, ID, base, Vector2(6.8, 6.8) * VFX.yog, 10.0, yon)
			G1._isik(pj, base + Vector3.UP, 8.0, 14.0, 0.3, MAVI)
			for e in pj.hit(c, base + Vector3.UP, 3.0, pj.inf(c, ID, 2.4, {"knock": 10.0, "launch": 2.0, "kind": "heavy", "element": "raiton", "hitstop": 0.15})):
				G1._isabet(e, ID, 0.8)
			pj.shake(1.1)
			Sfx.play("thunder", base, 0.8))
	if c.global_position.distance_to(tt.global_position) > 2.2:
		Jutsu._dash(c, tt, minf(0.5, c.global_position.distance_to(tt.global_position) / 30.0), 30.0, func(_pt):
			if is_instance_valid(c) and c.get("model"):
				c.model.play("run", 0.06, 2.0), grab)
	else:
		grab.call()
