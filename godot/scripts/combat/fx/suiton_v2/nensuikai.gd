extends RefCounted
## 089 Nensuikai v2 (Suiton rehberi): ağır, tek parça yapışkan su hamuru.
## Oynanış eskisiyle birebir (suiton_g7.nensuikai): meşguliyet 0.6, menzil 22; 0.25 sn'de elden güdümlü kütle (hız 20, ömür 1.4, dönüş 2.0,
## dönme (0,14,0), hasar 0.6, itme 1, ağır); değdiği hedef 2 sn bağlı + 5 sn yavaş. Kılıf 1.65 sn (yeniden vurulunca uzar).
## Görsel: plan/blender/suiton/v2/nensuikai.py → data/fx_nensuikai.bin. Avuçta sarkan topak; uçarken dolgun ön yüz korunur, arka uç
## yüzey gerilimiyle uzar, ön kenar dalgalanıp toparlanır (uçuş yönüne bakar; mermi dönse de kütle dönmez). Hedefte ağırlık dizlerden
## ayaklara çöker: kalın kılıf + esneyen kalın taban + bağlar; bırakınca yapışkan göl. Iskalayınca yerde yapışkan göl.

const ID := "nensuikai"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const AW := preload("res://scripts/combat/fx/suiton_v2/s081_awa.gd")
const Y := "Y"


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 0.6)
	var H := {"tt": pj.tg(c, t, 22.0)}   # hedef sonradan silinebilir: tutucu sözlük
	_topla(pj, v, c)
	pj.after(0.25, func():
		if not pj.live(c):
			return
		var tt = H.tt if is_instance_valid(H.tt) else null
		var from = pj.hand_pos(c, true)
		var holder = Node3D.new()
		var g := Node3D.new()
		holder.add_child(g)
		var km := O.mi(v, "kutle", O.su(Y, 0.6), {"dalga": 0.04, "salinim": 0.04, "akis": 2.2})
		g.add_child(km)
		g.scale = Vector3.ONE * 0.6
		var pr = pj.shot(c, from, pj.aim_at(c, tt, from), 20.0, holder, pj.inf(c, "nensuikai", 0.6, {"knock": 1.0, "kind": "heavy", "element": "suiton"}), tt, false, 1.4, func(p, h):
			_sicra(v, p)
			if h and pj.live(h):
				_kapla(pj, v, h, 1.65)
			else:
				_gol(pj, v, pj.gp(p), 1.3, 5.0)
			if h and pj.live(h) and h.has_method("apply_status"):
				h.apply_status("bind", 2.0)
				h.apply_status("slow", 5.0))
		pr.spin = Vector3(0, 14.0, 0)
		pr.homing_turn = 2.0
		var yas := [0.0]
		pr.on_tick = func(p, dt: float) -> void:
			yas[0] += dt
			var x: float = yas[0]
			var hz: Vector3 = p.vel
			if hz.length() > 0.1:
				g.global_basis = Basis.looking_at(hz.normalized(), Vector3.UP if absf(hz.normalized().y) < 0.95 else Vector3.RIGHT).scaled(Vector3.ONE * 0.6)
			# çıkışta aşağı sarkar, hızlanırken arka uç uzar, ön kenar dalgalanıp toparlanır
			var u := clampf(x / 0.25, 0.0, 1.0)
			var dal := sin(x * 26.0) * 0.07 * (1.0 - u * 0.5)
			km.scale = Vector3(1.0 + dal, 1.0 - dal - 0.15 * (1.0 - u), 0.75 + 0.45 * u)
			km.position = Vector3(0, -0.12 * (1.0 - u), 0))
	Sfx.play("water", c.global_position, 1.2)


## Avuçta sarkan topak (0.25 sn): el kemiğini izler
static func _topla(pj, v: Dictionary, c: Node3D) -> void:
	var m := O.mi(v, "topla", O.su(Y, 0.6), {"dalga": 0.03, "akis": 1.5})
	O.sahne().add_child(m)
	m.global_position = pj.hand_pos(c, true) + Vector3.UP * 0.1
	var H := {"c": c}
	O.surec(m, 0.3, func(x: float):
		var cc = H.c
		if is_instance_valid(cc):
			m.global_position = pj.hand_pos(cc, true) + Vector3.DOWN * 0.06 * x / 0.3
		m.scale = Vector3(1.0, 1.0 + 0.5 * x / 0.3, 1.0) * minf(1.0, 0.3 + x * 4.0)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.24) / 0.06, 0.0, 1.0)))


