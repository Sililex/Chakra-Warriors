extends RefCounted
## Raiton: Sandāboruto v2 (Raiton rehberi kart 058, palet G): hedef üstüne doğrudan düşen dar yıldırım.
## Oynanış eskisiyle birebir (raiton_g1.thunderbolt): meşguliyet 0.9, menzil 30; atış anında hedefin (yoksa 12 m önün) yeri, onun ±2 m
## çevresinde dört nokta; 0.35 + k*0.12 sn'de her noktada 2.6 m küre hasar 0.5 (knock 6, launch 3, heavy, stun 0.6); sarsıntı 0.6.
## Görsel: plan/blender/raiton/v2/thunderbolt.py → data/fx_thunderbolt.bin. Bulut yok (Sandāgēto'dan ayrı): atış anında her iniş
## noktasında yerde küçük odak; 0.24 sn'de iki elden göğe ince iğne; iniş öncesi 0.05 sn ince öncü yukarıdan iner, asıl anda aynı kanal
## kalınlaşır (yan çatallar yere yaklaştıkça kısa), ayak çevresinde kısa radyal çizgiler açılır; her kanal kendi sönümüyle.

const ID := "thunderbolt"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const H := preload("res://scripts/combat/fx/raiton_v2/_r51_yardim.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 0.9)
	var tt = pj.tg(c, t, 30.0)
	var at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 12.0)
	pj.after(0.24, func():
		if pj.live(c):
			var ip := O.mi(v, "sert_ip", O.simsek("G", 1.8), {"titre": 0.03, "sik": 24.0})
			O.sahne().add_child(ip)
			ip.global_position = (pj.live_hand(c, true) + pj.live_hand(c, false)) * 0.5 + Vector3.UP * 0.2
			H.cak(ip, 0.05, 0.15, 0.12))
	for k in 4:
		var q: Vector3 = at + Vector3(randf_range(-2, 2), 0, randf_range(-2, 2))
		_odak(v, pj.gp(q), 0.35 + k * 0.12)
		pj.after(0.30 + k * 0.12, func():   # öncü 0.05 sn önce iner; asıl çakma ve hasar eski anda
			_kanal(v, pj.gp(q), k))
		pj.after(0.35 + k * 0.12, func():
			var g: Vector3 = pj.gp(q)
			_vur(v, g, k)
			for e in pj.hit(c, q + Vector3.UP, 2.6, pj.inf(c, ID, 0.5, {"knock": 6.0, "launch": 3.0, "kind": "heavy", "element": "raiton", "stun": 0.6})):
				if e is Node3D:
					_isabet(v, e))
	pj.shake(0.6)
	Sfx.play("thunder", at, 0.7)


## Yerde küçük odak: içe bakan çentikler yavaşça döner, inişte söner
static func _odak(v: Dictionary, g: Vector3, sure: float) -> void:
	if O.kamera_uzak(g) > 60.0:
		return
	var m := O.mi(v, "sert_odak", O.simsek("G", 1.5), {"titre": 0.01, "sik": 12.0, "guc": 0.6, "yuru": 0.0})
	O.sahne().add_child(m)
	m.global_position = g
	O.surec(m, sure + 0.15, func(x: float):
		m.rotation.y = x * 2.0
		m.set_instance_shader_parameter("yuru", clampf(x / 0.15, 0.0, 2.0))
		m.scale = Vector3.ONE * (1.0 - 0.35 * clampf(x / sure, 0.0, 1.0))
		m.set_instance_shader_parameter("sonum", clampf((x - sure) / 0.15, 0.0, 1.0)))


## Kanal: 0.05 sn ince öncü (yukarıdan aşağı), sonra kalın 0.08 sn, 0.2 sn sönüm
static func _kanal(v: Dictionary, g: Vector3, k: int) -> void:
	var m := O.mi(v, "sert_kanal", O.simsek("G", 1.9), {"titre": 0.12, "sik": 26.0, "yuru": 0.0, "guc": 0.3})
	O.sahne().add_child(m)
	m.global_position = g
	m.rotation.y = k * 2.1
	O.surec(m, 0.33, func(x: float):
		m.set_instance_shader_parameter("yuru", clampf(x / 0.05, 0.0, 2.0))
		m.set_instance_shader_parameter("guc", 0.3 if x < 0.05 else 1.0 - 0.4 * clampf((x - 0.1) / 0.2, 0.0, 1.0))
		m.set_instance_shader_parameter("sonum", clampf((x - 0.13) / 0.2, 0.0, 1.0)))


## Asıl iniş: radyal çizgiler + yanık + kısa ışık + kıvılcım
static func _vur(v: Dictionary, g: Vector3, k: int) -> void:
	var uzak := O.kamera_uzak(g)
	var rd := O.mi(v, "sert_radyal", O.simsek("G", 1.8), {"titre": 0.03, "sik": 22.0, "yuru": 0.0})
	O.sahne().add_child(rd)
	rd.global_position = g
	rd.rotation.y = k * 1.7
	H.cak(rd, 0.06, 0.1, 0.45)
	H.iz(v, "yanik", g, Vector2(4.2, 4.2) * VFX.yog, 14.0)
	O.YI.ekle(g, 2.0 * VFX.yog, O.YI.YANIK, 14.0)
	var il := Node3D.new()
	O.sahne().add_child(il)
	il.global_position = g + Vector3.UP * 1.5
	var l := O.isik(il, 5.0, 14.0, Color(0.6, 0.8, 1.0))
	O.surec(il, 0.3, func(x: float):
		if l:
			l.light_energy = 5.0 * (1.0 - x / 0.3))
	if uzak < 50.0:
		var kv := O.kivilcim(10 if uzak < 20.0 else 4, 0.2, Vector3.UP, 70.0, 2.5, 7.0, ["D9F5FF", "559CED"])
		O.sahne().add_child(kv)
		kv.global_position = g + Vector3.UP * 0.1
		kv.get_tree().create_timer(0.6).timeout.connect(kv.queue_free)
	Sfx.play("rai_kaminari_yer", g, 1.0 + 0.06 * k, 0.55)


static func _isabet(v: Dictionary, e: Node3D) -> void:
	if not is_instance_valid(e) or O.kamera_uzak(e.global_position) > 45.0:
		return
	var m := O.mi(v, "sert_radyal", O.simsek("G", 1.6), {"titre": 0.04, "sik": 24.0, "guc": 0.6})
	e.add_child(m)
	m.position = Vector3(0, 0.05, 0)
	m.scale = Vector3.ONE * 0.5
	O.surec(m, 0.6, func(x: float):
		m.rotation.y = x * 3.0
		m.set_instance_shader_parameter("sonum", clampf((x - 0.3) / 0.3, 0.0, 1.0)))
