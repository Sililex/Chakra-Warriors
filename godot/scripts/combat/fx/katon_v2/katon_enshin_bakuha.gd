extends RefCounted
## Katon: Enshin Bakuha v2 (Katon rehberi kart 60): yerin altına giren ateş gecikmeyle yukarı kırılır.
## Oynanış eskisiyle birebir (katon_g6.enshin_bakuha): meşguliyet 0.9, menzil 24 (hedef yoksa önde 10 m), 0.7 sn sonra patlar:
## 5 m yarıçap 2.0 hasar (savurma 8, kaldırma 10, yanma 3), patlama izi 2.2, zemin yarığı 6, yanan zemin 5 m / 5 sn, sarsıntı 1.2.
## Görünüş: el yere inerken közler toprağa çekilir; alçak çatlaklardan merkeze ısı yürür, patlamadan önce ortada koyu boşluk açılır
## (büyük patlama hasar anından ÖNCE görünmez). 0.7 sn'de merkezden kama biçimli yassı alev bıçakları ve toprak parçaları fırlar,
## dış halka daha geç çöker; kavruk iz kalır.
## Görsel: plan/blender/katon/v2/katon_enshin_bakuha.py → data/fx_katon_enshin_bakuha.bin (palet Y, kuru zemin: yansıma yok).

const ID := "katon_enshin_bakuha"
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const GM := preload("res://scripts/combat/fx/katon_v2/futon_gamayu_endan.gd")   # palet Y gölgelendiricisi (kuru kip)
static var _kaya_mat: StandardMaterial3D


static func cast(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.9)
	var tt = pj.tg(c, t, 24.0)
	var at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 10.0)
	var v := O.yukle(ID)
	var gor := {}
	if not v.is_empty():
		gor = _hazirlik(pj, c, at, v)
	var cw = O.zb(c)   # gecikmeli geri çağrılar silinen atanı doğrudan yakalamasın
	# --- oynanış (p_katon_enshin_bakuha'dan birebir: 0,7 sn sonra patlar)
	pj.every(0.7, 0.07, func(_i, _k): pass, func():
		var c1 = cw.get_ref()
		if not gor.is_empty():
			_patla(at, v, gor)
		LazyFx.g("KatonFXB")._blast_marks(at + Vector3.UP * 0.5, 2.2)
		LazyFx.g("KatonFXB")._crack_zone(at, 6.0)
		GroundFX.add(at, "burning", 5.0, 5.0, c1)
		if c1 != null:
			pj.hit(c1, at + Vector3.UP, 5.0, pj.inf(c1, ID, 2.0, {"knock": 8.0, "launch": 10.0, "kind": "heavy", "element": "katon", "burn": 3.0}))
		pj.shake(1.2))
	Sfx.play("fire", at, 0.6)


## 0-0.7 sn: el közleri toprağa, çatlaklarda dıştan merkeze yürüyen ısı, ortada koyu boşluk; omuzlar sabit (hareket klibi)
static func _hazirlik(pj, c: Node3D, at: Vector3, v: Dictionary) -> Dictionary:
	var Y := GM.yag(false)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at + Vector3.UP * 0.02
	kok.rotation.y = randf() * TAU
	var cat := O.mi(v, "catlak", Y, {"uzan": 0.0, "dalga": 0.0, "salinim": 0.0, "akis": 2.0, "isi": 0.4})
	kok.add_child(cat)
	var bos := O.mi(v, "bosluk", Y, {"dalga": 0.0, "salinim": 0.0, "ton_kay": -0.6})
	bos.scale = Vector3.ONE * 0.01
	kok.add_child(bos)
	var l := O.isik(kok, 0.0, 9.0)
	if l:
		l.position = Vector3(0, 0.6, 0)
	Sfx.play("earth", at, 0.4, 0.7)   # toprak altı bası
	# el yere inerken ince közler toprağa çekilir
	var cw = O.zb(c)
	pj.after(0.18, func():
		var c1 = cw.get_ref()
		if not pj.live(c1):
			return
		var hp: Vector3 = pj.hand_pos(c1, true)
		var k := O.kor(10, 0.12, Vector3.DOWN, 20.0, 2.0, 4.0, true, true)
		(k.process_material as ParticleProcessMaterial).gravity = Vector3(0, -9.0, 0)
		O.sahne().add_child(k)
		k.global_position = hp
		k.get_tree().create_timer(0.8).timeout.connect(k.queue_free))
	O.surec(kok, 4.6, func(x: float):
		# çatlaklarda ısı dıştan merkeze yürür (0.05-0.6), patlamada en sıcak, sonra soğuyup kesik kenarla erir
		var u := clampf((x - 0.05) / 0.55, 0.0, 1.0)
		cat.set_instance_shader_parameter("uzan", u * 1.05)
		var yan := clampf((x - 0.7) / 0.1, 0.0, 1.0)
		cat.set_instance_shader_parameter("isi", 0.4 + 0.5 * u + 0.3 * yan - 0.9 * clampf((x - 1.2) / 1.6, 0.0, 1.0))
		cat.set_instance_shader_parameter("ton_kay", 0.25 * yan * (1.0 - clampf((x - 0.9) / 0.4, 0.0, 1.0)))
		cat.set_instance_shader_parameter("sonum", clampf((x - 3.2) / 1.3, 0.0, 1.0))
		# kısa durak: koyu boşluk açılır (0.35-0.65), patlamada fırlayan toprak onu doldurur
		var b := clampf((x - 0.35) / 0.3, 0.0, 1.0)
		bos.scale = Vector3.ONE * maxf(0.01, 1.25 * (1.0 - pow(1.0 - b, 2.0))) * (1.0 - 0.6 * clampf((x - 0.75) / 0.5, 0.0, 1.0))
		bos.visible = x < 1.25
		if l:
			l.light_energy = 1.8 * u * (1.0 - clampf((x - 0.6) / 0.1, 0.0, 1.0)))
	return {"kok": kok}


