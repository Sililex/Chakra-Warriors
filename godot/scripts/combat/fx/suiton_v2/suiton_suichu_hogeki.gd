extends RefCounted
## Suiton: Suichū Hōgeki v2 (Suiton rehberi kart 008): sopa kancasıyla rakibi havaya kaldırır; dört yandan yerden fışkıran su kolları havadakini döver.
## Oynanış eskisiyle birebir (suiton_g15.suichu_hogeki): hedef 9 m, meşgul 1.4, atılış (2.3 m'den uzaksa 11), hook 1.5; 0.2 sn'de sopa ucunda 2.3 m
## (çarpan 0.6, itme 0, kaldırma 13, ağır, duraklama 0.06); mühür; 0.5 + k·0.13 sn'de dört kol: hedefin 0.8 m üstü (yoksa 2 m önde 3 m yukarı),
## kök 3.2 m yanda yerde; hedef canlıysa vuruş (son kol 1.0 / itme 8 / kaldırma 4, diğerleri 0.45 / 1 / 2.5; ağır, duraklama 0.05) + ıslak 8 sn.
## Görsel: plan/blender/suiton/v2/suiton_suichu_hogeki.py → data/fx_suiton_suichu_hogeki.bin.

const ID := "suiton_suichu_hogeki"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var vb := O.yukle(ID)
	# --- oynanış (eski kayıttan birebir)
	var tt = pj.tg(c, t, 9.0)
	pj.busy(c, 1.4)
	pj._jump_at(c, tt, 0.0, 11.0 if tt and tt.global_position.distance_to(c.global_position) > 2.3 else 1.0)
	var cw = weakref(c)
	var tw = weakref(tt) if tt else null
	pj.anim(c, "hook", 1.5)
	pj.after(0.2, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		Sfx.play("swing_staff", cc.global_position, 1.0)
		var tip = pj._club_tip(cc)
		pj.hit(cc, tip, 2.3, pj.inf(cc, ID, 0.6, {"knock": 0.0, "launch": 13.0, "kind": "heavy", "element": "suiton", "hitstop": 0.06}))
		_kanca(vb, tip, cc.face_dir()))
	pj._yama_seal(c)
	for k in 4:
		pj.after(0.5 + k * 0.13, func():
			var cc = cw.get_ref()
			if cc == null or not pj.live(cc):
				return
			var x = tw.get_ref() if tw else null
			var p: Vector3 = (x.global_position + Vector3.UP * 0.8) if x != null and pj.live(x) else cc.global_position + cc.face_dir() * 2.0 + Vector3.UP * 3.0
			var a = TAU * k / 4.0 + 0.5
			var g: Vector3 = pj.gp(p + Vector3(cos(a), 0, sin(a)) * 3.2)
			var v: Vector3 = p - g
			_kol(vb, g, v)
			Sfx.play("water", g, 0.9 + k * 0.05)
			if x != null and pj.live(x):
				var last = k == 3
				_patla(vb, p, -v.normalized(), 0.7 if not last else 1.0)
				x.take_hit(pj.inf(cc, ID, 1.0 if last else 0.45, {"knock": 8.0 if last else 1.0, "launch": 4.0 if last else 2.5, "kind": "heavy", "element": "suiton", "hitstop": 0.05, "dir": v.normalized()}))
				pj.st(x, "wet", 8.0))


## Kol: yerden hedef noktasına tam uzanacak biçimde ölçeklenir, 0.09 sn'de fırlar, kökten uca çekilerek çözülür
static func _kol(v: Dictionary, g: Vector3, d: Vector3) -> void:
	O.YI.ekle(g, 1.4, O.YI.SU, 5.0, Vector3.ZERO, 0.7)
	var wl := WaterWaves.surface_at(g, 2.0)
	if not is_nan(wl):
		WaterWaves.react(Vector3(g.x, wl, g.z), 2.0, "water")
	if v.is_empty():
		return
	var fl := Vector3(d.x, 0, d.z)
	var yon := fl.normalized() if fl.length() > 0.1 else Vector3.FORWARD
	var sy := maxf(0.5, d.y) / 3.0
	var sz := maxf(0.3, fl.length()) / 3.2
	var n := O.mi(v, "serit", O.su("W"), {"dalga": 0.05, "akis": 6.0})
	O.sahne().add_child(n)
	var b := Basis.looking_at(yon, Vector3.UP)
	O.surec(n, 0.5, func(x: float):
		var u := pow(clampf(x / 0.09, 0.0, 1.0), 0.5)
		n.global_transform = Transform3D(b.scaled(Vector3(1.0, sy * u, sz * u)), g)
		n.set_instance_shader_parameter("sonum", clampf((x - 0.18) / 0.3, 0.0, 1.0)))
	if O.kamera_uzak(g) < 35.0:
		var dm := O.damla(14, 0.6, Vector3.UP, 30.0, 3.0, 6.0, ["C3F4FA", "289BBF"], false)
		O.sahne().add_child(dm)
		dm.global_position = g + Vector3.UP * 0.3
		dm.emitting = true
		dm.get_tree().create_timer(1.0).timeout.connect(dm.queue_free)


static func _patla(v: Dictionary, p: Vector3, d: Vector3, s: float) -> void:
	if v.is_empty():
		return
	var n := O.mi(v, "patla", O.su("W"), {"dalga": 0.03, "akis": 2.0})
	O.sahne().add_child(n)
	var yan := d.cross(Vector3.UP).normalized() if absf(d.y) < 0.95 else Vector3.RIGHT
	var y := d.normalized()   # model +Y (patlama ekseni) = gelen kolun ters yönü
	var b := Basis(yan, y, yan.cross(y))
	O.surec(n, 0.35, func(x: float):
		var k := s * 1.3 * (0.3 + 0.7 * pow(clampf(x / 0.08, 0.0, 1.0), 0.6))
		n.global_transform = Transform3D(b.scaled(Vector3(k, k, k)), p)
		n.set_instance_shader_parameter("sonum", clampf((x - 0.1) / 0.25, 0.0, 1.0)))


static func _kanca(v: Dictionary, tip: Vector3, f: Vector3) -> void:
	if v.is_empty():
		return
	var n := O.mi(v, "kanca", O.su("W"), {"dalga": 0.02, "akis": -4.0})
	O.sahne().add_child(n)
	var g := tip + Vector3.DOWN * 1.3 - f * 0.4
	n.global_transform = Transform3D(Basis.looking_at(f, Vector3.UP), g)
	O.surec(n, 0.4, func(x: float):
		n.set_instance_shader_parameter("sonum", clampf((x - 0.12) / 0.28, 0.0, 1.0)))
