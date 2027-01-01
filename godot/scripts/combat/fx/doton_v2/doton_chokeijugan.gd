extends RefCounted
## Doton: Chōkeijūgan v2 (Doton rehberi kart 071): hafifleyen kullanıcı ve havada taşınan dev kaya.
## Oynanış eskisiyle birebir (doton_fx_d.chokeijugan): meşguliyet 0.8; kaya atanın 3 m önünden kalkar; oyuncuysa "doton_chokeijugan"
## güçlendirmesi 8 sn (hız 1.4); hedef 34 m; 0.8 sn kaya 8 m'ye yükselir, sonra hedefe (yoksa önde 18 m) 0.45 sn'de iner; varışta
## çatlak zemin (GroundFX "cracked", 6 × destan, 5 sn), 4.5 m vuruş hasar 2.2 (savurma 14, kaldırma 6, ağır), sarsıntı 1.4;
## 1 sn sonra kaya 0.55 sn'de toprağa gömülür. Atanın modeli 2.6 sn hafifçe süzülür (sonunda ilk yüksekliğine döner).
## Görsel: plan/blender/doton/v2/doton_chokeijugan.py → data/fx_doton_chokeijugan.bin (palet T). Kaya geride çukur bırakarak sökülür,
## dibindeki toprak kökü aşağıda kalıp dökülür; uçuş yönü değişince kaya ağır gecikmeyle döner; çarpışta iki yarıya ayrılır,
## krater dudağı, iri parçalar, toz. Kullanıcıdan yukarı süzülen az sayıda açık kırıntı (yenilemede çoğalmaz).

const ID := "doton_chokeijugan"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const VX = preload("res://scripts/combat/vfx.gd")   # yalnız destan ölçeği sayısı (epic) okunur
const TOZ := ["D0A274", "90664B"]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.8)
	var at: Vector3 = pj.gp(c.global_position + c.face_dir() * 3.0)
	_hafiflik(c)
	if c is Player:
		Buffs.add("doton_chokeijugan", 8.0, {"speed": 1.4})
	var tt = pj.tg(c, t, 34.0)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at + Vector3.UP * 2.0
	kok.rotation.y = randf() * TAU
	var kaya_a: MeshInstance3D = null
	var kaya_b: MeshInstance3D = null
	var alt: MeshInstance3D = null
	var T := O.tas("T")
	var uzak := O.kamera_uzak(at)
	if not v.is_empty():
		kaya_a = O.mi(v, "tas_kaya_a", T, {})
		kaya_b = O.mi(v, "tas_kaya_b", T, {})
		alt = O.mi(v, "kok", T, {}, uzak < 30.0)
		kok.add_child(kaya_a)
		kok.add_child(kaya_b)
		kok.add_child(alt)
		_cukur(v, T, at)
		_toz(at + Vector3.UP * 0.2, 20 if uzak < 30.0 else 8, Vector3.UP, 70.0, 2.0, 5.0, 1.8)
	var d := {"hedef": Vector3.ZERO, "hazir": false, "vurdu": false, "p1": at + Vector3.UP * 8.0, "yon": Vector3.ZERO, "son": 0.0}
	var y0: float = kok.rotation.y
	var tut := {"c": c, "t": tt}   # süreç lambdası düğüm yakalamaz: atan / hedef silinse de hata basmaz
	O.surec(kok, 0.8 + 0.45 + 1.0 + 0.55, func(x: float):
		var dt: float = x - d["son"]
		d["son"] = x
		if x < 0.8:
			# yükseliş: TRANS_SINE (eski), alttaki toprak kökü aşağıda kalıp dökülür
			var u := x / 0.8
			var e := 0.5 - 0.5 * cos(u * PI)
			kok.global_position = (at + Vector3.UP * 2.0).lerp(at + Vector3.UP * 8.0, e)
			kok.rotation.y = y0 + 0.6 * e
			kok.rotation.z = 0.06 * sin(x * 7.0)
			if alt:
				alt.position.y = -0.6 * e
				alt.set_instance_shader_parameter("sonum", clampf(u * 1.3, 0.0, 1.0))
			return
		if not d["hazir"]:
			d["hazir"] = true
			var c2 = tut["c"]
			var t2 = tut["t"]
			d["hedef"] = pj.gp(t2.global_position if is_instance_valid(t2) else c2.global_position + c2.face_dir() * 18.0) if is_instance_valid(c2) else at
			Sfx.play("whoosh", d["p1"], 0.45, 0.8)
		var hedef: Vector3 = d["hedef"]
		if x < 1.25:
			# iniş: EASE_IN doğrusal (eski) — kaya uçuş yönüne ağır gecikmeyle döner
			var u := (x - 0.8) / 0.45
			var p: Vector3 = (d["p1"] as Vector3).lerp(hedef + Vector3.UP * 1.8, u)
			var yon: Vector3 = (hedef + Vector3.UP * 1.8 - (d["p1"] as Vector3)).normalized()
			var cur: Vector3 = d["yon"]
			cur = cur.lerp(yon, minf(1.0, dt * 3.0))
			d["yon"] = cur
			kok.global_position = p
			kok.rotation.x = 1.1 * u
			kok.rotation.z = -cur.x * 0.25 * u
			return
		if not d["vurdu"]:
			d["vurdu"] = true
			kok.global_position = hedef + Vector3.UP * 1.8
			var s: float = 6.0 * VX.epic   # eski _zone(dest, 6.0, 5.0)
			if s >= 1.5:
				GroundFX.add(hedef, "cracked", s * 0.6, clampf(5.0, 3.0, 5.0))
			var c3 = tut["c"]
			if is_instance_valid(c3):
				pj.hit(c3, hedef + Vector3.UP, 4.5, pj.inf(c3, "doton_chokeijugan", 2.2, {"knock": 14.0, "launch": 6.0, "kind": "heavy", "element": "doton"}))
			pj.shake(1.4)
			if not v.is_empty():
				_carp(v, T, hedef)
		# çarpış sonrası: iki yarı ayrılıp yana yatar, 1 sn sonra 0.55 sn'de toprağa gömülür (eski: dest - 2.6, basılır)
		var w := x - 1.25
		if kaya_a and kaya_b:
			var ay := clampf(w / 0.18, 0.0, 1.0)
			ay = 1.0 - pow(1.0 - ay, 3.0)
			kaya_a.position = Vector3(0.45 * ay, -0.25 * ay, 0)
			kaya_a.rotation.z = -0.22 * ay
			kaya_b.position = Vector3(-0.45 * ay, -0.25 * ay, 0)
			kaya_b.rotation.z = 0.22 * ay
		if w > 1.0:
			var g := clampf((w - 1.0) / 0.55, 0.0, 1.0)
			g = g * g
			kok.global_position = (hedef + Vector3.UP * 1.8).lerp(hedef - Vector3.UP * 2.6, g)
			kok.scale = Vector3.ONE.lerp(Vector3(1.25, 0.6, 1.25), g))
	Sfx.play("earth", c.global_position, 0.7)
	Sfx.play("wind", c.global_position, 1.5, 0.35)   # hafif yükseliş


