extends RefCounted
## Shimogakure no Jutsu v2 (Suiton rehberi kart 056): kırağı parçalarının arasında çözülen silüet.
## Oynanış eskisiyle birebir (suiton_g10.shimogakure_no_jutsu): meşguliyet 0.5; gizlenme (8 + 2·kademe sn, oyunun genel gizlenme kuralı),
## 30 m içindeki düşmanlar hedefi sürenin yarısı kadar kaybeder; beden en çok 4 sn görünmez; poof sesi.
## Görsel: plan/blender/suiton/v2/shimogakure_no_jutsu.py → data/fx_shimogakure_no_jutsu.bin. Köprücükten dışa yayılan düz yüzlü kırağı
## kristalleri bedeni kaplar, her yüz ışığı başka tonda alır; son kristaller gövde çizgisinden ayrılıp söner. Yerde ince kırağı örtüsü,
## kristal öbekleri, çevrede 7 soğuk sis perdesi (opak, kat kat, aralı) ve seyrek düşen kırağı. Gizlenen kişiyi izleyen hiçbir parça yok
## (hepsi atıldığı yerde kalır). Dönüşte kristaller dıştan bedene birleşip aşağı dökülür.

const ID := "shimogakure_no_jutsu"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const BUZ := ["5E7F95", "B7D3E0", "F4FCFF"]


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.5)
	var at = pj.gp(c.global_position)
	_alan(pj, v, at)
	# gizlenme (oyunun genel "stealth" kuralı aynen)
	var d: Dictionary = Data.jutsu.get(ID, {})
	if d.is_empty():
		return
	var tier = int(d.get("tier", 2))
	var dur = 8.0 + tier * 2.0
	Buffs.add("stealth_" + String(d.get("id", "")), dur, {"stealth": 1.0})
	for f in c.get_tree().get_nodes_in_group("fighters"):
		if Combat.hostile(c, f) and f.global_position.distance_to(c.global_position) < 30 and f.has_method("lose_target"):
			f.lose_target(dur * 0.5)
	# beden kırağı kristallerine dağılır
	_dagil(v, c.global_position)
	if c.get("model"):
		c.model.visible = false
		var wc: WeakRef = weakref(c)
		c.get_tree().create_timer(minf(dur, 4.0)).timeout.connect(func():
			var cc = wc.get_ref()
			if cc != null and is_instance_valid(cc) and cc.get("model"):
				cc.model.visible = true
				_birles(v, cc.global_position))
	Sfx.play("poof", c.global_position)


static func _buz() -> ShaderMaterial:
	return O.su(BUZ, 0.7)


## Köprücükten (1.4 m) dışa: kristaller 0.12 sn'de beden boyunca açılır, sonra dışa ayrılıp söner
static func _dagil(v: Dictionary, p: Vector3) -> void:
	if O.kamera_uzak(p) > 70.0:
		return
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = p
	var kp := Vector3(0, 1.4, 0)
	var ks: Array = []
	for i in 18:
		var a := randf() * TAU
		var h := randf_range(0.15, 1.75) if i > 4 else randf_range(1.25, 1.55)
		var r := 0.22 * (0.7 if h > 1.5 else 1.0)
		var yer := Vector3(cos(a) * r, h, sin(a) * r)
		var dis := (yer - kp * 0.6).normalized()
		var k := O.mi(v, "sert_kristal", _buz(), {"dalga": 0.0, "akis": 0.0, "kopuk": 1.0})
		kok.add_child(k)
		k.position = kp
		k.look_at(kok.global_position + yer + dis, Vector3.UP if absf(dis.y) < 0.95 else Vector3.RIGHT)
		var gec := yer.distance_to(kp) / 1.4 * 0.12
		ks.append([k, yer, dis, gec, randf_range(0.18, 0.4), randf_range(0.3, 0.6)])
		k.scale = Vector3.ONE * 0.001
	O.surec(kok, 1.0, func(x: float):
		for e in ks:
			var k: MeshInstance3D = e[0]
			var u := clampf((x - float(e[3])) / 0.1, 0.0, 1.0)
			var git := clampf((x - 0.2) / 0.6, 0.0, 1.0)
			k.position = kp.lerp(e[1], u) + (e[2] as Vector3) * float(e[5]) * git * git
			k.scale = Vector3.ONE * maxf(0.001, float(e[4]) * u)
			k.set_instance_shader_parameter("sonum", clampf((x - 0.45) / 0.5, 0.0, 1.0)))
	Sfx.play("th_ice", p + Vector3.UP, 1.8, 0.25)


