extends RefCounted
## Fūton grup 4 (oyunun tarzı, anime karesine bakılarak: refs/futon/<id>). Görünen her şey Blender'dan: plan/blender/futon/grup_d.py.
## Hasar, yavaşlatma, hedef kaybettirme eski kayıttaki (FutonFXA / FutonFXB) değerlerle; yalnız görünüş yeni.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")


static func _yatay(d: Vector3) -> Vector3:
	var y := Vector3(d.x, 0.0, d.z)
	return y.normalized() if y.length() > 0.05 else Vector3.FORWARD


# ================================================================ Fūton: Fūjin no Jutsu — ağızdan yere doğru gri toz akıntısı, hedefte görüşü kapatan toz bulutu
static func futon_fujin_no_jutsu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "futon_fujin_no_jutsu"
	pj.busy(c, 0.7)
	var d: Vector3 = pj.fwd(c, t)
	var at: Vector3 = c.global_position + d * 8.0
	var mo: Vector3 = pj._mouth_pos(c)
	Dangle.gust(mo + d * 5.0, d * 28.0, 6.0, 0.7)
	KA.koy(pj, KA.kur(ID, "akim"), mo, _yatay(d))
	pj.after(0.3, func():
		KA.koy(pj, KA.kur(ID, "bulut", 1.0, {"omur": 4.0, "sonme": 0.4}), pj.gp(at), _yatay(d)))
	pj.every(4.0, 0.5, func(_i, _k):
		for e in pj.enemies_near(c, at, 8.0):
			pj.st(e, "slow", 1.0)
			if e.has_method("lose_target"):
				e.lose_target(1.5), Callable())
	Sfx.play("wind", c.global_position, 0.8)


# ================================================================ Fūsajin no Jutsu — atanın çevresinde dönen toz hortumu, içindekiler görüşünü kaybeder
static func fusajin_no_jutsu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "fusajin_no_jutsu"
	pj.busy(c, 0.5)
	var at := pj.gp(c.global_position)
	KA.koy(pj, KA.kur(ID, "girdap", 1.0, {"omur": 4.0, "sonme": 0.4, "dogus": 0.2}), at, Vector3.FORWARD)
	KA.koy(pj, KA.kur(ID, "obek", 1.0, {"omur": 4.0, "sonme": 0.4, "dogus": 0.3}), at, Vector3.FORWARD)
	KA.koy(pj, KA.kur(ID, "toz"), at, Vector3.FORWARD)
	pj.every(4.0, 0.25, func(_i, _k):
		for e in pj.enemies_near(c, at, 7.0):
			if pj.live(e):
				if e.has_method("lose_target"):
					e.lose_target(1.0)
				if e.has_method("apply_status"):
					e.apply_status("slow", 0.6), Callable())
	Sfx.play("wind", at, 0.7)


# ================================================================ Fūton: Atsugai — ağızdan sıkışık akım, hedefte toplanan basınç, dev kubbe patlaması
static func futon_atsugai(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "futon_atsugai"
	pj.busy(c, 1.2)
	var tt = pj.tg(c, t, 24.0)
	var at: Vector3 = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 10.0) + Vector3.UP * 1.5
	pj.after(0.3, func():
		if not pj.live(c):
			return
		var mo: Vector3 = pj._mouth_pos(c)
		var dir := (at - mo).normalized()
		var L := mo.distance_to(at)
		Dangle.gust(mo + dir * L * 0.5, dir * 28.0, maxf(L * 0.6, 2.8), 0.7)
		var n = KA.kur(ID, "nefes")
		KA.koy(pj, n, mo, dir)
		n.scale.z *= L   # parça +Y 0..1 m: boyu uzaklığa
		KA.koy(pj, KA.kur(ID, "topla"), at, _yatay(dir))
		pj.after(1.2, func():
			var g := pj.gp(at)
			KA.koy(pj, KA.kur(ID, "kubbe"), at, _yatay(dir))
			KA.koy(pj, KA.kur(ID, "kaya"), at, _yatay(dir))
			KA.koy(pj, KA.kur(ID, "toz"), g, _yatay(dir))
			GroundFX.add(g, "cracked", 4.0, 8.0)
			pj.shake(1.2))
		pj.every(1.0, 0.2, func(_i, _k):
			pj.hit(c, at, 5.0, pj.inf(c, ID, 0.4, {"knock": 8.0, "launch": 3.0, "kind": "heavy", "element": "fuuton"})), Callable())
		pj.shake(0.9))
	Sfx.play("wind", c.global_position, 0.4)


# ================================================================ Wind Release: Air Bullets — ağızdan art arda üç halkalı hava küresi
static func wind_release_air_bullets(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "wind_release_air_bullets"
	pj.busy(c, 0.9)
	var tt = pj.tg(c, t, 26.0)
	for k in 3:
		pj.after(0.08 + k * 0.18, func():
			if not pj.live(c):
				return
			var from: Vector3 = pj._mouth_pos(c)
			var ad: Vector3 = pj.aim_at(c, tt, from)
			var holder := Node3D.new()
			var m = KA.kur(ID, "mermi")
			holder.add_child(m)
			m.basis = Basis.looking_at(ad, Vector3.UP if absf(ad.y) < 0.98 else Vector3.RIGHT)
			var pr = pj.shot(c, from, ad, 30.0, holder, pj.inf(c, ID, 0.5, {"knock": 16.0, "kind": "heavy", "element": "fuuton", "hitstop": 0.05}), null, false, 1.6, func(p, _h):
				KA.koy(pj, KA.kur(ID, "patla"), p, ad))
			pr.radius = 0.75)
	Sfx.play("wind", c.global_position, 1.0)
