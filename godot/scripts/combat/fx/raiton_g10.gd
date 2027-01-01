extends RefCounted
## Raiton grup 10. Görünen her şey Blender'dan: plan/blender/raiton/grup_k.py (2. tur canlı şimşek dili).
## Hasar, menzil, süre, sersemletme eski kayıttaki (RaitonFXB/C, LightningFX) değerlerle; yalnız görünüş ve ses yeni.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")
const G1 = preload("res://scripts/combat/fx/raiton_g1.gd")
const G4 = preload("res://scripts/combat/fx/raiton_g4.gd")
const G6 = preload("res://scripts/combat/fx/raiton_g6.gd")
const MAVI := Color(0.45, 0.75, 1.0)
const KARA := Color(0.85, 0.82, 0.7)


static func _kunai() -> Node3D:   # oyundaki kunai modeli (kabza 0, namlu +Z) → kök -Z'ye bakan düğüm (KA.koy ile aynı yön)
	var n := Node3D.new()
	var mi := MeshInstance3D.new()
	mi.mesh = CharacterModel.bl_weapon_mesh("kunai")
	mi.rotation_degrees = Vector3(0, 180, 0)
	n.add_child(mi)
	return n


static func _ele(pj: PathJutsu, c: Node3D, id: String, ad: String, sn: float) -> void:
	var ba = pj.bone_attach(c, "RightHand")
	if ba:
		ba.add_child(KA.kur(id, ad, 1.0 / maxf(1.0, VFX.yog), {"omur": sn, "sonme": 0.08}))
		pj.free_after(sn + 0.1, ba)


