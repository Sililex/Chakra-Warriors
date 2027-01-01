extends RefCounted
## Nadeshiko-Ryū Kōha Senkai Giri v2 (Fūton rehberi kart 051): dönen tekmeden ayrılan yatay kesme halkası.
## Oynanış eskisiyle birebir (futon_fx_b.nadeshiko_senkai_giri): hedef 6 m, sıçrayış (3.0 yukarı, hedef varsa 8 ileri yoksa 2),
## meşguliyet 0.8, 0.2 sn sonra bel hizasında 3.8 m isabet (çarpan 1.3, savurma 10, fırlatma 9, ağır), rüzgâr yanan zemini büyütür (4.5 m),
## isabette sarsıntı 0.6, tekme sesi.
## Görsel: plan/blender/futon/v2/nadeshiko_senkai_giri.py → data/fx_nadeshiko_senkai_giri.bin.
## Hilal topuk izinden (arkadan) başlar, tekmenin dönüşüyle birlikte çevreyi tamamlar (0.3 sn; dönüşten önce bitmez), ayrılıp dünyada kalır,
## genişleyip kesik kenarla söner. Gerçek temasta hedefin çevresinde yukarı kıvrılan hava hedefi takip eder; temas yoksa hedefte bir şey yok.

const ID := "nadeshiko_senkai_giri"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var tt = pj.tg(c, t, 6.0)
	pj._jump_at(c, tt, 3.0, 8.0 if tt else 2.0)
	pj.busy(c, 0.8)
	if not v.is_empty():
		_halka(pj, c, v)
	Sfx.play("wind", c.global_position, 1.3, 0.5)
	pj.after(0.2, func():
		if not pj.live(c):
			return
		var at = c.global_position + Vector3.UP * 0.9
		GroundFX.wind(at, 4.5)   # rüzgâr yanan zemini büyütür (eski oyun etkisi)
		var hs = pj.hit(c, at, 3.8, pj.inf(c, ID, 1.3, {"knock": 10.0, "launch": 9.0, "kind": "heavy", "element": "fuuton"}))
		if not v.is_empty():
			_yer(at)
		if not hs.is_empty():
			if not v.is_empty():
				for h in hs:
					if is_instance_valid(h):
						_kivrim(v, h)
			pj.shake(0.6)
		Sfx.play("punch", at, 0.8))


## Halka: ilk 0.2 sn karakterle birlikte (sıçrayış), sonra dünyada kalır; açılış 0-0.3 sn, sönüş 0.3-0.62 sn
static func _halka(pj, c: Node3D, v: Dictionary) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	var fd: Vector3 = c.face_dir()
	fd.y = 0.0
	fd = fd.normalized() if fd.length() > 0.1 else Vector3.FORWARD
	var taban := Basis.looking_at(fd, Vector3.UP)
	kok.global_position = c.global_position + Vector3.UP * 0.9
	kok.global_basis = taban
	var uzak := O.kamera_uzak(kok.global_position)
	var B := O.akim("B")
	var h := O.mi(v, "halka", B, {"yuru": 0.0, "akis": 7.0, "bosluk": 0.18})
	kok.add_child(h)
	var ic: MeshInstance3D = null
	if uzak < 40.0:
		ic = O.mi(v, "ic", B, {"yuru": 0.0, "akis": -9.0, "bosluk": 0.4})
		kok.add_child(ic)
	var cw: WeakRef = weakref(c)
	O.surec(kok, 0.62, func(x: float):
		var cc = cw.get_ref()
		if x < 0.2 and cc != null and is_instance_valid(cc):
			kok.global_position = cc.global_position + Vector3.UP * 0.9   # tekme anına dek ayağın dönüş merkezi
		var ac := clampf(x / 0.3, 0.0, 1.0)
		var ac_e := 1.0 - pow(1.0 - ac, 2.0)
		kok.global_basis = taban * Basis(Vector3.UP, 0.9 * ac_e)   # dönüşle birlikte süpürür
		var son := clampf((x - 0.3) / 0.32, 0.0, 1.0)
		h.set_instance_shader_parameter("yuru", ac_e * 1.06)
		h.set_instance_shader_parameter("sonum", son)
		h.scale = Vector3.ONE * (1.0 + 0.28 * son) * Vector3(1.0, 1.0 - 0.4 * son, 1.0)
		if ic:
			var a2 := clampf((x - 0.05) / 0.25, 0.0, 1.0)
			ic.set_instance_shader_parameter("yuru", a2 * 1.05)
			ic.set_instance_shader_parameter("sonum", clampf((x - 0.22) / 0.3, 0.0, 1.0))
			ic.rotation.y = -0.6 * ac_e)


## Yer tepkisi: yere yakınsa çim / toz dairesel yatar ve zemin renginde iri taneler dışa savrulur
static func _yer(at: Vector3) -> void:
	var g: Vector3 = FutonLib.floor_at(at)
	if at.y - g.y > 3.0:
		return   # havadaki temas: zemine iz yok
	O.YI.ekle(g, 4.2, O.YI.RUZGAR, 0.8, Vector3.ZERO, 1.2)
	var uzak := O.kamera_uzak(g)
	if uzak > 45.0:
		return
	var gc: Color = FutonLib.ground_col(g)
	var z := O.zerre(14 if uzak < 18.0 else 6, 1.6, Vector3.UP, 70.0, 2.0, 5.0, [gc, gc.darkened(0.3)])
	O.sahne().add_child(z)
	z.global_position = g + Vector3.UP * 0.2
	z.get_tree().create_timer(1.4).timeout.connect(z.queue_free)


## Temas: hedefin ayağından yukarı kıvrılan hava, hedefle birlikte hareket eder (0.55 sn)
static func _kivrim(v: Dictionary, h: Node3D) -> void:
	var kp := Node3D.new()
	h.add_child(kp)
	kp.position = Vector3(0, 0.1, 0)
	var k := O.mi(v, "kivrim", O.akim("B"), {"yuru": 0.0, "akis": 9.0, "bosluk": 0.25})
	kp.add_child(k)
	O.surec(kp, 0.55, func(x: float):
		var a := clampf(x / 0.22, 0.0, 1.0)
		k.set_instance_shader_parameter("yuru", (1.0 - pow(1.0 - a, 2.0)) * 1.05)
		k.set_instance_shader_parameter("sonum", clampf((x - 0.25) / 0.3, 0.0, 1.0))
		kp.rotation.y = x * 7.0)
