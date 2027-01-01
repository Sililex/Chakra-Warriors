extends RefCounted
## Suirō no Jutsu v2 (Suiton rehberi kart 029, palet W): elin içeride kaldığı yakın mesafe su hapishanesi.
## Oynanış eskisiyle birebir (Jutsu.j_suiro_no_jutsu → suiton_g6.suiro): menzil 18 (yoksa uyarı), 5 sn bağ, 0.5 sn'de bir basınç vuruşu
## (hasar 0.12, itme 0, 10 vuruş; atan ölse de süre dolar — eski tween sayacı gibi), küre ölçüsü max(1, boy*1.9/3.4).
## Görsel: plan/blender/suiton/v2/suiro_no_jutsu.py → data/fx_suiro_no_jutsu.bin. Hedefin ayağından iki sarmal ip yükselip sırtında
## birleşir (0.3 sn), küre kapanır: alt yarı yoğun çanak, üstte sarmal bantlar (yüz hizası açık), el girişindeki çukur yapana döner;
## avuçtan küreye su kolu (yakındaysa). Basınçta ağızdan kabarcık kaçar. Bağ bitince / hedef ölünce kol çekilir, küre iki yana dökülür
## (havada bekleyen küre kalmaz).

const ID := "suiro_no_jutsu"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")


static func _duz(v: Vector3) -> Vector3:
	v.y = 0.0
	return v.normalized() if v.length() > 0.01 else Vector3.FORWARD


static func _hand(c: Node3D) -> Vector3:
	return c.global_position + Vector3.UP * 1.35 + c.face_dir() * 0.55


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var tg = pj.tg(c, t, 18.0)
	if tg == null:
		if c is Player: Hud.msg("Hapsedilecek hedef yakında değil.", Color(0.8, 0.8, 0.8))
		return
	Sfx.play("water", tg.global_position)
	var g: Vector3 = tg.global_position
	var f := _duz(tg.global_position - c.global_position)
	var s = maxf(1.0, tg.height * 1.9 / 3.4)
	var dur = 5.0
	_cik(v, g, f, s)
	# küre hedefe bağlı (hedefle birlikte silinir); kol sahnede, her kare avuçtan küreye
	var sph := Node3D.new()
	tg.add_child(sph)
	sph.position = Vector3(0, 1.3 * s, 0)
	sph.scale = Vector3.ONE * s
	sph.visible = false
	var alt := O.mi(v, "kure_alt", O.su("W"), {"akis": 0.6, "dalga": 0.04, "kopuk": 1.0})
	sph.add_child(alt)
	var ust := O.mi(v, "kure_ust", O.su("W"), {"akis": 2.0, "dalga": 0.03, "kopuk": 1.0})
	sph.add_child(ust)
	var arm := O.mi(v, "kol", O.su("W"), {"akis": 3.0, "dalga": 0.015, "salinim": 0.0, "kopuk": 1.0})
	O.sahne().add_child(arm)
	arm.visible = false
	var H := {"sph": sph, "arm": arm, "alt": alt, "ust": ust, "t": 0.0}   # geç çalışan işlev düğümleri buradan okur
	var cw = weakref(c)
	arm.create_tween().tween_method(func(_z: float):
		var a = H.arm
		var sp = H.sph
		if not is_instance_valid(a):
			return
		H.t = float(H.t) + a.get_process_delta_time()
		var cc = cw.get_ref()
		if cc == null or not is_instance_valid(cc) or not is_instance_valid(sp):
			a.visible = false
			return
		if float(H.t) > 0.28:
			sp.visible = true
		# kapanış: 0.28-0.5 sn küre aşağıdan yukarı dolar; üst bantlar yavaş döner; el girişi yapana bakar
		var k := clampf((float(H.t) - 0.28) / 0.22, 0.0, 1.0)
		var al = H.alt
		var us = H.ust
		if is_instance_valid(al) and is_instance_valid(us):
			al.set_instance_shader_parameter("sonum", 1.0 - k)
			us.set_instance_shader_parameter("sonum", 1.0 - clampf((float(H.t) - 0.36) / 0.2, 0.0, 1.0))
			us.rotation.y = float(H.t) * 0.5
		var hp := _hand(cc)
		var b: Vector3 = sp.global_position
		var yy := _duz(hp - b)
		sp.global_basis = Basis.looking_at(yy, Vector3.UP).scaled(Vector3.ONE * s)   # Blender +Y (çukur) = Godot -Z → yapana
		var ln = hp.distance_to(b) - 1.5 * s
		a.visible = sp.visible and ln > 0.4 and ln < 9.0
		if a.visible:
			var y = (b - hp).normalized()
			a.global_transform = Transform3D(Basis.looking_at(y, Vector3.UP if absf(y.y) < 0.98 else Vector3.RIGHT) * Basis.from_scale(Vector3(1, 1, ln)), hp), 0.0, dur, dur)
	tg.apply_status("bind", dur)
	var inf = pj.inf(c, "suiro_no_jutsu", 0.12, {"knock": 0.0, "launch": 0.0, "kind": "light", "hitstop": 0.0, "element": "suiton"})
	var tw = weakref(tg)
	# eski Jutsu._ticks birebir: 10 adım × 0.5 sn, sonra bitiş (atandan bağımsız)
	var sayac := O.sahne().create_tween()
	var adim := func(_i):
		var x = tw.get_ref()
		if x != null and is_instance_valid(x) and not x.is_dead():
			x.take_hit(inf.merged({"attacker": cw.get_ref(), "dir": Vector3.ZERO}, true))
			_nefes(v, x.global_position + Vector3.UP * x.height * 0.85, s)
	for i in int(dur / 0.5):
		sayac.tween_callback(adim.bind(i))
		sayac.tween_interval(0.5)
	sayac.tween_callback(func():
		var sp = H.sph
		var x = tw.get_ref()
		var p: Vector3 = sp.global_position if is_instance_valid(sp) else ((x as Node3D).global_position if x != null and is_instance_valid(x) else g)
		var gy := Vector3(p.x, g.y, p.z)
		_cok(v, gy, f, s)
		if is_instance_valid(H.arm):
			H.arm.queue_free()
		if is_instance_valid(sp):
			sp.queue_free())


