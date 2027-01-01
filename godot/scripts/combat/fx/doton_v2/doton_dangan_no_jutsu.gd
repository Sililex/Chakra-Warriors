extends RefCounted
## Doton: Dangan no Jutsu v2 (Doton rehberi kart 073, palet T): yerden kopup mermi gibi giden TEK ağır kaya.
## Oynanış eskisiyle birebir (doton_fx_b.dangan_no_jutsu): hedef 30 m, meşguliyet 1.2, "cast" 1.0 → 0.75 sn'de "push" 1.5; blok 2.2 m önde
## zeminin 1.6 m altından 0.5 sn'de 3 m yukarı (geri yaylanan eğri); zemin yarığı alanı 2.2*1.6; sarsıntı 0.35. Atış hız 26, ömür 1.8,
## yarıçap 1.5, hasar 1.0, savurma 16, kaldırma 3, ağır; isabette zemine 2.5 m'den yakınsa yarık alanı 3.5*1.6, sarsıntı 0.65 + 0.5.
## Görsel: plan/blender/doton/v2/doton_dangan_no_jutsu.py → data/fx_doton_dangan_no_jutsu.bin (kendi kaya, kabuk, çukur, yarık, kırıklar).
## Hazırlık: önce kırık kontur çizilir, kabuk levhaları dışa devrilir, blok alttan titreyerek kopar (tabanında koyu toprak). Uçuş: en geniş
## yüz ilerleme ekseninde, alttaki kısa toz sürüklenir, toprak topakları düşer. İsabet: kaya savrulma yönünde koni halinde kırılır.

const ID := "doton_dangan_no_jutsu"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const TOZ := ["D0A274", "6E5040"]


## Eski doton_fx_b._zone (oyun tarafı): yarık zemin üstünden geçen yavaşlar
static func _zone(pos: Vector3, size: float, dur := 6.0) -> void:
	var s = size * VFX.epic
	if s >= 1.5:
		GroundFX.add(pos, "cracked", s * 0.6, clampf(dur, 3.0, 5.0))