## Dönüş: kristaller dıştan bedene birleşir, sonra aşağı dökülür
static func _birles(v: Dictionary, p: Vector3) -> void:
	if O.kamera_uzak(p) > 70.0:
		return
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = p
	var ks: Array = []
	for i in 12:
		var a := randf() * TAU
		var hedef := Vector3(cos(a) * 0.2, randf_range(0.3, 1.7), sin(a) * 0.2)
		var dis := Vector3(cos(a), randf_range(-0.2, 0.4), sin(a)) * randf_range(0.6, 1.1)
		var k := O.mi(v, "sert_kristal", _buz(), {"dalga": 0.0, "akis": 0.0})
		kok.add_child(k)
		k.rotation = Vector3(randf() * TAU, randf() * TAU, 0)
		ks.append([k, hedef, dis, randf_range(0.15, 0.3), Vector3(randf_range(-5, 5), randf_range(-5, 5), randf_range(-5, 5))])
	O.surec(kok, 0.9, func(x: float):
		for e in ks:
			var k: MeshInstance3D = e[0]
			var u := clampf(x / 0.25, 0.0, 1.0)
			var dus := clampf((x - 0.3) / 0.55, 0.0, 1.0)
			var hp: Vector3 = e[1]
			k.position = (hp + (e[2] as Vector3) * (1.0 - u * u)).lerp(Vector3(hp.x * 2.0, 0.02, hp.z * 2.0), dus * dus)
			k.rotation += (e[4] as Vector3) / 60.0 * dus
			k.scale = Vector3.ONE * float(e[3]) * (0.4 + 0.6 * u)
			k.set_instance_shader_parameter("sonum", clampf((x - 0.55) / 0.35, 0.0, 1.0)))


## Yerde kırağı örtüsü + öbekler, çevrede 7 sis perdesi, seyrek düşen kırağı (~5.6 sn)
static func _alan(pj, v: Dictionary, at: Vector3) -> void:
	var uzak := O.kamera_uzak(at)
	if uzak > 110.0:
		return
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at + Vector3.UP * 0.03
	var ortu := O.mi(v, "ortu", O.su("K", 0.66), {"dalga": 0.0, "akis": 0.2, "kopuk": 0.8})
	kok.add_child(ortu)
	ortu.rotation.y = randf() * TAU
	var kumeler: Array = []
	for i in (8 if uzak < 50.0 else 3):
		var a := randf() * TAU
		var r := randf_range(0.8, 4.2)
		var k := O.mi(v, "sert_kume", _buz(), {"dalga": 0.0, "akis": 0.0})
		kok.add_child(k)
		var lp := Vector3(cos(a) * r, 0, sin(a) * r)
		lp.y = Game.terrain_height(at.x + lp.x, at.z + lp.z) - at.y
		k.position = lp
		k.rotation.y = randf() * TAU
		kumeler.append([k, randf_range(0.8, 1.6), randf_range(0.0, 0.4)])
	var perdeler: Array = []
	var a0 := randf() * TAU
	for k in 7:
		var a := a0 + k * TAU / 7.0 + randf_range(-0.2, 0.2)
		var r := randf_range(4.6, 5.6)
		var pd := O.mi(v, "perde", O.su("K", 0.66), {"dalga": 0.06, "akis": 0.5, "salinim": 0.05, "kopuk": 0.7})
		kok.add_child(pd)
		var lp := Vector3(cos(a) * r, 0, sin(a) * r)
		lp.y = Game.terrain_height(at.x + lp.x, at.z + lp.z) - at.y
		pd.position = lp
		pd.look_at(kok.global_position, Vector3.UP)
		pd.global_position = kok.global_position + lp   # look_at konumu bozmaz; perde merkeze bakar
		perdeler.append([pd, 0.1 + k * 0.05, randf_range(0.85, 1.1), randf_range(-0.25, 0.25)])
	var dm: GPUParticles3D = null
	if uzak < 60.0:
		dm = O.damla(30, 4.5, Vector3.DOWN, 30.0, 0.3, 0.8, ["F4FCFF", "B7D3E0"], false)
		(dm.process_material as ParticleProcessMaterial).gravity = Vector3(0, -0.6, 0)
		dm.lifetime = 1.6
		kok.add_child(dm)
		dm.position = Vector3(0, 4.0, 0)
	var hd := {"dm": dm}
	O.surec(kok, 5.7, func(x: float):
		var gir := clampf(x / 0.6, 0.0, 1.0)
		var son := clampf((x - 5.0) / 0.6, 0.0, 1.0)
		ortu.scale = Vector3.ONE * 6.0 * (0.3 + 0.7 * gir)
		ortu.set_instance_shader_parameter("sonum", maxf(0.9 * (1.0 - gir), son))
		for e in kumeler:
			var k: MeshInstance3D = e[0]
			var u := clampf((x - float(e[2])) / 0.3, 0.0, 1.0)
			k.scale = Vector3(1.0, u, 1.0) * float(e[1]) + Vector3.ONE * 0.001
			k.set_instance_shader_parameter("sonum", son)
		for e in perdeler:
			var pd: MeshInstance3D = e[0]
			var u := clampf((x - float(e[1])) / 0.35, 0.0, 1.0)
			var sc: float = e[2]
			pd.scale = Vector3(sc * (0.6 + 0.4 * u), sc * u + 0.001, sc)
			pd.position.x += float(e[3]) * 0.02 / 60.0
			pd.set_instance_shader_parameter("sonum", maxf(1.0 - u, clampf((x - 4.7) / 0.5, 0.0, 1.0)))
		var p = hd["dm"]
		if p != null and is_instance_valid(p) and x > 5.0:
			p.emitting = false)
	if not WaterWaves.ground_on_water(at, 6.0, "decal"):
		O.YI.ekle(at, 5.5, O.YI.SU, 5.6)
