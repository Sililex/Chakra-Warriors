extends RefCounted
## Doton: Ganchūsō v2 (Doton rehberi kart 038, palet T): iri çok yüzlü kaya mızrakları.
## Oynanış eskisiyle birebir (DotonFXC.ganchuso): meşguliyet 0.8, menzil 22, hedefe doğru on adım (0.12 + k*0.05 sn), her adımda
## atandan 2 + (uzaklık-1)*k/9 m önde (yana ±0.6 m) mızrak kümesi, yarık bölgesi (0.6, destan ölçekli), 1.4 m vuruş (hasar 0.35,
## itme 4, kaldırma 8, ağır, kanama 2). Görsel (plan/blender/doton/v2/doton_ganchuso.py): her kümede bir ana kama (boy 2 + k*0.2 m,
## ±15° eğik) + yanlara 28° yatık iki küçük kama; taban çevresinde kabuk dışa yarılır; 0.08 sn'de saplanır, 1.4 sn durur, 0.3 sn'de
## geri çekilirken köşelerden ağır kırıklar düşer. İsabet edilen hedefte kıymıklar kopar.

const ID := "doton_ganchuso"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const VX = preload("res://scripts/combat/vfx.gd")   # yalnız destan ölçeği (epic) okunur
const MH := 2.6   # modeldeki mızrak boyu


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 22.0)
	var d: Vector3 = pj.fwd(c, tt)
	var dist: float = c.global_position.distance_to(tt.global_position) if tt else 14.0
	var H := {"c": c}   # sonradan çalışan işler düğümü sözlükten alır
	for k in 10:
		pj.after(0.12 + k * 0.05, func():
			var cc = H["c"]
			if not is_instance_valid(cc):
				return
			var q: Vector3 = pj.gp(cc.global_position + d * (2.0 + (dist - 1.0) * k / 9.0) + d.cross(Vector3.UP) * randf_range(-0.6, 0.6))
			var h := 2.0 + k * 0.2
			var fl := Vector3(d.x, 0, d.z)
			fl = fl.normalized() if fl.length() > 0.01 else Vector3.FORWARD
			if not v.is_empty():
				_kume(pj, v, q, h, fl, k)
			_burst_zone(q, 0.6)
			var hs = pj.hit(cc, q + Vector3.UP, 1.4, pj.inf(cc, "doton_ganchuso", 0.35, {"knock": 4.0, "launch": 8.0, "kind": "heavy", "element": "doton", "bleed": 2.0}))
			for e in hs:
				if is_instance_valid(e) and not v.is_empty():
					_kiymik(v, e.global_position + Vector3.UP))
	Sfx.play("earth", c.global_position, 0.9)


## Eski yarık bölgesi (DotonFXC._burst_zone / _zone birebir)
static func _burst_zone(pos: Vector3, s: float) -> void:
	var size := 2.2 * s * VX.epic
	if size >= 1.5:
		GroundFX.add(pos, "cracked", size * 0.6, clampf(6.0, 3.0, 5.0))


