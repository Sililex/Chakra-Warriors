extends RefCounted
## 084 Kibaku Awa v2 (Suiton rehberi): içinde sıkışan chakra düğümü taşıyan temas bombaları.
## Oynanış eskisiyle birebir (suiton_g11.kibaku_awa): meşguliyet 0.6, menzil 22; 0.2 + k*0.1 sn'de ağızdan 5 güdümlü kabarcık
## (±0.25 rad sapma, hız 12, ömür 2.6, dönüş 1.5, değen 0.5 / itme 8 / ağır); çarpınca 2.6 m patlama (0.4, itme 8, fırlatma 3, ağır).
## Görsel: plan/blender/suiton/v2/kibaku_awa.py → data/fx_kibaku_awa.bin. Dış film yavaşça döner (film çizgileri), merkezdeki köşeli
## chakra düğümü düzenli sıkışır (Tadayoi'den bu düğümle ayrılır, erken patlama göstermez). Temasta düğüm beyazlaşır, ışık dikenleri,
## patlama yarıçapı boyunca açılan ince basınç halkası, yırtılan film parçaları, yerde kararmış ıslak iz.

const ID := "kibaku_awa"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const AW := preload("res://scripts/combat/fx/suiton_v2/s081_awa.gd")
const KO := preload("res://scripts/combat/fx/katon_v2/ortak.gd")   # yalnız ışık sınırı (aynı anda en çok 4)
const DUGUM := ["FFFFFF", "9FE8FF", "4A9FD8"]
const SERIT := ["5BAECC", "B9F4FF", "F7FDFF"]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 0.6)
	var H := {"tt": pj.tg(c, t, 22.0)}   # hedef sonradan silinebilir: tutucu sözlük
	for k in 5:
		pj.after(0.2 + k * 0.1, func():
			if not pj.live(c):
				return
			var tt = H.tt if is_instance_valid(H.tt) else null
			var from = pj._mouth_pos(c)
			var kok := _govde(v)
			var pr = pj.shot(c, from, pj.aim_at(c, tt, from).rotated(Vector3.UP, randf_range(-0.25, 0.25)), 12.0, kok, pj.inf(c, ID, 0.5, {"knock": 8.0, "kind": "heavy", "element": "suiton"}), tt, false, 2.6, func(p, _h):
				_patla(pj, v, p)
				pj.hit(c, p, 2.6, pj.inf(c, ID, 0.4, {"knock": 8.0, "launch": 3.0, "kind": "heavy", "element": "suiton"}))
				Sfx.play("explosion", p, 1.2))
			pr.homing_turn = 1.5
			var yas := [0.0]
			pr.on_tick = func(_p, dt: float) -> void:
				yas[0] += dt
				var x: float = yas[0]
				kok.scale = Vector3.ONE * minf(1.0, 0.3 + x * 3.5)
				var z: MeshInstance3D = kok.get_node_or_null("zar")
				if z:
					z.set_instance_shader_parameter("don", x * 2.2)
				var dg: Node3D = kok.get_node_or_null("dugum")
				if dg:
					# düzenli sıkışma: 0.45 sn'lik nabız, keskin sıkışma + yavaş açılma (patlamaya yaklaşmaz)
					var f := fmod(x, 0.45) / 0.45
					var sk := 1.0 - 0.22 * (1.0 - f) * (1.0 - f)
					dg.scale = Vector3.ONE * sk
					dg.rotation = Vector3(x * 1.3, x * 2.1, 0.0))
	Sfx.play("water", c.global_position, 1.4)


static func _govde(v: Dictionary) -> Node3D:
	var kok := Node3D.new()
	var z := O.mi(v, "zar", AW.zar(), {"titre": 0.012, "cizgi": 1.0})
	z.name = "zar"
	kok.add_child(z)
	var dg := Node3D.new()
	dg.name = "dugum"
	dg.add_child(O.mi(v, "sert_dugum", AW.oz(DUGUM, 1.5), {}))
	kok.add_child(dg)
	kok.scale = Vector3.ONE * 0.3
	return kok


