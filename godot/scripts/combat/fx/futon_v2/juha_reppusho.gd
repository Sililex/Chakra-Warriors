extends RefCounted
## Jūha Reppūshō v2 (Fūton rehberi kart 044, palet B): iki avuçtan ileri itilen, üst üste üç iç içe mavi hilal dalgası.
## Oynanış eskisiyle birebir (futon_g8.juha_reppusho): meşguliyet 0.8, dalgalar 0.18 / 0.32 / 0.46 sn, her biri
## hit_zone(ileri, 18 m, ±25°, 3 m), hasar 0.55 (savurma 9, kaldırma 3, ağır, kanama 2.0), saç / kıyafet savrulması (Dangle.gust), sarsıntı 0.4.
## Görsel: plan/blender/futon/v2/juha_reppusho.py → data/fx_juha_reppusho.bin. Her dalga avuçtan dar çıkar, 0.42 sn'de 18 m ileri
## koşarken tehlike konisinin genişliğine açılır (ortası kalın, uçları ince; iç boşluklar açık kalır); ikinci dalga aynalı.
## Yerde yalnız hafif rüzgâr izi ve az toz (tehlike alanından silik).

const ID := "juha_reppusho"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const MENZIL := 18.0


static func _yatay(d: Vector3) -> Vector3:
	var y := Vector3(d.x, 0.0, d.z)
	return y.normalized() if y.length() > 0.05 else Vector3.FORWARD


## Hazırlık: yan yana avuçların önünde küçük hilal toplanır (son 0.25 sn), salınımda dalgaya geçer
static func form(pj, c: Node3D, rt: float) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var h := {"c": c}   # gecikmeli çağrılar düğümü doğrudan tutmaz (silinirse hata yağmuru)
	pj.after(maxf(0.0, rt - 0.25), func(): _topla(pj, v, h))


static func _topla(pj, v: Dictionary, h: Dictionary) -> void:
	if not is_instance_valid(h["c"]) or not pj.live(h["c"]):
		return
	var m := O.mi(v, "hilal", O.akim("B"), {"bosluk": 0.0, "akis": 2.0})
	O.sahne().add_child(m)
	O.surec(m, 0.27, func(x: float):
		var c: Node3D = h["c"] if is_instance_valid(h["c"]) else null
		if c == null or not pj.live(c):
			m.visible = false
			return
		var el: Vector3 = (pj.hand_pos(c, true) + pj.hand_pos(c, false)) * 0.5
		var d := _yatay(c.face_dir())
		m.global_position = el + d * 0.35
		var s := 0.06 + 0.08 * x / 0.27
		m.global_basis = Basis.looking_at(d, Vector3.UP) * Basis.from_scale(Vector3(s, s, s))
		m.set_instance_shader_parameter("sonum", clampf((x - 0.22) / 0.05, 0.0, 1.0)))
	Sfx.play("th_palm", (h["c"] as Node3D).global_position, 1.1, 0.5)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.8)
	var d: Vector3 = pj.fwd(c, t)
	var h := {"c": c}   # gecikmeli çağrılar düğümü doğrudan tutmaz (silinirse hata yağmuru)
	for k in 3:
		pj.after(0.18 + k * 0.14, func(): _it(pj, v, h, d, k))
	pj.shake(0.4)
	Sfx.play("wind", c.global_position, 1.3)
	Sfx.play("th_palm", c.global_position, 0.9, 0.8)


static func _it(pj, v: Dictionary, h: Dictionary, d: Vector3, k: int) -> void:
	var c: Node3D = h["c"] if is_instance_valid(h["c"]) else null
	if c == null or not pj.live(c):
		return
	var o = c.global_position + Vector3.UP * 0.4 + d * 0.8
	Dangle.gust(o + d * 9.0, d * 28.0, 10.8, 0.7)
	if not v.is_empty():
		_dalga(pj, v, c.global_position, _yatay(d), k)
	Combat.hit_zone(c, c.global_position, d, MENZIL, 25.0, 3.0, pj.inf(c, ID, 0.55, {"knock": 9.0, "launch": 3.0, "kind": "heavy", "element": "fuuton", "bleed": 2.0, "dir": d}))
	Sfx.play("whoosh", o, 1.15 - 0.1 * k, 0.7)


## Bir dalga: kök dünyada; r = 0.8 → 18 m (yavaşlayarak), genişlik = koninin o uzaklıktaki eni, derinlik ve boy biraz büyür
static func _dalga(pj, v: Dictionary, c0: Vector3, d: Vector3, k: int) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	var uzak := O.kamera_uzak(c0)
	var h := O.mi(v, "hilal", O.akim("B"), {"bosluk": 0.0, "akis": 3.0, "evre": k * 1.7})
	kok.add_child(h)
	if uzak < 40.0:
		kok.add_child(O.mi(v, "iz", O.akim("B"), {"bosluk": 0.4, "akis": 8.0}))
	var ayna := -1.0 if k % 2 == 1 else 1.0
	var B := Basis.looking_at(d, Vector3.UP)
	var yan := 1.0 - 0.1 * k
	O.surec(kok, 0.5, func(x: float):
		var u := clampf(x / 0.42, 0.0, 1.0)
		var r := lerpf(0.8, MENZIL, 1.0 - pow(1.0 - u, 2.2))
		var en := maxf(0.25, 2.0 * r * tan(deg_to_rad(25.0)) / 4.1) * yan
		kok.global_position = c0 + Vector3.UP * (1.0 + 0.02 * r) + d * r
		kok.global_basis = B * Basis.from_scale(Vector3(en * ayna, 0.7 + 0.05 * r, 0.6 + 0.12 * r))
		var son := clampf((x - 0.34) / 0.16, 0.0, 1.0)
		for ch in kok.get_children():
			(ch as GeometryInstance3D).set_instance_shader_parameter("sonum", son))
	# yerde: geçtiği hat boyunca silik rüzgâr izi + az toz (tehlike alanından daha az belirgin)
	for i in 3:
		var r := 4.0 + i * 5.0
		var u := 1.0 - pow(1.0 - (r - 0.8) / (MENZIL - 0.8), 1.0 / 2.2)
		pj.after(0.42 * u, func():
			var g: Vector3 = pj.gp(c0 + d * r)
			O.YI.ekle(g, 1.2 + r * 0.25, O.YI.RUZGAR, 0.5, d, 0.6)
			if uzak < 30.0 and k == 0:
				var gc: Color = FutonLib.ground_col(g)
				var z := O.zerre(6, 0.8 + r * 0.1, d + Vector3.UP * 0.5, 35.0, 2.0, 5.0, [gc.to_html(false), gc.darkened(0.3).to_html(false)])
				O.sahne().add_child(z)
				z.global_position = g + Vector3.UP * 0.15
				z.get_tree().create_timer(1.1).timeout.connect(z.queue_free))
