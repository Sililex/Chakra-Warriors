extends RefCounted
## Suiton: Daikaisuidan v2 (Suiton rehberi kart 091): uçuşta ağır, çarpınca sele açılan dev kütle.
## Oynanış eskisiyle birebir (suiton_g5.daikaisuidan + SuitonFXD._jet): meşguliyet 1.0, hedef menzili 28, 0.4 sn sonra ağızdan mermi
## (hız 18, yarıçap 2.6, ömür 2.0, güdüm dönüşü 1.5, hasar 1.6 savurma 18 kaldırma 4 ağır), çarpınca 6 m alana 0.6 hasar (savurma 14), sarsıntı 0.8.
## Görsel: plan/blender/suiton/v2/suiton_daikaisuidan.py → data/fx_suiton_daikaisuidan.bin. Hazırlıkta ağızdan dar sap ön hazneyi doldurur;
## uçuşta önü basık, karnı sarkık kütlenin yüzeyi önden arkaya kayar, arkadan ağır damlalar kopar; çarpınca alt kabuk yarılır,
## taç kalkar ve geniş akıntı dilleri zemine yayılır (yayılma yalnız çarpmadan sonra).

const ID := "suiton_daikaisuidan"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")


static func _duz(v: Vector3) -> Vector3:
	v.y = 0.0
	return v.normalized() if v.length() > 0.01 else Vector3.FORWARD


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 1.0)
	var H := {"c": c, "t": pj.tg(c, t, 28.0)}   # sonra çalışan kapanışlar düğümü doğrudan tutmaz (silinmiş yakalama)
	var W := O.su("W")
	# hazırlık 0-0.4 sn: ağızdan dar sap uzar, önündeki hazne dolarak şişer
	var hz := Node3D.new()
	O.sahne().add_child(hz)
	var sap := O.mi(v, "sap", W, {"akis": -3.0, "dalga": 0.02})
	var hazne := O.mi(v, "govde", W, {"akis": 2.5, "dalga": 0.08, "kopuk": 0.6})
	hz.add_child(sap)
	hz.add_child(hazne)
	hazne.scale = Vector3.ONE * 0.02
	Sfx.play("water", c.global_position, 0.55, 0.7)
	O.surec(hz, 0.4, func(x: float):
		var cc: Node3D = H["c"] if is_instance_valid(H["c"]) else null
		if cc == null:
			return
		var u := x / 0.4
		var mo: Vector3 = pj._mouth_pos(cc)
		var fd: Vector3 = cc.face_dir()
		var hp := mo + fd * (0.5 + 1.3 * u)
		var s := 0.05 + 0.25 * u * u
		hazne.global_position = hp
		hazne.look_at(hp + fd, Vector3.UP)
		hazne.scale = Vector3(1.0 + 0.15 * sin(x * 30.0), 1.0 - 0.1 * sin(x * 30.0), 1.0) * s
		var arka := hp - fd * 2.1 * s
		var ln := maxf(0.05, mo.distance_to(arka))
		sap.global_position = mo
		if ln > 0.06:
			sap.look_at(arka, Vector3.UP)
		sap.scale = Vector3(1.0 + 1.2 * u, 1.0 + 1.2 * u, ln))
	pj.after(0.4, func():
		var cc: Node3D = H["c"] if is_instance_valid(H["c"]) else null
		if not pj.live(cc):
			return
		var tt = H["t"] if is_instance_valid(H["t"]) else null
		var mo: Vector3 = pj._mouth_pos(cc)
		var d: Vector3 = pj.aim_at(cc, tt, mo)
		var kok := _govde(v, W)
		var yas := [0.0, 0.0, 0.0]
		var pr = pj.shot(cc, mo, d, 18.0, kok, pj.inf(cc, ID, 1.6, {"knock": 18.0, "launch": 4.0, "kind": "heavy", "element": "suiton"}), tt, false, 2.0, func(p, _h):
			_patla(pj, v, W, p, d)
			if is_instance_valid(H["c"]):
				pj.hit(H["c"], p, 6.0, pj.inf(H["c"], ID, 0.6, {"knock": 14.0, "kind": "heavy", "element": "suiton"}))
			pj.shake(0.8))
		pr.radius = maxf(0.5, 2.6)
		pr.homing_turn = 1.5
		# ağızdan kopan boyun: gövde 0.25 sn'de tam boya gelir, sap incelip kopar
		var sp2 := O.mi(v, "sap", W, {"akis": -4.0, "dalga": 0.03})
		O.sahne().add_child(sp2)
		H["p"] = pr
		O.surec(sp2, 0.35, func(x: float):
			if not is_instance_valid(H["p"]) or not is_instance_valid(H["c"]):
				sp2.visible = false
				return
			var m: Vector3 = pj._mouth_pos(H["c"])
			var pq = H["p"]
			var arka: Vector3 = pq.global_position + pq.global_basis.z * 2.6 * minf(1.0, 0.35 + x / 0.25)
			var ln := maxf(0.05, m.distance_to(arka))
			sp2.global_position = m
			if ln > 0.06:
				sp2.look_at(arka, Vector3.UP)
			var k := 2.2 * (1.0 - x / 0.35)
			sp2.scale = Vector3(k, k, ln)
			sp2.set_instance_shader_parameter("sonum", clampf((x - 0.15) / 0.2, 0.0, 1.0)))
		pr.on_tick = func(p, dt: float) -> void:
			yas[0] += dt
			_ucus(p, kok, v, W, yas, dt)
		Sfx.play("whoosh", mo, 0.45, 0.9)
		Sfx.play("water", mo, 0.6, 0.8))


