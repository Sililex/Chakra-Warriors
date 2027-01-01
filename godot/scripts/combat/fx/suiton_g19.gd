extends RefCounted
## Suiton grup 19: Hato, Kōmu Kekkai, Kokuu, Amefuribari, Mizu Shibari. Görünen her şey Blender'dan
## (plan/blender/suiton/grup19.py; boya madde.py + shaders/suiton). Mekanik ve sayılar eski SuitonFXA / B / C ile aynı
## (kullanıcı 2026-12-22: "yalnız görüntü ve ses, ad ve mekanik aynı").

const KA = preload("res://scripts/combat/fx/katon_alev.gd")


static func _duz(v: Vector3) -> Vector3:
	v.y = 0.0
	return v.normalized() if v.length() > 0.01 else Vector3.FORWARD


# ================================================================ Hato
## Ağızdan dökülen su yerde dokuz dalga sırtı olarak 18 m ileri koşar; her sırt yolundakini havaya savurur
static func hato(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_hato"
	pj.busy(c, 1.0)
	var d = _duz(pj.fwd(c, t))
	KA.koy(pj, KA.kur(ID, "puskur"), pj._mouth_pos(c), d)
	for k in 9:
		pj.after(k * 0.06, func():
			var q = pj.gp(c.global_position + d * (2.0 + k * 2.0))
			KA.koy(pj, KA.kur(ID, "sirt", 0.8 + k * 0.05), q, d)
			if k % 3 == 0:
				SavasSuyu.bas(q, 1.5)
			pj.hit(c, q + Vector3.UP, 2.4, pj.inf(c, ID, 0.3, {"knock": 6.0, "launch": 9.0, "kind": "heavy", "element": "suiton"})))
	Sfx.play("water", c.global_position, 0.6)


# ================================================================ Kōmu Kekkai
## Önde 5 m'ye üflenen sis 7 sn perde olur: içindeki rakipler yavaşlar ve hedefini kaybeder
static func komu_kekkai(pj, c: Node3D, t: Node3D) -> void:
	const ID := "komu_kekkaijutsu"
	pj.busy(c, 0.7)
	var d = _duz(pj.fwd(c, t))
	var at = c.global_position + pj.fwd(c, t) * 5.0
	var g: Vector3 = pj.gp(at)
	KA.koy(pj, KA.kur(ID, "nefes"), pj._mouth_pos(c), d)
	pj.after(0.25, func():
		KA.koy(pj, KA.kur(ID, "yuvar"), g, d)
		KA.koy(pj, KA.kur(ID, "sis", 1.0, {"omur": 6.6, "sonme": 0.5}), g, d))
	pj.every(7.0, 0.25, func(_i, _k):
		for e in pj.enemies_near(c, at, 7.0):
			pj.st(e, "slow", 0.6)
			if e.has_method("lose_target"):
				e.lose_target(1.0), Callable())
	Sfx.play("genjutsu", at, 0.6)


# ================================================================ Kokuu
## Ağızdan göğe kara sıvı fışkırır, hedefin 8.5 m üstünde kara bulut olur; 60 kara damla yağar, yerde 8 sn yağlı kara göl (yavaşlatır)
static func kokuu(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_kokuu_no_jutsu"
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 22.0)
	var at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 10.0)
	KA.koy(pj, KA.kur(ID, "fiskir"), pj._mouth_pos(c), Vector3.FORWARD)
	KA.koy(pj, KA.kur(ID, "bulut", 1.0, {"omur": 2.0, "sonme": 0.4, "dogus": 0.3}), at + Vector3.UP * 8.5, Vector3.FORWARD)
	for k in 60:
		pj.after(0.4 + randf() * 1.2, func():
			var q = at + Vector3(randf_range(-6, 6), 8.0, randf_range(-6, 6))
			var g = pj.gp(q)
			var dr = KA.kur(ID, "damla")
			KA.koy(pj, dr, q, Vector3.FORWARD)
			var tw = dr.create_tween()
			tw.tween_property(dr, "global_position", g, 0.45).set_ease(Tween.EASE_IN)
			tw.tween_callback(func():
				KA.koy(pj, KA.kur(ID, "leke"), g, Vector3.FORWARD)
				dr.queue_free()))
	pj.after(1.0, func():
		var gol = KA.kur(ID, "gol", 1.0, {"omur": 7.4, "sonme": 0.6, "dogus": 0.8})
		KA.koy(pj, gol, at + Vector3.UP * 0.03, Vector3.FORWARD)
		pj.every(8.0, 0.15, func(i, _k):
			if i % 3 == 0:
				for e in pj.enemies_near(c, at, 6.0):
					pj.st(e, "slow", 1.0), Callable()))
	Sfx.play("water", at, 0.5)