# ================================================================ Hayabusa Otoshi
static func hayabusa_otoshi(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "hayabusa_otoshi"
	var tt = pj.tg(c, t, 6.0)
	pj.busy(c, 1.2)
	if not tt:
		return
	G6.zirh(c, 1.2)
	pj._jump_at(c, tt, 0.0, 12.0)
	pj.after(0.25, func():
		if not pj.live(c) or not pj.live(tt):
			return
		var top = tt.global_position + Vector3.UP * 9.0
		var tw = tt.create_tween()
		tw.tween_property(tt, "global_position", top, 0.3).set_ease(Tween.EASE_OUT)
		tw.tween_property(tt, "global_position", pj.gp(tt.global_position), 0.2).set_ease(Tween.EASE_IN)
		c.velocity = Vector3.UP * 20.0
		var h = tt.get("height")
		tt.add_child(KA.kur(ID, "serit", (float(h) / 1.75 if h != null else 1.0) / maxf(1.0, VFX.yog), {"omur": 0.5, "sonme": 0.08}))
		pj.after(0.5, func():
			if pj.live(tt):
				var g: Vector3 = pj.gp(tt.global_position)
				var yon: Vector3 = c.face_dir() if pj.live(c) else Vector3.FORWARD
				KA.koy(pj, KA.kur(ID, "cak"), g, yon)
				KA.koy(pj, KA.kur(ID, "kaya"), g, yon)
				pj.after(0.5, func():
					KA.koy(pj, KA.kur(ID, "yarik", 1.0, {"omur": 8.0, "sonme": 0.6}), g, yon))
				KA.iz(pj, ID, g, Vector2(5.6, 5.6) * VFX.yog, 10.0, yon)
				G1._isik(pj, g + Vector3.UP, 6.0, 12.0, 0.25, MAVI)
				pj.shake(0.8)
				if pj.live(c):
					for e in pj.hit(c, tt.global_position + Vector3.UP, tt.radius + 0.5, pj.inf(c, ID, 2.4, {"knock": 4.0, "kind": "heavy", "element": "raiton", "stun": 1.5})):
						G1._isabet(e, ID, 1.5)))
	Sfx.play("punch", c.global_position, 0.7)


# ================================================================ Shunrai: Konbinēshon Taggu
static func shunrai_konbineshon(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "shunrai_konbineshon"
	pj.busy(c, 0.7)
	var tt = pj.tg(c, t, 14.0)
	pj._ensure_blade(c, 0.8)
	var d: Vector3 = pj.fwd(c, t)
	var side := d.cross(Vector3.UP).normalized()
	var a: Vector3 = c.global_position
	var b: Vector3 = pj.gp((tt.global_position + d * 2.0) if tt else a + d * 12.0)
	LazyFx.g("KuchiFX").klon_kos(pj, c, a - side * 1.5, b + side * 1.5)   # gölge klon (klon sistemi)
	for s in [-1.0, 1.0]:   # iki yandan geçen iki hat, yerde yanık şerit
		var p0: Vector3 = a + side * s * 1.5 + Vector3.UP
		var p1: Vector3 = b - side * s * 1.5 + Vector3.UP
		G4._kopru(pj, ID, "hat", p0, p1)
		var g0 := pj.gp(p0)
		var g1 := pj.gp(p1)
		if g0.distance_to(g1) > 0.5:
			KA.iz(pj, ID, (g0 + g1) * 0.5, Vector2(0.9, g0.distance_to(g1)), 6.0, G1._yassi(g1 - g0))
	G1._isik(pj, a + Vector3.UP, 3.0, 8.0, 0.2, MAVI)
	c.global_position = b
	if tt and pj.live(tt):
		KA.koy(pj, KA.kur(ID, "kesik"), tt.global_position + Vector3.UP * 1.1, -d)
		for e in pj.hit(c, tt.global_position + Vector3.UP, tt.radius + 0.5, pj.inf(c, ID, 1.8, {"knock": 10.0, "kind": "heavy", "element": "raiton", "stun": 0.8})):
			G1._isabet(e, ID, 0.8)
	Sfx.play("chidori", b, 1.4)


# ================================================================ Chidori Eisō
static func chidori_eiso(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "chidori_eiso"
	pj.busy(c, 1.15)
	var tt = pj.tg(c, t, 20.0)
	_ele(pj, c, ID, "topla", 0.9)
	pj.after(0.4, func():
		if not pj.live(c):
			return
		var from: Vector3 = pj.hand_pos(c, true)
		var dir: Vector3 = pj.aim_at(c, tt, from).normalized()
		var tip := _eiso_tip(c, from, dir, tt)
		var reach := from.distance_to(tip)
		G4._kopru(pj, ID, "mizrak", from, tip)
		G1._isik(pj, from, 4.0, 8.0, 0.3, MAVI)
		pj.after(0.07, func():
			if not pj.live(c):
				return
			# ince mızrak: dar koni, menzil = mızrağın gerçek boyu (duvarın arkasındakine değmez); uzak isabet sayılır
			for e in Combat.hit_zone(c, c.global_position, dir, reach + 0.6, 4.0, 2.5, pj.inf(c, ID, 1.8, {"knock": 8.0, "kind": "heavy", "element": "raiton", "stun": 0.8, "hitstop": 0.08, "proj": true})):
				if e is Node3D:
					G1._isabet(e, ID, 0.8)
			KA.koy(pj, KA.kur(ID, "uc"), tip, dir)
			G1._isik(pj, tip, 5.0, 8.0, 0.5, MAVI)
			if tip.y - Game.jutsu_floor_at(tip).y < 1.5:
				KA.iz(pj, ID, pj.gp(tip), Vector2(2.0, 2.0) * VFX.yog, 6.0, dir))
		Sfx.play("chidori", from, 1.2))


static func _eiso_tip(c: Node3D, from: Vector3, dir: Vector3, tt: Node3D) -> Vector3:
	var reach := 18.0
	if tt and is_instance_valid(tt):
		reach = minf(18.0, from.distance_to(tt.global_position + Vector3.UP * 1.1) + 1.2)
	var q = PhysicsRayQueryParameters3D.create(from, from + dir * reach, 1)
	q.exclude = [c.get_rid()] if c is CollisionObject3D else []
	var hit = c.get_world_3d().direct_space_state.intersect_ray(q)
	if not hit.is_empty() and not (tt and is_instance_valid(tt) and hit.get("collider") == tt):
		return hit["position"]
	return from + dir * reach


# ================================================================ Raiton: Denji Hōkō (kunai rayı)
static func denji_hoko(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "kaminarimon_denji_hoko"
	pj.busy(c, 1.0)
	var tt = pj.tg(c, t, 40.0)
	var d: Vector3 = pj.fwd(c, t)
	var base: Vector3 = c.global_position + Vector3.UP * 1.3 + d * 0.6
	var ray = KA.kur(ID, "ray", 1.0, {"omur": 0.8, "sonme": 0.1})
	KA.koy(pj, ray, base, d)
	var ku = _kunai()   # oyundaki kunai
	pj.get_tree().current_scene.add_child(ku)
	ku.global_position = base
	ku.look_at(base + d, Vector3.UP if absf(d.y) < 0.95 else Vector3.RIGHT)
	pj.free_after(0.45, ku)
	var kw: WeakRef = weakref(ku)
	pj.every(0.45, 0.02, func(_i, u):   # kunai raylar arasında hızlanır
		var k = kw.get_ref()
		if k != null:
			k.global_position = base + d * (2.2 * u * u), Callable())
	pj.after(0.45, func():
		if not pj.live(c):
			return
		var from: Vector3 = base + d * 2.2
		var dd: Vector3 = pj.aim_at(c, tt, from)
		G4._kopru(pj, ID, "isin", from, from + dd * 40.0)
		KA.koy(pj, KA.kur(ID, "cikis"), from, dd)
		G1._isik(pj, from, 9.0, 16.0, 0.3, Color(0.75, 0.92, 1.0))
		for e in Combat.hit_zone(c, from - Vector3.UP * 1.3, dd, 40.0, 5.0, 1.5, pj.inf(c, ID, 2.8, {"knock": 16.0, "kind": "heavy", "element": "raiton", "pierce_guard": true, "hitstop": 0.12})):
			if e is Node3D:
				G1._isabet(e, ID, 0.8)
		pj.shake(0.6))
	Sfx.play("thunder", c.global_position, 1.6)


# ================================================================ Kuroi Kaminari
static func kuroi_kaminari(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "kuroi_kaminari"
	pj.busy(c, 0.9)
	var tt = pj.tg(c, t, 24.0)
	_ele(pj, c, ID, "el", 0.3)
	pj.after(0.3, func():
		if not pj.live(c):
			return
		var from: Vector3 = pj.hand_pos(c, true)
		var end: Vector3 = from + pj.aim_at(c, tt, from) * 22.0
		KA.koy(pj, KA.kur(ID, "isin", 1.0 / maxf(1.0, VFX.yog)), from, end - from)   # gerçek boyda üretildi (22 m), uzatılmaz
		for e in Combat.hit_zone(c, c.global_position, pj.aim_at(c, tt, from), 22.0, 6.0, 3.0, pj.inf(c, ID, 2.2, {"knock": 14.0, "kind": "heavy", "element": "raiton", "stun": 1.0, "hitstop": 0.1})):
			if e is Node3D:
				G1._isabet(e, ID, 1.0)
		if tt and is_instance_valid(tt):
			var hp: Vector3 = tt.global_position + Vector3.UP
			KA.koy(pj, KA.kur(ID, "dal"), hp, G1._yassi(hp - from))
			if hp.y - Game.jutsu_floor_at(hp).y < 2.5:
				KA.iz(pj, ID, pj.gp(hp), Vector2(3.6, 3.6) * VFX.yog, 8.0)
		G1._isik(pj, from, 4.0, 9.0, 0.3, KARA)
		pj.shake(0.7)
		Sfx.play("thunder", from, 0.7))
