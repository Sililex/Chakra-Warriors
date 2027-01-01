extends RefCounted
## Doton: Tobi Tsubute v2 (Doton rehberi kart 033, palet T): havada bekleyip hızlanan AYRI taşlar.
## Oynanış eskisiyle birebir (DotonFXA.tobi_tsubute): meşguliyet 0.9, "cast" 1.3, menzil 22, atanın yerinde yarık bölgesi (1.8),
## sekiz taş 2 m çemberde yerden 1.8 m'ye kalkar, 0.6 sn'de bulundukları yerden hız 28 / ömür 1.4 / güdümlü mermi olur
## (hasar 0.3, itme 5, ağır), sarsıntı 0.4. Görsel: plan/blender/doton/v2/doton_tobi_tsubute.py → data/fx_doton_tobi_tsubute.bin.
## Kalkış: her taş kendi yuvasından tek tek kopar (kabuk levhaları dışa devrilir, alt yüzünde koyu kök), havada hafif yalpalar;
## atışta keskin ileri ivme, yön gerçek hızdan (eski dönüş kaldırıldı, taş uzun ekseniyle uçar ve kendi ekseninde yuvarlanır);
## isabette taş önce kenarından yontulur (yongalar savrulur), az toz.

const ID := "doton_tobi_tsubute"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 0.9)
	pj.anim(c, "cast", 1.3)
	var tt = pj.tg(c, t, 22.0)
	_burst_zone(c.global_position, 1.8)
	var mat := O.tas("T")
	var cp: Vector3 = c.global_position
	O.YI.ekle(pj.gp(cp), 4.0, O.YI.YARIK, 4.0)
	var uzak := O.kamera_uzak(cp)
	var rocks := []
	for k in 8:
		var a := TAU * k / 8.0
		var q: Vector3 = cp + Vector3(cos(a), 0, sin(a)) * 2.0
		var g: Vector3 = pj.gp(q)
		var r := O.mi(v, "tas_ucan%d" % (k % 4), mat, {"evre": k * 1.7})
		var s := randf_range(0.5, 0.8) / 0.5   # eski taş boyu (0.5-0.8) / model yarı boyu
		r.scale = Vector3.ONE * s * 0.55
		O.sahne().add_child(r)
		r.global_position = g - Vector3.UP * 0.5
		r.rotation = Vector3(randf_range(-0.5, 0.5), randf() * TAU, randf_range(-0.5, 0.5))
		rocks.append(r)
		_yuva(v, g, a, k, uzak)
		_kalk(r, g - Vector3.UP * 0.5, q + Vector3.UP * 1.8, k * 0.03)
	pj.shake(0.4)
	Sfx.play("earth", cp, 1.2)
	Sfx.play("step_stone", cp, 0.7, 0.8)   # hafif çakıl yükselişi
	var H := {"c": c, "t": tt}   # sonradan çalışan iş düğümleri sözlükten alır (silinmiş yakalama hatası olmasın)
	pj.after(0.6, func():
		var cc = H["c"]
		var ht = H["t"]
		if ht != null and not is_instance_valid(ht):
			ht = null
		for k in rocks.size():
			var r = rocks[k]
			if not is_instance_valid(r):
				continue
			var from: Vector3 = r.global_position
			var sc: Vector3 = r.scale
			r.queue_free()
			if is_instance_valid(cc) and pj.live(cc):
				var body := Node3D.new()
				var tas := O.mi(v, "tas_ucan%d" % (k % 4), mat, {"evre": k * 1.7})
				tas.scale = sc
				body.add_child(tas)
				var pr = pj.shot(cc, from, pj.aim_at(cc, ht, from), 28.0, body, pj.inf(cc, "doton_tobi_tsubute", 0.3, {"knock": 5.0, "kind": "heavy", "element": "doton"}), ht, false, 1.4, func(p, _h):
					_yont(v, p, body, sc))
				Sfx.play("whoosh", from, 0.7 + k * 0.03, 0.45)
				var acc := {"t": 0.0, "y": 0.0}
				var rol := randf_range(-9.0, 9.0)
				var tas_kutu := [tas]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
				pr.on_tick = func(p2, dt: float) -> void:
					var tas_can = VFX.canli(tas_kutu)
					acc["y"] += dt
					if is_instance_valid(tas_can):
						tas_can.rotation.z += rol * dt   # uzun ekseni etrafında yuvarlanma (yön hızdan)
						# atış anı: kısa geri çekiş → keskin ileri ivme (ilk 0.08 sn boyu uzar)
						var u := clampf(acc["y"] / 0.08, 0.0, 1.0)
						tas_can.scale = sc * Vector3(1.0 - 0.12 * (1.0 - u), 1.0 - 0.12 * (1.0 - u), 1.0 + 0.3 * (1.0 - u))
					acc["t"] += dt
					if acc["t"] > 0.07 and is_instance_valid(p2) and O.kamera_uzak(p2.global_position) < 35.0:
						acc["t"] = 0.0
						var yer := Game.terrain_height(p2.global_position.x, p2.global_position.z)
						if p2.global_position.y - yer < 1.4:   # yere yakın geçişte ayak altında kısa toz
							var tz := O.toz(4, 0.15, Vector3.UP, 40.0, 0.8, 1.8, ["C9A57E", "7A5A45"], true, 0.45)
							O.sahne().add_child(tz)
							tz.global_position = Vector3(p2.global_position.x, yer + 0.05, p2.global_position.z)
							tz.emitting = true
							tz.get_tree().create_timer(0.8).timeout.connect(tz.queue_free))


