extends RefCounted
## KUCHIYOSE — silah yağmuru (Buki) ve Shunrai'nin gölge eşi. Silahlar oyunun kendi silah modelleri (CharacterModel.weapon_mesh).
const K = preload("res://scripts/combat/fx/kuchi_fx.gd")
const SILAHLAR := ["kunai", "fuma_shuriken", "kama", "katana", "sai", "ono", "kusarigama", "nodachi", "mizrak", "tonfa", "senbon", "wakizashi"]
const AGIR := ["fuma_shuriken", "ono", "kusarigama"]


## Elde açılan parşömenden on iki ayrı silah art arda fırlar (hız, hasar ve aralıklar eskisiyle aynı)
static func buki(pj, c: Node3D, t: Node3D) -> void:
	var d: Vector3 = Jutsu._aim(c, t)
	pj.busy(c, 1.2)
	var sc: Node3D = pj._held(c)
	if sc == null:
		sc = pj.hold_scroll(c, 1.3, 0.42, 0.7)
		pj.fade_free(sc, 1.3, 0.25)
	Sfx.play("poof", sc.global_position, 1.1)
	var tt = pj.tg(c, t, 35.0)
	var si := sc.get_instance_id()
	var ti: int = tt.get_instance_id() if tt != null else 0
	for k in SILAHLAR.size():
		pj.after(0.18 + k * 0.07, func():
			var s = instance_from_id(si)
			if s == null or not pj.live(c):
				return
			var h = instance_from_id(ti) if ti != 0 else null
			if not pj.live(h):
				h = null
			var b: Basis = s.global_basis
			var bas: Vector3 = s.global_position + b.y * randf_range(-0.3, 0.3) + b.x * randf_range(-0.15, 0.15) - b.z * 0.15
			var son: Vector3
			if h != null:
				son = h.global_position + Vector3.UP * h.height * 0.5 + Vector3(randf_range(-0.6, 0.6), randf_range(-0.3, 0.4), randf_range(-0.6, 0.6))
			else:
				son = bas + d * 30.0 + Vector3(randf_range(-2, 2), randf_range(-1, 1), randf_range(-2, 2))
			at(pj, c, SILAHLAR[k], bas, son, h)
			Sfx.play("throw_kunai", bas, randf_range(0.9, 1.3), 0.6))


static func at(pj, c: Node3D, ad: String, bas: Vector3, son: Vector3, hedef) -> void:
	var tut := MeshInstance3D.new()
	var mi := MeshInstance3D.new()
	mi.mesh = CharacterModel.weapon_mesh(ad)
	tut.add_child(mi)
	mi.rotation.y = PI                                 # silahın ucu +Z, mermi -Z'ye uçar
	var info: Dictionary = pj.inf(c, "buki_kuchiyose", 0.45 if ad in AGIR else 0.28, {"knock": 2.0, "kind": "light", "hitstop": 0.02})
	var pr = pj.shot(c, bas, (son - bas).normalized(), 48.0, tut, info, hedef, false, bas.distance_to(son) / 48.0 + 0.6)
	pr.radius = 0.35
	pr.stick = true
	if ad == "fuma_shuriken":
		pr.spin = Vector3(0, 28.0, 0)
	elif ad in ["kusarigama", "ono", "kama", "tonfa"]:
		pr.spin = Vector3(-20.0, 0, 0)


## Gölge eş: çağıranın o anki duruşu çapraz yoldan koşup karşı uca varınca söner
static func klon_kos(pj, c: Node3D, bas: Vector3, son: Vector3) -> void:
	var m = c.get("model")
	if m == null or not is_instance_valid(m):
		return
	var kok := Node3D.new()
	pj.get_tree().current_scene.add_child(kok)
	kok.global_transform = c.global_transform
	for mi in m.find_children("*", "MeshInstance3D", true, false):
		if mi.mesh == null or not mi.is_visible_in_tree():
			continue
		var me: Mesh = mi.mesh
		if mi.skin != null:
			var bk = mi.bake_mesh_from_current_skeleton_pose()
			if bk:
				me = bk
		var e := MeshInstance3D.new()
		e.mesh = me
		for i in me.get_surface_count():
			var mt = mi.get_active_material(i)
			if mt:
				e.set_surface_override_material(i, mt)
		kok.add_child(e)
		e.global_transform = mi.global_transform
	var yer0: Vector3 = pj.gp(bas)
	var yer1: Vector3 = pj.gp(son)
	var v := yer1 - yer0
	kok.global_position = yer0
	kok.rotation = Vector3(0, atan2(-v.x, -v.z) if c.global_transform.basis.z.dot(-c.face_dir()) > 0.0 else atan2(v.x, v.z), 0)
	var tw := kok.create_tween()
	tw.tween_method(func(q: float): kok.global_position = pj.gp(yer0.lerp(yer1, q) + Vector3.UP * 0.5), 0.0, 1.0, 0.22)
	tw.tween_interval(0.12)
	tw.tween_method(func(q: float):
		for e in kok.get_children():
			e.transparency = q, 0.0, 1.0, 0.25)
	tw.tween_callback(kok.queue_free)
