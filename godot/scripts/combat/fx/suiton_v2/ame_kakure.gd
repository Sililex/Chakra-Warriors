extends RefCounted
## Ame Kakure no Jutsu v2 (Suiton rehberi kart 098): yağış çizgilerine ayrılan beden.
## Oynanış eskisiyle birebir (suiton_g8.ame_kakure): meşguliyet 0.4; havada yağmur varsa 10, yoksa 5 sn gizlenme (oyuncuda gizlilik
## durumu, herkeste model görünmez), süre bitince model geri gelir.
## Görsel: plan/blender/suiton/v2/ame_kakure.py → data/fx_ame_kakure.bin. Başlangıçta yapanın yerinde dar bir yağmur sütunu iner, beden
## dikey yağmur çizgilerine bölünür ve omuzdan aşağı dökülür; gizliyken hiçbir çizgi kişiyi izlemez (izler ilk yerde kalır ve söner);
## dönüşte yeni yerinde yağmur iner, çizgiler ayaklardan yukarı birleşip bedeni kurar.

const ID := "ame_kakure"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 0.4)
	var raining = Game.world != null and String(Game.world.env.get("weather")).contains("yağmur")
	var dur = 10.0 if raining else 5.0
	_beden(pj, v, c.global_position, c.global_basis, false, 0.7)
	if c is Player:
		Buffs.add("ame_kakure", dur, {"stealth": 1.0})
	var m = c.get("model")
	var H := {"c": c, "m": m}   # sonra çalışan kapanış düğümleri doğrudan tutmaz (silinmiş yakalama)
	if m:
		m.visible = false
		pj.after(dur, func():
			if is_instance_valid(H["m"]):
				H["m"].visible = true
				if is_instance_valid(H["c"]):
					var cc = H["c"]
					_beden(pj, v, cc.global_position, cc.global_basis, true, 0.5))
	Sfx.play("water", c.global_position, 1.2)


## Yağmur sütunu + çizgi beden: kur = false → omuzdan aşağı dökülür; true → ayaktan yukarı birleşir. Yere sabit (kişiyi izlemez).
static func _beden(pj, v: Dictionary, p: Vector3, b: Basis, kur: bool, sn: float) -> void:
	var K := O.su("K")
	var g: Vector3 = pj.gp(p)
	var bd := O.mi(v, "beden", K, {"akis": 3.0, "dalga": 0.0, "kopuk": 1.0})
	O.sahne().add_child(bd)
	bd.global_position = g
	bd.global_basis = Basis(Vector3.UP, atan2(-b.z.x, -b.z.z))
	bd.set_instance_shader_parameter("sonum", 1.0 if kur else 0.0)
	O.surec(bd, sn + 0.15, func(x: float):
		var u := clampf(x / sn, 0.0, 1.0)
		if kur:
			bd.set_instance_shader_parameter("sonum", 1.0 - u)
			bd.global_position.y = g.y + 0.25 * (1.0 - u)
			bd.visible = x < sn + 0.05
		else:
			bd.set_instance_shader_parameter("sonum", u)
			bd.global_position.y = g.y - 0.35 * u * u)
	# dar yağmur sütunu (tekniğin kendi çizgisi)
	var y := GPUParticles3D.new()
	y.amount = 60
	y.lifetime = 0.45
	y.local_coords = false
	y.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	y.visibility_aabb = AABB(Vector3(-2, -8, -2), Vector3(4, 9, 4))
	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	pm.emission_box_extents = Vector3(0.9, 0.3, 0.9)
	pm.direction = Vector3.DOWN
	pm.spread = 2.5
	pm.initial_velocity_min = 15.0
	pm.initial_velocity_max = 19.0
	pm.gravity = Vector3(0, -10.0, 0)
	pm.particle_flag_align_y = true
	y.process_material = pm
	y.draw_pass_1 = (v.get("m", {}) as Dictionary).get("damla")
	y.material_override = K
	O.sahne().add_child(y)
	y.global_position = p + Vector3.UP * 6.0
	var w: WeakRef = weakref(y)
	pj.after(sn, func():
		var q = w.get_ref()
		if q != null and is_instance_valid(q):
			q.emitting = false)
	pj.free_after(sn + 0.45 + 0.6, y)
	# yerde soluk ıslak parıltı
	O.YI.ekle(g, 1.6, O.YI.SU, 4.0)
	if not WaterWaves.ground_on_water(g, 1.6, "water"):
		var dc := Decal.new()
		dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
		dc.texture_albedo = (v.get("t", {}) as Dictionary).get("islak")
		dc.size = Vector3(3.2, 3.0, 3.2)
		dc.upper_fade = 0.5
		dc.lower_fade = 0.5
		O.sahne().add_child(dc)
		dc.global_position = g + Vector3(0, 0.4, 0)
		dc.rotation.y = randf() * TAU
		var tw := dc.create_tween()
		tw.tween_interval(2.2)
		tw.tween_property(dc, "modulate:a", 0.0, 1.8)
		tw.tween_callback(dc.queue_free)
	Sfx.play("water", p, 1.6, 0.5)
