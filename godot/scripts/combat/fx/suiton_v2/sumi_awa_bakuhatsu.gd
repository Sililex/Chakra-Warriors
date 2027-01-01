extends RefCounted
## 083 Sumi Awa Bakuhatsu v2 (Suiton rehberi): içinde ağır siyah mürekkep salınan dört kabarcık.
## Oynanış eskisiyle birebir (suiton_g11.sumi_awa_bakuhatsu): meşguliyet 0.6, menzil 20; 0.2 + k*0.08 sn'de ağızdan 4 güdümlü kabarcık
## (yelpaze (k-1.5)*0.12 rad, hız 16, ömür 1.8, hasar 0.25, itme 2, hafif); çarpınca 3 m içindeki düşmanlar 3 sn hedef kaybeder.
## Görsel: plan/blender/suiton/v2/sumi_awa_bakuhatsu.py → data/fx_sumi_awa_bakuhatsu.bin. Zarın dibinde ağır kara damla (ivmede geride
## kalır), çarpınca ileri yayılan dikenli mürekkep yıldızı, etkilenenlerin yüzünde kara lekeler (körlük boyunca; bitince aşağı süzülür),
## yerde siyah sıçrama lekesi. Yalnız etkilenen kişide; ekrana katman yok.

const ID := "sumi_awa_bakuhatsu"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const AW := preload("res://scripts/combat/fx/suiton_v2/s081_awa.gd")
const INK := ["0C0B12", "24202E", "5A5470"]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 0.6)
	var H := {"tt": pj.tg(c, t, 20.0)}   # hedef 0.2+ sn içinde silinebilir: tutucu
	for k in 4:
		pj.after(0.2 + k * 0.08, func():
			if not pj.live(c):
				return
			var from = pj._mouth_pos(c)
			var tt = H.tt if is_instance_valid(H.tt) else null
			var kok := _govde(v)
			var pr = pj.shot(c, from, pj.aim_at(c, tt, from).rotated(Vector3.UP, (k - 1.5) * 0.12), 16.0, kok, pj.inf(c, ID, 0.25, {"knock": 2.0, "kind": "light", "element": "suiton"}), tt, false, 1.8, func(p, _h):
				_patla(pj, v, p, kok)
				for e in pj.enemies_near(c, p, 3.0):
					if e.has_method("lose_target"):
						e.lose_target(3.0)
						_yuz(v, e))
			var yas := [0.0]
			pr.on_tick = func(_p, dt: float) -> void:
				yas[0] += dt
				var ink: Node3D = kok.get_node_or_null("ink")
				if ink:
					# ivmede mürekkep geride kalır, sonra dibe oturup salınır
					var u := clampf(yas[0] / 0.3, 0.0, 1.0)
					ink.position = Vector3(sin(yas[0] * 7.0) * 0.02, 0.0, 0.1 * (1.0 - u * u))
					ink.rotation = Vector3(0.25 * (1.0 - u), 0.0, sin(yas[0] * 5.0) * 0.15)
				kok.scale = Vector3.ONE * minf(1.0, 0.35 + yas[0] * 4.0))
	Sfx.play("water", c.global_position, 1.5)


static func _govde(v: Dictionary) -> Node3D:
	var kok := Node3D.new()
	kok.add_child(O.mi(v, "zar", AW.zar(), {"titre": 0.012}))
	var ink := O.mi(v, "murekkep", O.su(INK, 0.99), {"dalga": 0.02, "salinim": 0.02, "akis": 0.6})
	ink.name = "ink"
	kok.add_child(ink)
	kok.scale = Vector3.ONE * 0.35
	return kok


