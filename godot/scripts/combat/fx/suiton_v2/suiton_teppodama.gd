extends RefCounted
## Suiton: Teppōdama v2 (Suiton rehberi kart 041): yoğun, neredeyse yuvarlak dev su mermisi.
## Oynanış eskisiyle birebir (suiton_g1.teppodama + SuitonFXA._water_bolt): meşguliyet 0.8, çıkış ağız + yön*1.1, menzil 26,
## 0.3 sn gecikme, hız 22, ömür 1.6, güdümsüz, hasar 1.8, knock 20, launch 3, heavy, hitstop 0.05, yarıçap 0.35 + 3*0.4, sarsıntı 0.3.
## Görsel: plan/blender/suiton/v2/suiton_teppodama.py → data/fx_suiton_teppodama.bin. Ağızda boyunlu cep kabarır; uçuşta ön yüz gergin,
## içte iki hilal yansıma farklı hızla döner, arkada burgulu dil + geride kalan damlalar; temasta ön düzleşir, kütle halka taç olup geri sıçrar.

const ID := "suiton_teppodama"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const KA := preload("res://scripts/combat/fx/katon_alev.gd")


## Ağız (kafa kemiği; yoksa eski sabit yer) — eski suiton_g1._agiz ile aynı hesap
static func _agiz(c: Node3D) -> Vector3:
	var ba = KA.agiz_bagla(c)
	if ba != null and (ba as Node3D).is_visible_in_tree():
		var p: Vector3 = ba.global_position
		if p.distance_to(c.global_position) < 4.0 and p.y > c.global_position.y + 0.3:
			return p + ba.global_basis.y.normalized() * 0.06 + c.face_dir() * 0.2
	return c.global_position + Vector3.UP * 1.55 + c.face_dir() * 0.4


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 0.8)
	var mo := _agiz(c)
	var from: Vector3 = mo + c.face_dir() * 1.1
	_cep(pj, c, v)
	var H := {"tt": pj.tg(c, t, 26.0)}   # hedef silinebilir: lambda düğümü değil sözlüğü yakalar
	pj.after(0.3, func():
		if not pj.live(c):
			return
		var tt = H["tt"] if is_instance_valid(H["tt"]) else null
		var dir: Vector3 = pj.aim_at(c, tt, from)
		var info := {"knock": 8.0 * 2.0, "kind": "heavy", "element": "suiton", "hitstop": 0.05}
		info.merge({"knock": 20.0, "launch": 3.0}, true)
		var vs := 1.35 * sqrt(maxf(1.0, VFX.yog))
		var kok := _govde(v, vs, O.kamera_uzak(from))
		var pr = pj.shot(c, from, dir, 22.0, kok, pj.inf(c, ID, 1.8, info), null, false, 1.6)
		pr.radius = 0.35 + 3.0 * 0.4
		var yas := [0.0, 0.0]
		pr.on_tick = func(p, dt: float) -> void:
			yas[0] += dt
			_ucus(p, kok, vs, yas, dt)
		pr.on_hit = func(at: Vector3, _h: Node3D) -> void:
			_carp(pj, v, at, dir, vs)
		Sfx.play("whoosh", from, 0.6, 0.8)
		Sfx.play("water", from, 0.55, 0.9))
	pj.shake(0.3)
	Sfx.play("water", c.global_position, 0.6)


## Hazırlık 0.3 sn: ağızda kalın su cebi ileri kabarır (boyun ağızda), çıkışta daralır
static func _cep(pj, c: Node3D, v: Dictionary) -> void:
	var m := O.mi(v, "agiz", O.su("J"), {"akis": 2.5, "dalga": 0.03, "kopuk": 1.0})
	O.sahne().add_child(m)
	var cw = weakref(c)   # yapan silinebilir: lambda düğümü değil zayıf başvuruyu yakalar
	var yer := func() -> void:
		var cc = cw.get_ref()
		if cc != null and pj.live(cc):
			var f: Vector3 = cc.face_dir()
			m.global_position = _agiz(cc) + f * 0.3
			m.look_at(m.global_position + f, Vector3.UP)
	yer.call()
	m.scale = Vector3.ONE * 0.05
	O.surec(m, 0.4, func(x: float):
		yer.call()
		if x < 0.3:
			var u := x / 0.3
			var e := 1.0 - pow(1.0 - u, 2.0)
			m.scale = Vector3(0.35 + 0.95 * e, 0.35 + 0.95 * e, 0.6 + 0.9 * e) * (1.0 + 0.05 * sin(x * 40.0))
		else:
			var u := (x - 0.3) / 0.1
			m.scale = Vector3(1.3 * (1.0 - 0.7 * u), 1.3 * (1.0 - 0.7 * u), 1.5 + 1.2 * u)
			m.set_instance_shader_parameter("sonum", u))
	Sfx.play("water", _agiz(c), 0.75, 0.4)


