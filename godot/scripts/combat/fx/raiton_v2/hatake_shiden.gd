extends RefCounted
## Raiton: Shiden (Hatake) v2 (Raiton rehberi kart 063, palet V): dar, uzun, delici mor ışın.
## Oynanış eskisiyle birebir (raiton_g16.hatake_shiden): meşguliyet 0.9, hedef 34 m, 0.4 sn sonra sağ elden nişan yönünde 30 m'lik
## alan vuruşu (genişlik 8, yükseklik 2; köken elden 1.2 m aşağı): hasar 1.8, savurma 10, sersemletme 0.8; ışın hedefte kesilmez.
## Görsel: plan/blender/raiton/v2/hatake_shiden.py → data/fx_hatake_shiden.bin. El kenarında mor odak sıkışır (0.4 sn); ışın 0.06 sn'de
## kökten uca yürür, soluk beyaz merkez düz, menekşe kenarda kısa ters çatallar; geçilen her hedefte yerel çentik, hat sürer.
## Kök eli izler, uç dünyada sabit.

const ID := "hatake_shiden"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.9)
	var tt = pj.tg(c, t, 34.0)
	if not v.is_empty():
		_topla(pj, v, c, 0.6)
	var tut := {"c": weakref(c), "tt": weakref(tt) if tt else null}   # geç işlev serbest düğüm yakalamaz
	pj.after(0.4, func():
		var cc = tut["c"].get_ref()
		var tc = tut["tt"].get_ref() if tut["tt"] else null
		if not pj.live(cc):
			return
		var from: Vector3 = pj.hand_pos(cc, true)
		var d: Vector3 = pj.aim_at(cc, tc, from)
		var vurulan: Array = []
		for e in Combat.hit_zone(cc, from - Vector3.UP * 1.2, d, 30.0, 8.0, 2.0, pj.inf(cc, ID, 1.8, {"knock": 10.0, "kind": "heavy", "element": "raiton", "stun": 0.8})):
			if e is Node3D:
				vurulan.append(e)
		if not v.is_empty():
			_isin(pj, v, cc, from, d, vurulan)
		Sfx.play("zap", from, 1.5, 0.6))
	Sfx.play("chidori", c.global_position, 1.0)


## El kenarında mor odak: lifler merkeze yürür, odak küçülerek sıkışır; salınımda söner
static func _topla(pj, v: Dictionary, c: Node3D, sn: float) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	var m := O.mi(v, "sert_topla", O.simsek("V", 1.7), {"yuru": 0.0, "titre": 0.01, "sik": 24.0})
	kok.add_child(m)
	var cw: WeakRef = weakref(c)
	var l := O.isik(kok, 0.0, 3.0, Color(0.75, 0.55, 1.0))
	O.surec(kok, sn, func(x: float):
		var cx = cw.get_ref()
		if cx == null or not is_instance_valid(cx):
			kok.visible = false
			return
		kok.global_position = pj.live_hand(cx, true) + cx.face_dir() * 0.06
		kok.rotation.y += 0.21
		var a := clampf(x / 0.4, 0.0, 1.0)
		kok.scale = Vector3.ONE * lerpf(1.25, 0.55, a * a)
		m.set_instance_shader_parameter("yuru", clampf(x / 0.25, 0.0, 1.0) * 1.05)
		m.set_instance_shader_parameter("guc", 0.6 + 0.4 * a)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.42) / 0.18, 0.0, 1.0))
		if l:
			l.light_energy = 1.6 * a * (1.0 - clampf((x - 0.42) / 0.18, 0.0, 1.0)))


## Işın: 30 m gerçek boy; kök el ile gider (yön sabit), 0.06 sn'de uca yürür, 0.3 sn tutar, ince çatallar önce söner
static func _isin(pj, v: Dictionary, c: Node3D, from: Vector3, d: Vector3, vurulan: Array) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	var bas := Basis.looking_at(d, Vector3.UP if absf(d.y) < 0.95 else Vector3.RIGHT)
	kok.global_transform = Transform3D(bas, from)
	var m := O.mi(v, "sert_isin", O.simsek("V", 1.8), {"yuru": 0.0, "titre": 0.035, "sik": 22.0})
	kok.add_child(m)
	var uzak := O.kamera_uzak(from)
	var l := O.isik(kok, 6.0, 10.0, Color(0.75, 0.55, 1.0))
	if l:
		l.position = Vector3(0, 0, -2.0)
	var cw: WeakRef = weakref(c)
	O.surec(kok, 0.62, func(x: float):
		var cx = cw.get_ref()
		if cx != null and is_instance_valid(cx) and x < 0.3:
			kok.global_position = pj.live_hand(cx, true)
		m.set_instance_shader_parameter("yuru", clampf(x / 0.06, 0.0, 1.0) * 1.02)
		m.set_instance_shader_parameter("guc", 1.0 - 0.3 * clampf((x - 0.2) / 0.3, 0.0, 1.0))
		m.set_instance_shader_parameter("sonum", clampf((x - 0.3) / 0.32, 0.0, 1.0))
		if l:
			l.light_energy = 6.0 * (1.0 - clampf(x / 0.45, 0.0, 1.0)))
	# geçilen her hedefte yerel çentik (ışın kesilmez): uç ışın oraya vardığında açılır
	for e in vurulan:
		if not is_instance_valid(e):
			continue
		var hp: Vector3 = e.global_position + Vector3.UP * 1.0
		var s: float = clampf((hp - from).dot(d), 0.5, 30.0)
		var at: Vector3 = from + d * s
		var ck := Node3D.new()
		O.sahne().add_child(ck)
		ck.global_transform = Transform3D(bas, at)
		var cm := O.mi(v, "sert_centik", O.simsek("V", 2.0), {"yuru": 0.0, "titre": 0.03, "sik": 20.0})
		ck.add_child(cm)
		var gec := 0.06 * s / 30.0
		O.surec(ck, 0.5 + gec, func(x: float):
			var u := x - gec
			cm.visible = u >= 0.0
			cm.set_instance_shader_parameter("yuru", clampf(u / 0.05, 0.0, 1.0) * 1.05)
			ck.scale = Vector3.ONE * (1.0 + 0.4 * clampf(u / 0.08, 0.0, 1.0))
			cm.set_instance_shader_parameter("sonum", clampf((u - 0.12) / 0.38, 0.0, 1.0)))
		if uzak < 35.0:
			var k := O.kivilcim(6, 0.1, -d, 60.0, 2.0, 5.0, ["F5DFFF", "AC61FF"])
			O.sahne().add_child(k)
			k.global_position = at
			k.get_tree().create_timer(0.6).timeout.connect(k.queue_free)