## Zemine oturtma: dört uçtaki yer yüksekliğinden eğim (rehber kural 4); yukarı = zemin normali, ileri = fd
static func _egim(pj, g: Vector3, fd: Vector3, r: float) -> Basis:
	var yan := fd.cross(Vector3.UP).normalized()
	var a: Vector3 = pj.gp(g + fd * r + Vector3.UP * 0.8)
	var b: Vector3 = pj.gp(g - fd * r + Vector3.UP * 0.8)
	var cc: Vector3 = pj.gp(g + yan * r + Vector3.UP * 0.8)
	var d: Vector3 = pj.gp(g - yan * r + Vector3.UP * 0.8)
	var n := (cc - d).cross(a - b).normalized()
	if n.y < 0.0:
		n = -n
	if n.y < 0.5:
		n = Vector3.UP
	var z := (-fd - n * (-fd).dot(n)).normalized()
	return Basis(n.cross(z).normalized(), n, z)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var tt = pj.tg(c, t, 30.0)
	pj.busy(c, 1.2)
	pj.anim(c, "cast", 1.0)
	var g: Vector3 = pj.gp(c.global_position + c.face_dir() * 2.2)
	var fd: Vector3 = c.face_dir()
	fd.y = 0.0
	fd = fd.normalized() if fd.length() > 0.1 else Vector3.FORWARD
	var taban := _egim(pj, g, fd, 1.4)
	var uzak := O.kamera_uzak(g)
	_zemin(v, g, taban, uzak)
	# blok: eski yükselişle aynı eğri (0.5 sn, geri yaylanan), kendi ekseninde dönüş 0.75 sn
	var rk := Node3D.new()
	O.sahne().add_child(rk)
	rk.global_position = g - Vector3.UP * 1.6
	rk.look_at(rk.global_position + fd, Vector3.UP)
	var blok := O.mi(v, "tas_blok", O.tas("T"), {"titre": 0.03})
	rk.add_child(blok)
	var kok := O.mi(v, "kok", O.tas("T"))
	rk.add_child(kok)
	rk.create_tween().tween_property(rk, "global_position", g + Vector3.UP * 3.0, 0.5).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	rk.create_tween().tween_property(rk, "rotation:y", rk.rotation.y + randf_range(-0.6, 0.6), 0.75)
	var tw := blok.create_tween()
	tw.tween_method(func(x: float): blok.set_instance_shader_parameter("titre", 0.03 * (1.0 - x)), 0.0, 1.0, 0.5)
	if uzak < 45.0:
		var tz := O.toz(24 if uzak < 20.0 else 10, 1.1, Vector3.UP, 55.0, 3.0, 7.0, TOZ)
		O.sahne().add_child(tz)
		tz.global_position = g + Vector3.UP * 0.2
		tz.emitting = true
		tz.get_tree().create_timer(1.2).timeout.connect(tz.queue_free)
	_zone(g, 2.2 * 1.6, 6.0)   # eski _burst_zone(g, 1.6)
	pj.shake(0.35)
	Sfx.play("earth", g, 0.9)
	pj.after(0.75, func():
		if not is_instance_valid(rk):
			return
		var from: Vector3 = rk.global_position
		var bas := rk.global_basis
		rk.queue_free()
		if not pj.live(c):
			return
		pj.anim(c, "push", 1.5)
		_kopus(v, from, bas)
		var hol := Node3D.new()
		var gv := O.mi(v, "tas_blok", O.tas("T"))
		gv.name = "g"
		hol.add_child(gv)
		var dir: Vector3 = pj.aim_at(c, tt, from)
		var pr = pj.shot(c, from, dir, 26.0, hol, pj.inf(c, ID, 1.0, {"knock": 16.0, "launch": 3.0, "kind": "heavy", "element": "doton"}), null, false, 1.8, func(p, _h):
			_isabet(pj, v, p, dir)
			pj.shake(0.65)
			pj.shake(0.5))
		if pr:
			pr.radius = 1.5
			var yas := [0.0, 0.0]
			pr.on_tick = func(p, dt: float) -> void:
				yas[0] += dt
				# yön gerçek hızdan; hafif yalpa (taş ağır: yavaş)
				if p.vel.length() > 0.1:
					gv.rotation = Vector3(sin(yas[0] * 5.0) * 0.06, 0.0, sin(yas[0] * 3.3) * 0.1)
				yas[1] += dt
				if yas[1] > 0.06:
					yas[1] = 0.0
					_surukle(p.global_position, p.vel))


