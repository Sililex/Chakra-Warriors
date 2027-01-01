extends RefCounted
## Fūton grup 2 (Storm tarzı). Görünen her şey Blender'dan: plan/blender/futon/grup_b.py.
## Hasar, hız, menzil, savurma eski kayıttaki (FutonFXA / FutonFXD) değerlerle; yalnız görünüş yeni.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")


static func _yatay(d: Vector3) -> Vector3:
	var y := Vector3(d.x, 0.0, d.z)
	return y.normalized() if y.length() > 0.05 else Vector3.FORWARD


# ================================================================ Fūton: Shinkū Gyoku — körük nefesi, dört sıkışmış hava mermisi
static func fuuton_shinkuu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "fuuton_shinkuu"
	var m = Jutsu._mult(c) * Jutsu._elem_bonus(c, "fuuton")
	for i in 4:
		pj.get_tree().create_timer(i * 0.12).timeout.connect(func():
			if not is_instance_valid(c):
				return
			Sfx.play("wind", c.global_position, 1.6, 0.6)
			var pr = Projectile.new()
			pr.shooter = c
			pr.vel = Jutsu._aim(c, t).rotated(Vector3.UP, randf_range(-0.05, 0.05)) * 45.0
			pr.radius = 0.5
			pr.info = {"dmg": 7.0 * m, "element": "fuuton", "knock": 4.0, "kind": "light", "hitstop": 0.02}
			pr.add_child(KA.kur(ID, "mermi", 1.0, {"omur": 3.0}))
			var vd: Vector3 = pr.vel.normalized()
			pr.on_hit = func(pos: Vector3, _tg: Node3D) -> void:
				KA.koy(pj, KA.kur(ID, "patla"), pos, vd)
			pj.get_tree().current_scene.add_child(pr)
			pr.global_position = Jutsu._mouth(c)
			KA.koy(pj, KA.kur(ID, "agiz"), Jutsu._mouth(c), vd))


# ================================================================ Fūton: Toppa — küt basınç duvarı, ardında üç ana akım
static func futon_toppa(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "futon_toppa"
	pj.busy(c, 0.9)
	var d = pj.fwd(c, t)
	var from = pj._mouth_pos(c)
	var yd := _yatay(d)
	Dangle.gust(from + d * 10.0, d * 28.0, 12.0, 0.7)
	var g := pj.gp(c.global_position)
	KA.koy(pj, KA.kur(ID, "akim"), g, yd)
	KA.iz(pj, ID, pj.gp(c.global_position + yd * 9.0), Vector2(18.0, 18.0) * VFX.yog, 10.0, yd)
	pj.after(0.22, func():
		KA.koy(pj, KA.kur(ID, "uc"), pj.gp(from + d * 20.0), yd))
	Combat.hit_zone(c, c.global_position, d, 20.0, 28.0, 4.0, pj.inf(c, ID, 1.0, {"knock": 26.0, "launch": 5.0, "kind": "heavy", "element": "fuuton", "dir": d}))
	pj.shake(0.6)
	Sfx.play("wind", c.global_position, 0.6)


# ================================================================ Fūton: Reppūshō — el çırpışından kat kat basınç dilimleri
static func futon_reppusho(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "futon_reppusho"
	pj.busy(c, 0.5)
	pj.anim(c, "push", 1.6)
	var tt = pj.tg(c, t, 24.0)
	var from = pj.hand_pos(c, true)
	KA.koy(pj, KA.kur(ID, "cirp"), from, c.face_dir())
	pj.after(0.16, func():
		if not pj.live(c):
			return
		var info = {"knock": 8.0 * 1.3, "kind": "heavy", "element": "fuuton", "hitstop": 0.05}
		info.merge({"knock": 18.0, "launch": 4.0}, true)
		var ad = pj.aim_at(c, tt, from)
		var core = KA.kur(ID, "mermi", 1.0, {"omur": 2.0})
		var pr = pj.shot(c, from, ad, 30.0, core, pj.inf(c, ID, 0.8, info), null, false, 1.6, func(p, _h):
			KA.koy(pj, KA.kur(ID, "acil"), p, ad)
			pj.shake(0.35))
		pr.radius = 0.35 + 1.3 * 0.4)
	Sfx.play("wind", c.global_position, 1.3)


# ================================================================ Fūton: Kazekiri — tek uzun ince yatay kesik
static func futon_kazekiri_no_jutsu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "futon_kazekiri_no_jutsu"
	pj.busy(c, 0.45)
	pj.anim(c, "slash_b", 1.6)
	var tt = pj.tg(c, t, 26.0)
	var from = c.global_position + Vector3.UP * 1.25 + c.face_dir() * 0.7
	KA.koy(pj, KA.kur(ID, "savur"), c.global_position + Vector3.UP * 1.25, c.face_dir())
	pj.after(0.12, func():
		if not pj.live(c):
			return
		var ad = pj.aim_at(c, tt, from)
		Dangle.gust(from + ad * 12.0, ad * 28.0, 14.4, 0.7)
		var blade = KA.kur(ID, "bicak", 1.0, {"omur": 1.2})
		var pr = pj.shot(c, from, ad, 42.0, blade, pj.inf(c, ID, 0.7, {"knock": 5.0, "kind": "heavy", "element": "fuuton", "bleed": 3.0}), null, true, 0.9, func(p, _h):
			KA.koy(pj, KA.kur(ID, "yarik"), p, ad))
		pr.radius = 1.0)
	Sfx.play("wind", from, 1.8, 0.6)


# ================================================================ Fūton: Renkūdan — çekilen hava düğümlenir, düğüm top çarpınca üç kırbaca çözülür
static func futon_renkudan(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "futon_renkudan"
	pj.busy(c, 0.9)
	var tt = pj.tg(c, t, 30.0)
	var mo = pj._mouth_pos(c)
	KA.koy(pj, KA.kur(ID, "cek"), mo, c.face_dir())
	pj.after(0.4, func():
		if not pj.live(c):
			return
		var ball = KA.kur(ID, "top", 1.0, {"omur": 2.0})
		var from = pj._mouth_pos(c)
		var ad = pj.aim_at(c, tt, from)
		var pr = pj.shot(c, from, ad, 30.0, ball, pj.inf(c, ID, 1.0, {"knock": 18.0, "launch": 4.0, "kind": "heavy", "element": "fuuton"}), tt, false, 1.6, func(p, _h):
			var g := pj.gp(p)
			var yer: bool = p.y - g.y < 2.5
			KA.koy(pj, KA.kur(ID, "coz"), g if yer else p - Vector3.UP * 0.3, _yatay(ad))
			if yer:
				KA.koy(pj, KA.kur(ID, "yer"), g, _yatay(ad))
			pj.hit(c, p, 5.0, pj.inf(c, ID, 0.5, {"knock": 14.0, "launch": 3.0, "kind": "heavy", "element": "fuuton"}))
			pj.shake(0.6))
		pr.radius = 1.4
		pr.homing_turn = 2.0)
	Sfx.play("wind", c.global_position, 0.8)
