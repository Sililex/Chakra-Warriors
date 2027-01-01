extends RefCounted
## Raiton: Daburu Kuropansā v2 (Raiton rehberi kart 090, palet B): yandan kıskaç kuran iki kara panter.
## Oynanış eskisiyle birebir (raiton_g17.daburu_kuropansa): meşguliyet 0.9, hedef 30 m; +0.25 sn iki panter (sol / sağ): çıkış = önde 1 m +
## yanda 2 m yer + 0.9; yön = nişan + yan*0.5 (yatay); hız 24 güdümlü mermi (0.75, itme 14, sersem 0.7, vuruş donması 0.1; ömür 2.0,
## dönüş 4.0, yarıçap 1.2), her adımda yerin 0.9 m üstünde; isabette sarsıntı 0.5.
## Görsel: plan/blender/raiton/v2/daburu_kuropansa.py → data/fx_daburu_kuropansa.bin. Mat koyu kapalı panter gövdesi (kısa burun, yüksek kürek),
## dört bacak her kare dörtnala (ayak yere basar, kuyruk kalçayı gecikmeli izler), iki panterin omuz yükseklikleri farklı evrede; aradaki ince
## bağ gövdelerin arkasında ve alçakta; her isabette kendi küçük kara çatalı; ORTADAKİ büyük kara çatallanma yalnız iki temas da gerçekleşirse.

const ID := "daburu_kuropansa"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const R := preload("res://scripts/combat/fx/raiton_v2/r81_90_ortak.gd")
const DO := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const KARA := ["343850", "14151F", "06070B"]
const OLC := 1.25
const LEYLAK := Color(0.85, 0.8, 1.0)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.9)
	var tt = pj.tg(c, t, 30.0)
	var h := {"c": c, "tt": tt, "pair": [], "vur": []}   # tutucu: sonradan çalışan işlevler silinmiş düğümü doğrudan yakalamaz
	for sgn in [-1.0, 1.0]:
		pj.after(0.25, func(): _panter(pj, v, h, sgn))
	Sfx.play("roar", c.global_position, 1.0)
	Sfx.play("growl", c.global_position, 0.8, 0.6)   # çift hırlama


static func _panter(pj, v: Dictionary, h: Dictionary, sgn: float) -> void:
	var c: Node3D = h["c"] if is_instance_valid(h["c"]) else null
	if not pj.live(c):
		return
	var tt: Node3D = h["tt"] if is_instance_valid(h["tt"]) else null
	var side: Vector3 = c.face_dir().cross(Vector3.UP).normalized() * sgn
	var from: Vector3 = pj.gp(c.global_position + c.face_dir() + side * 2.0) + Vector3.UP * 0.9
	var dir: Vector3 = (pj.aim_at(c, tt, from) + side * 0.5)
	dir.y = 0.0
	var pan := _govde(v, sgn) if not v.is_empty() else Node3D.new()
	pan.name = "pan"
	if not v.is_empty():
		_cakma(v, from, dir)
	var pr = pj.shot(c, from, dir.normalized(), 24.0, pan, pj.inf(c, ID, 0.75, {"knock": 14.0, "kind": "heavy", "element": "raiton", "stun": 0.7, "hitstop": 0.1}), tt, false, 2.0, func(q, _hd):
		if not v.is_empty():
			_patla(v, q, h)
		pj.shake(0.5))
	pr.homing_turn = 4.0
	pr.radius = 1.2
	var st := {"t": randf() * 0.2 + (0.0 if sgn < 0.0 else 0.17)}
	pr.on_tick = func(q, dt):
		q.global_position.y = Game.jutsu_floor_at(q.global_position).y + 0.9
		var pn: Node3D = q.get_node_or_null("pan")
		if pn:
			st["t"] = float(st["t"]) + dt
			_kos(pn, q.vel, float(st["t"]))
	var pair: Array = h["pair"]
	pair.append(weakref(pr))
	if pair.size() == 2 and not v.is_empty():
		_bag(v, pair[0], pair[1])


## Panter: gövde + damar + 4 bacak (omuz / kalça kökte) + kuyruk; ayak tabanı yerde (kök 0.9 m yukarıda)
static func _govde(v: Dictionary, sgn: float) -> Node3D:
	var kok := Node3D.new()
	var pan := Node3D.new()
	pan.name = "p"
	pan.position = Vector3(0, -0.9, 0)
	pan.scale = Vector3.ONE * OLC
	kok.add_child(pan)
	var m := O.govde(KARA)
	pan.add_child(DO.mi(v, "govde", m, {}, true))
	pan.add_child(R.kanal(v, "damar", "B", {"titre": 0.012, "sik": 22.0}, 1.4))
	for b in [["on_bacak", "on_damar", Vector3(0.18, 0.88, -0.5), "of"], ["arka_bacak", "arka_damar", Vector3(0.18, 0.88, 0.55), "ar"]]:
		for s in [-1.0, 1.0]:
			var kp := Node3D.new()
			kp.name = "%s%s" % [b[3], "L" if s < 0.0 else "R"]
			kp.position = Vector3(b[2].x * s, b[2].y, b[2].z)
			pan.add_child(kp)
			kp.add_child(DO.mi(v, b[0], m, {}, true))
			kp.add_child(R.kanal(v, b[1], "B", {"titre": 0.01, "sik": 20.0}, 1.4))
	var ky := Node3D.new()
	ky.name = "ky"
	ky.position = Vector3(0, 0.95, 0.75)
	pan.add_child(ky)
	ky.add_child(DO.mi(v, "kuyruk", m, {}, true))
	O.isik(kok, 1.2, 4.0, LEYLAK)
	return kok


