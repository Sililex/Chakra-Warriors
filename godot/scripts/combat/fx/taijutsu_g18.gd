extends RefCounted
## Taijutsu grup 18. Görünen her şey Blender'dan: plan/blender/taijutsu/grup_18.py (kendi boyası shaders/taijutsu).
## Hasar, menzil, süre eski kayıttakiyle aynı (FinalFX3.tarenken / tarenkyaku / naruto_ittai_rendan / sotenkyaku / kagenade);
## yalnız görünüş yeni. Ek kol / bacak kemiğe bağlı (beden değiştiren teknik); klonlar gerçek beden kopyası (decoy).

const KA = preload("res://scripts/combat/fx/katon_alev.gd")
const UP := Vector3.UP
const KURAMA := Color(1.0, 0.62, 0.12)


static func _duz(v: Vector3) -> Vector3:
	var f := Vector3(v.x, 0.0, v.z)
	return f.normalized() if f.length() > 0.01 else Vector3.FORWARD


static func _bag(pj: Node, c: Node3D, id: String, ad: String, kemik: String, sn: float) -> Node3D:
	var ba = pj.bone_attach(c, kemik)
	if ba == null:
		return null
	var n = KA.kur(id, ad, 1.0 / maxf(1.0, VFX.yog), {"omur": sn, "sonme": 0.1})
	ba.add_child(n)
	pj.free_after(sn + 0.2, ba)
	return n


