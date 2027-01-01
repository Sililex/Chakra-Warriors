extends RefCounted
## Mogura Tataki v2 (Doton rehberi kart 067): yer altı koşusundan seri yakın dövüş.
## Oynanış eskisiyle birebir (path_jutsu p_mogura_tataki): meşguliyet 1.2, hedef 18 m; beden gizlenir; 0.3 / 0.6 / 0.9 sn'de hedefin
## ±1.2 m çevresinde zeminden darbe (1.8 m, hasar 0.6, savurma 3, kaldırma 7, ağır); 1.2 sn'de hedef yaşıyorsa onun 1.5 m gerisinde
## çıkılır, beden görünür. Çarpışma gövdesi yok.
## Görsel: plan/blender/doton/v2/mogura_tataki.py → data/fx_mogura_tataki.bin (palet Y). Dalış ağzı (kırık dudak, koyu iç), hedefe
## uzanan köstebek sırtı (yer altı koşusu), her darbede alttan fışkıran toprak kütlesi + kalkan kabuk + az toz, finalde ayak altında
## tek geniş kırık halka.

const ID := "mogura_tataki"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const TOZ := ["AE9574", "68503F"]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 1.2)
	var tt = pj.tg(c, t, 18.0)
	var p0: Vector3 = pj.gp(c.global_position)
	if not v.is_empty():
		_dalis(v, p0, c.face_dir())
		var hedef: Vector3 = pj.gp(tt.global_position if tt else c.global_position + c.face_dir() * 6.0)
		_sirt(pj, v, p0, hedef)
	var m = c.get("model")
	if m:
		m.visible = false
	var tut := {"c": c, "t": tt, "m": m}   # gecikmeli lambdalar düğüm yakalamaz (silinen hedef "Lambda capture was freed" basıyordu)
	for k in 3:
		pj.after(0.3 + k * 0.3, func():
			var c2 = tut["c"]
			if not is_instance_valid(c2) or not pj.live(c2):
				return
			var t2 = tut["t"]
			var p = pj.gp((t2.global_position if is_instance_valid(t2) else c2.global_position + c2.face_dir() * 6.0) + Vector3(randf_range(-1.2, 1.2), 0, randf_range(-1.2, 1.2)))
			if not v.is_empty():
				_darbe(v, p, k)
			pj.hit(c2, p + Vector3.UP, 1.8, pj.inf(c2, "mogura_tataki", 0.6, {"knock": 3.0, "launch": 7.0, "kind": "heavy", "element": "doton"})))
	pj.after(1.2, func():
		var c2 = tut["c"]
		var m2 = tut["m"]
		if is_instance_valid(c2) and pj.live(c2) and m2 != null and is_instance_valid(m2):
			var t2 = tut["t"]
			if is_instance_valid(t2) and pj.live(t2):
				c2.global_position = pj.gp(t2.global_position - c2.face_dir() * 1.5)
			m2.visible = true
			if not v.is_empty():
				_cikis(v, pj.gp(c2.global_position)))
	Sfx.play("earth", c.global_position, 1.2)
	Sfx.play("step_dirt", c.global_position, 0.7, 0.9)


## Dalış: zemin kırık dudakla açılır (koyu iç), kabuk plakaları dışa devrilir, ayak altında az toz
static func _dalis(v: Dictionary, p: Vector3, yon: Vector3) -> void:
	var mat := O.tas("Y")
	var d := O.mi(v, "delik", mat, {}, false)
	O.sahne().add_child(d)
	d.global_position = p + Vector3.UP * 0.02
	d.rotation.y = randf() * TAU
	O.surec(d, 1.9, func(x: float):
		var u := clampf(x / 0.12, 0.0, 1.0)
		d.scale = Vector3(0.9 * (0.4 + 0.6 * u), 0.9 * u, 0.9 * (0.4 + 0.6 * u))
		d.set_instance_shader_parameter("titre", 0.02 * (1.0 - u))
		d.set_instance_shader_parameter("sonum", clampf((x - 1.3) / 0.6, 0.0, 1.0)))
	for i in 4:
		var a := TAU * i / 4.0 + randf_range(-0.4, 0.4)
		_kabuk(v, mat, p + Vector3(cos(a), 0.1, sin(a)) * 0.7, Vector3(cos(a), 0, sin(a)) * randf_range(1.5, 3.0) + Vector3.UP * randf_range(3.0, 5.0), p.y, i)
	_toz(p + Vector3.UP * 0.15, 16 if O.kamera_uzak(p) < 30.0 else 6, Vector3.UP, 60.0, 2.0, 5.0, 0.7)
	O.YI.ekle(p, 1.6, O.YI.YARIK, 4.0)


