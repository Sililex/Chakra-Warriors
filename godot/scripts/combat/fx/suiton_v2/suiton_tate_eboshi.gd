extends RefCounted
## Suiton: Tate Eboshi v2 (Suiton rehberi kart 053): kullanıcıyla birleşen yüksek başlıklı savunma dalgası.
## Oynanış eskisiyle birebir (suiton_g6.tate_eboshi): yapay zekâ yakında su yoksa yapamaz (ClanMech.water_near); kök kullanıcının 2 m önünde
## yere, yön düzlemde hedefe; 6 sn boyunca 0.1 sn'de bir: kütleye giren düşman mermisi yutulur (elipsoit yan 8.5, yukarı 9, ileri/geri 7.5),
## kütleye dayanan düşman 0.6 m dışa itilir; 6. sn çöküş: ıslak zemin (yarıçap 9.5, 10 sn); başta sarsıntı 0.5.
## Görsel: plan/blender/suiton/v2/suiton_tate_eboshi.py → data/fx_suiton_tate_eboshi.bin. Hazırlık: iki yandan kullanıcıya çekilen akıntı;
## yükseliş 0.44 sn: at nalı biçimli, tepesi öne eğik kalın başlık (arkası kullanıcıya açık, önde göz hizasında gerçek görüş boşluğu ve
## içinden düşen üç su perdesi). Yutulan merminin yerinde küçük girdap, itilen bedende geniş itme kıvrımı. Çöküş: tepe önce iner,
## dışa yuvarlanan alçak sırt + koyu ıslak leke (ıslak zemin kadar kalır). Sakin ortası temiz, köpük yalnız dudak ve kenarlarda.

const ID := "suiton_tate_eboshi"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	if not (c is Player) and not ClanMech.water_near(c.global_position):
		return
	var v := O.yukle(ID)
	var d = pj.fwd(c, t)
	d.y = 0.0
	d = d.normalized()
	var W = 8.5
	var H = 9.0
	var D = 6.0
	var root := Node3D.new()
	var R := [root]
	O.sahne().add_child(root)
	var yer: Vector3 = pj.gp(c.global_position + d * 2.0)
	root.global_position = yer
	root.look_at(yer + d, Vector3.UP)
	var gorsel := _kur(v, root)
	# her ihtimale karşı: yapan ölüp döngü düşerse başlık dünyada kalmasın
	var hc := {"c": c}   # sonra çalışan lambdalar düğüm yakalamasın (serbest kalan yakalama hatası)
	root.get_tree().create_timer(7.5).timeout.connect(func():
		if is_instance_valid(R[0]):
			R[0].queue_free())
	pj.shake(0.5)
	var itilen := {}
	pj.every(6.0, 0.1, func(_i, _k):
		if not is_instance_valid(R[0]) or not is_instance_valid(hc["c"]):
			return
		# kütleye giren düşman mermisi yutulur
		for n in pj.get_tree().current_scene.get_children():
			if n is Projectile and not n.dead and Combat.hostile(hc["c"], n.shooter):
				var v2 = n.global_position - R[0].global_position
				var lx = v2.dot(R[0].global_basis.x) / W
				var ly = v2.dot(Vector3.UP) / H
				var lz = v2.dot(-R[0].global_basis.z) / (D + 1.5)
				if ly > -0.1 and lx * lx + ly * ly + lz * lz < 1.1:
					_girdap(v, n.global_position, _duz(v2))
					n.queue_free()
		# kütleye dayanan düşman dışarı itilir
		for e in pj.enemies_near(hc["c"], R[0].global_position + d * 1.5, W + 0.5):
			var ve = e.global_position - R[0].global_position
			ve.y = 0
			if ve.dot(d) > -0.5:
				e.global_position = pj.gp(e.global_position + (d * 0.6 + ve.normalized() * 0.2))
				var k = e.get_instance_id()
				var simdi := Time.get_ticks_msec() / 1000.0
				if simdi - float(itilen.get(k, -9.0)) > 0.7:
					itilen[k] = simdi
					_itme(gorsel["v"], e.global_position, d)
		if _i % 15 == 7:
			Sfx.play("water", R[0].global_position + Vector3.UP * 3.0, 0.5, 0.3))   # aralıklı çalkantı
	# çöküş: kütle yere boşalır, ıslak zemin bırakır (raitonla elektriklenebilir)
	pj.after(6.0, func():
		if not is_instance_valid(R[0]):
			return
		var g = R[0].global_position
		_cokus(v, R[0], gorsel, g, W)
		GroundFX.add(g + d * 1.5, "wet", W + 1.0, 10.0, hc["c"] if is_instance_valid(hc["c"]) else null))
	Sfx.play("water", c.global_position, 0.6)