## Uçan kütle (-Z ileri): gövde + kuyruk dilleri; gerçek mermi yarıçapı 2.6 = gövde yarıçapı
static func _govde(v: Dictionary, W: Material) -> Node3D:
	var kok := Node3D.new()
	var g := Node3D.new()
	g.name = "g"
	kok.add_child(g)
	g.add_child(O.mi(v, "govde", W, {"akis": 2.2, "dalga": 0.14, "kopuk": 1.0}))
	var ky := O.mi(v, "kuyruk", W, {"akis": 3.0, "dalga": 0.06, "salinim": 0.22})
	ky.name = "ky"
	g.add_child(ky)
	g.scale = Vector3.ONE * 0.3
	var a := AudioStreamPlayer3D.new()
	a.stream = Sfx._pick("water")
	a.unit_size = 8.0
	a.volume_db = linear_to_db(maxf(0.01, float(Game.settings.get("sfx", 1.0)) * 0.6))
	a.pitch_scale = 0.5
	a.autoplay = true
	kok.add_child(a)
	return kok


## Her kare: ilk 0.25 sn beslenip büyür, ağırlık salınımı (önü basık, karnı sarkar), arkadan kopan ağır damlalar, yerde / suda iz
static func _ucus(p, kok: Node3D, v: Dictionary, W: Material, yas: Array, dt: float) -> void:
	var t: float = yas[0]
	var g: Node3D = kok.get_node_or_null("g")
	if g == null:
		return
	var b := 1.0 - pow(1.0 - clampf(t / 0.25, 0.0, 1.0), 3.0)
	var s := lerpf(0.3, 1.0, b)
	var w := sin(t * 7.0) * 0.05
	g.scale = Vector3(s * (1.0 + w), s * (1.0 - w * 0.8), s * (1.0 - w * 0.5))
	g.position = Vector3(0, -0.12 * sin(t * 3.5), 0)
	var pos: Vector3 = p.global_position
	var geri: Vector3 = p.global_basis.z
	var uzak := O.kamera_uzak(pos)
	yas[1] += dt
	if yas[1] > (0.07 if uzak < 25.0 else 0.2) and t > 0.15 and uzak < 60.0:
		yas[1] = 0.0
		var dm := O.mi(v, "damla", W, {"dalga": 0.0, "kopuk": 0.8})
		O.sahne().add_child(dm)
		var yan: Vector3 = p.global_basis.x * randf_range(-1.6, 1.6)
		dm.global_position = pos + geri * randf_range(1.5, 3.5) + yan + Vector3(0, randf_range(-2.0, -0.8), 0)
		var hz := [-geri * 6.0 + Vector3(randf_range(-1, 1), randf_range(-1.0, 0.5), randf_range(-1, 1))]
		var sk := randf_range(0.8, 1.6)
		dm.scale = Vector3.ONE * sk
		O.surec(dm, 0.6, func(x: float):
			var d2 := _dt(dm)
			hz[0] += Vector3(0, -14.0 * d2, 0)
			var h: Vector3 = hz[0]
			dm.global_position += h * d2
			if h.length() > 0.5:
				dm.look_at(dm.global_position + h, Vector3.UP if absf(h.normalized().y) < 0.95 else Vector3.RIGHT)
			dm.set_instance_shader_parameter("sonum", clampf((x - 0.35) / 0.25, 0.0, 1.0)))
	yas[2] += dt
	if yas[2] > 0.09:
		yas[2] = 0.0
		var wl := WaterWaves.surface_at(pos, 3.5)
		if not is_nan(wl):
			WaterWaves.react(Vector3(pos.x, wl, pos.z), 2.0, "water")
		else:
			var yer := Game.terrain_height(pos.x, pos.z)
			if pos.y - yer < 4.0:
				O.YI.ekle(Vector3(pos.x, yer, pos.z), 2.8, O.YI.RUZGAR, 0.7, -geri, 1.0)


