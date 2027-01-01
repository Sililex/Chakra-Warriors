extends RefCounted
## Mizuame Teppō v2 (Suiton rehberi kart 025, palet Y): uzayan kuyruklu şurup mermileri.
## Oynanış eskisiyle birebir (suiton_g7.mizuame_teppo): menzil 20, meşguliyet 0.7, ağızdan 3 kütle (0.12 + k*0.14 sn), hız 24,
## ömür 1.2, hasar 0.25, itme 2; değdiği yerde 4 sn göl (0.45 sn'de bir 2 m içindekiler 1 sn yavaş), vurulan 2 sn bağlı.
## Görsel: plan/blender/suiton/v2/mizuame_teppo.py → data/fx_mizuame_teppo.bin. Ağızda damla ağırlaşıp ileri gerilir; kütle önden dolgun,
## arkadan ipliksi (teller geç toparlanır, damlalar sarkar). Temasta küt yapışkan taç + loblu kalın göl; vurulanın bedeni şurupla kaplanır,
## ayağından yere yapışkan köprüler uzanır; bağ bitince teller teker teker kopar, ayakla eski yer arasında ip kalmaz.

const ID := "mizuame_teppo"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")


static func _mat() -> ShaderMaterial:
	return O.su("Y", 0.62)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var tt = pj.tg(c, t, 20.0)
	pj.busy(c, 0.7)
	var from = pj._mouth_pos(c)
	_agiz(v, from, c.face_dir())
	for k in 3:
		pj.after(0.12 + k * 0.14, func():
			if not pj.live(c):
				return
			var d = pj.aim_at(c, tt, from)
			var kok := _govde(v, O.kamera_uzak(from))
			var pr = pj.shot(c, from, d, 24.0, kok, pj.inf(c, "mizuame_teppo", 0.25, {"knock": 2.0, "kind": "light", "element": "suiton"}), null, false, 1.2, func(p, h):
				_sicra(v, p, d)
				var at = pj.gp(p)
				_gol(v, at, d)
				pj.every(4.0, 0.15, func(i, _k):
					if i % 3 == 0:
						for e in pj.enemies_near(c, at, 2.0):
							pj.st(e, "slow", 1.0), Callable())
				if h and pj.live(h):
					pj.st(h, "bind", 2.0)
					_kapla(pj, v, h, 2.0))
			if pr:
				var yas := [0.0]
				pr.on_tick = func(_p, dt: float) -> void:
					yas[0] += dt
					_ucus(kok, yas[0]))
	Sfx.play("water", from, 0.9)


## Çıkış noktasında kısa damla ağırlaşıp ileri gerilir (0.5 sn: üç atış boyunca)
static func _agiz(v: Dictionary, from: Vector3, yon: Vector3) -> void:
	var a := O.mi(v, "agiz", _mat(), {"akis": 1.0, "dalga": 0.02, "salinim": 0.02})
	O.sahne().add_child(a)
	a.global_position = from
	a.global_basis = Basis.looking_at(yon, Vector3.UP)
	O.surec(a, 0.55, func(x: float):
		var u := x / 0.55
		var n := 0.5 + 0.5 * sin(u * TAU * 3.0 - 1.4)   # her atışta gerilip boşalır
		a.scale = Vector3(0.6 + 0.3 * n, 0.6 + 0.3 * n, 0.5 + 0.9 * n)
		a.set_instance_shader_parameter("sonum", clampf((u - 0.8) / 0.2, 0.0, 1.0)))


## Mermi gövdesi: dolgun ön, kalın kuyruk, geride ince teller; ardında sarkan ağır damlalar
static func _govde(v: Dictionary, uzak: float) -> Node3D:
	var kok := Node3D.new()
	var g := O.mi(v, "top", _mat(), {"akis": 2.5, "dalga": 0.03, "salinim": 0.06, "kopuk": 1.0})
	g.name = "g"
	kok.add_child(g)
	if uzak < 35.0:
		var dm := O.damla(6, 0.12, Vector3.DOWN, 20.0, 0.2, 0.8, ["5CA69C", "24586A"], false)
		(dm.process_material as ParticleProcessMaterial).gravity = Vector3(0, -5.0, 0)   # şurup ağır ama yavaş kopar
		(dm.process_material as ParticleProcessMaterial).scale_min = 1.2
		(dm.process_material as ParticleProcessMaterial).scale_max = 2.0
		dm.position = Vector3(0, -0.1, 0.5)
		kok.add_child(dm)
	return kok


## Uçuş: ilk 0.1 sn kütle ağızdan çekilerek uzar (kuyruk geç toparlanır), sonra ağır sallantı
static func _ucus(kok: Node3D, t: float) -> void:
	var g: Node3D = kok.get_node_or_null("g")
	if g == null:
		return
	var u := clampf(t / 0.12, 0.0, 1.0)
	var uzun := lerpf(1.7, 1.0, u * u * (3.0 - 2.0 * u)) + 0.08 * sin(t * 13.0)
	var en := 1.0 / sqrt(uzun)
	g.scale = Vector3(en * (1.0 + 0.05 * sin(t * 17.0)), en, uzun)
	g.rotation.z = sin(t * 6.0) * 0.15


