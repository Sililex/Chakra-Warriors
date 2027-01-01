extends RefCounted
## Doton: Ganbankyū v2 (Doton rehberi kart 047, palet S): tabanından eğilip kapanan iki kaya levhası.
## Oynanış eskisiyle birebir (doton_fx_d.ganbankyu): meşguliyet 1.0; hedef 22 m (yoksa 9 m önü); 0.45 sn'de sarsıntı 0.6 ve 2.2 m
## içindeki her rakibe bağ 1.6 sn + isabet (yarıçap kendi + 0.4, hasar 1.8, geri itme 0, ağır, doton). Toprak sesi. Çarpışma yoktu, yok.
## Görsel (plan/blender/doton/v2/doton_ganbankyu.py → data/fx_doton_ganbankyu.bin), rehber uygulama ayrıntısıyla aynı zaman:
## levhalar 0.25 sn'de hedefin iki yanında yerden doğrulur, sonraki 0.18 sn'de alt kenar ağır ilerlerken üst uçlar zıt yönde
## 0.16 rad içe yatar (aradaki açıklık kamaya döner), 1.4 sn bekler, 0.3 sn'de aşağı iner. İki üst kenar buluşunca ince toz bıçağı
## yükselir, tepeden kırıntı kopar. Yakalanan rakip ölür ya da bağdan erken kurtulursa levhalar hemen iner.

const ID := "doton_ganbankyu"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/doton_v2/yardim_d41.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.0)
	var tt = pj.tg(c, t, 22.0)
	var at: Vector3 = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 9.0)
	var d: Vector3 = pj.fwd(c, t)
	var side := d.cross(Vector3.UP).normalized()
	var v := O.yukle(ID)
	var tut := {"hedef": null, "erken": -1.0}
	if not v.is_empty():
		_levhalar(pj, v, at, d, side, tut)
	pj.after(0.45, func():
		pj.shake(0.6)
		for e in pj.enemies_near(c, at, 2.2):
			if pj.live(e):
				if e.has_method("apply_status"):
					e.apply_status("bind", 1.6)
					if tut["hedef"] == null:
						tut["hedef"] = e
				pj.hit(c, e.global_position + Vector3.UP, e.radius + 0.4, pj.inf(c, ID, 1.8, {"knock": 0.0, "kind": "heavy", "element": "doton"})))
	Sfx.play("earth", at, 0.8)


