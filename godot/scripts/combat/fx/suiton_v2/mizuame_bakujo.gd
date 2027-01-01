extends RefCounted
## Mizuame Bakujō v2 (Suiton rehberi kart 074): ağızdan çıkan çok telli şurup ağı. Dudakta kalın damla ince köprülere ayrılır;
## üç ağır topak güdümlü uçar, her biri ağızla arasında boncuklu, ortası sarkan bir tel çeker. Vurduğu hedefe yassı yapışır ve gövdeyi
## çapraz tellerle sarar (alt teller ağırlıkla sarkar, sarkıntılar damlar); bağ bitince önce üst gergin teller, sonra alt ağır teller kopar.
## Iskada yerde yalnız küçük loblu leke (göl yok).
## Oynanış eskisiyle birebir (suiton_g7.mizuame_bakujo): meşguliyet 0.7, menzil 18, 0.25 sn sonra ağızdan 3 güdümlü atış (±0.1 rad),
## hız 26, 0.3 hasar (knock 0, light), ömür 1.2, yarıçap 0.5, dönüş 3.0; isabet eden canlı hedefe 3 sn "bind"; "water" sesi.
## Görsel: plan/blender/suiton/v2/mizuame_bakujo.py → data/fx_mizuame_bakujo.bin

const ID := "mizuame_bakujo"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const KEY := "mzb_ag"

static var _sm: ShaderMaterial


## Ortak sıvı malzemesinin sarkan eşi: tel ortası (yerel -Z 0..1) aşağı sarkar (dünyada 0.25 * sarkma m)
static func _sark_mat() -> ShaderMaterial:
	if _sm == null:
		var sh := Shader.new()
		sh.code = Game.sh(O.SU_SH.replace("instance uniform float evre = 0.0;", "instance uniform float evre = 0.0;\ninstance uniform float sarkma = 0.0;") \
			.replace("vc = COLOR;", "vc = COLOR;\n\tVERTEX.y += sarkma * VERTEX.z * (1.0 + VERTEX.z);"))
		_sm = ShaderMaterial.new()
		_sm.shader = sh
		for k in 3:
			_sm.set_shader_parameter("c%d" % k, Color(O.AILE["Y"][k]))
		_sm.set_shader_parameter("kopuk_esik", 0.6)
	return _sm


static func _yum(x: float) -> float:
	x = clampf(x, 0.0, 1.0)
	return x * x * (3.0 - 2.0 * x)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.7)
	var tt = pj.tg(c, t, 18.0)
	var h := {"c": c, "tt": tt}   # gecikmeli işlerde silinmiş düğüm yakalanmasın
	if not v.is_empty():
		_dudak(pj, v, h)
	pj.after(0.25, func():
		var cc = h["c"]
		if not is_instance_valid(cc) or not pj.live(cc):
			return
		var hd = h["tt"]
		if hd != null and not is_instance_valid(hd):
			hd = null
		var mo: Vector3 = pj._mouth_pos(cc)
		for i in 3:
			var top: Node3D = null
			if not v.is_empty():
				top = Node3D.new()
				var m := O.mi(v, "top", O.su("Y"), {"dalga": 0.02, "akis": 1.2, "salinim": 0.04, "kopuk": 0.0})
				m.scale = Vector3.ONE * 0.4
				top.add_child(m)
				var tw := m.create_tween()
				tw.tween_property(m, "scale", Vector3.ONE, 0.12)
			var pr = pj.shot(cc, mo, pj.aim_at(cc, hd, mo).rotated(Vector3.UP, (i - 1) * 0.1), 26.0, top, pj.inf(cc, "mizuame_bakujo", 0.3, {"knock": 0.0, "kind": "light", "element": "suiton"}), hd, false, 1.2, func(p, hh):
				if not v.is_empty():
					if hh and pj.live(hh):
						_ag(v, hh, p)
					else:
						_erime(v, pj.gp(p))
				if hh and pj.live(hh) and hh.has_method("apply_status"):
					hh.apply_status("bind", 3.0))
			pr.radius = maxf(0.5, 0.25)
			pr.homing_turn = 3.0
			if not v.is_empty():
				_ip(pj, v, h, pr))
	Sfx.play("water", c.global_position, 1.3)


