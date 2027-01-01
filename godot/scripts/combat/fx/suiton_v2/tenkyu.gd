extends RefCounted
## Tenkyū v2 (Suiton rehberi kart 044): sessiz tek iğne damlası.
## Oynanış eskisiyle birebir (SuitonFXB.tenkyu): meşguliyet 0.4, hedef 30 m, ağızdan hız 80, delip geçer, ömür 0.6,
## hasar 1.2, knock 2, heavy, kanama 3, hitstop 0.06. Sarsıntı yok.
## Görsel: plan/blender/suiton/v2/tenkyu.py → data/fx_tenkyu.bin. Dudakta tek ışık noktası; küçük mercek + arkasında yalnız birkaç kare
## görünen kıl iplik; temasta iki ince damla ayrılıp anında kaybolur. Patlama, sarsıntı yok; ses çok düşük hava tıkı.

const ID := "tenkyu"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 0.4)
	var tt = pj.tg(c, t, 30.0)
	var from = pj._mouth_pos(c)
	var dir = pj.aim_at(c, tt, from)
	var J := O.su("J", 0.6)
	# dudakta tek ışık noktası (kameraya döner, 0.12 sn)
	var isik := O.mi(v, "isik", J, {"akis": 0.0, "dalga": 0.0, "kopuk": 1.0})
	O.sahne().add_child(isik)
	isik.global_position = from
	O.surec(isik, 0.12, func(x: float):
		var cam := isik.get_viewport().get_camera_3d()
		if cam:
			var y: Vector3 = (isik.global_position - cam.global_position).normalized()
			isik.global_basis = Basis.looking_at(y, Vector3.UP if absf(y.y) < 0.98 else Vector3.RIGHT)
			isik.rotate_object_local(Vector3.BACK, x * 4.0)
		isik.scale = Vector3.ONE * sin(clampf(x / 0.12, 0.0, 1.0) * PI) * 0.9)
	# iğne: mercek + birkaç kare görünen iplik
	var holder := Node3D.new()
	holder.add_child(O.mi(v, "mercek", J, {"akis": 4.0, "dalga": 0.0, "kopuk": 1.0}))
	var ip := O.mi(v, "iplik", J, {"akis": 8.0, "dalga": 0.0})
	holder.add_child(ip)
	var yas := [0.0]
	var pr = pj.shot(c, from, dir, 80.0, holder, pj.inf(c, "tenkyu", 1.2, {"knock": 2.0, "kind": "heavy", "element": "suiton", "bleed": 3.0, "hitstop": 0.06}), null, true, 0.6, func(p, _h):
		_del(v, p, dir))
	pr.on_tick = func(_p, dt: float) -> void:
		yas[0] += dt
		var a: float = yas[0]
		# 0-0.03 uzar, 0.03-0.1 kuyruktan çözülür (yalnız birkaç kare)
		ip.scale = Vector3(1.0, 1.0, clampf(a / 0.03, 0.1, 1.0))
		ip.set_instance_shader_parameter("sonum", clampf((a - 0.03) / 0.07, 0.0, 1.0))
	Sfx.play("whoosh", from, 2.2, 0.4)


## Temas: iki ince damla ayrılır, 0.12 sn'de kaybolur
static func _del(v: Dictionary, p: Vector3, dir: Vector3) -> void:
	var J := O.su("J", 0.6)
	var d: Vector3 = dir.normalized()
	var yan := d.cross(Vector3.UP).normalized() if absf(d.y) < 0.98 else Vector3.RIGHT
	for k in 2:
		var m := O.mi(v, "ayri", J, {"akis": 0.0, "dalga": 0.0})
		O.sahne().add_child(m)
		var hz: Vector3 = (-d * 0.6 + yan * (1.0 if k == 0 else -1.0) * 0.8 + Vector3.UP * 0.3).normalized() * randf_range(3.0, 4.5)
		m.global_position = p
		m.look_at(p + hz, Vector3.UP if absf(hz.normalized().y) < 0.98 else Vector3.RIGHT)
		O.surec(m, 0.12, func(x: float):
			m.global_position = p + hz * x
			m.set_instance_shader_parameter("sonum", x / 0.12))
	Sfx.play("whoosh", p, 3.0, 0.12)