## Zemin: kırık kontur (önce), çukur ve dışa devrilen kabuk levhaları; ömür dolunca kesik kenarla silinir
static func _zemin(v: Dictionary, g: Vector3, taban: Basis, uzak: float) -> void:
	var z := Node3D.new()
	O.sahne().add_child(z)
	z.global_transform = Transform3D(taban, g + taban.y * 0.03)
	var yk := O.mi(v, "sert_yarik", O.tas("T"), {}, false)
	z.add_child(yk)
	var ck := O.mi(v, "cukur", O.tas("T"), {}, false)
	ck.visible = false
	z.add_child(ck)
	var kab: Array = []
	if uzak < 60.0:
		for i in 4:
			var a := i * TAU / 4.0 + 0.4 + randf_range(-0.2, 0.2)
			var p := Node3D.new()
			p.position = Vector3(sin(a) * 0.95, 0.0, cos(a) * 1.4)
			p.rotation.y = a
			var m := O.mi(v, "tas_kabuk%d" % i, O.tas("T"))
			m.position = Vector3(0, 0.04, -0.35)
			p.add_child(m)
			z.add_child(p)
			kab.append([p, randf_range(0.7, 1.0)])
	z.scale = Vector3(1, 1, 1)
	var sure := 7.0
	O.surec(z, sure, func(x: float):
		# 0-0.12 kontur çizilir (dıştan içe daralan iz), 0.08'de çukur açılır, kabuklar 0.1-0.35 dışa devrilir, sonra kısmen geri düşer
		var u := clampf(x / 0.12, 0.0, 1.0)
		yk.scale = Vector3.ONE * (1.25 - 0.25 * u)
		if x > 0.08 and not ck.visible:
			ck.visible = true
		ck.scale = Vector3(1, clampf((x - 0.08) / 0.2, 0.05, 1.0), 1)
		for e in kab:
			var pn: Node3D = e[0]
			var k := clampf((x - 0.1) / 0.25, 0.0, 1.0)
			var geri := clampf((x - 0.35) / 0.3, 0.0, 1.0)
			pn.rotation.x = -deg_to_rad(70.0 * float(e[1])) * (1.0 - pow(1.0 - k, 3.0)) * (1.0 - 0.6 * geri)
		var son := clampf((x - (sure - 1.0)) / 1.0, 0.0, 1.0)
		if son > 0.0:
			for m in [yk, ck]:
				(m as MeshInstance3D).set_instance_shader_parameter("sonum", son)
			for e in kab:
				((e[0] as Node3D).get_child(0) as MeshInstance3D).set_instance_shader_parameter("sonum", son))


## Kalkış: tabandaki koyu toprak topakları kopup düşer
static func _kopus(v: Dictionary, from: Vector3, bas: Basis) -> void:
	var k := O.mi(v, "kok", O.tas("T"))
	O.sahne().add_child(k)
	k.global_transform = Transform3D(bas, from)
	var yer: float = Game.jutsu_floor_at(from).y
	var hiz := [Vector3(randf_range(-0.5, 0.5), 0.5, randf_range(-0.5, 0.5))]
	var on := [0.0]
	O.surec(k, 1.1, func(x: float):
		var dt: float = x - float(on[0])
		on[0] = x
		hiz[0].y -= 16.0 * dt
		var p: Vector3 = k.global_position + hiz[0] * dt
		if p.y < yer:
			p.y = yer
			hiz[0] = Vector3.ZERO
		k.global_position = p
		k.rotate_x(dt * 2.0)
		k.set_instance_shader_parameter("sonum", clampf((x - 0.6) / 0.5, 0.0, 1.0)))


## Uçuş: kayanın altındaki kısa toz sürüklenir (yere yakınken); çimen rüzgârla yatar
static func _surukle(pos: Vector3, vel: Vector3) -> void:
	var yer: float = Game.jutsu_floor_at(pos).y
	if pos.y - yer > 2.6:
		return
	var uzak := O.kamera_uzak(pos)
	O.YI.ekle(Vector3(pos.x, yer, pos.z), 1.6, O.YI.RUZGAR, 0.6, vel, 0.9)
	if uzak > 40.0:
		return
	var tz := O.toz(6, 0.6, (-vel.normalized() + Vector3.UP * 0.6).normalized(), 35.0, 1.5, 4.0, TOZ, true, 0.6)
	O.sahne().add_child(tz)
	tz.global_position = Vector3(pos.x, yer + 0.15, pos.z)
	tz.emitting = true
	tz.get_tree().create_timer(0.8).timeout.connect(tz.queue_free)


