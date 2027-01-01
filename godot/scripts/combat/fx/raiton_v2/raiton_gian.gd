extends RefCounted
## Raiton: Gian v2 (Raiton rehberi kart 079, palet E): çene hedefe dönerken ağız önünde kısa parlak boğaz kurulur → ağızdan 32 m kalın kama
## ileri uzar (0.12 sn), ondan ayrılan çapraz kollar ileriye dönük kalır (ilk çatal ağızdan ~1.5 m'de) → delinen her rakipte ince yan teller
## açılır, kama merkez yolunda devam eder; uçta ileri yelpaze. Görsel: plan/blender/raiton/v2/raiton_gian.py → data/fx_raiton_gian.bin
## Oynanış eskisiyle birebir (raiton_g11.gian): meşguliyet 1.0, menzil 34, 0.35 sn sonra ağızdan nişan yönüne 32 m, yapandan 10 m geniş /
## 3 m yüksek alan (hasar 2.0, geri itme 14 yön boyunca, ağır, felç 1.0), sarsıntı 0.9.

const ID := "raiton_gian"
const R := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const MAVI := Color(0.5, 0.75, 1.0)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := R.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 1.0)
	var tt = pj.tg(c, t, 34.0)
	var ref := {"c": weakref(c), "t": weakref(tt) if tt != null else null}
	_bogaz(pj, v, ref)
	pj.after(0.35, func():
		var cx = ref["c"].get_ref()
		if cx == null or not pj.live(cx):
			return
		var tx = ref["t"].get_ref() if ref["t"] != null else null
		var mo: Vector3 = pj._mouth_pos(cx)
		var d: Vector3 = pj.aim_at(cx, tx if tx != null and is_instance_valid(tx) else null, mo)
		var end: Vector3 = mo + d * 32.0
		_mizrak(v, mo, d)
		var delinen: Array = Combat.hit_zone(cx, cx.global_position, d, 32.0, 10.0, 3.0, pj.inf(cx, ID, 2.0, {"knock": 14.0, "kind": "heavy", "element": "raiton", "stun": 1.0, "dir": d}))
		for e in delinen:
			if is_instance_valid(e) and e is Node3D:
				_tel(v, e, d)
		_uc(v, end, d)
		pj.shake(0.9))
	Sfx.play("thunder", c.global_position, 1.2)


## Hazırlık 0-0.35 sn: ağız önünde boğaz (kısa dar demet) ağzı ve yüz yönünü izler, sona doğru sıkışır
static func _bogaz(pj, v: Dictionary, ref: Dictionary) -> void:
	var m := R.mi(v, "bogaz", R.simsek("E", 1.8), {"yuru": 0.0, "titre": 0.015, "sik": 28.0})
	R.sahne().add_child(m)
	var cx0 = ref["c"].get_ref()
	if cx0 != null:
		m.global_position = pj._mouth_pos(cx0)
	Sfx.play("wind", m.global_position, 0.6, 0.4)
	R.surec(m, 0.42, func(x: float):
		var cx = ref["c"].get_ref()
		if cx != null and is_instance_valid(cx) and cx.is_inside_tree():
			var mo: Vector3 = pj._mouth_pos(cx)
			var tx = ref["t"].get_ref() if ref["t"] != null else null
			var d: Vector3 = pj.aim_at(cx, tx if tx != null and is_instance_valid(tx) else null, mo)
			m.global_position = mo
			if d.length() > 0.1:
				m.look_at(mo + d, Vector3.UP if absf(d.y) < 0.97 else Vector3.RIGHT)
		m.set_instance_shader_parameter("yuru", clampf(x / 0.2, 0.0, 1.0) * 1.05)
		m.scale = Vector3.ONE * (1.0 + 0.4 * clampf((x - 0.2) / 0.15, 0.0, 1.0))
		m.set_instance_shader_parameter("sonum", clampf((x - 0.36) / 0.06, 0.0, 1.0)))


## Kama: 0.12 sn'de ağızdan uca açılır, 0.3 sn'ye dek tam, sonra önce kollar sonra omurga söner; dünya konumunda kalır
static func _mizrak(v: Dictionary, mo: Vector3, d: Vector3) -> void:
	var kok := Node3D.new()
	R.sahne().add_child(kok)
	kok.global_position = mo
	kok.look_at(mo + d, Vector3.UP if absf(d.y) < 0.97 else Vector3.RIGHT)
	var m := R.mi(v, "mizrak", R.simsek("E", 1.7), {"yuru": 0.0, "titre": 0.12, "sik": 14.0})
	kok.add_child(m)
	var l := R.isik(kok, 6.0, 12.0, MAVI)
	if l:
		l.position = Vector3(0, 0, -3.0)
	Sfx.play("thunder", mo, 1.5, 0.8)
	Sfx.play("zap", mo, 0.8, 0.7)
	R.surec(kok, 0.7, func(x: float):
		m.set_instance_shader_parameter("yuru", clampf(x / 0.12, 0.0, 1.0) * 1.05)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.3) / 0.4, 0.0, 1.0))
		if l:
			l.light_energy = 6.0 * (1.0 - clampf((x - 0.15) / 0.4, 0.0, 1.0)))


## Delinen rakip: göğüs hizasında ileri ve yanlara ince teller (0.35 sn)
static func _tel(v: Dictionary, e: Node3D, d: Vector3) -> void:
	var boy := float(e.get("height")) if e.get("height") != null else 1.75
	var m := R.mi(v, "tel", R.simsek("E", 1.5), {"yuru": 0.0, "titre": 0.02, "sik": 26.0})
	R.sahne().add_child(m)
	var p: Vector3 = e.global_position + Vector3.UP * boy * 0.6
	m.global_position = p
	m.look_at(p + d, Vector3.UP if absf(d.y) < 0.97 else Vector3.RIGHT)
	R.surec(m, 0.35, func(x: float):
		m.set_instance_shader_parameter("yuru", clampf(x / 0.06, 0.0, 1.0) * 1.05)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.12) / 0.23, 0.0, 1.0)))


## Uç: ileri yelpaze; yere yakınsa yanık izi
static func _uc(v: Dictionary, end: Vector3, d: Vector3) -> void:
	var m := R.mi(v, "uc", R.simsek("E", 1.6), {"yuru": 0.0, "titre": 0.05, "sik": 18.0})
	R.sahne().add_child(m)
	m.global_position = end
	m.look_at(end + d, Vector3.UP if absf(d.y) < 0.97 else Vector3.RIGHT)
	R.surec(m, 0.6, func(x: float):
		m.set_instance_shader_parameter("yuru", clampf((x - 0.1) / 0.08, 0.0, 1.0) * 1.05)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.3) / 0.3, 0.0, 1.0)))
	var yer: float = Game.jutsu_floor_at(end).y
	if end.y - yer < 2.5:
		R.YI.ekle(Vector3(end.x, yer, end.z), 2.0, R.YI.YANIK, 8.0)
		if R.kamera_uzak(end) < 40.0:
			var k := R.kivilcim(10, 0.3, Vector3.UP - d * 0.5, 70.0, 3.0, 8.0, ["E8FCFF", "64CFFF"])
			R.sahne().add_child(k)
			k.global_position = Vector3(end.x, yer + 0.2, end.z)
			k.get_tree().create_timer(0.6).timeout.connect(k.queue_free)
