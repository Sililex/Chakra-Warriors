extends RefCounted
## Katon: Kibaku Enjin v2 (Katon rehberi kart 15): sınırı kapalı, içinde ardışık alev cepheleri dolaşan kafes.
## Oynanış eskisiyle birebir (katon_fx_b.katon_kibaku_enjin → katon_g8.kibaku_enjin): meşguliyet 0.9, hedef 22 m (yoksa 8 m önde zemin);
## 1.15 sn'de: patlama izi (4.2) + sarsıntı 2.4 + yarık bölgesi (9 m, 6 sn) + ekran flaşı 0.2 + sarsıntı 1.6; 6.5 m küre: hasar 2.6,
## savurma 22, kaldırma 8, ağır, yanma 3, duraksama 0.12, her isabete 0.6 sn sersemleme.
## Görsel: plan/blender/katon/v2/katon_kibaku_enjin.py → data/fx_katon_kibaku_enjin.bin. Patlayıcı kâğıtlar sekizgenin (yarıçap 6.5 = isabet
## alanı) köşe ve kenarlarına yapışır; 0.45'te köşelerden ince çizgiler, 0.85'te içe yatık alev perdesi (çeper; sabit kök, iç vuruşlar onu
## yeniden başlatmaz) ve ilk iç dalga; ikinci dalga tam vuruş anında (1.15) merkezde buluşur, sütun yükselir; sonra çeper üstten aşağı açılır.
## Alev dışarı taşmaz: perde ve diller içe yatık.

