extends RefCounted
## Suiton: Haran Banshō v2 (Suiton rehberi kart 092): birbirini kesen dalga sırtlarından çalkantılı alan.
## Oynanış eskisiyle birebir (suiton_g5.haran_bansho + SuitonFXD._jet): meşguliyet 1.2, sarsıntı 0.9; 0.2 + k*0.3 sn'de (k = 0..3) rastgele
## açıyla dört yöne dört su atımı (yapandan 1.5 m dışarı, 0.6 m yukarıdan, hafif yukarı; hız 18, yarıçap 1.3, ömür 0.7;
## hasar 0.35 savurma 12 kaldırma 4 ağır, savurma yönü atımın yönü).
## Görsel: plan/blender/suiton/v2/suiton_haran_bansho.py → data/fx_suiton_haran_bansho.bin. Yapanın altında koyu göl döner; her atım
## yerden yükselen kıvrık kırılan bir sırt taşır; farklı dalgaların sırtları karşılaşınca kesişim yukarı sıçrar; atım bitince dik serpinti;
## sonda tam halka değil, birbirini kesen sönüm yayları.

const ID := "suiton_haran_bansho"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")


static func _duz(v: Vector3) -> Vector3:
	v.y = 0.0
	return v.normalized() if v.length() > 0.01 else Vector3.FORWARD


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 1.2)
	var at: Vector3 = pj.gp(c.global_position)
	var f := _duz(pj.fwd(c, t))
	var W := O.su("W")
	_havuz(v, W, at, f)
	var canli: Array = []      # [mermi, dalga no]
	var esler := {}            # kesişen çiftler (bir kez sıçrar)
	var H := {"c": c}          # sonra çalışan kapanışlar yapanı doğrudan tutmaz (silinmiş yakalama)
	for k in 4:
		pj.after(0.2 + k * 0.3, func():
			var a0 := randf() * TAU
			var cc: Node3D = H["c"] if is_instance_valid(H["c"]) else null
			for i in 4:
				var a := a0 + i * TAU / 4.0
				var dir := Vector3(cos(a), 0, sin(a))
				if pj.live(cc):
					var kok := _sirt(v, W, k)
					var pr = pj.shot(cc, at + dir * 1.5 + Vector3.UP * 0.6, (dir + Vector3.UP * 0.15).normalized(), 18.0, kok,
						pj.inf(cc, ID, 0.35, {"knock": 12.0, "launch": 4.0, "kind": "heavy", "element": "suiton", "dir": dir}), null, false, 0.7, func(p, _h):
						_carp(pj, v, W, p, dir))
					pr.radius = maxf(0.5, 1.3)
					canli.append([pr, k])
					var yas := [0.0, 0.0]
					pr.on_tick = func(p, dt: float) -> void:
						yas[0] += dt
						_ucus(pj, p, kok, v, W, yas, dt, k, canli, esler)
			Sfx.play("water", at, 0.75 + k * 0.12, 0.75))   # birbirine cevap veren dalga sesleri
	pj.shake(0.9)
	Sfx.play("water", at, 0.6)
	# bitiş: birbirini kesen sönüm yayları (yapanın çevresinde, farklı merkezli)
	pj.after(1.6, func():
		for i in 4:
			var m := at + Vector3(randf_range(-3.5, 3.5), 0.05, randf_range(-3.5, 3.5))
			var y := O.mi(v, "yay", W, {"akis": 1.0, "dalga": 0.03})
			O.sahne().add_child(y)
			y.global_position = pj.gp(m) + Vector3(0, 0.03, 0)
			y.rotation.y = randf() * TAU
			var r0 := randf_range(1.2, 2.0)
			O.surec(y, 1.3, func(x: float):
				var u := 1.0 - pow(1.0 - x / 1.3, 2.0)
				y.scale = Vector3(r0 + 2.6 * u, 1.0 - 0.6 * u, r0 + 2.6 * u)
				y.set_instance_shader_parameter("sonum", clampf((x - 0.3) / 1.0, 0.0, 1.0))))


## Yapanın altındaki koyu göl: 0.2 sn'de yayılır, döner, 2 sn sonra kıyıdan içe çekilir; ıslak iz 9 m, 5 sn
static func _havuz(v: Dictionary, W: Material, at: Vector3, f: Vector3) -> void:
	var h := O.mi(v, "havuz", W, {"akis": 0.8, "dalga": 0.04, "kopuk": 1.0})
	O.sahne().add_child(h)
	h.global_position = at + Vector3(0, 0.03, 0)
	O.surec(h, 2.0, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.2, 0.0, 1.0), 2.0)
		h.scale = Vector3(4.5 * (0.3 + 0.7 * u), 1.0, 4.5 * (0.3 + 0.7 * u))
		h.rotation.y = -x * 2.2
		h.set_instance_shader_parameter("sonum", clampf((x - 1.5) / 0.5, 0.0, 1.0)))
	O.YI.ekle(at, 4.5, O.YI.SU, 5.0)
	if WaterWaves.ground_on_water(at, 4.5, "water"):
		return
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = (v.get("t", {}) as Dictionary).get("islak")
	dc.size = Vector3(9.0, 3.0, 9.0)
	dc.upper_fade = 0.5
	dc.lower_fade = 0.5
	dc.distance_fade_enabled = true
	dc.distance_fade_begin = 70.0
	dc.distance_fade_length = 20.0
	O.sahne().add_child(dc)
	dc.global_position = at + Vector3(0, 0.4, 0)
	dc.rotation.y = atan2(-f.x, -f.z)
	var tw := dc.create_tween()
	tw.tween_interval(3.0)
	tw.tween_property(dc, "modulate:a", 0.0, 2.0)
	tw.tween_callback(dc.queue_free)


