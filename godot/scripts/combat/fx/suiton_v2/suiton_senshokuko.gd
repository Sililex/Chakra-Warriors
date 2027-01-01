extends RefCounted
## Suiton: Senshokukō v2 (Suiton rehberi kart 030, palet D): ufka uzanan üst üste yüzgeç sıraları.
## Oynanış eskisiyle birebir (suiton_g6.senshokuko): duvar atanın 4 m önünden 2.4 sn'de 30 m ilerler (1/30 sn tik, merkez atanın o anki
## konumundan), 15 m içinde ve duvar ekseninden 5 m'den yakın rakipler 0.5 m sürüklenir, 0.4 sn yavaş, 0.4 sn'de bir ısırık (hasar 0.18,
## itme 3); meşguliyet 0.8, ağır çekim 0.55 / 0.35 sn, sarsıntı 0.8. Dekoratif avcıların fiziği / sesi yok.
## Görsel: plan/blender/suiton/v2/suiton_senshokuko.py → data/fx_suiton_senshokuko.bin. Önce yüzeyde paralel V izleri açılır, kırılan
## su duvarı kabarır; önde tam köpekbalıkları tepeden sıçrayıp dalar, arka eğimde sırt + yüzgeç sıraları, en geride ritmi farklı köpük
## sıraları; hepsi her karede. Bitişte duvar öne çöker, parçalı köpük çizgili sel kalır. Tek geniş ses katmanı.

const ID := "suiton_senshokuko"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")


static func _duz(v: Vector3) -> Vector3:
	v.y = 0.0
	return v.normalized() if v.length() > 0.01 else Vector3.FORWARD


static func _slowmo(h: Node, s: float, real_dur: float) -> void:
	if Combat.base_time_scale < 0.99:
		return
	Combat.base_time_scale = s
	Engine.time_scale = s
	h.get_tree().create_timer(real_dur, true, false, true).timeout.connect(func():
		if absf(Combat.base_time_scale - s) < 0.001:
			Combat.base_time_scale = 1.0)


static func _iz(v: Dictionary, at: Vector3, boy: Vector2, sn: float, f: Vector3) -> void:
	var tx = (v.get("t", {}) as Dictionary).get("islak")
	if tx == null:
		return
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = tx
	dc.size = Vector3(boy.x, 4.0, boy.y)
	dc.cull_mask = 0xFFFFF
	O.sahne().add_child(dc)
	dc.global_position = at + Vector3.UP * 1.0
	dc.global_basis = Basis.looking_at(f, Vector3.UP)
	var tw := dc.create_tween()
	tw.tween_interval(maxf(0.1, sn - 1.5))
	tw.tween_property(dc, "modulate:a", 0.0, 1.5)
	tw.tween_callback(dc.queue_free)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var d = pj.fwd(c, t)
	var f := _duz(d)
	var root := Node3D.new()
	O.sahne().add_child(root)
	root.global_position = pj.gp(c.global_position + d * 4.0)
	root.global_basis = Basis.looking_at(f, Vector3.UP)
	var R := {"root": root}   # geç çalışan işlevler kökü buradan okur
	_kur(v, root)
	pj.busy(c, 0.8)
	_slowmo(pj, 0.55, 0.35)
	var bitten = {}
	pj.every(2.4, 1.0 / 30.0, func(i, k):
		var center = pj.gp(c.global_position + d * (4.0 + k * 30.0))
		var rt = R.root
		if is_instance_valid(rt):
			rt.set_meta("hedef", center)
		if i % 12 == 6:
			_iz(v, center - f * 2.0, Vector2(30.0, 9.0), 5.0, f)
		if i % 9 == 4 and O.kamera_uzak(center) < 60.0:
			var sp := O.damla(18, 6.0, (f + Vector3.UP * 1.3).normalized(), 35.0, 3.0, 6.0, ["ADF4EF", "258BAA"], true)
			(sp.process_material as ParticleProcessMaterial).emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
			(sp.process_material as ParticleProcessMaterial).emission_box_extents = Vector3(12.0, 0.3, 0.5)
			O.sahne().add_child(sp)
			sp.global_position = center + Vector3.UP * 7.2
			sp.global_basis = Basis.looking_at(f, Vector3.UP)
			sp.get_tree().create_timer(1.2).timeout.connect(sp.queue_free)
		for e in pj.enemies_near(c, center, 15.0):
			var vv = e.global_position - center
			if absf(vv.dot(d)) < 5.0:
				e.global_position = pj.gp(e.global_position + d * 0.5)   # sel sürükler
				pj.st(e, "slow", 0.4)
				var key = e.get_instance_id()
				if Time.get_ticks_msec() - int(bitten.get(key, 0)) > 400:
					bitten[key] = Time.get_ticks_msec()
					pj.hit(c, e.global_position + Vector3.UP, 1.0, pj.inf(c, "suiton_senshokuko", 0.18, {"knock": 3.0, "kind": "light", "element": "suiton"})), func():
		var rt = R.root
		if is_instance_valid(rt):
			var g: Vector3 = rt.global_position
			_cok(v, g, f)
			_iz(v, g + f * 2.0, Vector2(34.0, 12.0), 6.0, f)
			rt.set_meta("bitti", true))
	pj.shake(0.8)
	Sfx.play("water", c.global_position, 0.4)


