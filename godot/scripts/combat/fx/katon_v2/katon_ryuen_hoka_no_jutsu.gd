extends RefCounted
## Katon: Ryūen Hōka no Jutsu v2 (Katon rehberi kart 32, palet F, kaynak refs/fx/katon_ryuen_hoka_no_jutsu): öne yayılan uzun burunlu ejder başları.
## Oynanış eskisiyle birebir (katon_g2.ryuen): meşguliyet 1.0, menzil 28, 5 baş k*0.12 sn'de, ağızdan yana (k-2)*0.4 m açılarak
## (ileri 0.6 + yukarı 0.9 + yan (k-2)*0.35) yönünde 24 m/sn, ömür 2.4, yarıçap 1.1, 0.6 çarpan, itme 9, kaldırma 3, yanma 2;
## 0.4 sn sonra hedefe (yoksa 18 m ileriye) 34 m/sn'ye dönerek dalış; çarpmada eski isabet izi (1.6) + patlama izi (1.4, sessiz).
## Görsel: plan/blender/katon/v2/katon_ryuen_hoka_no_jutsu.py → data/fx_katon_ryuen_hoka_no_jutsu.bin. Her baş: uzun burun, karanlık çene boşluğu,
## sırıtan dişler, parlak göz, dışa savrulan yele, geriye kıvrık boynuz; baş her karede anlık hızına bakar (mermi yönü).
## Temasta baş kendi yerinde çeneden başlayarak çözülür, boynuzlar en son söner; kendi yanık izi.

