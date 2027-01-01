extends RefCounted
## Doton: Shinjū Zanshu no Jutsu v2 (Doton rehberi kart 008): yer altından kavrayıp boyna kadar gömme.
## Oynanış eskisiyle birebir (DotonFXA.shinju_zanshu_no_jutsu): 16 m hedef yoksa çıkış; meşguliyet 1.0; atan görünmez olur,
## 0.45 sn sonra hedefin 1.2 m yanında çıkar; hedefe 3 sn bağ, hasar 0.5 (itme 0, ağır, doton); hedefin bedeni 0.25 sn'de boyunun
## %75'i kadar iner, 2.6 sn kalır, 0.3 sn'de çıkar; yarık zemin (2.2 x 1.2 atan yerinde, 2.2 x 1.6 hedefte); "Toprağa gömüldü!" yazısı.
## Görsel: plan/blender/doton/v2/doton_shinju_zanshu_no_jutsu.py -> data/fx_doton_shinju_zanshu_no_jutsu.bin. Atanın daldığı yerde
## toprak dudağı içe çöker; yer altı yolunda kabarık sırt ilerler; hedef ayağında ikinci yarık açılır; kavrayışta omuz çevresinde kırık
## halka kapanır (yüz açık kalır: halka hedefin yarıçapına göre); kurtuluşta halka dışa kayar, omuzlardan kir dökülür.

const ID := "doton_shinju_zanshu_no_jutsu"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var tt = pj.tg(c, t, 16.0)
	if tt == null:
		return
	pj.busy(c, 1.0)
	var p0 = pj.gp(c.global_position)
	_zone(c.global_position, 2.2 * 1.2)
	var Y := O.tas("Y")
	if not v.is_empty():
		_dalis(v, p0, c.face_dir())
	# yer altı yolculuğu: atandan hedefe uzanan kabarık toprak sırtı
	var tpos = pj.gp(tt.global_position)
	var n = int(clampf(p0.distance_to(tpos) / 1.1, 2.0, 14.0))
	var yon: Vector3 = (tpos - p0)
	yon.y = 0.0
	yon = yon.normalized() if yon.length() > 0.01 else Vector3.FORWARD
	for k in n:
		var q = p0.lerp(tpos, float(k + 1) / float(n + 1))
		pj.after(0.05 + 0.38 * float(k) / float(n), func():
			if not v.is_empty():
				_sirt(v, pj.gp(q), yon))
	if not v.is_empty():
		pj.after(0.2, func():
			if pj.live(tt):
				_yarik(v, pj.gp(tt.global_position)))
	c.visible = false
	pj.after(0.45, func():
		if not pj.live(c):
			return
		c.visible = true
		if not pj.live(tt):
			return
		var at = tt.global_position
		c.global_position = pj.gp(at + (c.global_position - at).normalized() * 1.2)
		_zone(at, 2.2 * 1.6)
		var ga = pj.gp(at)
		var hold = 2.85
		var rr = 0.42 + float(tt.get("radius") if tt.get("radius") != null else 0.4)
		if not v.is_empty():
			_yaka(v, ga, rr, hold, float(tt.height) if tt.get("height") != null else 1.8)
			_cikis(v, pj.gp(c.global_position))
		pj.st(tt, "bind", 3.0)
		tt.take_hit(pj.inf(c, "doton_shinju_zanshu_no_jutsu", 0.5, {"knock": 0.0, "kind": "heavy", "element": "doton"}))
		var body = tt.get("model") if tt.get("model") else tt
		var y0 = body.position.y
		var tw = body.create_tween()
		tw.tween_property(body, "position:y", y0 - tt.height * 0.75, 0.25)
		tw.tween_interval(2.6)
		tw.tween_property(body, "position:y", y0, 0.3)
		Combat.popup_text(at + Vector3.UP * 1.2, "Toprağa gömüldü!", PathJutsu.EARTH.lightened(0.3))
		pj.shake(0.4)
		Sfx.play("earth", at, 1.0))


## Eski zemin çatlağı bölgesi (DotonFXA: destan ölçeği yok, boy >= 1.5)
static func _zone(pos: Vector3, size: float, dur := 6.0) -> void:
	if size >= 1.5:
		GroundFX.add(pos, "cracked", size * 0.6, clampf(dur, 3.0, 5.0))


## Dalış: eller ve baş önce girer; dudak dışa kalkıp içe çöker, kırıntı içe akar
static func _dalis(v: Dictionary, p0: Vector3, fd: Vector3) -> void:
	var h := O.mi(v, "tas_dalis", O.tas("Y"))
	O.sahne().add_child(h)
	h.global_position = p0
	h.rotation.y = atan2(fd.x, fd.z)
	O.surec(h, 1.5, func(x: float):
		var u := clampf(x / 0.12, 0.0, 1.0)
		var cok := clampf((x - 0.25) / 0.4, 0.0, 1.0)
		h.scale = Vector3(1.0 - 0.35 * cok, 0.2 + 0.8 * u - 0.5 * cok, 1.0 - 0.35 * cok)
		h.global_position.y = p0.y - 0.15 * cok
		h.set_instance_shader_parameter("sonum", clampf((x - 1.0) / 0.5, 0.0, 1.0)))
	if O.kamera_uzak(p0) < 40.0:
		var tz := O.toz(12, 1.0, Vector3.UP, 40.0, 2.0, 4.0, ["AE9574", "4E3E33"], true, 0.6)
		(tz.process_material as ParticleProcessMaterial).gravity = Vector3(0, -12.0, 0)
		O.sahne().add_child(tz)
		tz.global_position = p0 + Vector3.UP * 0.2
		tz.get_tree().create_timer(0.9).timeout.connect(tz.queue_free)
	O.YI.ekle(p0, 1.2, O.YI.YARIK, 3.0)
	Sfx.play("wind", p0, 0.45, 0.4)   # kısa emiş


