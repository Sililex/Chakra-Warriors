extends RefCounted
## Suirō Sameodori no Jutsu v2 (Suiton rehberi kart 028, palet W): içinde yüzülebilen dev su hapishanesi.
## Oynanış eskisiyle birebir (SuitonFXF.suiro_sameodori_no_jutsu): yarıçap 25, 0.9 sn'de açılır, ağır çekim 0.4 / 0.6 sn, kamera geri 14 / 7 sn,
## meşguliyet 0.9, oyuncuya 8 sn hız 1.4; 8 sn boyunca 1/30 sn tik: 16 köpekbalığı en yakın rakibin çevresinde yüzer, 0.22 sn'de bir boştaki
## biri içerideki rastgele rakibe dalar (0.8 sn içinde ya da 1.2 m'de ısırır: hasar 0.3, itme 4), 0.5 sn'de bir içeridekiler 0.6 sn yavaş +
## boğulma (hasar 0.08), 1.5 sn'de bir hedef kaybı 0.5 sn; oyuncu içerideyken su altı ton rengi; sarsıntı 1.2.
## Görsel: plan/blender/suiton/v2/suiro_sameodori_no_jutsu.py → data/fx_suiro_sameodori_no_jutsu.bin. Zemindeki geniş kıyı çemberi kabarır,
## iri enlem bantları alttan yükselip tepede birleşir (bant aralarından içerideki rakip ve yön görünür); içeride seyrek hava sütunları;
## köpekbalıkları kendi gövdesiyle her karede yumuşak yüzer, ısırırken alt çene açılıp kapanır; bitişte tepe alçalır, taban geniş halkayla çözülür.

const ID := "suiro_sameodori_no_jutsu"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")


static func _slowmo(h: Node, s: float, real_dur: float) -> void:
	if Combat.base_time_scale < 0.99:
		return
	Combat.base_time_scale = s
	Engine.time_scale = s
	h.get_tree().create_timer(real_dur, true, false, true).timeout.connect(func():
		if absf(Combat.base_time_scale - s) < 0.001:
			Combat.base_time_scale = 1.0)


## Sinematik an: oyuncu kamerası kısa süre geri çekilir (eski kuralla aynı)
static func _cine(c: Node3D, extra: float, hold: float) -> void:
	if not "cam_dist" in c or c.has_meta("cine"):
		return
	var base: float = c.cam_dist
	c.set_meta("cine", true)
	var tw = c.create_tween().set_ignore_time_scale(true)
	tw.tween_property(c, "cam_dist", base + extra, 0.18).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tw.tween_interval(hold)
	tw.tween_property(c, "cam_dist", base, 0.4).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
	tw.tween_callback(func(): c.remove_meta("cine"))


## Köpekbalığı: gövde + menteşeli alt çene; görsel her karede mantıksal konuma (s.p) yumuşakça gider
static func _kopek(v: Dictionary, boy: float) -> Node3D:
	var n := Node3D.new()
	var g := O.mi(v, "kopek", O.su("D"), {"akis": 1.2, "dalga": 0.015, "salinim": 0.1, "kopuk": 1.0})
	n.add_child(g)
	var men := Node3D.new()
	men.position = Vector3(0, -0.12, -0.72)
	n.add_child(men)
	men.add_child(O.mi(v, "cene", O.su("D"), {"akis": 0.0, "dalga": 0.0, "kopuk": 1.0}))
	men.rotation.x = 0.12
	n.set_meta("jaw", men)
	n.scale = Vector3.ONE * boy / 2.5
	return n


