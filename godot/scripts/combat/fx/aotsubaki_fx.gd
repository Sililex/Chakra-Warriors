extends RefCounted
## Suiton: Aotsubaki — özgün su tekniği (DENEME, jutsu listesine bağlı değil).
## Burgulu mızrak uçar; çarpınca üç kat taç yaprak kamelya gibi içten dışa açılır, ağırlaşıp yere dökülür.
const K := preload("res://scripts/combat/fx/fx_parca.gd")
const AD := "aotsubaki"


static func _su(tur: int, hiz: float, sik: float) -> ShaderMaterial:
	return K.boya("aotsubaki/su", {"tur": tur, "hiz": hiz, "sik": sik})


static func _damla_boya() -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = Color(0.45, 1.5, 1.9)
	return m


class Ucus extends Node3D:
	var t := 0.0
	var R := 1.0
	var g := Node3D.new()
	var s: MeshInstance3D

	func _process(dt: float) -> void:
		t += dt
		var b := clampf(t / 0.30, 0.0, 1.0)
		var q := 1.0 - pow(1.0 - b, 3.0) + 0.14 * sin(b * PI)
		g.scale = Vector3(q, q, lerpf(0.35, 1.0, smoothstep(0.05, 0.45, t))) * R
		g.rotation.z -= dt * 9.0
		s.rotation.z -= dt * 5.0


static func ucus(R: float) -> Node3D:
	var d := Ucus.new()
	d.R = R
	d.add_child(d.g)
	K.parca(d.g, K.mesh(AD, "mizrak"), _su(0, 3.2, 6.0))
	d.s = K.parca(d.g, K.mesh(AD, "serit"), _su(1, 3.6, 3.0))
	K.isik(d, Color(0.35, 0.75, 1.0), 1.4, 6.0 * R)
	K.sacil(d, K.mesh(AD, "damla"), _damla_boya(), {"n": 46, "omur": 0.55, "bir": false, "ac": 180.0, "v0": 0.8, "v1": 3.2, "boy0": 0.12, "boy1": 0.42, "gy": -9.0, "alan": 0.5 * R, "hizala": true})
	d._process(0.0)
	return d


class Carpma extends Node3D:
	var t := 0.0
	var R := 1.0
	var tac: Array = []
	var sutun: MeshInstance3D
	var halka: MeshInstance3D
	var isi: OmniLight3D

	func _process(dt: float) -> void:
		t += dt
		for i in 3:
			var b := clampf((t - i * 0.045) / 0.92, 0.0, 1.0)
			var a := 1.0 - pow(1.0 - minf(1.0, b * 4.6), 3.0)
			var dus := smoothstep(0.42, 1.0, b)
			tac[i].visible = b > 0.0 and b < 1.0
			tac[i].scale = Vector3(a * (0.55 + 0.45 * a) + 0.16 * dus, a * (1.0 - 0.62 * dus * dus) + 0.01, a * (0.55 + 0.45 * a) + 0.16 * dus) * R
			tac[i].rotation.y += dt * [1.1, -0.5, 0.3][i] * (1.0 - b)
			tac[i].set_instance_shader_parameter("erime", smoothstep(0.38, 1.0, b))
			tac[i].set_instance_shader_parameter("acil", 0.3 + 0.95 * a)
		var s := clampf(t / 0.62, 0.0, 1.0)
		sutun.visible = s < 1.0
		sutun.scale = Vector3(1.0 - 0.45 * s, 0.05 + 1.15 * (1.0 - pow(1.0 - minf(1.0, s * 2.4), 3.0)), 1.0 - 0.45 * s) * R
		sutun.set_instance_shader_parameter("erime", smoothstep(0.30, 1.0, s))
		var h := clampf(t / 0.55, 0.0, 1.0)
		halka.visible = h < 1.0
		var w := R * lerpf(0.8, 4.4, 1.0 - pow(1.0 - h, 3.0))
		halka.scale = Vector3(w, R * 1.6, w)
		halka.set_instance_shader_parameter("erime", h * h)
		isi.light_energy = 5.0 * pow(1.0 - clampf(t / 0.5, 0.0, 1.0), 2.0)
		if t > 2.0:
			queue_free()


static func carpma(R: float) -> Node3D:
	var d := Carpma.new()
	d.R = R
	for i in 3:
		d.tac.append(K.parca(d, K.mesh(AD, "tac_%d" % i), _su(2, 1.6 + 0.3 * i, 5.0)))
	d.sutun = K.parca(d, K.mesh(AD, "sutun"), _su(3, 3.4, 7.0))
	d.halka = K.parca(d, K.mesh(AD, "halka"), _su(4, 1.2, 22.0))
	d.halka.position.y = 0.05
	d.isi = K.isik(d, Color(0.45, 0.8, 1.0), 5.0, 11.0 * R)
	d.isi.position.y = R
	K.sacil(d, K.mesh(AD, "damla"), _damla_boya(), {"n": 90, "omur": 0.95, "ac": 62.0, "v0": 4.0, "v1": 11.5, "boy0": 0.14, "boy1": 0.55, "gy": -17.0, "alan": 0.6 * R, "hizala": true})
	d._process(0.0)
	return d
