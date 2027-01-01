extends RefCounted
## Suiton: Mizuame Nabara v2 (Suiton rehberi kart 042): düşük parlaklıklı, loblu şurup zemini.
## Oynanış eskisiyle birebir (suiton_g6.mizuame_nabara): meşguliyet 0.8, göl yapanın 5 m önünde (zemin), 10 sn boyunca 0.5 sn'de bir
## 4.5 m içindeki düşmanlara 0.6 sn bağ; her üçüncü vuruşta ayakta tel. Hasar yok.
## Görsel: plan/blender/suiton/v2/suiton_mizuame_nabara.py → data/fx_suiton_mizuame_nabara.bin. Ağızdan kalın şurup kolu yere kıvrılır,
## ağır topaklar sıçrar, iki yana dallanan kalın kıyılı göl yavaşça yayılır; içindekilerin ayağında uzayıp ortadan kopan teller,
## ayrılan ayağın izi gecikmeli kapanır; sonunda parlaklık dıştan içe söner. Kurulu / tetiklenmiş / tükenmiş: köpük çarpanı ile.

const ID := "suiton_mizuame_nabara"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const R_GOL := 4.4   # görsel göl yarıçapı (etki 4.5)


static func _duz(d: Vector3) -> Vector3:
	var f := Vector3(d.x, 0.0, d.z)
	return f.normalized() if f.length() > 0.01 else Vector3.FORWARD


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 0.8)
	var d = pj.fwd(c, t)
	var f := _duz(d)
	var at = pj.gp(c.global_position + d * 5.0)
	var Y := O.su("Y", 0.6)
	_dok(pj, c, v, f, at)
	pj.after(0.15, func(): _topak(v, at))
	var gol := [null]
	pj.after(0.3, func():
		gol[0] = _gol(pj, v, at, f))
	pj.every(10.0, 0.5, func(i, _k):
		var dolu := false
		for e in pj.enemies_near(c, at, 4.5):
			pj.st(e, "bind", 0.6)
			dolu = true
			_ayak(pj, v, pj.gp(e.global_position), Y)
			if i % 3 == 0:
				_tel(pj, v, pj.gp(e.global_position), _duz(e.global_position - at))
		if dolu and gol[0] != null and is_instance_valid(gol[0]):
			gol[0].set_meta("tetik", 0.5), Callable())
	Sfx.play("water", at, 0.6)


## 0-0.6 sn: ağızdan yere kıvrılan kalın kol (kökten uca belirir, sonra göle çekilir)
static func _dok(pj, c: Node3D, v: Dictionary, f: Vector3, at: Vector3) -> void:
	var m := O.mi(v, "akis", O.su("Y", 0.6), {"akis": 2.0, "dalga": 0.04})
	var g0: Vector3 = pj.gp(c.global_position)
	O.sahne().add_child(m)
	var yat := Vector3(at.x - g0.x, 0.0, at.z - g0.z).length()
	m.global_position = g0
	m.look_at(g0 + f, Vector3.UP)
	m.scale = Vector3(1.0, 1.0, maxf(0.5, yat / 5.0))
	m.set_instance_shader_parameter("sonum", 1.0)
	O.surec(m, 0.75, func(x: float):
		if x < 0.3:
			m.set_instance_shader_parameter("sonum", 1.0 - x / 0.3)
		else:
			m.set_instance_shader_parameter("sonum", clampf((x - 0.35) / 0.4, 0.0, 1.0)))
	Sfx.play("water", g0, 0.5, 0.6)


## 0.15 sn: ilk temasta ağır topaklar sıçrar ve düşer
static func _topak(v: Dictionary, at: Vector3) -> void:
	var Y := O.su("Y", 0.6)
	for k in 5:
		var m := O.mi(v, "topak", Y, {"akis": 1.0, "dalga": 0.02})
		O.sahne().add_child(m)
		var a := k * TAU / 5.0 + randf_range(-0.3, 0.3)
		var hz := Vector3(cos(a) * randf_range(1.5, 3.0), randf_range(3.0, 4.5), sin(a) * randf_range(1.5, 3.0))
		var p0 := at + Vector3.UP * 0.3
		m.global_position = p0
		m.scale = Vector3.ONE * randf_range(0.9, 1.5)
		O.surec(m, 0.75, func(x: float):
			var p := p0 + hz * x + Vector3(0, -8.0, 0) * x * x
			if p.y < at.y + 0.05:
				p.y = at.y + 0.05
				m.scale = m.scale.lerp(Vector3(1.6, 0.25, 1.6), 0.3)
			m.global_position = p
			var hv := hz + Vector3(0, -16.0, 0) * x
			if hv.length() > 0.5 and p.y > at.y + 0.1:
				m.look_at(p + hv, Vector3.RIGHT if absf(hv.normalized().y) > 0.95 else Vector3.UP)
			m.set_instance_shader_parameter("sonum", clampf((x - 0.5) / 0.25, 0.0, 1.0)))
	var d := O.damla(14, 0.6, Vector3.UP, 50.0, 2.0, 4.0, ["DAF7DA", "5CA69C"], true)
	(d.process_material as ParticleProcessMaterial).gravity = Vector3(0, -16.0, 0)
	O.sahne().add_child(d)
	d.global_position = at + Vector3.UP * 0.3
	d.get_tree().create_timer(1.0).timeout.connect(d.queue_free)


