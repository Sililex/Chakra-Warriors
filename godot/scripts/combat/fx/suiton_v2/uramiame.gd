extends RefCounted
## Uramiame v2 (Suiton rehberi kart 093): koyu alçak buluttan süren keskin yağmur.
## Oynanış eskisiyle birebir (suiton_g7.uramiame): meşguliyet 0.8, hedef menzili 30 (hedef yoksa 12 m ileri), alan yarıçapı 8, süre 5 sn;
## 0.12 sn'lik döngünün her dördüncüsünde alandaki düşmanlara 0.3 hasar (savurma 0.5, hafif).
## Görsel: plan/blender/suiton/v2/uramiame.py → data/fx_uramiame.bin. Alanın 16 m üstünde tabanı düz, kenarları kırık bulut toplanır;
## iki tabakada iğne gibi yağmur çizgileri (biri uzun hızlı, biri kısa), her hasar anında zemin kısa parlar ve taçlar açılır;
## süre bitince bulut ikiye yarılıp ayrılır, geride seyrek normal damlalar kalır.

const ID := "uramiame"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 30.0)
	var at: Vector3 = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 12.0)
	var r := 8.0
	var dur := 5.0
	var K := O.su("K")
	var uzak := O.kamera_uzak(at)
	# bulut: 0.6 sn'de toplanır, süre boyunca yavaş döner; bitince iki yarısı ayrılıp erir
	var bul := Node3D.new()
	O.sahne().add_child(bul)
	bul.global_position = at + Vector3.UP * 16.0
	bul.rotation.y = randf() * TAU
	var ba := O.mi(v, "bulut_a", K, {"akis": 0.25, "dalga": 0.12, "kopuk": 1.0})
	var bb := O.mi(v, "bulut_b", K, {"akis": 0.25, "dalga": 0.12, "kopuk": 1.0})
	bul.add_child(ba)
	bul.add_child(bb)
	var ses := AudioStreamPlayer3D.new()
	ses.stream = Sfx._pick("water")
	ses.unit_size = 14.0
	ses.volume_db = linear_to_db(maxf(0.01, float(Game.settings.get("sfx", 1.0)) * 0.55))
	ses.pitch_scale = 1.45
	bul.add_child(ses)
	O.surec(bul, dur + 1.5, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.6, 0.0, 1.0), 2.0)
		var y := clampf((x - dur) / 1.3, 0.0, 1.0)
		bul.scale = Vector3(0.55 + 0.45 * u, 0.25 + 0.75 * u, 0.55 + 0.45 * u)
		bul.rotation.y += 0.04 / 60.0
		ba.position = Vector3(-4.0 * y * y, -0.6 * y, 0.5 * y)
		bb.position = Vector3(4.0 * y * y, -0.4 * y, -0.5 * y)
		var s := (1.0 - u) + y
		ba.set_instance_shader_parameter("sonum", clampf(s, 0.0, 1.0))
		bb.set_instance_shader_parameter("sonum", clampf(s * 1.1, 0.0, 1.0))
		if x > 0.35 and x < dur and not ses.playing:
			ses.play()
		elif x >= dur and ses.playing:
			ses.stop())
	Sfx.play("thunder", at + Vector3.UP * 16.0, 0.55, 0.22)
	# yağmur: iki tabaka (uzun hızlı çizgi + kısa yavaş çizgi), 0.35 sn'de başlar, süre sonunda durur
	pj.after(0.35, func():
		var y1 := _yagmur(v, K, "cizgi", 300 if uzak < 40.0 else 140, Vector3(r, 0.3, r), 21.0, 25.0, 0.78)
		var y2 := _yagmur(v, K, "kisa", 160 if uzak < 40.0 else 60, Vector3(r * 0.95, 1.2, r * 0.95), 15.0, 18.0, 0.95)
		O.sahne().add_child(y1)
		O.sahne().add_child(y2)
		y1.global_position = at + Vector3.UP * 15.2
		y2.global_position = at + Vector3.UP * 14.0
		var w := [weakref(y1), weakref(y2)]
		pj.after(dur - 0.35, func():
			for r_ in w:
				var y = r_.get_ref()
				if y != null and is_instance_valid(y):
					y.emitting = false)
		pj.free_after(dur + 0.6, y1)
		pj.free_after(dur + 0.6, y2))
	# bitişte seyrek normal damlalar
	pj.after(dur, func():
		var y3 := _yagmur(v, K, "kisa", 26, Vector3(r * 0.7, 0.5, r * 0.7), 9.0, 12.0, 1.5)
		O.sahne().add_child(y3)
		y3.global_position = at + Vector3.UP * 13.0
		var w3: WeakRef = weakref(y3)
		pj.after(1.0, func():
			var y = w3.get_ref()
			if y != null and is_instance_valid(y):
				y.emitting = false)
		pj.free_after(2.8, y3))
	# yerde gölleşen alan: kıyı zemine oturan ıslak iz (Decal), hasar anında kısa parlar
	O.YI.ekle(at, r, O.YI.SU, dur + 2.0)
	var dc: Decal = null
	if not WaterWaves.ground_on_water(at, r, "water"):
		dc = Decal.new()
		dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
		dc.texture_albedo = (v.get("t", {}) as Dictionary).get("islak")
		dc.texture_emission = dc.texture_albedo
		dc.emission_energy = 0.0
		dc.size = Vector3(r * 2.15, 5.0, r * 2.15)
		dc.upper_fade = 0.4
		dc.lower_fade = 0.4
		dc.distance_fade_enabled = true
		dc.distance_fade_begin = 80.0
		dc.distance_fade_length = 20.0
		O.sahne().add_child(dc)
		dc.global_position = at + Vector3(0, 1.0, 0)
		dc.rotation.y = randf() * TAU
		dc.modulate.a = 0.0
		var tw := dc.create_tween()
		tw.tween_interval(0.6)
		tw.tween_property(dc, "modulate:a", 1.0, 1.2)
		tw.tween_interval(dur + 0.5)
		tw.tween_property(dc, "modulate:a", 0.0, 2.0)
		tw.tween_callback(dc.queue_free)
	var D := [dc]
	var H := {"c": c}   # döngü yapanı doğrudan tutmaz (silinmiş yakalama)
	pj.every(dur, 0.12, func(i, _k):
		if i > 3 and uzak < 60.0:
			for _n in 2:
				_tac(v, K, pj.gp(at + Vector3(randf_range(-r, r), 0, randf_range(-r, r))), randf_range(0.7, 1.2))
		if i % 4 == 0:
			if is_instance_valid(H["c"]):
				var cc = H["c"]
				for e in pj.enemies_near(cc, at, r):
					if pj.live(e):
						pj.hit(cc, e.global_position + Vector3.UP, e.radius + 0.3, pj.inf(cc, ID, 0.3, {"knock": 0.5, "kind": "light", "element": "suiton"}))
			if i > 3:
				_parla(D[0])
				if uzak < 60.0:
					for _n in 4:
						_tac(v, K, pj.gp(at + Vector3(randf_range(-r, r), 0, randf_range(-r, r))), randf_range(1.0, 1.5)), Callable())
	Sfx.play("water", at, 0.7)