static func _duz(v: Vector3) -> Vector3:
	v.y = 0.0
	return v.normalized() if v.length() > 0.01 else Vector3.FORWARD


## Başlık + perdeler + iki yan akıntı; 0.44 sn'de yükselir
static func _kur(v: Dictionary, root: Node3D) -> Dictionary:
	var Wm := O.su("W")
	var dis := O.mi(v, "dis", Wm, {"dalga": 0.1, "akis": 0.9, "salinim": 0.12, "kopuk": 1.0})
	root.add_child(dis)
	var bant := O.mi(v, "bant", Wm, {"dalga": 0.03, "akis": 3.5, "salinim": 0.02})
	root.add_child(bant)
	var uzak := O.kamera_uzak(root.global_position)
	for s in [1.0, -1.0]:
		var ak := O.mi(v, "akinti", Wm, {"dalga": 0.05, "akis": 4.0, "salinim": 0.1, "sonum": 0.9})
		root.add_child(ak)
		ak.scale = Vector3(s, 1, 1)
		O.surec(ak, 0.75, func(x: float):
			ak.set_instance_shader_parameter("sonum", maxf(0.9 * (1.0 - clampf(x / 0.3, 0.0, 1.0)), clampf((x - 0.45) / 0.3, 0.0, 1.0))))
	dis.scale = Vector3(0.85, 0.05, 0.85)
	bant.scale = dis.scale
	var tw := dis.create_tween()
	var bant_kutu := [bant]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	tw.tween_method(func(x: float):
		var bant_can = VFX.canli(bant_kutu)
		var u := clampf(x / 0.44, 0.0, 1.0)
		var e := 1.0 + 2.70158 * pow(u - 1.0, 3.0) + 1.70158 * pow(u - 1.0, 2.0)   # dışa taşan geri dönüş
		var sc := Vector3(0.85 + 0.15 * u, maxf(0.05, e), 0.85 + 0.15 * u)
		dis.scale = sc
		if is_instance_valid(bant_can):
			bant_can.scale = sc, 0.0, 0.44, 0.44)
	if uzak < 60.0:
		var dm := O.damla(30 if uzak < 30.0 else 12, 2.5, Vector3.UP, 60.0, 4.0, 9.0, ["C3F4FA", "289BBF"])
		root.add_child(dm)
		dm.position = Vector3(0, 4.0, 0)
		dm.get_tree().create_timer(1.6).timeout.connect(dm.queue_free)
	return {"v": v, "dis": dis, "bant": bant}


## Yutulan mermi: yerinde küçük girdap (0.5 sn döner, içe çekilip söner)
static func _girdap(v: Dictionary, p: Vector3, o: Vector3) -> void:
	if O.kamera_uzak(p) > 70.0:
		return
	var gd := O.mi(v, "girdap", O.su("W"), {"dalga": 0.01, "akis": 3.0})
	O.sahne().add_child(gd)
	gd.global_position = p
	gd.look_at(p + o, Vector3.UP)   # disk düzlemi gelen merminin yoluna dik
	O.surec(gd, 0.5, func(x: float):
		var u := clampf(x / 0.08, 0.0, 1.0)
		gd.scale = Vector3.ONE * (0.4 + 0.6 * u) * (1.0 - 0.5 * clampf((x - 0.2) / 0.3, 0.0, 1.0))
		gd.rotate_object_local(Vector3.BACK, -14.0 / 60.0)
		gd.set_instance_shader_parameter("sonum", clampf((x - 0.2) / 0.3, 0.0, 1.0)))
	Sfx.play("water", p, 1.5, 0.3)


