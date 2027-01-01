extends RefCounted
## Doton: Sunaodori v2 (Doton rehberi kart 057): kullanıcı etrafında keskin kum girdabı.
## Oynanış eskisiyle birebir (StrikeFX.doton_sunaodori): meşguliyet 0.8, alan atış anındaki ayak dibinde sabit; 2.0 sn boyunca her 0.25 sn
## 4.5 m içindeki düşmana 0.25 hasar (knock 3, light, doton) + hedefini kaybetme 1.0 sn; rüzgâr sesi 0.7.
## Görsel: plan/blender/doton/v2/doton_sunaodori.py -> data/fx_doton_sunaodori.bin (kuru kum, palet M, yansıma yok).
## Hazırlık: ayak çevresindeki ince taneler yere paralel kalkar. Etkin: zemin örtüsü yayılır, dipte alçak kum tepeleri yavaşça,
## alt perdeler (dar, 0.3-1.2 m) hızlı, yüz hizasındaki seyrek çizgiler yavaş döner; her vuruşta teğet yönde kum kırpıntısı.
## Çözülme: hız düşer, kalın taneler aşağı dökülür, ince perde yana açılarak kesik kenarla çözülür. Dost oyuncunun kamerası girdabın
## içindeyse yüz hizasındaki çizgiler seyrekleşir (arayüz ve görüş açık kalır). Körlük yalnız düşmanın gözünde kum olarak görünür.

const ID := "doton_sunaodori"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const KUM := ["D9BC8C", "8C6646"]
const SURE := 2.9


## Hazırlık (salınımdan önceki son 0.35 sn): ayak çevresinde ince taneler yere paralel kalkar
static func form(pj, c: Node3D, rt: float) -> void:
	O.yukle(ID)
	var h := {"c": c}   # sonra çalışan lambda silinmiş düğümü doğrudan tutmaz
	pj.after(maxf(0.0, rt - 0.35), func():
		var cc = h["c"]
		if not is_instance_valid(cc) or not pj.live(cc):
			return
		var g: Vector3 = pj.gp(cc.global_position)
		if O.kamera_uzak(g) > 40.0:
			return
		var tz := O.toz(16, 1.1, Vector3.UP, 82.0, 0.5, 1.3, KUM, true, 0.55)
		(tz.process_material as ParticleProcessMaterial).gravity = Vector3(0, -0.8, 0)
		(tz.process_material as ParticleProcessMaterial).scale_max = 0.8
		O.sahne().add_child(tz)
		tz.global_position = g + Vector3.UP * 0.08
		tz.get_tree().create_timer(0.9).timeout.connect(tz.queue_free)
		Sfx.play("th_sand", g, 1.3, 0.35))


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.8)
	var at = pj.gp(c.global_position)
	var g := {}
	if not v.is_empty():
		g = _girdap(pj, c, v, at)
	var h := {"c": c}
	pj.every(2.0, 0.25, func(_i, _k):
		var c2 = h["c"]
		if not is_instance_valid(c2):
			return
		if not g.is_empty():
			_tik(at)
		for e in pj.enemies_near(c2, at, 4.5):
			if pj.live(e):
				_goz(e)
				pj.hit(c2, e.global_position + Vector3.UP, e.radius + 0.3, pj.inf(c2, ID, 0.25, {"knock": 3.0, "kind": "light", "element": "doton"}))
				if e.has_method("lose_target"):
					e.lose_target(1.0), Callable())
	Sfx.play("wind", at, 0.7)
	Sfx.play("th_sand", at, 0.9, 0.6)


