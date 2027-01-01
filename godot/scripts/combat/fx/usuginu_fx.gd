extends RefCounted
## Fuuton: Usuginu — özgün rüzgâr tekniği (DENEME, jutsu listesine bağlı değil).
## İpek gibi ince hava şeritleri dolanarak gider; hedefte gerilip yukarı doğru açılır, tel tel dağılır.
const K := preload("res://scripts/combat/fx/fx_parca.gd")
const AD := "usuginu"


static func _tuy_boya() -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.albedo_color = Color(1.5, 1.75, 1.7)
	return m


class Ucus extends Node3D:
	var t := 0.0
	var R := 1.0
	var ip: Array = []

	func _process(dt: float) -> void:
		t += dt
		var b := clampf(t / 0.32, 0.0, 1.0)
		for i in 3:
			ip[i].rotation.z += dt * [-11.0, -15.0, -8.0][i]
			var n := 1.0 + 0.07 * sin(t * 13.0 + i * 2.0)
			ip[i].scale = Vector3(n, n, lerpf(0.4, 1.0, b)) * R * (0.25 + 0.75 * (1.0 - pow(1.0 - b, 3.0)))


static func ucus(R: float) -> Node3D:
	var d := Ucus.new()
	d.R = R
	for i in 3:
		d.ip.append(K.parca(d, K.mesh(AD, "ipek_%d" % i), K.boya("usuginu/ipek", {"hiz": 2.6 + 0.5 * i, "sik": [13.0, 9.0, 6.0][i], "dolu": 0.34})))
	K.sacil(d, K.mesh(AD, "tuy"), _tuy_boya(), {"n": 26, "omur": 0.6, "bir": false, "ac": 180.0, "v0": 1.0, "v1": 4.0, "boy0": 0.12, "boy1": 0.40, "gy": 0.6, "alan": 0.9 * R, "hizala": true})
	d._process(0.0)
	return d


class Carpma extends Node3D:
	var t := 0.0
	var R := 1.0
	var ac: Array = []
	var yer: Array = []

	func _process(dt: float) -> void:
		t += dt
		for i in 2:
			var b := clampf((t - i * 0.05) / (0.95 - 0.15 * i), 0.0, 1.0)
			var a := 1.0 - pow(1.0 - minf(1.0, b * 3.4), 3.0)
			ac[i].visible = b > 0.0 and b < 1.0
			ac[i].rotation.y += dt * [9.5, 6.5][i] * (1.0 - 0.75 * b)
			ac[i].scale = Vector3(0.30 + 0.75 * a + 0.30 * b, 0.20 + 0.85 * a + 0.25 * b, 0.30 + 0.75 * a + 0.30 * b) * R
			ac[i].set_instance_shader_parameter("acil", 0.25 + 1.0 * a)
			ac[i].set_instance_shader_parameter("erime", smoothstep(0.36, 1.0, b))
		for i in 2:
			var h := clampf((t - 0.07 * i) / 0.65, 0.0, 1.0)
			yer[i].visible = h > 0.0 and h < 1.0
			var w := R * lerpf(0.5, 3.4 - 0.9 * i, 1.0 - pow(1.0 - h, 3.0))
			yer[i].scale = Vector3(w, R, w)
			yer[i].rotation.y += dt * (7.0 + 3.0 * i) * (1.0 - h)
			yer[i].set_instance_shader_parameter("erime", h * h)
		if t > 2.0:
			queue_free()


static func carpma(R: float) -> Node3D:
	var d := Carpma.new()
	d.R = R
	for i in 2:
		d.ac.append(K.parca(d, K.mesh(AD, "acilim_%d" % i), K.boya("usuginu/ipek", {"hiz": 2.2, "sik": [14.0, 9.0][i], "dolu": 0.32})))
		d.yer.append(K.parca(d, K.mesh(AD, "yer"), K.boya("usuginu/ipek", {"hiz": 1.4, "sik": 4.0, "dolu": 0.62})))
		d.yer[i].position.y = 0.06 + 0.1 * i
	K.sacil(d, K.mesh(AD, "tuy"), _tuy_boya(), {"n": 54, "omur": 1.0, "ac": 80.0, "v0": 3.0, "v1": 9.0, "boy0": 0.14, "boy1": 0.5, "gy": 1.0, "fren": 5.0, "alan": 0.8 * R, "hizala": true})
	d._process(0.0)
	return d
