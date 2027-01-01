extends RefCounted
## Doton: Banri Doryūheki v2 (Doton rehberi kart 070): merkezden uçlara açılan dokuz parçalı sur.
## Oynanış eskisiyle birebir (path_jutsu p_doton_banri_doryuheki + _wall_block): meşguliyet 1.2; atanın 4 m önünde, yana 7 m arayla
## 9 blok (merkezden simetrik, gecikme |k-4| × 0.08 sn); her blok: kök gp(konum), yöne bakar, StaticBody3D + BoxShape3D 7.4 × 12 × 1.2
## (merkez y = 6), kök ölçeği y 0.02 → 1 (0.3 sn, TRANS_QUAD), 8 sn durur, 0.4 sn'de 0.02'ye iner, silinir. Sarsıntı 1.4.
## Görsel: plan/blender/doton/v2/doton_banri_doryuheki.py → data/fx_doton_banri_doryuheki.bin (palet S). Görsel duvar ÖLÇEKLENMEZ
## (taş lastik gibi uzamaz): çarpışma kutusunun o anki tepesiyle aynı yükseklikte yerin altından çıkar / iner. Ön ve arka yüzde
## 7 m periyotlu dalgalı yatay tortu katları (komşu blokta aynen sürer: dikiş yok), iç çekirdek komşunun içine girer (ışık sızmaz),
## etek zeminin 4 m altına iner (eğimde açık kalmaz). Tabanda kalkan kırık dudaklar, yerleşen blok komşusuna toz aktarır,
## inişte üst kenardan parçalar dökülür.

const ID := "doton_banri_doryuheki"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const TOZ := ["BA9268", "82604B"]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 1.2)
	var d: Vector3 = pj.fwd(c, t)
	var side := d.cross(Vector3.UP).normalized()
	for k in 9:
		var off := (k - 4) * 7.0
		_blok(pj, v, c, c.global_position + d * 4.0 + side * off, d, 7.4, 12.0, 8.0, absf(k - 4) * 0.08, k)
	pj.shake(1.4)
	Sfx.play("earth", c.global_position, 0.4)
	var orta: Vector3 = c.global_position + d * 4.0
	for k in 2:   # ortadan yana açılan gümbürtü (aynı bası üst üste bindirmeden, uzaklaşan iki uçta)
		pj.after(0.16 + k * 0.16, func():
			for s in [-1.0, 1.0]:
				Sfx.play("earth", orta + side * s * 7.0 * (2 + k * 2), 0.5 + 0.08 * k, 0.45))