## Eski "toprak çıkışı" oyun tarafı (DotonFXA._burst_zone birebir: çatlak 2.2 * s, destan ölçeği yok)
static func _burst_zone(pos: Vector3, s: float) -> void:
	var size := 2.2 * s
	if size >= 1.5:
		GroundFX.add(pos, "cracked", size * 0.6, clampf(6.0, 3.0, 5.0))


## Taş tek tek kalkar: önce zeminde titrer, sonra yaylanarak 1.8 m'ye çıkar, havada hafif yalpa (her kare)
static func _kalk(r: MeshInstance3D, p0: Vector3, p1: Vector3, gec: float) -> void:
	var r0 := r.rotation
	var dn := Vector3(randf_range(-1, 1), randf_range(-2, 2), randf_range(-1, 1))
	var ev := randf() * TAU
	var tw := r.create_tween()
	var r_kutu := [r]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	tw.tween_method(func(x: float) -> void:
		var r_can = VFX.canli(r_kutu)
		if not is_instance_valid(r_can):
			return
		var u := clampf((x - gec) / 0.35, 0.0, 1.0)
		# TRANS_BACK benzeri: biraz aşar, geri oturur
		var e := 1.0 + 2.2 * pow(u - 1.0, 3.0) + 1.2 * pow(u - 1.0, 2.0)
		var p := p0.lerp(p1, e if u > 0.0 else 0.0)
		if u >= 1.0:   # havada bekleme: hafif yalpa
			var w := x - gec - 0.35
			p += Vector3(sin(w * 5.0 + ev) * 0.03, sin(w * 7.0 + ev) * 0.06, cos(w * 4.0 + ev) * 0.03)
		r_can.global_position = p
		r_can.rotation = r0 + dn * clampf(x / 0.95, 0.0, 1.0)
		r_can.set_instance_shader_parameter("titre", 0.012 if x < gec + 0.05 else 0.0), 0.0, 0.6, 0.6)
	tw.tween_interval(1.0)   # atış hiç gelmezse (yapan ölürse) taş havada kalmaz
	tw.tween_callback(r.queue_free)


