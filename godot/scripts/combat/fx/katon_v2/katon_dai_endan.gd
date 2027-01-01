extends RefCounted
## Katon: Dai Endan v2 (Katon rehberi kart 02, 2026-12-22): iki yağ kolunun tek, ağır ve alçak alev seline dönüşmesi.
## Oynanış eskisiyle birebir (katon_g1.dai_endan): meşguliyet 1.3, göl yeri önde 12 m, 0.55 sn'de "push" hareketi + Combat.hit_zone
## (20 m, 22° yarım açı, 3.5 yükseklik, hasar 1.6, itme 10, yanma 4), 5 sn boyunca 0.5 sn'de bir 4.5 m göl taraması (0.12, yanma 1), sarsıntı 0.8.
## Görsel: plan/blender/katon/v2/katon_dai_endan.py → data/fx_katon_dai_endan.bin.
##   0-0.15 omuz önünde iki kehribar kese ağırlaşır → 0.15 yağ yayları dökülür, yerde birleşir → 0.55 ateş yağ kolları boyunca yürür,
##   basık sel yerde ileri yürür (önü küt, kenar dilleri dışa devrilir, üstte koyu is) → sel söner (önce sarı damar, sonra koyu kenar),
##   göl 5 sn yanar; her 0.5 sn'lik göl taraması gölde bir parlama dalgası olarak görünür. Sıcak sınır = hasar sınırı (22°, 4.5 m).

const ID := "katon_dai_endan"
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const BOYA := {
	"govde": [Vector3(0.20, 0.010, 0.035), Vector3(1.5, 0.17, 0.02), Vector3(2.7, 1.0, 0.04), Vector3(5.5, 4.4, 1.3), {"sik": Vector2(5.0, 9.0), "kontrast": 1.5, "yirt": 0.75}],
	"yag": [Vector3(0.13, 0.030, 0.012), Vector3(0.72, 0.17, 0.018), Vector3(1.9, 0.72, 0.06), Vector3(4.2, 2.6, 0.45), {"sik": Vector2(4.0, 5.0), "kontrast": 0.9, "yirt": 0.25, "damar": 1.0}],
	"is": [Vector3(0.050, 0.030, 0.032), Vector3(0.115, 0.075, 0.070), Vector3(0.24, 0.15, 0.11), Vector3(0.50, 0.24, 0.10), {"sik": Vector2(5.0, 8.0), "kontrast": 1.0, "delik": 0.26, "kontur": 0.04}],
}
const KA := preload("res://scripts/combat/fx/katon_alev.gd")
## eski etkin zamanlama: breath Katonu → 0.7 sn hazırlık (zorlanan Gōkakyū hareketi yerine kendi 60 kare/sn klibi), 0.8 sn toparlanma
const PANIM := {"base": "breath", "bl": "k_katon_dai_endan", "pre": 0.7, "post": 0.8, "kendi": true}
const TAN22 := 0.40403
static var _m := {}
static var _firca := {}


## Bu tekniğin kendi boyası (kart paleti; şekiller kendi modelinden)
static func _boya(ad := "govde") -> ShaderMaterial:
	if _firca.has(ad):
		return _firca[ad]
	var b: Array = BOYA[ad]
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/stil5/firca.gdshader")
	for i in 4:
		m.set_shader_parameter(["koyu", "orta", "acik", "uc_renk"][i], b[i])
	for k in b[4]:
		m.set_shader_parameter(k, b[4][k])
	_firca[ad] = m
	return m


