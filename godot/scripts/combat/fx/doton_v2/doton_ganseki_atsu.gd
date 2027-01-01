extends RefCounted
## Doton: Ganseki Atsu v2 (Doton rehberi kart 052): hedef üzerinde baskı kuran tek masif kaya.
## Oynanış eskisiyle birebir (StrikeFX.doton_ganseki_atsu): meşguliyet 0.9, hedef menzili 22 (yoksa 9 m önü), kaya 12 m yukarıda
## belirir, 0.4 sn'de iner (hızlanarak); inişte 3 m içine hasar 1.8 (savurma 2, ağır, 1 sn sersemletme), sarsıntı 0.9; kaya 0.25 sn
## oturur, 0.95 sn durur, sonra yıkılır. Ses aynı. Görsel çarpışmasız (eskisi gibi).
## Görsel: plan/blender/doton/v2/doton_ganseki_atsu.py → data/fx_doton_ganseki_atsu.bin. Yukarıda kopuk taşlar kütleye toplanır
## (0.55 → 1 boy), düz koyu alt yüz geniş keskin gölge düşürür (gölge lekesi iniş boyunca büyür), dönüş asgari; temasta dışa basık
## kırıntı ve ışınsal yarık, kaya ağır oturur; sonunda aynı kayanın dört parçasına ayrılıp dışa devrilir, gömülüp çözülür.

const ID := "doton_ganseki_atsu"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.9)
	var tt = pj.tg(c, t, 22.0)
	var at: Vector3 = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 9.0)
	var v := O.yukle(ID)
	var mat := O.tas("T")
	var b := Node3D.new()
	O.sahne().add_child(b)
	b.global_position = at + Vector3.UP * 10.6   # taban; eskisinin merkezi 12 m (kaya 2.9 m boyunda)
	b.rotation.y = randf() * TAU
	var yaw := b.rotation.y
	b.scale = Vector3.ONE * 0.55
	var ana: MeshInstance3D = null
	if not v.is_empty():
		ana = O.mi(v, "kaya_ana", mat, {"titre": 0.0})
		b.add_child(ana)
	var gol := _golge(v, at)
	if not v.is_empty():
		_topla(v, mat, at, b)
	var gw: WeakRef = weakref(gol)
	var h := {"c": c}   # gecikmeli işlev serbest kalmış düğüm yakalamasın
	var tw = b.create_tween()
	tw.tween_property(b, "global_position", at, 0.4).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.parallel().tween_property(b, "scale", Vector3.ONE, 0.25).set_ease(Tween.EASE_OUT)
	tw.parallel().tween_property(b, "rotation:y", yaw + deg_to_rad(randf_range(-5.0, 5.0)), 0.4)
	tw.parallel().tween_method(func(u: float):
		var g = gw.get_ref()
		if g:
			g.size = Vector3(6.6, 3.0, 6.6) * (0.35 + 0.65 * u * u), 0.0, 1.0, 0.4)
	tw.tween_callback(func():
		var g = gw.get_ref()
		if g:
			g.queue_free()
		if not v.is_empty():
			_bas(v, mat, at, yaw)
		var c2 = h["c"]
		if is_instance_valid(c2):
			pj.hit(c2, at + Vector3.UP, 3.0, pj.inf(c2, ID, 1.8, {"knock": 2.0, "kind": "heavy", "element": "doton", "stun": 1.0}))
		pj.shake(0.9))
	tw.tween_property(b, "global_position", at - Vector3.UP * 0.2, 0.25).set_ease(Tween.EASE_OUT)
	tw.tween_interval(0.95)
	tw.tween_callback(func(): _yik(v, mat, b))
	if ana:   # beklerken iç gerilim: son 0.3 sn kısa titreme
		var aw: WeakRef = weakref(ana)
		pj.after(1.3, func():
			var a = aw.get_ref()
			if a:
				a.set_instance_shader_parameter("titre", 0.02))
	Sfx.play("earth", at, 0.6)


