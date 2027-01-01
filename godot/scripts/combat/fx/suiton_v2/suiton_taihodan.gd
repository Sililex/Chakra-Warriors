extends RefCounted
## Suiton: Taihōdan v2 (Suiton rehberi kart 100): ağızdan fırlayan sıkıştırılmış su gülle.
## Oynanış eskisiyle birebir (suiton_g14.taihodan): hedef menzili 18; meşguliyet 1.0; 0.3 sn sonra ağızdan 0.6 m önden mermi (hız 26,
## ömür 1.0, 1.3 hasar, savurma 12, ağır, ıslatma 4); çarpmada yerde ıslak iz (4.4 x güç, 20 sn) ve savaş suyu birikintisi (4 x güç).
## Kart değerleri (meşguliyet 1.3) canlı koddan farklı: canlı kod korundu.
## Görsel: plan/blender/suiton/v2/suiton_taihodan.py → data/fx_suiton_taihodan.bin. Ağızda 0.3 sn sıkışan küre, uçuşta yuvarlak basınç
## küresi (ön yüz köpük başlıklı, kısa kuyruk, hafif titreşim), arkasında aralıklı kopan basınç halkaları; çarpmada itiş yönünde katlanan
## su perdesi, damlalar ve ıslak iz.

const ID := "suiton_taihodan"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var tt = pj.tg(c, t, 18.0)
	pj.busy(c, 1.0)
	pj.anim(c, "cast", 1.0)
	var B := O.su("B", 0.62)
	var H := {"c": c, "t": tt}   # sonra çalışan kapanışlar düğümleri doğrudan tutmaz (silinmiş yakalama)
	_sikis(v, B, pj._mouth_pos(c) + c.face_dir() * 0.4, c.face_dir())
	pj.after(0.3, func():
		if not is_instance_valid(H["c"]) or not pj.live(H["c"]):
			return
		var cc = H["c"]
		var tx = H["t"] if is_instance_valid(H["t"]) else null
		var from: Vector3 = pj._mouth_pos(cc) + cc.face_dir() * 0.6
		var d: Vector3 = pj.aim_at(cc, tx, from)
		var kok := Node3D.new()
		var tp := O.mi(v, "top", B, {"akis": 3.0, "dalga": 0.03, "salinim": 0.05, "kopuk": 1.0})
		kok.add_child(tp)                   # modelin ilerisi zaten kökün -Z'si (uçuş yönü)
		var pr = pj.shot(cc, from, d, 26.0, kok, pj.inf(cc, ID, 1.3, {"knock": 12.0, "kind": "heavy", "element": "suiton", "wet": 4.0}), tx, false, 1.0, func(p, _h):
			var g: Vector3 = pj.gp(p)
			_carp(v, B, g if p.y - g.y < 1.5 else p, d)
			_islak(v, g, 2.2 * VFX.yog, 20.0)
			SavasSuyu.bas(g, 4.0 * VFX.yog)
			Sfx.play("water", p, 1.2, 0.6))
		var S := {"yas": 0.0, "h": 0.0}
		var wt: WeakRef = weakref(tp)
		pr.on_tick = func(p, dt: float) -> void:
			S["yas"] = float(S["yas"]) + dt
			var x: float = S["yas"]
			var k := p as Node3D
			var q = wt.get_ref()
			if k == null or q == null or not is_instance_valid(q):
				return
			if true:
				var s := minf(1.0, 0.4 + x * 6.0)
				q.scale = Vector3(s * (1.0 + 0.06 * sin(x * 40.0)), s, s * (1.0 - 0.06 * sin(x * 40.0)))
			S["h"] = float(S["h"]) - dt
			if float(S["h"]) <= 0.0 and O.kamera_uzak(k.global_position) < 60.0:
				S["h"] = 0.09
				_halka(v, B, k.global_position, d)
		Sfx.play("water", from, 0.9))


