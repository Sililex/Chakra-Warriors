extends RefCounted
## Taijutsu grup 2. Görünen her şey Blender'dan: plan/blender/taijutsu/grup_2.py (kendi boyası shaders/taijutsu).
## Hasar, menzil, süre, şart eski kayıttakiyle aynı (TaijutsuFXA.ansatsu_jutsu / okasho, AkijugoFXA.chodan_bakugeki, p_nekozume,
## Clan4FXA.chakura_to_maichimonji); yalnız görünüş yeni.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")
const UP := Vector3.UP


static func _duz(v: Vector3) -> Vector3:
	var f := Vector3(v.x, 0.0, v.z)
	return f.normalized() if f.length() > 0.01 else Vector3.FORWARD


static func _isik(pj: Node, p: Vector3, guc: float, menzil: float, sn: float, renk: Color) -> void:
	KA.isik(pj, p, guc, menzil, sn).light_color = renk


static func _bag(pj: Node, c: Node3D, id: String, ad: String, kemik: String, sn: float, olc := 1.0, yer := Vector3.ZERO) -> Node3D:
	var ba = pj.bone_attach(c, kemik)
	if ba == null:
		return null
	var n = KA.kur(id, ad, olc / maxf(1.0, VFX.yog), {"omur": sn, "sonme": 0.15})
	n.position = yer
	ba.add_child(n)
	pj.free_after(sn + 0.2, ba)
	return n


# ================================================================ Ansatsu Jutsu
static func ansatsu_jutsu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "ansatsu_jutsu"
	var tt = pj.tg(c, t, 12.0)
	pj.busy(c, 0.7)
	var p0 = pj.gp(c.global_position)
	if tt == null:   # hedef yok: kaybolur, birkaç adım önde belirip havayı keser
		KA.koy(pj, KA.kur(ID, "kaybol", 1.0), p0)
		var d0 = _duz(c.face_dir())
		pj._jump_at(c, null, 0.0, 26.0)
		pj.after(0.18, func():
			if pj.live(c):
				pj.anim(c, "cross", 1.8)
				KA.koy(pj, KA.kur(ID, "hilal", 1.0), c.global_position + UP * 1.2, d0)
				pj.hit(c, c.global_position + UP + d0, 1.4, pj.inf(c, "ansatsu_jutsu", 1.4, {"knock": 4.0, "kind": "heavy"})))
		return
	KA.koy(pj, KA.kur(ID, "kaybol", 1.0), p0)
	var away = tt.global_position - c.global_position
	away.y = 0
	c.global_position = pj.gp(tt.global_position + away.normalized() * 1.3)
	if c is Player:
		c.combat.face_to(tt)
	KA.koy(pj, KA.kur(ID, "belir", 1.0), pj.gp(c.global_position))
	pj.after(0.18, func():
		if not pj.live(c) or not pj.live(tt):
			return
		var d = (tt.global_position - c.global_position).normalized()
		var fd = _duz(d)
		KA.koy(pj, KA.kur(ID, "hilal", 1.0), c.global_position + UP * 1.2, fd)
		var hs = pj.hit(c, tt.global_position + UP, 1.4, pj.inf(c, "ansatsu_jutsu", 2.0, {"knock": 4.0, "kind": "heavy", "bleed": 5.0, "hitstop": 0.12}))
		if not hs.is_empty():
			KA.koy(pj, KA.kur(ID, "sok", 1.0), hs[0].global_position + UP, -fd)
			pj.shake(0.3)
		Sfx.play("clink", c.global_position, 0.8))