## Yer altı koşusu: atandan hedefe ardışık kabaran köstebek sırtı (0.03-0.28 sn), sonra çöker
static func _sirt(pj, v: Dictionary, a: Vector3, b: Vector3) -> void:
	var yol: Vector3 = b - a
	yol.y = 0.0
	var L := yol.length()
	if L < 1.5:
		return
	var dir := yol / L
	var n := clampi(int(L / 1.15), 2, 16)
	var mat := O.tas("Y")
	var uzak := O.kamera_uzak(a.lerp(b, 0.5))
	for i in n:
		var q: Vector3 = a + dir * (1.0 + (L - 1.6) * float(i) / float(maxi(1, n - 1)))
		q = pj.gp(q)
		var s := O.mi(v, "tumsek", mat, {}, uzak < 30.0)
		O.sahne().add_child(s)
		s.global_position = q
		s.global_basis = Basis(Vector3.UP, atan2(-dir.x, -dir.z) + randf_range(-0.12, 0.12))
		s.scale = Vector3(1, 0.01, 1)
		var t0 := 0.03 + 0.25 * float(i) / float(n)
		O.surec(s, 2.0, func(x: float):
			var u := clampf((x - t0) / 0.1, 0.0, 1.0)
			var hy := u * (2.0 - u) * (1.0 + 0.25 * sin(clampf((x - t0) / 0.2, 0.0, 1.0) * PI))
			var cok := clampf((x - 1.3) / 0.6, 0.0, 1.0)
			s.scale = Vector3(1.0, maxf(0.01, hy * (1.0 - 0.6 * cok)), 1.0)
			s.set_instance_shader_parameter("titre", 0.015 if u > 0.0 and u < 1.0 else 0.0)
			s.set_instance_shader_parameter("sonum", cok))
		if i % 3 == 0 and uzak < 35.0:
			pj.after(t0, func(): _toz(q + Vector3.UP * 0.2, 5, Vector3.UP, 40.0, 1.0, 2.5, 0.4))


## Darbe: alttan fışkıran toprak kütlesi (0.07 sn), kırık taç dağılır; iki kabuk plakası, az toz
static func _darbe(v: Dictionary, p: Vector3, k: int) -> void:
	var mat := O.tas("Y")
	var pk := O.mi(v, "patlak", mat, {})
	O.sahne().add_child(pk)
	pk.global_position = p
	pk.rotation.y = randf() * TAU
	pk.scale = Vector3(1, 0.01, 1)
	var bs := randf_range(0.9, 1.1)
	O.surec(pk, 0.75, func(x: float):
		var u := clampf(x / 0.07, 0.0, 1.0)
		var y := u * (2.2 - 1.2 * u)
		var cok := clampf((x - 0.2) / 0.45, 0.0, 1.0)
		pk.scale = Vector3(bs * (0.8 + 0.2 * u + 0.25 * cok), maxf(0.01, y * (1.0 - 0.75 * cok * cok)), bs * (0.8 + 0.2 * u + 0.25 * cok))
		pk.set_instance_shader_parameter("sonum", clampf((x - 0.18) / 0.5, 0.0, 1.0)))
	for i in 2:
		var a := randf() * TAU
		_kabuk(v, mat, p + Vector3(cos(a), 0.2, sin(a)) * 0.6, Vector3(cos(a), 0, sin(a)) * randf_range(2.0, 4.0) + Vector3.UP * randf_range(4.0, 6.5), p.y, i + k)
	if O.kamera_uzak(p) < 40.0:
		_toz(p + Vector3.UP * 0.3, 10, Vector3.UP, 45.0, 3.0, 6.0, 0.5)
	O.YI.ekle(p, 1.4, O.YI.YARIK, 4.0)
	Sfx.play("punch", p, 0.8 + 0.1 * k, 1.0)
	Sfx.play("earth", p, 1.4 + 0.1 * k, 0.6)


