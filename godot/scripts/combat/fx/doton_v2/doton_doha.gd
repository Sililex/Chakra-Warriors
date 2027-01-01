extends RefCounted
## Doton: Doha no Jutsu v2 (Doton rehberi kart 053): yuvarlanarak içine alan ağır çamur dalgası.
## Oynanış eskisiyle birebir (DotonFXC.doha): meşguliyet 0.9, yön nişan / hedef (yatay), 1.0 sn boyunca 0.07 sn'de bir çağıranın
## o anki yerinden 2 + 18·ilerleme m önde: her üç adımda çamur zemini (GroundFX "mud" 2.4 m, 4 sn), 2.8 m içindekilere hasar 0.2
## (savurma 8 dalga yönünde, hafif). Ses aynı. Dalga görseli çarpışmasız (eskisi gibi).
## Görsel: plan/blender/doton/v2/doton_doha.py → data/fx_doton_doha.bin. Alçak sırtın altında koyu kıvrım; öndeki dudak rulosu kendi
## altına döner (her kare), önüne topak savurur; çamur zeminin olduğu yerde loblu çamur örtüsü kalır (aynı yer, aynı ömür);
## vurulanın bacakları çevresinde kalın çamur yığını, kişi o çamur zeminin içinde kaldıkça durur (gerçek yavaşlatmaya bağlı).