## Keskin kenarlı gölge lekesi (yere serili çıkartma); iniş boyunca büyür, kaya inince kalkar
static func _golge(v: Dictionary, at: Vector3) -> Decal:
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = ((v.get("t", {}) as Dictionary).get("golge"))
	dc.size = Vector3(6.6, 3.0, 6.6) * 0.35
	dc.cull_mask = 0xFFFFF
	O.sahne().add_child(dc)
	dc.global_position = at + Vector3.UP * 0.5
	var w: WeakRef = weakref(dc)
	dc.get_tree().create_timer(1.6).timeout.connect(func():   # kaya hiç inmezse kalmasın
		var x = w.get_ref()
		if x:
			x.queue_free())
	return dc


## Hazırlık: çevreden 4 kopuk taş kalkıp yukarıdaki kütleye toplanır (içine girip kaybolur)
static func _topla(v: Dictionary, mat: Material, at: Vector3, hedef: Node3D) -> void:
	if O.kamera_uzak(at) > 60.0:
		return
	var hw: WeakRef = weakref(hedef)
	for k in 4:
		var a := randf() * TAU
		var p0: Vector3 = DotonLib.floor_at(at + Vector3(cos(a), 0, sin(a)) * randf_range(2.5, 4.5)) + Vector3.UP * 0.2
		var m := O.mi(v, "kaya_t%d" % (k % 3), mat, {})
		O.sahne().add_child(m)
		m.global_position = p0
		m.scale = Vector3.ONE * randf_range(0.5, 0.8)
		var off := Vector3(randf_range(-1.2, 1.2), randf_range(0.6, 2.0), randf_range(-1.2, 1.2))
		var sp := Vector3(randf_range(-4, 4), randf_range(-4, 4), randf_range(-4, 4))
		var sure := randf_range(0.2, 0.3)
		var mw: WeakRef = weakref(m)
		O.surec(m, sure, func(x: float):
			var mm = mw.get_ref()
			var h = hw.get_ref()
			if mm == null or h == null:
				return
			var u := x / sure
			mm.global_position = p0.lerp((h as Node3D).global_position + off, u * u)
			mm.rotation = sp * x
			mm.set_instance_shader_parameter("sonum", clampf((u - 0.75) / 0.25, 0.0, 1.0)))


## Temas: dışa basık kırıntı (yere yakın), ışınsal yarık, çimen yarılır, çakıllar seker
static func _bas(v: Dictionary, mat: Material, at: Vector3, yaw: float) -> void:
	var uzak := O.kamera_uzak(at)
	O.YI.ekle(at, 3.6, O.YI.YARIK, 5.0)
	O.YI.ekle(at, 6.0, O.YI.RUZGAR, 0.8, Vector3.ZERO, 1.0)
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = ((v.get("t", {}) as Dictionary).get("yarik"))
	dc.size = Vector3(8.0, 3.0, 8.0)
	dc.cull_mask = 0xFFFFF
	O.sahne().add_child(dc)
	dc.global_position = at + Vector3.UP * 0.6
	dc.rotation.y = yaw
	var tw := dc.create_tween()
	tw.tween_interval(4.5)
	tw.tween_property(dc, "modulate:a", 0.0, 1.0)
	tw.tween_callback(dc.queue_free)
	if uzak > 80.0:
		return
	var tz := O.toz(24 if uzak < 25.0 else 10, 2.4, Vector3(1, 0, 0), 180.0, 5.0, 9.0, ["C9A57E", "7A5A45"], true, 0.8)
	var pm := tz.process_material as ParticleProcessMaterial
	pm.flatness = 0.85
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_RING
	pm.emission_ring_axis = Vector3.UP
	pm.emission_ring_radius = 2.4
	pm.emission_ring_inner_radius = 2.0
	pm.emission_ring_height = 0.1
	pm.gravity = Vector3(0, -9.0, 0)
	O.sahne().add_child(tz)
	tz.global_position = at + Vector3.UP * 0.25
	tz.get_tree().create_timer(1.0).timeout.connect(tz.queue_free)
	if uzak > 40.0:
		return
	for k in 6:
		var a := randf() * TAU
		var d := Vector3(cos(a), 0, sin(a))
		_seken(v, "cakil%d" % (k % 2), mat, at + d * 2.4 + Vector3.UP * 0.3, d * randf_range(3.0, 6.0) + Vector3.UP * randf_range(2.0, 4.0), 1.0)


