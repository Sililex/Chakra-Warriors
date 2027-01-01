extends RefCounted
## Uchihagaeshi v2 (Fūton rehberi kart 011, palet P: yelpaze oyundaki Uchiha gunbai modeli, hava katmanı V tonlarında).
## Oynanış eskisiyle birebir (futon_g7.uchihagaeshi): süre 2.4, meşguliyet 2.7, gunbai sağ elde 2.9 sn, "block" hareketi, oyuncu
## yönü hedefe; 2.4 sn boyunca her 1/30 sn: yüz önündeki (1.6 m yukarı, 0.9 m önde) 3.2 m içindeki düşman mermisi sahip değiştirir,
## hız -1.3 kat, atana güdümlenir (dönüş 4.0), saç-kumaş savruluşu, sarsıntı 0.15; 2.2 m içindeki düşmana hasar 0.3 (savurma 14,
## kaldırma 3, ağır). Bitişte "slash_b" + büyük savuruş: güç 1 + 0.35 * yansıtılan, 5 m önde 6.5*min(güç,1.6) m içinde ve önde kalana
## hasar 0.9 + 0.25 * yansıtılan (savurma 26, kaldırma 6), savruluş, sarsıntı 0.45.
## Görsel: plan/blender/futon/v2/uchihagaeshi.py → data/fx_uchihagaeshi.bin. Hazır: gunbai önünde içbükey hava yastığı, halkalar
## kenardan merkeze yürür. Başarılı: yalnız gerçek yansıtma olayında karşı doğrultuda açılan yay demeti + yastık bir an çöker;
## bitişte yansıtılan sayısıyla büyüyen yere yakın cephe. Karşılıksız: yastıktaki hava boşalır, küçük sönük savuruş.

const ID := "uchihagaeshi"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/futon_v2/f11_20_yer.gd")


static func _yatay(d: Vector3) -> Vector3:
	var y := Vector3(d.x, 0.0, d.z)
	return y.normalized() if y.length() > 0.05 else Vector3.FORWARD


static func _tut(c: Node3D, id: String, sn: float, scl := 1.0) -> Node3D:
	var m = c.get("model")
	return m.hold_temp(id, sn, "Right", scl) if m != null and m.has_method("hold_temp") else null


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var d = pj.fwd(c, t)
	var dur = 2.4
	pj.busy(c, dur + 0.3)
	_tut(c, "uchiha_gunbai", dur + 0.5)
	if c.get("model"):
		c.model.play("block", 0.08, 1.0)
	if c is Player:
		c.facing = atan2(-d.x, -d.z)
	var h := {"c": c, "d": d}   # gecikmeli işlerde düğüm doğrudan yakalanmaz
	h["yastik"] = _yastik(v, c, dur)
	Sfx.play("wind", c.global_position, 0.7)
	var reflected = [0]
	pj.every(dur, 1.0 / 30.0, func(_i, _k):
		var cc = Y.al(h, "c")
		if cc == null:
			return
		var fd: Vector3 = cc.face_dir() if cc.has_method("face_dir") else h["d"]
		var cp: Vector3 = cc.global_position + Vector3.UP * 1.6 + fd * 0.9
		for n in pj.get_tree().current_scene.get_children():
			if n is Projectile and not n.dead and n.shooter != cc and Combat.hostile(cc, n.shooter) and n.global_position.distance_to(cp) < 3.2:
				var back = n.shooter
				n.shooter = cc
				n.hit_list.clear()
				n.vel = -n.vel * 1.3
				if is_instance_valid(back):
					n.homing = back
					n.homing_turn = 4.0
				reflected[0] += 1
				var rd: Vector3 = n.vel.normalized()
				_yansima(v, n.global_position, rd, Y.al(h, "yastik"))
				Dangle.gust(cp + rd * 3.0, rd * 28.0, 3.6, 0.7)
				pj.shake(0.15)
				Sfx.play("guard", cp, 0.8)
		for e in pj.enemies_near(cc, cp, 2.2):
			pj.hit(cc, e.global_position + Vector3.UP, 0.8, pj.inf(cc, ID, 0.3, {"knock": 14.0, "launch": 3.0, "kind": "heavy"}))
	, func():
		var cc = Y.al(h, "c")
		if cc == null:
			return
		pj.anim(cc, "slash_b", 1.6)
		var fd: Vector3 = cc.face_dir() if cc.has_method("face_dir") else h["d"]
		var pw = 1.0 + 0.35 * reflected[0]
		var sc = minf(pw, 2.0)
		var o = pj.gp(cc.global_position)
		_savurus(v, o, _yatay(fd), sc, reflected[0] > 0, Y.al(h, "yastik"))
		Dangle.gust(o + fd * 6.0 * sc, fd * 28.0, maxf(7.2 * sc, 6.0 * sc), 0.7)
		for e in pj.enemies_near(cc, cc.global_position + fd * 5.0, 6.5 * minf(pw, 1.6)):
			var vv = (e.global_position - cc.global_position).normalized()
			if vv.dot(fd) > 0.2:
				pj.hit(cc, e.global_position + Vector3.UP, 1.0, pj.inf(cc, ID, 0.9 + 0.25 * reflected[0], {"knock": 26.0, "launch": 6.0, "kind": "heavy", "dir": fd}))
		pj.shake(0.45)
		Sfx.play("wind", o, 0.5))


