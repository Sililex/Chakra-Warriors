extends RefCounted
## Taijutsu grup 10. Görünen her şey Blender'dan: plan/blender/taijutsu/grup_10.py (kendi boyası shaders/taijutsu).
## Hasar, menzil, süre eski kayıttakiyle aynı (AkijugoFXA.choharite, p_kumogakure_taijutsu_okami_ringu, TaijutsuFXB.gamadosuzan /
## aian_kuro / issen); yalnız görünüş yeni. Chōharite'nin kol büyütmesi (_aki_arm) gerçek kemik biçimlendirmesi: aynen kalır.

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


# ================================================================ Chōharite
static func choharite(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "choharite"
	var d = pj.fwd(c, t)
	pj.busy(c, 1.0)
	var _tt = pj.tg(c, t, 10.0)
	pj.anim(c, "hook", 0.85)
	pj._aki_arm(c, true, [1.4, 1.7, 3.8], 0.28, 0.6, 0.4, false, true)   # açık avuç ~x9 (gerçek kemik)
	_bag(pj, c, ID, "buhar", "RightHand", 1.0)
	pj.after(0.42, func():
		if not pj.live(c):
			return
		var hp = pj._aki_hand(c)
		KA.koy(pj, KA.kur(ID, "yay", 1.0), Vector3(c.global_position.x, hp.y, c.global_position.z), _duz(d))
		var g = pj.gp(c.global_position)
		KA.iz(pj, ID, g, Vector2(6.0, 6.0), 3.0, _duz(d), 0.0, "iz")
		KA.koy(pj, KA.kur(ID, "toz", 1.0), g, _duz(d))
		KA.koy(pj, KA.kur(ID, "halka", 1.0), hp, _duz(d))
		for e in pj.enemies_near(c, c.global_position, 6.0):
			var to = e.global_position - c.global_position
			to.y = 0.0
			if to.length() < 0.5 or to.normalized().dot(d) > -0.15:   # önündeki yarım daire
				pj.hit(c, e.global_position + UP, e.radius + 0.3, pj.inf(c, ID, 1.3, {"knock": 14.0, "launch": 0.0, "kind": "heavy", "hitstop": 0.1}))
		pj.shake(0.6)
		Sfx.play("boom", c.global_position, 1.1))


# ================================================================ Kumogakure Taijutsu: Ōkami Ringu
static func kumogakure_taijutsu_okami_ringu(pj: PathJutsu, c: Node3D, _t: Node3D) -> void:
	const ID := "kumogakure_taijutsu_okami_ringu"
	pj.busy(c, 0.7)
	pj.anim(c, "slash_b", 1.4)
	var at = c.global_position + UP * 1.0
	KA.koy(pj, KA.kur(ID, "cember", 1.0), at, _duz(c.face_dir()))
	pj.after(0.15, func():
		pj.mhit(c, at, 3.2, pj.inf(c, ID, 1.2, {"knock": 12.0, "kind": "heavy", "bleed": 3.0})))
	Sfx.play("clink", at, 1.0)


# ================================================================ Gamadosuzan
static func gamadosuzan(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "gamadosuzan"
	pj.busy(c, 1.0)
	var d = pj.fwd(c, t)
	var g0 = pj.gp(c.global_position)
	KA.iz(pj, ID, g0, Vector2(4.0, 4.0), 1.6, Vector3.ZERO, 1.0, "muhur")   # çağrı mührü
	KA.koy(pj, KA.kur(ID, "pof", 1.0), g0 + UP * 2.0)
	Sfx.play("poof", g0, 0.8)
	var root = Node3D.new()
	pj.get_tree().current_scene.add_child(root)
	for ad in ["kilic", "sap"]:
		var p = KA.kur(ID, ad, 1.0, {"omur": 99.0})
		root.add_child(p)
	root.global_position = c.global_position + UP * 1.3
	var base_yaw = atan2(d.x, d.z)
	root.rotation.y = base_yaw + 1.6
	root.scale = Vector3(1, 1, 0.05)
	var tw = root.create_tween()
	tw.tween_property(root, "scale", Vector3.ONE, 0.2).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_interval(0.05)
	tw.tween_property(root, "rotation:y", base_yaw - 1.6, 0.25).set_trans(Tween.TRANS_QUAD)
	tw.tween_interval(0.3)
	tw.tween_property(root, "scale", Vector3(0.6, 0.6, 0.02), 0.14).set_ease(Tween.EASE_IN)
	tw.tween_callback(root.queue_free)
	pj.after(0.35, func():
		if not is_instance_valid(c):
			return
		var o = c.global_position
		KA.koy(pj, KA.kur(ID, "yay", 1.0), o + UP * 1.3, _duz(d))
		var g = pj.gp(o)
		KA.iz(pj, ID, g, Vector2(12.4, 12.4), 3.0, _duz(d), 0.0, "oluk")
		KA.koy(pj, KA.kur(ID, "toz", 1.0), g, _duz(d))
		Combat.hit_zone(c, c.global_position, d, 7.0, 90.0, 3.0, pj.inf(c, ID, 2.0, {"knock": 18.0, "kind": "heavy", "bleed": 4.0}))
		pj.shake(0.6))
	Sfx.play("clink", c.global_position, 0.6)


# ================================================================ Aian Kurō
static func aian_kuro(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "aian_kuro"
	var tt = pj.tg(c, t, 5.0)
	pj._jump_at(c, tt, 0.0, 12.0 if tt else 2.0)
	pj.busy(c, 1.2)
	if tt == null:   # hedef yok: atılıp boğaza uzanan kol boşu kavrar
		pj._jump_at(c, null, 0.0, 10.0)
		pj.anim(c, "push", 1.3)
		return
	pj.after(0.2, func():
		if not pj.live(tt) or not pj.live(c):
			return
		pj.st(tt, "stun", 1.4)
		var y0 = tt.global_position
		KA.koy(pj, KA.kur(ID, "kaldir", 1.0), pj.gp(y0), _duz(c.face_dir()))
		var tw = tt.create_tween()
		tw.tween_property(tt, "global_position", y0 + UP * 1.2, 0.2)
		for k in 3:
			tw.tween_callback(func():
				if pj.live(tt):
					KA.koy(pj, KA.kur(ID, "sik", 1.0 + k * 0.15), tt.global_position + UP * 1.6, _duz(c.face_dir()))
					tt.take_hit(pj.inf(c, ID, 0.25, {"knock": 0.0, "kind": "light"}))
					Sfx.play("punch", tt.global_position, 0.8))
			tw.tween_interval(0.2)
		tw.tween_property(tt, "global_position", pj.gp(y0 + c.face_dir() * 1.2), 0.1)
		tw.tween_callback(func():
			if pj.live(tt):
				var g = pj.gp(tt.global_position)
				KA.koy(pj, KA.kur(ID, "carpma", 1.0), g)
				KA.iz(pj, ID, g, Vector2(4.0, 4.0), 3.0, Vector3.ZERO, 0.0, "iz")
				pj.shake(0.35)
				tt.take_hit(pj.inf(c, ID, 1.2, {"knock": 3.0, "kind": "heavy"}))))


# ================================================================ Issen
static func issen(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "issen"
	var tt = pj.tg(c, t, 16.0)
	pj.busy(c, 0.4)
	if tt == null:   # hedef yok: öne doğru tek hamlelik kesiş
		_silah(c, "tanto", 0.4)
		var d0: Vector3 = pj._jump_at(c, null, 0.0, 30.0)
		pj.anim(c, "cross", 1.8)
		KA.koy(pj, KA.kur(ID, "varis", 1.0), c.global_position + UP + d0, _duz(d0))
		pj.after(0.12, func():
			if pj.live(c):
				pj.hit(c, c.global_position + UP + d0, 1.4, pj.inf(c, ID, 1.0, {"knock": 3.0, "kind": "heavy"})))
		return
	var start = c.global_position
	var away = tt.global_position - start
	away.y = 0
	var end = pj.gp(tt.global_position + away.normalized() * 1.5)
	var a = start + UP
	var b = end + UP
	var L = a.distance_to(b)
	if L > 0.3:   # yol boyunca mavi iğ şeritleri
		var n = KA.kur(ID, "serit", 1.0, {"boy": Vector3(1, 1, L)})
		KatonLib.put(pj, n, a)
		n.look_at(b, UP)
	c.global_position = end
	if c is Player:
		c.combat.face_to(tt)
	KA.koy(pj, KA.kur(ID, "varis", 1.0), end + UP, _duz(away))
	_silah(c, "tanto", 0.4)
	pj.after(0.1, func():
		if pj.live(tt):
			KA.koy(pj, KA.kur(ID, "kesik", 1.0), tt.global_position + UP, _duz(away))
			tt.take_hit(pj.inf(c, ID, 1.6, {"knock": 6.0, "kind": "heavy", "bleed": 3.0, "hitstop": 0.1})))
	Sfx.play("whoosh", end, 2.2, 0.5)
