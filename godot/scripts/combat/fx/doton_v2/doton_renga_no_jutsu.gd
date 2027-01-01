extends RefCounted
## Doton: Renga no Jutsu v2 (Doton rehberi kart 018, palet S): antrenman için ayrı tuğla hedefler.
## Oynanış eskisiyle birebir (DotonFXA.renga_no_jutsu): meşguliyet 0.8, çömelme 1.5, hedef 24 m; önde yarık zemin (3.08);
## dört tuğla: 0.18 + k*0.12 sn'de (atan yaşıyorsa) yanda (k-1.5)*0.7 m, 0.8 m yüksekten, hız 26, ömür 1.4, hasar 0.4 (itme 6, ağır,
## doton), her çıkışta yarık zemin (1.54) + sarsıntı 0.2.
## Görsel: plan/blender/doton/v2/doton_renga_no_jutsu.py → data/fx_doton_renga_no_jutsu.bin.
##   hazırlık (form): el açılırken zeminde dört aralıklı dikdörtgen kesik kendini çizer
##   0.02 + k*0.12  : tuğla yuvasından sökülür, yatıktan dikleşir (her birinin yontuğu farklı, ön yüzü temiz); yerde koyu yuva kalır
##   uçuş           : yönü gerçek hızdan (ön yüz ileri), dönme yok; temasta küçük kıymık çentiği + yerel kir zerresi
## Tuğlalar ayrı hedef: görsel boy 0.62 (aralarında boşluk; tek duvar gibi birleşmez).

const ID := "doton_renga_no_jutsu"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const D := preload("res://scripts/combat/fx/doton_v2/d1724_ortak.gd")
const BOY := 0.62


## eski yarık zemin izi (DotonFXA, destan ölçeksiz, birebir)
static func _crack_zone(pos: Vector3, size: float, dur := 6.0) -> void:
	if size >= 1.5:
		GroundFX.add(pos, "cracked", size * 0.6, clampf(dur, 3.0, 5.0))


static func _yer(c: Node3D, k: int) -> Vector3:
	return c.global_position + c.face_dir() * 1.0 + c.face_dir().cross(Vector3.UP) * (k - 1.5) * 0.7 + Vector3.UP * 0.8


## Hazırlık: el açılırken dört dikdörtgen kesik kendini çizer (salınımdan 0.25 sn önce)
static func form(pj, c: Node3D, rt: float) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.after(maxf(0.0, rt - 0.25), func():
		if not pj.live(c):
			return
		for k in 4:
			var g: Vector3 = pj.gp(_yer(c, k))
			var kok := Node3D.new()
			O.sahne().add_child(kok)
			kok.global_position = g
			kok.basis = D.yaw_baz(c.face_dir()).rotated(Vector3.UP, randf_range(-0.08, 0.08))
			var m := D.yer_mi(v, "iz", D.yer_mat("S", g, 1.0), 1.5)
			m.scale = Vector3.ONE * BOY
			kok.add_child(m)
			var bas := k * 0.04
			var son := 0.25 + 0.18 + k * 0.12
			O.surec(kok, son + 0.25, func(x: float):
				m.set_instance_shader_parameter("sonum", 1.0 - D.ss(bas, bas + 0.18, x) + D.ss(son, son + 0.25, x))))


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 0.8)
	pj.anim(c, "crouch", 1.5)
	var tt = pj.tg(c, t, 24.0)
	var g0 = pj.gp(c.global_position + c.face_dir())
	_crack_zone(g0, 2.2 * 1.4, 6.0)
	var tas := O.tas("S")
	for k in 4:
		# yükseliş (fırlatmadan 0.16 sn önce): blok yuvasından sökülür, dikleşir
		pj.after(0.02 + k * 0.12, func():
			if not pj.live(c):
				return
			_sokul(pj, v, tas, c, k))
		pj.after(0.18 + k * 0.12, func():
			if not pj.live(c):
				return
			var from = c.global_position + c.face_dir() * 1.0 + c.face_dir().cross(Vector3.UP) * (k - 1.5) * 0.7 + Vector3.UP * 0.8
			_crack_zone(pj.gp(from), 2.2 * 0.7, 6.0)
			var root := Node3D.new()
			var b := O.mi(v, "tas_tugla_%d" % k, tas)
			b.scale = Vector3.ONE * BOY
			root.add_child(b)
			var pr = pj.shot(c, from, pj.aim_at(c, tt, from), 26.0, root, pj.inf(c, ID, 0.4, {"knock": 6.0, "kind": "heavy", "element": "doton"}), null, false, 1.4, func(p, _h):
				_temas(v, tas, p, root))
			var yas := [0.0]
			pr.on_tick = func(_p, dt: float) -> void:
				# uçuşta yalnız hafif yalpa (yön gerçek hızdan)
				yas[0] += dt
				b.rotation = Vector3(sin(yas[0] * 9.0 + k) * 0.05, 0.0, sin(yas[0] * 7.0 + k * 2.0) * 0.07)
			Sfx.play("block", from, 1.35 + k * 0.05, 0.35)
			pj.shake(0.2))
	Sfx.play("earth", c.global_position, 1.4)