## Çıkış: ayak altında tek geniş kırık halka + dışa yayılan toz
static func _cikis(v: Dictionary, p: Vector3) -> void:
	var mat := O.tas("Y")
	var h := O.mi(v, "halka", mat, {})
	O.sahne().add_child(h)
	h.global_position = p + Vector3.UP * 0.01
	h.rotation.y = randf() * TAU
	O.surec(h, 2.6, func(x: float):
		var u := clampf(x / 0.12, 0.0, 1.0)
		u = 1.0 - pow(1.0 - u, 3.0)
		h.scale = Vector3(0.55 + 0.45 * u, u, 0.55 + 0.45 * u)
		h.set_instance_shader_parameter("titre", 0.02 * (1.0 - u))
		h.set_instance_shader_parameter("sonum", clampf((x - 1.7) / 0.9, 0.0, 1.0)))
	var tz := O.toz(24 if O.kamera_uzak(p) < 30.0 else 8, 1.4, Vector3.UP, 80.0, 2.5, 5.5, TOZ)
	(tz.process_material as ParticleProcessMaterial).emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_RING
	(tz.process_material as ParticleProcessMaterial).emission_ring_radius = 1.4
	(tz.process_material as ParticleProcessMaterial).emission_ring_inner_radius = 1.0
	(tz.process_material as ParticleProcessMaterial).emission_ring_height = 0.1
	(tz.process_material as ParticleProcessMaterial).emission_ring_axis = Vector3.UP
	O.sahne().add_child(tz)
	tz.global_position = p + Vector3.UP * 0.1
	tz.emitting = true
	tz.get_tree().create_timer(1.3).timeout.connect(tz.queue_free)
	O.YI.ekle(p, 2.2, O.YI.YARIK, 6.0)
	Sfx.play("earth", p, 1.0, 0.9)


## Kalkan kabuk plakası: kendi ağırlığıyla döner, zemine oturur, çözülür (fizik gövdesi yok)
static func _kabuk(v: Dictionary, mat: Material, p: Vector3, hiz: Vector3, yer: float, i: int) -> void:
	var kb := O.mi(v, "tas_kabuk%d" % (i % 3), mat, {}, false)
	O.sahne().add_child(kb)
	kb.global_position = p
	kb.scale = Vector3.ONE * randf_range(0.6, 0.9)
	var don := Vector3(randf_range(-9, 9), randf_range(-4, 4), randf_range(-9, 9))
	var st := [p, hiz, false, 0.0]
	O.surec(kb, 1.3, func(x: float):
		var dt: float = x - st[3]
		st[3] = x
		if not st[2]:
			st[1] += Vector3(0, -22.0, 0) * dt
			var q: Vector3 = st[0] + st[1] * dt
			kb.rotation += don * dt
			if q.y < yer + 0.05:
				q.y = yer + 0.05
				st[2] = true
			st[0] = q
			kb.global_position = q
		kb.set_instance_shader_parameter("sonum", clampf((x - 0.8) / 0.5, 0.0, 1.0)))


static func _toz(p: Vector3, adet: int, yon: Vector3, ac: float, v0: float, v1: float, r: float) -> void:
	var tz := O.toz(adet, r, yon, ac, v0, v1, TOZ)
	O.sahne().add_child(tz)
	tz.global_position = p
	tz.emitting = true
	tz.get_tree().create_timer(1.2).timeout.connect(tz.queue_free)
