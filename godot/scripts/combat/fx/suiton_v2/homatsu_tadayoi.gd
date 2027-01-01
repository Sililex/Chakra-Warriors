extends RefCounted
## 081 Suiton: Hōmatsu no Jutsu — Tadayoi v2 (Suiton rehberi): rüzgârla yavaşça sürüklenen kabarcık mayınları.
## Oynanış eskisiyle birebir (suiton_g10.homatsu_tadayoi): meşguliyet 0.5; 8 mayın yapanın çevresinde ±5 m, 1-2.5 m yükseklikte;
## ağızdan 0.45 + i*0.04 sn'de yerine süzülür; 8 sn boyunca 0.1 sn arayla 1.4 m içinde düşman denetimi; değince o noktada
## 2.2 m vuruş (0.6, itme 6, ağır, suiton) ve mayın yok olur; 8 sn sonunda kalan mayın söner. Kalan kabarcıklar bağımsız.
## Görsel: plan/blender/suiton/v2/homatsu_tadayoi.py → data/fx_homatsu_tadayoi.bin. Kurulu (yalpalayan zar + dipte gezen su cebi),
## tetiklenmiş (zar rakibe doğru çöker, yanında açılır), tükenmiş (sarkar, damlar, yırtılır) ayrı görsel ağırlıklar. Hareket her karede.

const ID := "homatsu_tadayoi"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const AW := preload("res://scripts/combat/fx/suiton_v2/s081_awa.gd")
const KA := preload("res://scripts/combat/fx/katon_alev.gd")   # yalnız ağız kemiği konumu
const SERIT := ["5BAECC", "B9F4FF", "F7FDFF"]


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 0.5)
	var mouth: Vector3 = KA.agiz(pj, c)
	_nefes(pj, v, mouth, c.face_dir())
	for i in 8:
		var b := Node3D.new()
		var p0 = c.global_position + Vector3(randf_range(-5, 5), randf_range(1.0, 2.5), randf_range(-5, 5))
		pj.scene_add(b, p0)
		var vis := _kabarcik(v, O.kamera_uzak(p0))
		b.add_child(vis)
		vis.position = mouth - p0   # ağızdan çıkıp yerine süzülür
		vis.scale = Vector3.ONE * 0.2
		var tv = vis.create_tween().set_parallel(true)
		tv.tween_property(vis, "position", Vector3.ZERO, 0.45 + i * 0.04).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
		tv.tween_property(vis, "scale", Vector3.ONE * randf_range(0.85, 1.1), 0.45).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)
		var ph = randf() * TAU
		# sürüklenme her karede (eski 0.1 sn adımlı yolun sürekli hâli: k = geçen / 8)
		var tw := b.create_tween()
		tw.tween_method(func(x: float):
			var k := x / 8.0
			b.global_position = p0 + Vector3(sin(k * 6.0 + ph) * 0.8, sin(k * 9.0 + ph) * 0.3, cos(k * 5.0 + ph) * 0.8)
			var cep: Node3D = vis.get_node_or_null("cep")
			if cep:
				cep.position = Vector3(sin(x * 0.9 + ph) * 0.07, 0.0, cos(x * 0.7 + ph) * 0.07)
			vis.rotation = Vector3(sin(x * 0.8 + ph) * 0.12, x * 0.15, cos(x * 0.6 + ph) * 0.1), 0.0, 8.0, 8.0)
		# denetim lambdaları silinen mayını doğrudan yakalamaz: tutucu sözlük + is_instance_valid
		var H := {"b": b, "vis": vis}
		pj.every(8.0, 0.1, func(_ii, _k):
			var bb = H.b
			if not is_instance_valid(bb):
				return
			for e in pj.enemies_near(c, bb.global_position, 1.4):
				if pj.live(e):
					_patla(pj, v, bb.global_position, e, _olcek(H))
					pj.hit(c, bb.global_position, 2.2, pj.inf(c, "homatsu_tadayoi", 0.6, {"knock": 6.0, "kind": "heavy", "element": "suiton"}))
					bb.queue_free()
					return, func():
			var bb = H.b
			if is_instance_valid(bb):
				_son(v, bb.global_position, _olcek(H))
				bb.queue_free())
	Sfx.play("water", c.global_position, 1.6)


static func _olcek(H: Dictionary) -> float:
	var vs = H.vis
	return vs.scale.x if is_instance_valid(vs) else 1.0


static func _kabarcik(v: Dictionary, uzak: float) -> Node3D:
	var vis := Node3D.new()
	var z := O.mi(v, "zar", AW.zar(), {"titre": 0.018})
	vis.add_child(z)
	if uzak < 35.0:
		var cep := O.mi(v, "cep", O.su("W", 0.55), {"dalga": 0.01, "akis": 0.6, "kopuk": 1.0})
		cep.name = "cep"
		vis.add_child(cep)
	return vis


## Ağızdan çıkan minik kabarcıklar (eski 12 zerrelik solukla aynı yön ve süre: 0.55 sn)
static func _nefes(pj, v: Dictionary, mouth: Vector3, fd: Vector3) -> void:
	if O.kamera_uzak(mouth) > 40.0:
		return
	for k in 8:
		var m := O.mi(v, "kucuk", AW.zar(), {"titre": 0.004})
		O.sahne().add_child(m)
		m.global_position = mouth
		var hiz := (fd + Vector3.UP * 0.4 + Vector3(randf_range(-0.4, 0.4), randf_range(-0.2, 0.3), randf_range(-0.4, 0.4))).normalized() * randf_range(1.5, 3.5)
		var s0 := randf_range(0.5, 1.2)
		var gec := k * 0.035
		m.scale = Vector3.ONE * 0.01
		O.surec(m, 0.55 + gec, func(x: float):
			var u := maxf(0.0, x - gec)
			if x < gec:
				return
			m.global_position = mouth + hiz * u * (1.0 - u * 0.6) + Vector3.UP * (-0.75 * u * u)
			m.scale = Vector3.ONE * s0 * minf(1.0, u / 0.08)
			m.set_instance_shader_parameter("sonum", clampf((u - 0.4) / 0.15, 0.0, 1.0)))