## Yuva: taşın koptuğu yerde kabuk levhaları dışa devrilir (koyu çukur), 2 sn sonra toprağa çöker; kopuşta kırıntılar
static func _yuva(v: Dictionary, g: Vector3, a: float, k: int, uzak: float) -> void:
	var y := O.mi(v, "tas_yuva", O.tas("T"), {}, false)
	O.sahne().add_child(y)
	y.global_position = g
	y.rotation.y = -a + k
	y.scale = Vector3(1.0, 0.05, 1.0)
	O.surec(y, 2.2, func(x: float):
		var u := clampf((x - k * 0.03) / 0.12, 0.0, 1.0)
		var son := clampf((x - 1.8) / 0.4, 0.0, 1.0)
		y.scale = Vector3(1.0, maxf(0.05, u), 1.0) * (1.0 + 0.15 * u)
		y.global_position = g - Vector3.UP * 0.12 * son
		y.set_instance_shader_parameter("sonum", son))
	if uzak < 40.0:
		var tz := O.toz(10 if uzak < 18.0 else 4, 0.3, Vector3.UP, 30.0, 2.5, 5.0, ["C9A57E", "6E5040"], true, 0.7)
		O.sahne().add_child(tz)
		tz.global_position = g + Vector3.UP * 0.1
		tz.emitting = true
		tz.get_tree().create_timer(1.0).timeout.connect(tz.queue_free)


## İsabet: taş çarpma yerinde kalır, önce kenarından yontulur (köşeler önce çözülür), yongalar savrulur, az toz
static func _yont(v: Dictionary, p: Vector3, body: Node3D, sc: Vector3) -> void:
	var ileri := Vector3.FORWARD
	if is_instance_valid(body):
		ileri = -body.global_basis.z
	var kal := O.mi(v, "tas_ucan%d" % randi_range(0, 3), O.tas("T"))
	O.sahne().add_child(kal)
	kal.global_position = p - ileri * 0.2
	if is_instance_valid(body):
		kal.global_basis = body.global_basis.orthonormalized()
	kal.scale = sc
	var k0 := kal.global_position
	O.surec(kal, 0.28, func(x: float):
		kal.set_instance_shader_parameter("sonum", x / 0.28)
		kal.set_instance_shader_parameter("titre", 0.02 * (1.0 - x / 0.28))
		kal.global_position = k0 + ileri * 0.6 * x)
	var uzak := O.kamera_uzak(p)
	var n := 6 if uzak < 20.0 else (3 if uzak < 45.0 else 0)
	for i in n:
		var yg := O.mi(v, "tas_yonga%d" % (i % 3), O.tas("T"), {}, false)
		O.sahne().add_child(yg)
		yg.global_position = p
		yg.scale = Vector3.ONE * randf_range(0.8, 1.4)
		var hz := (-ileri * randf_range(1.0, 2.5) + Vector3(randf_range(-2.5, 2.5), randf_range(2.0, 4.5), randf_range(-2.5, 2.5)))
		var dn := Vector3(randf_range(-12, 12), randf_range(-12, 12), randf_range(-12, 12))
		var st := {"v": hz, "x": 0.0}
		O.surec(yg, 0.8, func(x: float):
			var dt: float = x - st["x"]
			st["x"] = x
			st["v"] += Vector3(0, -18.0, 0) * dt
			var np: Vector3 = yg.global_position + st["v"] * dt
			var yer := Game.terrain_height(np.x, np.z)
			if np.y < yer + 0.03:
				np.y = yer + 0.03
				st["v"] = Vector3(st["v"].x * 0.4, absf(st["v"].y) * 0.25, st["v"].z * 0.4)
			yg.global_position = np
			yg.rotation += dn * dt
			yg.set_instance_shader_parameter("sonum", clampf((x - 0.55) / 0.25, 0.0, 1.0)))
	if uzak < 40.0:
		var tz := O.toz(12 if uzak < 18.0 else 5, 0.25, -ileri + Vector3.UP * 0.5, 70.0, 1.5, 4.0, ["C9A57E", "7A5A45"], true, 0.7)
		O.sahne().add_child(tz)
		tz.global_position = p
		tz.emitting = true
		tz.get_tree().create_timer(1.0).timeout.connect(tz.queue_free)
	Sfx.play("hit_heavy", p, 1.1, 0.6)
