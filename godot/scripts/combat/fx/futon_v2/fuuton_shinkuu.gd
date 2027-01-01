extends RefCounted
## Fūton: Shinkū Gyoku v2 (Fūton rehberi kart 001, palet H): dört sıkı vakum mermisi.
## Oynanış eskisiyle birebir (futon_g2.fuuton_shinkuu): 0 / 0.12 / 0.24 / 0.36 sn çıkış ağızdan, hız 45, nişan ±0.05 rad sapma,
## yarıçap 0.5, hasar 7 × güç × element, savurma 4, hafif, vuruş donması 0.02; meşguliyet yok (eskisi gibi).
## Görsel: plan/blender/futon/v2/fuuton_shinkuu.py → data/fx_fuuton_shinkuu.bin. Her mermi: önde kalın ön yay + yalnız kırılan mercek,
## arkada ters dönen kesik iki halka; iz ayrı kökte (1.6 m, mermiler arası boş hava). Ağızda ışınsal puf; temasta içe çekilen çukur
## + dışa açılan kesik halka; yerde toz zeminin kendi renginde, çimen yatar.

const ID := "fuuton_shinkuu"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/futon_v2/f0110_yardim.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var m = Jutsu._mult(c) * Jutsu._elem_bonus(c, "fuuton")
	var hc := Y.zayif(c)
	var ht := Y.zayif(t)
	for i in 4:
		pj.get_tree().create_timer(i * 0.12).timeout.connect(func():
			var cc = Y.al(hc)
			if cc == null:
				return
			var tt = Y.al(ht)
			Sfx.play("wind", cc.global_position, 1.6, 0.6)
			var pr = Projectile.new()
			pr.shooter = cc
			pr.vel = Jutsu._aim(cc, tt).rotated(Vector3.UP, randf_range(-0.05, 0.05)) * 45.0
			pr.radius = 0.5
			pr.info = {"dmg": 7.0 * m, "element": "fuuton", "knock": 4.0, "kind": "light", "hitstop": 0.02}
			var vd: Vector3 = pr.vel.normalized()
			var mo: Vector3 = Jutsu._mouth(cc)
			if not v.is_empty():
				pr.add_child(_govde(v, mo, i))
				pr.on_hit = func(pos: Vector3, tg: Node3D) -> void:
					_temas(v, pos, tg, vd)
			pj.get_tree().current_scene.add_child(pr)
			pr.global_position = mo
			if not v.is_empty():
				pr.look_at(mo + vd, Vector3.UP if absf(vd.y) < 0.98 else Vector3.RIGHT)
				var iz := Node3D.new()
				var izm := O.mi(v, "iz", O.akim("H"), {"bosluk": 0.5, "akis": 7.0, "yuru": 0.0})
				iz.add_child(izm)
				if O.kamera_uzak(mo) < 60.0:
					Y.iz_takip(pr, iz, 0.05, 0.14, [izm])
				else:
					iz.free()
				_puf(v, mo, vd))


## Mermi gövdesi (-Z ileri): ön yay + iki kesik halka (ters yönde döner) + yakında kırılma merceği; doğuşta 0.06 sn'de açılır
static func _govde(v: Dictionary, mo: Vector3, i: int) -> Node3D:
	var g := Node3D.new()
	var H := O.akim("H")
	var on := O.mi(v, "on_yay", H, {"bosluk": 0.06, "akis": 2.0, "yuru": 0.0})
	var h0 := O.mi(v, "halka0", H, {"bosluk": 0.3, "akis": 3.0, "yuru": 0.0})
	var h1 := O.mi(v, "halka1", H, {"bosluk": 0.35, "akis": 3.5, "yuru": 0.0})
	g.add_child(on)
	g.add_child(h0)
	g.add_child(h1)
	if O.kamera_uzak(mo) < 25.0:
		var mc := Y.mercek(Vector2(0.75, 0.75), 0.9)
		mc.position = Vector3(0, 0, -0.15)
		g.add_child(mc)
	var yon := 1.0 if i % 2 == 0 else -1.0
	O.surec(g, 6.0, func(x: float):
		var a := clampf(x / 0.06, 0.0, 1.0)
		var y := a * 2.0
		on.set_instance_shader_parameter("yuru", y)
		h0.set_instance_shader_parameter("yuru", clampf((x - 0.02) / 0.05, 0.0, 1.0) * 2.0)
		h1.set_instance_shader_parameter("yuru", clampf((x - 0.04) / 0.05, 0.0, 1.0) * 2.0)
		g.scale = Vector3.ONE * (0.45 + 0.55 * a)
		h0.rotation.z = x * 9.0 * yon
		h1.rotation.z = -x * 6.5 * yon)
	return g


## Ağız: ışınsal kısa basınç pufu (dört kısa nefesin her biri)
static func _puf(v: Dictionary, mo: Vector3, vd: Vector3) -> void:
	var k := Node3D.new()
	var p := O.mi(v, "agiz", O.akim("H"), {"bosluk": 0.1, "akis": 3.0, "yuru": 0.0})
	k.add_child(p)
	Y.koy(k, mo + vd * 0.1, vd)
	O.surec(k, 0.16, func(x: float):
		k.scale = Vector3.ONE * (0.55 + 0.9 * x / 0.16)
		p.set_instance_shader_parameter("yuru", clampf(x / 0.04, 0.0, 1.0) * 2.0)
		p.set_instance_shader_parameter("sonum", clampf((x - 0.05) / 0.11, 0.0, 1.0)))


## Temas: içe çekilen küçük çukur (0-0.06) → dışa halka (0.05-0.32); yüzey normali: yerde yukarı, havada / bedende geliş yönüne karşı
static func _temas(v: Dictionary, pos: Vector3, tg: Node3D, vd: Vector3) -> void:
	var yer := tg == null and Y.yerde(pos, 0.35)
	var n := Vector3.UP if yer else -vd
	var k := Node3D.new()
	Y.koy(k, pos + n * 0.05, n)
	var H := O.akim("H")
	var ck := O.mi(v, "cukur", H, {"bosluk": 0.15, "akis": -6.0, "yuru": 0.0})
	var dl := O.mi(v, "dalga", H, {"bosluk": 0.2, "akis": 4.0, "yuru": 0.0})
	k.add_child(ck)
	k.add_child(dl)
	ck.scale = Vector3.ONE * 0.7
	dl.scale = Vector3.ONE * 0.2
	O.surec(k, 0.36, func(x: float):
		ck.set_instance_shader_parameter("yuru", clampf(x / 0.05, 0.0, 1.0) * 2.0)
		ck.set_instance_shader_parameter("sonum", clampf((x - 0.08) / 0.14, 0.0, 1.0))
		ck.scale = Vector3.ONE * (0.7 - 0.35 * clampf(x / 0.1, 0.0, 1.0))
		ck.rotation.z = -x * 8.0
		var u := clampf((x - 0.05) / 0.27, 0.0, 1.0)
		dl.scale = Vector3.ONE * (0.2 + 1.5 * (1.0 - pow(1.0 - u, 2.0)))
		dl.set_instance_shader_parameter("yuru", clampf((x - 0.05) / 0.04, 0.0, 1.0) * 2.0)
		dl.set_instance_shader_parameter("sonum", clampf((x - 0.16) / 0.18, 0.0, 1.0)))
	if Y.yerde(pos, 1.2):
		Y.zemin(pos, 1.1, vd, 6, 0.8, false)
	Sfx.play("wind", pos, 2.0, 0.35)
