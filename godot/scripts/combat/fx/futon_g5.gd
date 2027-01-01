extends RefCounted
## Fūton grup 5 (oyunun tarzı, anime karesine bakılarak: refs/futon/<id>). Görünen her şey Blender'dan: plan/blender/futon/grup_e.py.
## Yelpazeli teknikler oyundaki Temari yelpazesi modelini tutar (kullanıcı kuralı: silahın oyunda modeli varsa o).
## Hasar, savurma, saptırma eski kayıttaki (FutonFXA / FutonFXB) değerlerle; yalnız görünüş yeni.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")
const FANS := ["temari_ogi", "temari_ogi_1", "temari_ogi_2", "temari_ogi_3", "yelpaze", "bashosen", "gunbai"]


static func _yatay(d: Vector3) -> Vector3:
	var y := Vector3(d.x, 0.0, d.z)
	return y.normalized() if y.length() > 0.05 else Vector3.FORWARD


static func _yelpaze(pj: PathJutsu, c: Node3D, id: String, sn: float) -> void:   # elde yelpaze yoksa oyundaki Temari yelpazesi
	if FANS.has(pj._held_or(c, "")):
		return
	var m = c.get("model")
	if m != null and m.has_method("hold_temp"):
		m.hold_temp(id, sn, "Right")


