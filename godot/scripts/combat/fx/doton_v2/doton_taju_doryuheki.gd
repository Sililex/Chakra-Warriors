extends RefCounted
## Doton: Tajū Doryūheki v2 (Doton rehberi kart 061): derinliğe doğru yükselen üç savunma hattı.
## Oynanış eskisiyle birebir (PathJutsu.p_doton_taju_doryuheki + _wall_block): meşguliyet 0.9; nişan yönünde kullanıcıdan 2.5 / 4.7 / 6.9 m
## ileride, 0 / 0.25 / 0.50 sn gecikmeyle üç katı duvar (kutu genişlik 9 / 8 / 7, yükseklik 4.5 / 5.7 / 6.9, kalınlık 1.2, taban zemine
## oturur); her biri 0.3 sn'de kalkar (dikey ölçek 0.02 -> 1), 6 sn durur, 0.4 sn'de iner. Sarsıntı 0.6, toprak sesi 0.7.
## Görsel: plan/blender/doton/v2/doton_taju_doryuheki.py -> data/fx_doton_taju_doryuheki.bin (palet S, eğik tortu katları, düzensiz
## birleşim yerleri, birkaç geniş kırıklı taç). Kaya esnemez: her duvar yerin içinden kayarak çıkar (katı gövdeyle aynı sürede),
## ilk duvarın izi ayak önünde açılır, arkadaki iki kat daha yüksek; dipte alçak kırıntı (tepe çizgilerini örtmez), taçtan toprak dökülür.
## Her kat kendi süresinde toprağa geri çekilir; üç kademeli gümbürtü.

const ID := "doton_taju_doryuheki"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const TOZ := ["BA9268", "5E4636"]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.9)
	var d = pj.fwd(c, t)
	for k in 3:
		var root := _duvar(pj, c, c.global_position + d * (2.5 + k * 2.2), d, 9.0 - k, 4.5 + k * 1.2, 6.0, k * 0.25)
		if not v.is_empty():
			_gorsel(pj, v, root, k, 9.0 - k, 4.5 + k * 1.2, 6.0, k * 0.25)
	pj.shake(0.6)
	Sfx.play("earth", c.global_position, 0.7)


## Eski _wall_block oynanışı birebir (katı gövde; görsel kutu, toz, çatlak, döküntü yerine kendi görseli)
static func _duvar(pj, _c: Node3D, at: Vector3, d: Vector3, w: float, h: float, dur: float, delay: float) -> Node3D:
	var root = Node3D.new()
	pj.scene_add(root, pj.gp(at))
	root.look_at(root.global_position + d, Vector3.UP)
	var sb = StaticBody3D.new()
	var cs = CollisionShape3D.new()
	var sh = BoxShape3D.new()
	sh.size = Vector3(w, h, 1.2)
	cs.shape = sh
	cs.position = Vector3.UP * h * 0.5
	sb.add_child(cs)
	root.add_child(sb)
	root.scale = Vector3(1, 0.02, 1)
	var tw = root.create_tween()
	tw.tween_interval(delay)
	tw.tween_property(root, "scale", Vector3.ONE, 0.3).set_trans(Tween.TRANS_QUAD)
	tw.tween_interval(dur)
	tw.tween_property(root, "scale", Vector3(1, 0.02, 1), 0.4)
	tw.tween_callback(root.queue_free)
	return root


## Duvar görseli: katı gövdenin dönüşümünde, yerin içinden kayarak çıkar / iner (her kare)
static func _gorsel(pj, v: Dictionary, root: Node3D, k: int, w: float, h: float, dur: float, delay: float) -> void:
	var S := O.tas("S")
	var vk := Node3D.new()
	O.sahne().add_child(vk)
	vk.global_basis = root.global_basis.orthonormalized()
	var g := root.global_position
	vk.global_position = g - Vector3.UP * (h + 1.7)
	var m := O.mi(v, "tas_duvar%d" % k, S, {"titre": 0.0})
	vk.add_child(m)
	var bas := [false]
	var rw = weakref(root)
	O.surec(vk, delay + 0.3 + dur + 0.4, func(x: float):
		var u := clampf((x - delay) / 0.3, 0.0, 1.0)
		var cik := 1.0 - (1.0 - u) * (1.0 - u)            # eski TRANS_QUAD (ease in-out yerine hızlı başlangıç, yumuşak oturuş)
		var in_ := clampf((x - delay - 0.3 - dur) / 0.4, 0.0, 1.0)
		vk.global_position = g - Vector3.UP * ((h + 1.7) * (1.0 - cik) + (h + 1.7) * in_ * in_)
		m.set_instance_shader_parameter("titre", 0.035 * (1.0 - u) * float(u > 0.0) + 0.025 * in_ * (1.0 - in_) * 4.0)
		if u > 0.0 and not bas[0]:
			bas[0] = true
			_iz(v, g, vk.global_basis, w, h, k)
		if rw.get_ref() == null and in_ < 0.01 and x > delay + 0.3:   # katı gövde erken silinirse görsel de iner
			vk.queue_free())


## Kalkış: ayak önünde iz (alçak kırıntı, tepe çizgisini örtmez) + taçtan dökülen toprak + kademeli gümbürtü
static func _iz(v: Dictionary, g: Vector3, b: Basis, w: float, h: float, k: int) -> void:
	if k > 0:
		Sfx.play("earth", g, 0.7 - k * 0.08, 0.8)
	var uz := O.kamera_uzak(g)
	if uz > 50.0:
		return
	var tz := O.toz(18 if uz < 20.0 else 8, 0.2, Vector3.UP, 55.0, 1.2, 3.0, TOZ, true, 0.7)
	var pm := tz.process_material as ParticleProcessMaterial
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	pm.emission_box_extents = Vector3(w * 0.5, 0.05, 0.75)
	pm.gravity = Vector3(0, -9.0, 0)
	O.sahne().add_child(tz)
	tz.global_basis = b
	tz.global_position = g + Vector3.UP * 0.1
	tz.get_tree().create_timer(1.0).timeout.connect(tz.queue_free)
	if uz > 30.0:
		return
	var S := O.tas("S")
	for i in 4:
		var p := O.mi(v, "tas_parca%d" % (i % 2), S)
		O.sahne().add_child(p)
		var p0: Vector3 = g + b * Vector3(randf_range(-w * 0.4, w * 0.4), h * 0.6, randf_range(-0.7, 0.7))
		var st := [p0, b * Vector3(0, randf_range(3.0, 5.0), (1.0 if i % 2 == 0 else -1.0) * randf_range(0.6, 1.4)), 0.0]
		var dn := Vector3(randf_range(-8, 8), randf_range(-8, 8), randf_range(-8, 8))
		var yer := g.y
		p.global_position = p0
		O.surec(p, 1.4, func(x: float):
			var dt := clampf(x - float(st[2]), 0.0, 0.1)
			st[2] = x
			var q: Vector3 = st[0]
			if x < 0.3:
				q = p0 + Vector3.UP * (h * 0.4 * x / 0.3)   # duvarla birlikte kalkar, sonra taçtan düşer
			elif q.y > yer + 0.05:
				st[1] = (st[1] as Vector3) + Vector3.DOWN * 20.0 * dt
				q += (st[1] as Vector3) * dt
				p.rotation += dn * dt
			else:
				q.y = yer + 0.05 - 0.25 * clampf((x - 1.1) / 0.3, 0.0, 1.0)
			st[0] = q
			p.global_position = q)
