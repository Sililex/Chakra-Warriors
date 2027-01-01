extends RefCounted
## Fūton: Atsugai v2 (Fūton rehberi kart 015, palet H): dev, içi boş görünen hava basıncı küresi.
## Oynanış eskisiyle birebir (futon_g4.futon_atsugai): meşguliyet 1.2, hedef 24 m; nokta = hedefin (yoksa 10 m önün) zemini + 1.5 m;
## 0.3 sn'de ağızdan akım (saç-kumaş savruluşu yol ortasında, 28 güç, max(L*0.6, 2.8) m, 0.7 sn), 1.0 sn boyunca her 0.2 sn
## 5 m vuruş (hasar 0.4, savurma 8, kaldırma 3, ağır), sarsıntı 0.9; 1.5 sn'de patlama: yerde "çatlak" zemin (4 m, 8 sn), sarsıntı 1.2.
## Görsel: plan/blender/futon/v2/futon_atsugai.py → data/fx_futon_atsugai.bin. Ağız önünde küçük dairesel kırılmalar üst üste
## (hazırlık), dar akım hedefe uzanır, orada 5 m'lik içi boş kabuk kabarır (ön yüz arkayı hafif sıkıştırır, merkezden hedef seçilir),
## alt kenar tozu öne sürer; patlamada kabuk basıklaşır ve yerden kalın şok halkası dışa açılır.

const ID := "futon_atsugai"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/futon_v2/f11_20_yer.gd")


static func _yatay(d: Vector3) -> Vector3:
	var y := Vector3(d.x, 0.0, d.z)
	return y.normalized() if y.length() > 0.05 else Vector3.FORWARD


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 1.2)
	var tt = pj.tg(c, t, 24.0)
	var at: Vector3 = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 10.0) + Vector3.UP * 1.5
	var h := {"c": c}   # gecikmeli işlerde düğüm doğrudan yakalanmaz
	_hazirlik(pj, h)
	pj.after(0.3, func():
		var cc = Y.al(h, "c")
		if cc == null or not pj.live(cc):
			return
		var mo: Vector3 = pj._mouth_pos(cc)
		var dir := (at - mo).normalized()
		var L := mo.distance_to(at)
		Dangle.gust(mo + dir * L * 0.5, dir * 28.0, maxf(L * 0.6, 2.8), 0.7)
		var kh := {"k": _nefes_ve_kabuk(v, mo, at, dir, L)}
		pj.after(1.2, func():
			var g: Vector3 = pj.gp(at)
			_patla(v, at, g, _yatay(dir), Y.al(kh, "k"))
			GroundFX.add(g, "cracked", 4.0, 8.0)
			pj.shake(1.2))
		pj.every(1.0, 0.2, func(_i, _k):
			var c2 = Y.al(h, "c")
			if c2 == null:
				return
			pj.hit(c2, at, 5.0, pj.inf(c, ID, 0.4, {"knock": 8.0, "launch": 3.0, "kind": "heavy", "element": "fuuton"})), Callable())
		pj.shake(0.9))
	Sfx.play("wind", c.global_position, 0.4)


## Hazırlık (0-0.3 sn): ağzın önünde üç küçük dairesel kırılma üst üste biner
static func _hazirlik(pj, h: Dictionary) -> void:
	for k in 3:
		pj.after(k * 0.08, func():
			var c = Y.al(h, "c")
			if c and pj.live(c):
				Y.mercek(pj._mouth_pos(c) + c.face_dir() * (0.4 + 0.15 * k), 0.5 + 0.2 * k, 0.22, 1.0 + 0.3 * k))


