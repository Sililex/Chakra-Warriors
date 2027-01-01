extends RefCounted
## Taijutsu grup 6. Görünen her şey Blender'dan: plan/blender/taijutsu/grup_6.py (kendi boyası shaders/taijutsu).
## Hasar, menzil, süre, buff eski kayıttakiyle aynı (TaijutsuFXA.hisenken / hien / daibyo_sogeki / tsutenkyaku / tsunoori);
## yalnız görünüş yeni.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")
const UP := Vector3.UP


static func _duz(v: Vector3) -> Vector3:
	var f := Vector3(v.x, 0.0, v.z)
	return f.normalized() if f.length() > 0.01 else Vector3.FORWARD


static func _bag(pj: Node, c: Node3D, id: String, ad: String, kemik: String, sn: float, olc := 1.0) -> Node3D:
	var ba = pj.bone_attach(c, kemik)
	if ba == null:
		return null
	var n = KA.kur(id, ad, olc / maxf(1.0, VFX.yog), {"omur": sn, "sonme": 0.3})
	ba.add_child(n)
	pj.free_after(sn + 0.35, ba)
	return n


# ================================================================ Hisenken
static func hisenken(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "hisenken"
	var tt = pj.tg(c, t, 24.0)
	pj.busy(c, 0.5)
	var from = c.global_position + UP * 1.3
	var end = (tt.global_position + UP if tt else from + c.face_dir() * 18.0)
	var fd0 = c.face_dir()
	var sw = KA.kur(ID, "kilic", 1.0, {"omur": 99.0})   # dönen kılıç + dönüş yayları (kendi kareleriyle döner)
	pj.get_tree().current_scene.add_child(sw)
	var don = Node3D.new()   # oyundaki nodachi modeli yatık döner; Blender parçası yalnız dönüş yaylarını çizer
	sw.add_child(don)
	var wm = LazyFx.g("SFProps").weapon_node("nodachi")
	if wm:
		don.add_child(wm)
		wm.rotation_degrees = Vector3(0, 0, -90)
		wm.position = Vector3(-0.5, 0, 0)
	Game.safe_loops(don.create_tween()).tween_property(don, "rotation:y", -TAU, 0.2).from(0.0)
	sw.global_position = from
	var hit_set := {}
	var trail := {"prev": from}
	var tw = sw.create_tween()
	var c_k := [c]   # kutu: kişi ölüp silinirse motor her karede hata basmasın
	var sw_kutu := [sw]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	tw.tween_method(func(u):
		var sw_can = VFX.canli(sw_kutu)
		var c_g: Node3D = VFX.canli(c_k)
		if not is_instance_valid(sw_can):
			return
		var back = pj.live(c_g)
		var home = c_g.global_position + UP * 1.3 if back else from
		var fdir = c_g.face_dir() if is_instance_valid(c_g) else fd0
		var q: Vector3
		if u < 0.5:
			q = from.lerp(end, u * 2.0) + fdir.cross(UP) * sin(u * PI * 2.0) * 2.5
		else:
			q = end.lerp(home, (u - 0.5) * 2.0) - fdir.cross(UP) * sin(u * PI * 2.0) * 2.5
		sw_can.global_position = q
		var mv: Vector3 = q - trail["prev"]
		if mv.length() > 0.01:
			sw_can.look_at(q + _duz(mv), UP)
		trail["prev"] = q
		for e in pj.enemies_near(c_g, q, 1.8):
			if not hit_set.has(e) or u > 0.5 and hit_set[e] < 0.5:
				hit_set[e] = u
				var at = e.global_position + UP
				KA.koy(pj, KA.kur(ID, "kesik", 1.0), at, _duz(mv if mv.length() > 0.01 else fdir))
				pj.shake(0.12)
				e.take_hit(pj.inf(c_g, ID, 0.7, {"knock": 6.0, "kind": "heavy", "bleed": 3.0})), 0.0, 1.0, 1.4)
	tw.tween_callback(sw.queue_free)
	Sfx.play("whoosh", from, 0.9)


# ================================================================ Hien
static func hien(pj: PathJutsu, c: Node3D, _t: Node3D) -> void:
	const ID := "hien"
	pj.busy(c, 0.4)
	if c.get("model") and not (c is Player and not Gear.held_ids(Game.profile).is_empty()):
		c.model.hold_temp("chakra_bicak", 14.6, "Right")   # Asuma'nın chakra bıçağı (oyundaki model); rüzgâr namlusu onun üstünde
	var bl = _bag(pj, c, ID, "bicak", "RightHand", 14.6)
	if bl:
		bl.dogus = 0.25   # namlu uzar
	for k in 3:
		pj.after(k * 0.08, func():
			if pj.live(c):
				KA.koy(pj, KA.kur(ID, "savur", 1.0), pj.hand_pos(c, true), c.face_dir().rotated(UP, randf() * TAU)))
	if c is Player:
		Buffs.add("hien", 15.0, {"melee": 1.2, "reach": 1.6, "_name": "Uçan Kırlangıç", "_desc": "bıçağa rüzgâr çakrası: menzil +%30, hasar +%20"})
	Sfx.play("wind", c.global_position, 1.6)


# ================================================================ Daibyō Sogeki
static func daibyo_sogeki(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "daibyo_sogeki"
	var tt = pj.tg(c, t, 7.0)
	var d = pj._jump_at(c, tt, 3.0, 12.0 if tt else 4.0)
	pj.busy(c, 0.7)
	KA.koy(pj, KA.kur(ID, "topla", 1.0), pj.hand_pos(c, true), d)
	pj.after(0.25, func():
		if not pj.live(c):
			return
		pj.anim(c, "hook", 1.5)
		var at = c.global_position + UP * 1.3 + d * 1.2
		KA.koy(pj, KA.kur(ID, "pence", 1.0), at, _duz(d))
		KA.iz(pj, ID, pj.gp(at), Vector2(2.6, 3.0), 2.5, _duz(d), 0.0, "iz")
		var hs = pj.hit(c, at, 2.4, pj.inf(c, ID, 1.4, {"knock": 12.0, "kind": "heavy", "bleed": 3.0}))
		if not hs.is_empty():
			pj.shake(0.45)
		Sfx.play("whoosh", at, 1.1))


# ================================================================ Tsūtenkyaku
static func tsutenkyaku(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "tsutenkyaku"
	var tt = pj.tg(c, t, 8.0)
	var d = pj._jump_at(c, tt, 10.0, 6.0 if tt else 1.0)
	pj.busy(c, 1.0)
	pj._kick_pose(c, 0.9)
	pj.after(0.5, func():
		if not pj.live(c):
			return
		if c is CharacterBody3D:
			c.velocity = Vector3.DOWN * 25.0
		KA.koy(pj, KA.kur(ID, "inis", 1.0), c.global_position + UP * 1.0, _duz(d))
		pj.after(0.12, func():
			var at = pj.gp(c.global_position + d * 0.6)
			KA.iz(pj, ID, at, Vector2(2.4, 11.0), 5.0, _duz(d), 0.0, "iz")
			KA.koy(pj, KA.kur(ID, "dudak", 1.0), at, _duz(d))
			KA.koy(pj, KA.kur(ID, "kiymik", 1.0), at, _duz(d))
			pj.shake(0.9)
			pj.hit(c, at + UP, 5.0, pj.inf(c, ID, 1.9, {"knock": 14.0, "launch": 8.0, "kind": "heavy"}))
			Sfx.play("boom", at, 0.9)))


# ================================================================ Tsunoori
static func tsunoori(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "tsunoori"
	var tt = pj.tg(c, t, 12.0)
	pj.busy(c, 0.7)
	_bag(pj, c, ID, "boynuz", "Head", 0.7)
	var d = pj._jump_at(c, tt, 0.0, 22.0 if tt else 8.0)
	var p0 = pj.gp(c.global_position)
	KA.koy(pj, KA.kur(ID, "kalkis", 1.0), p0, _duz(d))
	KA.iz(pj, ID, p0, Vector2(2.2, 3.0), 1.8, _duz(d), 0.0, "iz")
	var h = KA.kur(ID, "hiz", 1.0, {"omur": 0.18, "sonme": 0.05})
	c.add_child(h)
	h.top_level = true
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var h_kutu := [h]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(0.18, 0.03, func(_i, _k):
		var h_can = VFX.canli(h_kutu)
		var c_can: Node3D = VFX.canli(c_kutu)
		if pj.live(c_can) and is_instance_valid(h_can):
			h_can.global_position = c_can.global_position
			h_can.look_at(h_can.global_position + _duz(d), UP), Callable())
	pj.after(0.18, func():
		if pj.live(c):
			var hs = pj.hit(c, c.global_position + UP * 1.0 + d * 1.2, 2.0, pj.inf(c, ID, 1.6, {"knock": 20.0, "launch": 5.0, "kind": "heavy", "hitstop": 0.08}))
			if not hs.is_empty():
				KA.koy(pj, KA.kur(ID, "gore", 1.0), hs[0].global_position + UP, _duz(d))
				pj.shake(0.6))
	Sfx.play("whoosh", c.global_position, 0.8)
