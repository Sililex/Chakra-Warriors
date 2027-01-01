extends RefCounted
## Katon: Haisekishō v2 (Katon rehberi kart 06, 2026-12-22): kül perdesinin içinde geç tutuşan damarlar.
## Oynanış eskisiyle birebir (katon_g6.haisekisho): önde 6 m'deki 7 m içindeki düşmanlar 1.6 sn hedefini kaybeder; 1.5 sn sonra dişler çakar
## (çakma sesi), ağızdan 2.5 + k*1.8 m'deki 6 noktada 0.06 sn arayla patlama izi (1.1) + 2.6 m vuruş (0.45, itme 9, kaldırma 3), sarsıntı 0.8.
## Görsel: plan/blender/katon/v2/sarutobi_haisekisho.py → data/fx_sarutobi_haisekisho.bin. İki ayrı evre: önce ince kül şeridi → kül perdesi
## öne kabarır (altı yoğun, üstü parçalı), içinde yalnız donuk kızıl noktalar; 1.5 sn'de çakma → ateş damarları perdenin içinden çatallanarak
## yürür, her vuruş noktasında içten ateş cebi patlar; dış kabuk bir an koyu kalır, sonra kül yağar.

const ID := "sarutobi_haisekisho"
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const BOYA := {
	"kul": [Vector3(0.075, 0.055, 0.058), Vector3(0.25, 0.19, 0.165), Vector3(0.56, 0.44, 0.34), Vector3(0.80, 0.64, 0.48), {"sik": Vector2(2.2, 4.0), "kontrast": 1.15, "yirt": 0.62, "delik": 0.04, "kontur": 0.12}],
	"govde": [Vector3(0.035, 0.018, 0.022), Vector3(0.95, 0.09, 0.015), Vector3(2.7, 0.85, 0.04), Vector3(5.0, 3.6, 0.8), {"sik": Vector2(3.0, 5.0), "kontrast": 1.9, "yirt": 0.70, "damar": 0.8}],
}
const KA := preload("res://scripts/combat/fx/katon_alev.gd")
## eski etkin zamanlama: breath Katonu → 0.7 sn hazırlık (zorlanan Gōkakyū hareketi yerine kendi 60 kare/sn klibi), 0.9 sn sonrası
const PANIM := {"base": "breath", "bl": "k_sarutobi_haisekisho", "pre": 0.7, "post": 0.9, "kendi": true}
const NOKTA := ["C2452A", "B23A24", "8E2C1E", "6E2318", "4E1A14", "3A1410"]   # donuk kızıl köz noktaları (parlamaz)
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


## Yürüyen malzeme (köşe alfası sırasıyla açılır): kül perdesi öne kabarır, damarlar ağızdan yürür
static func _mat(renk, parlak := 1.0) -> ShaderMaterial:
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
	var r: Array = O.AILE.get(renk, O.AILE["K"]) if renk is String else renk
	for k in 6:
		m.set_shader_parameter("c%d" % k, Color(r[k]))
	m.set_shader_parameter("parlak", parlak)
	_m[key] = m
	return m


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var d = pj.fwd(c, t)
	var origin = Jutsu._mouth(c)
	var pts = []
	for k in 6:
		pts.append(origin + d * (2.5 + k * 1.8) + Vector3(randf_range(-1, 1), randf_range(-0.3, 0.6), randf_range(-1, 1)))
	var perde := _perde(pj, c, v, d, origin)
	# --- oynanış (eski kayıttan birebir)
	for e in pj.enemies_near(c, origin + d * 6.0, 7.0):
		if e.has_method("lose_target"):
			e.lose_target(1.6)
	Sfx.play("wind", origin, 0.6)
	var cw = weakref(c)   # gecikmeli geri çağrılar silinen düğümü doğrudan yakalamasın
	var pw = weakref(perde)
	pj.after(1.5, func():
		var c1 = cw.get_ref()
		Sfx.play("clink", c1.global_position if c1 != null else origin, 1.6)   # dişler çakar: kıvılcım
		var mo = KA.agiz(pj, c1) if pj.live(c1) else origin
		_tutus(v, pw.get_ref(), mo, d, c1)
		for i in pts.size():
			var p = pts[i]
			pj.after(i * 0.06, func():
				_cep(v, p, i)
				LazyFx.g("KatonFXB")._blast_marks(p, 1.1)
				var c2 = cw.get_ref()
				if c2 != null:
					pj.hit(c2, p, 2.6, pj.inf(c2, ID, 0.45, {"knock": 9.0, "launch": 3.0, "kind": "heavy"})))
		pj.shake(0.8))


