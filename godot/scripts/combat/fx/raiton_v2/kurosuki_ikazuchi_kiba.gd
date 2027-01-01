extends RefCounted
## Raiton: Ikazuchi no Kiba v2 (Raiton rehberi kart 073, palet J): iki gerçek Kiba bıçağı yukarıda birleşir, kesişimde dişli düğüm →
## kesişimden hedefin 12 m üstüne akım tırmanır (ilk akış yukarı), tepede dallar beş ayrı yöne ayrılır → hedef çevresine beş darbe iner
## (takip edenler aşağı), her biri zeminde ayrı kök ve iz bırakır. Görsel: plan/blender/raiton/v2/kurosuki_ikazuchi_kiba.py
## Oynanış eskisiyle birebir (raiton_g16.kurosuki_ikazuchi_kiba): meşguliyet 0.8, elde Kiba yoksa iki Kiba 0.9 sn belirir, menzil 24,
## yer hedefi (yoksa 9 m ileri), 0.35 + k*0.12 sn'de 5 darbe ±2.5 m: ıslak zemin şoku (0.9), 2 m küre (hasar 0.55, geri itme 4, felç 0.3).

const ID := "kurosuki_ikazuchi_kiba"
const R := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const MAVI := Color(0.65, 0.85, 1.0)


static func _tut(c: Node3D, id: String, sn: float, el := "Right") -> Node3D:   # oyundaki Kiba modeli ele
	var m = c.get("model")
	return m.hold_temp(id, sn, el) if m != null and m.has_method("hold_temp") else null


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := R.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 0.8)
	if pj._held_or(c, "") != "kiba":   # elde gerçek Kiba yoksa iki Kiba belirir
		_tut(c, "kiba", 0.9, "Right")
		_tut(c, "kiba", 0.9, "Left")
	var tt = pj.tg(c, t, 24.0)
	var at: Vector3 = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 9.0)
	var top: Vector3 = at + Vector3.UP * 12.0
	_yuksel(pj, c, v, top)
	var cw: WeakRef = weakref(c)
	for k in 5:
		pj.after(0.35 + k * 0.12, func():
			var cx = cw.get_ref()
			if cx == null or not is_instance_valid(cx):
				return
			var p: Vector3 = pj.gp(at + Vector3(randf_range(-2.5, 2.5), 0, randf_range(-2.5, 2.5)))
			_inis(v, p, top, k)
			RaitonLib.wet_shock(p + Vector3.UP * 0.4, 0.9)
			pj.hit(cx, p + Vector3.UP, 2.0, pj.inf(cx, ID, 0.55, {"knock": 4.0, "kind": "heavy", "element": "raiton", "stun": 0.3})))
	Sfx.play("thunder", at, 1.0)


## Kesişim düğümü (iki el arası, bıçakların üstü) → göğe tırmanan akım 0.15 sn'de açılır, 0.9 sn'ye dek titrer; tepede beş dal
static func _yuksel(pj, c: Node3D, v: Dictionary, top: Vector3) -> void:
	var J := R.simsek("J", 1.6)
	var kok := Node3D.new()
	R.sahne().add_child(kok)
	kok.global_position = (pj.hand_pos(c, true) + pj.hand_pos(c, false)) * 0.5 + Vector3.UP * 0.35
	var dg := R.mi(v, "dugum", J, {"titre": 0.02, "sik": 26.0})
	kok.add_child(dg)
	var ak := R.mi(v, "yuksel", J, {"yuru": 0.0, "titre": 0.08, "sik": 16.0})
	ak.top_level = true
	kok.add_child(ak)
	var tp := R.mi(v, "tepe", J, {"yuru": 0.0, "titre": 0.1, "sik": 12.0})
	tp.top_level = true
	kok.add_child(tp)
	tp.global_position = top
	tp.rotation.y = randf() * TAU
	var l := R.isik(tp, 5.0, 14.0, MAVI)
	Sfx.play("clash", c.global_position, 1.3, 0.6)
	Sfx.play("charge", c.global_position, 1.1, 0.4)
	var cw: WeakRef = weakref(c)
	R.surec(kok, 1.15, func(x: float):
		var cc = cw.get_ref()
		if cc != null and is_instance_valid(cc) and cc.is_inside_tree() and x < 0.9:
			kok.global_position = (pj.hand_pos(cc, true) + pj.hand_pos(cc, false)) * 0.5 + Vector3.UP * 0.35
		var a: Vector3 = kok.global_position
		var L := a.distance_to(top)
		if L > 0.3 and ak.is_inside_tree():
			ak.global_position = a
			ak.look_at(top, Vector3.UP if absf((top - a).normalized().y) < 0.97 else Vector3.RIGHT)
			ak.scale = Vector3(1.0, 1.0, L / 10.0)
		ak.set_instance_shader_parameter("yuru", clampf(x / 0.15, 0.0, 1.0) * 1.05)
		ak.set_instance_shader_parameter("sonum", clampf((x - 0.85) / 0.3, 0.0, 1.0))
		dg.rotate_y(0.2)
		dg.set_instance_shader_parameter("sonum", clampf((x - 0.8) / 0.2, 0.0, 1.0))
		tp.set_instance_shader_parameter("yuru", clampf((x - 0.13) / 0.12, 0.0, 1.0) * 1.05)
		tp.set_instance_shader_parameter("sonum", clampf((x - 0.9) / 0.25, 0.0, 1.0))
		tp.rotate_y(0.01)
		if l:
			l.light_energy = 5.0 * (1.0 - clampf((x - 0.85) / 0.3, 0.0, 1.0)))
	pj.after(0.12, func():
		Sfx.play("lightning", top, 1.2, 0.5))