## Hazır: yüzün önünde (1.6 m yukarı, 1.2 m önde) içbükey yastık; üç halka kenardan merkeze yürür (döngü), çanak içe çöker
static func _yastik(v: Dictionary, c: Node3D, dur: float) -> Node3D:
	if v.is_empty():
		return null
	var kok := Node3D.new()
	c.add_child(kok)
	kok.position = Vector3(0, 1.6, -1.2)
	var hl: Array = []
	for i in 3:
		var m := O.mi(v, "cukur%d" % i, O.akim("V"), {"yuru": 0.0, "akis": -4.0, "bosluk": 0.25})
		kok.add_child(m)
		hl.append(m)
	kok.set_meta("cok", 0.0)
	O.surec(kok, dur + 0.15, func(x: float):
		var cok: float = kok.get_meta("cok", 0.0)
		kok.set_meta("cok", maxf(0.0, cok - 1.0 / 60.0 / 0.18))
		for i in 3:
			var m: MeshInstance3D = hl[i]
			var f := fmod(x * 0.9 + i / 3.0, 1.0)   # 0 kenar → 1 merkez
			var r := lerpf(1.2, 0.25, f) * (1.0 - 0.35 * cok)
			m.scale = Vector3(r, r, 1.0)
			m.position = Vector3(0, 0, 0.35 * f * f + 0.25 * cok)   # merkeze yaklaştıkça yelpazeye doğru çöker
			m.rotation.z = x * (0.6 + 0.3 * i)
			m.set_instance_shader_parameter("yuru", minf(2.0, x / 0.2 * 2.0))
			m.set_instance_shader_parameter("sonum", clampf((f - 0.8) / 0.2, 0.0, 1.0) + clampf((x - dur) / 0.15, 0.0, 1.0)))
	return kok


## Başarılı yansıtma (yalnız gerçek olayda): mermi noktasında karşı doğrultuda açılan yay demeti; omuz yönünde yastık bir an çöker
static func _yansima(v: Dictionary, p: Vector3, rd: Vector3, yastik) -> void:
	if yastik:
		yastik.set_meta("cok", 1.0)
	Y.mercek(p, 1.4, 0.12, 1.4)
	if v.is_empty():
		return
	var n := Node3D.new()
	O.sahne().add_child(n)
	n.global_position = p
	Y.yonle(n, rd)
	var m := O.mi(v, "yansima", O.akim("V"), {"yuru": 0.0, "akis": 9.0, "bosluk": 0.1})
	n.add_child(m)
	O.surec(n, 0.35, func(x: float):
		var u := x / 0.35
		m.set_instance_shader_parameter("yuru", minf(2.0, u * 8.0))
		m.scale = Vector3.ONE * (0.6 + 1.2 * (1.0 - pow(1.0 - u, 3.0)))
		m.position = Vector3(0, 0, -1.2 * u)
		m.set_instance_shader_parameter("sonum", clampf((u - 0.4) / 0.6, 0.0, 1.0)))


## Bitiş savuruşu: yere yakın geniş cephe öne açılır (güçle büyür); karşılıksızsa küçük ve hızlı söner, yastıktaki hava boşalır
static func _savurus(v: Dictionary, o: Vector3, yd: Vector3, sc: float, basarili: bool, yastik) -> void:
	if yastik:
		var tw: Tween = yastik.create_tween()
		tw.tween_property(yastik, "scale", Vector3(1.6, 1.6, 0.2) if not basarili else Vector3(0.3, 0.3, 1.0), 0.12)
	Y.tepki(o + yd * 3.0 * sc + Vector3.UP * 0.3, yd, 4.0 * sc, 0.9 if basarili else 0.45, 2.0)
	if v.is_empty():
		return
	var n := Node3D.new()
	O.sahne().add_child(n)
	n.global_position = o + yd * 0.6
	Y.yonle(n, yd)
	var m := O.mi(v, "savurus", O.akim("V"), {"yuru": 0.0, "akis": 10.0, "bosluk": 0.15 if basarili else 0.4})
	n.add_child(m)
	var R := 6.5 * minf(sc, 1.6) * (1.0 if basarili else 0.7)
	var sure := 0.55 if basarili else 0.35
	O.surec(n, sure, func(x: float):
		var u := x / sure
		var e := 1.0 - pow(1.0 - u, 3.0)
		m.scale = Vector3(R * (0.25 + 0.75 * e), 1.0 + 0.6 * sc, R * (0.25 + 0.75 * e))
		m.set_instance_shader_parameter("yuru", minf(2.0, u * 7.0))
		m.set_instance_shader_parameter("sonum", clampf((u - 0.45) / 0.55, 0.0, 1.0)))