## Kül evresi: ağızdan ince şerit (0-0.25 sn) → perde öne kabarır (0.2-0.9 sn) → yavaş kaynar, rüzgârla hafif kayar; içinde donuk kızıl noktalar
static func _perde(pj, c: Node3D, v: Dictionary, d: Vector3, origin: Vector3) -> Node3D:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	var yer := Game.terrain_height(origin.x, origin.z)
	kok.global_position = Vector3(origin.x, maxf(origin.y - 1.5, yer), origin.z)
	var dz := Vector3(d.x, 0.0, d.z).normalized() if Vector3(d.x, 0.0, d.z).length() > 0.05 else Vector3.FORWARD
	kok.look_at(kok.global_position + dz, Vector3.UP)
	var uzak := O.kamera_uzak(origin)
	var kul := O.mi(v, "kul", _boya("kul"), {"dalga": 0.08, "salinim": 0.04, "akis": 0.7, "yuru": 0.0, "isi": 1.0})
	kul.name = "kul"
	kok.add_child(kul)
	var nk: MeshInstance3D = null
	if uzak < 50.0:
		nk = O.mi(v, "noktalar", O.alev(NOKTA, 1.0), {"dalga": 0.0, "salinim": 0.02, "akis": 1.0})
		nk.name = "nk"
		nk.visible = false
		kok.add_child(nk)
	var sr := O.mi(v, "serit", _boya("kul"), {"dalga": 0.02, "salinim": 0.05, "akis": 2.0})
	O.sahne().add_child(sr)
	var kay := dz.cross(Vector3.UP).normalized() * randf_range(-0.25, 0.25)   # hafif yan rüzgâr
	var srw = weakref(sr)   # şerit 0.5 sn'de silinir, atan ölebilir: doğrudan yakalanmaz
	var cw = weakref(c)
	O.surec(kok, 3.6, func(x: float):
		# şerit: ağza bağlı, 0.25 sn'de 3 m'ye uzar, 0.45'te kopup perdeye karışır
		var srx = srw.get_ref()
		var cc = cw.get_ref()
		if srx != null:
			if x < 0.5 and pj.live(cc):
				var ag: Vector3 = KA.agiz(pj, cc)
				srx.global_position = ag
				srx.look_at(ag + d, Vector3.UP if absf(d.y) < 0.95 else Vector3.RIGHT)
				var u := clampf(x / 0.25, 0.0, 1.0)
				srx.scale = Vector3(1.0 + 1.5 * u, 1.0 + 1.5 * u, 0.3 + 2.8 * u)
				srx.set_instance_shader_parameter("sonum", clampf((x - 0.3) / 0.2, 0.0, 1.0))
			else:
				srx.queue_free()
		var yu := clampf((x - 0.15) / 0.75, 0.0, 1.0)
		kul.set_instance_shader_parameter("yuru", 1.0 - pow(1.0 - yu, 2.0))
		kul.scale = Vector3(0.75 + 0.25 * yu, 0.7 + 0.3 * yu, 1.0)
		kok.global_position += kay / 60.0
		if nk:
			nk.visible = x > 0.5 and x < 1.55
			nk.set_instance_shader_parameter("ton_kay", 0.15 * sin(x * 7.0)))
	return kok


