extends RefCounted
## Fūton: Daitoppa v2 (Fūton rehberi kart 002, palet H): yere yakın geniş fırtına cephesi.
## Oynanış eskisiyle birebir (futon_g1.fuuton_daitoppa): nişan yönü (dikey -0.2..0.3), ağız ve atanın zemini, iki saç / kumaş savrulması
## (0 ve 0.14 sn), anında beş isabet küresi (2 + 2.4k m, yarıçap 1.5 + 0.5k, hasar 12 × güç × element, savurma 22, kaldırma 3, ağır,
## donma 0.05); meşguliyet yok.
## Görsel: plan/blender/futon/v2/fuuton_daitoppa.py → data/fx_fuuton_daitoppa.bin. Ağızdan nefes lifleri; iki yanda dışa kıvrılan kalın
## hava sırtları kökten uca açılır, ortadaki koridor açık kalır; önde alçak bombeli cephe 0.32 sn'de 14 m'ye gider, arkasında kesik yaylar;
## 0.14 sn'deki ikinci savrulmayla koridor kenarında hız çizgileri. Toz cepheyi geriden izler (zeminin rengi), otlar sırayla yatar,
## savrulan bedenlerin arkasında V biçimli iz kalır.

const ID := "fuuton_daitoppa"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/futon_v2/f0110_yardim.gd")
const FL := preload("res://scripts/combat/fx/lib/futon_lib.gd")
const L := 14.0
const CEPHE_T := 0.32


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var m = Jutsu._mult(c) * Jutsu._elem_bonus(c, "fuuton")
	var d = Jutsu._aim(c, t)
	d.y = clampf(d.y, -0.2, 0.3)
	var yd := Vector3(d.x, 0.0, d.z)
	yd = yd.normalized() if yd.length() > 0.05 else Vector3.FORWARD
	Sfx.play("wind", c.global_position)
	var mo = Jutsu._mouth(c)
	var g := FL.floor_at(c.global_position)
	Dangle.gust(mo + d * 0.4 + d.normalized() * 8.0, d.normalized() * 28.0, 9.6, 0.7)   # yoldaki saç / kumaş savrulur
	_gorsel(mo, g, yd, Combat.yogurma(c))
	pj.get_tree().create_timer(0.14).timeout.connect(func():
		Dangle.gust(mo + d * 0.4 + d.normalized() * 9.0, d.normalized() * 28.0, 11.0, 0.7))
	var vurulan: Array = []
	for k in 5:
		var pos = c.global_position + Vector3.UP * 1.2 + d * (2.0 + k * 2.4)
		vurulan.append_array(Combat.hit_sphere(c, pos, 1.5 + k * 0.5, {"dmg": 12.0 * m, "element": "fuuton", "knock": 22.0, "launch": 3.0, "kind": "heavy", "dir": d, "hitstop": 0.05}))
	# savrulan bedenlerin arkasında V biçimli boşluk (çimen iki yana yatar)
	var sd := yd.cross(Vector3.UP).normalized()
	for f in vurulan:
		if not is_instance_valid(f):
			continue
		var fp: Vector3 = f.global_position
		pj.get_tree().create_timer(0.18).timeout.connect(func():
			for s in [-1.0, 1.0]:
				var p := FL.floor_at(fp + yd * 0.6 + sd * s * 0.7)
				if absf(p.y - fp.y) < 2.0:
					O.YI.ekle(p, 1.3, O.YI.RUZGAR, 1.2, yd.rotated(Vector3.UP, s * 0.45), 1.0))


static func _gorsel(mo: Vector3, g: Vector3, yd: Vector3, yog: float) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var H := O.akim("H")
	var kok := Node3D.new()
	var taban := mo - Vector3.UP * 1.55
	if absf(taban.y - g.y) < 1.0:
		taban.y = g.y   # yerde: cephe zemine oturur
	Y.koy(kok, taban, yd)
	var s := clampf(sqrt(maxf(1.0, yog)), 1.0, 1.4)   # yoğrulan chakra görsel genişliği büyütür (isabet aynı)
	kok.scale = Vector3.ONE * s
	var uz := O.kamera_uzak(taban)
	var sR := O.mi(v, "sirt_R", H, {"yuru": 0.0, "bosluk": 0.38, "akis": 6.0})
	var sL := O.mi(v, "sirt_L", H, {"yuru": 0.0, "bosluk": 0.38, "akis": 6.0})
	kok.add_child(sR)
	kok.add_child(sL)
	var ne := O.mi(v, "nefes", H, {"yuru": 0.0, "bosluk": 0.2, "akis": 6.0})
	kok.add_child(ne)
	var hz: MeshInstance3D = null
	if uz < 60.0:
		hz = O.mi(v, "hiz", H, {"yuru": 0.0, "bosluk": 0.5, "akis": 9.0})
		kok.add_child(hz)
	var cn := Node3D.new()
	kok.add_child(cn)
	var ce := O.mi(v, "cephe", H, {"yuru": 0.0, "bosluk": 0.22, "akis": 3.0})
	var ci := O.mi(v, "cephe_iz", H, {"yuru": 0.0, "bosluk": 0.3, "akis": 5.0})
	cn.add_child(ce)
	cn.add_child(ci)
	var st := {"z": 0.0}
	Sfx.play("wind", taban + yd * 6.0, 0.6, 0.55)   # derin üfleme + yaklaşan uğultu
	O.surec(kok, 0.95, func(x: float):
		var u := clampf(x / CEPHE_T, 0.0, 1.0)
		var e := 1.0 - (1.0 - u) * (1.0 - u)
		var cy := 1.2 + (L - 1.2) * e
		cn.position = Vector3(0, 0, -cy)
		cn.scale = Vector3(0.3 + 0.7 * e, 0.75 + 0.25 * e, 1.0)
		ce.set_instance_shader_parameter("yuru", minf(2.0, x / 0.04 * 2.0))
		ce.set_instance_shader_parameter("sonum", clampf((x - 0.42) / 0.2, 0.0, 1.0))
		ci.set_instance_shader_parameter("yuru", clampf((x - 0.05) / 0.06, 0.0, 1.0) * 2.0)
		ci.set_instance_shader_parameter("sonum", clampf((x - 0.3) / 0.25, 0.0, 1.0))
		for sr in [sR, sL]:
			sr.set_instance_shader_parameter("yuru", e * 1.02)
			sr.set_instance_shader_parameter("sonum", clampf((x - 0.45) / 0.45, 0.0, 1.0))
		if hz:
			hz.set_instance_shader_parameter("yuru", clampf((x - 0.14) / CEPHE_T, 0.0, 1.0) * 1.05)
			hz.set_instance_shader_parameter("sonum", clampf((x - 0.45) / 0.3, 0.0, 1.0))
		ne.set_instance_shader_parameter("yuru", minf(2.0, x / 0.08 * 2.0))
		ne.set_instance_shader_parameter("sonum", clampf((x - 0.1) / 0.18, 0.0, 1.0))
		# cephe yere yakınsa: toz cepheyi geriden izler (zeminin rengi), otlar sırayla yatar, suda halka
		if x < CEPHE_T + 0.05 and x - st["z"] >= 0.07:
			st["z"] = x
			var fp: Vector3 = kok.global_transform * Vector3(0, 0.5, -cy)
			if Y.yerde(fp, 2.5):
				Y.zemin(fp, 2.6 * s, yd, 6, 1.0, true))