static func _isir(sh: Node3D) -> void:
	if not is_instance_valid(sh) or not sh.has_meta("jaw"):
		return
	var jaw: Node3D = sh.get_meta("jaw")
	if not is_instance_valid(jaw):
		return
	var tw = jaw.create_tween()
	tw.tween_property(jaw, "rotation:x", 0.75, 0.08)
	tw.tween_property(jaw, "rotation:x", -0.02, 0.06).set_ease(Tween.EASE_IN)
	tw.tween_property(jaw, "rotation:x", 0.12, 0.3)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var center = pj.gp(c.global_position)
	var R = 25.0
	var dome := Node3D.new()
	pj.scene_add(dome, center)
	var kb := O.mi(v, "kubbe", O.su("W", 0.6), {"akis": 0.6, "dalga": 0.25, "kopuk": 1.0})
	dome.add_child(kb)
	var ky := O.mi(v, "kiyi", O.su("W", 0.6), {"akis": 1.5, "dalga": 0.15, "kopuk": 1.0})
	dome.add_child(ky)
	var sut: Array = []
	for k in 6:
		var s := O.mi(v, "sutun", O.su("W", 0.6), {"akis": 0.5, "dalga": 0.03, "kopuk": 1.0})
		dome.add_child(s)
		var a := k * TAU / 6.0 + randf_range(-0.4, 0.4)
		var r := randf_range(5.0, R - 6.0)
		s.position = Vector3(cos(a) * r, randf_range(0.0, 8.0), sin(a) * r)
		sut.append([s, s.position, randf_range(1.2, 2.2)])
	var D := {"dome": dome, "kb": kb, "ky": ky, "kapan": -1.0, "yas": 0.0}
	# açılış 0.9 sn: kıyı kabarır, bantlar alttan yükselir, tepede birleşir; kapanış 0.5 sn: tepe alçalır, taban geniş halkayla çözülür
	var tw := dome.create_tween()
	tw.tween_method(func(_z: float):   # her kare (döngüsüz uzun süreç; düğüm silinince biter)
		var dm = D.dome
		if not is_instance_valid(dm):
			return
		var dt: float = dm.get_process_delta_time()
		D.yas = float(D.yas) + dt
		var x: float = D.yas
		var e := 1.0 - pow(1.0 - clampf(x / 0.9, 0.0, 1.0), 3.0)
		var kbm: MeshInstance3D = D.kb
		var kym: MeshInstance3D = D.ky
		if float(D.kapan) < 0.0:
			kbm.scale = Vector3(0.3 + 0.7 * e, maxf(0.02, e), 0.3 + 0.7 * e)
			kbm.set_instance_shader_parameter("sonum", 1.0 - clampf(x / 0.9, 0.0, 1.0))
			kym.scale = Vector3(0.3 + 0.7 * e, 0.5 + 0.5 * e + 0.15 * sin(x * 2.0), 0.3 + 0.7 * e)
		else:
			var u := clampf((x - float(D.kapan)) / 0.5, 0.0, 1.0)
			kbm.scale = Vector3(1.0 + 0.2 * u, maxf(0.02, 1.0 - 0.98 * u), 1.0 + 0.2 * u)
			kbm.set_instance_shader_parameter("sonum", u)
			var u2 := clampf((x - float(D.kapan)) / 1.0, 0.0, 1.0)
			kym.scale = Vector3(1.0 + 0.3 * u2, 1.0 - 0.6 * u2, 1.0 + 0.3 * u2)
			kym.set_instance_shader_parameter("sonum", u2)
			if u2 >= 1.0:
				dm.queue_free()
				return
		for q in sut:
			var s: MeshInstance3D = q[0]
			var p0: Vector3 = q[1]
			s.position = Vector3(p0.x, fmod(p0.y + x * float(q[2]), 14.0), p0.z)   # hava sütunu yukarı kayar
			s.visible = float(D.kapan) < 0.0, 0.0, 60.0, 60.0)
	_slowmo(pj, 0.4, 0.6)
	_cine(c, 14.0, 7.0)
	pj.busy(c, 0.9)
	var sharks = []
	for k in 16:
		var s = _kopek(v, randf_range(2.2, 2.8))
		pj.get_tree().current_scene.add_child(s)
		var p0: Vector3 = center + Vector3(randf_range(-3, 3), randf_range(1.0, 4.0), randf_range(-3, 3))
		s.global_position = p0
		var e := {"n": s, "p": p0, "bak": p0 + Vector3.FORWARD, "r": randf_range(6.0, R - 3.0), "h": randf_range(2.0, R * 0.9), "ph": randf() * TAU, "sp": randf_range(0.6, 1.1) * (1.0 if k % 2 == 0 else -1.0), "atk": -1.0, "tg": null}
		sharks.append(e)
		_yuz(s, e)
	if c is Player:
		Buffs.add("sameodori", 8.0, {"speed": 1.4})
	var bite_cd = {"t": 0.0}
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(8.0, 1.0 / 30.0, func(i, _k):
		var c_can: Node3D = VFX.canli(c_kutu)
		bite_cd["t"] -= 1.0 / 30.0
		var inside = pj.enemies_near(c_can, center, R)
		# su altı: oyuncu kubbenin içindeyken ekran mavi-yeşil tonlanır, çevresinde kendi kabarcıkları yükselir
		var pl = Game.player
		if pl and is_instance_valid(pl) and Game.world:
			if pl.global_position.distance_to(center) < R * 0.95:
				Game.world.env.set_tint(Color(0.0, 0.28, 0.55, 0.62))
				if i % 3 == 0:
					_kabarcik(v, pl.global_position + Vector3(randf_range(-3, 3), randf_range(0.0, 2.5), randf_range(-3, 3)))
			else:
				Game.world.env.set_tint(Color(0, 0, 0, 0))
		for s in sharks:
			if not is_instance_valid(s["n"]):
				continue
			if s["atk"] >= 0.0 and pj.live(s["tg"]):
				# saldırı: hedefe dalar, ısırır, geri çekilir
				s["atk"] += 1.0 / 30.0
				var goal = s["tg"].global_position + Vector3.UP
				var p = (s["p"] as Vector3).lerp(goal, 0.22)
				if (s["p"] as Vector3).distance_to(goal) > 0.05:
					s["bak"] = goal
				s["p"] = p
				if p.distance_to(goal) < 1.2 or s["atk"] > 0.8:
					pj.hit(c_can, goal, 1.2, pj.inf(c_can, "suiro_sameodori_no_jutsu", 0.3, {"knock": 4.0, "kind": "heavy", "element": "suiton"}))
					_isir(s["n"])
					_sicra(goal, 0.8)
					s["atk"] = -1.0
					s["tg"] = null
				continue
			s["ph"] += 0.035 * s["sp"]
			# av sürüsü: en yakın düşmanın çevresinde 3-7 m yarıçapta dönerek yüzer (düşman yoksa kullanıcının çevresinde)
			var hub: Vector3 = center
			var near_e = null
			var bd = 1e9
			for e in inside:
				var dd = e.global_position.distance_to(s["p"])
				if dd < bd:
					bd = dd
					near_e = e
			if near_e:
				hub = near_e.global_position
			elif pj.live(c_can):
				hub = c_can.global_position
			var rr = 3.0 + fmod(s["r"], 4.0)
			var want = hub + Vector3(cos(s["ph"]) * rr, 1.2 + fmod(s["h"], 3.0) + sin(s["ph"] * 2.0) * 0.8, sin(s["ph"]) * rr)
			var p2 = (s["p"] as Vector3).lerp(want, 0.08)
			var mv = p2 - s["p"]
			if mv.length() > 0.01:
				s["bak"] = p2 + mv
			s["p"] = p2
		if bite_cd["t"] <= 0.0 and not inside.is_empty():
			bite_cd["t"] = 0.22
			var free = sharks.filter(func(x): return x["atk"] < 0.0)
			if not free.is_empty():
				var s = free[randi() % free.size()]
				s["atk"] = 0.0
				s["tg"] = inside[randi() % inside.size()]
		if i % 15 == 0:
			for e in inside:
				pj.st(e, "slow", 0.6)
				pj.hit(c_can, e.global_position + Vector3.UP, 0.8, pj.inf(c_can, "suiro_sameodori_no_jutsu", 0.08, {"knock": 0.0, "kind": "light", "element": "suiton"}))   # boğulma
				if e.has_method("lose_target") and i % 45 == 0:
					e.lose_target(0.5), func():
		for s in sharks:
			if is_instance_valid(s["n"]):
				_sicra((s["n"] as Node3D).global_position, 1.4)
				s["n"].queue_free()
		if Game.world:
			Game.world.env.set_tint(Color(0, 0, 0, 0))
		if is_instance_valid(D.dome):
			D.kapan = D.yas
		_iz(v, center, 44.0, 6.0)
		_sicra(center + Vector3.UP, 4.0))
	pj.shake(1.2)
	Sfx.play("water", center, 0.35)


