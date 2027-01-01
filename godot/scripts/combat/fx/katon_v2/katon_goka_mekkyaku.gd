extends RefCounted
## Katon: Gōka Mekkyaku v2 (Katon rehberi kart 17): ufuk boyunca uzanan, ÜST ÇİZGİSİ PARÇALI alev duvarı.
## Etkin gönderici: PathJutsu (p_katon_goka_mekkyaku → katon_g4.mekkyaku). Oynanış birebir: meşguliyet 2.8, süre 2.8,
## cephe 0.05 sn'de bir: erim 6 + min(1, k*1.25)*59 m, genişlik 5→80 m (k*1.5), merkez = zemin(başlangıç + yön*erim*0.85);
## 11 noktada 5 m isabet 0.6 (itme 9, ağır, yanma 3, bir kez); her 3. adımda 7 noktada yarık bölgesi + dünya hasarı 30;
## her 5. adımda sarsıntı 0.45; bitişte 4x7 yanan zemin bölgesi; kamera 0.6 geri çekilir (0.5 sn).
## Görsel: plan/blender/katon/v2/katon_goka_mekkyaku.py. Yan yana geniş perdeler (tepe yükseklikleri farklı ve kare kare oynar),
## altta kesintisiz taban rulosu (tehdit çizgisi), ağızdan merkezden iki yana açılan nefes, arkada alçak alev artığı + uzamış yanık;
## bitişte dış perdeler önce alçalır, merkezde son sıcak kıvrım yukarı taşar.

