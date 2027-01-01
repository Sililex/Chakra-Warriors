extends RefCounted
## Fūton: Hanachiri Mai v2 (Fūton rehberi kart 031, palet D): yaprakların arasına saklanan kesik.
## Oynanış eskisiyle birebir (futon_g7.futon_hanachiri_mai): meşguliyet 1.0, saç / kumaş savrulması, 8 isabet k * 0.07 sn arayla
## yol boyunca 2.0 + k * 1.6 m önde, yarıçap 2.0 + k * 0.2, hasar 0.18, savurma 3, kanama 1.0; 0.9 sn'de yerde kalan iz.
## Görsel: plan/blender/futon/v2/futon_hanachiri_mai.py → data/fx_futon_hanachiri_mai.bin.
## Hazırlık: kesiğin yolu boyunca yerdeki gevşek yapraklar kesik gelmeden hemen önce kalkar (orman yeşili / kuru zeminde kuru yaprak).
## Etkin: yapraklar eksen çevresinde dışa açılan sarmalda döner; ince kesici hilal ortadan geçer (yapraksız zeminde de seçilir).
## Temas: hilal bir yaprağa ulaşınca yaprak ikiye ayrılır, yarılar kesik düzleminin iki yanına açılıp ağır ağır süzülerek düşer.
## Bitiş: yerde ince kesik çizgisi + çim yol boyunca yatar; toz tehlike alanından az belirgin. Her hareket her karede (60+ kare/sn).

const ID := "futon_hanachiri_mai"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const YESIL := ["4F7F2E", "7FA544", "B99A35", "5F8A3A"]
const KURU := ["9C7647", "B8915E", "7D5C3A", "C9A873"]
const ROLL := 0.38   # kesik düzleminin yatıklığı (rad): yarılar bu düzlemin iki yanına ayrılır

static var _yap_mat := {}


static func _mat(hex: String) -> StandardMaterial3D:
	if not _yap_mat.has(hex):
		var m := StandardMaterial3D.new()
		m.vertex_color_use_as_albedo = true
		m.albedo_color = Color(hex)
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
		m.diffuse_mode = BaseMaterial3D.DIFFUSE_TOON
		m.specular_mode = BaseMaterial3D.SPECULAR_DISABLED
		m.roughness = 0.9
		m.backlight_enabled = true
		m.backlight = Color(0.35, 0.4, 0.2)
		_yap_mat[hex] = m
	return _yap_mat[hex]


## Katı parça (yaprak): kendi meshi, ışık alan malzeme (örnek değişkeni yok)
static func _kati(v: Dictionary, ad: String, mat: Material) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = (v.get("m", {}) as Dictionary).get(ad)
	m.material_override = mat
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return m


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 1.0)
	var d: Vector3 = pj.fwd(c, t)
	var o: Vector3 = c.global_position + Vector3.UP * 1.2
	Dangle.gust(o + d * 7.0, d * 28.0, 8.4, 0.7)
	var tut := {"c": c}   # gecikmeli lambdalar düğümü doğrudan yakalamaz (silinmiş yakalama hatası)
	for k in 8:
		pj.after(k * 0.07, func():
			if not is_instance_valid(tut["c"]):
				return
			var cc = tut["c"]
			var q = cc.global_position + Vector3.UP * 1.2 + d * (2.0 + k * 1.6)
			pj.hit(cc, q, 2.0 + k * 0.2, pj.inf(cc, ID, 0.18, {"knock": 3.0, "kind": "light", "element": "fuuton", "bleed": 1.0}))
			var g: Vector3 = pj.gp(q)
			O.YI.ekle(g, 1.6 + k * 0.15, O.YI.RUZGAR, 1.4, d, 0.9))
	if not v.is_empty():
		_gorsel(pj, v, o, d)
	pj.after(0.9, func():
		if not v.is_empty():
			_kalan(pj, v, o, d))
	Sfx.play("wind", c.global_position, 1.1)
	Sfx.play("th_leaves", o + d * 3.0, 1.0, 0.8)


## Kesik hattı: o + d * s; hilal s = 2.0 + t / 0.07 * 1.6 (isabetlerle aynı ritim)
static func _s_of(t: float) -> float:
	return 2.0 + t / 0.07 * 1.6