## Uçan gövde (-Z ileri): gövde + iki dönen yansıma + iz dili + geride kalan damlalar
static func _govde(v: Dictionary, vs: float, uzak: float) -> Node3D:
	var kok := Node3D.new()
	var g := Node3D.new()
	g.name = "g"
	kok.add_child(g)
	var J := O.su("J")
	g.add_child(O.mi(v, "govde", J, {"akis": 1.2, "dalga": 0.035, "kopuk": 1.0}))
	for i in 2:
		var pv := Node3D.new()
		pv.name = "y%d" % i
		pv.add_child(O.mi(v, "yansima%d" % i, J, {"akis": 0.0, "dalga": 0.0}))
		g.add_child(pv)
	if uzak < 45.0:
		var iz := O.mi(v, "iz", J, {"akis": 3.5, "dalga": 0.04, "salinim": 0.12})
		iz.name = "iz"
		g.add_child(iz)
		var d := O.damla(18 if uzak < 18.0 else 8, 0.8, Vector3(0, 0.35, 1), 35.0, 1.0, 3.0, ["E1FFFF", "40C5DE"], false)
		d.lifetime = 0.6
		d.position = Vector3(0, 0, 0.9)
		kok.add_child(d)
	var a := AudioStreamPlayer3D.new()
	a.stream = Sfx._pick("water")
	a.unit_size = 5.0
	a.volume_db = linear_to_db(maxf(0.01, float(Game.settings.get("sfx", 1.0)) * 0.5))
	a.pitch_scale = 0.55
	a.autoplay = true
	kok.add_child(a)
	g.scale = Vector3(0.5, 0.5, 0.9) * vs
	return kok


## Çıkış 0.12 sn: boyundan kopan kütle toparlanır; sonra ön yüz gergin, kütle hafif nefes alır (balon gibi şişmez)
static func _ucus(p, kok: Node3D, vs: float, yas: Array, dt: float) -> void:
	var t: float = yas[0]
	var g: Node3D = kok.get_node_or_null("g")
	if g == null:
		return
	var sc := Vector3(1.0 + 0.025 * sin(t * 13.0), 1.0 + 0.025 * sin(t * 13.0 + 1.7), 1.0 - 0.02 * sin(t * 13.0))
	if t < 0.12:
		var u := t / 0.12
		u = u * u * (3.0 - 2.0 * u)
		sc = Vector3(0.5, 0.5, 0.9).lerp(sc, u)
	g.scale = sc * vs
	var y0: Node3D = g.get_node_or_null("y0")
	var y1: Node3D = g.get_node_or_null("y1")
	if y0:
		y0.rotation.z = t * 2.3
	if y1:
		y1.rotation.z = -t * 4.1 + 1.0
	# alçak uçuşta altındaki çimi yatırır / su yüzeyini dalgalandırır
	yas[1] += dt
	if yas[1] > 0.08:
		yas[1] = 0.0
		var pos: Vector3 = p.global_position
		var wl := WaterWaves.surface_at(pos, 2.0)
		if not is_nan(wl):
			WaterWaves.react(Vector3(pos.x, wl, pos.z), 1.2, "water")
		else:
			var yer := Game.terrain_height(pos.x, pos.z)
			if pos.y - yer < 2.2:
				O.YI.ekle(Vector3(pos.x, yer, pos.z), 1.6, O.YI.RUZGAR, 0.6, p.global_basis.z * -1.0, 0.8)


