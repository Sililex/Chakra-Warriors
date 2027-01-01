extends RefCounted
## Suiton: Mizukagami no Jutsu v2 (Suiton rehberi kart 048): yansımasından çıkan teknik kopyası.
## Oynanış eskisiyle birebir (suiton_g10.suiton_mizukagami_no_jutsu): hedef 18 m (yoksa iptal), meşguliyet 0.9; ayna hedefin 2.4 m
## önünde (yapana doğru), 1.5 sn boyunca 0.05 sn'de bir hedefin 2 m'ye gelen mermilerini yutar; 0.6 sn'de hedefin görünüşünde kopya
## (aynı yansıma klonu, ömür 1.6), 0.35 sn sonra hedefe hasar 1.4, knock 12, heavy; kopya silinir; 1.75 sn'de ayna dağılır.
## Görsel: plan/blender/suiton/v2/suiton_mizukagami_no_jutsu.py → data/fx_suiton_mizukagami_no_jutsu.bin. Su düzlemi önce ayak hizasında
## belirip dikilir; kopya yüzeyden ayrılırken kenardaki su bağları tek tek kopar; bitince görüntü dalgaya kırılıp aynaya çöker.
## Kopya opak (yarı saydamlık kaldırıldı, rehber 25); oynanış çağrısı tek (görsel kopya ikinci saldırı yapmaz).

const ID := "suiton_mizukagami_no_jutsu"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")


static func _duz(v: Vector3) -> Vector3:
	v.y = 0.0
	return v.normalized() if v.length() > 0.01 else Vector3.FORWARD


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var tt = pj.tg(c, t, 18.0)
	pj.busy(c, 0.9)
	if tt == null:
		return
	var face = c.global_position - tt.global_position
	face.y = 0
	face = face.normalized() if face.length() > 0.1 else -c.face_dir()
	var at = pj.gp(tt.global_position + face * 2.4)
	var cp: Vector3 = at + Vector3.UP * 1.55
	# silinebilen düğümler sözlükte (gecikmeli lambdalar düğüm yakalamaz)
	var H := {"tt": tt, "ayna": null, "r": null}
	H["ayna"] = _ayna(v, at, cp, -face)
	pj.after(1.75, func():
		_dagil(pj, v, H, cp, at, -face))
	# ayna dikken rakibin mermilerini yutar
	pj.every(1.5, 0.05, func(_i, _k):
		if H["ayna"] == null or not is_instance_valid(H["ayna"]):
			return
		var hedef = H["tt"] if is_instance_valid(H["tt"]) else null
		if hedef == null:
			return
		for n in pj.get_tree().current_scene.get_children():
			if n is Projectile and not n.dead and n.get("shooter") == hedef and n.global_position.distance_to(cp) < 2.0:
				_yut(n.global_position, face)
				n.queue_free(), Callable())
	pj.after(0.6, func():
		var hedef = H["tt"] if is_instance_valid(H["tt"]) else null
		if not pj.live(hedef):
			return
		# yansıma: rakibin kendisi (görünüşü), aynadan çıkıp ona saldırır
		var r = ShadowClone.new()
		var tm = hedef.get("model")
		r.look = (tm.look.duplicate() if tm and is_instance_valid(tm) else c.model.look.duplicate())
		r.life = 1.6
		r.timed = true
		pj.get_tree().current_scene.add_child(r)
		r.team = c.get("team")
		r.global_position = at
		r.tgt = hedef
		H["r"] = r
		_baglar(v, H, cp, at)
		pj.after(0.35, func():
			var h2 = H["tt"] if is_instance_valid(H["tt"]) else null
			if pj.live(h2):
				var dd := _duz(h2.global_position - at)
				_vurus(v, h2.global_position + Vector3.UP - dd * 0.9, dd)
				h2.take_hit(pj.inf(c, "suiton_mizukagami_no_jutsu", 1.4, {"knock": 12.0, "kind": "heavy", "element": "suiton"}))
			var rr = H["r"]
			if rr != null and is_instance_valid(rr):
				_cokus(pj, v, pj.gp(rr.global_position))
				rr.queue_free()))
	Sfx.play("water", at, 0.9)


