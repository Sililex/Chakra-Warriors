extends RefCounted
## Mizu Tatsumaki v2 (Suiton rehberi kart 019): kullanıcının çevresini saran kısa, kalın su silindiri.
## Oynanış eskisiyle birebir (suiton_g17.mizu_tatsumaki): meşguliyet 2.2, R 2.6 / H 5, 2.0 sn × 0.05 sn: kullanıcı durur,
## 4 adımda bir R+0.9 içindekilere 0.27 hasar, savurma 7 / 3, ıslak 6; dışarıdan atılan içeri giremez (silinir);
## sonda R+2 içine 0.7 hasar, savurma 16 / 5, sersemletme 1.0, savaş suyu 4, sarsıntı 0.4.
## Görsel: plan/blender/suiton/v2/mizu_tatsumaki.py → data/fx_mizu_tatsumaki.bin. Hazırlıkta ayak çevresinden bitişik iki sargı
## yükselir; kalın iki tabakalı çeper bir yöne, ayak çevresindeki iç akış ters yöne döner (iç çekirdek boş); sektirilen atışın izi
## çevresel akışla bükülür; bitişte çeper aynı anda dışa açılıp yere yatay yayılır. Görünen kök sahibini her kare izler.

const ID := "mizu_tatsumaki"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")


static func _duz(v: Vector3) -> Vector3:
	v.y = 0.0
	return v.normalized() if v.length() > 0.01 else Vector3.FORWARD


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 2.2)
	pj._yama_seal(c)
	Sfx.play("water", c.global_position, 0.7)
	var cw: WeakRef = weakref(c)
	var R := 2.6
	var H := 5.0
	var h := {"gor": _girdap(v, pj, c), "bitti": false}
	var spin = func(i, _k):
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var g = pj.gp(cc.global_position)
		if "velocity" in cc:
			cc.velocity = Vector3.ZERO
		if i % 4 == 0:
			for e in pj.enemies_near(cc, g, R + 0.9):
				var ev: Vector3 = e.global_position - g
				ev.y = 0.0
				e.take_hit(pj.inf(cc, ID, 0.27, {"knock": 7.0, "launch": 3.0, "kind": "heavy", "element": "suiton", "hitstop": 0.02, "dir": ev.normalized()}))
				pj.st(e, "wet", 6.0)
		for p in pj.get_tree().get_nodes_in_group("projectiles"):   # girdap bariyerdir: dışarıdan atılan içeri giremez
			if is_instance_valid(p) and p.get("shooter") != cc:
				var pv: Vector3 = p.global_position - g
				if Vector2(pv.x, pv.z).length() < R + 0.5 and pv.y < H:
					_buk(v, g, p.global_position, R)
					p.queue_free()
	var burst = func():
		h["bitti"] = true
		var cc = cw.get_ref()
		var gr = h["gor"]
		if gr != null and is_instance_valid(gr):
			_ac(v, gr)
		if cc == null or not pj.live(cc):
			return
		var g = pj.gp(cc.global_position)
		_yayil(v, g, R)
		SavasSuyu.bas(g, 4.0)
		for e in pj.enemies_near(cc, g, R + 2.0):
			var ev: Vector3 = e.global_position - g
			ev.y = 0.0
			e.take_hit(pj.inf(cc, ID, 0.7, {"knock": 16.0, "launch": 5.0, "kind": "heavy", "element": "suiton", "hitstop": 0.08, "stun": 1.0, "dir": ev.normalized()}))
		Sfx.play("water", g, 0.5)
		Sfx.play("boom", g, 1.6, 0.35)   # dışa patlama
		pj.shake(0.4)
	pj.every(2.0, 0.05, spin, burst)