## Yürüyen alev: ortak bantlı alev + köşe alfası sırasıyla açılma (yuru: 0 hiç, 1 tamamı; doku sıkışmaz)
static func _mat(renk, parlak := 1.15) -> ShaderMaterial:
	var key := str(renk) + str(parlak)
	if _m.has(key):
		return _m[key]
	if not _m.has("_sh"):
		var sh := Shader.new()
		sh.code = Game.sh(O.ALEV_SH.replace("varying vec3 vc;", "varying vec3 vc;\nvarying float va;\ninstance uniform float yuru = 2.0;") \
			.replace("vc = COLOR.rgb;", "vc = COLOR.rgb;\n\tva = COLOR.a;") \
			.replace("float yirt = n3", "if (va > yuru + (n3(vec3(UV * 9.0, 1.0)) - 0.5) * 0.06) { discard; }\n\tfloat yirt = n3"))
		_m["_sh"] = sh
	var m := ShaderMaterial.new()
	m.shader = _m["_sh"]
	var r: Array = O.AILE.get(renk, O.AILE["F"]) if renk is String else renk
	for k in 6:
		m.set_shader_parameter("c%d" % k, Color(r[k]))
	m.set_shader_parameter("parlak", parlak)
	_m[key] = m
	return m


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 1.3)
	var d: Vector3 = pj.fwd(c, t)
	var pool_at: Vector3 = pj.gp(c.global_position + d * 12.0)
	var uzak := O.kamera_uzak(c.global_position)
	var kol := _kollar(pj, c, v, d, uzak)
	Sfx.play("water", c.global_position, 0.7)
	pj.after(0.15, func():
		var c_l0: Node3D = __cw.get_ref()
		if pj.live(c_l0):
			Sfx.play("water", c_l0.global_position, 0.55, 0.8))   # çift sıvı darbesi: yağ dökülür
	pj.after(0.55, func():
		var c_l1: Node3D = __cw.get_ref()
		if not pj.live(c_l1):
			for k in kol:
				if is_instance_valid(k):
					k.queue_free()
			return
		pj.anim(c_l1, "push", 1.2)
		_tutus(pj, c_l1, v, d, kol, uzak)
		# --- oynanış (eski kayıttan birebir)
		Combat.hit_zone(c_l1, c_l1.global_position, d, 20.0, 22.0, 3.5, pj.inf(c_l1, ID, 1.6, {"knock": 10.0, "kind": "heavy", "element": "katon", "burn": 4.0}))
		var gol := _gol(pj, v, pool_at, uzak)
		pj.every(5.0, 0.5, func(_i, _k):
			var c_l2: Node3D = __cw.get_ref()
			for e in pj.enemies_near(c_l2, pool_at, 4.5):
				if is_instance_valid(e) and not e.is_dead():
					e.take_hit(pj.inf(c_l2, ID, 0.12, {"element": "katon", "burn": 1.0, "knock": 0.0, "kind": "light"}))
			_nabiz(gol), Callable())
		pj.shake(0.8)
		Sfx.play("fire", c_l1.global_position, 0.6))


## Omuz önündeki iki kese (0-0.15 sn ağırlaşır) ve dökülen iki yağ yayı (0.15-0.45 sn uca doğru açılır); dönen: [kök_sağ, kök_sol]
static func _kollar(pj, c: Node3D, v: Dictionary, d: Vector3, uzak: float) -> Array:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var sag := d.cross(Vector3.UP).normalized()
	var Y := _boya("yag")
	var out := []
	for taraf in [1.0, -1.0]:
		var kok := Node3D.new()
		O.sahne().add_child(kok)
		var omuz: Vector3 = KA.agiz(pj, c) + Vector3.DOWN * 0.24 - d * 0.1 + sag * taraf * 0.24
		kok.global_position = omuz + d * 0.22
		kok.look_at(kok.global_position + d, Vector3.UP)
		var ks := O.mi(v, "kese", Y, {"dalga": 0.03, "salinim": 0.02, "akis": 1.2})
		kok.add_child(ks)
		ks.scale = Vector3.ONE * 0.05
		var yer := Game.terrain_height(omuz.x + d.x * 3.6, omuz.z + d.z * 3.6)
		var yay := O.mi(v, "yay", Y, {"dalga": 0.04, "salinim": 0.03, "akis": 3.4, "yuru": 0.0})
		yay.name = "yay"
		kok.add_child(yay)
		yay.scale = Vector3(taraf, clampf((kok.global_position.y - yer) / 1.45, 0.5, 2.5), 1.0)
		out.append(kok)
		O.surec(kok, 1.0, func(x: float):
			var c_l0: Node3D = __cw.get_ref()
			if not pj.live(c_l0):
				return
			# kese: 0.15 sn'de dolar (altı sarkar), yay dökülürken boşalır
			var dol := clampf(x / 0.15, 0.0, 1.0)
			var bos := clampf((x - 0.2) / 0.3, 0.0, 1.0)
			ks.scale = Vector3(1.0, 1.0 + 0.25 * dol, 1.0) * maxf(0.05, (0.3 + 0.7 * dol * dol) * (1.0 - 0.75 * bos))
			ks.set_instance_shader_parameter("sonum", clampf((x - 0.5) / 0.15, 0.0, 1.0))
			# yay: 0.15'ten 0.45'e kökten uca akar, ateşe kadar yerinde, ateş geçince kararıp kopar
			var a := clampf((x - 0.15) / 0.3, 0.0, 1.0)
			yay.set_instance_shader_parameter("yuru", 1.0 - (1.0 - a) * (1.0 - a))
			yay.set_instance_shader_parameter("isi", 1.0 - 0.6 * clampf((x - 0.62) / 0.2, 0.0, 1.0))
			yay.set_instance_shader_parameter("sonum", clampf((x - 0.72) / 0.28, 0.0, 1.0)))
		if uzak < 30.0:   # yaydan kopan ağır damlalar
			for k in 3:
				pj.after(0.22 + k * 0.08, func():
					if not is_instance_valid(kok):
						return
					var dm := O.mi(v, "damla", Y, {"dalga": 0.0, "salinim": 0.01})
					O.sahne().add_child(dm)
					var p0: Vector3 = kok.global_position + d * randf_range(0.8, 2.2) + Vector3.DOWN * randf_range(0.0, 0.4)
					var hiz: Vector3 = d * randf_range(2.0, 3.5) + sag * taraf * randf_range(-0.6, 0.2) + Vector3.UP * randf_range(0.5, 1.5)
					var st := {"p": p0, "v": hiz}
					dm.global_position = p0
					O.surec(dm, 0.6, func(x: float):
						var vv: Vector3 = st["v"] + Vector3(0, -14.0, 0) / 60.0
						var pp: Vector3 = st["p"] + vv / 60.0
						var gy := Game.terrain_height(pp.x, pp.z)
						if pp.y < gy:
							pp.y = gy
							vv = vv * 0.3
						st["v"] = vv
						st["p"] = pp
						dm.global_position = pp
						if vv.length() > 0.5:
							dm.look_at(pp - vv, Vector3.UP if absf(vv.normalized().y) < 0.95 else Vector3.RIGHT)
						dm.set_instance_shader_parameter("sonum", clampf((x - 0.4) / 0.2, 0.0, 1.0))))
	return out