## Yer altı sırtı parçası: 0.08 sn kabarır, 0.35 sn kalır, 0.5 sn'de iner
static func _sirt(v: Dictionary, q: Vector3, yon: Vector3) -> void:
	if O.kamera_uzak(q) > 60.0:
		return
	var m := O.mi(v, "tas_tumsek", O.tas("Y"))
	O.sahne().add_child(m)
	m.global_position = q - Vector3.UP * 0.25
	m.rotation.y = atan2(yon.x, yon.z) + randf_range(-0.2, 0.2)
	O.surec(m, 0.95, func(x: float):
		var u := clampf(x / 0.08, 0.0, 1.0)
		var d := clampf((x - 0.43) / 0.5, 0.0, 1.0)
		m.global_position = q - Vector3.UP * (0.25 * (1.0 - u) + 0.3 * d * d)
		m.set_instance_shader_parameter("titre", 0.02 if x < 0.1 else 0.0)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.7) / 0.25, 0.0, 1.0)))


## Hedef ayağında ikinci yarık (kavrayıştan önce)
static func _yarik(v: Dictionary, g: Vector3) -> void:
	var y := O.mi(v, "tas_yarik", O.tas("Y"), {}, false)
	O.sahne().add_child(y)
	y.global_position = g + Vector3.UP * 0.01
	y.rotation.y = randf() * TAU
	O.surec(y, 3.6, func(x: float):
		var u := clampf(x / 0.2, 0.0, 1.0)
		y.scale = Vector3.ONE * (0.2 + 0.8 * (1.0 - (1.0 - u) * (1.0 - u)))
		y.set_instance_shader_parameter("sonum", clampf((x - 3.1) / 0.5, 0.0, 1.0)))


## Yaka: kırık halka 0.16 sn'de omuz çevresinde kapanır (topuklar çöker), hold kadar kalır; kurtuluşta dışa kayar ve
## omuzlardan kir dökülür, sonra gömülür
static func _yaka(v: Dictionary, ga: Vector3, rr: float, hold: float, boy: float) -> void:
	var Y := O.tas("Y")
	var h := O.mi(v, "tas_yaka", Y)
	O.sahne().add_child(h)
	h.global_position = ga
	h.rotation.y = randf() * TAU
	var s := rr / 0.95
	var kur := 0.16
	var son := kur + hold
	O.surec(h, son + 0.9, func(x: float):
		var u := clampf(x / kur, 0.0, 1.0)
		var e := 1.0 - pow(1.0 - u, 3.0)
		var cik := clampf((x - son) / 0.4, 0.0, 1.0)
		# kapanış: genişten dara (1.6 -> 1), aşağıdan yukarı; kurtuluş: dışa kayar (1 -> 1.5) ve gömülür
		var sc := s * (1.6 - 0.6 * e + 0.5 * cik)
		h.scale = Vector3(sc, 0.3 + 0.7 * e, sc)
		h.global_position = ga - Vector3.UP * (0.3 * (1.0 - e) + 0.35 * cik * cik)
		h.set_instance_shader_parameter("titre", 0.02 if x < kur + 0.05 else 0.0)
		h.set_instance_shader_parameter("sonum", clampf((x - son - 0.3) / 0.5, 0.0, 1.0)))
	Sfx.play("hit_heavy", ga, 0.8, 0.5)   # kilit sesi
	if O.kamera_uzak(ga) > 35.0:
		return
	# kurtuluşta omuzlardan dökülen kir
	var omuz: Vector3 = ga + Vector3.UP * (boy * 0.25 + 0.15)
	h.get_tree().create_timer(son).timeout.connect(func():
		for k in 6:
			var d := O.mi(v, "tas_dokuntu%d" % (k % 2), Y)
			O.sahne().add_child(d)
			var a := TAU * k / 6.0 + randf_range(-0.3, 0.3)
			var p0 := omuz + Vector3(cos(a), 0, sin(a)) * rr * 0.7
			var vel := Vector3(cos(a), 0, sin(a)) * randf_range(0.6, 1.4) + Vector3.UP * randf_range(0.5, 1.5)
			var zemin := ga.y
			O.surec(d, 1.1, func(x: float):
				var y := p0.y + vel.y * x - 9.0 * x * x
				d.global_position = Vector3(p0.x + vel.x * x, maxf(y, zemin), p0.z + vel.z * x)
				d.rotation = Vector3(6, 4, 2) * x
				d.set_instance_shader_parameter("sonum", clampf((x - 0.7) / 0.4, 0.0, 1.0))))


## Atanın çıkışı: toprak yarılıp kırıntı yükselir
static func _cikis(v: Dictionary, cp: Vector3) -> void:
	var uzak := O.kamera_uzak(cp)
	if uzak > 45.0:
		return
	var tz := O.toz(16 if uzak < 20.0 else 6, 0.4, Vector3.UP, 30.0, 3.0, 7.0, ["AE9574", "4E3E33"], true, 0.7)
	O.sahne().add_child(tz)
	tz.global_position = cp + Vector3.UP * 0.2
	tz.get_tree().create_timer(1.0).timeout.connect(tz.queue_free)
	var h := O.mi(v, "tas_dalis", O.tas("Y"))
	O.sahne().add_child(h)
	h.global_position = cp
	h.rotation.y = randf() * TAU
	O.surec(h, 1.2, func(x: float):
		var u := clampf(x / 0.1, 0.0, 1.0)
		h.scale = Vector3(0.6 + 0.5 * u, 0.2 + 0.8 * u, 0.6 + 0.5 * u)
		h.set_instance_shader_parameter("sonum", clampf((x - 0.7) / 0.5, 0.0, 1.0)))
