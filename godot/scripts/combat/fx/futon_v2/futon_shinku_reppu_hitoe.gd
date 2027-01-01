extends RefCounted
## Fūton: Shinkū Reppū: Hitoe v2 (Fūton rehberi kart 021, palet H). Oynanış eskisiyle birebir (FutonFXD.futon_shinku_reppu_hitoe):
## meşguliyet 0.95, menzil 26, geri sıçrayış (−d·10 + yukarı 5.5), 0.14 sn'de ağızdan küre (hız 44, ömür 1.2, yarıçap 0.7, hasar 0.8,
## savurma 3, sersemletme 1.3), 0.6 sn'de "cast" hareketi + 0.07 aralıkla üç delen hilal (hız 46, ömür 0.75, yarıçap 1.3, hasar 0.5,
## savurma 6, kanama 2).
## Görsel: plan/blender/futon/v2/futon_shinku_reppu_hitoe.py → data/fx_futon_shinku_reppu_hitoe.bin. Küre dolgu değil: önde çapraz
## basınç yayları + ters dönen kesik halkalar + ortada kırılma; çarpınca önce içe çöken kıvrımlar, sonra yassı basınç çanağı.
## Hilaller dikey ince düzlem, ardında dar yelpaze çizgileri; isabette tek ince kesik. Erken çarpışmada iz son noktada kalıp söner.

const ID := "futon_shinku_reppu_hitoe"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/futon_v2/yardim_f21.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 0.95)
	var tt = pj.tg(c, t, 26.0)
	var d: Vector3 = pj._face(c, tt)
	var cw = weakref(c)
	var tw = weakref(tt) if tt else null
	if c is CharacterBody3D:
		c.velocity = -d * 10.0 + Vector3.UP * 5.5   # geri sıçrayış
	_sicra(v, pj.gp(c.global_position), d)
	Sfx.play("wind", c.global_position, 1.3)
	pj.after(0.14, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var x = tw.get_ref() if tw else null
		var from: Vector3 = pj._mouth_pos(cc) + cc.face_dir() * 0.5
		var kok := _kure(v, O.kamera_uzak(from))
		var pr = pj.shot(cc, from, pj.aim_at(cc, x, from), 44.0, kok, pj.inf(cc, ID, 0.8, {"knock": 3.0, "kind": "heavy", "element": "fuuton", "stun": 1.3, "hitstop": 0.05}), null, false, 1.2, func(p, h):
			_cok(v, kok, p, h))
		pr.radius = 0.7
		var yas := [0.0, 0.0]
		pr.on_tick = func(p, dt: float) -> void:
			_kure_tik(p, kok, yas, dt)
		Sfx.play("whoosh", from, 0.7, 0.7))   # tok puf
	pj.after(0.6, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var x = tw.get_ref() if tw else null
		var from: Vector3 = pj._mouth_pos(cc)
		var dd: Vector3 = pj.aim_at(cc, x, from)
		pj.anim(cc, "cast", 1.6)
		for k in 3:
			pj.after(k * 0.07, func():
				var c2 = cw.get_ref()
				if c2 == null or not pj.live(c2):
					return
				var kok := _hilal(v, k)
				var pr = pj.shot(c2, from, dd, 46.0, kok, pj.inf(c2, ID, 0.5, {"knock": 6.0, "kind": "heavy", "element": "fuuton", "bleed": 2.0}), null, true, 0.75)
				pr.radius = 1.3
				var yas := [0.0, 0.0]
				pr.on_tick = func(p, dt: float) -> void:
					_hilal_tik(p, kok, yas, dt, k)
				pr.on_hit = func(at: Vector3, h: Node3D) -> void:
					_kesik(v, kok, at, h, dd)
				Sfx.play("whoosh", from, 1.7 + 0.15 * k, 0.45))   # tiz kesikler
		Sfx.play("wind", from, 0.9))