## Ayaktan iki sarmal ip yükselir (aşağıdan yukarı açılır), sırtta birleşip küreye karışır
static func _cik(v: Dictionary, g: Vector3, f: Vector3, s: float) -> void:
	var m := O.mi(v, "cik", O.su("W"), {"akis": 5.0, "dalga": 0.02, "kopuk": 1.0})
	O.sahne().add_child(m)
	m.global_position = g + Vector3.UP * 1.3 * s
	m.global_basis = Basis.looking_at(-f, Vector3.UP).scaled(Vector3.ONE * s)
	O.surec(m, 0.5, func(x: float):
		if x < 0.3:
			m.set_instance_shader_parameter("sonum", 1.0 - x / 0.3)
		else:
			m.set_instance_shader_parameter("sonum", (x - 0.3) / 0.2)
		m.rotate_y(0.04))
	var d := O.damla(10, 0.4 * s, Vector3.UP, 50.0, 2.0, 4.0, ["C3F4FA", "289BBF"], true)
	O.sahne().add_child(d)
	d.global_position = g + Vector3.UP * 0.1
	d.get_tree().create_timer(1.0).timeout.connect(d.queue_free)


## Basınç: ağızdan kaçan kabarcık öbeği yükselir
static func _nefes(v: Dictionary, p: Vector3, s: float) -> void:
	var n := O.mi(v, "nefes", O.su("W", 0.6), {"akis": 0.0, "dalga": 0.0, "kopuk": 1.0})
	O.sahne().add_child(n)
	n.global_position = p
	n.scale = Vector3.ONE * s
	O.surec(n, 0.6, func(x: float):
		n.global_position = p + Vector3.UP * (0.9 * x + 0.6 * x * x) * s
		n.set_instance_shader_parameter("sonum", clampf((x - 0.35) / 0.25, 0.0, 1.0)))


## Bağ bozulunca: önce el girişi açılır, gövde iki yana dökülür, ıslak iz kalır
static func _cok(v: Dictionary, gy: Vector3, f: Vector3, s: float) -> void:
	var m := O.mi(v, "cok", O.su("W"), {"akis": 2.0, "dalga": 0.04, "kopuk": 1.0})
	O.sahne().add_child(m)
	m.global_position = gy + Vector3.UP * 0.02
	m.global_basis = Basis.looking_at(f, Vector3.UP)
	O.surec(m, 1.1, func(x: float):
		var e := 1.0 - pow(1.0 - clampf(x / 0.35, 0.0, 1.0), 2.0)
		m.scale = Vector3((0.3 + 0.8 * e) * s, (1.6 - 0.6 * e) * s, (0.3 + 0.7 * e) * s)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.5) / 0.6, 0.0, 1.0)))
	if O.kamera_uzak(gy) < 45.0:
		var d := O.damla(24, 0.8 * s, Vector3.UP, 70.0, 2.5, 5.5, ["C3F4FA", "289BBF"], true)
		O.sahne().add_child(d)
		d.global_position = gy + Vector3.UP * 1.2
		d.get_tree().create_timer(1.2).timeout.connect(d.queue_free)
	var tx = (v.get("t", {}) as Dictionary).get("islak")
	if tx:
		var dc := Decal.new()
		dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
		dc.texture_albedo = tx
		dc.size = Vector3(7.0 * s, 2.0, 7.0 * s)
		dc.cull_mask = 0xFFFFF
		O.sahne().add_child(dc)
		dc.global_position = gy + Vector3.UP * 0.4
		dc.rotation.y = randf() * TAU
		var tw := dc.create_tween()
		tw.tween_interval(4.5)
		tw.tween_property(dc, "modulate:a", 0.0, 1.5)
		tw.tween_callback(dc.queue_free)
	Sfx.play("water", gy, 0.8)