## Tetiklenme: zar rakibe doğru çöker (0.07 sn), sonra yanında açılır: yırtılan şeritler + rakibe dönük kısa taç + damlalar
static func _patla(pj, v: Dictionary, at: Vector3, e: Node3D, s: float) -> void:
	var uzak := O.kamera_uzak(at)
	var hedef: Vector3 = e.global_position + Vector3.UP * (float(e.get("height")) * 0.5 if e.get("height") != null else 0.9)
	var yon := (hedef - at).normalized() if (hedef - at).length() > 0.05 else Vector3.FORWARD
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at
	kok.scale = Vector3.ONE * s
	var z := O.mi(v, "zar", AW.zar(), {"titre": 0.03})
	kok.add_child(z)
	z.set_instance_shader_parameter("ezik_yon", yon)
	O.surec(kok, 0.4, func(x: float):
		var u := clampf(x / 0.07, 0.0, 1.0)
		z.set_instance_shader_parameter("ezik", 0.32 * u)
		z.set_instance_shader_parameter("sonum", clampf((x - 0.06) / 0.06, 0.0, 1.0))
		kok.global_position = at + yon * 0.15 * u)
	pj.after(0.06, func():
		var ac := Node3D.new()
		O.sahne().add_child(ac)
		ac.global_position = at + yon * 0.25
		ac.look_at(ac.global_position + yon, Vector3.UP if absf(yon.y) < 0.95 else Vector3.RIGHT)
		var tac := O.mi(v, "acilma", O.su(SERIT, 0.6), {"dalga": 0.02, "salinim": 0.03, "akis": 2.0})
		ac.add_child(tac)
		var sr: MeshInstance3D = null
		if uzak < 40.0:
			sr = O.mi(v, "yirtik", O.su(SERIT, 0.6), {"dalga": 0.01, "akis": 1.0})
			sr.rotation = Vector3(randf() * TAU, randf() * TAU, 0)
			ac.add_child(sr)
		O.surec(ac, 0.42, func(x: float):
			var b := 1.0 - pow(1.0 - clampf(x / 0.12, 0.0, 1.0), 3.0)
			tac.scale = Vector3.ONE * s * (0.3 + 0.9 * b)
			tac.set_instance_shader_parameter("sonum", clampf((x - 0.12) / 0.3, 0.0, 1.0))
			if sr:
				sr.scale = Vector3.ONE * s * (1.0 + 0.7 * b)
				sr.set_instance_shader_parameter("sonum", clampf((x - 0.05) / 0.3, 0.0, 1.0)))
		if uzak < 30.0:
			var d := O.damla(10, 0.2 * s, yon + Vector3.UP * 0.3, 70.0, 2.0, 4.5, ["C3F4FA", "5BAECC"])
			O.sahne().add_child(d)
			d.global_position = at
			d.get_tree().create_timer(1.0).timeout.connect(d.queue_free)
		AW.islat(at, 0.9, 4.0))
	Sfx.play("pop", at, 0.8, 0.7)
	Sfx.play("water", at, 1.5, 0.45)


## Tükenme: zar ağırlaşıp sarkar, cep dibinden damla kopar, zar yamalar halinde yırtılır
static func _son(v: Dictionary, at: Vector3, s: float) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at
	kok.scale = Vector3.ONE * s
	var z := O.mi(v, "zar", AW.zar(), {"titre": 0.01})
	kok.add_child(z)
	var cep := O.mi(v, "cep", O.su("W", 0.55), {"dalga": 0.01})
	kok.add_child(cep)
	var dm := O.mi(v, "damla", O.su("W", 0.7), {"dalga": 0.0})
	kok.add_child(dm)
	dm.position = Vector3(0, -0.42, 0)
	dm.scale = Vector3.ONE * 0.01
	O.surec(kok, 0.75, func(x: float):
		var u := clampf(x / 0.35, 0.0, 1.0)
		z.set_instance_shader_parameter("sark", 0.12 * u)
		cep.position = Vector3(0, -0.1 * u, 0)
		cep.scale = Vector3(1.0 - 0.4 * u, 1.0 + 0.6 * u, 1.0 - 0.4 * u)
		var w := clampf((x - 0.3) / 0.45, 0.0, 1.0)
		dm.scale = Vector3.ONE * (0.01 + 0.99 * clampf((x - 0.2) / 0.12, 0.0, 1.0))
		dm.position = Vector3(0, -0.45 - 6.0 * w * w, 0)
		z.set_instance_shader_parameter("sonum", clampf((x - 0.35) / 0.3, 0.0, 1.0))
		cep.set_instance_shader_parameter("sonum", clampf((x - 0.3) / 0.2, 0.0, 1.0))
		dm.set_instance_shader_parameter("sonum", clampf((x - 0.62) / 0.13, 0.0, 1.0)))
	Sfx.play("pop", at, 1.3, 0.3)
