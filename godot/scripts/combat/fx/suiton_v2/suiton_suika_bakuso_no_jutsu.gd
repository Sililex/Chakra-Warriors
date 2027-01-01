extends RefCounted
## Suiton: Suika Bakusō no Jutsu v2 (Suiton rehberi kart 021, palet W): insandan göle, gölden yukarı patlamaya dönüşüm.
## Oynanış eskisiyle birebir (suiton_g17.suika_bakuso): menzil 16, meşguliyet 1.7, 1.6 sn "beden su" (zırh 0.25), 0.22 sn'de beden gizlenir,
## 0.8 sn'de hedefin altına akar (yapan yer boyunca taşınır), varışta 3.4 m içindekiler 1 sn yavaş, 0.3 sn sonra 3.8 m patlama
## (hasar 4.0, itme 12, fırlatma 13, ıslak 8 sn, sarsıntı 0.9), savaş suyu 6 m.
## Görsel: plan/blender/suiton/v2/suiton_suika_bakuso_no_jutsu.py → data/fx_suiton_suika_bakuso_no_jutsu.bin.
## Katı beden ile su gövdesi aynı karede görünmez: beden 0.22'de gizlenir, su gövdesi aynı karede belirip göle çöker; beden yeniden
## belirdiği karede göl kalkar, çevresinden su perdesi aşağı iner. Her hareket her karede (60+ kare/sn).

const ID := "suiton_suika_bakuso_no_jutsu"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")


static func _duz(v: Vector3) -> Vector3:
	v.y = 0.0
	return v.normalized() if v.length() > 0.01 else Vector3.FORWARD


static func _yon(n: Node3D, yon: Vector3) -> void:
	n.global_basis = Basis.looking_at(yon, Vector3.UP)   # Blender +Y = Godot -Z = yon