## Bir yağmur tabakası: tekniğin kendi çizgisi, düşüş yönüne hizalı
static func _yagmur(v: Dictionary, mat: Material, ad: String, n: int, kutu: Vector3, v0: float, v1: float, omur: float) -> GPUParticles3D:
	var p := GPUParticles3D.new()
	p.amount = maxi(1, n)
	p.lifetime = omur
	p.local_coords = false
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	p.visibility_aabb = AABB(Vector3(-12, -20, -12), Vector3(24, 22, 24))
	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	pm.emission_box_extents = kutu
	pm.direction = Vector3.DOWN
	pm.spread = 2.0
	pm.initial_velocity_min = v0
	pm.initial_velocity_max = v1
	pm.gravity = Vector3(0, -10.0, 0)
	pm.particle_flag_align_y = true
	pm.scale_min = 0.8
	pm.scale_max = 1.3
	p.process_material = pm
	p.draw_pass_1 = (v.get("m", {}) as Dictionary).get(ad)
	p.material_override = mat
	p.set_instance_shader_parameter("dalga", 0.0)
	p.set_instance_shader_parameter("kopuk", 1.0)
	return p


## Yerde kısa taç: damla değince açılır, 0.3 sn'de söner
static func _tac(v: Dictionary, mat: Material, p: Vector3, s: float) -> void:
	var tc := O.mi(v, "tac", mat, {"dalga": 0.01, "akis": -2.0})
	O.sahne().add_child(tc)
	tc.global_position = p + Vector3(0, 0.03, 0)
	tc.rotation.y = randf() * TAU
	O.surec(tc, 0.32, func(x: float):
		var u := clampf(x / 0.08, 0.0, 1.0)
		tc.scale = Vector3(s * (0.6 + 0.6 * x / 0.32), s * u * (1.0 - 0.5 * x / 0.32), s * (0.6 + 0.6 * x / 0.32))
		tc.set_instance_shader_parameter("sonum", clampf((x - 0.12) / 0.2, 0.0, 1.0)))


## Hasar anı: ıslak zemin kısa süre parlar
static func _parla(dc) -> void:
	if dc == null or not is_instance_valid(dc):
		return
	var tw: Tween = dc.create_tween()
	tw.tween_property(dc, "emission_energy", 0.9, 0.05)
	tw.tween_property(dc, "emission_energy", 0.0, 0.18)
