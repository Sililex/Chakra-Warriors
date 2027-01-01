extends RefCounted
## Raiton kart 013 · Shiden Kago v2 (palet V): dört köşede dar ışık izi → gökten dört kol çakar (dört kesik darbe) → köşe direklerinin arasına
## üç kat yatay mor tel gerilir, merkez açık kalır → kapanışta teller içe bükülüp dipte söner.
## Oynanış eskisiyle birebir (raiton_g16.shiden_kago): meşguliyet 0.8, menzil 20, kafes yarıçapı 1.6 × beden ölçeği, içindekilere bağ 2.2 sn,
## 0.12 sn adımlı 2.2 sn döngü (her 6 adımda 0.2 hasar), kapanışta 0.7 hasar (knock 6, launch 3, sersem 0.5, hitstop 0.08).
## Görsel: plan/blender/raiton/v2/shiden_kago.py → data/fx_shiden_kago.bin.

const ID := "shiden_kago"
const RO := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const RY := preload("res://scripts/combat/fx/raiton_v2/r1120_yardim.gd")
const MOR := Color(0.75, 0.55, 1.0)
const L0 := 2.26


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := RO.yukle(ID)
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 20.0)
	var d: Vector3 = pj._face(c, tt)
	pj.anim(c, "cast", 1.3)
	var cw: WeakRef = weakref(c)
	var at: Vector3 = pj.gp(tt.global_position if tt else c.global_position + d * 7.0)
	var olc: float = ClanJutsu.body_scale(tt) if tt else 1.0   # kafes 1.6 m yarıçapla, bedene göre eşit ölçek
	var kafes: Dictionary = _kur(pj, v, at, d, olc) if not v.is_empty() else {}
	Sfx.play("thunder", at, 1.0)
	var caught = []
	for e in pj.enemies_near(c, at, 1.6 * olc):
		caught.append(weakref(e))
		pj.st(e, "bind", 2.2)
	var tick = func(i, _k):
		var cc = cw.get_ref()
		if i % 6 == 0 and cc != null and pj.live(cc):
			for w in caught:
				var e = w.get_ref()
				if e != null and pj.live(e):
					e.take_hit(pj.inf(cc, ID, 0.2, {"knock": 0.0, "kind": "light", "element": "raiton", "hitstop": 0.0}))
	var close = func():
		var cc = cw.get_ref()
		if not kafes.is_empty():
			_kapan(v, kafes, olc)
		Sfx.play("thunder", at, 1.3)
		if cc == null or not pj.live(cc):
			return
		for w in caught:
			var e = w.get_ref()
			if e != null and pj.live(e):
				e.take_hit(pj.inf(cc, ID, 0.7, {"knock": 6.0, "launch": 3.0, "kind": "heavy", "element": "raiton", "stun": 0.5, "hitstop": 0.08}))
				_carp(v, e)
	pj.every(2.2, 0.12, tick, close)