## Her kare: görsel köpekbalığı mantıksal konuma yumuşakça gider ve hareket yönüne döner (tik 30 Hz, görüntü 60+)
static func _yuz(n: Node3D, e: Dictionary) -> void:
	var tw := n.create_tween()
	tw.tween_method(func(_z: float):
		var dt := n.get_process_delta_time()
		var k := 1.0 - exp(-dt * 18.0)
		var p: Vector3 = n.global_position.lerp(e["p"], k)
		var bak: Vector3 = e["bak"]
		var d := bak - p
		if d.length() > 0.05:
			var hedef := Basis.looking_at(d.normalized(), Vector3.UP if absf(d.normalized().y) < 0.97 else Vector3.RIGHT)
			n.global_basis = n.global_basis.orthonormalized().slerp(hedef, k)
		n.global_position = p, 0.0, 60.0, 60.0)


## Isırık / dağılma sıçraması: kendi damlaları
static func _sicra(p: Vector3, s: float) -> void:
	if O.kamera_uzak(p) > 60.0:
		return
	var d := O.damla(int(8 + s * 6), 0.25 * s, Vector3.UP, 75.0, 2.0, 3.5 + s * 1.5, ["C3F4FA", "289BBF"], true)
	O.sahne().add_child(d)
	d.global_position = p
	d.get_tree().create_timer(1.2).timeout.connect(d.queue_free)


