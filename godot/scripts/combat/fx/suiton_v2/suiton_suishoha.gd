extends RefCounted
## Suiton: Suishōha v2 (Suiton rehberi kart 072): merkezden her yöne yıkılan çember dalga. Ağızdan dökülen su kullanıcının iki yanından
## dolaşıp arkasında birleşir, oradan dik bir çember dalga kalkar; büyüdükçe tepesi dışa devrilir, içi sakin alçak su kalır;
## 12-14 m'de çöker, çevrede kısa köpük adaları ve geniş ıslak leke kalır. Tepeden tam çember okunur (12 kesintisiz dilim).
## Oynanış eskisiyle birebir (suiton_g3.suishoha): meşguliyet 1.2, 0.25 / 0.43 / 0.61 sn'de 4 / 8 / 12 m (+1) halkalar (0.5 hasar,
## knock 12, launch 4, heavy, dışa doğru), ağızdan aşağı görünmez basınç atışı (hız 18, yarıçap 0.8, 0.2 hasar, ömür 0.3), sarsıntı 0.8.
## Görsel: plan/blender/suiton/v2/suiton_suishoha.py → data/fx_suiton_suishoha.bin. Dalga yarıçapı halka vuruş anlarıyla aynı hızda.

const ID := "suiton_suishoha"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const N := 12

static var _bm: ShaderMaterial


## Ortak su malzemesinin bükülebilen eşi: dilim yay boyunca (yerel X) çembere oturur (bukum = sx² / 2r)
static func _bukum_mat() -> ShaderMaterial:
	if _bm == null:
		var sh := Shader.new()
		sh.code = Game.sh(O.SU_SH.replace("instance uniform float evre = 0.0;", "instance uniform float evre = 0.0;\ninstance uniform float bukum = 0.0;") \
			.replace("vc = COLOR;", "vc = COLOR;\n\tVERTEX.z += bukum * VERTEX.x * VERTEX.x;"))
		_bm = ShaderMaterial.new()
		_bm.shader = sh
		for k in 3:
			_bm.set_shader_parameter("c%d" % k, Color(O.AILE["W"][k]))
		_bm.set_shader_parameter("kopuk_esik", 0.6)
	return _bm


static func _yum(x: float) -> float:
	x = clampf(x, 0.0, 1.0)
	return x * x * (3.0 - 2.0 * x)


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 1.2)
	var at = pj.gp(c.global_position)
	var f: Vector3 = c.face_dir()
	f.y = 0.0
	f = f.normalized() if f.length() > 0.01 else Vector3.FORWARD
	Sfx.play("water", at, 0.6)
	var h := {"c": c}   # gecikmeli işlerde silinmiş düğüm yakalanmasın
	for k in 3:
		pj.after(0.25 + k * 0.18, func():
			var c2 = h["c"]
			if not is_instance_valid(c2):
				return
			var r = 4.0 + k * 4.0
			for e in pj.enemies_near(c2, at, r + 1.0):
				if pj.live(e):
					var d = e.global_position - at
					d.y = 0
					pj.hit(c2, e.global_position + Vector3.UP, e.radius + 0.4, pj.inf(c2, "suiton_suishoha", 0.5, {"knock": 12.0, "launch": 4.0, "kind": "heavy", "element": "suiton", "dir": d.normalized()})))
	var mo: Vector3 = pj._mouth_pos(c)
	var jd: Vector3 = Vector3.DOWN + c.face_dir() * 0.3
	var pr = pj.shot(c, mo, jd, 18.0, null, pj.inf(c, "suiton_suishoha", 0.2, {"element": "suiton"}), null, false, 0.3)
	pr.radius = 0.8
	pj.shake(0.8)
	if not v.is_empty():
		_dokum(pj, c, v, mo, jd)
		_dalga(v, at, f)


## Ağızdan yere dökülen sütun (ağzı izler) 0-0.55 sn
static func _dokum(pj, c: Node3D, v: Dictionary, mo: Vector3, jd: Vector3) -> void:
	var h := {"c": c}
	var m := O.mi(v, "dokum", O.su("W"), {"dalga": 0.03, "akis": 4.0, "salinim": 0.03})
	O.sahne().add_child(m)
	var yer: Vector3 = pj.gp(mo + jd.normalized() * 1.5)
	O.surec(m, 0.55, func(x: float):
		var cc = h["c"]
		var a: Vector3 = pj._mouth_pos(cc) if is_instance_valid(cc) and pj.live(cc) else mo
		var hedef := yer + (a - mo) * Vector3(1, 0, 1)
		var boy := maxf(0.2, a.distance_to(hedef))
		m.global_position = a
		if a.distance_to(hedef) > 0.05:
			m.look_at(hedef, Vector3.RIGHT if absf((hedef - a).normalized().y) > 0.95 else Vector3.UP)
		var ac := _yum(x / 0.09)
		m.scale = Vector3(0.6 + 0.4 * ac, 0.6 + 0.4 * ac, boy * maxf(0.05, ac))
		m.set_instance_shader_parameter("sonum", clampf((x - 0.32) / 0.23, 0.0, 1.0)))