## 0.55 sn: ateş yağ kolları boyunca yürür → yerde basık sel ileri yürür (0.3 sn'de 20 m) → kenar dilleri dışa devrilir, üstte is kalır → söner
static func _tutus(pj, c: Node3D, v: Dictionary, d: Vector3, kol: Array, uzak: float) -> void:
	var F := _boya()
	for kok in kol:   # yağ kolunu saran ateş: aynı yay biçimi, biraz kalın, kökten uca 0.12 sn'de
		if not is_instance_valid(kok):
			continue
		var yay: MeshInstance3D = kok.get_node_or_null("yay")
		if yay == null:
			continue
		var at := O.mi(v, "yay", F, {"dalga": 0.06, "salinim": 0.08, "akis": 4.5, "yuru": 0.0, "ton_kay": 0.2})
		kok.add_child(at)
		at.scale = yay.scale * Vector3(1.45, 1.0, 1.0)
		O.surec(at, 0.9, func(x: float):
			at.set_instance_shader_parameter("yuru", clampf(x / 0.12, 0.0, 1.0))
			at.set_instance_shader_parameter("isi", 1.0 - 0.7 * clampf((x - 0.3) / 0.4, 0.0, 1.0))
			at.set_instance_shader_parameter("sonum", clampf((x - 0.45) / 0.45, 0.0, 1.0)))
		var tw := (kok as Node).create_tween()
		tw.tween_interval(1.0)
		tw.tween_callback(kok.queue_free)
	# sel: yapanın ayağından başlar, yere oturur, uç yere göre eğilir
	var g0: Vector3 = pj.gp(c.global_position)
	var g1: Vector3 = pj.gp(c.global_position + d * 20.0)
	var sel := Node3D.new()
	O.sahne().add_child(sel)
	sel.global_position = g0 + Vector3.UP * 0.02
	var ileri := (Vector3(g1.x, g0.y + clampf(g1.y - g0.y, -6.0, 6.0), g1.z) - g0)
	sel.look_at(sel.global_position + ileri.normalized(), Vector3.UP)
	var orta := uzak > 25.0
	var sm := O.mi(v, "sel", F, {"dalga": 0.08, "salinim": 0.12, "akis": 2.2, "yuru": 0.0, "isi": 1.0})
	sel.add_child(sm)
	var isler := []
	if uzak < 60.0:
		for k in (3 if orta else 6):
			var z := randf_range(4.0, 18.0)
			var is_ := O.mi(v, "is%d" % (k % 2), _boya("is"), {"dalga": 0.05, "salinim": 0.0, "akis": 0.8})
			sel.add_child(is_)
			is_.position = Vector3(randf_range(-0.3, 0.3) * z * TAN22, 1.0 + z * 0.05, -z)
			is_.scale = Vector3.ONE * 0.01
			isler.append([is_, z, randf_range(1.1, 1.9) * (0.7 + z * 0.03), randf_range(0.0, 0.3)])
	var l1 := O.isik(sel, 5.0, 14.0)
	if l1:
		l1.position = Vector3(0, 1.2, -5.0)
	var l2: OmniLight3D = O.isik(sel, 6.0, 18.0) if not orta else null
	if l2:
		l2.position = Vector3(0, 1.5, -14.0)
	var kr: GPUParticles3D = null
	if not orta:
		kr = O.kor(40, 0.5, Vector3(0, 1, 0), 35.0, 1.5, 5.0)
		(kr.process_material as ParticleProcessMaterial).emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
		(kr.process_material as ParticleProcessMaterial).emission_box_extents = Vector3(3.5, 0.3, 8.0)
		sel.add_child(kr)
		kr.position = Vector3(0, 0.6, -11.0)
	O.surec(sel, 2.6, func(x: float):
		# önü 0.05-0.35 sn arası 20 m yürür (ön kenar küt), sonra yerinde kaynar; 1.2'den sonra sogur (sarı damarlar önce), 1.7'den sonra erir
		var yu := clampf((x - 0.05) / 0.3, 0.0, 1.0)
		sm.set_instance_shader_parameter("yuru", 1.0 - pow(1.0 - yu, 1.6))
		sm.set_instance_shader_parameter("ton_kay", 0.25 * (1.0 - clampf(x / 0.5, 0.0, 1.0)))
		sm.set_instance_shader_parameter("isi", 1.0 - 0.75 * clampf((x - 1.2) / 0.6, 0.0, 1.0))
		sm.set_instance_shader_parameter("sonum", clampf((x - 1.7) / 0.9, 0.0, 1.0))
		for e in isler:   # is: alevin ardından yavaş yükselir, büyür, kesik kenarla erir
			var is_: MeshInstance3D = e[0]
			var u := clampf((x - 0.35 - float(e[3]) - float(e[1]) / 60.0) / 2.0, 0.0, 1.0)
			is_.scale = Vector3.ONE * (0.01 if u <= 0.0 else float(e[2]) * (0.45 + 0.7 * u))
			is_.position.y = 1.0 + float(e[1]) * 0.05 + 2.4 * u
			is_.set_instance_shader_parameter("sonum", clampf((u - 0.45) / 0.55, 0.0, 1.0))
		if kr and x > 1.6:
			kr.emitting = false
		if l1:
			l1.light_energy = 5.0 * (1.0 - clampf((x - 1.0) / 1.2, 0.0, 1.0))
		if l2:
			l2.light_energy = 6.0 * clampf(x / 0.3, 0.0, 1.0) * (1.0 - clampf((x - 1.0) / 1.2, 0.0, 1.0)))
	# selin yağlı is izi (yelpaze, 22°)
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = (v["t"] as Dictionary).get("yanik")
	dc.size = Vector3(20.0 * TAN22 * 2.0 + 1.5, 6.0, 20.0)
	dc.cull_mask = 0xFFFFF
	O.sahne().add_child(dc)
	dc.global_position = g0 + ileri * 0.5 + Vector3.UP * 0.5
	dc.look_at(dc.global_position + Vector3(d.x, 0.0, d.z), Vector3.UP)
	dc.modulate.a = 0.0
	var tw := dc.create_tween()
	tw.tween_property(dc, "modulate:a", 1.0, 0.5)
	tw.tween_interval(randf_range(8.0, 10.0))
	tw.tween_property(dc, "modulate:a", 0.0, 2.5)
	tw.tween_callback(dc.queue_free)
	# yere yakın çimen dışa yatar (çevre sistemi)
	for k in 3:
		O.YI.ekle(g0 + d * (5.0 + k * 6.0), 2.5 + k * 1.6, O.YI.RUZGAR, 1.2, d, 1.0)
	O.YI.ekle(g0 + d * 10.0, 7.0, O.YI.YANIK, 10.0)


