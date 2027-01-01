extends RefCounted
## Raikyū v2 (Raiton rehberi kart 049): içi ağ biçiminde yıldırım küresi. Palet E.
## Oynanış eskisiyle birebir (raiton_g1.raikyu): meşguliyet 0.5, menzil 26, 0.2 sn sonra el noktasından mermi: hız 34, ömür 1.6,
## güdümsüz, hasar 0.9 (vuruş 9.6, ağır, durma 0.05, sersemletme 0.6), yarıçap 0.75; isabette ıslak zemin şoku 1.2.
## Görsel: plan/blender/raiton/v2/raikyu.py → data/fx_raikyu.bin.
## Hazırlık: avuç etrafındaki üç eğri çizgi kapanır, içte ağ toplanır. Uçuş: iç yaylar birbirini çapraz keser ve ters yönlerde döner,
## dış kabuk kopuk (aralarda koyu boşluk), arka iz kısa. Temas: örgü çözülür, ince dallar dışa savrulur; yere yakınsa çatallı yarık.

const ID := "raikyu"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const ZEMIN := ["1A2E5A", "3C7FC8", "BFEFFF"]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 0.5)
	var tt = pj.tg(c, t, 26.0)
	var vs := sqrt(maxf(1.0, VFX.yog))
	_hazirlik(pj, v, c, vs)
	var hb := {"c": c, "tt": tt}
	pj.after(0.2, func():
		var cc = hb["c"]
		if not pj.live(cc):
			return
		var tt2 = hb["tt"] if is_instance_valid(hb["tt"]) else null
		Sfx.play("rai_kaminari_salim", pj.hand_pos(cc, true), 1.0, 0.85)
		var from: Vector3 = pj.hand_pos(cc, true)
		var dir: Vector3 = pj.aim_at(cc, tt2, from)
		var info = {"knock": 8.0 * 1.2, "kind": "heavy", "element": "raiton", "hitstop": 0.05, "stun": 0.6}
		var mm := _kure(v, vs)
		var pr = pj.shot(cc, from, dir, 34.0, mm, pj.inf(cc, ID, 0.9, info), null, false, 1.6)
		pr.on_hit = func(p: Vector3, _h) -> void:
			Sfx.play("rai_kaminari_vurus", p)
			_coz(pj, v, p, dir, vs)
			RaitonLib.wet_shock(p, 1.2)
		var st := {"iz": 0.0}
		pr.on_tick = func(p, dt: float) -> void:
			st["iz"] += dt
			if st["iz"] > 0.04 and O.kamera_uzak(p.global_position) < 45.0:
				st["iz"] = 0.0
				_iz(v, p, vs)
		pr.radius = 0.35 + 1.0 * 0.4)


## Avuç önünde 0.2 sn: üç eğri çizgi kökten uca yürüyüp halkayı kapatır, içte ağ küçükten büyür
static func _hazirlik(pj, v: Dictionary, c: Node3D, vs: float) -> void:
	var n := Node3D.new()
	O.sahne().add_child(n)
	var h := O.mi(v, "halka", O.simsek("E", 1.7), {"titre": 0.01, "sik": 24.0, "yuru": 0.0})
	var a := O.mi(v, "ic", O.simsek("E", 1.8), {"titre": 0.015, "sik": 26.0})
	a.scale = Vector3.ONE * 0.01
	n.add_child(h)
	n.add_child(a)
	var cw: WeakRef = weakref(c)
	O.surec(n, 0.24, func(x: float):
		var cx = cw.get_ref()
		if cx == null or not is_instance_valid(cx):
			n.visible = false
			return
		var f: Vector3 = cx.face_dir() if cx.has_method("face_dir") else Vector3.FORWARD
		n.global_transform = Transform3D(Basis.looking_at(f, Vector3.UP).scaled(Vector3.ONE * vs), pj.live_hand(cx, true) + f * 0.12)
		h.rotation.z = x * 14.0
		h.set_instance_shader_parameter("yuru", clampf(x / 0.15, 0.0, 1.0) * 1.05)
		a.scale = Vector3.ONE * clampf((x - 0.05) / 0.15, 0.01, 1.0)
		a.rotation = Vector3(x * 9.0, x * 13.0, 0)
		var s := clampf((x - 0.19) / 0.05, 0.0, 1.0)
		h.set_instance_shader_parameter("sonum", s)
		a.set_instance_shader_parameter("sonum", s))
	Sfx.play("rai_kaminari_topla", c.global_position, 1.0, 0.6)