const ID := "katon_goka_mekkyaku"
const BOYA := {
	"perde": [Vector3(0.2, 0.01, 0.035), Vector3(1.5, 0.17, 0.02), Vector3(2.7, 1, 0.04), Vector3(5.5, 4.4, 1.3), {"sik": Vector2(1.2, 5), "kontrast": 1.8, "yirt": 0.62, "delik": 0.06, "kontur": 0.13}],
	"taban": [Vector3(0.17, 0.008, 0.035), Vector3(1.2, 0.12, 0.018), Vector3(2.4, 0.75, 0.04), Vector3(4.6, 3.2, 0.7), {"sik": Vector2(3.5, 3), "kontrast": 1.9, "yirt": 0.6, "delik": 0.16, "kontur": 0.14}],
	"nefes": [Vector3(0.17, 0.008, 0.035), Vector3(1.2, 0.12, 0.018), Vector3(2.4, 0.75, 0.04), Vector3(4.6, 3.2, 0.7), {"sik": Vector2(1, 9), "kontrast": 1.9, "yirt": 0.7, "delik": 0.22, "kontur": 0.12}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/katon_v2/yardim_16_22.gd")
const KA := preload("res://scripts/combat/fx/katon_alev.gd")
## eski etkin zamanlama: breath, 0.8 sn hazırlık, 1.2 sn toparlanma; kendi 60 kare/sn klibi (en büyük nefes, önü boydan boya tarar)
const PANIM := {"base": "breath", "bl": "k_katon_goka_mekkyaku", "pre": 0.8, "post": 1.2, "kendi": true}
const DUR := 2.8
const SON := 1.3   # bitiş çözülmesi (oynanış süresinden sonra yalnız görsel)


static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


## Mühürden sonra: göğüste kabaran ısı → ağza çekilen kıvılcımlar, derin nefes sesi (son 0.4 sn)
static func form(pj, c: Node3D, rt: float) -> void:
	O.yukle(ID)
	var cw = O.zb(c)
	pj.after(maxf(0.0, rt - 0.4), func():
		var c1 = cw.get_ref()
		if not pj.live(c1):
			return
		Sfx.play("wind", c1.global_position, 0.45, 0.6)
		Sfx.play("charge", c1.global_position, 0.8, 0.35)
		var k := O.kor(14, 0.35, Vector3(0, 0.2, -1), 60.0, 0.3, 1.0, false, false)
		(k.process_material as ParticleProcessMaterial).gravity = Vector3(0, 0.5, 0)
		O.sahne().add_child(k)
		k.global_position = KA.agiz(pj, c1) - Vector3.UP * 0.3
		var kw = O.zb(k)
		pj.every(0.4, 0.03, func(_i, _k):
			var c2 = cw.get_ref()
			var k2 = kw.get_ref()
			if is_instance_valid(k2) and pj.live(c2):
				k2.global_position = KA.agiz(pj, c2) - Vector3.UP * 0.3, func():
			var k2 = kw.get_ref()
			if is_instance_valid(k2):
				k2.emitting = false
				k2.get_tree().create_timer(0.7).timeout.connect(k2.queue_free)))


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var d: Vector3 = pj.fwd(c, t)
	var side: Vector3 = d.cross(Vector3.UP).normalized()
	pj.busy(c, 2.8)
	pj.anim(c, "cast_out", 0.8)
	_cam_pull(c, 0.6, 0.5)
	var mo: Vector3 = Jutsu._mouth(c) + d * 0.8
	Sfx.play("fire", mo, 0.5, 1.6)
	var start: Vector3 = pj.gp(c.global_position)
	_gorsel(pj, c, v, start, d, side)
	# --- oynanış (katon_g4.mekkyaku'dan birebir)
	var hits = []
	var cw = O.zb(c)   # gecikmeli geri çağrılar silinen atanı doğrudan yakalamasın
	pj.every(DUR, 0.05, func(i, k):
		var c2 = cw.get_ref()
		if c2 == null:
			return
		var ka = minf(1.0, k * 1.25)
		var reach = 6.0 + ka * 59.0
		var w = lerpf(5.0, 80.0, minf(1.0, k * 1.5))
		var cen = pj.gp(start + d * reach * 0.85)
		if i % 3 == 0:
			for n in 7:
				var pq = cen + side * (n - 3) * w * 0.14
				GroundFX.add(pq, "cracked", 2.1, 5.0)
				WorldDamage.impact(pq, 5.0, {"dmg": 30.0, "element": "katon", "kind": "light"})
		for n in 11:
			var hp = cen + Vector3.UP * 2.0 + side * (n - 5) * w * 0.09
			for e in pj.hit(c2, hp, 5.0, pj.inf(c2, ID, 0.6, {"knock": 9.0, "kind": "heavy", "element": "katon", "burn": 3.0}), hits):
				hits.append(e)
		if i % 5 == 0:
			pj.shake(0.45)
		, func():
			var c2 = cw.get_ref()
			for row in 4:
				for n in 7:
					GroundFX.add(pj.gp(start + d * (12.0 + row * 13.0) + side * (n - 3) * 10.0), "burning", 5.5, 6.0, c2))


## Kamera geri çekilmesi (eski _cam_pull ile aynı: +0.6, 0.18 sn çık, 0.5 sn bekle, 0.4 sn dön)
static func _cam_pull(c: Node3D, extra: float, hold: float) -> void:
	if not "cam_dist" in c or c.has_meta("cine"):
		return
	var base: float = c.cam_dist
	c.set_meta("cine", true)
	var tw := c.create_tween().set_ignore_time_scale(true)
	tw.tween_property(c, "cam_dist", base + extra, 0.18).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tw.tween_interval(hold)
	tw.tween_property(c, "cam_dist", base, 0.4).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
	tw.tween_callback(func(): c.remove_meta("cine"))


## Duvar: her kare (60+) cephe oynanıştaki formülle ilerler; perdeler cephe boyunca dizilir, zemini izler
static func _gorsel(pj, c: Node3D, v: Dictionary, start: Vector3, d: Vector3, side: Vector3) -> void:
	var F := _boya("perde")
	var uzak := O.kamera_uzak(start)
	var N := 9 if uzak < 60.0 else 6
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = start
	kok.global_basis = Basis(side, Vector3.UP, -d)   # -Z ileri (Blender +Y önü)
	var perde: Array = []
	for i in N:
		var mi := O.mi(v, "perde%d" % (i % 3), F, {"dalga": 0.18, "salinim": 0.45, "akis": 2.2})
		kok.add_child(mi)
		var mrk := 1.0 - absf(float(i) - (N - 1) * 0.5) / ((N - 1) * 0.5)    # 1 merkez, 0 kenar
		perde.append({"mi": mi, "hf": randf_range(0.72, 1.12) * (0.85 + 0.25 * mrk), "ev": randf() * TAU, "fr": randf_range(1.6, 2.6),
			"mrk": mrk, "x": (float(i) / (N - 1) - 0.5), "ay": 1.0 if randf() < 0.5 else -1.0, "y": start.y})
	var tab: Array = []
	var NT := 6 if uzak < 60.0 else 4
	for i in NT:
		var tb := O.mi(v, "taban", _boya("taban"), {"dalga": 0.1, "salinim": 0.05, "akis": 3.0})
		kok.add_child(tb)
		tab.append({"mi": tb, "x": (float(i) / (NT - 1) - 0.5), "y": start.y})
	# nefes: ağızdan merkezden iki yana açılan yelpaze
	var nef := O.mi(v, "nefes", _boya("nefes"), {"dalga": 0.08, "salinim": 0.25, "akis": 4.5, "ton_kay": 0.1})
	O.sahne().add_child(nef)
	var isk := O.isik(kok, 7.0, 70.0)
	var ses := Y.dongu_ses(kok, "fire", 0.55, 0.9)
	var bas: MeshInstance3D = null
	if uzak < 40.0:
		bas = Y.isi(Vector2(1, 1))
		kok.add_child(bas)
	var kv := O.mi(v, "kivrim", F, {"dalga": 0.2, "salinim": 0.5, "akis": 2.6, "ton_kay": 0.15})
	kv.visible = false
	kok.add_child(kv)
	var st := {"yama": 0, "kor": 0.0}
	var nefw = O.zb(nef)   # nefes bitince silinir, atan ölebilir: doğrudan yakalanmaz
	var cw = O.zb(c)
	O.surec(kok, DUR + SON, func(x: float):
		var k := minf(1.0, x / DUR)
		var reach := 6.0 + minf(1.0, k * 1.25) * 59.0
		var w := lerpf(5.0, 80.0, minf(1.0, k * 1.5))
		var h := lerpf(4.0, 26.0, minf(1.0, k * 1.7))
		var bit := clampf((x - DUR) / SON, 0.0, 1.0)   # 0 sürüyor, 1 bitti
		var dt := 1.0 / maxf(1.0, Engine.get_frames_per_second())
		var cam := kok.get_viewport().get_camera_3d()
		for e in perde:
			var mi = e["mi"]
			var px: float = float(e["x"]) * w
			var wp := start + d * reach + side * px
			e["y"] = lerpf(float(e["y"]), Y.zemin(wp), 1.0 - exp(-8.0 * dt))
			# bitiş: kenardan merkeze doğru alçalır (dış perdeler önce)
			var gec := clampf(bit * 1.6 - float(e["mrk"]) * 0.6, 0.0, 1.0)
			var dal := 1.0 + 0.12 * sin(x * float(e["fr"]) * TAU * 0.5 + float(e["ev"]))
			var sy := h / 10.5 * float(e["hf"]) * dal * (1.0 - 0.85 * gec)
			mi.position = Vector3(px, float(e["y"]) - start.y - 0.3, -reach)
			mi.scale = Vector3(float(e["ay"]) * (w / N) / 7.4 * 1.18, maxf(0.05, sy), maxf(0.6, h / 12.0))
			mi.set_instance_shader_parameter("isi", 1.0 - 0.35 * k - 0.4 * gec)
			# kameranın önündeki perde opaklaşmaz: yalnız kameraya yakın perde kesik kenarla açılır
			var yakin := 0.0
			if cam:
				var cd := cam.global_position.distance_to(wp + Vector3.UP * h * 0.4)
				yakin = clampf((9.0 - cd) / 9.0, 0.0, 0.85)
			mi.set_instance_shader_parameter("sonum", maxf(gec * gec, yakin))
		for e in tab:
			var mi = e["mi"]
			var px: float = float(e["x"]) * w * 0.92
			var wp := start + d * reach + side * px
			e["y"] = lerpf(float(e["y"]), Y.zemin(wp), 1.0 - exp(-8.0 * dt))
			mi.position = Vector3(px, float(e["y"]) - start.y - 0.2, -reach + 0.6)
			mi.scale = Vector3((w / NT) / 8.4 * 1.15, minf(0.8, 0.3 + h / 24.0), minf(1.0, 0.4 + h / 20.0))
			mi.set_instance_shader_parameter("sonum", clampf(bit * 1.3 - 0.1, 0.0, 1.0))
		# nefes: ağza bağlı, erim kadar uzar (en fazla 12 m), önce merkez sonra iki yana açılır; nefes biterken söner
		var nf = nefw.get_ref()
		var c2 = cw.get_ref()
		if is_instance_valid(nf):
			if pj.live(c2) and x < DUR:
				nf.global_position = Jutsu._mouth(c2) + d * 0.2
				nf.global_basis = Basis(side, Vector3.UP, -d)
				var ac := clampf(x / 0.45, 0.0, 1.0)
				nf.scale = Vector3(0.25 + 0.75 * ac * ac, 1.0 + k * 0.6, minf(1.2, (reach - 2.0) / 10.0))
				nf.set_instance_shader_parameter("sonum", clampf((x - DUR + 0.6) / 0.6, 0.0, 1.0))
			else:
				nf.queue_free()
		# son sıcak kıvrım: merkezde, bitişin ikinci yarısında yukarı taşar ve devrilir
		if bit > 0.25:
			kv.visible = true
			var u := clampf((bit - 0.25) / 0.75, 0.0, 1.0)
			kv.position = Vector3(0, Y.zemin(start + d * reach) - start.y - 0.3, -reach)
			kv.scale = Vector3.ONE * (h / 12.0) * (0.3 + 0.9 * sin(u * PI * 0.5))
			kv.set_instance_shader_parameter("kivir", 1.5 * u)
			kv.set_instance_shader_parameter("isi", 1.0 - 0.5 * u)
			kv.set_instance_shader_parameter("sonum", clampf((u - 0.45) / 0.55, 0.0, 1.0))
		if isk:
			isk.position = Vector3(0, h * 0.4, -reach)
			isk.light_energy = 7.0 * (1.0 - bit)
		if bas:
			bas.position = Vector3(0, h * 0.5, -reach + 1.0)
			bas.scale = Vector3(w * 0.7, h * 1.1, 1.0)
			bas.set_instance_shader_parameter("guc", 1.0 - bit)
		if bit > 0.6:
			Y.sus(ses, 0.4)
		# arkada kalan alçak alev artığı + uzamış yanık (eski yama mesafeleri 8 / 17 / 27 / 38 / 50 m)
		var dz := [8.0, 17.0, 27.0, 38.0, 50.0]
		if int(st["yama"]) < dz.size() and reach > float(dz[st["yama"]]) + 5.0:
			var u := float(dz[st["yama"]])
			st["yama"] += 1
			for sx in [-1.0, 0.0, 1.0]:
				var q := start + d * u + side * float(sx) * u * 0.5
				_artik(v, q, 1.0 + u * 0.02, DUR + 5.0 - x, d)
				Y.iz((v["t"] as Dictionary).get("yanik"), q, 15.0 + u * 0.25, (15.0 + u * 0.25) * 1.3, 12.0, d)
		# cephe boyunca közler (yakında)
		st["kor"] += dt
		if st["kor"] > 0.2 and x < DUR and uzak < 70.0:
			st["kor"] = 0.0
			var cen := start + d * reach + Vector3.UP * h * 0.3
			var kr := Y.zerre_at(cen, 20, 1.0, Vector3.UP + d * 0.5, 40.0, 6.0, 16.0, ["FFE458", "FF7214", "B91E0B"], -3.0)
			(kr.process_material as ParticleProcessMaterial).emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
			(kr.process_material as ParticleProcessMaterial).emission_box_extents = Vector3(3, 3, 3) + side.abs() * w * 0.4)


## Alçak, geniş yanan zemin öbeği (suda tutuşmaz → buhar halkası)
static func _artik(v: Dictionary, q: Vector3, olcek: float, sn: float, d: Vector3) -> void:
	var wl := Y.su(q, olcek * 3.0)
	if not is_nan(wl):
		WaterWaves.react(Vector3(q.x, wl, q.z), 3.0, "fire")
		return
	var a := O.mi(v, "artik", _boya("taban"), {"dalga": 0.06, "salinim": 0.12, "akis": 2.0})
	O.sahne().add_child(a)
	a.global_position = Vector3(q.x, Y.zemin(q), q.z)
	a.rotation.y = atan2(-d.x, -d.z) + randf_range(-0.4, 0.4)
	var sc := olcek * 1.5
	O.surec(a, maxf(1.0, sn), func(x: float):
		var u := clampf(x / 0.3, 0.0, 1.0)
		a.scale = Vector3(sc, sc * (0.4 + 0.6 * u) * (1.0 + 0.06 * sin(x * 9.0)), sc)
		a.set_instance_shader_parameter("isi", 1.0 - 0.5 * clampf(x / sn, 0.0, 1.0))
		a.set_instance_shader_parameter("sonum", clampf((x - sn + 0.8) / 0.8, 0.0, 1.0)))
