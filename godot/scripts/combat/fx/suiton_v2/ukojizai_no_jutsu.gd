extends RefCounted
## Ukojizai no Jutsu v2 (Suiton rehberi kart 022, palet K): algılayan yağmur içinden ayrılan hedefli damlalar.
## Oynanış eskisiyle birebir (suiton_g8.ukojizai_no_jutsu): meşguliyet 1.0, alan atanın 8 m önünde, yarıçap 12, 4 sn yağmur;
## 0.48 sn'de bir alandakilere hafif itme (hasar 0), 0.4 sn'de bir alandaki her düşmana çakralı damla (hasar 0.3, itme 1.0).
## Görsel: plan/blender/suiton/v2/ukojizai_no_jutsu.py → data/fx_ukojizai_no_jutsu.bin. Yağmur tekniğin kendi opak damlası
## (hız yönüne hizalı, başı aşağıda), yere düşen damla kesik tarama halkası açar; işaret yalnız gerçekten algılanıp vurulan rakibe:
## başının 10 m üstünde üç yağmur çizgisi tek iğne damlaya birleşip iner, değince yıldız gibi dağılır.

const ID := "ukojizai_no_jutsu"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")


static func _iz(v: Dictionary, at: Vector3, boy: float, sn: float) -> void:
	var tx = (v.get("t", {}) as Dictionary).get("islak")
	if tx == null:
		return
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = tx
	dc.size = Vector3(boy, 2.0, boy)
	dc.cull_mask = 0xFFFFF
	O.sahne().add_child(dc)
	dc.global_position = at + Vector3.UP * 0.4
	dc.rotation.y = randf() * TAU
	dc.modulate.a = 0.0
	var tw := dc.create_tween()
	tw.tween_property(dc, "modulate:a", 1.0, 1.2)   # yağmur yağdıkça zemin koyulaşır
	tw.tween_interval(maxf(0.1, sn - 2.7))
	tw.tween_property(dc, "modulate:a", 0.0, 1.5)
	tw.tween_callback(dc.queue_free)


## Tekniğin kendi damlasıyla yağmur: kutu içinden aşağı, sn sonra durur (opak çizgi, başı aşağıda)
static func _yagmur(v: Dictionary, ust: Vector3, r: float, n: int, sn: float) -> void:
	var p := GPUParticles3D.new()
	p.amount = n
	p.lifetime = 0.8
	p.local_coords = false
	p.visibility_aabb = AABB(Vector3(-r - 2.0, -20.0, -r - 2.0), Vector3(r * 2.0 + 4.0, 22.0, r * 2.0 + 4.0))
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	pm.emission_box_extents = Vector3(r, 0.5, r)
	pm.direction = Vector3.DOWN
	pm.spread = 2.5
	pm.initial_velocity_min = 21.0
	pm.initial_velocity_max = 25.0
	pm.gravity = Vector3(0, -10.0, 0)
	pm.particle_flag_align_y = true
	pm.scale_min = 0.8
	pm.scale_max = 1.5
	p.process_material = pm
	p.draw_pass_1 = (v["m"] as Dictionary).get("sert_damla")
	p.material_override = O.su("K", 0.6)
	O.sahne().add_child(p)
	p.global_position = ust
	var tut := {"p": p}
	p.get_tree().create_timer(sn).timeout.connect(func():
		var q = tut.get("p")
		if is_instance_valid(q):
			q.emitting = false
			q.get_tree().create_timer(1.0).timeout.connect(q.queue_free))


