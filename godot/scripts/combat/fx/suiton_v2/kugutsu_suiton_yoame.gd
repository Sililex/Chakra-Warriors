extends RefCounted
## Kugutsu Suiton: Yōame no Mai v2 (Suiton rehberi kart 096): göğe yükselen jet, tepede açılıp kesici sağanak.
## Oynanış eskisiyle birebir (suiton_g8.kugutsu_suiton_yoame): meşguliyet 0.8, hedef menzili 26 (yoksa 10 m ileri); yapanın 2 m üstünden
## yukarı-öne jet (hız 26, ömür 0.5, yarıçap 0.5, 0.1 hasar); 0.5 sn sonra iki elden alana çakra ipleri (2.5 sn), alana 2.5 sn eğik keskin
## damla; 0.12 sn'lik döngünün her dördüncüsünde 5 m içindekilere 0.4 hasar (savurma 0.5, hafif).
## Görsel: plan/blender/suiton/v2/kugutsu_suiton_yoame.py → data/fx_kugutsu_suiton_yoame.bin. Tek jet (ikinci jet yok), tepede şemsiye gibi
## açılır, aşağı dönen damlalar yassı bıçak biçiminde, düştükleri yerde kısa çizik sıçramalar. Not: oyunda ayrı bir kukla modeli yok;
## jet eskisi gibi yapanın başının üstünden çıkar.

const ID := "kugutsu_suiton_yoame"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")


static func _yatay(v: Vector3) -> Vector3:
	v.y = 0.0
	return v.normalized() if v.length() > 0.001 else Vector3.ZERO


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 26.0)
	var at: Vector3 = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 10.0)
	var o: Vector3 = c.global_position + Vector3.UP * 2.0
	var up: Vector3 = (Vector3.UP + c.face_dir() * 0.4).normalized()
	var J := O.su("J")
	var H := {"c": c}   # sonra çalışan kapanışlar yapanı doğrudan tutmaz (silinmiş yakalama)
	var jet := Node3D.new()
	var fs := O.mi(v, "fiskin", J, {"akis": 5.0, "dalga": 0.04, "salinim": 0.08})
	jet.add_child(fs)
	fs.scale = Vector3(1, 1, 0.2)
	var pr = pj.shot(c, o, up, 26.0, jet, pj.inf(c, ID, 0.1, {"element": "suiton"}), null, false, 0.5, func(p, _h):
		_tepe(v, J, p))
	pr.radius = 0.5
	var yas := [0.0]
	var wf: WeakRef = weakref(fs)
	pr.on_tick = func(_p, dt: float) -> void:
		yas[0] += dt
		var f = wf.get_ref()
		if f != null and is_instance_valid(f):
			(f as Node3D).scale = Vector3(1, 1, minf(1.0, 0.2 + yas[0] * 5.0))
	var lean := _yatay(c.face_dir())
	var uzak := O.kamera_uzak(at)
	pj.after(0.5, func():
		if is_instance_valid(H["c"]):
			for sag in [true, false]:
				_ip(pj, v, H, sag, at + Vector3.UP * 9.0, 2.5)
		_yagmur(pj, v, J, at + Vector3.UP * 16.0 - lean * 3.5, Vector3(5.0, 0.5, 5.0), 70 if uzak < 50.0 else 35, (Vector3.DOWN + lean * 0.22).normalized())
		_islak(v, at)
		pj.every(2.5, 0.1, func(_i, _k):
			if uzak < 55.0:
				var q: Vector3 = pj.gp(at + Vector3(randf_range(-5.0, 5.0), 0, randf_range(-5.0, 5.0)))
				_cizik(v, J, q, lean), Callable())
		pj.every(2.5, 0.12, func(i, _k):
			if i % 4 == 0 and is_instance_valid(H["c"]):
				var cc = H["c"]
				for e in pj.enemies_near(cc, at, 5.0):
					if pj.live(e):
						pj.hit(cc, e.global_position + Vector3.UP, e.radius + 0.3, pj.inf(cc, ID, 0.4, {"knock": 0.5, "kind": "light", "element": "suiton"})), Callable())
		Sfx.play("th_puppet", at, 1.1, 0.5))
	Sfx.play("water", c.global_position, 1.1)
	Sfx.play("th_puppet", c.global_position, 1.3, 0.4)


## Tepe: şemsiye gibi açılan bıçak dilleri, 0.55 sn
static func _tepe(v: Dictionary, J: Material, p: Vector3) -> void:
	var tp := O.mi(v, "tepe", J, {"akis": -2.0, "dalga": 0.04, "salinim": 0.1})
	O.sahne().add_child(tp)
	tp.global_position = p
	tp.rotation.y = randf() * TAU
	O.surec(tp, 0.55, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.18, 0.0, 1.0), 2.0)
		tp.scale = Vector3(0.3 + 1.2 * u, 0.6 + 0.6 * u, 0.3 + 1.2 * u)
		tp.global_position = p + Vector3(0, -1.5 * x * x, 0)
		tp.set_instance_shader_parameter("sonum", clampf((x - 0.2) / 0.35, 0.0, 1.0)))
	Sfx.play("water", p, 1.4, 0.6)


