extends RefCounted
## Suiton: Hōmatsu Rappa v2 (Suiton rehberi kart 045): önden gelen köpük dalgası ve kaygan tortu (palet B).
## Oynanış eskisiyle birebir (suiton_g18.homatsu_rappa): meşguliyet 0.9; ağızdan 0.05 sn arayla üç köpük topağı (hız 20, ömür 0.6,
## yarıçap 0.7, hasar 0.15); 0.1 + k*0.06 sn'de 2 → 12.8 m boyunca 10 nokta: 2 m içindekine hasar 0.15, knock 6, light, 3 sn yavaşlama.
## Görsel: plan/blender/suiton/v2/suiton_homatsu_rappa.py → data/fx_suiton_homatsu_rappa.bin. Ağız çıkışında kabarcık karışmış berrak dil;
## ön hatta iri köpük adaları birbiri üzerinden yuvarlanır, arkalarında beyaz parçalı, kenarı net kaygan tortu (vuruş yarıçapı kadar);
## içine basanın ayağı boş halka açar, kenarlardan küçük köpükler geri dolar.

const ID := "suiton_homatsu_rappa"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 0.9)
	var d = pj.fwd(c, t)
	var from = pj._mouth_pos(c)
	var side = d.cross(Vector3.UP).normalized()
	_agiz(pj, c, v, d)
	for i in 3:
		pj.after(i * 0.05, func():
			if pj.live(c):
				var dir: Vector3 = (d - Vector3.UP * 0.25 + side * (i - 1) * 0.15).normalized()
				var pr = pj.shot(c, from, dir, 20.0, _top(v), pj.inf(c, ID, 0.15, {"element": "suiton"}), null, false, 0.6, func(p, _h):
					_yigin(v, pj.gp(p), 0.8, d))
				if pr:
					pr.radius = 0.7)
	for k in 10:
		pj.after(0.1 + k * 0.06, func():
			var q = pj.gp(c.global_position + d * (2.0 + k * 1.2)) + Vector3.UP * 0.4
			_dalga(pj, v, pj.gp(q), d, k)
			for e in pj.hit(c, q, 2.0, pj.inf(c, ID, 0.15, {"knock": 6.0, "kind": "light", "element": "suiton", "dir": d})):
				pj.st(e, "slow", 3.0)
				_bosluk(v, pj.gp(e.global_position)))
	Sfx.play("water", c.global_position, 0.8)


## Ağız çıkışı 0.45 sn: berrak su diline küçük beyaz kabarcıklar karışır
static func _agiz(pj, c: Node3D, v: Dictionary, d: Vector3) -> void:
	var m := O.mi(v, "akis", O.su("B", 0.6), {"akis": 3.5, "dalga": 0.04, "kopuk": 1.0})
	O.sahne().add_child(m)
	var cw = weakref(c)   # yapan silinebilir
	O.surec(m, 0.45, func(x: float):
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			m.visible = false
			return
		m.global_position = pj._mouth_pos(cc)
		m.look_at(m.global_position + d, Vector3.UP)
		var u := clampf(x / 0.08, 0.0, 1.0)
		m.scale = Vector3(u, u, 0.3 + 0.7 * u)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.3) / 0.15, 0.0, 1.0)))
	var b := O.damla(10, 0.12, Vector3(0, 0.2, -1), 25.0, 3.0, 6.0, ["F2FBFF", "B9F4FF"], true)
	(b.process_material as ParticleProcessMaterial).gravity = Vector3(0, -2.0, 0)
	b.global_basis = Basis.looking_at(d, Vector3.UP)
	O.sahne().add_child(b)
	b.global_position = pj._mouth_pos(c)
	b.get_tree().create_timer(1.0).timeout.connect(b.queue_free)
	Sfx.play("water", pj._mouth_pos(c), 1.3, 0.5)


## Köpük topağı mermisi: küçük köpük adası + arkaya dökülen kabarcıklar
static func _top(v: Dictionary) -> Node3D:
	var h := Node3D.new()
	var m := O.mi(v, "kopuk%d" % randi_range(0, 1), O.su("B", 0.6), {"akis": 1.0, "dalga": 0.05, "kopuk": 1.0})
	m.scale = Vector3.ONE * 0.6
	m.rotation = Vector3(randf() * TAU, randf() * TAU, 0)
	h.add_child(m)
	var b := O.damla(10, 0.3, Vector3(0, 0.3, 1), 40.0, 0.5, 1.5, ["F2FBFF", "B9F4FF"], false)
	(b.process_material as ParticleProcessMaterial).gravity = Vector3(0, -3.0, 0)
	b.lifetime = 0.5
	h.add_child(b)
	return h


## Topağın düştüğü yerde küçük köpük yığını (2 sn)
static func _yigin(v: Dictionary, g: Vector3, s: float, d: Vector3) -> void:
	var m := O.mi(v, "kopuk%d" % randi_range(0, 1), O.su("B", 0.6), {"akis": 0.6, "dalga": 0.04, "kopuk": 1.0})
	O.sahne().add_child(m)
	m.global_position = g + Vector3.UP * 0.1
	m.rotation.y = randf() * TAU
	O.surec(m, 2.0, func(x: float):
		var u := 1.0 - pow(1.0 - minf(1.0, x / 0.2), 2.0)
		m.scale = Vector3(1.0, 0.55, 1.0) * s * (0.4 + 0.6 * u) * (1.0 - 0.3 * clampf((x - 1.2) / 0.8, 0.0, 1.0))
		m.set_instance_shader_parameter("sonum", clampf((x - 1.3) / 0.7, 0.0, 1.0)))
	Sfx.play("water", g, 1.5, 0.3)