# ================================================================ Amefuribari
## Elden göğe su fışkırır, hedefin üstünde kara bulut olur; 1.2 sn boyunca 50 sivri su iğnesi yağar (yarısı hedefin hemen üstüne)
static func amefuribari(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_amefuribari"
	pj.busy(c, 0.7)
	var tt = pj.tg(c, t, 26.0)
	var at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 10.0)
	KA.koy(pj, KA.kur(ID, "fiskir"), pj.hand_pos(c), Vector3.FORWARD)
	KA.koy(pj, KA.kur(ID, "bulut", 1.0, {"omur": 1.6, "sonme": 0.4, "dogus": 0.3}), at + Vector3.UP * 11.5, Vector3.FORWARD)
	for k in 50:
		pj.after(0.3 + randf() * 1.2, func():
			var r = 1.2 if k % 2 == 0 else 4.5   # yarısı hedefin hemen üstüne yoğunlaşır
			var base = tt.global_position if (tt != null and pj.live(tt) and k % 2 == 0) else at
			var q = Vector3(base.x, at.y, base.z) + Vector3(randf_range(-r, r), 11.0, randf_range(-r, r))
			var nd = KA.kur(ID, "igne", 1.4 if k % 5 == 0 else 1.0)
			pj.shot(c, q, (pj.gp(q) + Vector3.UP * 0.8 - q).normalized(), 40.0, nd, pj.inf(c, ID, 0.05, {"knock": 0.3, "kind": "light", "element": "suiton", "bleed": 1.0}), null, false, 0.4, func(p, _h):
				KA.koy(pj, KA.kur(ID, "saplan"), pj.gp(p), Vector3.FORWARD)))
	Sfx.play("water", at, 1.4)


# ================================================================ Mizu Shibari
## Elden kamçı gibi uzanan su rakibe sarılır: 3 sn bağlı kalır, yarım saniyede bir az hasar; sonunda su çözülüp dökülür
static func mizu_shibari(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_mizu_shibari"
	var tt = pj.tg(c, t, 16.0)
	pj.busy(c, 0.6)
	if tt == null:
		return
	var at = tt.global_position
	var bs = ClanJutsu.body_scale(tt)
	var h0: Vector3 = pj.hand_pos(c, true)
	var chest: Vector3 = at + Vector3.UP * tt.height * 0.55
	var sd = (chest - h0).cross(Vector3.UP).normalized()
	var mid = h0.lerp(chest, 0.5) + Vector3.UP * 1.6 + sd * 1.4
	var kamci = KA.kur(ID, "kamci", 1.0, {"yol": true})
	pj.get_tree().current_scene.add_child(kamci)
	kamci.global_position = Vector3.ZERO
	var kt = kamci.create_tween()
	var kamci_kutu := [kamci]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	kt.tween_method(func(k: float):   # kamçı elden çıkıp yay çizerek göğse uzanır, sonra elden kopup sarmala akar
		var kamci_can = VFX.canli(kamci_kutu)
		var u1 = clampf(k * 2.2, 0.02, 1.0)
		var u0 = clampf(k * 2.2 - 1.2, 0.0, u1 - 0.02)
		var o := PackedVector3Array()
		for s in 24:
			var u = lerpf(u1, u0, s / 23.0)
			o.append(h0.lerp(mid, u).lerp(mid.lerp(chest, u), u))
		if is_instance_valid(kamci_can):
			kamci_can.yol_ver(o), 0.0, 1.0, 0.38)
	kt.tween_callback(kamci.queue_free)
	var root := Node3D.new()
	tt.add_child(root)
	root.position = Vector3.ZERO
	var sar = KA.kur(ID, "sarmal", 1.0, {"boy": Vector3(bs, tt.height / 1.75, bs)})
	root.add_child(sar)
	root.scale = Vector3(1, 0.02, 1)
	var tw = root.create_tween()
	tw.tween_property(root, "scale", Vector3.ONE, 0.3).set_trans(Tween.TRANS_BACK)
	tw.tween_interval(2.7)
	tw.tween_callback(func():
		var p: Vector3 = root.global_position
		KA.koy(pj, KA.kur(ID, "cozul", bs), p + Vector3.UP * tt.height * 0.5, Vector3.FORWARD)
		KA.iz(pj, ID, pj.gp(p), Vector2(2.8, 2.8), 6.0)
		Sfx.play("water", p, 1.0))
	tw.tween_callback(root.queue_free)
	pj.st(tt, "bind", 3.0)
	var cw = weakref(c)
	var tw2 = weakref(tt)
	pj.every(3.0, 0.5, func(_i, _k):
		var cc = cw.get_ref()
		var x = tw2.get_ref()
		if cc != null and x != null and pj.live(x):
			x.take_hit(pj.inf(cc, ID, 0.12, {"knock": 0.0, "kind": "light", "element": "suiton"})), Callable())
	Sfx.play("water", at, 0.9)
