extends RefCounted
## Suiton: Suishō v2 (Suiton rehberi kart 014): avuç içinden iten dolgun su sütunu.
## Oynanış eskisiyle birebir (SuitonFXE.suiton_suisho): meşguliyet 0.7, menzil 16, "push" 1.5, 0.12 sn sonra 13 m / 14° / 2.8 m alan:
## 1.9 hasar, savurma 30 / 2, ıslak 6.
## Görsel: plan/blender/suiton/v2/suiton_suisho.py → data/fx_suiton_suisho.bin. Avuçta dar kök toplanır (0.12 sn), el kadar dar kökten
## hızla genişleyen sütun 0.12 sn'de boyunu bulur; damarlar tek yönde akar, yanlardan iri damlalar kopar; akış kesilince sütun kökten
## kopup ileri kayar. Vurulan göğüste akış yassı yakaya ayrılıp itişle uzaklaşır.

const ID := "suiton_suisho"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.7)
	var tt = pj.tg(c, t, 16.0)
	var d = pj._face(c, tt)
	pj.anim(c, "push", 1.5)
	var cw = weakref(c)
	Sfx.play("water", c.global_position, 1.1)
	_kok(v, pj, c, d)
	pj.after(0.12, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var from: Vector3 = pj.hand_pos(cc) + d * 0.3
		var Ls = 13.0
		_sutun(v, pj, from, d, Ls)
		var hits = Combat.hit_zone(cc, pj.gp(cc.global_position), d, Ls, 14.0, 2.8, pj.inf(cc, ID, 1.9, {"knock": 30.0, "launch": 2.0, "kind": "heavy", "element": "suiton", "hitstop": 0.06, "dir": d}))
		for e in hits:
			pj.st(e, "wet", 6.0)
			_yaka(v, e, d))


## Hazırlık: avuçta dar püskürme yakası toplanır (eli kapatmaz; avucun önünde)
static func _kok(v: Dictionary, pj, c: Node3D, d: Vector3) -> void:
	var m := O.mi(v, "kok", O.su("J"), {"akis": 4.0, "dalga": 0.02, "sonum": 1.0})
	O.sahne().add_child(m)
	var cw: WeakRef = weakref(c)
	O.surec(m, 0.4, func(x: float):
		var cc = cw.get_ref()
		if cc != null and is_instance_valid(cc):
			var h: Vector3 = pj.hand_pos(cc) + d * 0.3
			m.global_position = h
			m.look_at(h + d, Vector3.UP if absf(d.y) < 0.98 else Vector3.RIGHT)
		var u := clampf(x / 0.12, 0.0, 1.0)
		m.scale = Vector3.ONE * (1.4 - 0.6 * u) if x < 0.12 else Vector3.ONE * (0.8 + 1.2 * (x - 0.12))
		m.rotate_object_local(Vector3.FORWARD, x * 14.0)
		m.set_instance_shader_parameter("sonum", 1.0 - u if x < 0.12 else clampf((x - 0.15) / 0.25, 0.0, 1.0)))