## Çarpma: zar yırtılır, mürekkep ileri çarpıp dikenli yıldız olarak açılır; damlalar, yerde siyah leke
static func _patla(pj, v: Dictionary, p: Vector3, kok: Node3D) -> void:
	var uzak := O.kamera_uzak(p)
	var ileri := -kok.global_basis.z if is_instance_valid(kok) and kok.is_inside_tree() else Vector3.FORWARD
	var y := Node3D.new()
	O.sahne().add_child(y)
	y.global_position = p - ileri * 0.15
	# yıldız +Y modelde ileri bakıyor (Godot -Z): çarptığı yüzeye yayılır
	y.look_at(y.global_position + ileri, Vector3.UP if absf(ileri.y) < 0.95 else Vector3.RIGHT)
	y.rotate_object_local(Vector3.FORWARD, randf() * TAU)
	var ym := O.mi(v, "yildiz", O.su(INK, 0.99), {"dalga": 0.02, "salinim": 0.03, "akis": 0.4})
	y.add_child(ym)
	O.surec(y, 0.9, func(x: float):
		var b := 1.0 - pow(1.0 - clampf(x / 0.1, 0.0, 1.0), 3.0)
		y.scale = Vector3(0.25 + 0.85 * b, 0.25 + 0.85 * b, 1.0 - 0.6 * b)
		y.global_position += Vector3.DOWN * (0.6 * clampf((x - 0.3) / 0.6, 0.0, 1.0)) / 60.0
		ym.set_instance_shader_parameter("sonum", clampf((x - 0.35) / 0.55, 0.0, 1.0)))
	if uzak < 35.0:
		var d := O.damla(12 if uzak < 15.0 else 6, 0.25, -ileri + Vector3.UP * 0.4, 75.0, 2.0, 5.0, ["2A2633", "0C0B12"])
		O.sahne().add_child(d)
		d.global_position = p
		d.get_tree().create_timer(1.0).timeout.connect(d.queue_free)
	# yerde siyah sıçrama (eski iz: 3 x 3 m, 40 sn)
	var g: Vector3 = pj.gp(p)
	if WaterWaves.ground_on_water(g, 1.5, "decal"):
		pass
	else:
		var dc := Decal.new()
		dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
		dc.texture_albedo = (v["t"] as Dictionary).get("leke")
		dc.size = Vector3(3.0, 3.0, 3.0)
		dc.upper_fade = 0.6
		dc.lower_fade = 0.6
		dc.distance_fade_enabled = true
		dc.distance_fade_begin = 70.0
		dc.distance_fade_length = 20.0
		O.sahne().add_child(dc)
		dc.global_position = g
		dc.rotation.y = randf() * TAU
		var tw := dc.create_tween()
		tw.tween_interval(36.0)
		tw.tween_property(dc, "modulate:a", 0.0, 4.0)
		tw.tween_callback(dc.queue_free)
	Sfx.play("pop", p, 0.55, 0.8)
	Sfx.play("th_ink", p, 1.0, 0.6)


## Etkilenenin yüzünde kara lekeler: 3 sn (körlük süresi) durur, sonra lekeler aşağı süzülüp söner. Kişi ölünce onunla silinir.
static func _yuz(v: Dictionary, e: Node3D) -> void:
	if not is_instance_valid(e) or O.kamera_uzak(e.global_position) > 30.0:
		return
	var boy := float(e.get("height")) if e.get("height") != null else 1.8
	var h := Node3D.new()
	e.add_child(h)
	h.position = Vector3(0, boy * 0.86, 0)
	var fd: Vector3 = e.face_dir() if e.has_method("face_dir") else -e.global_basis.z
	fd.y = 0.0
	if fd.length() > 0.1:
		h.look_at(h.global_position + fd.normalized(), Vector3.UP)
	h.scale = Vector3.ONE * boy / 1.8
	var lk := O.mi(v, "lekeler", O.su(INK, 0.99), {"dalga": 0.005, "akis": 0.3})
	h.add_child(lk)
	var ak := O.mi(v, "akinti", O.su(INK, 0.99), {"dalga": 0.004, "akis": 0.8, "sonum": 1.0})
	h.add_child(ak)
	O.surec(h, 3.8, func(x: float):
		lk.scale = Vector3.ONE * minf(1.0, 0.3 + x * 10.0)
		var s := clampf((x - 2.8) / 1.0, 0.0, 1.0)
		ak.set_instance_shader_parameter("sonum", 1.0 - clampf((x - 2.6) / 0.3, 0.0, 1.0) + clampf((x - 3.4) / 0.4, 0.0, 1.0))
		ak.position = Vector3(0, -0.08 * s, 0)
		lk.position = Vector3(0, -0.12 * s, 0)
		lk.set_instance_shader_parameter("sonum", s))