## Sıçrayış: ayak altından geriye savrulan alçak akım yayları + zemin tozu + çim geri yatar
static func _sicra(v: Dictionary, g: Vector3, d: Vector3) -> void:
	var n := Node3D.new()
	O.sahne().add_child(n)
	n.global_transform = Transform3D(Y.taban(d), g + Vector3.UP * 0.05)
	var m := Y.serit(v, "tekme", "H", {"akis": 7.0, "bosluk": 0.35})
	n.add_child(m)
	Y.oynat(n, [m], 0.12, 0.08, 0.3)
	Y.toz(g + Vector3.UP * 0.15, 10, 0.4, (-d + Vector3.UP * 0.6).normalized(), 35.0, 2.0, 5.0, 0.9)
	Y.yer_tepki(g, 1.4, -d, 1.0, 1.0)


## Küre (-Z ileri): önde çapraz basınç yayları, iki eğik kesik halka (ters döner), arkada akım çizgileri, ortada kırılma
static func _kure(v: Dictionary, uzak: float) -> Node3D:
	var kok := Node3D.new()
	var g := Node3D.new()
	g.name = "g"
	g.scale = Vector3.ONE * 0.9
	kok.add_child(g)
	g.add_child(Y.serit(v, "on_yay", "H", {"akis": 3.0, "bosluk": 0.0}))
	for h in 2:
		var tut := Node3D.new()
		tut.name = "h%d" % h
		tut.rotation.x = 0.5 if h == 0 else -0.5
		var m := Y.serit(v, "halka%d" % h, "H", {"akis": 9.0, "bosluk": 0.25})
		m.name = "m"
		tut.add_child(m)
		g.add_child(tut)
	if uzak < 40.0:
		var ky := Y.serit(v, "kuyruk", "H", {"akis": 10.0, "bosluk": 0.45, "salinim": 0.05})
		ky.name = "ky"
		g.add_child(ky)
	if uzak < 25.0:
		var mc := Y.mercek(1.5)
		mc.set_instance_shader_parameter("guc", 1.2)
		kok.add_child(mc)
	return kok


static func _kure_tik(p, kok: Node3D, yas: Array, dt: float) -> void:
	yas[0] += dt
	var g: Node3D = kok.get_node_or_null("g")
	if g == null:
		return
	# halkalar ters yönde döner (13° / kare: 60 kare/sn'de geri dönüyor gibi görünmez)
	var h0: Node3D = g.get_node_or_null("h0/m")
	var h1: Node3D = g.get_node_or_null("h1/m")
	if h0:
		h0.rotation.y += 14.0 * dt
	if h1:
		h1.rotation.y -= 11.0 * dt
	# ağızdan çıkış: ilk 0.06 sn'de basınç yayı sıkışıp açılır
	var u := clampf(yas[0] / 0.06, 0.0, 1.0)
	g.scale = Vector3(0.9, 0.9, 0.9 * (1.6 - 0.6 * u))
	yas[1] += dt
	if yas[1] > 0.08:
		yas[1] = 0.0
		Y.yer_tepki(p.global_position, 1.0, -p.global_basis.z, 1.6, 0.7)


## Çarpma: iz son noktada kalıp söner; önce içe çöken kıvrımlar (0-0.15), sonra yassı basınç çanağı (sersemletme okunur)
static func _cok(v: Dictionary, kok: Node3D, at: Vector3, h: Node3D) -> void:
	var g: Node3D = kok.get_node_or_null("g")
	var ileri: Vector3 = -kok.global_basis.z
	if g:
		Y.birak(g, 0.12)
	var yer := FutonLib.floor_at(at)
	var yerde := at.y - yer.y < 1.2
	var n := Vector3.UP if yerde else -ileri
	var ic := Node3D.new()
	O.sahne().add_child(ic)
	ic.global_transform = Transform3D(Y.taban(ileri), at)
	var im := Y.serit(v, "ice", "H", {"akis": -10.0, "bosluk": 0.2})
	ic.add_child(im)
	Y.oynat(ic, [im], 0.08, 0.04, 0.06, func(x: float):
		ic.scale = Vector3.ONE * lerpf(1.1, 0.35, x))
	var mc := Y.mercek(2.4)
	O.sahne().add_child(mc)
	mc.global_position = at
	O.surec(mc, 0.45, func(x: float):
		mc.set_instance_shader_parameter("guc", 2.2 * sin(clampf(x / 0.45, 0.0, 1.0) * PI))
		mc.scale = Vector3.ONE * (0.4 + 1.4 * x / 0.45))
	var ca := Node3D.new()
	O.sahne().add_child(ca)
	ca.global_transform = Transform3D(Y.normal_taban(n, ileri), at + n * 0.1)
	ca.scale = Vector3.ONE * 0.01
	var cm := Y.serit(v, "canak", "H", {"akis": 8.0, "bosluk": 0.15})
	ca.add_child(cm)
	cm.set_instance_shader_parameter("yuru", 0.0)
	O.surec(ca, 0.6, func(x: float):
		if x < 0.15:
			return
		var u := (x - 0.15) / 0.45
		ca.scale = Vector3.ONE * (0.3 + 1.3 * (1.0 - pow(1.0 - u, 3.0)))
		cm.set_instance_shader_parameter("yuru", 2.0 * clampf(u * 4.0, 0.0, 1.0))
		cm.set_instance_shader_parameter("sonum", clampf((u - 0.35) / 0.65, 0.0, 1.0)))
	if yerde:
		Y.yer_tepki(yer, 3.0, Vector3.ZERO, 2.0, 1.2)
		ca.get_tree().create_timer(0.15).timeout.connect(func():
			Y.toz(yer + Vector3.UP * 0.2, 14, 0.6, Vector3.UP, 80.0, 2.0, 6.0, 1.0))
	Sfx.play("whoosh", at, 0.55, 0.7)


