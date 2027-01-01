extends RefCounted
## Fūton grup 1. Görünen her şey Blender'dan: plan/blender/futon/grup_a.py (Naruto Storm tarzı katı bantlı rüzgâr).
## Hasar, savurma, menzil eski kayıttaki (FutonFXA) değerlerle; yalnız görünüş yeni.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")


# ================================================================ Fūton: Daitoppa
## Ağızdan patlayan dev fırtına: dönen hilal şeritlerden koni, önde burgu halkaları, hız çizgileri; yerden alçak toz ve taş.
static func fuuton_daitoppa(J, c: Node3D, t: Node3D) -> void:
	const ID := "fuuton_daitoppa"
	var m = J._mult(c) * J._elem_bonus(c, "fuuton")
	var d = J._aim(c, t)
	d.y = clampf(d.y, -0.2, 0.3)
	var yd := Vector3(d.x, 0.0, d.z)
	yd = yd.normalized() if yd.length() > 0.05 else Vector3.FORWARD
	Sfx.play("wind", c.global_position)
	var mo = J._mouth(c)
	var g := KatonLib.floor_at(c.global_position)
	Dangle.gust(mo + d * 0.4 + d.normalized() * 8.0, d.normalized() * 28.0, 9.6, 0.7)   # yoldaki saç / kumaş savrulur
	var f = KA.kur(ID, "firtina", 1.0, {"sonme": 0.15})
	KA.koy(J, f, g, d.normalized())
	KA.koy(J, KA.kur(ID, "toz"), g, yd)
	KA.iz(J, ID, g + yd * 8.0, Vector2(15.0, 15.0) * VFX.yog, 10.0, yd)
	J.get_tree().create_timer(0.14).timeout.connect(func():
		Dangle.gust(mo + d * 0.4 + d.normalized() * 9.0, d.normalized() * 28.0, 11.0, 0.7))
	for k in 5:
		var pos = c.global_position + Vector3.UP * 1.2 + d * (2.0 + k * 2.4)
		Combat.hit_sphere(c, pos, 1.5 + k * 0.5, {"dmg": 12.0 * m, "kucuk": true, "element": "fuuton", "knock": 22.0, "launch": 3.0, "kind": "heavy", "dir": d, "hitstop": 0.05})