## Temas: ön yüz düzleşir → kütle halka taç olup geriye sıçrar → ağır damlalar önce düşer; yerde halka dalga + birikinti
static func _carp(pj, v: Dictionary, at: Vector3, dir: Vector3, vs: float) -> void:
	var J := O.su("J")
	var g: Vector3 = pj.gp(at)
	var yerde := at.y - g.y < 2.5
	var uzak := O.kamera_uzak(at)
	var n := Vector3.UP if yerde else -dir.normalized()
	# +0-0.08: ön yüz ezilir, kütle yanlara taşar
	var ez := Node3D.new()
	O.sahne().add_child(ez)
	ez.global_position = at - dir.normalized() * 0.4 * vs
	ez.look_at(ez.global_position + dir, Vector3.UP if absf(dir.normalized().y) < 0.95 else Vector3.RIGHT)
	var em := O.mi(v, "govde", J, {"akis": 1.0, "dalga": 0.05, "kopuk": 1.6})
	ez.add_child(em)
	O.surec(ez, 0.22, func(x: float):
		var u := clampf(x / 0.08, 0.0, 1.0)
		ez.scale = Vector3(1.0 + 0.45 * u, 1.0 + 0.45 * u, 1.0 - 0.7 * u) * vs
		em.set_instance_shader_parameter("sonum", clampf((x - 0.06) / 0.16, 0.0, 1.0)))
	# +0.06-0.7: halka taç (yerde yukarı, havada geriye doğru)
	var tk := Node3D.new()
	O.sahne().add_child(tk)
	tk.global_position = (Vector3(at.x, g.y, at.z) if yerde else at - dir.normalized() * 0.3)
	var yan := n.cross(Vector3.UP if absf(n.y) < 0.9 else Vector3.RIGHT).normalized()
	tk.global_basis = Basis(yan, n, yan.cross(n))
	var tac := O.mi(v, "tac", J, {"akis": 2.0, "dalga": 0.05, "salinim": 0.08, "kopuk": 1.0})
	tk.add_child(tac)
	tk.rotation.y += randf() * TAU if yerde else 0.0
	var R := 1.6 * vs
	O.surec(tk, 0.75, func(x: float):
		var b := 1.0 - pow(1.0 - clampf((x - 0.04) / 0.22, 0.0, 1.0), 3.0)
		tac.scale = Vector3(R * (0.3 + 0.9 * b), R * (0.2 + 0.9 * b) * (1.0 - 0.35 * clampf((x - 0.35) / 0.4, 0.0, 1.0)), R * (0.3 + 0.9 * b))
		tac.set_instance_shader_parameter("sonum", clampf((x - 0.25) / 0.5, 0.0, 1.0)))
	# ağır damlalar (önce düşer)
	var d := O.damla(40 if uzak < 18.0 else (18 if uzak < 45.0 else 6), 0.9 * vs, n + Vector3.UP * 0.3, 70.0, 5.0, 11.0, ["E1FFFF", "40C5DE"], true)
	(d.process_material as ParticleProcessMaterial).scale_min = 1.2
	(d.process_material as ParticleProcessMaterial).scale_max = 2.6
	O.sahne().add_child(d)
	d.global_position = at
	d.get_tree().create_timer(1.2).timeout.connect(d.queue_free)
	if yerde:
		var gp := Vector3(at.x, g.y, at.z)
		var wl := WaterWaves.surface_at(gp, 1.5)
		if not is_nan(wl):
			WaterWaves.react(Vector3(gp.x, wl, gp.z), 4.0, "water")
		else:
			O.YI.ekle(gp, 4.0, O.YI.SU, 5.0)
			O.YI.ekle(gp, 5.5, O.YI.RUZGAR, 0.7, Vector3.ZERO, 1.2)
			# halka dalga (0.7 sn, 5.5 m'ye açılır) + birikinti (5 sn, dıştan içe kurur)
			for k in 2:
				var h := O.mi(v, "halka", J, {"akis": 1.5, "dalga": 0.03, "kopuk": 1.0})
				O.sahne().add_child(h)
				h.global_position = gp + Vector3.UP * 0.03
				h.rotation.y = randf() * TAU
				var r0: float = [1.0, 0.5][k]
				var r1: float = [5.5, 3.5][k]
				h.scale = Vector3.ONE * 0.01
				pj.after(0.25 * k, func():
					if not is_instance_valid(h):
						return
					O.surec(h, 0.7, func(x: float):
						var u := x / 0.7
						var r: float = lerpf(r0, r1, 1.0 - pow(1.0 - u, 2.0))
						h.scale = Vector3(r, 1.0 - 0.6 * u, r)
						h.set_instance_shader_parameter("sonum", clampf((u - 0.45) / 0.55, 0.0, 1.0))))
			var bk := O.mi(v, "birikinti", J, {"akis": 0.3, "dalga": 0.0, "kopuk": 0.6})
			O.sahne().add_child(bk)
			bk.global_position = gp + Vector3.UP * 0.02
			bk.rotation.y = randf() * TAU
			O.surec(bk, 5.5, func(x: float):
				var r := 4.0 * (0.4 + 0.6 * minf(1.0, x / 0.35))
				bk.scale = Vector3(r, 1.0, r)
				bk.set_instance_shader_parameter("sonum", clampf((x - 3.5) / 2.0, 0.0, 1.0)))
	Sfx.play("water", at, 0.5, 1.0)
	Sfx.play("hit_heavy", at, 0.6, 0.5)