## Yanan yağ gölü (5 sn, yarıçap 4.5 = tarama sınırı): suyun üstünde yanmaz (eski davranış). Dönen: göl düğümü ya da null
static func _gol(pj, v: Dictionary, at: Vector3, uzak: float) -> Node3D:
	if WaterWaves.ground_on_water(at, 1.0, "fire"):
		return null
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at + Vector3.UP * 0.03
	kok.rotation.y = randf() * TAU
	kok.scale = Vector3.ONE * 4.5
	var gm := O.mi(v, "gol", _boya("yag"), {"dalga": 0.012, "salinim": 0.02, "akis": 1.6, "yuru": 0.0})
	gm.name = "gm"
	kok.add_child(gm)
	var gu := O.mi(v, "gol_alev", _boya(), {"dalga": 0.015, "salinim": 0.05, "akis": 2.6, "yuru": 0.0})
	gu.name = "gu"
	kok.add_child(gu)
	var l := O.isik(kok, 3.0, 4.0)
	if l:
		l.position = Vector3(0, 0.3, 0)
	var a := AudioStreamPlayer3D.new()
	a.stream = Sfx._pick("fire")
	a.unit_size = 6.0
	a.pitch_scale = 0.6
	a.volume_db = linear_to_db(maxf(0.01, float(Game.settings.get("sfx", 1.0)) * 0.6))
	a.autoplay = true
	kok.add_child(a)
	var kr: GPUParticles3D = null
	if uzak < 35.0:
		kr = O.kor(18, 2.7, Vector3.UP, 25.0, 1.0, 3.0)
		kok.add_child(kr)
		kr.position = Vector3(0, 0.1, 0)
		kr.scale = Vector3.ONE / 4.5
	kok.set_meta("nabiz", 0.0)
	O.surec(kok, 5.9, func(x: float):
		# yağ önce kenara yayılır (0.3 sn), 5 sn yanar; sönerken önce sarı damarlar sogur, sonra koyu kenar erir
		var yay := clampf(x / 0.3, 0.0, 1.0)
		var nb: float = kok.get_meta("nabiz", 0.0)
		nb = maxf(0.0, nb - 1.0 / 60.0 / 0.25)
		kok.set_meta("nabiz", nb)
		var sogu := clampf((x - 4.6) / 0.6, 0.0, 1.0)
		gm.set_instance_shader_parameter("yuru", yay)
		gu.set_instance_shader_parameter("yuru", clampf((x - 0.1) / 0.35, 0.0, 1.0))
		gm.set_instance_shader_parameter("ton_kay", 0.25 * nb)
		gu.set_instance_shader_parameter("ton_kay", 0.3 * nb)
		gu.set_instance_shader_parameter("kivir", 0.05 * nb)
		gu.set_instance_shader_parameter("isi", 1.0 - 0.8 * sogu)
		gm.set_instance_shader_parameter("isi", 1.0 - 0.9 * sogu)
		gu.set_instance_shader_parameter("sonum", clampf((x - 4.9) / 0.6, 0.0, 1.0))
		gm.set_instance_shader_parameter("sonum", clampf((x - 5.2) / 0.7, 0.0, 1.0))
		if l:
			l.light_energy = (3.0 + 2.0 * nb) * (1.0 - sogu)
		if kr and x > 4.8:
			kr.emitting = false
		if x > 5.4:
			a.volume_db = lerpf(a.volume_db, -40.0, 0.1))
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = (v["t"] as Dictionary).get("gol_iz")
	dc.size = Vector3(10.0, 3.0, 10.0)
	dc.cull_mask = 0xFFFFF
	O.sahne().add_child(dc)
	dc.global_position = at + Vector3.UP * 0.5
	dc.rotation.y = randf() * TAU
	var tw := dc.create_tween()
	tw.tween_interval(randf_range(8.0, 10.0))
	tw.tween_property(dc, "modulate:a", 0.0, 2.5)
	tw.tween_callback(dc.queue_free)
	return kok


## Göl taraması (0.5 sn): gölde kısa parlama dalgası + üstünden kopan is öbeği (hasar anı görünür)
static func _nabiz(gol: Node3D) -> void:
	if gol == null or not is_instance_valid(gol):
		return
	gol.set_meta("nabiz", 1.0)
	if O.kamera_uzak(gol.global_position) > 45.0 or randf() < 0.4:
		return
	var v := O.yukle(ID)
	var is_ := O.mi(v, "is%d" % randi_range(0, 1), _boya("is"), {"dalga": 0.05, "salinim": 0.0, "akis": 0.8})
	O.sahne().add_child(is_)
	var p0: Vector3 = gol.global_position + Vector3(randf_range(-2.5, 2.5), 0.8, randf_range(-2.5, 2.5))
	var b := randf_range(0.8, 1.3)
	is_.global_position = p0
	O.surec(is_, 1.8, func(x: float):
		var u := x / 1.8
		is_.scale = Vector3.ONE * b * (0.4 + 0.8 * u)
		is_.global_position = p0 + Vector3.UP * 2.6 * u
		is_.set_instance_shader_parameter("sonum", clampf((u - 0.4) / 0.6, 0.0, 1.0)))