static func _levhalar(pj, v: Dictionary, at: Vector3, d: Vector3, side: Vector3, tut: Dictionary) -> void:
	var S := O.tas("S")
	var uzak := O.kamera_uzak(at)
	var su := not is_nan(WaterWaves.surface_at(at, 1.5))
	if su:
		WaterWaves.react(at, 3.0, "quiet")
	else:
		Y.iz(v, "catlak", at, Vector2(6.0, 6.0), atan2(d.x, d.z), 2.2, 0.5)
		O.YI.ekle(at, 2.6, O.YI.YARIK, 4.0)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_transform = Transform3D.IDENTITY
	var lv: Array = []
	for s in [-1.0, 1.0]:
		var h := Node3D.new()   # menteşe (taban kenarı)
		kok.add_child(h)
		h.rotation.y = atan2(d.x, d.z)
		var m := O.mi(v, "tas_levha%d" % (0 if s < 0 else 1), S)
		h.add_child(m)
		var y0 := Y.taban(at + side * s * 0.9, 1.7) - at.y
		lv.append([h, m, s, y0])
		Y.toz(at + side * s * 2.4 + Vector3.UP * 0.1, 8, 1.0, Vector3.UP, 40.0, 3.0, 6.0, ["C2A07A", "6E5443"], 0.6)
	Sfx.play("earth", at, 0.55, 0.5)   # menteşe gıcırtısı yerine ağır sürtünme
	var hal := {"carp": false, "in": -1.0}
	O.surec(kok, 2.4, func(tm: float):
		# erken kurtulma / ölüm: yakalanan rakip bağdan çıkarsa iniş hemen başlar (en erken 0.6 sn)
		if float(hal["in"]) < 0.0:
			var hd = tut["hedef"]
			if tm >= 1.83 or (tm > 0.6 and hd != null and not Y.bagli(pj, hd)):
				hal["in"] = tm
		var t_in: float = hal["in"]
		for e in lv:
			var h: Node3D = e[0]
			var m: MeshInstance3D = e[1]
			var s: float = e[2]
			var y0: float = e[3]
			var p: Vector3
			var rz := 0.0
			if tm < 0.25:
				p = at + side * s * 2.4 + Vector3.UP * (y0 - 3.8 * (1.0 - Y.geri(tm / 0.25)))
				m.set_instance_shader_parameter("titre", 0.03)
			elif tm < 0.43:
				var u := (tm - 0.25) / 0.18
				p = (at + side * s * 2.4).lerp(at + side * s * 0.55, u * u) + Vector3.UP * y0
				rz = -s * 0.16 * u
				m.set_instance_shader_parameter("titre", 0.0)
			else:
				p = at + side * s * 0.55 + Vector3.UP * y0
				rz = -s * 0.16
				m.set_instance_shader_parameter("titre", 0.02 if tm < 0.5 else 0.0)
			if t_in >= 0.0 and tm > t_in:
				var u := clampf((tm - t_in) / 0.3, 0.0, 1.0)
				p = p.lerp(at + side * s * 0.9 + Vector3.UP * (y0 - 3.9), u * u)
				rz = -s * 0.16
				m.set_instance_shader_parameter("sonum", clampf((tm - t_in - 0.15) / 0.2, 0.0, 1.0))
			h.global_position = p
			h.rotation.z = rz
		if not hal["carp"] and tm >= 0.43:
			hal["carp"] = true
			_bulus(v, at, d, uzak)
		if t_in >= 0.0 and tm > t_in + 0.4:
			kok.queue_free())


## İki üst kenar buluşur: tok çarpışma, ince toz bıçağı yükselir, tepeden kırıntı kopar, uçlardan toz fışkırır
static func _bulus(v: Dictionary, at: Vector3, d: Vector3, uzak: float) -> void:
	Sfx.play("block", at + Vector3.UP * 3.0, 0.45, 0.7)
	Sfx.play("hit_heavy", at + Vector3.UP * 3.0, 0.55, 0.5)
	var bc := O.mi(v, "toz_bicak", O.camur("S", 0.0), {"dalga": 0.05, "akis": 2.0}, false)
	O.sahne().add_child(bc)
	bc.global_basis = Basis.looking_at(d, Vector3.UP)
	var p0 := at + Vector3.UP * 3.0
	O.surec(bc, 0.7, func(tm: float):
		var u := clampf(tm / 0.7, 0.0, 1.0)
		bc.global_position = p0 + Vector3.UP * 1.1 * (1.0 - pow(1.0 - u, 2.0))
		bc.scale = Vector3(1.0, 0.4 + 1.0 * clampf(tm / 0.15, 0.0, 1.0), 1.0)
		bc.set_instance_shader_parameter("sonum", clampf((tm - 0.2) / 0.5, 0.0, 1.0)))
	var S := O.tas("S")
	if uzak < 35.0:
		for i in 5:
			Y.savur(v, "tas_parca%d" % (i % 2), S, at + Vector3.UP * 3.4 + d * randf_range(-1.4, 1.4),
				Vector3(randf_range(-1, 1), randf_range(5.0, 8.0), randf_range(-1, 1)), randf_range(0.8, 1.3), 1.2, at.y)
	for e2 in [-1.0, 1.0]:
		var end: Vector3 = at + d * e2 * 1.9 + Vector3.UP * 0.9
		Y.toz(end, 8, 0.4, (d * e2 + Vector3.UP * 0.25).normalized(), 25.0, 4.0, 8.0, ["C2A07A", "6E5443"], 0.6)