## Oyuncunun çevresinde yükselen tekil kabarcık
static func _kabarcik(v: Dictionary, p: Vector3) -> void:
	var b := O.mi(v, "kabarcik", O.su("W", 0.6), {"akis": 0.0, "dalga": 0.0, "kopuk": 1.0})
	O.sahne().add_child(b)
	b.global_position = p
	var hz := randf_range(0.6, 1.6)
	var s := randf_range(0.6, 1.3)
	O.surec(b, 1.6, func(x: float):
		b.global_position = p + Vector3(sin(x * 6.0) * 0.1, hz * x, 0)
		b.scale = Vector3.ONE * s * (1.0 + 0.1 * sin(x * 11.0))
		b.set_instance_shader_parameter("sonum", clampf((x - 1.2) / 0.4, 0.0, 1.0)))


static func _iz(v: Dictionary, at: Vector3, boy: float, sn: float) -> void:
	var tx = (v.get("t", {}) as Dictionary).get("islak")
	if tx == null:
		return
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = tx
	dc.size = Vector3(boy, 4.0, boy)
	dc.cull_mask = 0xFFFFF
	O.sahne().add_child(dc)
	dc.global_position = at + Vector3.UP * 1.0
	dc.rotation.y = randf() * TAU
	var tw := dc.create_tween()
	tw.tween_interval(maxf(0.1, sn - 2.0))
	tw.tween_property(dc, "modulate:a", 0.0, 2.0)
	tw.tween_callback(dc.queue_free)