## Ayna: ayak hizasında yatay belirir, 0.3 sn'de dikilir (yüzü hedefe); dalgalı köpüklü dudak
static func _ayna(v: Dictionary, at: Vector3, cp: Vector3, ileri: Vector3) -> Node3D:
	var W := O.su("W", 0.6)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	var piv := Node3D.new()
	kok.add_child(piv)
	var ay := O.mi(v, "ayna", W, {"akis": 0.15, "dalga": 0.015, "kopuk": 1.0})
	var hl := O.mi(v, "halka", W, {"akis": 1.5, "dalga": 0.03, "kopuk": 1.0})
	piv.add_child(ay)
	piv.add_child(hl)
	kok.global_position = at
	kok.look_at(at + ileri, Vector3.UP)
	O.surec(kok, 1.95, func(x: float):
		var u := clampf(x / 0.3, 0.0, 1.0)
		u = u * u * (3.0 - 2.0 * u)
		# yatay (yüzü yukarı) → dik (yüzü hedefe), yükselerek göğüs hizasına
		piv.rotation.x = lerpf(PI * 0.5, 0.0, u)
		piv.position = Vector3(0, lerpf(0.05, cp.y - at.y, u), 0)
		piv.scale = Vector3.ONE * (0.4 + 0.6 * minf(1.0, x / 0.2))
		hl.rotation.z = x * 0.6
		if x > 1.75:
			# dağılış: dalgaya kırılıp çöker (kenardan içe)
			var k := (x - 1.75) / 0.2
			piv.scale = Vector3(1.0 + 0.2 * k, 1.0 - 0.8 * k, 1.0)
			ay.set_instance_shader_parameter("sonum", k)
			hl.set_instance_shader_parameter("sonum", k))
	Sfx.play("water", cp, 1.6, 0.5)
	return kok


## Kopya aynadan ayrılırken kenardaki 6 su bağı gerilir ve tek tek kopar (0.6-0.95 sn)
static func _baglar(v: Dictionary, H: Dictionary, cp: Vector3, at: Vector3) -> void:
	var W := O.su("W", 0.6)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	var bl: Array = []
	for i in 6:
		var m := O.mi(v, "bag", W, {"akis": 2.0, "dalga": 0.0})
		kok.add_child(m)
		var a := i * TAU / 6.0
		bl.append([m, a, 0.08 + i * 0.045])
	O.surec(kok, 0.4, func(x: float):
		var r = H["r"]
		var hp: Vector3 = (r.global_position if r != null and is_instance_valid(r) else at) + Vector3.UP * 1.0
		var ay = H["ayna"]
		var bas: Basis = (ay.global_basis if ay != null and is_instance_valid(ay) else Basis.IDENTITY)
		for e in bl:
			var m: MeshInstance3D = e[0]
			var a: float = e[1]
			var p0: Vector3 = cp + (bas.x * cos(a) + Vector3.UP * sin(a)) * 1.05
			var p1: Vector3 = hp + (bas.x * cos(a) * 0.3 + Vector3.UP * sin(a) * 0.6)
			var dv := p1 - p0
			var ln := dv.length()
			if ln > 0.05:
				m.global_transform = Transform3D(Basis.looking_at(dv / ln, Vector3.UP if absf(dv.y / ln) < 0.98 else Vector3.RIGHT) * Basis.from_scale(Vector3(1, 1, ln)), p0)
			m.set_instance_shader_parameter("sonum", clampf((x - float(e[2])) / 0.06, 0.0, 1.0)))


## Mermi aynaya yutulur: küçük halka damla
static func _yut(p: Vector3, face: Vector3) -> void:
	var d := O.damla(10, 0.2, face, 70.0, 1.5, 3.5, ["C3F4FA", "289BBF"], true)
	O.sahne().add_child(d)
	d.global_position = p
	d.get_tree().create_timer(0.8).timeout.connect(d.queue_free)
	Sfx.play("water", p, 1.4, 0.4)