# ================================================================ Chōdan Bakugeki (yalnız Chō Mōdo)
static func chodan_bakugeki(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "chodan_bakugeki"
	# kanon: yalnız Kelebek Modu'nda — kanatlardaki chakra yumruğa toplanır; hapla girilmiş modda yumruk chakrayı tüketir
	var in_mode = (c is Player and Buffs.has("cho_modo")) or (not (c is Player) and c.get("buffs") != null and c.buffs.has("cho_modo"))
	if not in_mode:
		if c is Player:
			Hud.msg("Chōdan Bakugeki yalnız Kelebek Modu'nda (Chō Mōdo) yapılır.", Color(0.6, 0.8, 1.0))
		return
	if c is Player and Buffs.has("hap_togarashi"):
		pj.after(1.4, func():
			Buffs.remove("cho_modo")
			Hud.msg("Kanatlardaki bütün chakra yumrukta tükendi.", Color(0.6, 0.8, 1.0)))
	var at = pj.gp(Jutsu._aim_ground(c, t, 8.0, 18.0))
	_bag(pj, c, ID, "kanat", "UpperChest", 1.6, 1.0, Vector3(0, 0.04, -0.17))
	pj.busy(c, 1.2)
	c.velocity.y = 16.0
	pj.after(0.55, func():
		if not is_instance_valid(c):
			return
		c.global_position = at + UP * 8.0
		c.velocity = Vector3(0, -40, 0)
		# anime: gerçek kol ve yumruk devleşir (kemik büyümesi), kanatlardaki mavi chakrayla sarılı yumruk yere iner
		pj.anim(c, "throw", 1.3)
		pj._aki_arm(c, true, [1.5, 1.6, 3.0], 0.15, 0.45, 0.4)
		_bag(pj, c, ID, "yumruk", "RightHand", 1.0, 1.6)
		KA.koy(pj, KA.kur(ID, "cizgi", 1.0), at)
		pj.after(0.25, func():
			KA.koy(pj, KA.kur(ID, "patla", 1.0), at, _duz(c.face_dir()) if is_instance_valid(c) else Vector3.FORWARD)
			KA.koy(pj, KA.kur(ID, "moloz", 1.0), at)
			KA.iz(pj, ID, at, Vector2(12.0, 12.0), 7.0, Vector3.ZERO, 0.6, "iz")
			_isik(pj, at + UP * 2.0, 6.0, 16.0, 0.5, Color(0.5, 0.8, 1.0))
			pj.hit(c, at + UP, 9.5, pj.inf(c, "chodan_bakugeki", 2.0, {"knock": 18.0, "launch": 8.0, "kind": "heavy", "hitstop": 0.12}))
			pj.shake(1.4)
			Sfx.play("boom", at, 0.5)))


# ================================================================ Nekozume
static func nekozume(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "nekozume"
	var tt = pj.tg(c, t, 6.0)
	var d = pj._jump_at(c, tt, 2.0, 12.0 if tt else 4.0)
	pj.busy(c, 0.6)
	for k in 3:
		pj.after(0.1 + k * 0.1, func():
			if not pj.live(c):
				return
			pj.anim(c, "hook" if k % 2 == 0 else "cross", 2.0)
			var at = c.global_position + UP * 1.1 + d * 1.0
			var p = KA.koy(pj, KA.kur(ID, "pence", 1.0), at, d)
			p.rotate_object_local(Vector3(0, 0, 1), deg_to_rad(35.0 * (1 if k % 2 == 0 else -1)) + (PI if k % 2 == 1 else 0.0))
			pj.mhit(c, at, 1.6, pj.inf(c, "nekozume", 0.4, {"knock": 3.0, "kind": "light", "bleed": 2.0})))
	Sfx.play("whoosh", c.global_position, 1.5)


# ================================================================ Chakura-tō: Maichimonji
static func chakura_to_maichimonji(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "chakura_to_maichimonji"
	var d = pj.fwd(c, t)
	_bag(pj, c, ID, "bicak", "RightHand", 1.0)
	pj.busy(c, 0.6)
	pj.after(0.3, func():
		var a = c.global_position + UP * 1.1 + d * 0.5
		var b = a + d * 15.0
		KA.koy(pj, KA.kur(ID, "hat", 1.0), a, d)   # 0.07 sn'de 15 m uzanan kesik hattı
		var g := pj.gp(a.lerp(b, 0.5))
		KA.iz(pj, ID, g, Vector2(1.2, 15.5), 2.5, _duz(d), 0.0, "iz")
		_isik(pj, a.lerp(b, 0.3), 3.0, 9.0, 0.3, Color(0.55, 0.75, 1.0))
		for k in 10:
			pj.hit(c, a.lerp(b, k / 9.0), 0.9, pj.inf(c, "chakura_to_maichimonji", 0.25, {"knock": 6.0, "kind": "heavy"}))
		pj.anim(c, "slash_a", 2.2)
		Sfx.play("whoosh", a, 1.4))


# ================================================================ Ōkashō
static func okasho(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "okasho"
	var tt = pj.tg(c, t, 10.0)
	var d = pj._jump_at(c, tt, 7.0, 8.0 if tt else 2.0)
	pj.busy(c, 1.0)
	pj.anim(c, "air", 1.0)
	_bag(pj, c, ID, "topla", "RightHand", 0.45)
	pj.after(0.45, func():
		if not pj.live(c):
			return
		pj.anim(c, "cross", 1.2)
		if c is CharacterBody3D:
			c.velocity = Vector3.DOWN * 20.0
		pj.after(0.12, func():
			var at = pj.gp(c.global_position + d * 0.6)
			KA.koy(pj, KA.kur(ID, "darbe", 1.0), at, d)
			KA.koy(pj, KA.kur(ID, "levha", 1.0), at, d)
			KA.koy(pj, KA.kur(ID, "moloz", 1.0), at, d)
			KA.iz(pj, ID, at, Vector2(9.0, 9.0), 4.0, Vector3.ZERO, 0.0, "iz")
			_isik(pj, at + UP * 1.5, 4.0, 12.0, 0.3, Color(1.0, 0.65, 0.8))
			pj.shake(1.2)
			pj.hit(c, at + UP, 6.5, pj.inf(c, "okasho", 2.2, {"knock": 18.0, "launch": 9.0, "kind": "heavy", "hitstop": 0.1}))
			Sfx.play("boom", at, 0.8)))