static func _t_of(s: float) -> float:
	return maxf(0.0, (s - 2.0) / 1.6 * 0.07)


static func _gorsel(pj, v: Dictionary, o: Vector3, d: Vector3) -> void:
	var uzak := O.kamera_uzak(o + d * 6.0)
	var yap: bool = FutonLib.has_leaves(o)
	var renk: Array = YESIL if yap else KURU
	var sag := d.cross(Vector3.UP).normalized()
	var yuk := sag.cross(d).normalized()
	# kesik düzlemi: d + yatık yan eksen; normali yarıların ayrılma yönü
	var yan_k := sag.rotated(d, ROLL)
	var kn := yan_k.cross(d).normalized()
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = o
	# ---- hilal
	var yay := O.mi(v, "yay", O.akim("D"), {"yuru": 0.0, "akis": 7.0, "bosluk": 0.08, "salinim": 0.0})
	kok.add_child(yay)
	yay.visible = false
	# ---- yapraklar: yol boyunca yerden kalkar
	var adet := 22 if uzak < 15.0 else (14 if uzak < 40.0 else 8)
	var yl: Array = []
	for i in adet:
		var s := lerpf(1.6, 13.4, (i + randf_range(0.0, 0.8)) / adet)
		var yan := randf_range(-2.2, 2.2)
		var g: Vector3 = pj.gp(o + d * s + sag * yan)
		var mi := _kati(v, "yaprak%d" % (i % 3), _mat(renk[i % renk.size()]))
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if uzak < 15.0 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.scale = Vector3.ONE * randf_range(0.9, 1.3)
		kok.add_child(mi)
		mi.global_position = g + Vector3.UP * 0.03
		mi.rotation = Vector3(randf_range(-0.3, 0.3), randf() * TAU, randf_range(-0.3, 0.3))
		var tk := _t_of(s)
		yl.append({"mi": mi, "s": s, "g": g, "t0": maxf(0.0, tk - 0.32), "tk": tk, "a": randf() * TAU,
			"r": randf_range(0.7, 2.0), "w": randf_range(9.0, 14.0) * (1.0 if i % 2 == 0 else -1.0),
			"don": Vector3(randf_range(-9, 9), randf_range(-12, 12), randf_range(-9, 9)), "kes": false, "y": []})
	var son := {"yer": 0.0, "t": 0.0}
	O.surec(kok, 3.4, func(t: float):
		var dt := clampf(t - float(son["t"]), 0.0, 0.1)
		son["t"] = t
		# hilal: ilk 0.06 sn'de ortadan uçlara açılır, 0.5-0.62 sn arasında uçtan söner
		var s := _s_of(t)
		if t < 0.62:
			yay.visible = true
			var kf := clampf(t / 0.07, 0.0, 7.0)
			yay.global_position = o + d * s
			yay.global_basis = Basis.looking_at(d, yuk).rotated(d, ROLL).scaled(Vector3.ONE * (2.0 + kf * 0.2) / 1.25)
			yay.set_instance_shader_parameter("yuru", clampf(t / 0.06, 0.0, 1.0) * 2.0)
			yay.set_instance_shader_parameter("sonum", clampf((t - 0.5) / 0.12, 0.0, 1.0))
		else:
			yay.visible = false
		# geçtiği yerde alçak, soluk toz (tehlike alanından az belirgin)
		if t - float(son["yer"]) > 0.14 and t < 0.56 and uzak < 40.0:
			son["yer"] = t
			var gp: Vector3 = pj.gp(o + d * s)
			var gc := FutonLib.ground_col(gp)
			var z := O.zerre(5 if uzak < 15.0 else 2, 0.8, d + Vector3.UP * 0.4, 40.0, 1.0, 2.6, [gc.to_html(false), gc.darkened(0.25).to_html(false)])
			O.sahne().add_child(z)
			z.global_position = gp + Vector3.UP * 0.1
			z.get_tree().create_timer(1.4).timeout.connect(z.queue_free)
		for e in yl:
			_yaprak(e, t, dt, o, d, sag, yuk, kn, v))