## Tutuşma evresi (1.5 sn): ağız kıvılcımı → ateş damarları perdenin içinden çatallanarak yürür (0.4 sn); dış kabuk bir an koyulaşır,
## sonra perde erir ve hafif kül yağar
static func _tutus(v: Dictionary, perde: Node3D, mo: Vector3, d: Vector3, c) -> void:
	var k := O.kor(14, 0.04, d, 30.0, 4.0, 10.0, true, true)
	(k.process_material as ParticleProcessMaterial).gravity = Vector3.ZERO
	O.sahne().add_child(k)
	k.global_position = mo + d * 0.3
	k.get_tree().create_timer(0.8).timeout.connect(k.queue_free)
	if not is_instance_valid(perde):
		return
	var kul: MeshInstance3D = perde.get_node_or_null("kul")
	var dm := O.mi(v, "damar", _boya(), {"dalga": 0.02, "salinim": 0.04, "akis": 6.0, "yuru": 0.0, "ton_kay": 0.2})
	perde.add_child(dm)
	var uzak := O.kamera_uzak(perde.global_position)
	var yag: GPUParticles3D = null
	if uzak < 45.0:   # sonra hafif kül yağar
		yag = O.kor(40, 1.0, Vector3.DOWN, 40.0, 0.2, 0.8, false, false)
		var pm := yag.process_material as ParticleProcessMaterial
		pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
		pm.emission_box_extents = Vector3(3.0, 0.8, 6.0)
		pm.gravity = Vector3(0, -1.2, 0)
		pm.damping_min = 0.5
		pm.damping_max = 1.0
		var gr := Gradient.new()
		gr.colors = PackedColorArray([Color(0.62, 0.56, 0.52), Color(0.38, 0.34, 0.33)])
		var gt := GradientTexture1D.new()
		gt.gradient = gr
		pm.color_ramp = gt
		yag.lifetime = 1.6
		yag.emitting = false
		perde.add_child(yag)
		yag.position = Vector3(0, 3.0, -7.0)
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = (v["t"] as Dictionary).get("yanik")
	dc.size = Vector3(11.0, 4.0, 16.0)
	dc.cull_mask = 0xFFFFF
	O.sahne().add_child(dc)
	dc.global_position = perde.global_position + (-perde.global_basis.z) * 8.5 + Vector3.UP * 1.0
	dc.global_basis = Basis.looking_at(-perde.global_basis.z, Vector3.UP)
	dc.modulate.a = 0.0
	var tw := dc.create_tween()
	tw.tween_property(dc, "modulate:a", 1.0, 0.6)
	tw.tween_interval(8.0)
	tw.tween_property(dc, "modulate:a", 0.0, 2.0)
	tw.tween_callback(dc.queue_free)
	O.YI.ekle(perde.global_position + (-perde.global_basis.z) * 7.0, 8.0, O.YI.RUZGAR, 1.0, -perde.global_basis.z, 1.2)
	var kul_kutu := [kul]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	O.surec(dm, 1.6, func(x: float):
		var kul_can = VFX.canli(kul_kutu)
		var yu := clampf(x / 0.4, 0.0, 1.0)
		dm.set_instance_shader_parameter("yuru", yu)
		dm.set_instance_shader_parameter("isi", 1.0 - 0.7 * clampf((x - 0.5) / 0.5, 0.0, 1.0))
		dm.set_instance_shader_parameter("sonum", clampf((x - 0.7) / 0.6, 0.0, 1.0))
		if kul_can and is_instance_valid(kul_can):
			# dış kabuk: tutuşma yürürken koyulaşır (0-0.5), sonra erir (0.6-1.5)
			kul_can.set_instance_shader_parameter("isi", 1.0 - 0.9 * clampf(x / 0.15, 0.0, 1.0))
			kul_can.set_instance_shader_parameter("sonum", clampf((x - 0.6) / 0.9, 0.0, 1.0))
		if yag:
			yag.emitting = x > 0.55 and x < 1.3)


## Ateş cebi: vuruş noktasında (2.6 m) perdenin içinden patlar: ezilip açılan kızıl lob + dışa kıvrılan diller; çift sırada ışık
static func _cep(v: Dictionary, p: Vector3, i: int) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = p
	kok.rotation = Vector3(randf_range(-0.3, 0.3), randf() * TAU, randf_range(-0.3, 0.3))
	var cp := O.mi(v, "cep", _boya(), {"dalga": 0.08, "salinim": 0.12, "akis": 3.5, "ton_kay": 0.35})
	kok.add_child(cp)
	var l: OmniLight3D = O.isik(kok, 8.0, 16.0) if i % 2 == 0 else null
	var R := 2.6 * randf_range(0.85, 1.0)
	O.surec(kok, 0.8, func(x: float):
		var ac := 1.0 - pow(1.0 - clampf(x / 0.14, 0.0, 1.0), 3.0)
		var son := clampf((x - 0.25) / 0.55, 0.0, 1.0)
		cp.scale = Vector3.ONE * R * (0.2 + 0.8 * ac) * (1.0 + 0.15 * son)
		cp.set_instance_shader_parameter("ton_kay", 0.35 * (1.0 - clampf(x / 0.15, 0.0, 1.0)))
		cp.set_instance_shader_parameter("kivir", 0.4 * son)
		cp.set_instance_shader_parameter("isi", 1.0 - 0.7 * son)
		cp.set_instance_shader_parameter("sonum", son * son)
		if l:
			l.light_energy = 8.0 * (1.0 - clampf(x / 0.7, 0.0, 1.0)))
	if O.kamera_uzak(p) < 40.0:
		var kk := O.kor(18, 1.0, Vector3.UP, 90.0, 3.0, 10.0, true, true)
		O.sahne().add_child(kk)
		kk.global_position = p
		kk.get_tree().create_timer(1.3).timeout.connect(kk.queue_free)