## Duvar + sürü + ses; her karede: kök tik hedefine yumuşak gider, avcılar kendi ritminde
static func _kur(v: Dictionary, root: Node3D) -> void:
	var uzak := O.kamera_uzak(root.global_position)
	var vz := O.mi(v, "v_iz", O.su("D", 0.62), {"akis": 2.0, "dalga": 0.0, "kopuk": 1.0})
	root.add_child(vz)
	var dw := O.mi(v, "dalga", O.su("D", 0.62), {"akis": 3.5, "dalga": 0.18, "salinim": 0.0, "kopuk": 1.0})
	root.add_child(dw)
	dw.scale = Vector3(1, 0.02, 1)
	var avci: Array = []   # [düğüm, tür, x, faz, hız]
	var n_kopek := 6 if uzak < 50.0 else 3
	for i in n_kopek:
		var s := O.mi(v, "kopek", O.su("D"), {"akis": 1.0, "dalga": 0.0, "salinim": 0.12, "kopuk": 1.0})
		s.visible = false
		root.add_child(s)
		avci.append([s, 0, lerpf(-11.0, 11.0, (i + randf_range(0.2, 0.8)) / n_kopek), randf(), randf_range(1.0, 1.3)])
	if uzak < 70.0:
		for i in (18 if uzak < 35.0 else 9):
			var s := O.mi(v, "yuzgec", O.su("D"), {"akis": 0.5, "dalga": 0.0, "salinim": 0.05, "kopuk": 1.0})
			s.visible = false
			root.add_child(s)
			avci.append([s, 1, randf_range(-13.0, 13.0), randf() * TAU, randf_range(2.5, 4.0)])
		for i in 4:
			var s := O.mi(v, "kopuk_sira", O.su("D", 0.6), {"akis": 1.0, "dalga": 0.05, "kopuk": 1.2})
			s.visible = false
			root.add_child(s)
			avci.append([s, 2, -9.0 + i * 6.0 + randf_range(-1, 1), randf() * TAU, randf_range(1.5, 2.6)])
	var a := AudioStreamPlayer3D.new()
	a.stream = Sfx._pick("water")
	a.unit_size = 14.0
	a.volume_db = linear_to_db(maxf(0.01, float(Game.settings.get("sfx", 1.0)) * 0.8))
	a.pitch_scale = 0.55
	a.autoplay = true
	root.add_child(a)
	var st := {"t": 0.0, "son": -1.0}
	root.create_tween().tween_method(func(_z: float):
		var dt := root.get_process_delta_time()
		st.t = float(st.t) + dt
		var x: float = st.t
		if root.has_meta("hedef"):
			var hd: Vector3 = root.get_meta("hedef")
			root.global_position = root.global_position.lerp(hd, 1.0 - exp(-dt * 25.0))
		# V izleri 0-0.45 açılır, sonra söner; duvar 0.15-0.45 kabarır
		vz.scale = Vector3.ONE * (0.4 + 0.6 * clampf(x / 0.45, 0.0, 1.0))
		vz.set_instance_shader_parameter("sonum", clampf((x - 0.45) / 0.4, 0.0, 1.0))
		var kab := clampf((x - 0.15) / 0.3, 0.0, 1.0)
		var bit := root.has_meta("bitti")
		if bit and float(st.son) < 0.0:
			st.son = x
		var cok := clampf((x - float(st.son)) / 0.5, 0.0, 1.0) if float(st.son) >= 0.0 else 0.0
		dw.scale = Vector3(1.0 + 0.1 * cok, maxf(0.02, (1.0 - pow(1.0 - kab, 3.0)) * (1.0 - 0.9 * cok * cok)), 1.0 + 0.6 * cok)
		dw.position = Vector3(0, 0, -2.5 * cok)
		dw.set_instance_shader_parameter("sonum", cok)
		var gor := kab > 0.8 and cok < 0.4
		for e in avci:
			var s: MeshInstance3D = e[0]
			s.visible = gor
			if not gor:
				continue
			var ph: float = float(e[3]) + x * float(e[4]) * (1.0 if int(e[1]) != 0 else 1.1)
			match int(e[1]):
				0:
					# ön sıra: tepeden öne sıçrayıp dalar (yay boyunca, burun hız yönünde)
					var u := fmod(ph, 1.0)
					var p := Vector3(float(e[2]) + sin(ph * 2.0) * 0.6, 5.5 + 3.2 * sin(u * PI) - 2.5 * u, -(1.0 + 6.0 * u))
					var u2 := minf(u + 0.02, 1.0)
					var p2 := Vector3(float(e[2]) + sin(ph * 2.0) * 0.6, 5.5 + 3.2 * sin(u2 * PI) - 2.5 * u2, -(1.0 + 6.0 * u2))
					s.position = p
					if p2.distance_to(p) > 0.001:
						s.basis = Basis.looking_at(p2 - p, Vector3.UP)
					s.scale = Vector3.ONE * (0.2 + 0.8 * sin(minf(u * 6.0, 1.0) * PI * 0.5)) * (1.0 - smoothstep(0.85, 1.0, u))
				1:
					# orta sıralar: arka eğimde sırt + yüzgeç, ritmik iner çıkar
					var yy := 1.5 + fmod(float(e[3]) * 3.0, 3.5)
					var h := 7.0 * clampf(1.0 - (yy - 0.4) / 7.9, 0.0, 1.0) * 0.85
					s.position = Vector3(float(e[2]) + sin(ph * 0.5) * 0.8, h - 0.25 + 0.3 * sin(ph), yy + 0.3 * sin(ph * 0.7))
					s.basis = Basis.looking_at(Vector3(sin(ph * 0.3) * 0.2, 0.0, -1.0), Vector3.UP)
				2:
					# en geride köpük sıraları: farklı ritimde kabarır, yana kayar
					s.position = Vector3(float(e[2]) + sin(ph * 0.4) * 1.2, 0.25, 8.0 + 1.5 * sin(ph * 0.3))
					s.scale = Vector3(1.0, 0.7 + 0.5 * absf(sin(ph)), 1.0)
		if bit and cok >= 1.0:
			root.queue_free(), 0.0, 30.0, 30.0)