const ID := "doton_doha"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const DR := preload("res://scripts/combat/fx/lib/ground_drape.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.9)
	var d: Vector3 = pj.fwd(c, t)
	var v := O.yukle(ID)
	var alanlar: Array = []   # bu dalganın çamur zeminleri: [konum, bitiş zamanı] (yığın buna bağlı)
	if not v.is_empty():
		_dalga(pj, c, v, Vector3(d.x, 0, d.z).normalized())
	var h := {"c": c}   # gecikmeli işlev serbest kalmış düğüm yakalamasın
	pj.every(1.0, 0.07, func(i, k):
		var c2 = h["c"]
		if not is_instance_valid(c2):
			return
		var q = pj.gp(c2.global_position + d * (2.0 + k * 18.0))
		if i % 3 == 0:
			GroundFX.add(q, "mud", 2.4, 4.0, c2)
			if not v.is_empty():
				alanlar.append([q, Time.get_ticks_msec() / 1000.0 + 4.0])
				_iz(v, q, d)
		for e in pj.enemies_near(c2, q, 2.8):
			if pj.live(e):
				pj.hit(c2, e.global_position + Vector3.UP, e.radius + 0.3, pj.inf(c2, ID, 0.2, {"knock": 8.0, "kind": "light", "element": "doton", "dir": d}))
				if not v.is_empty():
					_yigin(pj, v, e, alanlar), Callable())
	Sfx.play("earth", c.global_position, 0.8)


## Dalga gövdesi: çağıranın başladığı yerden 2 → 20 m, 1.0 sn (eskisi gibi); zemine oturur, yükselir, sonda çöküp çözülür
static func _dalga(pj, c: Node3D, v: Dictionary, d: Vector3) -> void:
	var p0 := c.global_position
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	var g := O.mi(v, "govde", O.camur("M", 1.0), {"akis": 1.6, "dalga": 0.07})
	kok.add_child(g)
	var du := O.mi(v, "dudak", O.camur("M", 1.0), {"akis": 2.4, "dalga": 0.05})
	du.position = Vector3(0, 1.18, -1.12)
	kok.add_child(du)
	var uzak := O.kamera_uzak(p0)
	var st := {"t": 0.0, "top": 0.0}
	var kw: WeakRef = weakref(kok)
	O.surec(kok, 1.45, func(x: float):
		var dt := clampf(x - float(st["t"]), 0.0, 0.05)
		st["t"] = x
		var k2 = kw.get_ref()
		if k2 == null:
			return
		var u := clampf(x, 0.0, 1.0)
		var p: Vector3 = DotonLib.floor_at(p0 + d * (2.0 + u * 18.0))
		k2.global_position = p - Vector3.UP * 0.12
		k2.look_at(k2.global_position + d, Vector3.UP)
		var buy := 1.0 - pow(1.0 - clampf(x / 0.22, 0.0, 1.0), 3.0)
		var cok := clampf((x - 0.9) / 0.35, 0.0, 1.0)
		k2.scale = Vector3(0.6 + 0.4 * buy, maxf(0.05, (0.2 + 0.8 * buy) * (1.0 - 0.7 * cok)), 1.0 + 0.25 * cok)
		du.rotation.x -= dt * 7.5 * (1.0 - cok)   # dudak öne ve kendi altına yuvarlanır
		g.set_instance_shader_parameter("sark", 0.25 * cok)
		g.set_instance_shader_parameter("sonum", clampf((x - 1.05) / 0.4, 0.0, 1.0))
		du.set_instance_shader_parameter("sonum", clampf((x - 0.95) / 0.3, 0.0, 1.0))
		# dudaktan öne topak (ıslak zeminde ağır topak; uzakta yok)
		st["top"] += dt
		if st["top"] > 0.14 and x < 0.95 and uzak < 40.0:
			st["top"] = 0.0
			var yan := d.cross(Vector3.UP).normalized()
			var cikis: Vector3 = k2.global_position + Vector3.UP * 1.3 + d * 1.3 + yan * randf_range(-2.0, 2.0)
			_topak(v, cikis, d * randf_range(5.0, 8.0) + Vector3.UP * randf_range(1.5, 3.0) + yan * randf_range(-1.0, 1.0)))
	Sfx.play("water", p0 + d * 3.0, 0.55, 0.5)


## Çamur zemini görünüşü: loblu örtü dalga yönünde, oyun alanıyla aynı yer ve ömür (4 sn), sonra kenardan çözülür
static func _iz(v: Dictionary, q: Vector3, d: Vector3) -> void:
	var m := O.mi(v, "iz", O.camur("M", 1.0), {"akis": 0.4, "dalga": 0.015}, false)
	O.sahne().add_child(m)
	m.global_position = q + Vector3.UP * 0.02
	m.rotation.y = atan2(d.x, d.z) + randf_range(-0.2, 0.2)
	m.scale = Vector3(0.55, 1.0, 0.85) * randf_range(0.9, 1.1)
	DR.auto(m)
	var mw: WeakRef = weakref(m)
	O.surec(m, 4.6, func(x: float):
		var mm = mw.get_ref()
		if mm:
			var ac := clampf(x / 0.25, 0.0, 1.0)
			mm.scale.y = 0.2 + 0.8 * ac
			mm.set_instance_shader_parameter("sonum", clampf((x - 3.9) / 0.7, 0.0, 1.0)))


## Savrulan çamur topağı: dönerek düşer, yere değince yassılaşıp çözülür
static func _topak(v: Dictionary, p0: Vector3, vel0: Vector3) -> void:
	var m := O.mi(v, "topak%d" % (randi() % 2), O.camur("M", 1.0), {"akis": 2.0, "dalga": 0.02}, false)
	O.sahne().add_child(m)
	m.global_position = p0
	var s := randf_range(0.8, 1.4)
	m.scale = Vector3.ONE * s
	var st := {"p": p0, "v": vel0, "t": 0.0, "otur": -1.0}
	var yer: float = DotonLib.floor_at(p0 + Vector3(vel0.x, 0, vel0.z) * 0.7).y + 0.05
	var mw: WeakRef = weakref(m)
	O.surec(m, 1.3, func(x: float):
		var dt := clampf(x - float(st["t"]), 0.0, 0.05)
		st["t"] = x
		var mm = mw.get_ref()
		if mm == null:
			return
		if float(st["otur"]) < 0.0:
			var vel: Vector3 = st["v"] + Vector3.DOWN * 18.0 * dt
			var q: Vector3 = st["p"] + vel * dt
			if q.y < yer and vel.y < 0.0:
				q.y = yer
				st["otur"] = x
			st["v"] = vel
			st["p"] = q
			mm.global_position = q
			mm.scale = Vector3(s, s * (1.0 + 0.25 * clampf(-vel.y / 10.0, 0.0, 1.0)), s)
		else:
			var u := clampf((x - float(st["otur"])) / 0.12, 0.0, 1.0)
			mm.scale = Vector3(s * (1.0 + 0.6 * u), s * (1.0 - 0.65 * u), s * (1.0 + 0.6 * u))
			mm.set_instance_shader_parameter("sonum", clampf((x - float(st["otur"]) - 0.3) / 0.4, 0.0, 1.0)))


## Vurulanın bacakları çevresinde kalın çamur yığını: kişi bu dalganın çamur zeminlerinden birinin içinde (2.4 m, 4 sn) kaldıkça
## durur, çıkınca ya da zemin sönünce çözülür. Kişi başına tek yığın.
static func _yigin(pj, v: Dictionary, e: Node3D, alanlar: Array) -> void:
	if e.has_meta("doha_yigin") and is_instance_valid(e.get_meta("doha_yigin")):
		return
	var m := O.mi(v, "yigin", O.camur("M", 1.0), {"akis": 0.8, "dalga": 0.03})
	e.add_child(m)
	e.set_meta("doha_yigin", m)
	var r: float = float(e.get("radius")) if e.get("radius") != null else 0.38
	m.scale = Vector3(r / 0.38, 0.05, r / 0.38)
	m.top_level = true
	var ew: WeakRef = weakref(e)
	var mw: WeakRef = weakref(m)
	var st := {"cik": -1.0}
	O.surec(m, 4.6, func(x: float):
		var mm = mw.get_ref()
		var ee = ew.get_ref()
		if mm == null:
			return
		if ee == null or not is_instance_valid(ee) or ee.is_dead():
			st["cik"] = x if float(st["cik"]) < 0.0 else st["cik"]
		else:
			var p: Vector3 = (ee as Node3D).global_position
			mm.global_position = DotonLib.floor_at(p + Vector3.UP * 0.5)
			var icinde := false
			var simdi := Time.get_ticks_msec() / 1000.0
			for a in alanlar:
				if simdi < float(a[1]) and Vector2(p.x - a[0].x, p.z - a[0].z).length() < 2.4:
					icinde = true
			if not icinde and float(st["cik"]) < 0.0 and x > 0.3:
				st["cik"] = x
		var ac := clampf(x / 0.15, 0.0, 1.0)
		var sk := clampf((x - float(st["cik"])) / 0.35, 0.0, 1.0) if float(st["cik"]) >= 0.0 else 0.0
		mm.scale.y = maxf(0.05, (1.0 - pow(1.0 - ac, 3.0)) * (1.0 - 0.5 * sk))
		mm.set_instance_shader_parameter("sonum", sk)
		if sk >= 1.0:
			mm.queue_free())