## Dudakta kalın damla + köprüler (0-0.32 sn, ağzı izler)
static func _dudak(pj, v: Dictionary, h: Dictionary) -> void:
	var m := O.mi(v, "dudak", O.su("Y"), {"dalga": 0.01, "akis": 0.8, "salinim": 0.02, "kopuk": 0.0})
	O.sahne().add_child(m)
	O.surec(m, 0.34, func(x: float):
		var cc = h["c"]
		if not is_instance_valid(cc):
			m.visible = false
			return
		var a: Vector3 = pj._mouth_pos(cc)
		var fd: Vector3 = cc.face_dir()
		m.global_position = a
		m.look_at(a + fd, Vector3.UP)
		var u := _yum(x / 0.2)
		m.scale = Vector3(0.6 + 0.6 * u, 0.6 + 0.6 * u, 0.4 + 1.2 * u)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.24) / 0.1, 0.0, 1.0)))


## Ağız ile topak arasında boncuklu tel; topak düşünce son noktada kalır, sarkıp kopar
static func _ip(pj, v: Dictionary, h: Dictionary, pr) -> void:
	var m := O.mi(v, "ip", _sark_mat(), {"dalga": 0.01, "akis": 0.6, "kopuk": 0.0})
	O.sahne().add_child(m)
	var tut := {"pr": pr, "son": pr.global_position, "bit": -1.0, "a": pr.global_position}
	O.surec(m, 3.2, func(x: float):
		var p = tut["pr"]
		if float(tut["bit"]) < 0.0:
			if p != null and is_instance_valid(p) and not p.dead:
				tut["son"] = p.global_position
			else:
				tut["bit"] = x
		var cc = h["c"]
		if is_instance_valid(cc) and pj.live(cc):
			tut["a"] = pj._mouth_pos(cc)
		var a: Vector3 = tut["a"]
		var b: Vector3 = tut["son"]
		var ln := a.distance_to(b)
		m.visible = ln > 0.3
		if not m.visible:
			return
		var y := (b - a) / ln
		m.global_transform = Transform3D(Basis.looking_at(y, Vector3.UP if absf(y.y) < 0.98 else Vector3.RIGHT) * Basis.from_scale(Vector3(1, 1, ln)), a)
		var kop := 0.0 if float(tut["bit"]) < 0.0 else clampf((x - float(tut["bit"])) / 0.4, 0.0, 1.0)
		m.set_instance_shader_parameter("sarkma", ln * 0.12 + 3.0 * kop)
		m.set_instance_shader_parameter("sonum", kop)
		if kop >= 1.0:
			m.queue_free())