## Düşen damlanın açtığı kesik tarama halkası (0.5 sn dışa açılır, kenardan çözülür)
static func _halka(v: Dictionary, at: Vector3, s: float) -> void:
	var h := O.mi(v, "halka", O.su("K"), {"akis": 0.6, "dalga": 0.0, "kopuk": 1.0})
	O.sahne().add_child(h)
	h.global_position = at
	h.rotation.y = randf() * TAU
	O.surec(h, 0.5, func(x: float):
		var u := x / 0.5
		var e := 1.0 - pow(1.0 - u, 2.0)
		h.scale = Vector3(0.35 + 1.0 * e, 1.0 - 0.6 * u, 0.35 + 1.0 * e) * s
		h.set_instance_shader_parameter("sonum", clampf((u - 0.3) / 0.7, 0.0, 1.0)))


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 1.0)
	var at = pj.gp(c.global_position + pj.fwd(c, t) * 8.0)
	var r := 12.0
	var dur := 4.0
	var uzak := O.kamera_uzak(at)
	var yog := 260 if uzak < 35.0 else (150 if uzak < 70.0 else 70)
	_yagmur(v, at + Vector3.UP * 16.0, r, yog, dur)
	_iz(v, at, r * 2.1, dur + 3.0)
	pj.every(dur, 0.08, func(_i, _k):
		var q = at + Vector3(randf_range(-r, r), 0, randf_range(-r, r))
		if uzak < 70.0:
			_halka(v, pj.gp(q) + Vector3.UP * 0.03, randf_range(0.7, 1.3)), Callable())
	pj.every(dur, 0.12, func(i, _k):
		if i % 4 == 0:
			for e in pj.enemies_near(c, at, r):
				if pj.live(e):
					pj.hit(c, e.global_position + Vector3.UP, e.radius + 0.3, pj.inf(c, "ukojizai_no_jutsu", 0.0, {"knock": 0.5, "kind": "light", "element": "suiton"})), Callable())
	pj.every(4.0, 0.4, func(_i, _k):
		for e in pj.enemies_near(c, at, 12.0):
			if pj.live(e):
				_arayici(pj, v, e)
				pj.hit(c, e.global_position + Vector3.UP, e.radius + 0.3, pj.inf(c, "ukojizai_no_jutsu", 0.3, {"knock": 1.0, "kind": "light", "element": "suiton"})), Callable())
	Sfx.play("water", at, 0.6)


## Çakralı damla: hedefin 10 m üstünde üç çizgi tek iğneye birleşir, 0.18 sn'de iner, değince yıldız gibi dağılır
static func _arayici(pj, v: Dictionary, e: Node3D) -> void:
	var dr := O.mi(v, "arayici", O.su("K", 0.55), {"akis": 6.0, "dalga": 0.0, "kopuk": 1.3})
	O.sahne().add_child(dr)
	var bas: Vector3 = e.global_position + Vector3.UP * 10.0
	var goal: Vector3 = e.global_position + Vector3.UP * 1.2
	dr.global_position = bas
	dr.scale = Vector3(1.4, 1.6, 1.4)
	O.surec(dr, 0.18, func(x: float):
		var u := x / 0.18
		dr.global_position = bas.lerp(goal, u * u)   # hızlanarak iner (eski EASE_IN)
		# yan çizgiler iğneye toplanır: en daralır, boy uzar
		dr.scale = Vector3(1.4 - 0.6 * u, 1.6 + 0.6 * u, 1.4 - 0.6 * u))
	dr.tree_exiting.connect(func():
		if not dr.is_inside_tree():
			return
		var pos: Vector3 = dr.global_position
		(func(): _dagil(v, pos)).call_deferred())   # ağaç kurulurken eklenemez: bir sonraki adıma ertele
	Sfx.play("water", bas, 2.2, 0.25)


static func _dagil(v: Dictionary, p: Vector3) -> void:
	var g := O.mi(v, "dagil", O.su("K", 0.55), {"akis": 2.0, "dalga": 0.0, "salinim": 0.04, "kopuk": 1.2})
	O.sahne().add_child(g)
	g.global_position = p
	g.rotation = Vector3(randf_range(-0.25, 0.25), randf() * TAU, randf_range(-0.25, 0.25))
	O.surec(g, 0.4, func(x: float):
		var u := x / 0.4
		var e := 1.0 - pow(1.0 - clampf(u / 0.25, 0.0, 1.0), 3.0)
		g.scale = Vector3(0.2 + 0.9 * e + 0.15 * u, 0.6 + 0.6 * e - 0.4 * u, 0.2 + 0.9 * e + 0.15 * u)
		g.set_instance_shader_parameter("sonum", clampf((u - 0.3) / 0.7, 0.0, 1.0)))
	var d := O.damla(8, 0.15, Vector3.UP, 85.0, 1.5, 3.5, ["D9ECEE", "8BAFBF"], true)
	O.sahne().add_child(d)
	d.global_position = p
	d.get_tree().create_timer(1.0).timeout.connect(d.queue_free)
	Sfx.play("water", p, 2.4, 0.35)