## Islak zemin izi (kendi dokusu): sn saniye kalır, sonda solar
static func _iz(v: Dictionary, at: Vector3, boy: Vector2, sn: float, yon := Vector3.FORWARD) -> void:
	var tx = (v.get("t", {}) as Dictionary).get("islak")
	if tx == null:
		return
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = tx
	dc.size = Vector3(boy.x, 2.0, boy.y)
	dc.cull_mask = 0xFFFFF
	O.sahne().add_child(dc)
	dc.global_position = at + Vector3.UP * 0.4
	dc.global_basis = Basis.looking_at(_duz(yon), Vector3.UP)
	var tw := dc.create_tween()
	tw.tween_interval(maxf(0.1, sn - 1.5))
	tw.tween_property(dc, "modulate:a", 0.0, 1.5)
	tw.tween_callback(dc.queue_free)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var tt = pj.tg(c, t, 16.0)
	pj.busy(c, 1.7)
	var d = pj._face(c, tt)
	var from = pj.gp(c.global_position)
	var to: Vector3 = pj.gp(tt.global_position) if tt else pj.gp(c.global_position + d * 8.0)
	var cw = weakref(c)
	var m = c.get("model")
	var mw = weakref(m) if m else null
	var yon := _duz(to - from)
	Sfx.play("water", from, 1.0)
	if c is Player:
		Buffs.add("suika_bakuso", 1.6, {"armor": 0.25, "_name": "Suika Bakusō", "_desc": "beden su: darbeler içinden geçer"})
	elif c.has_method("add_buff"):
		c.add_buff("suika_bakuso", 1.6, {"armor": 0.25})
	var uzak := O.kamera_uzak(from)
	# --- hareketli göl: ayaklarda yayılır (0-0.22), sonra yapanla birlikte akar; önü kabarık, arkası incelir
	var gol := O.mi(v, "gol", O.su("W"), {"akis": 2.4, "dalga": 0.04, "kopuk": 1.0})
	O.sahne().add_child(gol)
	gol.global_position = from + Vector3.UP * 0.03
	_yon(gol, yon)
	gol.scale = Vector3.ONE * 0.05
	var durum := {"k": 0.0, "bitti": false, "gol": gol}   # geç çalışan işlevler gölü sözlükten okur (serbest kalmış yakalama yok)
	O.surec(gol, 0.82, func(x: float):
		var cc = cw.get_ref()
		if durum.bitti:
			gol.visible = false
			return
		if cc != null and is_instance_valid(cc):
			var p: Vector3 = (cc as Node3D).global_position
			gol.global_position = Vector3(p.x, pj.gp(p).y + 0.03, p.z)
		var yay := clampf(x / 0.25, 0.0, 1.0)
		var s := lerpf(1.0, 2.1, float(durum.k)) * (0.3 + 0.7 * (1.0 - pow(1.0 - yay, 3.0)))
		# ön kenar kabarır: akarken boyca uzar, enine daralır
		var akar := clampf((x - 0.2) / 0.15, 0.0, 1.0)
		gol.scale = Vector3(s * (1.0 - 0.12 * akar), s * (1.0 + 0.25 * akar), s * (1.0 + 0.35 * akar))
		gol.set_instance_shader_parameter("akis", 2.4 + 3.0 * akar))
	# --- 0.22: beden gizlenir, aynı karede su gövdesi belirip göle çöker
	pj.after(0.22, func():
		var cc = cw.get_ref()
		var mm = mw.get_ref() if mw else null
		if cc != null and pj.live(cc) and mm != null:
			mm.visible = false
			var eri := O.mi(v, "eri", O.su("W"), {"akis": 1.2, "dalga": 0.05, "salinim": 0.04})
			O.sahne().add_child(eri)
			var boy := float(cc.get("height")) / 1.85 if cc.get("height") != null else 1.0
			eri.global_position = pj.gp((cc as Node3D).global_position)
			_yon(eri, yon)
			Sfx.play("water", eri.global_position, 0.7, 0.6)
			O.surec(eri, 0.32, func(x: float):
				var c2 = cw.get_ref()
				if c2 != null and is_instance_valid(c2):
					eri.global_position = pj.gp((c2 as Node3D).global_position)
				var u := x / 0.32
				# baş önce iner: boy hızla kısalır, taban yayvanlaşır, tepeden çözülür
				eri.scale = Vector3(1.0 + 0.9 * u, maxf(0.04, 1.0 - u * u * 0.96 - u * 0.0), 1.0 + 0.9 * u) * maxf(boy, 0.5)
				eri.set_instance_shader_parameter("sonum", u * 0.85)))
	# --- akış: her kare (eski 30 Hz yerine 60 Hz; toplam süre ve yol aynı)
	var flow = func(i, k):
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		durum.k = k
		var p = from.lerp(to, k)
		p.y = Game.jutsu_floor_at(p).y
		cc.global_position = p
		if "velocity" in cc:
			cc.velocity = Vector3.ZERO
		if i % 12 == 0:
			_iz(v, p, Vector2(1.8, 2.6) * lerpf(0.9, 1.6, k), 4.0, yon)
		if i % 9 == 0 and uzak < 45.0:
			var wl := WaterWaves.surface_at(p, 1.5)
			if not is_nan(wl):
				WaterWaves.react(Vector3(p.x, wl, p.z), 0.5, "water")
	var rise = func():
		var cc = cw.get_ref()
		var mm = mw.get_ref() if mw else null
		if mm != null:
			mm.visible = true
		durum.bitti = true
		var gn = durum.get("gol")
		if is_instance_valid(gn):
			gn.queue_free()
		if cc == null or not pj.live(cc):
			return
		var g = pj.gp(cc.global_position)
		for e in pj.enemies_near(cc, g, 3.4):
			pj.st(e, "slow", 1.0)
		_kabar(v, g, yon)
		_etek(v, cc, g)
		var boom = func():
			var c2 = cw.get_ref()
			if c2 == null or not pj.live(c2):
				return
			_patla(v, g, yon)
			_iz(v, g, Vector2(11.0, 11.0), 20.0, yon)
			SavasSuyu.bas(g, 6.0)
			for e in pj.enemies_near(c2, g, 3.8):
				var vv: Vector3 = e.global_position - g
				vv.y = 0.0
				e.take_hit(pj.inf(c2, ID, 4.0, {"knock": 12.0, "launch": 13.0, "kind": "heavy", "element": "suiton", "hitstop": 0.14, "dir": vv.normalized()}))
				pj.st(e, "wet", 8.0)
			pj.shake(0.9)
			Sfx.play("boom", g, 0.9)
			Sfx.play("water", g, 0.5)
		pj.after(0.3, boom)
	pj.every(0.8, 1.0 / 60.0, flow, rise)