## yuvadan sökülüş: yatık blok 0.16 sn'de dikleşerek 0.8 m'ye çıkar (sonra mermi aynı yerden çıkar); yerde koyu yuva + kısa toz
static func _sokul(pj, v: Dictionary, tas: Material, c: Node3D, k: int) -> void:
	var f0 := _yer(c, k)
	var g: Vector3 = pj.gp(f0)
	var uzak := O.kamera_uzak(g)
	var yon := D.yaw_baz(c.face_dir())
	var b := O.mi(v, "tas_tugla_%d" % k, tas)
	O.sahne().add_child(b)
	var yat := deg_to_rad(randf_range(-75.0, -60.0))
	O.surec(b, 0.16, func(x: float):
		var u := D.geri(0.0, 0.16, x, 1.2)
		b.global_position = g.lerp(f0, u) + Vector3.DOWN * 0.25 * (1.0 - u)
		b.global_basis = (yon * Basis(Vector3.RIGHT, yat * (1.0 - u))).scaled(Vector3.ONE * BOY)
		b.set_instance_shader_parameter("titre", 0.012 * (1.0 - u)))
	# kök: sığ koyu yuva (2.4 sn kalır, kesik kenarla silinir)
	var kk := Node3D.new()
	O.sahne().add_child(kk)
	kk.global_position = g
	kk.basis = yon
	var ym := D.yer_mi(v, "kok", D.yer_mat("S", g, 1.0), 1.5)
	ym.scale = Vector3.ONE * BOY
	kk.add_child(ym)
	O.surec(kk, 2.6, func(x: float):
		ym.set_instance_shader_parameter("sonum", 1.0 - D.ss(0.0, 0.08, x) + D.ss(2.2, 2.6, x)))
	D.toz(g + Vector3.UP * 0.1, 8, 0.35, Vector3.UP, 45.0, 1.5, 3.5, "S", 0.6, uzak)


## temas: küçük kıymık çentiği + yerel kir (dağılan kendi parçaları, ışık / duman yok)
static func _temas(v: Dictionary, tas: Material, p: Vector3, root: Node3D) -> void:
	var uzak := O.kamera_uzak(p)
	var geri := root.global_basis.z if is_instance_valid(root) else Vector3.UP
	if uzak < 45.0:
		for i in 4:
			var h := (geri * randf_range(1.5, 3.5) + Vector3(randf_range(-2, 2), randf_range(2.5, 5.0), randf_range(-2, 2)))
			D.parca(v, "tas_kiymik_%d" % (i % 3), tas, p + Vector3.UP * 0.2, h, randf_range(0.8, 1.2), 0.9)
	D.toz(p + Vector3.UP * 0.2, 12, 0.3, (geri + Vector3.UP).normalized(), 55.0, 2.0, 4.5, "S", 0.6, uzak)
	Sfx.play("block", p, 1.2, 0.6)
