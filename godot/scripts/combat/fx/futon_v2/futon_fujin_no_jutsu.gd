extends RefCounted
## Fūton: Fūjin no Jutsu v2 (Fūton rehberi kart 023, palet S). Oynanış eskisiyle birebir (futon_g4.futon_fujin_no_jutsu):
## meşguliyet 0.7, alan 8 m önde (yarıçap 8), saç / kumaş savruluşu, 4 sn boyunca 0.5 sn'de bir alandaki düşmanlara yavaşlama 1.0 +
## hedef kaybı 1.5. Kişisel görüş filtresi eskiden de yoktu (eklenmedi): görüşü alandaki opak öbekler kapatır.
## Görsel: plan/blender/futon/v2/futon_fujin_no_jutsu.py → data/fx_futon_fujin_no_jutsu.bin. Ağızdan yere inen dar jet → alanın
## iki yanına yığılan opak toz öbekleri (zeminin kendi renginde, alt koyu / üst açık keskin bant) → üstte ince gri şeritler.
## Akış bitince öbekler yere oturup tepeden erir, üst şeritler yana açılıp söner.

const ID := "futon_fujin_no_jutsu"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/futon_v2/yardim_f21.gd")
const GRI := ["5E5A55", "8E8880", "C9C3B8"]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 0.7)
	var d: Vector3 = pj.fwd(c, t)
	var at: Vector3 = c.global_position + d * 8.0
	var mo: Vector3 = pj._mouth_pos(c)
	Dangle.gust(mo + d * 5.0, d * 28.0, 6.0, 0.7)
	_jet(v, mo, d, pj.gp(at))
	pj.after(0.3, func():
		_bulut(v, pj.gp(at), d))
	pj.every(4.0, 0.5, func(_i, _k):
		for e in pj.enemies_near(c, at, 8.0):
			pj.st(e, "slow", 1.0)
			if e.has_method("lose_target"):
				e.lose_target(1.5), Callable())
	Sfx.play("wind", c.global_position, 0.8)
	Sfx.play("wind", mo, 1.5, 0.35)   # kuru nefes


## Dar jet: ağızdan öne-aşağı, alanın ortasına iner (model 8 m; gerçek mesafeye ölçeklenir)
static func _jet(v: Dictionary, mo: Vector3, d: Vector3, hedef: Vector3) -> void:
	var yd := Vector3(d.x, 0.0, d.z).normalized()
	var n := Node3D.new()
	O.sahne().add_child(n)
	n.global_transform = Transform3D(Y.taban(yd), mo)
	var L := Vector2(hedef.x - mo.x, hedef.z - mo.z).length()
	n.scale = Vector3(1.0, clampf((mo.y - hedef.y) / 1.45, 0.4, 2.0), clampf(L / 8.0, 0.3, 1.5))
	var m := Y.serit(v, "jet", "S", {"akis": 12.0, "bosluk": 0.3})
	n.add_child(m)
	Y.oynat(n, [m], 0.3, 0.35, 0.3)


static func _renk(g: Vector3) -> Array:
	var gc := FutonLib.ground_col(g)
	var a := gc.lightened(0.12).to_html(false)
	var b := gc.darkened(0.22).to_html(false)
	var k := gc.darkened(0.5).to_html(false)
	return [a, a, b, b, k, k]


## Alan: iki yana yığılan opak öbekler + üst gri şeritler; 4 sn sonra öbek oturur, şerit yana açılır
static func _bulut(v: Dictionary, g: Vector3, d: Vector3) -> void:
	var yd := Vector3(d.x, 0.0, d.z).normalized()
	var yan := yd.cross(Vector3.UP).normalized()
	var uzak := O.kamera_uzak(g)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_transform = Transform3D(Y.taban(yd), g)
	var rk := _renk(g)
	var mat := O.toz_kutle([rk[5], rk[2], rk[0]], 0.95)   # koyu toz lobları: içinden az şey seçilir, tortu tortu
	var adet := 6 if uzak < 35.0 else 3
	var obek: Array = []
	for i in adet:
		var s := -1.0 if i % 2 == 0 else 1.0
		var hedef := Vector3(s * randf_range(1.6, 5.2), 0.0, randf_range(-3.5, 3.5))   # yerel: x yan, z ileri-geri
		var m := O.mi(v, "kum_obek%d" % (i % 3), mat, {"dalga": 0.05, "salinim": 0.0, "akis": 0.6, "isi": 1.0})
		kok.add_child(m)
		var ol := randf_range(1.0, 1.45)
		obek.append([m, hedef, ol, randf() * TAU, randf_range(-0.25, 0.25)])
	var per := Y.serit(v, "perde", GRI, {"akis": 2.0, "bosluk": 0.35, "salinim": 0.12, "yuru": 0.0})
	kok.add_child(per)
	O.YI.ekle(g, 8.0, O.YI.RUZGAR, 4.3, yd, 1.0)
	Y.toz(g + Vector3.UP * 0.2, 18, 2.0, Vector3.UP + yd * 0.3, 70.0, 2.0, 6.0, 1.2)
	var son := [0.0]
	O.surec(kok, 4.4, func(x: float):
		var buyu := 1.0 - pow(1.0 - clampf(x / 0.6, 0.0, 1.0), 3.0)
		var otur := clampf((x - 3.7) / 0.7, 0.0, 1.0)
		for e in obek:
			var m: MeshInstance3D = e[0]
			var h: Vector3 = e[1]
			var p := h * (0.25 + 0.75 * buyu) + Vector3(h.x * 0.04 * x, 0.0, 0.0)   # yana yığılır, hafif yayılır
			m.position = p
			var ol: float = e[2] * maxf(0.12, buyu)
			m.scale = Vector3(ol * (1.0 + 0.25 * otur), ol * (1.0 - 0.6 * otur), ol * (1.0 + 0.25 * otur))
			m.rotation.y = float(e[3]) + float(e[4]) * x
			m.set_instance_shader_parameter("sonum", otur * otur)
		per.set_instance_shader_parameter("yuru", 2.0 * clampf((x - 0.2) / 0.5, 0.0, 1.0))
		per.scale = Vector3(0.6 + 0.4 * buyu + 0.8 * otur, 1.0, 1.0)
		per.position.y = 0.4 * otur
		per.set_instance_shader_parameter("sonum", clampf((x - 3.6) / 0.8, 0.0, 1.0))
		son[0] += 1.0
		if int(son[0]) % 30 == 0 and x < 3.8:   # yarım saniyede bir alan kenarında toz savruntusu
			var a := randf() * TAU
			Y.toz(g + Vector3(cos(a), 0.0, sin(a)) * randf_range(3.0, 7.0) + Vector3.UP * 0.2, 5, 0.8, Vector3(cos(a), 0.6, sin(a)), 40.0, 1.0, 3.0, 1.0))
	Sfx.play("wind", g, 0.6, 0.6)   # boğuk hışırtı