## Elden alana gerilen çakra ipi (her kare elin gerçek yerinden)
static func _ip(pj, v: Dictionary, H: Dictionary, sag: bool, hedef: Vector3, sn: float) -> void:
	var ip := O.mi(v, "ip", O.su(["2F6FB0", "6FC8FF", "E8FBFF"]), {"akis": 6.0, "dalga": 0.0, "kopuk": 1.0})
	O.sahne().add_child(ip)
	ip.visible = false
	O.surec(ip, sn, func(x: float):
		if not is_instance_valid(H["c"]):
			ip.visible = false
			return
		var a: Vector3 = pj.hand_pos(H["c"], sag)
		var ln := a.distance_to(hedef)
		ip.visible = ln > 0.3
		if ip.visible:
			var y := (hedef - a) / ln
			ip.global_transform = Transform3D(Basis.looking_at(y, Vector3.UP if absf(y.y) < 0.98 else Vector3.RIGHT) * Basis.from_scale(Vector3(1, 1, ln * minf(1.0, x / 0.15))), a)
			ip.set_instance_shader_parameter("sonum", clampf((x - sn + 0.3) / 0.3, 0.0, 1.0)))


## Keskin yağmur: yassı bıçak damlalar, eğik düşer, 2.5 sn
static func _yagmur(pj, v: Dictionary, mat: Material, ust: Vector3, kutu: Vector3, n: int, yon: Vector3) -> void:
	var p := GPUParticles3D.new()
	p.amount = n
	p.lifetime = 0.75
	p.local_coords = false
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	p.visibility_aabb = AABB(Vector3(-9, -20, -9), Vector3(18, 22, 18))
	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	pm.emission_box_extents = kutu
	pm.direction = yon
	pm.spread = 2.5
	pm.initial_velocity_min = 22.0
	pm.initial_velocity_max = 27.0
	pm.gravity = Vector3(0, -10.0, 0)
	pm.particle_flag_align_y = true
	pm.scale_min = 0.9
	pm.scale_max = 1.4
	p.process_material = pm
	p.draw_pass_1 = (v.get("m", {}) as Dictionary).get("bicak")
	p.material_override = mat
	p.set_instance_shader_parameter("dalga", 0.0)
	O.sahne().add_child(p)
	p.global_position = ust
	var w: WeakRef = weakref(p)
	pj.after(2.5, func():
		var q = w.get_ref()
		if q != null and is_instance_valid(q):
			q.emitting = false)
	pj.free_after(2.5 + 0.75 + 0.6, p)


## Yerde kısa çizik sıçrama (düşüş eğimi yönünde)
static func _cizik(v: Dictionary, mat: Material, q: Vector3, lean: Vector3) -> void:
	var cz := O.mi(v, "cizik", mat, {"akis": 2.5, "dalga": 0.0})
	O.sahne().add_child(cz)
	cz.global_position = q + Vector3(0, 0.03, 0)
	var yon := lean if lean != Vector3.ZERO else Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)).normalized()
	cz.rotation.y = atan2(-yon.x, -yon.z) + randf_range(-0.5, 0.5)
	var s := randf_range(0.7, 1.3)
	O.surec(cz, 0.35, func(x: float):
		var u := clampf(x / 0.08, 0.0, 1.0)
		cz.scale = Vector3(s, s * u, s * (0.4 + 0.8 * u))
		cz.set_instance_shader_parameter("sonum", clampf((x - 0.12) / 0.23, 0.0, 1.0)))


static func _islak(v: Dictionary, at: Vector3) -> void:
	O.YI.ekle(at, 5.25, O.YI.SU, 6.0)
	if WaterWaves.ground_on_water(at, 5.25, "water"):
		return
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = (v.get("t", {}) as Dictionary).get("islak")
	dc.size = Vector3(10.5, 4.0, 10.5)
	dc.upper_fade = 0.5
	dc.lower_fade = 0.5
	dc.distance_fade_enabled = true
	dc.distance_fade_begin = 70.0
	dc.distance_fade_length = 20.0
	O.sahne().add_child(dc)
	dc.global_position = at + Vector3(0, 0.6, 0)
	dc.rotation.y = randf() * TAU
	dc.modulate.a = 0.0
	var tw := dc.create_tween()
	tw.tween_property(dc, "modulate:a", 1.0, 0.8)
	tw.tween_interval(3.0)
	tw.tween_property(dc, "modulate:a", 0.0, 2.2)
	tw.tween_callback(dc.queue_free)