## Temas: küt yapışkan taç (0.5 sn): diller hızla açılır, yavaş geri çekilir, uçlardaki teller sarkar
static func _sicra(v: Dictionary, p: Vector3, d: Vector3) -> void:
	var s := O.mi(v, "sicra", _mat(), {"akis": 1.0, "dalga": 0.03, "salinim": 0.03, "kopuk": 1.0})
	O.sahne().add_child(s)
	s.global_position = p
	var n := -d.normalized()
	var yan := n.cross(Vector3.UP if absf(n.y) < 0.9 else Vector3.RIGHT).normalized()
	s.global_basis = Basis(yan, n, yan.cross(n))
	s.rotate_object_local(Vector3.UP, randf() * TAU)
	O.surec(s, 0.6, func(x: float):
		var ac := 1.0 - pow(1.0 - clampf(x / 0.1, 0.0, 1.0), 3.0)
		var geri := clampf((x - 0.15) / 0.45, 0.0, 1.0)
		s.scale = Vector3(0.3 + 0.9 * ac - 0.3 * geri, 0.3 + 0.7 * ac + 0.25 * geri, 0.3 + 0.9 * ac - 0.3 * geri)
		s.set_instance_shader_parameter("sonum", geri * geri))
	if O.kamera_uzak(p) < 35.0:
		var dm := O.damla(12, 0.2, n + Vector3.UP * 0.5, 70.0, 1.5, 4.0, ["5CA69C", "24586A"], true)
		(dm.process_material as ParticleProcessMaterial).scale_min = 1.5
		(dm.process_material as ParticleProcessMaterial).scale_max = 2.5
		O.sahne().add_child(dm)
		dm.global_position = p
		dm.get_tree().create_timer(1.0).timeout.connect(dm.queue_free)
	Sfx.play("water", p, 0.6, 0.6)


## Kalın kıyılı göl: 0.4 sn'de yayılır, 4 sn durur (yüzey ağır kıpırdar), sonda kıyıdan çözülür + şurup izi
static func _gol(v: Dictionary, at: Vector3, d: Vector3) -> void:
	var g := O.mi(v, "gol", _mat(), {"akis": 0.25, "dalga": 0.02, "kopuk": 0.8})
	O.sahne().add_child(g)
	g.global_position = at + Vector3.UP * 0.02
	var f := Vector3(d.x, 0, d.z)
	g.global_basis = Basis.looking_at(f.normalized() if f.length() > 0.01 else Vector3.FORWARD, Vector3.UP)
	O.surec(g, 4.0, func(x: float):
		var e := 1.0 - pow(1.0 - clampf(x / 0.4, 0.0, 1.0), 3.0)
		g.scale = Vector3(0.25 + 0.75 * e, 0.6 + 0.4 * e, 0.25 + 0.75 * e)
		g.set_instance_shader_parameter("sonum", clampf((x - 3.4) / 0.6, 0.0, 1.0)))
	var tx = (v.get("t", {}) as Dictionary).get("islak")
	if tx:
		var dc := Decal.new()
		dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
		dc.texture_albedo = tx
		dc.size = Vector3(4.4, 2.0, 4.4)
		dc.cull_mask = 0xFFFFF
		O.sahne().add_child(dc)
		dc.global_position = at + Vector3.UP * 0.4
		dc.rotation.y = randf() * TAU
		var tw := dc.create_tween()
		tw.tween_interval(3.0)
		tw.tween_property(dc, "modulate:a", 0.0, 1.5)
		tw.tween_callback(dc.queue_free)


## Vurulan: beden şurupla kaplanır (0.2 sn'de omuzdan iner), ayaktan yere köprüler; bağ süresi (sn) bitince kaplama aşağı akar,
## köprü telleri teker teker kopar. Yeniden vurulursa süre uzar (tek kaplama).
static func _kapla(pj, v: Dictionary, h: Node3D, sn: float) -> void:
	var key := "s2_" + ID
	var bitis := Game.now() + sn
	var eski = h.get_meta(key) if h.has_meta(key) else null
	if eski != null and is_instance_valid(eski):
		eski.set_meta("bitis", bitis)
		return
	var boy := clampf(float(h.get("height")) / 1.8 if h.get("height") != null else 1.0, 0.5, 6.0)
	var kok := Node3D.new()
	kok.set_meta("bitis", bitis)
	h.add_child(kok)
	h.set_meta(key, kok)
	kok.scale = Vector3.ONE * boy
	var kp := O.mi(v, "kapla", _mat(), {"akis": -0.6, "dalga": 0.02, "salinim": 0.0, "kopuk": 0.8})
	kok.add_child(kp)
	var kr := O.mi(v, "kopru", _mat(), {"akis": 0.4, "dalga": 0.0, "salinim": 0.02, "kopuk": 0.0})
	kok.add_child(kr)
	var hw = weakref(h)
	var st := {"t": 0.0, "son": -1.0}
	var tw := kok.create_tween()
	tw.tween_method(func(_z: float):
		var y = hw.get_ref()
		var dt := kok.get_process_delta_time()
		st.t += dt
		var olu: bool = y == null or not is_instance_valid(y) or y.is_dead()
		if st.son < 0.0 and (olu or Game.now() >= float(kok.get_meta("bitis"))):
			st.son = st.t
		var iner := clampf(float(st.t) / 0.2, 0.0, 1.0)
		kp.position.y = 0.6 * (1.0 - iner)
		kp.scale = Vector3(1.0, 0.3 + 0.7 * iner, 1.0)
		kr.scale = Vector3(1.0, 1.0, 1.0) * clampf((float(st.t) - 0.12) / 0.15, 0.01, 1.0)
		if st.son >= 0.0:
			var u: float = (float(st.t) - float(st.son)) / 0.45
			kp.position.y = -0.5 * u * u
			kp.set_instance_shader_parameter("sonum", clampf(u, 0.0, 1.0))
			kr.set_instance_shader_parameter("sonum", clampf(u * 1.3, 0.0, 1.0))   # teller sırayla kopar
			if u >= 1.0:
				tw.kill()
				if is_instance_valid(y):
					y.remove_meta(key)
				kok.queue_free(), 0.0, 120.0, 120.0)
	tw.tween_callback(kok.queue_free)
