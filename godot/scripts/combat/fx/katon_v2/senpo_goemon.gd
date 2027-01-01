extends RefCounted
## Senpō: Goemon v2 (Katon rehberi kart 62): çağıranın yağı, Fukasaku'nun rüzgârı ve Shima'nın ateşi birleşir: köpüklü, kaynar yağ cephesi.
## Oynanış eskisiyle birebir (katon_g9.goemon): meşguliyet 1.6, omuzlarda iki yaşlı kurbağa (kendi sistemleri, çağrı dumanıyla gelir / gider),
## 0.5 sn'de 34 m / 24° koni 1.8 hasar (savurma 14, yanma 5), 16 m'de 7 m yanan zemin 5 sn ve içindekini yavaşlatan yağ gölü 5 sn; 1.8 sn'de kurbağalar gider.
## Görünüş: üç akım (yağ ortadan çağırandan, rüzgâr Fukasaku'dan, ateş Shima'dan) buluşma noktasına gerilir; önce kalın taban akışı
## yere serilir, üstüne yanal rüzgâr şeritleri, en son cephede sıcak sarı yarıklar açılır. İri kabarcıklar kısa halkayla çöker.
## Cephe 6 → 33 m ilerler, sonunda ön kıvrım yere serilir; arkasından beyaz buhar ve koyu is ayrı katmanlarda yükselir; yağ gölü kalır.
## Görsel: plan/blender/katon/v2/senpo_goemon.py → data/fx_senpo_goemon.bin (palet Y; gölgelendirici Gamayu Endan dosyasında).