static func _kume(pj, v: Dictionary, q: Vector3, h: float, d: Vector3, k: int) -> void:
	var side := d.cross(Vector3.UP).normalized()
	var uzak := O.kamera_uzak(q)
	var mat := O.tas("T")
	var specs := [[0.0, h, 0.0]]
	for s in [-1.0, 1.0]:
		specs.append([s, h * randf_range(0.45, 0.62), s])
	for sp in specs:
		var hh: float = sp[1]
		var yan: float = sp[2]
		var m := O.mi(v, "tas_kama%d" % ((k * 3 + int(sp[0] + 1.0)) % 4), mat, {}, uzak < 40.0)
		O.sahne().add_child(m)
		var p: Vector3 = q + side * yan * 0.55 - d * absf(yan) * 0.2
		if yan != 0.0:
			p = pj.gp(p)
		var b := Basis(Vector3.UP, randf() * TAU)
		if yan == 0.0:
			b = Basis.from_euler(Vector3(deg_to_rad(randf_range(-15, 15)), randf() * TAU, deg_to_rad(randf_range(-15, 15))))
		else:
			b = Basis(d, deg_to_rad(28.0) * yan) * b
		var sc := hh / MH
		m.global_basis = b.scaled(Vector3.ONE * sc)
		var ust := b.y
		var dip := p - ust * hh * 1.05
		m.global_position = dip
		var kir := {"oldu": false}
		O.surec(m, 1.78, func(x: float):
			# 0.08 sn saplanma (sert dur, kısa titreme), 1.4 sn kalış, 0.3 sn geri çekiliş
			var u := clampf(x / 0.08, 0.0, 1.0)
			var e := 1.0 - (1.0 - u) * (1.0 - u)
			var r := clampf((x - 1.48) / 0.3, 0.0, 1.0)
			m.global_position = dip.lerp(p, e * (1.0 - r * r))
			m.set_instance_shader_parameter("titre", 0.02 if (x > 0.07 and x < 0.16) or (r > 0.0 and r < 0.4) else 0.0)
			m.set_instance_shader_parameter("sonum", clampf((r - 0.5) / 0.5, 0.0, 1.0) * 0.6)
			if r > 0.0 and not kir["oldu"]:
				kir["oldu"] = true
				if yan == 0.0 and uzak < 35.0:
					for j in 2:   # köşelerden ağır kırık düşer
						_dus(v, p + ust * hh * randf_range(0.45, 0.75) + side * randf_range(-0.35, 0.35), j))
	# taban kabuğu: dışa yarılır (0.06 sn), 1.9 sn sonra çöker
	var kb := O.mi(v, "tas_kabuk", mat, {}, false)
	O.sahne().add_child(kb)
	kb.global_position = q
	kb.rotation.y = randf() * TAU
	kb.scale = Vector3(1.0, 0.05, 1.0) * 0.9
	O.surec(kb, 1.9, func(x: float):
		var u := clampf(x / 0.06, 0.0, 1.0)
		var s2 := clampf((x - 1.55) / 0.35, 0.0, 1.0)
		kb.scale = Vector3(0.9 + 0.15 * u, maxf(0.05, u) * 0.9, 0.9 + 0.15 * u)
		kb.global_position = q - Vector3.UP * 0.15 * s2
		kb.set_instance_shader_parameter("sonum", s2))
	O.YI.ekle(q, 1.0, O.YI.YARIK, 1.9)
	if uzak < 40.0:
		var tz := O.toz(10 if uzak < 18.0 else 4, 0.4, Vector3.UP, 35.0, 4.0, 8.0, ["D0A274", "6E5040"], true, 0.7)
		O.sahne().add_child(tz)
		tz.global_position = q + Vector3.UP * 0.1
		tz.emitting = true
		tz.get_tree().create_timer(0.9).timeout.connect(tz.queue_free)
	if k % 3 == 0:
		Sfx.play("hit_heavy", q, 0.55 + randf() * 0.1, 0.55)   # baslı taş kopuşu


## Ağır kırık: düşer, yerde bir kez sekip oturur, çözülür
static func _dus(v: Dictionary, p0: Vector3, j: int) -> void:
	var kr := O.mi(v, "tas_kirik%d" % (j % 3), O.tas("T"), {}, false)
	O.sahne().add_child(kr)
	kr.global_position = p0
	kr.scale = Vector3.ONE * randf_range(0.9, 1.3)
	var st := {"v": Vector3(randf_range(-1.5, 1.5), randf_range(0.5, 1.5), randf_range(-1.5, 1.5)), "x": 0.0}
	var dn := Vector3(randf_range(-8, 8), randf_range(-8, 8), randf_range(-8, 8))
	O.surec(kr, 1.0, func(x: float):
		var dt: float = x - st["x"]
		st["x"] = x
		st["v"] += Vector3(0, -20.0, 0) * dt
		var np: Vector3 = kr.global_position + st["v"] * dt
		var yer := Game.terrain_height(np.x, np.z)
		if np.y < yer + 0.08:
			np.y = yer + 0.08
			st["v"] = Vector3(st["v"].x * 0.35, absf(st["v"].y) * 0.2, st["v"].z * 0.35)
			dn *= 0.4
		kr.global_position = np
		kr.rotation += dn * dt
		kr.set_instance_shader_parameter("sonum", clampf((x - 0.7) / 0.3, 0.0, 1.0)))


## İsabet: hedefte kıymıklar kopar (dört küçük kırık dışa savrulur)
static func _kiymik(v: Dictionary, p: Vector3) -> void:
	if O.kamera_uzak(p) > 35.0:
		return
	for i in 4:
		var kr := O.mi(v, "tas_kirik%d" % (i % 3), O.tas("T"), {}, false)
		O.sahne().add_child(kr)
		kr.global_position = p
		kr.scale = Vector3.ONE * 0.4
		var st := {"v": Vector3(randf_range(-4, 4), randf_range(1.5, 4.5), randf_range(-4, 4)), "x": 0.0}
		O.surec(kr, 0.6, func(x: float):
			var dt: float = x - st["x"]
			st["x"] = x
			st["v"] += Vector3(0, -18.0, 0) * dt
			kr.global_position += st["v"] * dt
			kr.rotation += Vector3(9, 6, 3) * dt
			kr.set_instance_shader_parameter("sonum", clampf((x - 0.35) / 0.25, 0.0, 1.0)))