## Akım (0.15 sn'de hedefe uzanır, 0.6 sn'de söner) + hedefte kabaran kabuk (1.2 sn); kabuk düğümünü döndürür
static func _nefes_ve_kabuk(v: Dictionary, mo: Vector3, at: Vector3, dir: Vector3, L: float) -> Node3D:
	Sfx.play("wind", mo, 0.55, 0.8)   # kalın hava sıkışması
	if v.is_empty():
		return null
	var nk := Node3D.new()
	O.sahne().add_child(nk)
	nk.global_position = mo
	Y.yonle(nk, dir)
	var n := O.mi(v, "nefes", O.akim("H"), {"yuru": 0.0, "akis": 11.0, "bosluk": 0.35})
	n.scale = Vector3(1, 1, maxf(1.0, L - 4.0))
	nk.add_child(n)
	O.surec(nk, 0.7, func(x: float):
		n.set_instance_shader_parameter("yuru", minf(2.0, x / 0.15 * 1.05))
		n.set_instance_shader_parameter("sonum", clampf((x - 0.4) / 0.3, 0.0, 1.0)))
	# kabuk: hedefte, akımın geldiği yöne kabarık ön yüz; vuruş alanı 5 m * √yoğurma
	var R := 5.0 * sqrt(maxf(1.0, VFX.yog))
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at
	Y.yonle(kok, _yatay(dir))
	var kb := O.mi(v, "kabuk", O.akim("H"), {"yuru": 0.0, "akis": 3.0, "bosluk": 0.25, "salinim": 0.05})
	kok.add_child(kb)
	var mer := MeshInstance3D.new()
	if O.kamera_uzak(at) < 60.0:   # ön yüz arkayı hafif sıkıştırır (yalnız kırılma, renk yok)
		var q := QuadMesh.new()
		q.size = Vector2.ONE * R * 1.6
		mer.mesh = q
		mer.material_override = O.kirilma_mat()
		mer.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		kok.add_child(mer)
		mer.position = Vector3(0, 0, -R * 0.4)
	var yas := [0.0]
	O.surec(kok, 1.45, func(x: float):
		var u := clampf((x - 0.08) / 0.5, 0.0, 1.0)
		var e := 1.0 - pow(1.0 - u, 2.5)
		var nf := 1.0 + 0.03 * sin(x * 17.0)
		kb.scale = Vector3(R * e * nf, R * e / nf, R * e * nf)
		kb.set_instance_shader_parameter("yuru", minf(2.0, u * 4.0))
		if mer.mesh:
			mer.set_instance_shader_parameter("guc", 0.9 * e)
		yas[0] += 1.0 / 60.0
		if x > 0.15 and yas[0] > 0.2:   # alt kenar tozu öne sürer
			yas[0] = 0.0
			Y.tepki(at - Vector3.UP * 1.4 + _yatay(dir) * R * 0.6 * e, _yatay(dir), R * 0.5, 0.45, 2.6))
	return kok


## Patlama (1.5 sn): kabuk 0.1 sn'de basıklaşıp söner, yerden kalın şok halkası dışa açılır, geniş toz
static func _patla(v: Dictionary, at: Vector3, g: Vector3, yd: Vector3, kabuk: Node3D) -> void:
	Sfx.play("boom", at, 0.7, 0.9)   # gümbürtü
	Sfx.play("wind", at, 0.45, 0.9)
	var R := 5.0 * sqrt(maxf(1.0, VFX.yog))
	Y.mercek(at, R * 1.4, 0.3, 1.8)
	Y.tepki(g + Vector3.UP * 0.3, yd, R, 1.0, 3.0)
	if is_instance_valid(kabuk):
		kabuk.queue_free()
	if v.is_empty():
		return
	var b := Node3D.new()
	O.sahne().add_child(b)
	b.global_position = at
	Y.yonle(b, yd)
	var kb := O.mi(v, "kabuk", O.akim("H"), {"akis": 5.0, "bosluk": 0.3})
	b.add_child(kb)
	O.surec(b, 0.35, func(x: float):
		var u := x / 0.35
		kb.scale = Vector3(R * (1.0 + 0.35 * u), R * (1.0 - 0.65 * u), R * (1.0 + 0.35 * u))
		kb.position = Vector3(0, -R * 0.4 * u, 0)
		kb.set_instance_shader_parameter("sonum", clampf(u * 1.3, 0.0, 1.0)))
	var s := Node3D.new()
	O.sahne().add_child(s)
	s.global_position = g + Vector3.UP * 0.25
	Y.yonle(s, yd)
	var sk := O.mi(v, "sok", O.akim("H"), {"akis": 6.0, "bosluk": 0.15, "yuru": 0.0})
	s.add_child(sk)
	O.surec(s, 0.6, func(x: float):
		var u := x / 0.6
		var e := 1.0 - pow(1.0 - u, 3.0)
		sk.scale = Vector3.ONE * R * (0.4 + 1.5 * e)
		sk.rotation.y = x * 0.6
		sk.set_instance_shader_parameter("yuru", minf(2.0, u * 10.0))
		sk.set_instance_shader_parameter("sonum", clampf((u - 0.35) / 0.65, 0.0, 1.0)))