## İsabet: kaya savrulma yönünde koni halinde kırılır (12 iri kırık + 24 toz), yere yakınsa kırık iz + yarık alanı
static func _isabet(pj, v: Dictionary, p: Vector3, dir: Vector3) -> void:
	var gg: Vector3 = Game.jutsu_floor_at(p)
	if p.y - gg.y < 2.5:
		_zone(gg, 3.5 * 1.6)
		_iz(pj, v, gg, dir)
	var uzak := O.kamera_uzak(p)
	var n := 12 if uzak < 20.0 else (7 if uzak < 45.0 else 3)
	var ileri := dir.normalized()
	for i in n:
		var m := O.mi(v, "tas_parca%d" % (i % 3), O.tas("T"))
		O.sahne().add_child(m)
		m.global_position = p + Vector3(randf_range(-0.5, 0.5), randf_range(-0.3, 0.5), randf_range(-0.5, 0.5))
		m.rotation = Vector3(randf() * TAU, randf() * TAU, 0)
		var s := randf_range(0.7, 1.5) if i < 4 else randf_range(0.45, 0.9)
		m.scale = Vector3.ONE * s
		var yan := Vector3(randf_range(-1, 1), randf_range(0.2, 1.0), randf_range(-1, 1)).normalized()
		var hiz := [(ileri * 1.3 + yan * 0.8).normalized() * randf_range(6.0, 12.0) / sqrt(s)]
		var don := [Vector3(randf_range(-6, 6), randf_range(-6, 6), randf_range(-6, 6))]
		var on := [0.0]
		var yer := gg.y
		var omur := randf_range(1.3, 1.9)
		O.surec(m, omur, func(x: float):
			var dt: float = x - float(on[0])
			on[0] = x
			hiz[0].y -= 18.0 * dt
			var q: Vector3 = m.global_position + hiz[0] * dt
			if q.y < yer + 0.1 * s:
				q.y = yer + 0.1 * s
				hiz[0] = Vector3(hiz[0].x * 0.3, absf(hiz[0].y) * 0.2, hiz[0].z * 0.3)
				don[0] *= 0.3
			m.global_position = q
			m.rotation += don[0] * dt
			m.set_instance_shader_parameter("sonum", clampf((x - (omur - 0.4)) / 0.4, 0.0, 1.0)))
	if uzak < 45.0:
		var tz := O.toz(24 if uzak < 20.0 else 10, 0.8, (ileri + Vector3.UP * 0.4).normalized(), 50.0, 3.0, 9.0, TOZ)
		O.sahne().add_child(tz)
		tz.global_position = p
		tz.emitting = true
		tz.get_tree().create_timer(1.3).timeout.connect(tz.queue_free)
	Sfx.play("earth", p, 0.75)
	Sfx.play("boom", p, 0.6, 0.5)


## Yerdeki kırık iz: kendi yarık şeridi (savrulma yönüne uzar) + leke dokusu; çimen yarıkta kaybolur
static func _iz(pj, v: Dictionary, gg: Vector3, dir: Vector3) -> void:
	var fd := Vector3(dir.x, 0, dir.z)
	fd = fd.normalized() if fd.length() > 0.1 else Vector3.FORWARD
	var z := Node3D.new()
	O.sahne().add_child(z)
	z.global_transform = Transform3D(_egim(pj, gg, fd, 1.2), gg + Vector3.UP * 0.03)
	var yk := O.mi(v, "sert_yarik", O.tas("T"), {}, false)
	yk.scale = Vector3(1.1, 1, 1.5)
	z.add_child(yk)
	O.surec(z, 6.0, func(x: float):
		yk.set_instance_shader_parameter("sonum", clampf((x - 5.0) / 1.0, 0.0, 1.0)))
	O.YI.ekle(gg, 2.4, O.YI.YARIK, 6.0)
	var tex: Variant = (v.get("t", {}) as Dictionary).get("iz")
	if tex:
		var dc := Decal.new()
		dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
		dc.texture_albedo = tex
		dc.size = Vector3(4.2, 2.0, 5.0)
		dc.cull_mask = 0xFFFFF
		O.sahne().add_child(dc)
		dc.global_position = gg + Vector3.UP * 0.4
		dc.rotation.y = atan2(-fd.x, -fd.z)
		var tw := dc.create_tween()
		tw.tween_interval(6.0)
		tw.tween_property(dc, "modulate:a", 0.0, 1.5)
		tw.tween_callback(dc.queue_free)