## Mermi kökü: iç ağ (iki kopya ters dönüşte, çapraz kesişir) + kopuk dış kabuk + ışık + uçuş uğultusu
static func _kure(v: Dictionary, vs: float) -> Node3D:
	var kok := Node3D.new()
	var g := Node3D.new()
	g.scale = Vector3.ONE * vs
	kok.add_child(g)
	var i1 := O.mi(v, "ic", O.simsek("E", 1.9), {"titre": 0.02, "sik": 28.0})
	var i2 := O.mi(v, "ic", O.simsek("E", 1.6), {"titre": 0.02, "sik": 22.0})
	i2.rotation = Vector3(0.9, 0.4, 1.3)
	i2.scale = Vector3.ONE * 0.8
	var kb := O.mi(v, "kabuk", O.simsek("E", 1.5), {"titre": 0.03, "sik": 18.0})
	g.add_child(i1)
	g.add_child(i2)
	g.add_child(kb)
	var tw := Game.safe_loops(g.create_tween())
	tw.tween_method(func(x: float):
		i1.rotation = Vector3(x * 2.0, x, 0)
		i2.rotation = Vector3(0.9 - x * 1.5, 0.4, 1.3 + x * 2.2)
		kb.rotation.y = -x * 1.3, 0.0, TAU, 1.2)
	O.isik(kok, 1.6, 4.5, Color(0.45, 0.78, 1.0))
	var a := AudioStreamPlayer3D.new()
	a.stream = Sfx._pick("rai_kaminari_ucus")
	a.unit_size = 6.0
	a.volume_db = linear_to_db(maxf(0.01, float(Game.settings.get("sfx", 1.0)) * 0.8))
	a.autoplay = true
	kok.add_child(a)
	return kok


## Kısa art iz (dünyada, 0.1 sn)
static func _iz(v: Dictionary, p: Node3D, vs: float) -> void:
	var iz := O.mi(v, "iz", O.simsek("E", 1.3), {"titre": 0.02, "sik": 30.0})
	O.sahne().add_child(iz)
	iz.global_transform = Transform3D(p.global_basis.scaled(Vector3.ONE * vs), p.global_position)
	iz.rotate_object_local(Vector3.FORWARD, randf() * TAU)
	O.surec(iz, 0.1, func(x: float):
		iz.set_instance_shader_parameter("sonum", x / 0.1))


## Çözülme: ağ kısa bir an genişleyip söner, ince dallar dışa savrulur; yerde çatallı yarık (8 sn'de söner) + yanık çimen
static func _coz(pj, v: Dictionary, p: Vector3, dir: Vector3, vs: float) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = p
	var a := O.mi(v, "ic", O.simsek("E", 1.9), {"titre": 0.04, "sik": 30.0})
	var d := O.mi(v, "dal", O.simsek("E", 1.8), {"titre": 0.03, "sik": 26.0, "yuru": 0.0})
	kok.add_child(a)
	kok.add_child(d)
	d.rotation.y = randf() * TAU
	var l := O.isik(kok, 3.0, 5.0, Color(0.5, 0.8, 1.0))
	O.surec(kok, 0.4, func(x: float):
		a.scale = Vector3.ONE * vs * (1.0 + 1.5 * clampf(x / 0.1, 0.0, 1.0))
		a.set_instance_shader_parameter("sonum", clampf(x / 0.12, 0.0, 1.0))
		d.scale = Vector3.ONE * vs * (0.4 + 0.9 * (1.0 - pow(1.0 - clampf(x / 0.15, 0.0, 1.0), 3.0)))
		d.set_instance_shader_parameter("yuru", clampf(x / 0.06, 0.0, 1.0) * 1.05)
		d.set_instance_shader_parameter("sonum", clampf((x - 0.12) / 0.25, 0.0, 1.0))
		if l:
			l.light_energy = 3.0 * (1.0 - clampf(x / 0.25, 0.0, 1.0)))
	var g: Vector3 = pj.gp(p)
	if p.y - g.y < 2.5:
		pj.after(0.08, func(): Sfx.play("rai_kaminari_yer", g, 1.0, 0.45))
		pj.after(0.12, func(): Sfx.play("rai_kaminari_sonme", g, 1.0, 0.8))
		var y := O.mi(v, "yarik", O.simsek(ZEMIN, 1.1), {"titre": 0.006, "sik": 8.0, "yuru": 0.0})
		O.sahne().add_child(y)
		y.global_position = g + Vector3.UP * 0.03
		y.rotation.y = randf() * TAU
		y.scale = Vector3.ONE * vs
		O.surec(y, 8.0, func(x: float):
			y.set_instance_shader_parameter("yuru", clampf(x / 0.12, 0.0, 1.0) * 1.05)
			y.set_instance_shader_parameter("guc", 1.3 - 0.8 * clampf(x / 0.6, 0.0, 1.0))
			y.set_instance_shader_parameter("sonum", clampf((x - 5.0) / 3.0, 0.0, 1.0)))
		O.YI.ekle(g, 2.2 * vs, O.YI.YANIK, 8.0)
	if O.kamera_uzak(p) < 35.0:
		var kv := O.kivilcim(10, 0.1, -dir, 80.0, 3.0, 7.0)
		O.sahne().add_child(kv)
		kv.global_position = p
		kv.get_tree().create_timer(0.5).timeout.connect(kv.queue_free)