## Girdap düğümleri + her kare hareket (60+ FPS)
static func _girdap(pj, c: Node3D, v: Dictionary, at: Vector3) -> Dictionary:
	var kum := O.camur("M", 0.0)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at
	var zemin := O.mi(v, "zemin", kum, {"akis": 0.6, "dalga": 0.015}, false)
	kok.add_child(zemin)
	var r_tepe := Node3D.new()
	kok.add_child(r_tepe)
	var tepe := O.mi(v, "tepe", kum, {"akis": 1.5, "dalga": 0.05})
	r_tepe.add_child(tepe)
	var r_alt := Node3D.new()
	kok.add_child(r_alt)
	var alt := O.mi(v, "alt", kum, {"akis": 4.0, "dalga": 0.06})
	r_alt.add_child(alt)
	var r_ust := Node3D.new()
	kok.add_child(r_ust)
	var ust := O.mi(v, "ust", kum, {"akis": 3.0, "dalga": 0.04}, false)
	r_ust.add_child(ust)
	var dost: bool = c == Game.player or (is_instance_valid(Game.player) and not Combat.hostile(Game.player, c))
	var hiz := [0.0]
	var dok := [false]
	var son_x := [0.0]
	O.surec(kok, SURE, func(x: float):
		var dt := clampf(x - son_x[0], 0.0, 0.1)
		son_x[0] = x
		var cik := clampf(x / 0.35, 0.0, 1.0)
		var cik_e := 1.0 - pow(1.0 - cik, 3.0)
		var son := clampf((x - 2.0) / 0.9, 0.0, 1.0)   # çözülme evresi
		var yavas := 1.0 - son * son * 0.85
		# zemin örtüsü ayak dibinden yayılır
		zemin.scale = Vector3(0.15 + 0.85 * cik_e, 1.0, 0.15 + 0.85 * cik_e)
		zemin.set_instance_shader_parameter("sonum", clampf((x - 2.35) / 0.55, 0.0, 1.0))
		# dönüş: alt dar ve hızlı, üst seyrek ve yavaş, tepeler ters yönde ağır
		r_alt.rotation.y += 5.5 * yavas * dt
		r_ust.rotation.y += 2.1 * yavas * dt
		r_tepe.rotation.y -= 0.8 * yavas * dt
		# yükseliş: perdeler yerden sıyrılarak kalkar (esnetme yok: konumla)
		r_tepe.position.y = -0.7 * (1.0 - cik_e) - 0.6 * son * son
		r_alt.position.y = -1.2 * (1.0 - cik_e) - 0.9 * son * son   # kalın taneler aşağı
		var ust_cik := clampf((x - 0.2) / 0.3, 0.0, 1.0)
		r_ust.position.y = -0.8 * (1.0 - ust_cik)
		r_ust.scale = Vector3.ONE * (1.0 + 0.35 * son)                # ince perde yana açılır
		alt.set_instance_shader_parameter("sonum", son * 0.95)
		tepe.set_instance_shader_parameter("sonum", clampf((x - 2.2) / 0.6, 0.0, 1.0))
		# dost kamerası girdabın içindeyse yüz hizası seyrekleşir (arayüz / görüş açık)
		var seyrek := 0.0
		if dost:
			var cam := kok.get_viewport().get_camera_3d() if kok.is_inside_tree() else null
			if cam:
				var d := cam.global_position - at
				if Vector2(d.x, d.z).length() < 5.2 and d.y < 3.0:
					seyrek = 0.8
		hiz[0] = lerpf(hiz[0], seyrek, 0.2)
		ust.set_instance_shader_parameter("sonum", clampf(maxf(son, hiz[0]) + (1.0 - ust_cik) * 0.6, 0.0, 1.0))
		# çözülme başında kalın taneler bir kez dökülür
		if son > 0.0 and not dok[0]:
			dok[0] = true
			_dokul(at))
	return {"kok": kok}


## Her vuruşta: girdap çevresinde teğet yönde savrulan kum kırpıntısı (opak, iki ton); uzakta yok
static func _tik(at: Vector3) -> void:
	var uz := O.kamera_uzak(at)
	if uz > 35.0:
		return
	for k in (2 if uz < 18.0 else 1):
		var a := randf() * TAU
		var dv := Vector3(cos(a), 0, sin(a))
		var tv := Vector3(dv.z, 0, -dv.x)   # +Y çevresinde dönüş yönü
		var tz := O.toz(7, 0.35, (tv + Vector3.UP * 0.25).normalized(), 18.0, 4.0, 7.5, KUM, true, 0.5)
		(tz.process_material as ParticleProcessMaterial).gravity = Vector3(0, -4.0, 0)
		O.sahne().add_child(tz)
		tz.global_position = at + dv * randf_range(2.8, 4.2) + Vector3.UP * randf_range(0.4, 1.4)
		tz.get_tree().create_timer(0.8).timeout.connect(tz.queue_free)


## Çözülme: kalın taneler halkadan aşağı dökülür
static func _dokul(at: Vector3) -> void:
	if O.kamera_uzak(at) > 35.0:
		return
	for k in 3:
		var a := k * TAU / 3.0 + randf() * 0.8
		var tz := O.toz(10, 1.2, Vector3.DOWN, 40.0, 0.5, 1.5, KUM, true, 0.7)
		(tz.process_material as ParticleProcessMaterial).gravity = Vector3(0, -9.0, 0)
		O.sahne().add_child(tz)
		tz.global_position = at + Vector3(cos(a), 0, sin(a)) * 3.0 + Vector3.UP * 1.0
		tz.get_tree().create_timer(1.0).timeout.connect(tz.queue_free)


## Körlük: kum düşmanın yüzüne çarpar (yalnız o düşmanın gözünde)
static func _goz(e: Node3D) -> void:
	if O.kamera_uzak(e.global_position) > 30.0:
		return
	var boy := float(e.get("height")) if e.get("height") != null else 1.8
	var tz := O.toz(6, 0.12, Vector3.UP, 120.0, 0.6, 1.6, KUM, true, 0.45)
	(tz.process_material as ParticleProcessMaterial).scale_max = 0.7
	O.sahne().add_child(tz)
	tz.global_position = e.global_position + Vector3.UP * boy * 0.88
	tz.get_tree().create_timer(0.6).timeout.connect(tz.queue_free)