## Sütun: 0.12 sn'de boyunu bulur, 0.35 sn akar, sonra kökten kopup ileri kayarak çözülür
static func _sutun(v: Dictionary, pj, from: Vector3, d: Vector3, ln: float) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = from
	kok.look_at(from + d, Vector3.UP if absf(d.y) < 0.98 else Vector3.RIGHT)
	var m := O.mi(v, "jet", O.su("J", 0.55), {"akis": 7.0, "dalga": 0.06, "salinim": 0.0})
	kok.add_child(m)
	var ses := AudioStreamPlayer3D.new()   # sürtünen su
	ses.stream = Sfx._pick("water")
	ses.unit_size = 6.0
	ses.pitch_scale = 0.7
	ses.volume_db = linear_to_db(maxf(0.01, float(Game.settings.get("sfx", 1.0)) * 0.7))
	ses.autoplay = true
	kok.add_child(ses)
	O.surec(kok, 0.9, func(x: float):
		var u := clampf(x / 0.12, 0.0, 1.0)
		u = 1.0 - (1.0 - u) * (1.0 - u)
		kok.scale = Vector3(0.6 + 0.4 * u, 0.6 + 0.4 * u, maxf(0.03, u))
		var son := clampf((x - 0.47) / 0.4, 0.0, 1.0)
		kok.global_position = from + d * (son * son * 4.0)   # akış kesilince kökten kopar, ileri kayar
		m.set_instance_shader_parameter("sonum", son)
		m.set_instance_shader_parameter("dalga", 0.06 + 0.1 * son))
	# yanlardan kopan iri damlalar (üç noktada, yere düşer)
	var uzak := O.kamera_uzak(from)
	var nd := 3 if uzak < 35.0 else 1
	for k in nd:
		var z := ln * (0.3 + 0.25 * k)
		var yan := d.cross(Vector3.UP).normalized() * (1.0 if k % 2 == 0 else -1.0)
		pj.after(0.1 + k * 0.05, func():
			var dm := O.damla(8, 0.5, (yan + d * 0.6 + Vector3.UP * 0.3).normalized(), 25.0, 2.5, 5.5, ["E1FFFF", "40C5DE"])
			O.sahne().add_child(dm)
			dm.global_position = from + d * z + yan * (0.6 + z * 0.18)
			dm.get_tree().create_timer(1.1).timeout.connect(dm.queue_free))
	# yerde kısa ıslak leke (sütunun altı, akış yönünde uzamış); havadaysa iz yok
	pj.after(0.2, func():
		var mid := from + d * ln * 0.55
		var g: Vector3 = pj.gp(mid)
		if mid.y - g.y < 3.0:
			var tx = (v.get("t", {}) as Dictionary).get("islak")
			if tx:
				var dc := Decal.new()
				dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
				dc.texture_albedo = tx
				dc.size = Vector3(4.2, 2.0, ln * 0.85)
				dc.cull_mask = 0xFFFFF
				O.sahne().add_child(dc)
				dc.global_position = g + Vector3.UP * 0.4
				var dd := Vector3(d.x, 0, d.z)
				if dd.length() > 0.1:
					dc.look_at(dc.global_position + dd.normalized(), Vector3.UP)
				var tw := dc.create_tween()
				tw.tween_interval(3.5)
				tw.tween_property(dc, "modulate:a", 0.0, 1.5)
				tw.tween_callback(dc.queue_free)
			O.YI.ekle(g, 2.6, O.YI.SU, 4.0, Vector3(d.x, 0, d.z))
			var wl := WaterWaves.surface_at(mid, 2.0)
			if not is_nan(wl):
				WaterWaves.react(Vector3(mid.x, wl, mid.z), 2.5, "water"))


## Göğse çarpan akış yassı yakaya ayrılır ve itişle birlikte uzaklaşır
static func _yaka(v: Dictionary, e: Node3D, d: Vector3) -> void:
	var boy := float(e.get("height")) if e.get("height") != null else 1.8
	var at := e.global_position + Vector3.UP * boy * 0.62
	var m := O.mi(v, "yaka", O.su("J", 0.55), {"akis": 4.0, "dalga": 0.04, "salinim": 0.04})
	O.sahne().add_child(m)
	m.global_position = at - d * 0.3
	m.look_at(m.global_position + d, Vector3.UP if absf(d.y) < 0.98 else Vector3.RIGHT)
	var p0 := m.global_position
	O.surec(m, 0.55, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.25, 0.0, 1.0), 2.0)
		m.scale = Vector3.ONE * (0.5 + 1.0 * u) * maxf(1.0, boy / 1.8)
		m.global_position = p0 + d * (6.0 * x - 3.0 * x * x)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.2) / 0.35, 0.0, 1.0)))
	if O.kamera_uzak(at) < 40.0:
		var dm := O.damla(12, 0.4, (d + Vector3.UP * 0.4).normalized(), 40.0, 4.0, 8.0, ["E1FFFF", "40C5DE"])
		O.sahne().add_child(dm)
		dm.global_position = at
		dm.get_tree().create_timer(1.0).timeout.connect(dm.queue_free)
	Sfx.play("water", at, 1.2, 0.6)