## Temas: düğüm beyazlaşır (0.06 sn), ışık dikenleri + basınç halkası 2.6 m'ye açılır, film parçaları saçılır, yerde kararmış iz
static func _patla(pj, v: Dictionary, p: Vector3) -> void:
	var uzak := O.kamera_uzak(p)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = p
	var dg := O.mi(v, "sert_dugum", AW.oz(DUGUM, 1.8), {})
	kok.add_child(dg)
	var pr := O.mi(v, "sert_parlama", AW.oz(DUGUM, 1.8), {})
	pr.rotation = Vector3(randf() * TAU, randf() * TAU, 0)
	kok.add_child(pr)
	var hl := O.mi(v, "halka", O.su(["126484", "40C5DE", "E1FFFF"], 0.6), {"dalga": 0.0, "akis": 3.0})
	kok.add_child(hl)
	var km: MeshInstance3D = null
	if uzak < 40.0:
		km = O.mi(v, "kiymik", O.su(SERIT, 0.6), {"dalga": 0.0})
		km.rotation = Vector3(randf() * TAU, randf() * TAU, 0)
		kok.add_child(km)
	var l := KO.isik(kok, 6.0, 9.0, Color(0.75, 0.9, 1.0))
	O.surec(kok, 0.6, func(x: float):
		var u := clampf(x / 0.06, 0.0, 1.0)
		dg.set_instance_shader_parameter("parla", u)
		dg.scale = Vector3.ONE * (1.0 + 1.6 * u)
		dg.set_instance_shader_parameter("sonum", clampf((x - 0.08) / 0.08, 0.0, 1.0))
		var b := 1.0 - pow(1.0 - clampf((x - 0.04) / 0.14, 0.0, 1.0), 3.0)
		pr.scale = Vector3.ONE * (0.2 + 1.3 * b)
		pr.set_instance_shader_parameter("parla", 1.0 - 0.6 * b)
		pr.set_instance_shader_parameter("sonum", clampf((x - 0.12) / 0.14, 0.0, 1.0))
		var hb := 1.0 - pow(1.0 - clampf((x - 0.03) / 0.25, 0.0, 1.0), 2.0)
		hl.scale = Vector3(0.3 + 2.3 * hb, 1.0, 0.3 + 2.3 * hb)
		hl.set_instance_shader_parameter("sonum", clampf((x - 0.22) / 0.16, 0.0, 1.0))
		if km:
			km.scale = Vector3.ONE * (1.0 + 4.0 * b)
			km.set_instance_shader_parameter("sonum", clampf((x - 0.1) / 0.35, 0.0, 1.0))
		if l:
			l.light_energy = 6.0 * (1.0 - clampf(x / 0.35, 0.0, 1.0)))
	if uzak < 30.0:
		var d := O.damla(10, 0.3, Vector3.UP, 85.0, 3.0, 6.5, ["C3F4FA", "5BAECC"])
		O.sahne().add_child(d)
		d.global_position = p
		d.get_tree().create_timer(1.0).timeout.connect(d.queue_free)
	# yerde: basınç çimeni dışa yatırır; kararmış ıslak iz (eski iz 3.5 m, 8 sn)
	var g: Vector3 = pj.gp(p)
	if p.y - g.y < 2.5 and not WaterWaves.ground_on_water(g, 1.75, "rock"):
		AW.YI.ekle(g, 2.6, AW.YI.RUZGAR, 0.6, Vector3.ZERO, 1.0)
		var dc := Decal.new()
		dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
		dc.texture_albedo = (v["t"] as Dictionary).get("iz")
		dc.size = Vector3(3.5, 3.0, 3.5)
		dc.upper_fade = 0.6
		dc.lower_fade = 0.6
		O.sahne().add_child(dc)
		dc.global_position = g
		dc.rotation.y = randf() * TAU
		var tw := dc.create_tween()
		tw.tween_interval(5.5)
		tw.tween_property(dc, "modulate:a", 0.0, 2.5)
		tw.tween_callback(dc.queue_free)
	Sfx.play("pop", p, 0.5, 0.9)