## Göl: hızla 0.9'a açılır, kıyı yavaşça ilerler; eğime oturur; tetiklenince kıyı parlar; 10 sn sonunda dıştan içe söner
static func _gol(pj, v: Dictionary, at: Vector3, f: Vector3) -> MeshInstance3D:
	var m := O.mi(v, "gol", O.su("Y", 0.6), {"akis": 0.25, "dalga": 0.025, "kopuk": 1.0})
	O.sahne().add_child(m)
	# eğime oturt: dört noktadan yüzey normali
	var yan := f.cross(Vector3.UP).normalized()
	var a1: Vector3 = pj.gp(at + yan * 3.0)
	var a2: Vector3 = pj.gp(at - yan * 3.0)
	var b1: Vector3 = pj.gp(at + f * 3.0)
	var b2: Vector3 = pj.gp(at - f * 3.0)
	var n := (b1 - b2).cross(a1 - a2).normalized()
	if n.y < 0.0:
		n = -n
	if n.y < 0.6:
		n = Vector3.UP
	var x_ := n.cross(f).normalized()
	m.global_basis = Basis(x_, n, x_.cross(n)).orthonormalized()
	m.global_position = at + Vector3.UP * 0.02
	m.set_meta("tetik", 0.0)
	var bs := m.global_basis
	O.surec(m, 10.3, func(x: float):
		var r := 0.25 + 0.65 * (1.0 - pow(1.0 - minf(1.0, x / 0.5), 2.0)) + 0.1 * minf(1.0, maxf(0.0, x - 0.5) / 2.5)
		m.global_basis = Basis(bs.x * R_GOL * r, bs.y * 2.0, bs.z * R_GOL * r)
		var tk: float = m.get_meta("tetik", 0.0)
		if tk > 0.0:
			m.set_meta("tetik", maxf(0.0, tk - 1.0 / 60.0))
		m.set_instance_shader_parameter("kopuk", 1.0 + 0.6 * tk / 0.5)
		m.set_instance_shader_parameter("sonum", clampf((x - 8.9) / 1.4, 0.0, 1.0)))
	return m


## Ayrılan ayağın izi: kabarık kenarlı çukur, gecikmeli kapanır
static func _ayak(pj, v: Dictionary, g: Vector3, Y: Material) -> void:
	var m := O.mi(v, "ayak", Y, {"akis": 0.0, "dalga": 0.0, "kopuk": 1.0})
	O.sahne().add_child(m)
	m.global_position = g + Vector3.UP * 0.06 + Vector3(randf_range(-0.2, 0.2), 0, randf_range(-0.2, 0.2))
	m.rotation.y = randf() * TAU
	O.surec(m, 1.6, func(x: float):
		var k := clampf((x - 0.6) / 1.0, 0.0, 1.0)
		m.scale = Vector3(1.0 - 0.75 * k, 1.0 - 0.6 * k, 1.0 - 0.75 * k) * 1.4
		m.set_instance_shader_parameter("sonum", clampf((x - 1.1) / 0.5, 0.0, 1.0)))


## Ayakla yer arasında uzayıp ortadan kopan teller
static func _tel(pj, v: Dictionary, g: Vector3, yon: Vector3) -> void:
	var Y := O.su("Y", 0.6)
	for k in 3:
		var m := O.mi(v, "tel", Y, {"akis": 0.0, "dalga": 0.0})
		O.sahne().add_child(m)
		var a := randf() * TAU
		m.global_position = g + Vector3(cos(a), 0, sin(a)) * randf_range(0.12, 0.3)
		m.rotation = Vector3(randf_range(-0.25, 0.25), randf() * TAU, randf_range(-0.25, 0.25))
		var hz := randf_range(0.8, 1.3)
		O.surec(m, 0.7, func(x: float):
			var u := clampf(x / 0.4, 0.0, 1.0)
			m.scale = Vector3(1.0 - 0.45 * u, 0.25 + hz * u, 1.0 - 0.45 * u)
			m.set_instance_shader_parameter("sonum", clampf((x - 0.35) / 0.3, 0.0, 1.0)))
	Sfx.play("water", g, 0.45, 0.35)