## Tek darbe: tepeden yere 0.04 sn'de iner, 0.1 sn tam, sonra söner; zeminde ayrı kök dışa açılır ve 1.3 sn'de söner; yanık izi
static func _inis(v: Dictionary, p: Vector3, top: Vector3, k: int) -> void:
	var J := R.simsek("J", 1.7)
	var kok := Node3D.new()
	R.sahne().add_child(kok)
	kok.global_position = p
	kok.rotation.y = randf() * TAU
	var b := R.mi(v, "inis%d" % (k % 3), J, {"yuru": 0.0, "titre": 0.12, "sik": 14.0})
	kok.add_child(b)
	b.scale = Vector3(1.0, maxf(0.3, (top.y - p.y) / 12.0), 1.0)
	var kk := R.mi(v, "kok", R.simsek("J", 1.3), {"yuru": 0.0, "titre": 0.02, "sik": 8.0})
	kok.add_child(kk)
	var l := R.isik(kok, 4.0, 9.0, MAVI) if k % 2 == 0 else null
	if l:
		l.position = Vector3.UP * 1.5
	Sfx.play("thunder", p, randf_range(1.15, 1.35), 0.55)
	R.surec(kok, 1.4, func(x: float):
		b.set_instance_shader_parameter("yuru", clampf(x / 0.04, 0.0, 1.0) * 1.05)
		b.set_instance_shader_parameter("sonum", clampf((x - 0.12) / 0.2, 0.0, 1.0))
		kk.set_instance_shader_parameter("yuru", clampf((x - 0.03) / 0.12, 0.0, 1.0) * 1.05)
		kk.set_instance_shader_parameter("sonum", clampf((x - 0.25) / 1.15, 0.0, 1.0))
		if l:
			l.light_energy = 4.0 * (1.0 - clampf(x / 0.3, 0.0, 1.0)))
	if R.kamera_uzak(p) < 40.0:
		var s := R.kivilcim(8, 0.3, Vector3.UP, 70.0, 3.0, 7.0, ["EDFAFF", "6AD4FF"])
		R.sahne().add_child(s)
		s.global_position = p + Vector3.UP * 0.2
		s.get_tree().create_timer(0.6).timeout.connect(s.queue_free)
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = (v.get("t", {}) as Dictionary).get("yanik")
	dc.size = Vector3(3.6, 2.0, 3.6)
	dc.cull_mask = 0xFFFFF
	R.sahne().add_child(dc)
	dc.global_position = p + Vector3.UP * 0.4
	dc.rotation.y = randf() * TAU
	var tw := dc.create_tween()
	tw.tween_interval(6.0)
	tw.tween_property(dc, "modulate:a", 0.0, 2.0)
	tw.tween_callback(dc.queue_free)
	R.YI.ekle(p, 1.6, R.YI.YANIK, 7.0)