static func _dt(n: Node) -> float:
	return n.get_process_delta_time() if n.is_inside_tree() else 1.0 / 60.0


## Çarpma: +0-0.06 ön ezilir; +0.06-0.22 alt kabuk yarılır, taç kalkar, akıntı dilleri yayılmaya başlar; +0.22-0.7 ağır damlalar düşer;
## akıntılar 2.5 sn yerde kalıp çekilir, ıslak iz 6 sn
static func _patla(pj, v: Dictionary, W: Material, p: Vector3, d: Vector3) -> void:
	var g: Vector3 = pj.gp(p)
	var yerde := p.y - g.y < 4.5
	var uzak := O.kamera_uzak(p)
	var ileri := d.normalized() if d.length() > 0.01 else Vector3.FORWARD
	# ezilen ön
	var ez := Node3D.new()
	O.sahne().add_child(ez)
	ez.global_position = p
	ez.look_at(p + ileri, Vector3.UP if absf(ileri.y) < 0.95 else Vector3.RIGHT)
	var eg := O.mi(v, "govde", W, {"akis": 3.0, "dalga": 0.2})
	ez.add_child(eg)
	O.surec(ez, 0.3, func(x: float):
		var u := clampf(x / 0.06, 0.0, 1.0)
		ez.scale = Vector3(1.0 + 0.35 * u, 1.0 + 0.2 * u - 0.5 * clampf((x - 0.06) / 0.2, 0.0, 1.0), 1.0 - 0.55 * u)
		eg.set_instance_shader_parameter("sonum", clampf((x - 0.05) / 0.25, 0.0, 1.0)))
	# alt kabuk yaprakları: merkezden dışa açılıp yere çöker
	var kk := Node3D.new()
	O.sahne().add_child(kk)
	kk.global_position = p
	kk.rotation.y = atan2(-ileri.x, -ileri.z)
	var yap: Array = []
	for i in 3:
		var pv := Node3D.new()
		pv.rotation.y = i * TAU / 3.0 + randf_range(-0.2, 0.2)
		kk.add_child(pv)
		var kb := O.mi(v, "kabuk", W, {"akis": 1.5, "dalga": 0.1})
		pv.add_child(kb)
		yap.append([pv, kb])
	O.surec(kk, 0.8, func(x: float):
		var u := clampf((x - 0.04) / 0.5, 0.0, 1.0)
		var e := 1.0 - pow(1.0 - u, 2.0)
		kk.global_position = p.lerp(Vector3(p.x, g.y + 0.6, p.z), e) if yerde else p
		for q in yap:
			var pv: Node3D = q[0]
			pv.rotation.x = -deg_to_rad(75.0) * e
			pv.scale = Vector3(1.0 + 0.5 * e, 1.0 - 0.4 * e, 1.0 + 0.5 * e)
			(q[1] as MeshInstance3D).set_instance_shader_parameter("sonum", clampf((x - 0.25) / 0.55, 0.0, 1.0)))
	if yerde:
		var on := WaterWaves.ground_on_water(g, 6.5, "water")
		# temas tacı
		var tc := O.mi(v, "tac", W, {"akis": -1.5, "dalga": 0.08, "salinim": 0.1})
		O.sahne().add_child(tc)
		tc.global_position = g
		tc.rotation.y = randf() * TAU
		O.surec(tc, 0.9, func(x: float):
			var u := clampf((x - 0.04) / 0.2, 0.0, 1.0)
			var r := 1.8 + 1.4 * (1.0 - pow(1.0 - clampf(x / 0.6, 0.0, 1.0), 2.0))
			var h := sin(clampf((x - 0.04) / 0.7, 0.0, 1.0) * PI) * 1.9
			tc.scale = Vector3(r, maxf(0.02, h * u), r)
			tc.set_instance_shader_parameter("sonum", clampf((x - 0.4) / 0.5, 0.0, 1.0)))
		# akıntı dilleri: çoğu ileri (itiş yönü), biri iki geri
		var a0 := atan2(-ileri.x, -ileri.z)
		var n := 5 if uzak < 50.0 else 3
		for i in n:
			var ak := O.mi(v, "akinti", W, {"akis": 1.4, "dalga": 0.03, "kopuk": 1.0})
			O.sahne().add_child(ak)
			ak.global_position = g + Vector3(0, 0.04, 0)
			var aci := a0 + (lerpf(-1.3, 1.3, float(i) / maxf(1.0, n - 2)) if i < n - 1 else PI + randf_range(-0.6, 0.6))
			ak.rotation.y = aci + randf_range(-0.15, 0.15)
			var boy := randf_range(0.85, 1.1) * (1.0 if i < n - 1 else 0.6)
			var gen := randf_range(0.9, 1.25)
			ak.scale = Vector3(gen, 1.0, 0.05)
			O.surec(ak, 4.0, func(x: float):
				var u := 1.0 - pow(1.0 - clampf((x - 0.06) / 0.7, 0.0, 1.0), 2.4)
				var cek := clampf((x - 2.5) / 1.5, 0.0, 1.0)
				ak.scale = Vector3(gen * (0.6 + 0.4 * u), 1.0 - 0.6 * cek, maxf(0.05, boy * u))
				ak.set_instance_shader_parameter("sonum", cek))
		O.YI.ekle(g, 6.5, O.YI.SU, 6.0, ileri, 1.0)
		if not on:
			var dc := Decal.new()
			dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
			dc.texture_albedo = (v.get("t", {}) as Dictionary).get("islak")
			dc.size = Vector3(13.0, 4.0, 13.0)
			dc.upper_fade = 0.5
			dc.lower_fade = 0.5
			dc.distance_fade_enabled = true
			dc.distance_fade_begin = 70.0
			dc.distance_fade_length = 20.0
			O.sahne().add_child(dc)
			dc.global_position = g + Vector3(0, 0.5, 0)
			dc.rotation.y = a0
			dc.modulate.a = 0.0
			var tw := dc.create_tween()
			tw.tween_interval(0.15)
			tw.tween_property(dc, "modulate:a", 1.0, 0.4)
			tw.tween_interval(3.6)
			tw.tween_property(dc, "modulate:a", 0.0, 2.0)
			tw.tween_callback(dc.queue_free)
	# ağır damlalar önce düşer
	var dm := O.damla(30 if uzak < 20.0 else (12 if uzak < 50.0 else 4), 1.6, Vector3.UP, 70.0, 5.0, 10.0, ["C3F4FA", "289BBF"])
	(dm.process_material as ParticleProcessMaterial).scale_min = 1.2
	(dm.process_material as ParticleProcessMaterial).scale_max = 2.6
	O.sahne().add_child(dm)
	dm.global_position = (g if yerde else p) + Vector3.UP * 1.5
	dm.emitting = true
	dm.get_tree().create_timer(1.6).timeout.connect(dm.queue_free)
	Sfx.play("water", p, 0.55, 1.0)
	Sfx.play("boom", p, 0.5, 0.35)
