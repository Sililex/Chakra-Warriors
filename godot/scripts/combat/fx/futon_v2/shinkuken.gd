extends RefCounted
## Shinkūken v2 (Fūton rehberi kart 054): kılıçta biriken vakumdan uzun TEK kesik.
## Oynanış eskisiyle birebir (futon_g8.shinkuken): meşguliyet 0.6, hedef 12 m, oyundaki katana 0.8 sn elde, kesme hareketi (slash_a 1.6),
## 0.18 sn sonra 11 m / ±14° / 2 m bölge isabeti (çarpan 1.4, savurma 6, ağır, kanama 5), rüzgâr ıslığı.
## Görsel: plan/blender/futon/v2/shinkuken.py → data/fx_shinkuken.bin (vakum palası uçuk yeşil).
## Hazırlıkta kılıç ağzı boyunca üç ince hava çizgisi toplanır (sessiz); savuruşta yalnız bir uzun ince düzlem ayrılıp 11 m ilerler,
## arkasında zeminde iki yana itilen toz arasında boş bir yarık kalır; gerçek temasta (yalnız vurulan hedefte) kısa metal parıltısı,
## kesik ileri devam eder.

const ID := "shinkuken"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.6)
	var _tt = pj.tg(c, t, 12.0)
	var d = pj.fwd(c, t)
	var m = c.get("model")
	var kilic: Node3D = m.hold_temp("katana", 0.8, "Right") if m != null and m.has_method("hold_temp") else null
	if kilic and not v.is_empty():
		_agiz(v, kilic)
	pj.anim(c, "slash_a", 1.6)
	pj.after(0.18, func():
		if not pj.live(c):
			return
		var o = c.global_position + Vector3.UP * 1.2 + d * 0.6
		var hs = Combat.hit_zone(c, c.global_position, d, 11.0, 14.0, 2.0, pj.inf(c, ID, 1.4, {"knock": 6.0, "kind": "heavy", "element": "fuuton", "bleed": 5.0, "dir": d}))
		if not v.is_empty():
			_yay(v, o, d)
			for h in hs:
				if is_instance_valid(h):
					_parilti(v, h, o)
		Sfx.play("wind", o, 2.0, 0.5))


## Kılıç ağzında toplanan vakum: üç çizgi kökten uca açılır, uçtan içe sıkışır (silah düğümü +Z boyunca)
static func _agiz(v: Dictionary, kilic: Node3D) -> void:
	var a := O.mi(v, "agiz", O.akim("VAKUM"), {"yuru": 0.0, "akis": -10.0, "bosluk": 0.35})
	a.rotation_degrees = Vector3(90, 0, 0)
	kilic.add_child(a)
	O.surec(a, 0.3, func(x: float):
		var u := x / 0.3
		a.set_instance_shader_parameter("yuru", minf(1.05, u * 2.0))
		a.scale = Vector3(lerpf(1.6, 0.6, u), 1.0, lerpf(1.6, 0.6, u))
		a.set_instance_shader_parameter("sonum", clampf((u - 0.75) / 0.25, 0.0, 1.0)))


## Tek kesik: merkezden uçlara açılır, 0.24 sn'de 11 m ilerler, sonra ince kalıp söner; yerde toz iki yana, ortası boş
static func _yay(v: Dictionary, o: Vector3, d: Vector3) -> void:
	var yd := Vector3(d.x, 0.0, d.z)
	yd = yd.normalized() if yd.length() > 0.05 else Vector3.FORWARD
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = o
	kok.global_basis = Basis.looking_at(yd, Vector3.UP)
	var y := O.mi(v, "yay", O.akim("VAKUM"), {"yuru": 0.0, "akis": 14.0, "bosluk": 0.05})
	kok.add_child(y)
	var uzak := O.kamera_uzak(o)
	var g0: Vector3 = FutonLib.floor_at(o)
	var yerde := o.y - g0.y < 2.6
	var yan := yd.cross(Vector3.UP).normalized()
	var adim := [0]
	O.surec(kok, 0.42, func(x: float):
		var u := clampf(x / 0.24, 0.0, 1.0)
		var yol := 11.0 * (1.0 - pow(1.0 - u, 1.6))
		kok.global_position = o + yd * yol
		y.set_instance_shader_parameter("yuru", minf(1.05, x / 0.06))
		y.scale = Vector3(0.75 + 0.45 * u, 1.0, 1.0 + 0.6 * u)
		y.set_instance_shader_parameter("sonum", clampf((x - 0.24) / 0.18, 0.0, 1.0))
		# yer: her ~1.4 m'de iki yanda toz, ortada boş yarık; çim yön boyunca yatar
		if yerde and int(yol / 1.4) > adim[0] and u < 1.0:
			adim[0] = int(yol / 1.4)
			var p: Vector3 = FutonLib.floor_at(kok.global_position)
			if absf(p.y - g0.y) < 3.0:
				O.YI.ekle(p, 1.2, O.YI.RUZGAR, 0.9, yd, 1.0)
				if uzak < 35.0 and adim[0] % 2 == 0:
					var gc: Color = FutonLib.ground_col(p)
					for s in [-1.0, 1.0]:
						var z := O.zerre(5, 0.2, yan * s + Vector3.UP * 0.8, 25.0, 2.0, 4.0, [gc, gc.darkened(0.3)])
						O.sahne().add_child(z)
						z.global_position = p + yan * s * 0.55 + Vector3.UP * 0.1
						z.get_tree().create_timer(1.1).timeout.connect(z.queue_free))


## Metal parıltısı: kesik hedefe vardığı anda (mesafe / hız), göğüs hizasında, kameraya dönük, 0.16 sn
static func _parilti(v: Dictionary, h: Node3D, o: Vector3) -> void:
	var boy := float(h.get("height")) if h.get("height") != null else 1.8
	var gec := clampf(o.distance_to(h.global_position) / 46.0, 0.0, 0.24)
	var hw: WeakRef = weakref(h)
	h.get_tree().create_timer(gec).timeout.connect(func():
		var hh = hw.get_ref()
		if hh == null or not is_instance_valid(hh):
			return
		var p := MeshInstance3D.new()
		p.mesh = (v["m"] as Dictionary).get("parilti")
		p.material_override = O.akim(["8A8F7A", "E8F0D8", "FFFFFF"])
		p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		O.sahne().add_child(p)
		p.global_position = hh.global_position + Vector3.UP * boy * 0.62
		var cam := p.get_viewport().get_camera_3d()
		if cam:
			p.look_at(cam.global_position, Vector3.UP)   # yıldız XY düzleminde: -Z kameraya
		Sfx.play("clink", p.global_position, 1.6, 0.5)
		O.surec(p, 0.16, func(x: float):
			var u := x / 0.16
			p.scale = Vector3.ONE * (0.4 + 1.1 * sin(u * PI))
			p.set_instance_shader_parameter("sonum", clampf((u - 0.5) / 0.5, 0.0, 1.0))))