## Çöküş: alçak geniş sel örtüsü (önü parçalı köpük çizgisi) 5 sn kalır, geri çekilerek söner; ağır damlalar
static func _cok(v: Dictionary, g: Vector3, f: Vector3) -> void:
	var s := O.mi(v, "sel", O.su("D", 0.62), {"akis": 1.2, "dalga": 0.05, "kopuk": 1.0})
	O.sahne().add_child(s)
	s.global_position = g + Vector3.UP * 0.03
	s.global_basis = Basis.looking_at(f, Vector3.UP)
	O.surec(s, 5.0, func(x: float):
		var e := 1.0 - pow(1.0 - clampf(x / 0.6, 0.0, 1.0), 2.0)
		s.scale = Vector3(1.0, 0.3 + 0.7 * (1.0 - clampf((x - 1.0) / 4.0, 0.0, 1.0)), 0.5 + 0.5 * e)
		s.set_instance_shader_parameter("sonum", clampf((x - 2.5) / 2.5, 0.0, 1.0)))
	if O.kamera_uzak(g) < 70.0:
		var d := O.damla(40, 8.0, (f + Vector3.UP).normalized(), 60.0, 4.0, 8.0, ["ADF4EF", "258BAA"], true)
		(d.process_material as ParticleProcessMaterial).scale_min = 2.0
		(d.process_material as ParticleProcessMaterial).scale_max = 3.5
		O.sahne().add_child(d)
		d.global_position = g + Vector3.UP * 3.0
		d.get_tree().create_timer(1.8).timeout.connect(d.queue_free)
	Sfx.play("water", g, 0.6, 0.8)