## Tek yaprak: yerde → (t0) kalkar → sarmalda dönerek dışa açılır → (tk) hilal değince ikiye ayrılır → yarılar süzülüp düşer
static func _yaprak(e: Dictionary, t: float, dt: float, o: Vector3, d: Vector3, sag: Vector3, yuk: Vector3, kn: Vector3, v: Dictionary) -> void:
	var mi = e["mi"]
	if not e["kes"]:
		if not is_instance_valid(mi):
			return
		var t0: float = e["t0"]
		if t < t0:
			return
		var u := clampf((t - t0) / 0.32, 0.0, 1.0)
		var a: float = float(e["a"]) + float(e["w"]) * (t - t0)
		var r: float = lerpf(0.25, float(e["r"]), u * u * (3.0 - 2.0 * u))   # dışa açılan sarmal
		var eks: Vector3 = o + d * (float(e["s"]) - 0.6 * (1.0 - u))
		var hedef := eks + (sag * cos(a) + yuk * sin(a)) * r
		var g: Vector3 = e["g"]
		var kalk := clampf((t - t0) / 0.12, 0.0, 1.0)
		mi.global_position = g.lerp(hedef, kalk * kalk * (3.0 - 2.0 * kalk))
		mi.rotation += Vector3(e["don"]) * dt
		if t >= float(e["tk"]):
			e["kes"] = true
			var p = mi.global_position
			var b = mi.global_basis
			var sc = mi.scale
			var mat = mi.material_override
			var kok = mi.get_parent()
			mi.queue_free()
			for k in 2:
				var h := _kati(v, "yarim_s" if k == 0 else "yarim_g", mat)
				kok.add_child(h)
				h.global_basis = b
				h.scale = sc
				h.global_position = p
				var yon := kn * (1.0 if k == 0 else -1.0)
				e["y"].append({"mi": h, "vel": yon * randf_range(1.6, 2.4) + d * randf_range(0.8, 1.6), "evre": randf() * TAU,
					"don": Vector3(randf_range(-4, 4), randf_range(-3, 3), randf_range(-4, 4)), "yer": FutonLib.floor_at(p).y})
		return
	# kesilmiş yarılar: hava direnciyle yavaşlar, ağır ağır süzülür (yaprak salınımı), yere yatar; sonda küçülüp kaybolur
	for h in e["y"]:
		var hm = h["mi"]
		if not is_instance_valid(hm):
			continue
		var vel: Vector3 = h["vel"]
		vel = vel.lerp(Vector3(0, -0.7, 0), clampf(dt * 2.2, 0.0, 1.0))
		h["vel"] = vel
		var sal := sin(t * 5.0 + float(h["evre"])) * 0.9
		var p = hm.global_position + (vel + sag * sal * 0.6) * dt
		var yer: float = h["yer"]
		if p.y <= yer + 0.02:
			p.y = yer + 0.02
			h["vel"] = Vector3.ZERO
		else:
			hm.rotation += Vector3(h["don"]) * dt + Vector3(0, 0, sal * 0.04)
		hm.global_position = p
		if t > 2.9:
			hm.scale = Vector3.ONE * maxf(0.01, 1.0 - (t - 2.9) / 0.45)


## Yerde kalan iz (0.9 sn): kesik hattı boyunca ince, kesik kenarlı çizgi + uzun süre yatık kalan çim; 2.4 sn'de uçtan söner
static func _kalan(pj, v: Dictionary, o: Vector3, d: Vector3) -> void:
	var dy := Vector3(d.x, 0.0, d.z).normalized()
	if dy.length() < 0.1:
		return
	for k in 4:
		var s0 := 2.0 + k * 2.8
		var g: Vector3 = pj.gp(o + d * (s0 + 1.4))
		var iz := O.mi(v, "iz", O.akim("D"), {"akis": 0.0, "bosluk": 0.0, "yuru": 2.0})
		O.sahne().add_child(iz)
		iz.global_position = g + Vector3.UP * 0.04 - dy * 1.4
		iz.global_basis = Basis.looking_at(dy, Vector3.UP) * Basis.from_scale(Vector3(1.6, 1.0, 2.9))
		O.YI.ekle(g, 1.2, O.YI.RUZGAR, 3.0, dy, 0.7)
		O.surec(iz, 2.4, func(x: float):
			iz.set_instance_shader_parameter("sonum", clampf((x - 1.2) / 1.2, 0.0, 1.0)))
