extends RefCounted
## Suiton: Hahonryū v2 (Suiton rehberi kart 046): avuçtan kopan içi oyuk yatay sarmal.
## Oynanış eskisiyle birebir (suiton_g3.hahonryu): meşguliyet 0.7, hedef 24 m, çıkış sağ el, 0.25 sn sonra hız 34, delip geçer, ömür 1.0,
## yarıçap 0.9, hasar 1.3, knock 14, heavy.
## Görsel: plan/blender/suiton/v2/suiton_hahonryu.py → data/fx_suiton_hahonryu.bin. Hazırlıkta bilekte zıt yükseklikte iki akıntı
## dönüp avuca sıkışır; uçuşta dış sargı yavaş, iç çizgiler hızlı döner (eksen hedefe); temasta dış sargı genişler, iç çizgi kısa burguyla kapanır.

const ID := "suiton_hahonryu"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 0.7)
	var H := {"tt": pj.tg(c, t, 24.0)}   # hedef silinebilir: sözlükte tutulur
	var from = pj.hand_pos(c, true)
	_bilek(pj, c, v, from, pj.aim_at(c, H["tt"], from))
	pj.after(0.25, func():
		if not pj.live(c):
			return
		var tt = H["tt"] if is_instance_valid(H["tt"]) else null
		var dir: Vector3 = pj.aim_at(c, tt, from)
		var bas := Node3D.new()
		var J := O.su("J", 0.6)
		var dis := O.mi(v, "dis", J, {"akis": 2.0, "dalga": 0.03, "kopuk": 1.0})
		var ic := O.mi(v, "ic", J, {"akis": 7.0, "dalga": 0.0, "kopuk": 1.0})
		bas.add_child(dis)
		bas.add_child(ic)
		if O.kamera_uzak(from) < 40.0:
			var d := O.damla(16, 0.6, Vector3(0, 0.2, 1), 30.0, 1.5, 4.5, ["E1FFFF", "40C5DE"], false)
			d.lifetime = 0.5
			d.position = Vector3(0, 0, 1.0)
			bas.add_child(d)
		var yas := [0.0]
		var pr = pj.shot(c, from, dir, 34.0, bas, pj.inf(c, "suiton_hahonryu", 1.3, {"knock": 14.0, "kind": "heavy", "element": "suiton"}), null, true, 1.0, func(p, _h):
			_patla(pj, v, p, dir))
		pr.radius = 0.9
		pr.on_tick = func(_p, dt: float) -> void:
			yas[0] += dt
			var a: float = yas[0]
			var u := clampf(a / 0.1, 0.0, 1.0)   # avuçtan kopuş: önce dar, sonra tam çap
			dis.rotation.z = a * 2.2
			ic.rotation.z = -a * 11.0
			dis.scale = Vector3(0.3 + 0.7 * u, 0.3 + 0.7 * u, 0.6 + 0.4 * u)
			ic.scale = Vector3.ONE * (0.5 + 0.5 * u)
		Sfx.play("whoosh", from, 0.9, 0.6))
	Sfx.play("water", from, 1.0)


## Hazırlık 0.25 sn: bilekte iki zıt akıntı döner ve avuca sıkışır
static func _bilek(pj, c: Node3D, v: Dictionary, from: Vector3, dir: Vector3) -> void:
	var m := O.mi(v, "bilek", O.su("J", 0.6), {"akis": 4.0, "dalga": 0.02, "kopuk": 1.0})
	O.sahne().add_child(m)
	m.global_position = from
	m.look_at(from + dir, Vector3.UP if absf(dir.normalized().y) < 0.95 else Vector3.RIGHT)
	var cw = weakref(c)
	O.surec(m, 0.3, func(x: float):
		var cc = cw.get_ref()
		if cc != null and pj.live(cc):
			m.global_position = pj.hand_pos(cc, true)
		m.rotate_object_local(Vector3.BACK, 0.35)
		var u := clampf(x / 0.25, 0.0, 1.0)
		m.scale = Vector3.ONE * (1.6 - 1.0 * u * u)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.24) / 0.06, 0.0, 1.0)))


## Temas: dış sargı genişleyip çözülür, iç çizgi kısa burguyla kapanır; damlalar, yerde uzun ıslak iz
static func _patla(pj, v: Dictionary, p: Vector3, dir: Vector3) -> void:
	var J := O.su("J", 0.6)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = p
	kok.look_at(p + dir, Vector3.UP if absf(dir.normalized().y) < 0.95 else Vector3.RIGHT)
	var dis := O.mi(v, "dis", J, {"akis": 2.0, "dalga": 0.04, "kopuk": 1.4})
	var ic := O.mi(v, "ic", J, {"akis": 7.0, "dalga": 0.0, "kopuk": 1.0})
	kok.add_child(dis)
	kok.add_child(ic)
	O.surec(kok, 0.5, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.25, 0.0, 1.0), 2.0)
		dis.scale = Vector3(1.0 + 1.3 * u, 1.0 + 1.3 * u, 1.0 - 0.6 * u)
		dis.rotation.z = x * 3.0
		dis.set_instance_shader_parameter("sonum", clampf((x - 0.15) / 0.35, 0.0, 1.0))
		var k := clampf(x / 0.18, 0.0, 1.0)
		ic.scale = Vector3(1.0 - 0.9 * k, 1.0 - 0.9 * k, 1.0 - 0.5 * k)
		ic.rotation.z = -x * 30.0
		ic.set_instance_shader_parameter("sonum", clampf((x - 0.12) / 0.08, 0.0, 1.0)))
	var d := O.damla(36 if O.kamera_uzak(p) < 20.0 else 12, 0.8, dir + Vector3.UP * 0.4, 90.0, 5.0, 11.0, ["E1FFFF", "40C5DE"], true)
	(d.process_material as ParticleProcessMaterial).scale_min = 1.0
	(d.process_material as ParticleProcessMaterial).scale_max = 2.2
	O.sahne().add_child(d)
	d.global_position = p
	d.get_tree().create_timer(1.2).timeout.connect(d.queue_free)
	var g: Vector3 = pj.gp(p)
	if p.y - g.y < 2.5:
		var wl := WaterWaves.surface_at(g, 1.5)
		if not is_nan(wl):
			WaterWaves.react(Vector3(g.x, wl, g.z), 2.5, "water")
		else:
			O.YI.ekle(g, 2.5, O.YI.SU, 5.0)
			var lk := O.mi(v, "leke", O.su("W", 0.6), {"akis": 0.2, "dalga": 0.0, "kopuk": 0.6})
			O.sahne().add_child(lk)
			lk.global_position = g + Vector3.UP * 0.02
			var f := Vector3(dir.x, 0.0, dir.z)
			if f.length() > 0.01:
				lk.look_at(lk.global_position + f.normalized(), Vector3.UP)
			O.surec(lk, 5.0, func(x: float):
				var r := 0.5 + 0.5 * minf(1.0, x / 0.3)
				lk.scale = Vector3(3.6 * r, 1.0, 3.5 * r)
				lk.set_instance_shader_parameter("sonum", clampf((x - 3.5) / 1.5, 0.0, 1.0)))
	Sfx.play("water", p, 0.8, 0.9)
	Sfx.play("whoosh", p, 0.7, 0.4)