## Hedefi saran ağ (hedefin çocuğu; ölünce / silinince onunla gider). Yeni isabet süreyi uzatır.
static func _ag(v: Dictionary, hh: Node3D, p: Vector3) -> void:
	var eski = hh.get_meta(KEY) if hh.has_meta(KEY) else null
	if eski is Dictionary and is_instance_valid(eski.get("n")):
		eski["son"] = float(eski["t"]) + 3.0
		_yapis(v, eski["n"], hh, p)
		return
	var Y := O.su("Y")
	var boy := float(hh.get("height")) if hh.get("height") != null else 1.8
	var rad := float(hh.get("radius")) if hh.get("radius") != null else 0.45
	var kok := Node3D.new()
	hh.add_child(kok)
	kok.position = Vector3.ZERO
	kok.rotation.y = randf() * TAU
	kok.scale = Vector3(maxf(0.8, rad / 0.45), boy / 1.9, maxf(0.8, rad / 0.45))
	var ag := O.mi(v, "ag", Y, {"dalga": 0.01, "akis": 0.4, "salinim": 0.0, "kopuk": 0.0})
	kok.add_child(ag)
	var sk := []
	for k in 3:
		var s := O.mi(v, "sarkinti", Y, {"dalga": 0.0, "akis": 1.0, "salinim": 0.03, "kopuk": 0.0})
		kok.add_child(s)
		var a := k / 3.0 * TAU + 0.4
		s.position = Vector3(cos(a) * 0.55, 0.55 - 0.2 * k, sin(a) * 0.55)
		s.scale = Vector3(1, 0.05, 1)
		sk.append([s, s.position.y])
	var drm := {"n": kok, "t": 0.0, "son": 3.0}
	hh.set_meta(KEY, drm)
	_yapis(v, kok, hh, p)
	O.surec(kok, 30.0, func(x: float):
		drm["t"] = x
		var u := _yum(x / 0.18)
		kok.get_child(0).scale = Vector3(1.0 + 0.5 * (1.0 - u), 0.85 + 0.15 * u, 1.0 + 0.5 * (1.0 - u))
		var son: float = drm["son"]
		var kop := clampf((x - son) / 0.55, 0.0, 1.0)   # üst teller önce (A sırası)
		ag.set_instance_shader_parameter("sonum", kop)
		for i in sk.size():
			var s: MeshInstance3D = sk[i][0]
			var g := _yum((x - 0.25 - 0.15 * i) / 0.6)
			s.scale = Vector3(1, maxf(0.05, g * (1.0 + 0.6 * kop)), 1)
			s.position.y = float(sk[i][1]) - 0.9 * kop * kop
			s.set_instance_shader_parameter("sonum", clampf((x - son - 0.25) / 0.4, 0.0, 1.0))
		for ch in kok.get_children():
			if ch.has_meta("yapis"):
				(ch as GeometryInstance3D).set_instance_shader_parameter("sonum", clampf((x - son - 0.1) / 0.5, 0.0, 1.0))
		if x > son + 0.7:
			var pa := kok.get_parent()
			if pa and pa.has_meta(KEY) and pa.get_meta(KEY) == drm:
				pa.remove_meta(KEY)
			kok.queue_free())
	Sfx.play("water", p, 1.6, 0.5)


## Temas noktasında gövdeye yassı yapışan leke (aşağı akan dil)
static func _yapis(v: Dictionary, kok: Node3D, hh: Node3D, p: Vector3) -> void:
	var m := O.mi(v, "yapisma", O.su("Y"), {"dalga": 0.0, "akis": 0.3, "kopuk": 0.0})
	m.set_meta("yapis", true)
	kok.add_child(m)
	var lp := kok.to_local(p)
	var yat := Vector3(lp.x, 0.0, lp.z)
	yat = yat.normalized() if yat.length() > 0.05 else Vector3.FORWARD
	lp.y = clampf(lp.y, 0.5, 1.6)
	m.position = yat * 0.52 + Vector3(0, lp.y, 0)
	m.basis = Basis.looking_at(-yat, Vector3.UP)
	var tw := m.create_tween()
	m.scale = Vector3(0.3, 0.3, 0.3)
	tw.tween_property(m, "scale", Vector3.ONE, 0.1)


## Iskada yerde küçük loblu leke, 3 sn'de çekilir
static func _erime(v: Dictionary, g: Vector3) -> void:
	var m := O.mi(v, "erime", O.su("Y"), {"dalga": 0.01, "akis": 0.3, "kopuk": 0.0})
	O.sahne().add_child(m)
	m.global_position = g + Vector3.UP * 0.02
	m.rotation.y = randf() * TAU
	O.surec(m, 3.2, func(x: float):
		var u := _yum(x / 0.15)
		m.scale = Vector3(0.5 + 0.5 * u, maxf(0.05, u), 0.5 + 0.5 * u)
		m.set_instance_shader_parameter("sonum", clampf((x - 2.4) / 0.8, 0.0, 1.0)))