## Atımın taşıdığı sırt (-Z ileri); iki biçim dalgalara göre değişir
static func _sirt(v: Dictionary, W: Material, k: int) -> Node3D:
	var kok := Node3D.new()
	var s := O.mi(v, "sirt%d" % (k % 2), W, {"akis": 2.4, "dalga": 0.07, "salinim": 0.12, "kopuk": 1.0})
	s.name = "s"
	s.scale = Vector3(0.6, 0.15, 0.6)
	kok.add_child(s)
	return kok


## Her kare: sırt yerden kalkar (0.15 sn), yol boyunca genişler, ömrünün son 0.3 sn'sinde dudaktan erir; farklı dalganın sırtıyla
## karşılaşınca kesişim noktasından dik serpinti; yerde çimen dalga yönüne yatar, suda halka
static func _ucus(pj, p, kok: Node3D, v: Dictionary, W: Material, yas: Array, dt: float, k: int, canli: Array, esler: Dictionary) -> void:
	var t: float = yas[0]
	var s: MeshInstance3D = kok.get_node_or_null("s")
	if s == null:
		return
	var u := 1.0 - pow(1.0 - clampf(t / 0.15, 0.0, 1.0), 2.0)
	var gen := 1.0 + 0.35 * clampf(t / 1.2, 0.0, 1.0)
	s.scale = Vector3(gen, maxf(0.15, u) * (1.0 + 0.08 * sin(t * 11.0 + k)), lerpf(0.6, 1.0, u))
	s.set_instance_shader_parameter("sonum", clampf(1.0 - float(p.life) / 0.3, 0.0, 1.0))
	var pos: Vector3 = p.global_position
	# atım hafif yukarı gider (vuruş aynı); dalga ise zeminde / su yüzeyinde yürür, havada asılı kalmaz
	var taban := Game.ground_height(pos.x, pos.z)
	var su_y := WaterWaves.surface_at(pos, 2.0)
	if not is_nan(su_y):
		taban = maxf(taban, su_y)
	s.global_position = Vector3(pos.x, taban - 0.05, pos.z)
	for o in canli:
		if o[1] == k or not is_instance_valid(o[0]) or o[0] == p:
			continue
		var q: Vector3 = (o[0] as Node3D).global_position
		if pos.distance_squared_to(q) < 2.6 * 2.6:
			var key := "%d_%d" % [mini(p.get_instance_id(), o[0].get_instance_id()), maxi(p.get_instance_id(), o[0].get_instance_id())]
			if not esler.has(key):
				esler[key] = true
				_sicra(pj, v, W, (pos + q) * 0.5, 0.85)
	yas[1] += dt
	if yas[1] > 0.1:
		yas[1] = 0.0
		var wl := WaterWaves.surface_at(pos, 2.0)
		if not is_nan(wl):
			WaterWaves.react(Vector3(pos.x, wl, pos.z), 1.2, "water")
		else:
			var yer := Game.terrain_height(pos.x, pos.z)
			if pos.y - yer < 2.5:
				O.YI.ekle(Vector3(pos.x, yer, pos.z), 1.6, O.YI.RUZGAR, 0.6, -p.global_basis.z, 0.9)


## Atım sonu: dik serpinti + kopan damlalar
static func _carp(pj, v: Dictionary, W: Material, p: Vector3, dir: Vector3) -> void:
	_sicra(pj, v, W, p, 1.0)
	if O.kamera_uzak(p) < 45.0:
		var dm := O.damla(10 if O.kamera_uzak(p) < 20.0 else 4, 0.6, (Vector3.UP * 1.5 + dir).normalized(), 40.0, 4.0, 7.0, ["C3F4FA", "289BBF"])
		O.sahne().add_child(dm)
		dm.global_position = p + Vector3.UP * 0.5
		dm.get_tree().create_timer(1.3).timeout.connect(dm.queue_free)


static func _sicra(pj, v: Dictionary, W: Material, p: Vector3, s: float) -> void:
	var g: Vector3 = pj.gp(p)
	var yer := g if p.y - g.y < 2.5 else p
	var sc := O.mi(v, "sicra", W, {"akis": -2.0, "dalga": 0.05, "salinim": 0.08})
	O.sahne().add_child(sc)
	sc.global_position = yer
	sc.rotation.y = randf() * TAU
	O.surec(sc, 0.75, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.14, 0.0, 1.0), 2.0)
		sc.scale = Vector3(s * (0.7 + 0.5 * u), s * maxf(0.05, u * (1.0 - 0.3 * clampf((x - 0.3) / 0.45, 0.0, 1.0))), s * (0.7 + 0.5 * u))
		sc.set_instance_shader_parameter("sonum", clampf((x - 0.25) / 0.5, 0.0, 1.0)))
	Sfx.play("water", yer, randf_range(1.0, 1.3), 0.4)