## Dikey hilal (-Z ileri) + ardında dar yelpaze çizgileri; her biri biraz farklı boy ve eğim
static func _hilal(v: Dictionary, k: int) -> Node3D:
	var kok := Node3D.new()
	var g := Node3D.new()
	g.name = "g"
	g.scale = Vector3.ONE * (2.4 + k * 0.4) / 2.45
	g.rotation.z = [0.0, 0.16, -0.12][k]
	kok.add_child(g)
	var hm := Y.serit(v, "hilal", "B", {"akis": 6.0, "bosluk": 0.0})
	g.add_child(hm)
	var ym := Y.serit(v, "yelpaze", "B", {"akis": 14.0, "bosluk": 0.5})
	ym.name = "y"
	g.add_child(ym)
	for m in [hm, ym]:
		m.set_instance_shader_parameter("yuru", 0.0)
	return kok


static func _hilal_tik(p, kok: Node3D, yas: Array, dt: float, k: int) -> void:
	yas[0] += dt
	var g: Node3D = kok.get_node_or_null("g")
	if g == null:
		return
	# ilk 2-4 karede ön kenar belirir (kökten uca), yelpaze arkadan gelir
	for m in g.get_children():
		var ac: float = 0.05 if m.name != "y" else 0.12
		m.set_instance_shader_parameter("yuru", 2.0 * clampf(yas[0] / ac, 0.0, 1.0))
	yas[1] += dt
	if yas[1] > 0.07 and k == 0:
		yas[1] = 0.0
		var pos: Vector3 = p.global_position
		if Y.yer_tepki(pos, 1.3, -p.global_basis.z, 1.6, 0.9) and randf() < 0.5:
			Y.toz(FutonLib.floor_at(pos) + Vector3.UP * 0.1, 4, 0.5, Vector3.UP + p.global_basis.x * (randf() - 0.5), 40.0, 1.5, 4.0, 0.7)


## Hilal isabeti / sonu: isabette hedefte tek ince kesik; ömür sonunda ya da duvarda hilal yerinde hızla söner
static func _kesik(v: Dictionary, kok: Node3D, at: Vector3, h: Node3D, dd: Vector3) -> void:
	if h != null and is_instance_valid(h):
		var n := Node3D.new()
		O.sahne().add_child(n)
		n.global_transform = Transform3D(Y.taban(dd).rotated(dd.normalized(), randf_range(-1.2, 1.2)), at + Vector3.UP * 0.9)
		n.scale = Vector3.ONE * 0.45
		var m := Y.serit(v, "hilal", "B", {"akis": 10.0, "bosluk": 0.0})
		n.add_child(m)
		Y.oynat(n, [m], 0.03, 0.05, 0.14)
		return
	var g: Node3D = kok.get_node_or_null("g")
	if g:
		Y.birak(g, 0.12)
