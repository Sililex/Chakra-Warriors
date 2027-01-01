extends RefCounted
## Uzusenpūhi no Jutsu v2 (Katon rehberi kart 26): duran ateş perdesini yumruğun öne sürdüğü fırtına.
## Oynanış eskisiyle birebir (katon_g9.uzusenpuhi): meşguliyet 1.5, hedef menzili 16, perde 3.2 m önde (0.75 sn, her 0.2 sn perdedeki
## düşmana 0.2 hasar), 0.7 sn'de "cross" yumruğu: 0.8 sn boyunca cephe 3 → 17 m ilerler, her 0.2 sn koni bölgesi (yarım açı 24°,
## yükseklik 4) 0.5 hasar (knock 6, burn 3); sarsıntı 0.7. Görsel: plan/blender/katon/v2/uzusenpuhi_no_jutsu.py → data/fx_uzusenpuhi_no_jutsu.bin.
## Perdenin iki yarısı yumrukta dış kenarlarından öne döner (çukur açılır, kenarlar öne kıvrılır); arkasından iki kılavuz kenarlı
## geniş koni cepheyle birlikte ilerler; uçta sarmal şeritler çözülüp yere yatar, yönlü kavruk iz kalır.

const ID := "uzusenpuhi_no_jutsu"
const BOYA := {
	"perde": [Vector3(0.2, 0.01, 0.035), Vector3(1.5, 0.17, 0.02), Vector3(2.7, 1, 0.04), Vector3(5.5, 4.4, 1.3), {"sik": Vector2(1.4, 4), "kontrast": 1.8, "yirt": 0.5, "delik": 0.05, "kontur": 0.13}],
	"firtina": [Vector3(0.17, 0.008, 0.035), Vector3(1.2, 0.12, 0.018), Vector3(2.4, 0.75, 0.04), Vector3(4.6, 3.2, 0.7), {"sik": Vector2(1, 7), "kontrast": 2.0, "yirt": 0.62, "delik": 0.16, "kontur": 0.13}],
	"hava": [Vector3(0.2, 0.27, 0.3), Vector3(0.46, 0.58, 0.62), Vector3(0.85, 0.98, 1), Vector3(1.5, 1.6, 1.6), {"sik": Vector2(0.6, 9), "kontrast": 1.1, "yirt": 0.6, "delik": 0.26, "kontur": 0.04}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
## yumruğun hava darbesi: gri-beyaz
const HAVA := ["FFFFFF", "F2F6F8", "D3DCE2", "D3DCE2", "9AA6AF", "75818B"]


static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	# --- oynanış (eski kayıttan birebir)
	pj.busy(c, 1.5)
	var tt = pj.tg(c, t, 16.0)
	var d = pj._face(c, tt)
	d.y = 0.0
	d = d.normalized()
	var wc: Vector3 = pj.gp(c.global_position + d * 3.2)
	var cw = weakref(c)
	pj._yama_seal(c)
	Sfx.play("fire", c.global_position, 0.9)
	var perde := _perde(v, wc, d)
	# --- oynanış (eski kayıttan birebir)
	pj.every(0.75, 0.04, func(i, _k):
		var cc = cw.get_ref()
		if cc != null and pj.live(cc) and i % 5 == 0:
			for e in pj.enemies_near(cc, wc, 3.6):
				var w: Vector3 = e.global_position - wc
				if absf(w.dot(d)) < 1.1:
					e.take_hit(pj.inf(cc, ID, 0.2, {"knock": 2.0, "kind": "light", "element": "katon", "burn": 2.0})), Callable())
	pj.after(0.7, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			if is_instance_valid(perde):
				_perde_son(perde)
			return
		pj.anim(cc, "cross", 1.8)
		var from = cc.global_position + Vector3.UP * 1.1 + d * 0.8
		_basinc(v, from, d)
		_ac(perde)
		_firtina(v, wc, d)
		Sfx.play("wind", from, 0.7)
		Sfx.play("fire", wc, 0.5)
		pj.shake(0.7)
		pj.every(0.8, 0.05, func(i, k):
			var front = 3.0 + k * 14.0
			var c2 = cw.get_ref()
			if c2 != null and pj.live(c2) and i % 4 == 1:
				Combat.hit_zone(c2, wc - d * 0.5, d, front + 2.0, 24.0, 4.0, pj.inf(c2, ID, 0.5, {"knock": 6.0, "kind": "heavy", "element": "katon", "burn": 3.0, "hitstop": 0.02})),
			func(): _iz(v, pj.gp(wc + d * 8.0), d)))


## Perde: iki yarı (sağ + ayna sol), her biri dış kenarındaki dönme noktasına bağlı; yerden 0.33 sn'de kalkar
static func _perde(v: Dictionary, wc: Vector3, d: Vector3) -> Node3D:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = wc
	kok.look_at(wc + d, Vector3.UP)
	var F := _boya("perde")
	for s in [1.0, -1.0]:
		var pv := Node3D.new()
		pv.name = "pv%d" % (0 if s > 0 else 1)
		pv.position = Vector3(s * 3.7, 0, 0)
		kok.add_child(pv)
		var y := O.mi(v, "perde_yari", F, {"dalga": 0.06, "salinim": 0.14, "akis": 2.6})
		y.name = "y"
		y.position = Vector3(-s * 3.7, 0, 0)
		y.scale = Vector3(s, 0.05, 1.0)
		pv.add_child(y)
	var l := O.isik(kok, 5.0, 12.0)
	if l:
		l.name = "l"
		l.position = Vector3(0, 1.5, 0)
	var wr: WeakRef = weakref(kok)   # yapan yumruktan önce düşerse perde yine söner
	kok.get_tree().create_timer(1.4).timeout.connect(func():
		var n = wr.get_ref()
		if n:
			n.queue_free())
	var tw := kok.create_tween()
	tw.tween_method(func(x: float):
		var e := 1.0 - pow(1.0 - x, 2.0)
		for s in 2:
			var y: Node3D = kok.get_node_or_null("pv%d/y" % s)
			if y:
				y.scale.y = 0.05 + 0.95 * e, 0.0, 1.0, 0.33)
	if O.kamera_uzak(wc) < 40.0:
		var kr := O.kor(8, 2.0, Vector3.UP, 20.0, 1.5, 3.5)
		kok.add_child(kr)
		kr.position = Vector3(0, 1.0, 0)
	Sfx.play("fire", wc, 0.55, 0.55)   # perde uğultusu
	return kok


## Yumrukta: iki yarı dış kenarlarından öne döner (ortada çukur, kenarlar koni ağzına kıvrılır), 0.25 sn'de erir
static func _ac(kok: Node3D) -> void:
	if not is_instance_valid(kok):
		return
	O.surec(kok, 0.35, func(x: float):
		var u := clampf(x / 0.14, 0.0, 1.0)
		for s in 2:
			var pv: Node3D = kok.get_node_or_null("pv%d" % s)
			if pv == null:
				continue
			var sg := 1.0 if s == 0 else -1.0
			pv.rotation.y = -sg * deg_to_rad(62.0) * (1.0 - pow(1.0 - u, 3.0))
			var y: MeshInstance3D = pv.get_node_or_null("y")
			if y:
				y.set_instance_shader_parameter("kivir", 0.5 * u)
				y.set_instance_shader_parameter("ton_kay", 0.3 * (1.0 - u))
				y.set_instance_shader_parameter("sonum", clampf((x - 0.1) / 0.25, 0.0, 1.0))
		var l = kok.get_node_or_null("l")
		if l:
			l.light_energy = 5.0 * (1.0 - x / 0.35))


static func _perde_son(kok: Node3D) -> void:
	O.surec(kok, 0.3, func(x: float):
		for s in 2:
			var y: MeshInstance3D = kok.get_node_or_null("pv%d/y" % s)
			if y:
				y.set_instance_shader_parameter("sonum", x / 0.3))


## Yumruktaki keskin hava darbesi: ince halka + hız çizgileri, öne fırlar
static func _basinc(v: Dictionary, from: Vector3, d: Vector3) -> void:
	var b := O.mi(v, "basinc", _boya("hava"), {"dalga": 0.0, "salinim": 0.01, "akis": 8.0})
	O.sahne().add_child(b)
	b.global_position = from
	b.look_at(from + d, Vector3.UP)
	O.surec(b, 0.22, func(x: float):
		var u := x / 0.22
		b.global_position = from + d * 2.5 * u
		b.scale = Vector3(1.0 + 1.6 * u, 1.0 + 1.6 * u, 1.0 + 0.8 * u)
		b.set_instance_shader_parameter("sonum", clampf((u - 0.45) / 0.55, 0.0, 1.0)))


## Fırtına konisi: cephe 0.8 sn'de 3 → 17 m (eski oynanış cephesiyle aynı), sonra uçlar kıvrılıp söner; uçta çözülen şeritler
static func _firtina(v: Dictionary, wc: Vector3, d: Vector3) -> void:
	var uzak := O.kamera_uzak(wc + d * 8.0)
	var F := _boya("perde")
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = wc - d * 0.5
	kok.look_at(kok.global_position + d, Vector3.UP)
	var f := O.mi(v, "firtina", _boya("firtina"), {"dalga": 0.12, "salinim": 0.3, "akis": 4.2, "ton_kay": 0.15})
	kok.add_child(f)
	var sr: MeshInstance3D = null
	if uzak < 45.0:
		sr = O.mi(v, "serit", _boya("firtina"), {"dalga": 0.04, "salinim": 0.2, "akis": 3.0})
		kok.add_child(sr)
		sr.visible = false
	var isi: MeshInstance3D = null
	if uzak < 20.0:
		isi = MeshInstance3D.new()
		var q := QuadMesh.new()
		q.size = Vector2(1, 1)
		isi.mesh = q
		isi.material_override = O.isi_mat()
		kok.add_child(isi)
	var l := O.isik(kok, 8.0, 22.0)
	var kr: GPUParticles3D = null
	if uzak < 45.0:
		kr = O.kor(30 if uzak < 15.0 else 12, 1.5, Vector3(0, 0.15, -1), 14.0, 10.0, 22.0)
		kok.add_child(kr)
	O.surec(kok, 1.25, func(x: float):
		var k := clampf(x / 0.8, 0.0, 1.0)
		var front := 3.0 + k * 14.0
		var s := (front + 2.0) / 17.5
		f.scale = Vector3(s, 0.55 + 0.45 * minf(1.0, s), s)
		var son := clampf((x - 0.8) / 0.45, 0.0, 1.0)
		f.set_instance_shader_parameter("kivir", 0.8 * son)
		f.set_instance_shader_parameter("isi", 1.0 - 0.6 * son)
		f.set_instance_shader_parameter("sonum", son * son)
		if sr:
			sr.visible = x > 0.45
			sr.position = Vector3(0, 0, -(front - 1.0))
			var w := clampf((x - 0.45) / 0.8, 0.0, 1.0)
			sr.scale = Vector3(1.0 + 0.6 * w, maxf(0.05, 1.0 - 0.9 * w), 1.0 + 0.4 * w)   # çözülüp yere yatar
			sr.set_instance_shader_parameter("sonum", clampf((x - 0.85) / 0.4, 0.0, 1.0))
		if kr:
			kr.position = Vector3(0, 1.5, -front * 0.6)
			if x > 0.8:
				kr.emitting = false
		if isi:
			isi.position = Vector3(0, 2.0, -front * 0.5)
			isi.scale = Vector3.ONE * (4.0 + front * 0.4)
			isi.set_instance_shader_parameter("guc", 1.2 * (1.0 - son))
		if l:
			l.position = Vector3(0, 2.0, -front * 0.55)
			l.light_energy = 8.0 * (1.0 - son))
	# yer: önden geçen cephe çimi yatırır, suda buhar
	for i in 4:
		var p := wc + d * (3.0 + i * 4.0)
		var wl := WaterWaves.surface_at(p, 3.0)
		if not is_nan(wl):
			WaterWaves.react(Vector3(p.x, wl, p.z), 2.0, "fire")
		else:
			O.YI.ekle(Game.jutsu_floor_at(p), 3.5 + i, O.YI.RUZGAR, 0.9, d, 1.0)


## Bitiş: koni yönünde yatık, kıvrık kavruk çizgiler (eski iz 8 x 18 m, 6 sn)
static func _iz(v: Dictionary, g: Vector3, d: Vector3) -> void:
	if WaterWaves.ground_on_water(g, 9.0, "fire"):
		return
	O.YI.ekle(g, 7.0, O.YI.YANIK, 8.0)
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = (v["t"] as Dictionary).get("iz")
	dc.size = Vector3(8.0, 3.0, 18.0)
	dc.cull_mask = 0xFFFFF
	O.sahne().add_child(dc)
	dc.global_position = g + Vector3.UP * 0.5
	dc.rotation.y = atan2(-d.x, -d.z) + PI   # doku +z = uç: koni yönüne
	var tw := dc.create_tween()
	tw.tween_interval(4.0)
	tw.tween_property(dc, "modulate:a", 0.0, 2.0)
	tw.tween_callback(dc.queue_free)