## Dörtnala (her kare): bacak salınımı, gövde inişi-kalkışı, kuyruk gecikmeli; gövde yatay hız yönüne bakar
static func _kos(kok: Node3D, vel: Vector3, t: float) -> void:
	var f := Vector3(vel.x, 0.0, vel.z)
	if f.length() > 0.1 and kok.is_inside_tree():
		kok.global_basis = Basis.looking_at(f.normalized(), Vector3.UP)
	var pan: Node3D = kok.get_node_or_null("p")
	if pan == null:
		return
	var ph := t * TAU * 3.0
	pan.position = Vector3(0, -0.9 + 0.08 * absf(sin(ph)), 0)
	pan.rotation.x = 0.06 * sin(ph + 0.6)   # omuz yükselip alçalır
	var acilar := {"ofL": ph, "ofR": ph + 0.45, "arL": ph + PI, "arR": ph + PI + 0.45}
	for ad in acilar:
		var b: Node3D = pan.get_node_or_null(ad)
		if b:
			b.rotation.x = 0.65 * sin(float(acilar[ad]))
	var ky: Node3D = pan.get_node_or_null("ky")
	if ky:
		ky.rotation = Vector3(0.25 + 0.15 * sin(ph - 1.2), 0.35 * sin(ph * 0.5 - 1.6), 0)


static func _cakma(v: Dictionary, at: Vector3, dir: Vector3) -> void:
	var c := R.kanal(v, "cakma", "B", {"titre": 0.04, "sik": 26.0}, 1.6)
	O.sahne().add_child(c)
	c.global_position = at
	c.rotation.y = atan2(dir.x, dir.z)
	O.surec(c, 0.25, func(x: float):
		c.scale = Vector3.ONE * (0.6 + 1.2 * x / 0.25)
		c.set_instance_shader_parameter("sonum", x / 0.25))


## İnce bağ: iki panterin arkasında ve alçakta (gövdelerin arkasında kalır); biri gidince söner
static func _bag(v: Dictionary, aw: WeakRef, bw: WeakRef) -> void:
	var bg := R.kanal(v, "bag", "B", {"titre": 0.05, "sik": 24.0, "guc": 0.6}, 1.4)
	O.sahne().add_child(bg)
	O.surec(bg, 2.0, func(_x: float):
		var a = aw.get_ref()
		var b = bw.get_ref()
		if a == null or b == null or not is_instance_valid(a) or not is_instance_valid(b) or not a.is_inside_tree() or not b.is_inside_tree():
			bg.visible = false
			return
		bg.visible = true
		var ga: Vector3 = a.global_position + Vector3(a.vel.x, 0, a.vel.z).normalized() * -0.9 - Vector3.UP * 0.45
		var gb: Vector3 = b.global_position + Vector3(b.vel.x, 0, b.vel.z).normalized() * -0.9 - Vector3.UP * 0.45
		R.ger(bg, ga, gb, 1.0))


## İsabet: kendi küçük kara çatalı; iki isabet 0.35 sn içinde olursa ortada büyük kara çatallanma (birinin ıskalamasında yok)
static func _patla(v: Dictionary, q: Vector3, h: Dictionary) -> void:
	_catal(v, q, 0.7)
	R.isik(q, 7.0, 10.0, 0.2, LEYLAK)
	R.iz(v, "iz", Game.jutsu_floor_at(q), 4.8, 8.0)
	var now := Time.get_ticks_msec() / 1000.0
	var vur: Array = h["vur"]
	vur.append([now, q])
	if vur.size() == 2 and absf(float(vur[1][0]) - float(vur[0][0])) < 0.35:
		var orta: Vector3 = (vur[0][1] as Vector3).lerp(vur[1][1], 0.5)
		_catal(v, Game.jutsu_floor_at(orta), 1.6)
		R.isik(orta, 10.0, 14.0, 0.3, LEYLAK)
		Sfx.play("thunder", orta, 0.8, 0.9)   # koşullu birleşik şok
	else:
		Sfx.play("zap", q, 0.9, 0.7)


static func _catal(v: Dictionary, at: Vector3, s: float) -> void:
	var p := R.kanal(v, "patla", "B", {"titre": 0.06, "sik": 28.0, "yuru": 0.0}, 1.8)
	O.sahne().add_child(p)
	p.global_position = at
	p.rotation.y = randf() * TAU
	O.surec(p, 0.5, func(x: float):
		p.set_instance_shader_parameter("yuru", clampf(x / 0.06, 0.0, 1.0) * 1.05)
		p.scale = Vector3.ONE * s * (0.8 + 0.2 * clampf(x / 0.1, 0.0, 1.0))
		p.set_instance_shader_parameter("sonum", clampf((x - 0.12) / 0.38, 0.0, 1.0)))
	R.kivilcim(at + Vector3.UP * 0.5, 10, Vector3.UP, ["B9E6FF", "202344"])