const ID := "katon_kibaku_enjin"
const BOYA := {
	"kose": [Vector3(0.2, 0.01, 0.035), Vector3(1.5, 0.18, 0.02), Vector3(2.7, 1, 0.04), Vector3(5, 3.8, 1), {"sik": Vector2(0.7, 3), "kontrast": 0.9, "yirt": 0.2, "kontur": 0.06}],
	"ic": [Vector3(0.17, 0.008, 0.035), Vector3(1.35, 0.14, 0.018), Vector3(2.6, 0.92, 0.04), Vector3(4.8, 3.6, 0.9), {"sik": Vector2(2.2, 5), "kontrast": 1.8, "yirt": 0.66, "delik": 0.1, "kontur": 0.14}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const RAD := 6.5
static var _kagit: StandardMaterial3D = null


static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	pj.busy(c, 0.9)
	var tt = pj.tg(c, t, 22.0)
	var at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 8.0)
	var kok := Node3D.new()   # çeperin sabit kökü
	var __kokw = O.zb(kok)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	O.sahne().add_child(kok)
	kok.global_position = at
	kok.rotation.y = randf() * TAU
	var kg: MultiMeshInstance3D = null
	var __kgw = O.zb(kg)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	if not v.is_empty():
		kg = _etiketler(pj, c, v, at, kok)
		__kgw = O.zb(kg)
		_cizgiler(pj, v, kok)
		_ceper(pj, v, kok)
	pj.after(1.15, func():
		var c_l0: Node3D = __cw.get_ref()
		var kg_l0: MultiMeshInstance3D = __kgw.get_ref()
		var kok_l0 = __kokw.get_ref()
		if is_instance_valid(kg_l0):
			kg_l0.queue_free()
		if not v.is_empty():
			_patla(v, at, kok_l0)
		# --- oynanış (p_katon_kibaku_enjin'den birebir: patlama + kil patlaması + yarık + flaş)
		var FB = LazyFx.g("KatonFXB")
		FB._blast_marks(at + Vector3.UP * 1.2, 4.2)
		if Game.world:
			Game.world.env.add_shake(0.6 * 4.0)
		FB._crack_zone(at, 9.0, 6.0)
		if Game.world:
			Game.world.env.screen_flash(0.2)
		pj.shake(1.6)
		for h in pj.hit(c_l0, at + Vector3.UP, 6.5, pj.inf(c_l0, ID, 2.6, {"knock": 22.0, "launch": 8.0, "kind": "heavy", "element": "katon", "burn": 3.0, "hitstop": 0.12})):
			pj.st(h, "stun", 0.6)
		Sfx.play("boom", at, 0.6))
	Sfx.play("whoosh", c.global_position, 1.2)
	# çeper kökü: açılış bitince silinir
	pj.free_after(2.6, kok)


static func _kose(i: int) -> Vector3:
	var a := (i + 1.0) / 8.0 * TAU
	return Vector3(cos(a), 0, sin(a)) * RAD


## Kâğıtlar: elden kavisle uçup sekizgenin 8 köşesine ve her kenara ikişer yapışır (0.76 sn, sırayla)
static func _etiketler(pj, c: Node3D, v: Dictionary, at: Vector3, kok: Node3D) -> MultiMeshInstance3D:
	if _kagit == null:
		_kagit = StandardMaterial3D.new()
		_kagit.vertex_color_use_as_albedo = true
		_kagit.roughness = 1.0
		_kagit.cull_mode = BaseMaterial3D.CULL_DISABLED
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = (v["m"] as Dictionary).get("etiket")
	var yol: Array = []
	var el: Vector3 = pj.hand_pos(c, true) - at
	var b0 := kok.global_basis
	for i in 8:
		var k0 := _kose(i)
		var k1 := _kose((i + 1) % 8)
		for j in 3:
			var lp: Vector3 = b0 * k0.lerp(k1, j / 3.0)
			var son: Vector3 = Game.jutsu_floor_at(at + lp) - at + Vector3.UP * 0.03
			var yon := atan2(-(b0 * (k1 - k0)).x, -(b0 * (k1 - k0)).z)
			yol.append([son, (el + son) * 0.5 + Vector3(randf_range(-1.5, 1.5), randf_range(1.8, 3.0), randf_range(-1.5, 1.5)), yon, randf_range(-14.0, 14.0), yol.size() * 0.012])
	mm.instance_count = yol.size()
	var kg := MultiMeshInstance3D.new()
	kg.multimesh = mm
	kg.material_override = _kagit
	kg.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	kg.custom_aabb = AABB(Vector3(-9, -3, -9), Vector3(18, 12, 18)).merge(AABB(el - Vector3.ONE, Vector3.ONE * 2.0))
	pj.scene_add(kg, at)
	var ser := func(s: float) -> void:
		for i in yol.size():
			var y: Array = yol[i]
			var u := clampf((s - float(y[4])) / 0.42, 0.0, 1.0)
			# kâğıt yere yatık modellendi (Godot X-Z düzlemi); havada döner, inince kenar boyunca yatar
			var b := Basis(Vector3.UP, float(y[2])) * Basis(Vector3.RIGHT, float(y[3]) * (1.0 - u))
			mm.set_instance_transform(i, Transform3D(b, el.lerp(y[1], u).lerp((y[1] as Vector3).lerp(y[0], u), u)))
	ser.call(0.0)
	kg.create_tween().tween_method(ser, 0.0, 0.76, 0.76)
	return kg


## 0.45 sn: sınır önce köşelerden ince alev çizgileriyle kurulur; köşeler sonuna dek daha parlak kalır
static func _cizgiler(pj, v: Dictionary, kok: Node3D) -> void:
	var __kokw = O.zb(kok)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	pj.after(0.45, func():
		var kok_l0: Node3D = __kokw.get_ref()
		if not is_instance_valid(kok_l0):
			return
		var F := _boya("kose")
		var uzak := O.kamera_uzak(kok_l0.global_position)
		for i in 8:
			var k := O.mi(v, "kose", F, {"akis": 4.0, "salinim": 0.04, "dalga": 0.01, "ton_kay": 0.2})
			kok_l0.add_child(k)
			var p := _kose(i)
			k.position = p
			var g := Game.jutsu_floor_at(kok_l0.global_position + kok_l0.global_basis * p)
			k.global_position = g
			k.scale = Vector3(1, 0.02, 1)
			var gec := i * 0.02
			O.surec(k, 2.1, func(x: float):
				var u := clampf((x - gec) / 0.15, 0.0, 1.0)
				var ks := clampf((x - 1.05) / 0.45, 0.0, 1.0)   # üstten aşağı açılır
				k.scale = Vector3(0.6, maxf(0.02, 0.72 * u * u * (3.0 - 2.0 * u) * (1.0 - ks * ks)), 0.6)
				# köşeler kısa süre daha parlak: her iç dalgada (0.4, 0.7) parlar, açılışın sonunda söner
				var par := -0.08 + 0.30 * maxf(exp(-pow((x - 0.4) * 9.0, 2.0)), exp(-pow((x - 0.7) * 9.0, 2.0)))
				k.set_instance_shader_parameter("ton_kay", par)
				k.set_instance_shader_parameter("sonum", clampf((x - 1.2) / 0.35, 0.0, 1.0)))
		if uzak < 40.0:
			Sfx.play("fire", kok_l0.global_position, 1.6, 0.35))


## 0.85 sn: içe yatık alev perdesi (sekiz kenar, sırayla) + ilk iç dalga; çeper sabit kalır, üstten aşağı açılarak söner (1.25-1.85)
static func _ceper(pj, v: Dictionary, kok: Node3D) -> void:
	var __kokw = O.zb(kok)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	pj.after(0.85, func():
		var kok_l0: Node3D = __kokw.get_ref()
		if not is_instance_valid(kok_l0):
			return
		var F := _boya("ic")
		var uzak := O.kamera_uzak(kok_l0.global_position)
		var l := O.isik(kok_l0, 3.0, 14.0)
		if l:
			l.position = Vector3.UP * 2.0
		for i in 8:
			if uzak > 45.0 and i % 2 == 1:
				continue
			var a := (i + 0.5) / 8.0 * TAU
			var dw := O.mi(v, "duvar", F, {"akis": 3.0, "salinim": 0.2, "dalga": 0.06})
			kok_l0.add_child(dw)
			var orta := Vector3(cos(a), 0, sin(a)) * RAD * cos(PI / 8.0)
			dw.position = orta
			dw.global_position.y = Game.jutsu_floor_at(kok_l0.global_position + kok_l0.global_basis * orta).y
			# yerel -Z içe (merkeze) baksın, X kenar boyunca
			dw.basis = Basis.looking_at(-orta.normalized(), Vector3.UP)
			dw.scale = Vector3(1, 0.02, 1)
			var gec := i * 0.03   # eski dış halka sırası (k × 0.03)
			O.surec(dw, 1.05, func(x: float):
				var u := clampf((x - gec) / 0.18, 0.0, 1.0)
				dw.scale = Vector3(1.0, maxf(0.02, 1.0 - pow(1.0 - u, 3.0)), 1.0)
				dw.set_instance_shader_parameter("isi", 1.0 - 0.4 * clampf((x - 0.4) / 0.5, 0.0, 1.0))
				dw.set_instance_shader_parameter("sonum", clampf((x - 0.4) / 0.6, 0.0, 1.0)))
		_dalga(v, kok_l0, 0.0, RAD * 0.92, RAD * 0.45, 0.2, 0.32)
		_dalga(v, kok_l0, 0.1, RAD * 0.92, 0.05, 0.2, 0.3)   # ikinci dalga tam vuruş anında (1.15) merkezde buluşur
		if l:
			O.surec(l, 1.0, func(x: float): l.light_energy = 3.0 + 6.0 * exp(-pow((x - 0.3) * 6.0, 2.0)) - 2.5 * clampf((x - 0.5) / 0.5, 0.0, 1.0)))


## İç alev cephesi: gec sonra başlar, sure içinde r0'dan r1'e daralır, sonra kısa sönme
static func _dalga(v: Dictionary, kok: Node3D, gec: float, r0: float, r1: float, sure: float, son: float) -> void:
	var w := O.mi(v, "dalga", _boya("ic"), {"akis": 4.0, "salinim": 0.1, "dalga": 0.04})
	kok.add_child(w)
	w.position.y = Game.jutsu_floor_at(kok.global_position).y - kok.global_position.y + 0.05
	w.scale = Vector3.ONE * 0.01
	w.visible = false
	O.surec(w, gec + sure + son, func(x: float):
		if x < gec:
			return
		w.visible = true
		var u := clampf((x - gec) / sure, 0.0, 1.0)
		var r := lerpf(r0, r1, u * u)
		w.scale = Vector3(r, 1.6 + 2.0 * u, r)   # daraldıkça yükselir
		w.rotation.y += 0.8 / 60.0
		w.set_instance_shader_parameter("ton_kay", 0.15 * u)
		w.set_instance_shader_parameter("sonum", clampf((x - gec - sure) / son, 0.0, 1.0)))


## 1.15 sn (vuruş): dalgalar merkezde buluşur → sütun; kâğıtlar yanar; içe dönük közler, kendi sekizgen yanığı
static func _patla(v: Dictionary, at: Vector3, kok: Node3D) -> void:
	var F := _boya("kose")
	var uzak := O.kamera_uzak(at)
	var s := O.mi(v, "sutun", F, {"akis": 5.0, "salinim": 0.25, "dalga": 0.1, "ton_kay": 0.35})
	O.sahne().add_child(s)
	s.global_position = at
	s.rotation.y = randf() * TAU
	O.surec(s, 0.95, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.14, 0.0, 1.0), 3.0)
		s.scale = Vector3(0.6 + 0.4 * u, maxf(0.02, u), 0.6 + 0.4 * u)
		s.rotation.y += 3.0 / 60.0
		s.set_instance_shader_parameter("ton_kay", 0.35 * (1.0 - clampf(x / 0.3, 0.0, 1.0)))
		s.set_instance_shader_parameter("kivir", 0.6 * clampf((x - 0.2) / 0.4, 0.0, 1.0))
		s.set_instance_shader_parameter("isi", 1.0 - 0.6 * clampf((x - 0.3) / 0.5, 0.0, 1.0))
		s.set_instance_shader_parameter("sonum", clampf((x - 0.45) / 0.5, 0.0, 1.0)))
	var l := O.isik(s, 10.0, 22.0)
	if l:
		l.position = Vector3.UP * 3.0
		O.surec(l, 0.9, func(x: float): l.light_energy = 10.0 * (1.0 - x / 0.9))
	if uzak < 60.0:
		var kr := O.kor(40 if uzak < 25.0 else 14, 1.2, Vector3.UP, 30.0, 6.0, 16.0, true)
		(kr.process_material as ParticleProcessMaterial).gravity = Vector3(0, -10.0, 0)
		O.sahne().add_child(kr)
		kr.global_position = at + Vector3.UP
		kr.get_tree().create_timer(1.6).timeout.connect(kr.queue_free)
	if uzak < 30.0:
		var isi := MeshInstance3D.new()
		var q := QuadMesh.new()
		q.size = Vector2(6, 8)
		isi.mesh = q
		isi.material_override = O.isi_mat()
		isi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		s.add_child(isi)
		isi.position = Vector3.UP * 3.0
	if WaterWaves.ground_on_water(at, RAD, "fire"):
		return
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = (v["t"] as Dictionary).get("yanik")
	dc.size = Vector3(RAD * 2.1, 4.0, RAD * 2.1)
	dc.cull_mask = 0xFFFFF
	O.sahne().add_child(dc)
	dc.global_position = at + Vector3.UP * 0.8
	dc.rotation.y = (kok.rotation.y if is_instance_valid(kok) else 0.0) + PI / 8.0   # dokudaki sekizgen köşeleri çeperle aynı
	var tw := dc.create_tween()
	tw.tween_interval(randf_range(9.0, 12.0))
	tw.tween_property(dc, "modulate:a", 0.0, 2.5)
	tw.tween_callback(dc.queue_free)
	O.YI.ekle(at, RAD, O.YI.YANIK, 12.0)