# ================================================================ Fūton: Senpūken — yumruğu saran mavi burgu, çarpınca açılan taç
static func futon_senpuken(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "futon_senpuken"
	var tt = pj.tg(c, t, 6.0)
	var ba = pj.bone_attach(c, "RightHand")
	if ba:
		var b = KA.kur(ID, "burgu", 0.8, {"omur": 0.85, "sonme": 0.1, "dogus": 0.15})
		b.rotation_degrees = Vector3(-90, 0, 0)
		ba.add_child(b)
		pj.free_after(0.9, ba)
	pj._jump_at(c, tt, 0.0, 12.0 if tt else 3.0)
	pj.busy(c, 0.6)
	pj.after(0.25, func():
		if not pj.live(c):
			return
		pj.anim(c, "cross", 1.6)
		var d = c.face_dir()
		var at = c.global_position + Vector3.UP * 1.2 + d * 1.3
		Dangle.gust(at + d * 3.0, d * 28.0, 3.6, 0.7)
		var hs = pj.hit(c, at, 2.0, pj.inf(c, ID, 1.4, {"knock": 20.0, "launch": 5.0, "kind": "heavy", "element": "fuuton"}))
		KA.koy(pj, KA.kur(ID, "patla"), (hs[0].global_position + Vector3.UP * 1.0) if not hs.is_empty() else at, d)
		if not hs.is_empty():
			pj.shake(0.72)
		pj.shake(0.62)
		Sfx.play("wind", at, 1.3))


# ================================================================ Ressenpū — geniş toz savurması, dipte yuvarlanan toz öbekleri
static func ressenpu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "ressenpu"
	pj.busy(c, 1.0)
	var d = pj.fwd(c, t)
	var from = c.global_position + Vector3.UP * 1.0
	Dangle.gust(from + d * 10.0, d * 28.0, 12.0, 0.7)
	var g := pj.gp(c.global_position)
	KA.koy(pj, KA.kur(ID, "supur"), g, _yatay(d))
	KA.koy(pj, KA.kur(ID, "yuvarlan"), g, _yatay(d))
	Combat.hit_zone(c, c.global_position, d, 20.0, 30.0, 4.0, pj.inf(c, ID, 1.3, {"knock": 14.0, "launch": 10.0, "kind": "heavy", "element": "fuuton", "dir": d}))
	pj.shake(0.6)
	Sfx.play("wind", c.global_position, 0.5)


# ================================================================ Gufū Bōha — atanı saran dönen beyaz perde: yaklaşanı iter, mermiyi savurur
static func gufu_boha(pj: PathJutsu, c: Node3D, _t: Node3D) -> void:
	const ID := "gufu_boha"
	pj.busy(c, 0.5)
	var p = KA.kur(ID, "perde", 1.0, {"omur": 4.0, "sonme": 0.4, "dogus": 0.25})
	c.add_child(p)
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(4.0, 0.3, func(i, _k):
		var c_can: Node3D = VFX.canli(c_kutu)
		if not pj.live(c_can):
			return
		var at = pj.gp(c_can.global_position)
		for e in pj.enemies_near(c_can, at, 3.6):
			if pj.live(e):
				var v = (e.global_position - at)
				v.y = 0
				pj.hit(c_can, e.global_position + Vector3.UP, e.radius + 0.3, pj.inf(c_can, ID, 0.3, {"knock": 9.0, "kind": "light", "element": "fuuton", "dir": v.normalized()}))
		for pr in c_can.get_tree().get_nodes_in_group("projectiles"):
			if is_instance_valid(pr) and pr.get("shooter") != c_can and pr.global_position.distance_to(at + Vector3.UP) < 4.0:
				pr.vel = (pr.global_position - at).normalized() * pr.vel.length()
				KA.koy(pj, KA.kur(ID, "sapma"), pr.global_position, pr.vel), Callable())
	Sfx.play("wind", c.global_position, 0.8)


# ================================================================ Daikamaitachi — dev yelpaze savuruşu: 32 m kesici rüzgâr, uçan oraklar, yerde yarıklar
static func daikamaitachi_no_jutsu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "daikamaitachi_no_jutsu"
	pj.busy(c, 1.1)
	pj.anim(c, "slash_c", 1.0)
	_yelpaze(pj, c, "temari_ogi_3", 1.3)
	var d = pj.fwd(c, t)
	pj.after(0.2, func():
		if not pj.live(c):
			return
		var o = c.global_position + Vector3.UP * 1.4
		var yd := _yatay(d)
		var side := yd.cross(Vector3.UP)
		Dangle.gust(o + d * 15.0, d * 28.0, 20.0, 0.7)
		KA.koy(pj, KA.kur(ID, "savur"), pj.gp(c.global_position), yd)
		for k in 12:
			pj.after(k * 0.04, func():
				var q: Vector3 = c.global_position + yd * (3.0 + k * 2.0) + side * randf_range(-6.0, 6.0) + Vector3.UP * randf_range(0.6, 3.5)
				var b = KA.kur(ID, "bicak", 1.0, {"omur": 0.6, "sonme": 0.15})
				KA.koy(pj, b, q, yd)
				b.rotate_object_local(Vector3.FORWARD, randf_range(-0.8, 0.8))
				b.create_tween().tween_property(b, "global_position", q + yd * 8.0, 0.6)
				KA.koy(pj, KA.kur(ID, "yarik", 1.0, {"omur": 5.0, "sonme": 1.0}), pj.gp(q), yd)
				GroundFX.add(pj.gp(q), "cracked", 1.2, 5.0))
		Combat.hit_zone(c, c.global_position, d, 32.0, 40.0, 6.0, pj.inf(c, ID, 2.0, {"knock": 26.0, "launch": 6.0, "kind": "heavy", "element": "fuuton", "bleed": 5.0, "dir": d}))
		pj.shake(1.0))
	Sfx.play("wind", c.global_position, 0.4)


# ================================================================ Kyodai Sensu: Sanban Boshi — yelpaze üç kez savrulur, her savuruşta bir ay daha açık, üçüncüde hortum
static func kyodai_sensu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "kyodai_sensu"
	pj.busy(c, 1.6)
	var d = pj.fwd(c, t)
	var tut: bool = not FANS.has(pj._held_or(c, ""))
	for k in 3:
		pj.after(0.25 + k * 0.42, func():
			if not pj.live(c):
				return
			if tut:   # oyundaki Temari yelpazesi: k+1 ay açık
				_yelpaze(pj, c, "temari_ogi_%d" % (k + 1), 0.42 if k < 2 else 0.8)
			pj.anim(c, "slash_c" if k % 2 == 0 else "slash_b", 1.4)
			var s = 1.0 + k * 0.6
			var o = c.global_position + Vector3.UP * 1.3 + d * 0.8
			Dangle.gust(o + d * 7.0 * s, d * 28.0, maxf(14.0 * s * 0.6, 6.0 * s), 0.7)
			KA.koy(pj, KA.kur(ID, "gale", s), pj.gp(c.global_position + d * 0.8), _yatay(d))
			if k == 2:
				KA.koy(pj, KA.kur(ID, "firtina"), pj.gp(c.global_position + d * 12.0), _yatay(d))
			Combat.hit_zone(c, c.global_position, d, 14.0 * s, 25.0 + k * 10.0, 3.0 + k, pj.inf(c, ID, 0.4 + k * 0.25, {"knock": 8.0 + k * 6.0, "launch": 2.0 + k * 2.0, "kind": "heavy", "element": "fuuton", "dir": d}))
			pj.shake(0.3 + k * 0.2))
	Sfx.play("wind", c.global_position, 0.9)