## Ön hat: iri köpük adası öne yuvarlanır (bir sonrakinin üstüne biner), arkasında parçalı kaygan tortu (2 m, 4 sn)
static func _dalga(pj, v: Dictionary, g: Vector3, d: Vector3, k: int) -> void:
	var B := O.su("B", 0.6)
	var uzak := O.kamera_uzak(g)
	var yan: Vector3 = d.cross(Vector3.UP).normalized()
	for j in (2 if uzak < 35.0 else 1):
		var m := O.mi(v, "kopuk%d" % ((k + j) % 2), B, {"akis": 1.2, "dalga": 0.05, "kopuk": 1.0})
		var kok := Node3D.new()
		O.sahne().add_child(kok)
		kok.add_child(m)
		var p0 := g + yan * randf_range(-1.0, 1.0) * (0.3 + 0.6 * j) + Vector3.UP * 0.35
		var s := randf_range(1.2, 1.6) * (1.0 if j == 0 else 0.75)
		var r0 := randf() * TAU
		O.surec(kok, 1.6, func(x: float):
			var u := clampf(x / 0.55, 0.0, 1.0)
			var e := 1.0 - pow(1.0 - u, 2.0)
			kok.global_position = p0 + d * (1.3 * e) + Vector3.UP * (0.35 * sin(u * PI) + 0.2 * (1.0 - e))
			# öne yuvarlanma: yan eksen çevresinde dönüş
			kok.global_basis = Basis(yan, r0 + e * 2.6) * Basis(Vector3.UP, r0)
			var cok := clampf((x - 0.7) / 0.9, 0.0, 1.0)
			m.scale = Vector3(s, s * (0.9 - 0.45 * cok), s) * (0.35 + 0.65 * minf(1.0, x / 0.15))
			m.set_instance_shader_parameter("sonum", clampf((x - 1.0) / 0.6, 0.0, 1.0)))
	# tortu: beyaz parçalı taban (A gürültüsü ~0.33 sonumda delik açar); 4 sn sonra çözülür
	var tb := O.mi(v, "taban", B, {"akis": 0.15, "dalga": 0.0, "kopuk": 1.0})
	O.sahne().add_child(tb)
	tb.global_position = g + d * 0.6 + Vector3.UP * 0.02
	tb.rotation.y = randf() * TAU
	O.surec(tb, 5.0, func(x: float):
		var r := 2.0 * (0.5 + 0.5 * (1.0 - pow(1.0 - minf(1.0, x / 0.4), 2.0)))
		tb.scale = Vector3(r, 1.0, r)
		tb.set_instance_shader_parameter("sonum", 0.33 + 0.67 * clampf((x - 4.0) / 1.0, 0.0, 1.0)))
	if uzak < 30.0:
		for b in 2:
			var kb := O.mi(v, "kabarcik", B, {"akis": 0.0, "dalga": 0.01})
			O.sahne().add_child(kb)
			var bp := g + Vector3(randf_range(-1, 1), randf_range(0.3, 1.2), randf_range(-1, 1))
			var hz: Vector3 = d * randf_range(0.5, 1.5) + Vector3.UP * randf_range(0.4, 1.0)
			var bs := randf_range(2.5, 5.0)
			var om := randf_range(0.8, 1.6)
			O.surec(kb, om, func(x: float):
				kb.global_position = bp + hz * (x / 1.6)
				kb.scale = Vector3.ONE * bs * (1.0 + 0.06 * sin(x * 17.0))
				kb.set_instance_shader_parameter("sonum", clampf((x - om + 0.12) / 0.12, 0.0, 1.0)))
	if k % 3 == 0:
		Sfx.play("water", g, 1.1, 0.5)


## Ayak teması: tortuda boş halka açılır, kenarlardan küçük köpükler 1.2 sn'de geri dolar
static func _bosluk(v: Dictionary, g: Vector3) -> void:
	var B := O.su("B", 0.6)
	for i in 6:
		var m := O.mi(v, "kirinti", B, {"akis": 0.0, "dalga": 0.02})
		O.sahne().add_child(m)
		var a := i * TAU / 6.0 + randf_range(-0.2, 0.2)
		var dis := Vector3(cos(a), 0, sin(a))
		O.surec(m, 1.4, func(x: float):
			var acil := clampf(x / 0.15, 0.0, 1.0)
			var dol := clampf((x - 0.3) / 0.9, 0.0, 1.0)
			var r := 0.25 + 0.5 * acil - 0.6 * dol * dol
			m.global_position = g + dis * maxf(0.05, r) + Vector3.UP * 0.05
			m.scale = Vector3.ONE * (1.4 - 0.6 * dol)
			m.set_instance_shader_parameter("sonum", clampf((x - 1.1) / 0.3, 0.0, 1.0)))