## Hedefin altında kabaran tümsek (0.3 sn): halka sırtları dışa yürür, patlamayla birlikte kalkar
static func _kabar(v: Dictionary, g: Vector3, yon: Vector3) -> void:
	var k := O.mi(v, "kubbe", O.su("W"), {"akis": 0.8, "dalga": 0.07, "kopuk": 1.0})
	O.sahne().add_child(k)
	k.global_position = g + Vector3.UP * 0.02
	_yon(k, yon)
	k.scale = Vector3(0.6, 0.05, 0.6)
	O.surec(k, 0.32, func(x: float):
		var u := clampf(x / 0.3, 0.0, 1.0)
		var e := 1.0 - pow(1.0 - u, 2.0)
		# yüzey gerilimi: tepe titreşir, kenar dışa yürür
		k.scale = Vector3(0.6 + 0.55 * e, 0.05 + 1.05 * e + 0.06 * sin(x * 60.0) * u, 0.6 + 0.55 * e)
		k.set_instance_shader_parameter("dalga", 0.07 + 0.1 * u))
	Sfx.play("water", g, 0.45, 0.6)


## Yeniden beliren bedenin çevresinden aşağı inen su perdesi (0.55 sn)
static func _etek(v: Dictionary, c: Node3D, g: Vector3) -> void:
	var e := O.mi(v, "etek", O.su("W"), {"akis": -3.0, "dalga": 0.03, "kopuk": 1.0})
	O.sahne().add_child(e)
	var boy := float(c.get("height")) / 1.85 if c.get("height") != null else 1.0
	e.global_position = g
	O.surec(e, 0.55, func(x: float):
		var u := x / 0.55
		e.global_position = g + Vector3.DOWN * (u * u * 1.6 * boy)
		e.scale = Vector3(1.0 + 0.5 * u, maxf(0.05, 1.0 - 0.5 * u), 1.0 + 0.5 * u) * maxf(boy, 0.6)
		e.set_instance_shader_parameter("sonum", clampf((u - 0.35) / 0.65, 0.0, 1.0)))


## Ters çan: dar boyunla yükselir (0.16 sn), dudak açılır ve dışa kıvrılır, taç dilleri koparak çözülür, gövde aşağı iner
static func _patla(v: Dictionary, g: Vector3, yon: Vector3) -> void:
	var uzak := O.kamera_uzak(g)
	var p := O.mi(v, "patla", O.su("W"), {"akis": 4.0, "dalga": 0.08, "salinim": 0.15, "kopuk": 1.0})
	O.sahne().add_child(p)
	p.global_position = g
	_yon(p, yon)
	p.rotate_y(randf() * TAU)
	p.scale = Vector3(0.25, 0.05, 0.25)
	O.surec(p, 1.15, func(x: float):
		var cik := 1.0 - pow(1.0 - clampf(x / 0.16, 0.0, 1.0), 3.0)
		var ac := 1.0 - pow(1.0 - clampf((x - 0.06) / 0.3, 0.0, 1.0), 2.0)
		var in_ := clampf((x - 0.45) / 0.7, 0.0, 1.0)
		var xz := 0.25 + 0.75 * ac + 0.12 * in_
		p.scale = Vector3(xz, maxf(0.05, cik * (1.0 - 0.55 * in_ * in_)), xz)
		p.set_instance_shader_parameter("sonum", clampf((x - 0.3) / 0.85, 0.0, 1.0)))
	if uzak < 60.0:
		# ağır damlalar önce düşer (dudaktan), ince sekmeler sonra
		var n := 46 if uzak < 18.0 else (22 if uzak < 35.0 else 10)
		var ag := O.damla(n, 3.2, Vector3.UP, 55.0, 5.0, 10.0, ["C3F4FA", "289BBF"], true)
		(ag.process_material as ParticleProcessMaterial).scale_min = 2.2
		(ag.process_material as ParticleProcessMaterial).scale_max = 3.6
		O.sahne().add_child(ag)
		ag.global_position = g + Vector3.UP * 4.8
		ag.get_tree().create_timer(2.2).timeout.connect(ag.queue_free)
		if uzak < 30.0:
			var ce := O.damla(int(n * 0.6), 1.2, Vector3.UP, 80.0, 2.0, 5.0, ["C3F4FA", "289BBF"], true)
			O.sahne().add_child(ce)
			ce.global_position = g + Vector3.UP * 0.3
			ce.get_tree().create_timer(1.6).timeout.connect(ce.queue_free)
	var wl := WaterWaves.surface_at(g, 2.0)
	if not is_nan(wl):
		WaterWaves.react(Vector3(g.x, wl, g.z), 2.5, "water")