static func _sicra(v: Dictionary, p: Vector3) -> void:
	if O.kamera_uzak(p) > 30.0:
		return
	var d := O.damla(10, 0.25, Vector3.UP, 80.0, 1.5, 3.5, ["DAF7DA", "5CA69C"])
	O.sahne().add_child(d)
	d.global_position = p
	d.get_tree().create_timer(0.9).timeout.connect(d.queue_free)
	Sfx.play("water", p, 0.6, 0.6)


## Hedefte kılıf: ağırlık dizlerden ayaklara çöker (0.3 sn), sn kadar yapışık kalır (yeniden vurulursa uzar), sonra yere akıp göl olur
static func _kapla(pj, v: Dictionary, h: Node3D, sn: float) -> void:
	var s := maxf(0.6, float(h.get("height")) / 1.8) if h.get("height") != null else 1.0
	var eski = h.get_meta("sui_nensuikai") if h.has_meta("sui_nensuikai") else null
	if eski != null and is_instance_valid(eski):
		eski.set_meta("son", float(eski.get_meta("t")) + sn)
		return
	var kok := Node3D.new()
	h.add_child(kok)
	h.set_meta("sui_nensuikai", kok)
	kok.set_meta("t", 0.0)
	kok.set_meta("son", sn)
	kok.scale = Vector3.ONE * s
	var yp := O.mi(v, "yapis", O.su(Y, 0.6), {"dalga": 0.025, "akis": -0.6, "salinim": 0.02})
	var tb := O.mi(v, "taban", O.su(Y, 0.6), {"dalga": 0.02, "akis": 0.4})
	var ip := O.mi(v, "iplik", O.su(Y, 0.6), {"dalga": 0.02, "akis": 0.5})
	kok.add_child(tb)
	kok.add_child(ip)
	kok.add_child(yp)
	Sfx.play("step_water", h.global_position, 0.6, 0.8)
	var durum := {"bitti": -1.0}
	kok.create_tween().tween_method(func(x: float):
		kok.set_meta("t", x)
		var son := float(kok.get_meta("son"))
		# çöküş: kılıf dizden aşağı iner, taban esneyerek yayılır
		var c0 := clampf(x / 0.3, 0.0, 1.0)
		var e := 1.0 - pow(1.0 - c0, 3.0)
		yp.scale = Vector3(1.0 + 0.1 * (1.0 - e), 1.6 - 0.6 * e, 1.0 + 0.1 * (1.0 - e))
		yp.position = Vector3(0, 0.45 * (1.0 - e), 0)
		var es := 1.0 + 0.05 * sin(x * 6.0) * e
		tb.scale = Vector3(e * es, 0.6 + 0.4 * e, e * es)
		ip.scale = Vector3(1.0, e * (1.0 + 0.06 * sin(x * 5.0 + 1.0)), 1.0)
		if x >= son and durum.bitti < 0.0:
			durum.bitti = x
		if durum.bitti >= 0.0:
			var r := clampf((x - float(durum.bitti)) / 0.45, 0.0, 1.0)
			yp.scale.y *= 1.0 - 0.8 * r
			yp.set_instance_shader_parameter("sonum", r)
			ip.scale.y *= 1.0 - r
			ip.set_instance_shader_parameter("sonum", r)
			tb.set_instance_shader_parameter("sonum", r)
			if r >= 1.0:
				var gp: Vector3 = pj.gp(kok.global_position)
				_gol(pj, v, gp, 1.5 * s, 6.0)
				kok.queue_free(), 0.0, 60.0, 60.0)


## Yerde yapışkan göl (eski iz: 2.6 / 3 m): esneyerek yayılır, sn sonra kesik kenarla söner
static func _gol(pj, v: Dictionary, g: Vector3, r: float, sn: float) -> void:
	if WaterWaves.ground_on_water(g, r, "decal"):
		return
	var m := O.mi(v, "ak", O.su(Y, 0.6), {"dalga": 0.01, "akis": 0.2})
	pj.scene_add(m, g + Vector3.UP * 0.02)
	m.rotation.y = randf() * TAU
	O.surec(m, sn, func(x: float):
		var b := 1.0 - pow(1.0 - clampf(x / 0.35, 0.0, 1.0), 2.0)
		m.scale = Vector3(r * (0.4 + 0.6 * b), 1.0, r * (0.4 + 0.6 * b))
		m.set_instance_shader_parameter("sonum", clampf((x - sn * 0.6) / (sn * 0.4), 0.0, 1.0)))
	AW.islat(g, r, sn)