static func _kmat() -> StandardMaterial3D:
	if _kaya_mat == null:
		_kaya_mat = StandardMaterial3D.new()
		_kaya_mat.vertex_color_use_as_albedo = true
		_kaya_mat.roughness = 1.0
		_kaya_mat.metallic_specular = 0.0
		_kaya_mat.diffuse_mode = BaseMaterial3D.DIFFUSE_TOON
		_kaya_mat.specular_mode = BaseMaterial3D.SPECULAR_DISABLED
	return _kaya_mat


## 0.7 sn (hasar anı): merkezden yukarı kama alevler + toprak parçaları; dış halka geç çöker; kavruk iz
static func _patla(at: Vector3, v: Dictionary, _gor: Dictionary) -> void:
	var Y := GM.yag(false)
	var uzak := O.kamera_uzak(at)
	var orta := uzak > 15.0
	var cok := uzak > 40.0
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at
	# kama bıçakları: ortada dik, çevrede dışa eğik; sırayla kırılarak çıkar
	var kamalar: Array = []
	var n := 7 if not cok else 4
	for i in n:
		var kp := Node3D.new()
		kok.add_child(kp)
		var a := i * TAU / float(n - 1) + randf_range(-0.25, 0.25)
		var r := 0.0 if i == 0 else randf_range(0.5, 1.3)
		kp.position = Vector3(cos(a) * r, 0.0, sin(a) * r)
		kp.rotation.y = randf() * TAU
		if i > 0:   # dışa eğim
			kp.rotate(Vector3(sin(a), 0, -cos(a)).normalized(), deg_to_rad(randf_range(8.0, 22.0)))
		var m := O.mi(v, "kama%d" % (2 if i == 0 else i % 2), Y, {"dalga": 0.08, "salinim": 0.25, "akis": 2.4, "isi": 1.0, "ton_kay": 0.15})
		kp.add_child(m)
		kp.scale = Vector3(1, 0.01, 1)
		kamalar.append([kp, m, i * 0.012 + (0.0 if i == 0 else 0.02), (1.25 if i == 0 else randf_range(0.7, 1.0))])
	var halka := O.mi(v, "halka", Y, {"dalga": 0.02, "salinim": 0.03, "akis": 2.0})
	halka.scale = Vector3(4.6, 0.01, 4.6)
	kok.add_child(halka)
	var isi: MeshInstance3D = null
	if not orta:
		isi = MeshInstance3D.new()
		var q := QuadMesh.new()
		q.size = Vector2(6.0, 9.0)
		isi.mesh = q
		isi.material_override = O.isi_mat()
		isi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		isi.position = Vector3(0, 4.5, 0)
		kok.add_child(isi)
	var l := O.isik(kok, 10.0, 24.0)
	if l:
		l.position = Vector3(0, 3.0, 0)
	O.surec(kok, 2.6, func(x: float):
		for e in kamalar:
			var kp: Node3D = e[0]
			var m: MeshInstance3D = e[1]
			var s := clampf((x - float(e[2])) / 0.13, 0.0, 1.0)
			var sy := 1.0 - pow(1.0 - s, 3.0) + 0.12 * sin(s * PI)   # sert kırılma, küçük aşma
			var dus := clampf((x - 0.45 - float(e[2])) / 0.7, 0.0, 1.0)   # tepe soğuyup çöker
			kp.scale = Vector3(float(e[3]) * (1.0 - 0.3 * dus), maxf(0.01, sy * (1.0 - 0.55 * dus)) * float(e[3]), float(e[3]) * (1.0 - 0.3 * dus))
			m.set_instance_shader_parameter("isi", 1.0 - 0.8 * dus)
			m.set_instance_shader_parameter("ton_kay", 0.3 * (1.0 - clampf(x / 0.2, 0.0, 1.0)))
			m.set_instance_shader_parameter("sonum", clampf((x - 0.7 - float(e[2])) / 0.55, 0.0, 1.0))
		# dış halka: patlamayla kalkar, kamalar söndükten sonra (1.5-2.4) çöker
		var hs := clampf((x - 0.05) / 0.2, 0.0, 1.0)
		var hc := clampf((x - 1.5) / 0.9, 0.0, 1.0)
		halka.scale = Vector3(4.6 + 0.4 * hs, maxf(0.01, 4.6 * hs * (1.0 - hc * 0.8)), 4.6 + 0.4 * hs)
		halka.set_instance_shader_parameter("isi", 1.0 - 0.7 * hc)
		halka.set_instance_shader_parameter("sonum", clampf((hc - 0.3) / 0.7, 0.0, 1.0))
		if isi:
			isi.set_instance_shader_parameter("guc", 1.3 * (1.0 - clampf(x / 1.2, 0.0, 1.0)))
		if l:
			l.light_energy = 10.0 * (1.0 - clampf(x / 1.4, 0.0, 1.0)))
	# toprak / kaya parçaları (eski yörüngeler: yatay 1.5-5, dikey 9-17 m/sn, yerçekimi 6.5)
	if not cok:
		for k in (14 if not orta else 7):
			var ky := MeshInstance3D.new()
			ky.mesh = (v["m"] as Dictionary).get("kaya%d" % (k % 4))
			ky.material_override = _kmat()
			ky.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			O.sahne().add_child(ky)
			ky.global_position = at
			ky.scale = Vector3.ONE * randf_range(0.8, 1.7)
			var ka := randf() * TAU
			var kv := Vector3(cos(ka) * randf_range(1.5, 5.0), randf_range(9.0, 17.0), sin(ka) * randf_range(1.5, 5.0))
			var kd := Vector3(randf_range(-4, 4), randf_range(-4, 4), randf_range(-4, 4))
			var bt := kv.y / 6.5
			var s0 := ky.scale
			O.surec(ky, bt + 0.5, func(s: float):
				var u := minf(s, bt)
				ky.global_position = at + Vector3(kv.x * u, kv.y * u - 3.25 * u * u, kv.z * u)
				ky.rotation = kd * u
				ky.scale = s0 * maxf(0.02, 1.0 - clampf((s - bt) / 0.5, 0.0, 1.0)))
	var kk := O.kor(40 if not orta else 16, 1.0, Vector3.UP, 30.0, 8.0, 20.0, true, true)
	(kk.process_material as ParticleProcessMaterial).gravity = Vector3(0, -7.0, 0)
	O.sahne().add_child(kk)
	kk.global_position = at + Vector3.UP * 0.5
	kk.get_tree().create_timer(1.6).timeout.connect(kk.queue_free)
	# kalan iz (yer izi sistemi + kendi kavruk dokusu)
	O.YI.ekle(at, 7.0, O.YI.RUZGAR, 0.8, Vector3.ZERO, 1.4)
	O.YI.ekle(at, 4.0, O.YI.YANIK, 14.0)
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = (v.get("t", {}) as Dictionary).get("yanik")
	dc.size = Vector3(9.5, 3.0, 9.5)
	dc.cull_mask = 0xFFFFF
	O.sahne().add_child(dc)
	dc.global_position = at + Vector3.UP * 0.6
	dc.rotation.y = randf() * TAU
	var tw := dc.create_tween()
	tw.tween_interval(randf_range(9.0, 13.0))
	tw.tween_property(dc, "modulate:a", 0.0, 3.0)
	tw.tween_callback(dc.queue_free)
	Sfx.play("earth", at, 0.8, 0.9)   # sert kırılma (patlama sesi eski patlama izinden)