const ID := "senpo_goemon"
const BOYA := {
	"ruzgar": [Vector3(0.2, 0.27, 0.3), Vector3(0.46, 0.58, 0.62), Vector3(0.85, 0.98, 1), Vector3(1.5, 1.6, 1.6), {"sik": Vector2(0.6, 8), "kontrast": 1.3, "yirt": 0.62, "delik": 0.22, "kontur": 0.04}],
	"ates": [Vector3(0.2, 0.01, 0.035), Vector3(1.5, 0.17, 0.02), Vector3(2.7, 1, 0.04), Vector3(5.5, 4.4, 1.3), {"sik": Vector2(0.8, 5.5), "kontrast": 1.8, "yirt": 0.58, "delik": 0.06, "kontur": 0.13}],
	"buhar": [Vector3(0.52, 0.5, 0.49), Vector3(0.74, 0.72, 0.7), Vector3(0.95, 0.94, 0.92), Vector3(1.15, 1.13, 1.1), {"sik": Vector2(1.4, 5), "kontrast": 0.9, "yirt": 0.68, "delik": 0.26, "kontur": 0.03}],
	"is": [Vector3(0.05, 0.038, 0.042), Vector3(0.13, 0.095, 0.09), Vector3(0.26, 0.19, 0.15), Vector3(0.42, 0.28, 0.18), {"sik": Vector2(2.4, 6), "kontrast": 1.0, "yirt": 0.7, "delik": 0.26, "kontur": 0.03}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const GM := preload("res://scripts/combat/fx/katon_v2/futon_gamayu_endan.gd")
const KA := preload("res://scripts/combat/fx/katon_alev.gd")
const KU := preload("res://scripts/combat/fx/kuchi_fx.gd")
const KURBAGA := preload("res://scripts/combat/fx/yasli_kurbaga.gd")
const BUHAR := ["FFFFFF", "FFFFFF", "F1EEE9", "F1EEE9", "D2CCC6", "D2CCC6"]
const L := 34.0


static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.6)
	var d = pj.fwd(c, t)
	var elders = [KURBAGA.tak(pj, c, "fukasaku", "ufle"), KURBAGA.tak(pj, c, "shima", "ufle")]
	for e in elders:
		if e != null:
			KU.bulut(pj, "hayvan", e.global_position, randf() * TAU, 0.22, Color(0.97, 0.96, 0.94), Color(0.68, 0.67, 0.76), false)
	var v := O.yukle(ID)
	var cw = O.zb(c)   # gecikmeli geri çağrılar silinen atanı doğrudan yakalamasın
	pj.after(0.5, func():
		var c1 = cw.get_ref()
		if not pj.live(c1):
			return
		var o = KA.agiz(pj, c1) + d * 0.12
		var side = d.cross(Vector3.UP).normalized()
		var fu: Vector3 = elders[0].agiz() if is_instance_valid(elders[0]) else o - side * 0.3
		var sh: Vector3 = elders[1].agiz() if is_instance_valid(elders[1]) else o + side * 0.3
		var hd: Vector3 = c1.global_position + d * 15.0
		if not v.is_empty():
			_akim(v, "akim_yag", GM.yag(true), o, hd + Vector3.UP * 0.5, 1.0, {"dalga": 0.08, "salinim": 0.04, "akis": 1.6})
			_akim(v, "akim_ruzgar", _boya("ruzgar"), fu, hd - side * 1.8 + Vector3.UP * 1.3, 1.35, {"dalga": 0.03, "salinim": 0.1, "akis": 6.0})
			_akim(v, "akim_ates", _boya("ates"), sh, hd + side * 1.3 + Vector3.UP * 2.3, 1.5, {"dalga": 0.05, "salinim": 0.12, "akis": 3.5})
			_sel(c1, v, c1.global_position, d, side)
		# --- oynanış (eski kayıttan birebir; yağ gölü içindekini yavaşlatır)
		var gol: Vector3 = pj.gp(c1.global_position + d * 16.0)
		pj.every(5.0, 0.15, func(i, _k):
			var c2 = cw.get_ref()
			if c2 == null:
				return
			if i % 3 == 0:
				for e in pj.enemies_near(c2, gol, 7.0):
					pj.st(e, "slow", 1.0), Callable())
		GroundFX.add(c1.global_position + d * 16.0, "burning", 7.0, 5.0, c1)
		Combat.hit_zone(c1, c1.global_position, d, 34.0, 24.0, 5.0, pj.inf(c1, ID, 1.8, {"knock": 14.0, "kind": "heavy", "element": "katon", "burn": 5.0}))
		Sfx.play("fire", c1.global_position, 0.5)
		Sfx.play("water", c1.global_position, 0.7))
	pj.after(1.8, func():
		for e in elders:
			if is_instance_valid(e):
				KU.bulut(pj, "hayvan", e.global_position, randf() * TAU, 0.2, Color(0.97, 0.96, 0.94), Color(0.68, 0.67, 0.76), false)
				e.git())


## Kaynaktan buluşma noktasına akım (model 10 m): 0.18 sn'de kaynaktan uca açılır, 0.9 sn sonra kesik kenarla söner
static func _akim(v: Dictionary, ad: String, mat: Material, a: Vector3, b: Vector3, kal: float, prm: Dictionary) -> void:
	var m := O.mi(v, ad, mat, prm)
	O.sahne().add_child(m)
	m.global_position = a
	m.look_at(b, Vector3.UP if absf((b - a).normalized().y) < 0.95 else Vector3.RIGHT)
	m.scale = Vector3(kal, kal, a.distance_to(b) / 10.0)
	var gm := mat == GM.yag(true)
	if gm:
		m.set_instance_shader_parameter("uzan", 0.0)
	O.surec(m, 1.1, func(x: float):
		var u := clampf(x / 0.18, 0.0, 1.0)
		if gm:
			m.set_instance_shader_parameter("uzan", u * 1.02)
		else:   # banttaki ortak alev gölgelendiricisinde yayılma eşiği yok: kaynaktan uzar
			m.scale = Vector3(kal, kal, a.distance_to(b) / 10.0 * maxf(0.02, 1.0 - pow(1.0 - u, 2.0)))
		m.set_instance_shader_parameter("sonum", clampf((x - 0.75) / 0.35, 0.0, 1.0)))


## Taban akışı + yanal rüzgâr + cephe (6 → 33 m, 0.85 sn) + kabarcıklar + buhar / is + göl
static func _sel(c: Node3D, v: Dictionary, c0: Vector3, d: Vector3, side: Vector3) -> void:
	var Y := GM.yag(true)
	var bas := Game.jutsu_floor_at(c0)
	var uzak := O.kamera_uzak(bas + d * 12.0)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = bas
	kok.look_at(bas + d, Vector3.UP)
	var son := Game.jutsu_floor_at(bas + d * L)
	kok.rotate_object_local(Vector3.RIGHT, clampf(atan2(son.y - bas.y, L), -0.35, 0.35))
	var taban := O.mi(v, "taban", Y, {"uzan": 0.0, "dalga": 0.14, "salinim": 0.04, "akis": 1.0})
	kok.add_child(taban)
	# yanal rüzgâr: selin iki kenarı boyunca uzanan ince şeritler (tabandan sonra)
	var yanlar: Array = []
	if uzak < 50.0:
		for s in [-1.0, 1.0]:
			var r := O.mi(v, "akim_ruzgar", _boya("ruzgar"), {"dalga": 0.03, "salinim": 0.15, "akis": 7.0, "sonum": 1.0})
			r.position = Vector3(s * 3.0, 1.2, -2.0)
			r.rotation.y = -s * deg_to_rad(16.0)
			r.scale = Vector3(1.4, 1.4, 0.01)
			kok.add_child(r)
			yanlar.append(r)
	# cephe + yarıklar (cephe düğümü ilerler; genişliği koniyle büyür)
	var cn := Node3D.new()
	kok.add_child(cn)
	var cephe := O.mi(v, "cephe", Y, {"dalga": 0.1, "salinim": 0.08, "akis": 1.4, "ton_kay": 0.05})
	var yarik := O.mi(v, "yarik", Y, {"dalga": 0.02, "salinim": 0.0, "akis": 2.0, "sonum": 1.0, "ton_kay": 0.6})
	cn.add_child(cephe)
	cn.add_child(yarik)
	var l := O.isik(cn, 0.0, 22.0)
	if l:
		l.position = Vector3(0, 3.0, 0)
	var kr: GPUParticles3D = null
	if uzak < 40.0:
		kr = O.kor(30 if uzak < 15.0 else 12, 4.0, Vector3(0, 1, -0.6), 40.0, 3.0, 9.0)
		kr.position = Vector3(0, 2.0, 0)
		cn.add_child(kr)
	var st := {"kab": 0.0}
	Sfx.play("water", bas + d * 6.0, 0.55, 0.9)
	Sfx.play("wind", bas + d * 4.0, 0.6, 0.8)
	O.surec(kok, 2.8, func(x: float):
		var u := clampf(x / 0.85, 0.0, 1.0)
		var on := 6.0 + 27.0 * u   # eski dalga ilerleyişi
		taban.set_instance_shader_parameter("uzan", (on - 2.0) / (L - 2.0) + 0.02)
		taban.set_instance_shader_parameter("isi", 1.0 - 0.55 * clampf((x - 1.0) / 1.0, 0.0, 1.0))
		taban.set_instance_shader_parameter("sonum", clampf((x - 1.7) / 1.1, 0.0, 1.0))
		var gen := 1.2 + (on / L) * 12.5
		cn.position = Vector3(0, 0, -on)
		var yk := clampf(x / 0.25, 0.0, 1.0)   # eski: 0.25 sn'de geri tepmeli kabarma
		var yy: float = 1.0 + 0.25 * sin(yk * PI) if yk < 1.0 else 1.0
		var seril := clampf((x - 0.85) / 0.45, 0.0, 1.0)   # ön kıvrım yere serilir
		cn.scale = Vector3(gen * 0.9, maxf(0.05, yk * yy * (1.0 - 0.75 * seril)), 1.0 + 0.6 * seril)
		cephe.set_instance_shader_parameter("isi", 1.0 - 0.5 * seril)
		cephe.set_instance_shader_parameter("sonum", clampf((x - 1.3) / 0.6, 0.0, 1.0))
		# en son: sıcak yarıklar (taban → rüzgâr → yarık sırası)
		yarik.set_instance_shader_parameter("sonum", 1.0 - clampf((x - 0.35) / 0.2, 0.0, 1.0) + clampf((x - 1.1) / 0.4, 0.0, 1.0))
		for r in yanlar:
			var ra := clampf((x - 0.12) / 0.25, 0.0, 1.0)
			(r as MeshInstance3D).scale = Vector3(1.4, 1.4, maxf(0.01, ra) * on / 10.0)
			(r as MeshInstance3D).set_instance_shader_parameter("sonum", 1.0 - ra + clampf((x - 1.0) / 0.4, 0.0, 1.0))
		if l:
			l.light_energy = 7.0 * clampf(x / 0.15, 0.0, 1.0) * (1.0 - clampf((x - 1.0) / 0.6, 0.0, 1.0))
		if kr:
			kr.emitting = x < 1.0
		# iri kabarcıklar: cephenin arkasında kabarıp kısa halkayla çöker
		if x < 1.4 and x - float(st["kab"]) > (0.09 if uzak < 25.0 else 0.2):
			st["kab"] = x
			var z := randf_range(3.0, maxf(3.5, on - 1.5))
			var w := (1.2 + (z / L) * 12.5) * 0.7
			_kabarcik(v, kok.to_global(Vector3(randf_range(-w, w), 0.4, -z))))
	# buhar ve is: cephe durunca ayrı katmanlarda yükselir (beyaz buhar önde, koyu is arkada)
	if uzak < 60.0:
		for i in (6 if uzak < 25.0 else 3):
			var z := 33.0 - randf_range(0.0, 5.0)
			var w := (1.2 + (z / L) * 12.5) * 0.8
			var p1 := kok.to_global(Vector3(randf_range(-w, w), 1.2, -z))
			var p2 := kok.to_global(Vector3(randf_range(-w, w) * 0.8, 1.8, -z + 4.0))
			_bulut(v, "buhar", _boya("buhar"), p1, 0.85 + i * 0.08, randf_range(1.6, 2.4), 4.5)
			_bulut(v, "is", _boya("is"), p2, 1.05 + i * 0.08, randf_range(1.4, 2.0), 3.0)
	# yağ gölü (yavaşlatan alan 7 m, 5 sn)
	var g := O.mi(v, "gol", Y, {"dalga": 0.03, "salinim": 0.0, "akis": 0.6})
	var gp := Game.jutsu_floor_at(c0 + d * 16.0)
	O.sahne().add_child(g)
	g.global_position = gp + Vector3.UP * 0.05
	g.rotation.y = randf() * TAU
	g.scale = Vector3(0.1, 1.0, 0.1)
	O.surec(g, 6.0, func(x: float):
		var s := 1.0 - pow(1.0 - clampf((x - 0.3) / 0.5, 0.0, 1.0), 3.0)
		g.scale = Vector3(7.0 * maxf(0.02, s), 1.0, 7.0 * maxf(0.02, s))
		g.set_instance_shader_parameter("isi", 1.0 - 0.6 * clampf(x / 5.5, 0.0, 1.0))
		g.set_instance_shader_parameter("sonum", clampf((x - 5.3) / 0.7, 0.0, 1.0)))
	for k in 4:
		O.YI.ekle(Game.jutsu_floor_at(c0 + d * (7.0 + k * 7.0)), 5.5, O.YI.YANIK, 9.0)
	O.YI.ekle(gp, 9.0, O.YI.RUZGAR, 0.8, d, 1.2)


static func _kabarcik(v: Dictionary, p: Vector3) -> void:
	var Y := GM.yag(true)
	var b := O.mi(v, "kabarcik", Y, {"dalga": 0.04, "salinim": 0.0, "akis": 1.2, "ton_kay": 0.08})
	O.sahne().add_child(b)
	b.global_position = p
	var s0 := randf_range(0.8, 1.6)
	b.scale = Vector3.ONE * 0.01
	var h := O.mi(v, "halka", Y, {"dalga": 0.0, "salinim": 0.0, "ton_kay": 0.3})
	b.add_child(h)
	h.visible = false
	O.surec(b, 0.5, func(x: float):
		var g := clampf(x / 0.3, 0.0, 1.0)
		var c := clampf((x - 0.3) / 0.08, 0.0, 1.0)
		b.scale = Vector3.ONE * s0 * maxf(0.02, g * (1.0 - c)) if c < 1.0 else Vector3.ONE * s0
		if c >= 1.0:   # patladı: kısa halka dışa açılır
			h.visible = true
			var hu := clampf((x - 0.38) / 0.12, 0.0, 1.0)
			b.set_instance_shader_parameter("sonum", 1.0)
			h.scale = Vector3.ONE * (0.6 + 0.9 * hu)
			h.set_instance_shader_parameter("sonum", hu))
	if randf() < 0.35:
		Sfx.play("pop", p, randf_range(0.6, 0.9), 0.35)


static func _bulut(v: Dictionary, ad: String, mat: Material, p: Vector3, gec: float, boy: float, yuksel: float) -> void:
	var b := O.mi(v, ad, mat, {"dalga": 0.06, "salinim": 0.0, "akis": 0.8})
	O.sahne().add_child(b)
	b.global_position = p
	b.rotation.y = randf() * TAU
	b.scale = Vector3.ONE * 0.01
	O.surec(b, gec + 1.8, func(x: float):
		var u := clampf((x - gec) / 1.8, 0.0, 1.0)
		b.visible = x >= gec
		b.scale = Vector3.ONE * boy * (0.4 + 0.8 * u)
		b.global_position = p + Vector3.UP * yuksel * u
		b.set_instance_shader_parameter("sonum", u * u))
