extends RefCounted
## 088 Suiton: Suichū v2 (Suiton rehberi): hedefin tam altından vuran dar, dik su pistonu.
## Oynanış eskisiyle birebir (suiton_g5.suichu): meşguliyet 0.6, menzil 22; hedefin (yoksa 9 m önün) zemininde; 0.3 sn sonra
## 2.4 m içindeki düşmanlara vuruş (1.3, itme 2, fırlatma 14, ağır). Sayaç / alan yok.
## Görsel: plan/blender/suiton/v2/suiton_suichu.py → data/fx_suiton_suichu.bin. 0-0.3 sn ayak altında parlak disk yoğunlaşır;
## 0.3 sn'de dar çekirdek 0.12 sn'de 10 m'ye fırlar (tabanda dar sıçrama halkası), 0.85 sn'de ucunda dar taç kırılır ve dıştan geri
## düşen damlalar yüksekliği çizer; ardından piston tepeden keskin biçimde kopup çekilir, aşağı inen su tabanda göl olur.

const ID := "suiton_suichu"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const AW := preload("res://scripts/combat/fx/suiton_v2/s081_awa.gd")
const KO := preload("res://scripts/combat/fx/katon_v2/ortak.gd")   # yalnız ışık sınırı
const H := 10.0


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 0.6)
	var tt = pj.tg(c, t, 22.0)
	var at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 9.0)
	var f: Vector3 = at - c.global_position
	f.y = 0.0
	f = f.normalized() if f.length() > 0.05 else Vector3.FORWARD
	_disk(pj, v, at)
	pj.after(0.3, func():
		_piston(pj, v, at, f)
		for e in pj.enemies_near(c, at, 2.4):
			if pj.live(e):
				pj.hit(c, e.global_position + Vector3.UP, e.radius + 0.4, pj.inf(c, "suiton_suichu", 1.3, {"knock": 2.0, "launch": 14.0, "kind": "heavy", "element": "suiton"})))
	Sfx.play("water", at, 0.9)


## Hazırlık: ayak tabanında parlak disk yoğunlaşır (dıştan içe büzülür), basınç valfi sesi
static func _disk(pj, v: Dictionary, at: Vector3) -> void:
	var d := O.mi(v, "disk", O.su(["126484", "40C5DE", "E1FFFF"], 0.55), {"dalga": 0.02, "akis": -2.0, "kopuk": 1.0})
	pj.scene_add(d, at + Vector3.UP * 0.03)
	O.surec(d, 0.4, func(x: float):
		var u := clampf(x / 0.3, 0.0, 1.0)
		d.scale = Vector3(1.4 - 0.5 * u, 1.0 + 2.0 * u, 1.4 - 0.5 * u)
		d.rotation.y = x * 4.0
		d.set_instance_shader_parameter("sonum", clampf((x - 0.3) / 0.1, 0.0, 1.0)))
	Sfx.play("wind", at, 1.6, 0.35)


static func _piston(pj, v: Dictionary, at: Vector3, f: Vector3) -> void:
	var uzak := O.kamera_uzak(at)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at
	kok.rotation.y = atan2(-f.x, -f.z)
	var W := "W"
	var ps := O.mi(v, "piston", O.su(W, 0.6), {"dalga": 0.05, "akis": -4.0, "kopuk": 1.0})
	kok.add_child(ps)
	var tp := O.mi(v, "tepe", O.su(W, 0.6), {"dalga": 0.04, "salinim": 0.06, "akis": 2.5, "sonum": 1.0})
	kok.add_child(tp)
	var et := O.mi(v, "etek", O.su(W, 0.6), {"dalga": 0.04, "salinim": 0.04, "akis": 2.0})
	kok.add_child(et)
	var l := KO.isik(kok, 3.5, 9.0, Color(0.45, 0.7, 1.0))
	if l:
		l.position = Vector3(0, 1.5, 0)
	# 0-0.12 fırlama, 0.12-0.55 tutuş, 0.55 taç (eski 0.85 - 0.3), 0.62-0.9 tepeden kopma + çekilme
	O.surec(kok, 1.0, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.12, 0.0, 1.0), 3.0)
		var k := clampf((x - 0.62) / 0.28, 0.0, 1.0)
		ps.scale = Vector3(1.0 - 0.15 * k, maxf(0.02, u * (1.0 - 0.75 * k * k)), 1.0 - 0.15 * k)
		ps.set_instance_shader_parameter("sonum", k * 1.05)
		tp.position = Vector3(0, H * u, 0)
		var tc := clampf((x - 0.55) / 0.12, 0.0, 1.0)
		tp.scale = Vector3.ONE * (0.6 + 1.2 * tc)
		tp.set_instance_shader_parameter("sonum", 1.0 - tc + clampf((x - 0.7) / 0.25, 0.0, 1.0))
		et.scale = Vector3(1.0, maxf(0.05, u) * (1.0 - 0.6 * k), 1.0)
		et.set_instance_shader_parameter("sonum", clampf((x - 0.4) / 0.45, 0.0, 1.0))
		if l:
			l.light_energy = 3.5 * (1.0 - clampf(x / 0.9, 0.0, 1.0)))
	pj.after(0.55, func():
		if uzak < 50.0:
			var dr := O.damla(40 if uzak < 20.0 else 16, 0.8, Vector3.UP, 75.0, 3.0, 7.0, ["C3F4FA", "289BBF"])
			O.sahne().add_child(dr)
			dr.global_position = at + Vector3.UP * (H - 0.2)
			dr.get_tree().create_timer(1.6).timeout.connect(dr.queue_free)
		Sfx.play("water", at + Vector3.UP * H, 1.2, 0.6))
	if uzak < 40.0:
		var db := O.damla(20, 0.9, Vector3.UP, 60.0, 3.0, 6.0, ["C3F4FA", "289BBF"])
		O.sahne().add_child(db)
		db.global_position = at + Vector3.UP * 0.3
		db.get_tree().create_timer(1.0).timeout.connect(db.queue_free)
	# aşağı inen su tabanda toplanır (eski iz 6.8 m, 5 sn)
	pj.after(0.7, func():
		if WaterWaves.ground_on_water(at, 3.4, "rock"):
			return
		var hv := O.mi(v, "havuz", O.su(W, 0.62), {"dalga": 0.01, "akis": 0.6, "kopuk": 1.0})
		pj.scene_add(hv, at + Vector3.UP * 0.02)
		O.surec(hv, 5.0, func(x: float):
			var b := 1.0 - pow(1.0 - clampf(x / 0.6, 0.0, 1.0), 2.0)
			hv.scale = Vector3(3.4 * (0.3 + 0.7 * b), 1.0, 3.4 * (0.3 + 0.7 * b))
			hv.set_instance_shader_parameter("sonum", clampf((x - 3.0) / 2.0, 0.0, 1.0)))
		AW.YI.ekle(at, 3.4, AW.YI.SU, 6.0))
	Sfx.play("water", at, 0.7, 0.8)