# ================================================================ Tarenken
static func tarenken(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "tarenken"
	pj.busy(c, 0.55)
	var tt = pj.tg(c, t, 4.0)
	if tt and "facing" in c:
		var dd = tt.global_position - c.global_position
		c.facing = atan2(-dd.x, -dd.z)
	pj.anim(c, "cross", 1.4)
	pj.after(0.12, func():
		if not pj.live(c):
			return
		_bag(pj, c, ID, "kollar", "RightLowerArm", 0.3)
		Sfx.play("punch", c.global_position, 0.85)
		var at = c.global_position + UP * 1.2 + c.face_dir() * 1.3
		pj.hit(c, at, 1.4, pj.inf(c, ID, 0.55, {"knock": 9.0, "kind": "heavy", "hitstop": 0.08}))
		KA.koy(pj, KA.kur(ID, "darbe", 1.0), at, _duz(c.face_dir())))


# ================================================================ Tarenkyaku
static func tarenkyaku(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "tarenkyaku"
	pj.busy(c, 0.75)
	pj.anim(c, "kick", 1.3)
	for k in 3:
		pj.after(0.1 + k * 0.12, func():
			if not pj.live(c):
				return
			if k == 0:
				_bag(pj, c, ID, "bacaklar", "RightLowerLeg", 0.4)
			Sfx.play("hit_heavy" if k == 2 else "punch", c.global_position, 0.9 + k * 0.05)
			var at = c.global_position + UP * 0.9 + c.face_dir() * 1.4
			pj.hit(c, at, 1.5, pj.inf(c, ID, 0.25 if k < 2 else 0.4, {"knock": 3.0 if k < 2 else 13.0, "launch": 0.0 if k < 2 else 5.0, "kind": "light" if k < 2 else "heavy", "hitstop": 0.05}))
			var n = KA.koy(pj, KA.kur(ID, "tekme", 0.9 + k * 0.2), at, _duz(c.face_dir()))
			n.rotate_object_local(Vector3(0, 0, 1), (k - 1) * 0.5))


# ================================================================ Naruto Ittai Rendan
static func naruto_ittai_rendan(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "naruto_ittai_rendan"
	var tt = pj.tg(c, t, 16.0)
	pj.busy(c, 2.0)
	if tt == null:
		return
	var at = tt.global_position
	for k in 10:
		var a = k * TAU / 10.0
		var q = pj.gp(at + Vector3(cos(a), 0, sin(a)) * 2.2)
		KA.koy(pj, KA.kur(ID, "pof", 0.9), q, _duz(at - q))
		var d = pj.decoy(c, q, 2.4)
		if d:
			var o = KA.kur(ID, "ortu", 1.0, {"omur": 2.4, "sonme": 0.2})
			d.add_child(o)
	var words = ["U", "ZU", "MA", "KI"]
	for k in 4:
		pj.after(0.25 + k * 0.18, func():
			if pj.live(tt):
				Combat.popup_text(tt.global_position + UP * (2.0 + k * 0.6), words[k] + "!", KURAMA)
				KA.koy(pj, KA.kur(ID, "buyuk", 0.8 + k * 0.2), tt.global_position + UP, _duz(Vector3(cos(k * 1.7), 0, sin(k * 1.7))))
				tt.take_hit(pj.inf(c, ID, 0.35, {"knock": 0.0, "launch": 6.0 if k < 3 else 16.0, "kind": "heavy" if k == 3 else "light"}))
				Sfx.play("punch", tt.global_position, 0.9 + k * 0.1))
	var tt_kutu := [tt]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(0.6, 0.06, func(i, _k):
		var tt_can = VFX.canli(tt_kutu)
		if pj.live(tt_can) and i > 1:
			var hp = tt_can.global_position + UP + Vector3(randf_range(-0.7, 0.7), randf_range(-0.5, 0.7), randf_range(-0.7, 0.7))
			KA.koy(pj, KA.kur(ID, "vurus", 1.0), hp, _duz(Vector3(randf_range(-1, 1), 0, randf_range(-1, 1))))
			tt_can.take_hit(pj.inf(c, ID, 0.06, {"knock": 0.0, "launch": 0.6, "kind": "light"})), Callable())
	pj.after(1.55, func():
		if not pj.live(c) or not pj.live(tt):
			return
		c.global_position = tt.global_position + UP * 1.4
		pj._kick_pose(c, 0.3)
		Combat.popup_text(c.global_position + UP * 2.0, "Naruto Ittai Rendan!", KURAMA)
		var dn = KA.kur(ID, "dusus", 1.0, {"boy": Vector3(1, 1, 3.0)})
		KatonLib.put(pj, dn, c.global_position + UP * 3.5)
		dn.look_at(c.global_position, Vector3.RIGHT)
		tt.take_hit(pj.inf(c, ID, 1.6, {"knock": 6.0, "launch": -26.0, "kind": "heavy", "pierce_guard": true}))
		pj.after(0.3, func():
			if pj.live(tt):
				var g = pj.gp(tt.global_position)
				KA.koy(pj, KA.kur(ID, "carpma", 1.0), g, Vector3.FORWARD)
				KA.iz(pj, ID, g, Vector2(7.2, 7.2), 4.0, Vector3.ZERO, 0.0, "iz")
				pj.shake(0.9)))


# ================================================================ Sōtenkyaku
static func sotenkyaku(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "sotenkyaku"
	var tt = pj.tg(c, t, 14.0)
	pj.busy(c, 1.2)
	var a0 = c.global_position
	var land = pj.gp(tt.global_position if tt else a0 + c.face_dir() * 6.0)
	pj.anim(c, "jump", 1.0)
	KA.koy(pj, KA.kur(ID, "kalkis", 1.0), pj.gp(a0), _duz(land - a0))
	var tw = c.create_tween()
	var c_k := [c]   # kutu: kişi ölüp silinirse motor her karede hata basmasın
	tw.tween_method(func(u: float):
		var c_g: Node3D = VFX.canli(c_k)
		if pj.live(c_g):
			c_g.global_position = a0.lerp(land, u) + UP * sin(u * PI) * 12.0
			if c_g is CharacterBody3D:
				c_g.velocity = Vector3.ZERO, 0.0, 1.0, 0.9).set_trans(Tween.TRANS_SINE)
	pj.after(0.55, func():
		if pj.live(c):
			pj._kick_pose(c, 0.4)
			_bag(pj, c, ID, "topuk", "RightFoot", 0.4))
	tw.tween_callback(func():
		if not pj.live(c):
			return
		var f = _duz(land - a0)
		KA.koy(pj, KA.kur(ID, "carpma", 1.0), land, f)
		KA.koy(pj, KA.kur(ID, "cukur", 1.0), land, f)
		KA.iz(pj, ID, land, Vector2(11.2, 11.2), 5.0, f, 0.0, "iz")
		for h in pj.hit(c, land + UP, 4.0, pj.inf(c, ID, 2.0, {"knock": 16.0, "launch": 6.0, "kind": "heavy", "armor_break": true, "hitstop": 0.12})):
			if h.has_method("apply_status"):
				h.apply_status("armor_break", 4.0)
			KA.koy(pj, KA.kur(ID, "zirh", 1.0), (h as Node3D).global_position, f)
		Sfx.play("boom", land, 0.8)
		pj.shake(1.0))


# ================================================================ Kagenade
static func kagenade(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "kagenade"
	var tt = pj.tg(c, t, 20.0)
	pj.busy(c, 1.1)
	var d = pj.fwd(c, tt)
	var dh = _duz(d)
	var mi = Node3D.new()
	mi.add_child(KA.kur(ID, "kabuk", 1.0, {"omur": 0.9}))
	mi.add_child(KA.kur(ID, "hiz", 1.0, {"omur": 0.9}))
	pj.get_tree().current_scene.add_child(mi)
	mi.global_position = c.global_position + UP * 1.5
	mi.look_at(mi.global_position + dh, UP)
	if c.get("model"):
		c.model.visible = false
	var a0 = c.global_position
	var dist = (tt.global_position.distance_to(a0) + 3.0) if tt else 12.0
	var hits = []
	Sfx.play("earth", a0, 0.7)
	KA.iz(pj, ID, pj.gp(a0 + d * dist * 0.5), Vector2(3.4, dist), 3.0, dh, 0.0, "hendek")
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var mi_kutu := [mi]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(0.8, 1.0 / 30.0, func(_i, k):
		var mi_can = VFX.canli(mi_kutu)
		var c_can: Node3D = VFX.canli(c_kutu)
		if not pj.live(c_can):
			return
		var p = pj.gp(a0 + d * dist * k)
		c_can.global_position = p
		if is_instance_valid(mi_can):
			mi_can.global_position = p + UP * 1.5
		for h in pj.hit(c_can, p + UP, 2.4, pj.inf(c_can, ID, 1.1, {"knock": 14.0, "launch": 4.0, "kind": "heavy", "bleed": 2.0, "hitstop": 0.06}), hits):
			hits.append(h)
			KA.koy(pj, KA.kur(ID, "carpma", 1.0), (h as Node3D).global_position + UP, dh)
		if _i % 6 == 0:
			KA.koy(pj, KA.kur(ID, "toz", 1.0), p, dh), func():
		var mi_can = VFX.canli(mi_kutu)
		var c_can: Node3D = VFX.canli(c_kutu)
		if is_instance_valid(mi_can):
			KA.koy(pj, KA.kur(ID, "acilis", 1.0), pj.gp(mi_can.global_position), dh)
			mi_can.queue_free()
		if pj.live(c_can) and c_can.get("model"):
			c_can.model.visible = true)
