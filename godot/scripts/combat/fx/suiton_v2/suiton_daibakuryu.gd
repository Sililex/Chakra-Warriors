extends RefCounted
## Suiton: Daibakuryū no Jutsu v2 (Suiton rehberi kart 073): daralan vadiden koşar gibi hızlanan ileri sel. Kullanıcının arkasından
## iki yan sırt arasında toplanan su öne akar; beş basınç cephesi (gerçek mermiler) öne eğik kabaran başlarla ilerler, gövde onların
## arkasında uzar, yan duvarlarda geri dönen kısa girdaplar döner. Yalnız gerçek duvar temasında su duvara tırmanıp üstünden aşar;
## açık alanda cephe alçak bir taçla söner. Sel arkadan çekilir, uzun ıslak iz kalır.
## Oynanış eskisiyle birebir (suiton_g4.daibakuryu): meşguliyet 1.0, 0.05 sn arayla 5 atış (yan aralık 1.6, göğüs hizası), hız 24,
## yarıçap 1.2, ömür 1.1, 0.35 hasar, knock 14, launch 2, heavy, "water" sesi.
## Görsel: plan/blender/suiton/v2/suiton_daibakuryu.py → data/fx_suiton_daibakuryu.bin

const ID := "suiton_daibakuryu"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")


static func _yum(x: float) -> float:
	x = clampf(x, 0.0, 1.0)
	return x * x * (3.0 - 2.0 * x)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 1.0)
	var d: Vector3 = pj.fwd(c, t)
	var f := Vector3(d.x, 0.0, d.z)
	f = f.normalized() if f.length() > 0.01 else Vector3.FORWARD
	var side := d.cross(Vector3.UP).normalized()
	var g0: Vector3 = pj.gp(c.global_position)
	var sel := {"cephe": [], "uzak": 0.0, "bitti": 0, "h": c}
	if not v.is_empty():
		_govde(v, g0 - f * 1.5, f, sel)
	for k in 5:
		var off = (k - 2) * 1.6
		pj.after(k * 0.05, func():
			var cc = sel["h"]
			if not is_instance_valid(cc) or not pj.live(cc):
				sel["bitti"] += 1
				return
			var pr = pj.shot(cc, cc.global_position + Vector3.UP * 0.8 + side * off, d, 24.0, null, pj.inf(cc, "suiton_daibakuryu", 0.35, {"knock": 14.0, "launch": 2.0, "kind": "heavy", "element": "suiton", "dir": d}), null, false, 1.1)
			pr.radius = 1.2
			if v.is_empty():
				return
			var lob := O.mi(v, "lob%d" % (k % 2), O.su("W"), {"dalga": 0.06, "akis": 3.5, "salinim": 0.07, "kopuk": 1.0})
			lob.position = Vector3(0, -0.8, 0.4)
			lob.scale = Vector3(0.6, 0.5, 0.6)
			pr.add_child(lob)
			var tut := {"pr": pr, "lob": lob, "yas": 0.0}
			sel["cephe"].append(tut)
			pr.on_tick = func(p, dt: float) -> void:
				tut["yas"] += dt
				var u := _yum(tut["yas"] / 0.25)
				var lb = tut["lob"]
				if is_instance_valid(lb):
					lb.scale = Vector3(0.6 + 0.4 * u, 0.5 + 0.5 * u, 0.6 + 0.5 * u)   # hızlanırken baş kabarır
				sel["uzak"] = maxf(float(sel["uzak"]), (p.global_position - g0).dot(f))
			pr.on_hit = func(at: Vector3, hedef: Node3D) -> void:
				sel["bitti"] += 1
				var lb = tut["lob"]
				tut["lob"] = null
				var duvar: bool = hedef == null and is_instance_valid(tut["pr"]) and float(tut["pr"].life) > 0.0 and at.y - Game.terrain_height(at.x, at.z) > 0.45
				_son(v, lb, at, f, duvar, hedef != null))
	Sfx.play("water", c.global_position, 0.6)