## İtilen beden: önünde geniş, öne kıvrılan dalga dudağı (0.6 sn)
static func _itme(v: Dictionary, p: Vector3, d: Vector3) -> void:
	if O.kamera_uzak(p) > 70.0:
		return
	var it := O.mi(v, "itme", O.su("W"), {"dalga": 0.03, "akis": 2.5, "salinim": 0.05})
	O.sahne().add_child(it)
	var g := Game.jutsu_floor_at(p)
	it.global_position = g - d * 0.4
	it.look_at(it.global_position + d, Vector3.UP)
	O.surec(it, 0.6, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.12, 0.0, 1.0), 3.0)
		it.scale = Vector3(0.6 + 0.4 * u, 0.3 + 0.7 * u, -(0.6 + 0.4 * u))   # aynalı: dudak bedenin üstünden öne kıvrılır
		it.global_position = g - d * 0.4 + d * 0.8 * clampf(x / 0.6, 0.0, 1.0)
		it.set_instance_shader_parameter("sonum", clampf((x - 0.25) / 0.35, 0.0, 1.0)))


## Çöküş: tepe önce iner ve söner, dışa yuvarlanan alçak sırt, koyu ıslak leke (ıslak zemin süresi kadar)
static func _cokus(v: Dictionary, root: Node3D, gorsel: Dictionary, g: Vector3, W: float) -> void:
	var dis = gorsel["dis"]
	var bant = gorsel["bant"]
	Sfx.play("water", g, 0.45, 0.8)
	var tw := root.create_tween()
	var bant_kutu := [bant]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var dis_kutu := [dis]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	tw.tween_method(func(x: float):
		var bant_can = VFX.canli(bant_kutu)
		var dis_can = VFX.canli(dis_kutu)
		var y := 1.0 - 0.85 * x * x
		if is_instance_valid(dis_can):
			dis_can.scale = Vector3(1.0 + 0.12 * x, y, 1.0 + 0.12 * x)
			dis_can.set_instance_shader_parameter("sonum", x)
		if is_instance_valid(bant_can):
			bant_can.scale = Vector3(1.0, y, 1.0)
			bant_can.set_instance_shader_parameter("sonum", minf(1.0, x * 1.5)), 0.0, 1.0, 0.5)
	tw.tween_callback(root.queue_free)
	var uzak := O.kamera_uzak(g)
	if uzak < 90.0:
		var h := O.mi(v, "halka", O.su("W"), {"dalga": 0.04, "akis": 2.0, "salinim": 0.05})
		O.sahne().add_child(h)
		h.global_position = g + Vector3.UP * 0.05
		O.surec(h, 1.0, func(x: float):
			var r := W * (0.6 + 0.9 * (1.0 - pow(1.0 - x, 2.0)))
			h.scale = Vector3(r, 2.5 * (1.0 - 0.6 * x), r)
			h.set_instance_shader_parameter("sonum", clampf((x - 0.4) / 0.6, 0.0, 1.0)))
	if uzak < 60.0:
		var dm := O.damla(36 if uzak < 30.0 else 14, 3.0, Vector3.UP, 100.0, 4.0, 8.0, ["C3F4FA", "289BBF"])
		O.sahne().add_child(dm)
		dm.global_position = g + Vector3.UP * 3.6
		dm.get_tree().create_timer(1.6).timeout.connect(dm.queue_free)
	if WaterWaves.ground_on_water(g, W, "decal"):
		return
	O.YI.ekle(g, W, O.YI.SU, 10.0)
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = (v.get("t", {}) as Dictionary).get("islak")
	dc.size = Vector3(W * 2.4, 3.0, W * 2.4)
	dc.cull_mask = 0xFFFFF
	O.sahne().add_child(dc)
	dc.global_position = g + Vector3.UP * 0.5
	dc.rotation.y = randf() * TAU
	var tw2 := dc.create_tween()
	tw2.tween_interval(8.0)
	tw2.tween_property(dc, "modulate:a", 0.0, 2.0)
	tw2.tween_callback(dc.queue_free)