static func _dalga(v: Dictionary, at: Vector3, f: Vector3) -> void:
	var uzak := O.kamera_uzak(at)
	var W := O.su("W")
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at
	kok.look_at(at + f, Vector3.UP)
	# yer akışı: önden iki yana dolaşır, arkada birleşir (A önde yüksek: sonum 1 → 0 önden açar)
	var ak := O.mi(v, "akis", W, {"dalga": 0.02, "akis": 3.0, "sonum": 1.0})
	kok.add_child(ak)
	# iç sakin halka
	var ic := O.mi(v, "ic", W, {"dalga": 0.02, "akis": 0.6, "kopuk": 0.0, "sonum": 1.0})
	kok.add_child(ic)
	ic.position.y = 0.02
	# çember dalga: 12 dilim (3 çeşit sırayla, dönük), her biri kendi açısında
	var BM := _bukum_mat()
	var dil := []
	for i in N:
		var m := O.mi(v, "dalga%d" % (i % 3), BM, {"dalga": 0.06, "akis": 2.4, "salinim": 0.1, "kopuk": 1.0})
		kok.add_child(m)
		dil.append([m, (float(i) + randf_range(-0.08, 0.08)) / N * TAU])
	var durum := {"ada": false, "isl": false, "dm": false}
	O.surec(kok, 2.4, func(x: float):
		ak.set_instance_shader_parameter("sonum", clampf(1.0 - (x - 0.04) / 0.22, 0.0, 1.0) if x < 0.3 else clampf((x - 0.3) / 0.3, 0.0, 1.0))
		# yarıçap: vuruş halkalarıyla aynı (0.25 → 4 m, 0.43 → 8, 0.61 → 12), sonra yavaşlar
		var r := 4.0 + (x - 0.25) * 22.2 if x < 0.61 else 12.0 + (x - 0.61) * 9.0
		r = maxf(1.2, r)
		var gor := x > 0.07 and x < 1.0
		var hs := 0.25 + 0.75 * _yum((x - 0.08) / 0.17) if x < 0.25 else lerpf(1.0, 0.8, clampf((x - 0.25) / 0.35, 0.0, 1.0)) - 0.4 * _yum((x - 0.6) / 0.3)
		var egim := -0.38 * _yum((x - 0.3) / 0.4)
		var son := clampf((x - 0.62) / 0.3, 0.0, 1.0)
		var sx := 2.0 * r * sin(PI / N) * 1.12
		for e in dil:
			var m: MeshInstance3D = e[0]
			m.visible = gor
			if not gor:
				continue
			var th: float = e[1]
			var dis := Vector3(cos(th), 0.0, sin(th))
			m.transform = Transform3D(Basis.looking_at(dis, Vector3.UP).rotated(dis.cross(Vector3.UP).normalized(), egim) \
				* Basis.from_scale(Vector3(sx, maxf(0.05, hs), 1.0)), dis * r)
			m.set_instance_shader_parameter("bukum", sx * sx / (2.0 * r))
			m.set_instance_shader_parameter("sonum", son)
		ic.visible = x > 0.12
		ic.scale = Vector3(maxf(0.5, r - 1.6), 1.0, maxf(0.5, r - 1.6))
		ic.set_instance_shader_parameter("sonum", clampf(1.0 - (x - 0.12) / 0.15, 0.0, 1.0) if x < 0.5 else clampf((x - 0.5) / 0.9, 0.0, 1.0))
		if x > 0.4 and not durum["dm"]:
			durum["dm"] = true
			if uzak < 40.0:
				for k in 6:
					var a := k / 6.0 * TAU + randf_range(-0.3, 0.3)
					var dp := Vector3(cos(a), 0.0, sin(a))
					var dm := O.damla(10 if uzak < 20.0 else 5, 1.5, Vector3(0, 1, 0) + dp * 0.8, 35.0, 4.0, 8.0, ["C3F4FA", "289BBF"])
					kok.add_child(dm)
					dm.position = dp * (r + 0.5) + Vector3.UP * 2.2
					dm.get_tree().create_timer(1.4).timeout.connect(dm.queue_free)
		if x > 0.72 and not durum["ada"]:
			durum["ada"] = true
			_adalar(v, W, at, uzak)
		if x > 0.9 and not durum["isl"]:
			durum["isl"] = true
			_islak(v, at))
	Sfx.play("water", at, 0.45, 0.8)


## Çevrede kalan kısa köpük adaları (12-15 m), 1.4 sn'de kırılarak söner
static func _adalar(v: Dictionary, W: Material, at: Vector3, uzak: float) -> void:
	var n := 14 if uzak < 30.0 else 7
	for k in n:
		var a := k / float(n) * TAU + randf_range(-0.2, 0.2)
		var rr := randf_range(12.0, 15.0)
		var p := at + Vector3(cos(a), 0.0, sin(a)) * rr
		var m := O.mi(v, "kopuk%d" % (k % 2), W, {"dalga": 0.02, "akis": 0.4, "kopuk": 1.0})
		O.sahne().add_child(m)
		m.global_position = Vector3(p.x, Game.jutsu_floor_at(p).y + 0.03, p.z)
		m.rotation.y = randf() * TAU
		var b := randf_range(0.8, 1.5)
		O.surec(m, 1.6, func(x: float):
			m.scale = Vector3(b * (1.0 + 0.3 * x), 1.0, b * (1.0 + 0.3 * x))
			m.set_instance_shader_parameter("sonum", clampf((x - 0.4) / 1.2, 0.0, 1.0)))


static func _islak(v: Dictionary, at: Vector3) -> void:
	var tx = (v.get("t", {}) as Dictionary).get("islak")
	if tx == null:
		return
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = tx
	dc.size = Vector3(22.0, 3.0, 22.0)
	dc.cull_mask = 0xFFFFF
	O.sahne().add_child(dc)
	dc.global_position = at + Vector3.UP * 0.6
	dc.rotation.y = randf() * TAU
	var tw := dc.create_tween()
	tw.tween_interval(3.5)
	tw.tween_property(dc, "modulate:a", 0.0, 1.5)
	tw.tween_callback(dc.queue_free)