## Eski _wall_block birebir (çarpışma + ölçek zaman çizelgesi) + kendi görsel duvarı
static func _blok(pj, v: Dictionary, c: Node3D, at: Vector3, d: Vector3, w: float, h: float, dur: float, delay: float, k: int) -> void:
	var root := Node3D.new()
	pj.scene_add(root, pj.gp(at))
	root.look_at(root.global_position + d, Vector3.UP)
	var sb := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var sh := BoxShape3D.new()
	sh.size = Vector3(w, h, 1.2)
	cs.shape = sh
	cs.position = Vector3.UP * h * 0.5
	sb.add_child(cs)
	root.add_child(sb)
	root.scale = Vector3(1, 0.02, 1)
	var tw := root.create_tween()
	tw.tween_interval(delay)
	tw.tween_property(root, "scale", Vector3.ONE, 0.3).set_trans(Tween.TRANS_QUAD)
	tw.tween_interval(dur)
	tw.tween_property(root, "scale", Vector3(1, 0.02, 1), 0.4)
	tw.tween_callback(root.queue_free)
	if v.is_empty():
		return
	var mat := O.tas("S")
	var uzak := O.kamera_uzak(root.global_position)
	var gor := Node3D.new()
	O.sahne().add_child(gor)
	gor.global_transform = Transform3D(root.global_basis.orthonormalized(), root.global_position)
	var uc := k == 0 or k == 8
	var m := O.mi(v, "tas_duvar_uc" if uc else "tas_duvar", mat, {})
	gor.add_child(m)
	if k == 0:
		m.rotation.y = PI   # kaba uç dışa (sol)
	m.position.y = -h
	var wr: WeakRef = weakref(root)
	var yer: Vector3 = root.global_position
	var sag: Vector3 = root.global_basis.x.normalized()
	var on: Vector3 = -root.global_basis.z.normalized()
	# tabanda iki yanda kalkan kırık zemin dudakları
	var dudak: Array = []
	var nd := 4 if uzak < 50.0 else 2
	for i in nd:
		var yan := 1.0 if i % 2 == 0 else -1.0
		var x := randf_range(-3.0, 3.0)
		var p: Vector3 = Game.jutsu_floor_at(yer + sag * x + on * yan * randf_range(0.95, 1.3))
		var du := O.mi(v, "tas_dudak%d" % (i % 2), mat, {}, uzak < 30.0)
		O.sahne().add_child(du)
		du.global_basis = Basis(sag, on.cross(sag).normalized(), on).rotated(sag, yan * randf_range(0.35, 0.6)).scaled(Vector3.ONE * randf_range(0.85, 1.15))
		du.global_position = p - Vector3.UP * 0.6
		dudak.append([du, p])
	var bayrak := [false, false, false]
	O.surec(gor, delay + 0.3 + dur + 0.45, func(x: float):
		var r = wr.get_ref()
		var sy := 0.02
		if r != null and is_instance_valid(r):
			sy = (r as Node3D).scale.y
		elif x > delay + 0.3:
			sy = 0.02
		# görsel tepe = çarpışma kutusunun tepesi (h × ölçek); ilk ve son anda hafif titreme
		m.position.y = -h * (1.0 - sy)
		var yukseliyor := x > delay and x < delay + 0.35
		m.set_instance_shader_parameter("titre", 0.04 if yukseliyor or x > delay + 0.3 + dur else 0.0)
		var du_u := clampf((x - delay) / 0.2, 0.0, 1.0)
		var du_in := clampf((x - delay - 0.3 - dur) / 0.4, 0.0, 1.0)
		for e in dudak:
			var du: MeshInstance3D = e[0] if is_instance_valid(e[0]) else null
			if is_instance_valid(du):
				du.global_position = (e[1] as Vector3) - Vector3.UP * (0.6 * (1.0 - du_u * (2.0 - du_u)) + 0.7 * du_in)
		if not bayrak[0] and x >= delay:
			bayrak[0] = true
			if uzak < 60.0:
				for s in [-2.4, 0.0, 2.4]:
					_toz(yer + sag * s + Vector3.UP * 0.2, 8 if uzak < 30.0 else 3, Vector3.UP, 50.0, 2.5, 6.0, 1.0)
		if not bayrak[1] and x >= delay + 0.3:
			bayrak[1] = true   # yerleşti: dışa bakan komşusuna doğru dikişten toz aktarır
			if uzak < 45.0 and k != 4:
				var dis := 1.0 if k > 4 else -1.0
				_toz(yer + sag * dis * 3.5 + Vector3.UP * randf_range(2.0, 8.0), 8, sag * dis, 40.0, 1.5, 4.0, 0.6)
			elif uzak < 45.0:
				for s in [-1.0, 1.0]:
					_toz(yer + sag * s * 3.5 + Vector3.UP * 4.0, 8, sag * s, 40.0, 1.5, 4.0, 0.6)
		if not bayrak[2] and x >= delay + 0.3 + dur:
			bayrak[2] = true   # yıkılma: bölüm kendi parçalarını üst kenardan döker
			if uzak < 45.0:
				for i in 3:
					var p0: Vector3 = yer + sag * randf_range(-3.0, 3.0) + Vector3.UP * (h - 0.4)
					_parca(v, mat, p0, on * randf_range(-2.5, 2.5) + Vector3.UP * randf_range(0.0, 1.5), yer.y, i)
				_toz(yer + Vector3.UP * 0.3, 10, Vector3.UP, 60.0, 2.0, 5.0, 2.5))
	pj.get_tree().create_timer(delay + 0.3 + dur + 0.5).timeout.connect(func():
		for e in dudak:
			if is_instance_valid(e[0]):
				(e[0] as Node).queue_free())


static func _parca(v: Dictionary, mat: Material, p: Vector3, hiz: Vector3, yer: float, i: int) -> void:
	var m := O.mi(v, "tas_parca%d" % (i % 2), mat, {}, false)
	O.sahne().add_child(m)
	m.global_position = p
	m.rotation = Vector3(randf() * TAU, randf() * TAU, 0)
	var don := Vector3(randf_range(-5, 5), randf_range(-3, 3), randf_range(-5, 5))
	var st := [p, hiz, false, 0.0]
	O.surec(m, 2.0, func(x: float):
		var dt: float = x - st[3]
		st[3] = x
		if not st[2]:
			st[1] += Vector3(0, -22.0, 0) * dt
			var q: Vector3 = st[0] + st[1] * dt
			m.rotation += don * dt
			if q.y < yer + 0.2:
				q.y = yer + 0.2
				st[2] = true
			st[0] = q
			m.global_position = q
		m.set_instance_shader_parameter("sonum", clampf((x - 1.3) / 0.7, 0.0, 1.0)))


static func _toz(p: Vector3, adet: int, yon: Vector3, ac: float, v0: float, v1: float, r: float) -> void:
	var tz := O.toz(adet, r, yon, ac, v0, v1, TOZ)
	O.sahne().add_child(tz)
	tz.global_position = p
	tz.emitting = true
	tz.get_tree().create_timer(1.3).timeout.connect(tz.queue_free)