## Sel gövdesi + yan girdaplar; cephe uzaklığını her kare izler, bütün cepheler bitince arkadan çekilir
static func _govde(v: Dictionary, g0: Vector3, f: Vector3, sel: Dictionary) -> void:
	var W := O.su("W")
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = g0 + Vector3.UP * 0.03
	kok.look_at(kok.global_position + f, Vector3.UP)
	var yt := O.mi(v, "yatak", W, {"dalga": 0.05, "akis": 5.0, "kopuk": 1.0})
	kok.add_child(yt)
	yt.scale = Vector3(0.55, 0.6, 1.0)
	var uzak := O.kamera_uzak(g0)
	var gd := []
	var drm := {"cek": -1.0, "boy": 1.0, "gd": 0}
	Sfx.play("waterfall", g0 + f * 6.0, 1.1, 0.6)
	O.surec(kok, 4.0, func(x: float):
		# toplanma 0-0.2 sn: iki sırt arasında su kabarır, sonra cephe uzaklığına uzar
		var top := _yum(x / 0.2)
		var hedef_boy := maxf(2.5, float(sel["uzak"]) + 1.5 + 1.0)
		drm["boy"] = maxf(float(drm["boy"]), lerpf(2.5, hedef_boy, top))
		var boy: float = drm["boy"]
		yt.scale = Vector3(0.55 + 0.45 * top, 0.6 + 0.4 * top, boy)
		# girdaplar: gövde uzadıkça yan duvarlarda
		while int(drm["gd"]) < 6 and boy > 5.0 + 6.0 * int(drm["gd"]) and uzak < 45.0:
			var i := int(drm["gd"])
			drm["gd"] = i + 1
			var g := O.mi(v, "girdap", W, {"dalga": 0.03, "akis": 2.0, "kopuk": 1.0})
			kok.add_child(g)
			var sg := -1.0 if i % 2 == 0 else 1.0
			var dz := 5.0 + 6.0 * i
			g.position = Vector3(sg * (4.3 - 1.0 * clampf(dz / boy, 0.0, 1.0)) * 0.85, 0.45, -dz)
			g.scale = Vector3.ONE * randf_range(0.8, 1.15)
			gd.append([g, sg])
		for e in gd:
			var g: MeshInstance3D = e[0]
			g.rotation.y = -float(e[1]) * 3.2 * x   # akışa karşı geri dönen girdap
		# bütün cepheler bitti (ya da süre): sel arkadan çekilir
		if float(drm["cek"]) < 0.0 and (int(sel["bitti"]) >= 5 or x > 2.6):
			drm["cek"] = x
			_islak(v, g0, f, boy)
		var cs := 0.0 if float(drm["cek"]) < 0.0 else clampf((x - float(drm["cek"])) / 0.9, 0.0, 1.0)
		yt.set_instance_shader_parameter("sonum", cs)
		for e in gd:
			(e[0] as GeometryInstance3D).set_instance_shader_parameter("sonum", clampf(cs * 1.4, 0.0, 1.0))
		if cs >= 1.0:
			kok.visible = false)


## Cephe sonu: duvar → tırmanıp üstünden aşan perde + bas; açık alan / hedef → alçak taç; baş yerinde çöker
static func _son(v: Dictionary, lb, at: Vector3, f: Vector3, duvar: bool, hedefe: bool) -> void:
	var W := O.su("W")
	if lb != null and is_instance_valid(lb):
		var gt: Transform3D = lb.global_transform
		lb.get_parent().remove_child(lb)
		O.sahne().add_child(lb)
		lb.global_transform = gt
		var s0: Vector3 = lb.scale
		O.surec(lb, 0.45, func(x: float):
			lb.scale = s0 * Vector3(1.0 + 0.4 * x, 1.0 - 0.6 * x, 1.0 - 0.3 * x)
			lb.set_instance_shader_parameter("sonum", clampf(x / 0.45, 0.0, 1.0)))
	var yer := Game.jutsu_floor_at(at)
	if duvar:
		var m := O.mi(v, "tirmanis", W, {"dalga": 0.05, "akis": 4.0, "salinim": 0.06, "kopuk": 1.0})
		O.sahne().add_child(m)
		m.global_position = Vector3(at.x, yer.y, at.z)
		m.look_at(m.global_position + f, Vector3.UP)
		O.surec(m, 1.1, func(x: float):
			var u := _yum(x / 0.35)
			m.scale = Vector3(1.0, maxf(0.05, u), 0.6 + 0.4 * u)
			m.set_instance_shader_parameter("sonum", clampf((x - 0.5) / 0.6, 0.0, 1.0)))
		var dm := O.damla(14, 1.2, Vector3.UP - f * 0.4, 40.0, 3.0, 7.0, ["C3F4FA", "289BBF"])
		O.sahne().add_child(dm)
		dm.global_position = at + Vector3.UP * 1.5
		dm.get_tree().create_timer(1.3).timeout.connect(dm.queue_free)
		Sfx.play("boom", at, 0.55, 0.45)
		Sfx.play("water", at, 0.5, 0.8)
	else:
		var m := O.mi(v, "tac", W, {"dalga": 0.04, "akis": 1.5, "kopuk": 1.0})
		O.sahne().add_child(m)
		m.global_position = Vector3(at.x, yer.y + 0.02, at.z)
		var b := 1.4 if hedefe else 1.1
		O.surec(m, 0.6, func(x: float):
			var u := _yum(x / 0.2)
			m.scale = Vector3(b * (0.6 + 0.8 * x), maxf(0.05, u * (1.0 - 0.6 * x)), b * (0.6 + 0.8 * x))
			m.set_instance_shader_parameter("sonum", clampf((x - 0.2) / 0.4, 0.0, 1.0)))


static func _islak(v: Dictionary, g0: Vector3, f: Vector3, boy: float) -> void:
	var tx = (v.get("t", {}) as Dictionary).get("islak")
	if tx == null:
		return
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = tx
	dc.size = Vector3(9.5, 3.0, boy)
	dc.cull_mask = 0xFFFFF
	O.sahne().add_child(dc)
	dc.global_position = g0 + f * (boy * 0.5) + Vector3.UP * 0.8
	dc.look_at(dc.global_position + f, Vector3.UP)
	var tw := dc.create_tween()
	tw.tween_interval(4.5)
	tw.tween_property(dc, "modulate:a", 0.0, 1.5)
	tw.tween_callback(dc.queue_free)