## Kopyanın darbesi: keskin hilal sıçrama (0.25 sn) + damla
static func _vurus(v: Dictionary, p: Vector3, dd: Vector3) -> void:
	var m := O.mi(v, "vurus", O.su("W", 0.6), {"akis": 3.0, "dalga": 0.02, "kopuk": 1.0})
	O.sahne().add_child(m)
	m.global_position = p
	m.look_at(p + dd, Vector3.UP)
	m.rotate_object_local(Vector3.FORWARD, 0.6)
	O.surec(m, 0.28, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.1, 0.0, 1.0), 2.0)
		m.scale = Vector3.ONE * (0.5 + 0.9 * u) * 1.2
		m.set_instance_shader_parameter("sonum", clampf((x - 0.1) / 0.18, 0.0, 1.0)))
	var d := O.damla(14, 0.3, dd + Vector3.UP * 0.4, 45.0, 4.0, 8.0, ["C3F4FA", "289BBF"], true)
	O.sahne().add_child(d)
	d.global_position = p + dd * 0.9
	d.get_tree().create_timer(1.0).timeout.connect(d.queue_free)
	Sfx.play("water", p, 1.0, 0.8)


## Kopya biter: su gövdesi yukarıdan aşağı çöker, yere yayılır
static func _cokus(pj, v: Dictionary, g: Vector3) -> void:
	var W := O.su("W", 0.6)
	var m := O.mi(v, "cokus", W, {"akis": 2.5, "dalga": 0.06, "kopuk": 1.0})
	O.sahne().add_child(m)
	m.global_position = g
	O.surec(m, 0.5, func(x: float):
		var u := clampf(x / 0.5, 0.0, 1.0)
		m.scale = Vector3(1.0 + 0.8 * u, 1.0 - 0.7 * u * u, 1.0 + 0.8 * u)
		m.set_instance_shader_parameter("sonum", u * 0.9))
	_leke(v, g, 1.2, 3.0)
	var d := O.damla(18, 0.5, Vector3.UP, 90.0, 2.0, 5.0, ["C3F4FA", "289BBF"], true)
	O.sahne().add_child(d)
	d.global_position = g + Vector3.UP
	d.get_tree().create_timer(1.0).timeout.connect(d.queue_free)


## Ayna dağılır (1.75 sn): dökülen su + 0.35 sn sonra yerde iz
static func _dagil(pj, v: Dictionary, H: Dictionary, cp: Vector3, at: Vector3, ileri: Vector3) -> void:
	var d := O.damla(22, 0.8, Vector3.UP, 110.0, 2.0, 5.0, ["C3F4FA", "289BBF"], true)
	O.sahne().add_child(d)
	d.global_position = cp
	d.get_tree().create_timer(1.2).timeout.connect(d.queue_free)
	Sfx.play("water", cp, 1.2, 0.7)
	pj.after(0.35, func():
		_leke(v, at, 1.8, 4.0))


static func _leke(v: Dictionary, g: Vector3, r: float, om: float) -> void:
	var wl := WaterWaves.surface_at(g, 1.0)
	if not is_nan(wl):
		WaterWaves.react(Vector3(g.x, wl, g.z), r, "water")
		return
	O.YI.ekle(g, r, O.YI.SU, om)
	var m := O.mi(v, "leke", O.su("W", 0.6), {"akis": 0.2, "dalga": 0.0, "kopuk": 0.6})
	O.sahne().add_child(m)
	m.global_position = g + Vector3.UP * 0.02
	m.rotation.y = randf() * TAU
	O.surec(m, om, func(x: float):
		var k := r * (0.5 + 0.5 * minf(1.0, x / 0.3))
		m.scale = Vector3(k, 1.0, k)
		m.set_instance_shader_parameter("sonum", clampf((x - om + 1.2) / 1.2, 0.0, 1.0)))