## Beden hafifliği: modelin hafif süzülmesi (eski zamanlama) + yukarı süzülen az sayıda açık kırıntı. Yenilemede eski katman kaldırılır.
static func _hafiflik(c: Node3D) -> void:
	var m = c.get("model")
	if c.has_meta("chokei_kat"):
		var eski = c.get_meta("chokei_kat")
		if eski != null and is_instance_valid(eski):
			(eski as Node).queue_free()
	if m and is_instance_valid(m):
		if c.has_meta("chokei_tw"):
			var etw = c.get_meta("chokei_tw")
			if etw is Tween and (etw as Tween).is_valid():
				(etw as Tween).kill()
		var y0: float = float(c.get_meta("chokei_y0")) if c.has_meta("chokei_tw") and c.has_meta("chokei_y0") else m.position.y
		m.position.y = y0
		c.set_meta("chokei_y0", y0)
		var bt: Tween = m.create_tween()
		bt.tween_property(m, "position:y", y0 + 0.16, 0.5).set_trans(Tween.TRANS_SINE)
		bt.tween_property(m, "position:y", y0 + 0.06, 0.8).set_trans(Tween.TRANS_SINE)
		bt.tween_property(m, "position:y", y0 + 0.14, 0.8).set_trans(Tween.TRANS_SINE)
		bt.tween_property(m, "position:y", y0, 0.5).set_trans(Tween.TRANS_SINE)
		var tut := {"c": c}
		bt.tween_callback(func():
			var c2 = tut["c"]
			if is_instance_valid(c2):
				(c2 as Node).remove_meta("chokei_tw"))
		c.set_meta("chokei_tw", bt)
	var tz := O.toz(10, 0.45, Vector3.UP, 20.0, 0.3, 0.9, ["ABB2B9", "656779"], false, 1.3)
	var pm := tz.process_material as ParticleProcessMaterial
	pm.gravity = Vector3(0, 0.8, 0)   # yukarı süzülür
	pm.damping_min = 0.2
	pm.damping_max = 0.6
	pm.scale_min = 0.35
	pm.scale_max = 0.7
	c.add_child(tz)
	tz.position = Vector3(0, 0.7, 0)
	tz.emitting = true
	c.set_meta("chokei_kat", tz)
	var tw := tz.create_tween()
	tw.tween_interval(2.6)
	tw.tween_callback(func(): tz.emitting = false)
	tw.tween_interval(1.4)
	tw.tween_callback(tz.queue_free)