const ID := "katon_ryuen_hoka_no_jutsu"
const BOYA := {
	"bas": [Vector3(0.2, 0.01, 0.035), Vector3(1.5, 0.17, 0.02), Vector3(2.7, 1, 0.04), Vector3(5.5, 4.4, 1.3), {"sik": Vector2(1, 2.4), "kontrast": 1.7, "yirt": 0.4, "kontur": 0.15}],
	"patla": [Vector3(0.17, 0.008, 0.035), Vector3(1.2, 0.12, 0.018), Vector3(2.4, 0.75, 0.04), Vector3(4.6, 3.2, 0.7), {"sik": Vector2(1.2, 5), "kontrast": 1.9, "yirt": 0.65, "delik": 0.1, "kontur": 0.14}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const KA := preload("res://scripts/combat/fx/katon_alev.gd")
## parça adı → çözülme başlangıcı / süresi (sn): çene önce, boynuz en son
const COZ := {"cene": [0.0, 0.14], "ic": [0.0, 0.1], "dis": [0.03, 0.14], "goz": [0.1, 0.16], "ust": [0.1, 0.22], "yele": [0.16, 0.24], "boynuz": [0.3, 0.25]}


static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	pj.busy(c, 1.0)
	var tt = pj.tg(c, t, 28.0)
	var __ttw = O.zb(tt)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	if not v.is_empty():
		_kaynak(pj, c, v)
	for k in 5:
		pj.after(k * 0.12, func():
			var c_l0: Node3D = __cw.get_ref()
			var tt_l0 = __ttw.get_ref()
			if not pj.live(c_l0):
				return
			var fd = c_l0.face_dir()
			var sd = fd.cross(Vector3.UP)
			var from = KA.agiz(pj, c_l0) + sd * (k - 2) * 0.4
			var up_dir = (fd * 0.6 + Vector3.UP * 0.9 + sd * (k - 2) * 0.35).normalized()
			var uzak := O.kamera_uzak(from)
			var bas: Node3D = _bas(v, k, uzak) if not v.is_empty() else null
			var tut := {"pr": null}
			var pr = pj.shot(c_l0, from, up_dir, 24.0, bas, pj.inf(c_l0, ID, 0.6, {"knock": 9.0, "launch": 3.0, "kind": "heavy", "element": "katon", "burn": 2.0, "kendi_iz": true}), tt_l0, false, 2.4, func(p, _h):
				var ileri := Vector3.FORWARD
				var q = tut["pr"]
				if q != null and is_instance_valid(q) and q.vel.length() > 0.1:
					ileri = q.vel.normalized()
				if not v.is_empty():
					_temas(pj, v, p, ileri, uzak, k)
				LazyFx.g("KatonFXB")._impact_marks(pj, p, 1.6)
				LazyFx.g("KatonFXB")._blast_marks(p, 1.4, false))
			tut["pr"] = pr
			pr.homing_turn = 0.0
			pr.radius = 1.1
			var age = {"t": 0.0}
			var bas_kutu := [bas]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
			pr.on_tick = func(p2, dt):
				var bas_can = VFX.canli(bas_kutu)
				var c_l2: Node3D = __cw.get_ref()
				var tt_l2 = __ttw.get_ref()
				age["t"] += dt
				if age["t"] > 0.4:
					# dalış: hedefe (yoksa önündeki yere) güçlü dönüş, hızlanarak iner
					var goal = (tt_l2.global_position + Vector3.UP) if tt_l2 and pj.live(tt_l2) else pj.gp(c_l2.global_position + fd * 18.0)
					p2.vel = p2.vel.lerp((goal - p2.global_position).normalized() * 34.0, minf(1.0, dt * 6.0))
				if is_instance_valid(bas_can):
					_ucus(bas_can, age["t"]))
	# üst üste binen kısa kükremeler
	Sfx.play("roar", c.global_position, 0.9)
	Sfx.play("fire", c.global_position, 0.6)
	for k in 3:
		pj.after(0.12 + k * 0.16, func():
			var c_l3: Node3D = __cw.get_ref()
			if pj.live(c_l3):
				Sfx.play("roar", c_l3.global_position, 1.1 + 0.12 * k, 0.45))


## Aynı sıcak kaynaktan yelpaze gibi ayrılan kısa boyunlar (ağızda, beş baş çıkarken)
static func _kaynak(pj, c: Node3D, v: Dictionary) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var m := O.mi(v, "kaynak", _boya("patla"), {"dalga": 0.03, "salinim": 0.06, "akis": 5.0, "ton_kay": 0.2})
	O.sahne().add_child(m)
	var a0: Vector3 = KA.agiz(pj, c)
	m.global_position = a0
	m.look_at(a0 + c.face_dir(), Vector3.UP)
	m.scale = Vector3.ONE * 0.05
	O.surec(m, 0.7, func(x: float):
		var c_l0: Node3D = __cw.get_ref()
		if pj.live(c_l0):
			var a: Vector3 = KA.agiz(pj, c_l0)
			m.global_position = a
			m.look_at(a + c_l0.face_dir(), Vector3.UP)
		var u := clampf(x / 0.08, 0.0, 1.0)
		m.scale = Vector3(1.0, 1.0, 0.4 + 0.8 * u) * 0.9
		m.set_instance_shader_parameter("sonum", clampf((x - 0.5) / 0.2, 0.0, 1.0)))
	var l := O.isik(m, 3.0, 5.0)
	if l:
		l.position = Vector3(0, 0, -0.4)


## Uçan baş (-Z ileri): parçalar ayrı düğümde (temasta ayrı çözülsün), közler, ışık
static func _bas(v: Dictionary, k: int, uzak: float) -> Node3D:
	var kok := Node3D.new()
	var g := Node3D.new()
	g.name = "g"
	kok.add_child(g)
	var F := _boya("bas")
	var orta := uzak > 15.0
	var cok := uzak > 40.0
	var parcalar := ["ust", "cene", "goz", "boynuz"]
	if not cok:
		parcalar += ["dis", "yele"]
	if not orta:
		parcalar += ["ic"]
	for ad in parcalar:
		var prm := {"dalga": 0.02, "salinim": 0.02, "akis": 3.5}
		if ad == "yele":
			prm = {"dalga": 0.05, "salinim": 0.2, "akis": 4.0}
		elif ad == "goz" or ad == "dis":
			prm = {"dalga": 0.0, "salinim": 0.0, "akis": 2.0, "ton_kay": 0.2}
		var m := O.mi(v, ad, F, prm)
		m.name = ad
		g.add_child(m)
	g.scale = Vector3.ONE * 0.15
	if not cok:
		var kr := O.kor(8 if not orta else 3, 0.3, Vector3(0, 0.3, 1), 30.0, 1.5, 4.5)
		kr.position = Vector3(0, 0.3, 0.8)
		kok.add_child(kr)
	if k % 2 == 0:
		var l := O.isik(kok, 2.0, 8.0)
		if l:
			l.position = Vector3(0, 0.3, 0)
	return kok


## Ağızdan çıkış: 0.18 sn'de tam boy (önce burun uzar); çene uçuşta hafif açılıp kapanır (kısa kükreme)
static func _ucus(kok: Node3D, t: float) -> void:
	var g: Node3D = kok.get_node_or_null("g")
	if g == null:
		return
	var u := clampf(t / 0.18, 0.0, 1.0)
	u = 1.0 - pow(1.0 - u, 3.0)
	g.scale = Vector3(1.0, 1.0, 1.25 - 0.25 * u) * 1.1 * maxf(0.15, u)
	var cene: Node3D = g.get_node_or_null("cene")
	if cene:
		cene.rotation.x = -0.18 * maxf(0.0, sin(t * 11.0))


## Temas: baş kendi yerinde çeneden başlayarak çözülür (boynuz en son); yıldız gibi açılan diller, köz, ışık, kendi yanık izi
static func _temas(pj, v: Dictionary, p: Vector3, ileri: Vector3, uzak: float, k: int) -> void:
	var F := _boya("bas")
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = p - ileri * 0.3
	if absf(ileri.y) < 0.98:
		kok.look_at(kok.global_position + ileri, Vector3.UP)
	kok.scale = Vector3.ONE * 1.1
	var ms := []
	for ad in COZ:
		if uzak > 40.0 and ad in ["dis", "yele", "ic"]:
			continue
		var m := O.mi(v, ad, F, {"dalga": 0.04, "salinim": 0.08, "akis": 3.0, "ton_kay": 0.3})
		kok.add_child(m)
		ms.append([m, COZ[ad]])
	var pt := O.mi(v, "patla", _boya("patla"), {"dalga": 0.05, "salinim": 0.1, "akis": 3.0})
	O.sahne().add_child(pt)
	pt.global_position = p
	pt.rotation = Vector3(randf(), randf(), randf()) * TAU
	var l := O.isik(pt, 5.0, 12.0) if k % 2 == 0 else null
	O.surec(kok, 0.6, func(x: float):
		kok.scale = Vector3(1.1 + 0.25 * x, 1.1 + 0.25 * x, 1.1 - 0.4 * clampf(x / 0.1, 0.0, 1.0))   # temas: ön ezilir
		for e in ms:
			var z: Array = e[1]
			var s := clampf((x - float(z[0])) / float(z[1]), 0.0, 1.0)
			(e[0] as MeshInstance3D).set_instance_shader_parameter("sonum", s)
			(e[0] as MeshInstance3D).set_instance_shader_parameter("isi", 1.0 - 0.6 * s))
	O.surec(pt, 0.55, func(x: float):
		var b := 1.0 - pow(1.0 - clampf(x / 0.1, 0.0, 1.0), 3.0)
		pt.scale = Vector3.ONE * 2.0 * maxf(0.05, b)
		pt.set_instance_shader_parameter("kivir", 0.3 * clampf(x / 0.3, 0.0, 1.0))
		pt.set_instance_shader_parameter("sonum", clampf((x - 0.15) / 0.4, 0.0, 1.0))
		if l:
			l.light_energy = 5.0 * (1.0 - clampf(x / 0.4, 0.0, 1.0)))
	var kk := O.kor(16 if uzak < 15.0 else (7 if uzak < 40.0 else 2), 0.3, Vector3.UP, 180.0, 5.0, 13.0, true, true)
	(kk.process_material as ParticleProcessMaterial).gravity = Vector3(0, -8.0, 0)
	O.sahne().add_child(kk)
	kk.global_position = p
	kk.get_tree().create_timer(1.0).timeout.connect(kk.queue_free)
	var g: Vector3 = pj.gp(p)
	if p.y - g.y < 2.5 and not WaterWaves.ground_on_water(g, 2.0, "fire"):
		var dc := Decal.new()
		dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
		dc.texture_albedo = (v["t"] as Dictionary).get("yanik")
		dc.size = Vector3(4.6, 3.0, 4.6)
		O.sahne().add_child(dc)
		dc.global_position = g + Vector3.UP * 0.5
		dc.rotation.y = randf() * TAU
		var tw := dc.create_tween()
		tw.tween_interval(randf_range(4.0, 6.0))
		tw.tween_property(dc, "modulate:a", 0.0, 1.5)
		tw.tween_callback(dc.queue_free)
	Sfx.play("fire", p, 1.3, 0.6)