## Ağızda sıkışan küre: 0.3 sn'de büyüyüp sertleşir, atışla söner
static func _sikis(v: Dictionary, B: Material, p: Vector3, d: Vector3) -> void:
	var s := O.mi(v, "top", B, {"akis": 6.0, "dalga": 0.05, "salinim": 0.08})
	O.sahne().add_child(s)
	s.global_position = p
	s.global_basis = Basis.looking_at(d, Vector3.UP if absf(d.y) < 0.98 else Vector3.RIGHT)
	O.surec(s, 0.36, func(x: float):
		var u := clampf(x / 0.3, 0.0, 1.0)
		s.scale = Vector3.ONE * (0.08 + 0.42 * u * u)
		s.set_instance_shader_parameter("sonum", clampf((x - 0.3) / 0.06, 0.0, 1.0)))


## Arkada kopan basınç halkası: genişler, geride kalır, söner (0.3 sn)
static func _halka(v: Dictionary, B: Material, p: Vector3, d: Vector3) -> void:
	var h := O.mi(v, "halka", B, {"dalga": 0.0, "kopuk": 1.0})
	O.sahne().add_child(h)
	var bz := Basis.looking_at(d, Vector3.UP if absf(d.y) < 0.98 else Vector3.RIGHT) * Basis(Vector3.BACK, randf() * TAU)
	h.global_transform = Transform3D(bz, p - d * 0.6)
	var b0 := h.global_basis
	O.surec(h, 0.3, func(x: float):
		var u := x / 0.3
		var r := 0.45 + 0.6 * u
		h.global_basis = b0 * Basis.from_scale(Vector3(r, r, 1.0))
		h.set_instance_shader_parameter("sonum", u))


## Çarpma: itiş yönünde katlanan perde + damlalar
static func _carp(v: Dictionary, B: Material, p: Vector3, d: Vector3) -> void:
	var yd := d
	yd.y = 0
	yd = yd.normalized() if yd.length() > 0.01 else Vector3.FORWARD
	var cp := O.mi(v, "carp", B, {"akis": 2.0, "dalga": 0.04, "kopuk": 1.0})
	O.sahne().add_child(cp)
	cp.global_transform = Transform3D(Basis.looking_at(yd, Vector3.UP), p)
	var b0 := cp.global_basis
	O.surec(cp, 0.7, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.22, 0.0, 1.0), 2.0)
		var dus := clampf((x - 0.3) / 0.4, 0.0, 1.0)
		var s := 0.6 + 1.6 * u
		cp.global_basis = b0 * Basis.from_scale(Vector3(s, s * (1.2 - 0.9 * dus), s * (1.0 + 0.3 * dus)))
		cp.set_instance_shader_parameter("sonum", dus))
	if O.kamera_uzak(p) < 50.0:
		var dm := O.damla(22, 0.4, (yd + Vector3.UP).normalized(), 55.0, 3.0, 7.0, ["E1FFFF", "5BAECC"])
		O.sahne().add_child(dm)
		dm.global_position = p
		dm.get_tree().create_timer(1.4).timeout.connect(dm.queue_free)


static func _islak(v: Dictionary, g: Vector3, r: float, sn: float) -> void:
	O.YI.ekle(g, r, O.YI.SU, sn)
	if WaterWaves.ground_on_water(g, r, "water"):
		return
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = (v.get("t", {}) as Dictionary).get("islak")
	dc.size = Vector3(r * 2.0, 3.0, r * 2.0)
	dc.upper_fade = 0.5
	dc.lower_fade = 0.5
	dc.distance_fade_enabled = true
	dc.distance_fade_begin = 70.0
	dc.distance_fade_length = 20.0
	O.sahne().add_child(dc)
	dc.global_position = g + Vector3(0, 0.4, 0)
	dc.rotation.y = randf() * TAU
	var tw := dc.create_tween()
	tw.tween_interval(sn * 0.7)
	tw.tween_property(dc, "modulate:a", 0.0, sn * 0.3)
	tw.tween_callback(dc.queue_free)