## Girdap kökü: sahibin ayak hizasını her kare izler (dönüş / yön değişimi / iptal); çeper ve iç akış ayrı döner
static func _girdap(v: Dictionary, pj, c: Node3D) -> Node3D:
	var W := O.su("W")
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = pj.gp(c.global_position)
	var cidar := O.mi(v, "cidar", W, {"akis": 3.0, "dalga": 0.07, "sonum": 1.0})
	var merkez := O.mi(v, "merkez", W, {"akis": 4.0, "dalga": 0.03, "sonum": 1.0})
	var sargi := O.mi(v, "sargi", W, {"akis": 4.0, "dalga": 0.04, "sonum": 1.0})
	kok.add_child(cidar)
	kok.add_child(merkez)
	kok.add_child(sargi)
	kok.set_meta("cidar", cidar)
	var ses := AudioStreamPlayer3D.new()   # kapalı döngü uğultusu
	ses.stream = Sfx._pick("water")
	ses.unit_size = 6.0
	ses.pitch_scale = 0.55
	ses.volume_db = linear_to_db(maxf(0.01, float(Game.settings.get("sfx", 1.0)) * 0.6))
	ses.autoplay = true
	kok.add_child(ses)
	var cw: WeakRef = weakref(c)
	var ck := [cidar]   # çeper açılınca kendi sönüşüyle silinir, kök biraz daha yaşar
	O.surec(kok, 2.6, func(x: float):
		var dt := 1.0 / 60.0
		var cc = cw.get_ref()
		if cc != null and is_instance_valid(cc) and not kok.has_meta("acik"):
			kok.global_position = kok.global_position.lerp(pj.gp(cc.global_position), 0.5)
		# hazırlık 0-0.35: iki sargı ayaktan yükselir, sonra çeper belirir ve sargılar çözülür
		var y := clampf(x / 0.35, 0.0, 1.0)
		sargi.rotation.y += 7.0 * dt
		sargi.scale = Vector3(1.0, 0.2 + 0.8 * y, 1.0)
		sargi.set_instance_shader_parameter("sonum", maxf(1.0 - y * 1.4, clampf((x - 0.35) / 0.2, 0.0, 1.0)))
		if not kok.has_meta("acik"):
			var cu := clampf((x - 0.2) / 0.25, 0.0, 1.0)
			var cp = VFX.canli(ck)
			if cp != null:
				cp.rotation.y += 4.5 * dt
				cp.set_instance_shader_parameter("sonum", 1.0 - cu)
				cp.scale = Vector3(1.0, 0.4 + 0.6 * cu, 1.0)
			merkez.rotation.y -= 6.0 * dt
			merkez.set_instance_shader_parameter("sonum", 1.0 - clampf((x - 0.1) / 0.2, 0.0, 1.0))
		else:
			merkez.set_instance_shader_parameter("sonum", 1.0))
	return kok


## Sektirilen atış: değdiği yerden çeper boyunca dönüş yönünde bükülen iz
static func _buk(v: Dictionary, g: Vector3, at: Vector3, R: float) -> void:
	var m := O.mi(v, "bukum", O.su("W"), {"akis": 5.0, "dalga": 0.02})
	O.sahne().add_child(m)
	var ev := _duz(at - g)
	m.global_position = Vector3(g.x, at.y, g.z)
	m.rotation.y = atan2(-ev.z, ev.x)   # yerel +X (yay başı) değme yönüne
	O.surec(m, 0.4, func(x: float):
		m.rotation.y += 4.5 / 60.0
		m.scale = Vector3(1.0, 1.0 + x, 1.0)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.1) / 0.3, 0.0, 1.0)))
	Sfx.play("water", at, 1.5, 0.5)


## Bitiş: çeper aynı anda dışa açılır, alçalır, çözülür
static func _ac(v: Dictionary, kok: Node3D) -> void:
	kok.set_meta("acik", true)
	var cidar = kok.get_meta("cidar") if kok.has_meta("cidar") else null
	if cidar == null or not is_instance_valid(cidar):
		return
	var cm: MeshInstance3D = cidar
	var s0 := cm.scale
	O.surec(cm, 0.45, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.3, 0.0, 1.0), 2.0)
		cm.scale = Vector3(s0.x * (1.0 + 0.9 * u), s0.y * (1.0 - 0.85 * u), s0.z * (1.0 + 0.9 * u))
		cm.rotation.y += 2.0 / 60.0
		cm.set_instance_shader_parameter("sonum", clampf((x - 0.1) / 0.35, 0.0, 1.0)))


## Yere yatay yayılan alçak dalga + ıslak leke
static func _yayil(v: Dictionary, g: Vector3, R: float) -> void:
	var m := O.mi(v, "yayil", O.su("W"), {"akis": 2.0, "dalga": 0.05, "salinim": 0.04})
	O.sahne().add_child(m)
	m.global_position = g + Vector3.UP * 0.03
	O.surec(m, 0.8, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.5, 0.0, 1.0), 2.0)
		m.scale = Vector3(R * (1.0 + 1.4 * u), 1.0 + 0.6 * (1.0 - u), R * (1.0 + 1.4 * u))
		m.set_instance_shader_parameter("sonum", clampf((x - 0.4) / 0.4, 0.0, 1.0)))
	var tx = (v.get("t", {}) as Dictionary).get("islak")
	if tx:
		var dc := Decal.new()
		dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
		dc.texture_albedo = tx
		dc.size = Vector3(7.2, 2.0, 7.2)
		dc.cull_mask = 0xFFFFF
		O.sahne().add_child(dc)
		dc.global_position = g + Vector3.UP * 0.4
		dc.rotation.y = randf() * TAU
		var tw := dc.create_tween()
		tw.tween_interval(15.0)
		tw.tween_property(dc, "modulate:a", 0.0, 2.0)
		tw.tween_callback(dc.queue_free)
	O.YI.ekle(g, R * 2.0, O.YI.SU, 15.0)
	var wl := WaterWaves.surface_at(g, 1.2)
	if not is_nan(wl):
		WaterWaves.react(Vector3(g.x, wl, g.z), R * 1.5, "water")