## Kayanın söküldüğü yer: çukur + dışa devrilen dudak; uzun kalır, kurur
static func _cukur(v: Dictionary, T: Material, at: Vector3) -> void:
	var cu := O.mi(v, "cukur", T, {}, false)
	O.sahne().add_child(cu)
	cu.global_position = at + Vector3.UP * 0.02
	cu.rotation.y = randf() * TAU
	O.surec(cu, 6.0, func(x: float):
		var u := clampf(x / 0.25, 0.0, 1.0)
		cu.scale = Vector3(0.7 + 0.3 * u, u, 0.7 + 0.3 * u)
		cu.set_instance_shader_parameter("titre", 0.03 * (1.0 - u))
		cu.set_instance_shader_parameter("sonum", clampf((x - 4.8) / 1.2, 0.0, 1.0)))
	O.YI.ekle(at, 3.0, O.YI.YARIK, 6.0)


## Çarpış: krater dudağı, kameraya doğru gelmeyen iri parçalar, toz halkası
static func _carp(v: Dictionary, T: Material, p: Vector3) -> void:
	var uzak := O.kamera_uzak(p)
	var kr := O.mi(v, "krater", T, {}, false)
	O.sahne().add_child(kr)
	kr.global_position = p + Vector3.UP * 0.02
	kr.rotation.y = randf() * TAU
	O.surec(kr, 6.0, func(x: float):
		var u := clampf(x / 0.12, 0.0, 1.0)
		u = 1.0 - pow(1.0 - u, 3.0)
		kr.scale = Vector3(0.5 + 0.5 * u, u, 0.5 + 0.5 * u)
		kr.set_instance_shader_parameter("titre", 0.05 * (1.0 - u))
		kr.set_instance_shader_parameter("sonum", clampf((x - 4.8) / 1.2, 0.0, 1.0)))
	var cam := (Engine.get_main_loop() as SceneTree).root.get_viewport().get_camera_3d()
	var toc := Vector3.ZERO
	if cam:
		toc = cam.global_position - p
		toc.y = 0.0
		toc = toc.normalized()
	var n := 12 if uzak < 30.0 else (6 if uzak < 60.0 else 0)
	for i in n:
		var a := TAU * (i + randf_range(-0.3, 0.3)) / maxf(1.0, n)
		var dv := Vector3(cos(a), 0, sin(a))
		if dv.dot(toc) > 0.5:
			dv = (dv - toc).normalized()
		_parca(v, T, p + dv * 1.5 + Vector3.UP * 0.6, dv * randf_range(6.0, 11.0) + Vector3.UP * randf_range(5.0, 9.0), p.y, i)
	if uzak < 60.0:
		var tz := O.toz(24 if uzak < 30.0 else 10, 2.2, Vector3.UP, 80.0, 3.0, 9.0, TOZ)
		O.sahne().add_child(tz)
		tz.global_position = p + Vector3.UP * 0.3
		tz.emitting = true
		tz.get_tree().create_timer(1.3).timeout.connect(tz.queue_free)
	O.YI.ekle(p, 4.5, O.YI.YARIK, 8.0)
	O.YI.ekle(p, 7.0, O.YI.RUZGAR, 0.8, Vector3.ZERO, 1.0)
	Sfx.play("boom", p, 0.55, 0.9)
	Sfx.play("earth", p, 0.5, 1.0)


static func _parca(v: Dictionary, mat: Material, p: Vector3, hiz: Vector3, yer: float, i: int) -> void:
	var m := O.mi(v, "tas_parca%d" % (i % 3), mat, {}, false)
	O.sahne().add_child(m)
	m.global_position = p
	m.rotation = Vector3(randf() * TAU, randf() * TAU, 0)
	m.scale = Vector3.ONE * randf_range(0.7, 1.2)
	var don := Vector3(randf_range(-7, 7), randf_range(-4, 4), randf_range(-7, 7))
	var st := [p, hiz, false, 0.0]
	O.surec(m, 2.4, func(x: float):
		var dt: float = x - st[3]
		st[3] = x
		if not st[2]:
			st[1] += Vector3(0, -24.0, 0) * dt
			var q: Vector3 = st[0] + st[1] * dt
			m.rotation += don * dt
			var g: float = Game.terrain_height(q.x, q.z) if q.y < yer + 3.0 else yer
			if (st[1] as Vector3).y < 0.0 and q.y < maxf(g, yer - 2.0) + 0.25:
				q.y = maxf(g, yer - 2.0) + 0.25
				st[2] = true
			st[0] = q
			m.global_position = q
		m.set_instance_shader_parameter("sonum", clampf((x - 1.7) / 0.7, 0.0, 1.0)))


static func _toz(p: Vector3, adet: int, yon: Vector3, ac: float, v0: float, v1: float, r: float) -> void:
	var tz := O.toz(adet, r, yon, ac, v0, v1, TOZ)
	O.sahne().add_child(tz)
	tz.global_position = p
	tz.emitting = true
	tz.get_tree().create_timer(1.3).timeout.connect(tz.queue_free)