## Sonda yıkılır: ana kaya aynı kayanın dört parçasına ayrılır, her parça kendi kırığından dışa devrilir, gömülüp çözülür
static func _yik(v: Dictionary, mat: Material, b: Node3D) -> void:
	if not is_instance_valid(b):
		return
	var tr := b.global_transform
	var at := tr.origin
	b.queue_free()
	if v.is_empty():
		return
	var uzak := O.kamera_uzak(at)
	for i in 4:
		var m := O.mi(v, "kaya_p%d" % i, mat, {})
		var piv := Node3D.new()
		O.sahne().add_child(piv)
		var mer: Vector3 = m.mesh.get_aabb().get_center() if m.mesh else Vector3.ZERO
		var dis: Vector3 = tr.basis * Vector3(mer.x, 0, mer.z)
		dis = dis.normalized() if dis.length() > 0.05 else Vector3(cos(i * 1.6), 0, sin(i * 1.6))
		# dönme ekseni parçanın dış taban kenarında
		var kenar: Vector3 = at + dis * maxf(0.6, Vector2(mer.x, mer.z).length() * 1.6)
		piv.global_position = kenar
		piv.add_child(m)
		m.global_transform = tr
		var eks := Vector3.UP.cross(dis).normalized()
		var aci := deg_to_rad(randf_range(28.0, 55.0))
		var gec := randf_range(0.0, 0.12)
		var pw: WeakRef = weakref(piv)
		O.surec(piv, 1.7, func(x: float):
			var p = pw.get_ref()
			if p == null:
				return
			var u := clampf((x - gec) / 0.55, 0.0, 1.0)
			var e := u * u   # devrilme hızlanır
			p.global_basis = Basis(eks, aci * e)
			p.global_position = kenar + dis * 0.4 * e - Vector3.UP * (0.15 * e + 0.6 * clampf((x - 0.9) / 0.8, 0.0, 1.0))
			m.set_instance_shader_parameter("sonum", clampf((x - 1.0) / 0.6, 0.0, 1.0)))
	if uzak < 70.0:
		var tz := O.toz(20 if uzak < 25.0 else 8, 2.0, Vector3.UP, 70.0, 1.5, 4.0, ["C9A57E", "7A5A45"], true, 1.0)
		O.sahne().add_child(tz)
		tz.global_position = at + Vector3.UP * 0.6
		tz.get_tree().create_timer(1.2).timeout.connect(tz.queue_free)
	Sfx.play("earth", at, 0.9, 0.5)


## Seken küçük parça: dönerek uçar, yere değince oturur, çözülür
static func _seken(v: Dictionary, ad: String, mat: Material, p0: Vector3, vel0: Vector3, omur: float) -> void:
	var m := O.mi(v, ad, mat, {}, false)
	O.sahne().add_child(m)
	m.global_position = p0
	var st := {"p": p0, "v": vel0, "t": 0.0, "otur": -1.0}
	var sp := Vector3(randf_range(-9, 9), randf_range(-9, 9), randf_range(-9, 9))
	var yer: float = DotonLib.floor_at(p0 + Vector3(vel0.x, 0, vel0.z) * 0.6).y + 0.08
	var mw: WeakRef = weakref(m)
	O.surec(m, omur + 0.4, func(x: float):
		var dt := clampf(x - float(st["t"]), 0.0, 0.05)
		st["t"] = x
		var mm = mw.get_ref()
		if mm == null:
			return
		if float(st["otur"]) < 0.0:
			var vel: Vector3 = st["v"] + Vector3.DOWN * 20.0 * dt
			var q: Vector3 = st["p"] + vel * dt
			mm.rotation += sp * dt
			if q.y < yer and vel.y < 0.0:
				q.y = yer
				st["otur"] = x
			st["v"] = vel
			st["p"] = q
			mm.global_position = q
		else:
			mm.set_instance_shader_parameter("sonum", clampf((x - float(st["otur"]) - 0.15) / 0.35, 0.0, 1.0)))
