extends RefCounted
## Doton: Iwahiraki — özgün toprak tekniği (DENEME, jutsu listesine bağlı değil).
## Havada bir şey uçmaz: yerde yarık ilerler, iki yanından levhalar kalkar; hedefin altında levhalar yelpaze gibi açılır.
const K := preload("res://scripts/combat/fx/fx_parca.gd")
const AD := "iwahiraki"
static var zemin := Callable()     # (x, z) -> yükseklik


static func _yer(p: Vector3) -> Vector3:
	return Vector3(p.x, zemin.call(p.x, p.z) if zemin.is_valid() else 0.0, p.z)


## yerden fırlayan levhalar + dipteki yarık; durur, sonra geri gömülür
class Kaya extends Node3D:
	var t := 0.0
	var kal := 3.2
	var L: Array = []        # [düğüm, boy, gecikme]
	var yarik: MeshInstance3D
	var isi: OmniLight3D
	var guc := 0.0

	func _process(dt: float) -> void:
		t += dt
		for q in L:
			var b := clampf((t - q[2]) / 0.17, 0.0, 1.0)
			var y := 1.0 - pow(1.0 - b, 3.0) + 0.20 * sin(b * PI)
			var s := smoothstep(kal, kal + 0.9, t + q[2])
			q[0].visible = b > 0.0
			q[0].scale = Vector3(q[1], q[1] * maxf(0.02, y), q[1])
			q[0].position = q[3] - q[0].basis.y.normalized() * 3.2 * q[1] * s
			q[0].set_instance_shader_parameter("sicak", pow(1.0 - clampf((t - q[2]) / 1.3, 0.0, 1.0), 1.6))
		yarik.set_instance_shader_parameter("kor", pow(1.0 - clampf(t / 1.8, 0.0, 1.0), 1.3))
		yarik.set_instance_shader_parameter("sol", minf(1.0, t / 0.05) * (1.0 - smoothstep(kal + 0.5, kal + 1.6, t)))
		if isi:
			isi.light_energy = guc * pow(1.0 - clampf(t / 0.7, 0.0, 1.0), 2.0)
		if t > kal + 1.8:
			queue_free()


static func _levha(d: Kaya, i: int, p: Vector3, yon: float, egim: float, boy: float, gec: float) -> void:
	var m := K.parca(d, K.mesh(AD, "levha_%d" % i), K.boya("iwahiraki/tas"), true)
	m.basis = Basis(Vector3.UP, yon) * Basis(Vector3.RIGHT, egim) * Basis(Vector3.UP, randf_range(-0.3, 0.3))
	d.L.append([m, boy, gec, p])


static func _yarik(d: Kaya, en: Vector2, cizgi: float) -> void:
	var pm := PlaneMesh.new()
	pm.size = en
	d.yarik = K.parca(d, pm, K.boya("iwahiraki/yarik", {"cizgi": cizgi}))
	d.yarik.position.y = 0.07


static func _sac(d: Node3D, R: float, n: int, tozn: int) -> void:
	K.sacil(d, K.mesh(AD, "parca"), K.boya("iwahiraki/tas"), {"n": n, "omur": 1.0, "ac": 55.0, "v0": 3.0 * R, "v1": 9.0 * R, "boy0": 0.12 * R, "boy1": 0.42 * R, "gy": -19.0, "alan": 0.6 * R, "egri": [Vector2(0, 1), Vector2(0.85, 1), Vector2(1, 0)]})
	K.sacil(d, K.mesh(AD, "toz"), K.boya("iwahiraki/toz"), {"n": tozn, "omur": 0.75, "ac": 88.0, "v0": 1.5 * R, "v1": 5.5 * R, "boy0": 0.45 * R, "boy1": 1.15 * R, "gy": 0.8, "fren": 6.0, "alan": 0.7 * R, "egri": [Vector2(0, 0.3), Vector2(0.18, 1), Vector2(1, 0)]})


class Ucus extends Node3D:
	var R := 1.0
	var son := Vector3.INF
	var n := 0

	func _process(_dt: float) -> void:
		var p := global_position
		if son == Vector3.INF:
			son = p
			return
		var y := Vector3(p.x - son.x, 0, p.z - son.z)
		if y.length() < 1.15 * R:
			return
		son = p
		n += 1
		adim.call(self, p, y.normalized(), n)

	var adim := Callable()


static func _adim(u: Ucus, p: Vector3, y: Vector3, n: int) -> void:
	sira(u.get_tree().current_scene, p, y, u.R, n)


## Yarığın bir adımı: iki yandan kalkan levha çifti (y = ilerleme yönü, n = kaçıncı adım)
static func sira(ust: Node, p: Vector3, y: Vector3, R: float, n: int) -> void:
	var d := Kaya.new()
	d.kal = 1.7
	var yan := y.cross(Vector3.UP)
	var ac := atan2(y.x, y.z)
	for s in [-1.0, 1.0]:
		var boy := R * randf_range(0.34, 0.50) * minf(1.0, 0.55 + n * 0.09)
		_levha(d, randi() % 4, yan * s * R * randf_range(0.42, 0.62) + y * randf_range(-0.3, 0.3) * R, atan2(yan.x * s, yan.z * s), randf_range(0.42, 0.75), boy, randf_range(0.0, 0.05))
	_yarik(d, Vector2(1.5, 2.1) * R, 1.0)
	d.yarik.rotation.y = ac
	ust.add_child(d)
	d.global_position = _yer(p)
	_sac(d, R * 0.55, 7, 5)
	d._process(0.0)


static func ucus(R: float) -> Node3D:
	var d := Ucus.new()
	d.R = R
	d.adim = _adim
	return d


static func carpma(R: float) -> Node3D:
	var d := Kaya.new()
	d.kal = 4.0
	var a0 := randf() * TAU
	for i in 7:
		var a := a0 + i / 7.0 * TAU + randf_range(-0.16, 0.16)
		_levha(d, i % 3, Vector3(sin(a), 0, cos(a)) * R * randf_range(0.85, 1.1), a, randf_range(0.60, 0.95), R * randf_range(0.72, 1.02), 0.05 + randf_range(0.0, 0.05))
	for i in 5:
		var a := a0 + 0.4 + i / 5.0 * TAU
		_levha(d, (i + 1) % 4, Vector3(sin(a), 0, cos(a)) * R * 0.38, a, randf_range(0.14, 0.38), R * randf_range(0.70, 0.92), 0.0)
	_yarik(d, Vector2.ONE * R * 7.0, 0.0)
	d.guc = 6.0
	d.isi = K.isik(d, Color(1.0, 0.62, 0.25), 6.0, 10.0 * R)
	d.isi.position.y = 0.8 * R
	_sac(d, R, 34, 20)
	d._process(0.0)
	return d