## Köşe izleri → dört kol (0.025 sn arayla) → direkler + 12 tel (alttan üste gerilir). Dönen: {kok, teller: [[mi, a, b, h]], dikmeler}
static func _kur(_pj, v: Dictionary, at: Vector3, d: Vector3, olc: float) -> Dictionary:
	var V := RO.simsek("V", 1.7)
	var kok := Node3D.new()
	RO.sahne().add_child(kok)
	kok.global_position = at
	var yan := d.cross(Vector3.UP).normalized()
	if yan.length() < 0.5:
		yan = Vector3.RIGHT
	var ileri := Vector3(d.x, 0.0, d.z).normalized() if Vector2(d.x, d.z).length() > 0.05 else Vector3.FORWARD
	var kose: Array = []
	for s in [Vector2(1, 1), Vector2(-1, 1), Vector2(-1, -1), Vector2(1, -1)]:
		var p: Vector3 = at + (yan * s.x + ileri * s.y) * 1.13 * olc
		kose.append(Game.jutsu_floor_at(p))
	var uzak := RO.kamera_uzak(at)
	var dikmeler: Array = []
	for i in 4:
		var p: Vector3 = kose[i]
		var iz := RO.mi(v, "isaret", V)
		kok.add_child(iz)
		iz.global_position = p
		iz.rotation.y = randf() * TAU
		iz.scale = Vector3.ONE * olc
		RY.oynat(iz, 0.04, 0.12, 0.15, 0.02, 20.0)
		var gk := RO.mi(v, "kol%d" % (i % 2), V)
		kok.add_child(gk)
		RY.dik(gk, p, 9.0, 9.0, randf() * TAU)
		gk.visible = false
		var dk := RO.mi(v, "dikme", V)
		kok.add_child(dk)
		RY.dik(dk, p, 2.0 * olc, 2.0, randf() * TAU)
		dk.set_instance_shader_parameter("yuru", 0.0)
		dikmeler.append(dk)
		var gec := 0.05 + i * 0.025
		RO.surec(gk, gec + 0.3, func(x: float):
			gk.visible = x >= gec
			var u := x - gec
			gk.set_instance_shader_parameter("yuru", clampf(u / 0.04, 0.0, 1.0) * 1.05 if u < 0.04 else 2.0)
			gk.set_instance_shader_parameter("sonum", clampf((u - 0.1) / 0.2, 0.0, 1.0))
			gk.set_instance_shader_parameter("titre", 0.09)
			dk.set_instance_shader_parameter("yuru", clampf(u / 0.08, 0.0, 1.0) * 1.05 if u < 0.08 else 2.0))
	var teller: Array = []
	if uzak < 70.0:
		for i in 4:
			var a: Vector3 = kose[i]
			var b: Vector3 = kose[(i + 1) % 4]
			if (b - a).cross(Vector3.UP).dot(at - a) > 0.0:   # model teli -X yönüne (içe) büker: merkez solda kalsın
				var x := a
				a = b
				b = x
			for h in 3:
				if uzak > 35.0 and h == 1:
					continue
				var y := (0.35 + h * 0.65) * olc
				var mi := RO.mi(v, "tel%d" % h, V)
				kok.add_child(mi)
				RY.ara(mi, a + Vector3.UP * y, b + Vector3.UP * y, L0, Vector2(0.8, 1.4))
				mi.set_instance_shader_parameter("yuru", 0.0)
				mi.set_instance_shader_parameter("titre", 0.025)
				mi.set_instance_shader_parameter("sik", 14.0)
				var gec := 0.12 + h * 0.04 + i * 0.015
				RO.surec(mi, 2.5, func(x: float):
					mi.set_instance_shader_parameter("yuru", clampf((x - gec) / 0.07, 0.0, 1.0) * 1.05 if x < gec + 0.07 else 2.0))
				teller.append([mi, a, b, y, h])
	var l := RO.isik(kok, 3.0, 8.0, MOR)
	if l:
		l.position = Vector3.UP * 1.5
	RO.surec(kok, 2.75, func(x: float):
		if l:
			l.light_energy = (6.0 if x < 0.15 else 2.5) * (1.0 - clampf((x - 2.2) / 0.4, 0.0, 1.0)))
	return {"kok": kok, "teller": teller, "dikmeler": dikmeler}


## Kapanış: düz teller yerini içe bükülmüş tellere bırakır, teller ve direkler aşağı çöküp dipte söner
static func _kapan(v: Dictionary, k: Dictionary, olc: float) -> void:
	var kok = k["kok"]
	if not is_instance_valid(kok):
		return
	var V := RO.simsek("V", 1.9)
	for e in k["teller"]:
		var eski: MeshInstance3D = e[0] if is_instance_valid(e[0]) else null
		if is_instance_valid(eski):
			eski.visible = false
		var mi := RO.mi(v, "bukuk%d" % int(e[4]), V)
		kok.add_child(mi)
		var a: Vector3 = e[1]
		var b: Vector3 = e[2]
		var y: float = e[3]
		mi.set_instance_shader_parameter("titre", 0.05)
		RO.surec(mi, 0.42, func(x: float):
			var u := clampf(x / 0.42, 0.0, 1.0)
			var yy := y * (1.0 - u * u)
			RY.ara(mi, a + Vector3.UP * yy, b + Vector3.UP * yy, L0, Vector2(0.8, 1.4))
			mi.set_instance_shader_parameter("sonum", clampf((u - 0.45) / 0.55, 0.0, 1.0)))
	for dk in k["dikmeler"]:
		if is_instance_valid(dk):
			var p0: Vector3 = dk.global_position
			RO.surec(dk, 0.42, func(x: float):
				var u := clampf(x / 0.42, 0.0, 1.0)
				dk.global_position = p0 + Vector3.DOWN * 1.6 * olc * u * u
				dk.set_instance_shader_parameter("sonum", clampf((u - 0.4) / 0.6, 0.0, 1.0)))
	RY.flas(kok.global_position + Vector3.UP, 5.0, 8.0, 0.2, MOR)
	RY.kivil(kok.global_position + Vector3.UP * 0.1, 10, Vector3.UP, 80.0, Vector2(1.5, 4.0), ["F5DFFF", "AC61FF"])


## Kapanış vuruşunda kafesteki gövdeye sarılan kısa tel
static func _carp(v: Dictionary, e: Node3D) -> void:
	if v.is_empty() or not is_instance_valid(e):
		return
	var mi := RO.mi(v, "bukuk%d" % randi_range(0, 2), RO.simsek("V", 1.7))
	e.add_child(mi)
	mi.position = Vector3(0.35, 1.0, 0.0)
	mi.rotation = Vector3(0, randf() * TAU, randf_range(-0.4, 0.4))
	mi.scale = Vector3.ONE * 0.4
	RY.oynat(mi, 0.0, 0.25, 0.2, 0.04, 26.0)
