extends RefCounted
## Doton: Doriku Gaeshi v2 (Doton rehberi kart 059): ön kenarından kaldırılan zemin siperi.
## Oynanış eskisiyle birebir (DotonFXA.doriku_gaeshi + _wall_body): meşguliyet 0.5; kullanıcının 1.8 m önünde, nişan yönüne bakan
## katı gövde (kutu 3.6 x 3.0 x 1.2, merkez 1.5 m yukarıda, 12 derece öne yatık), 0.3 sn'de kalkar (dikey ölçek 0.02 -> 1), 4.0 sn durur,
## 0.4 sn'de iner; çatlak zemin (1.08 m, 4 sn); 4.3 sn boyunca her 0.1 sn: gövdenin 1.5 m yukarısına 2.4 m'den yakın, kullanıcının
## atmadığı her mermi silinir. Toprak sesi 1.0.
## Görsel: plan/blender/doton/v2/doton_doriku_gaeshi.py -> data/fx_doton_doriku_gaeshi.bin (palet S). Avuç darbesi levhanın dikdörtgen
## sınırını toz çizgisiyle ayırır; levha menteşesinde (alt kenar yerde) döner: yatık zemin parçası dikleşir (yukarı kaymaz),
## kullanıcıya eski zeminin üstü, düşmana koyu alt toprak döner; kalktığı yerde koyu dikdörtgen çukur kalır. Dikleşince yerel "tak"
## (kısa titreme) ve üst kenardan pullar dökülür; engellenen her atışta çarpma noktasından küçük pullar düşer. Bitişte levha toprağa iner.

const ID := "doton_doriku_gaeshi"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const TOZ := ["BA9268", "5E4636"]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.5)
	var d = pj.fwd(c, t)
	var at = c.global_position + d * 1.8
	# --- oynanış: eski _wall_body birebir
	var w := 3.6
	var h := 3.0
	var dur := 4.0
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
	tw.tween_property(root, "scale", Vector3.ONE, 0.3).set_trans(Tween.TRANS_QUAD)
	tw.tween_interval(dur)
	tw.tween_property(root, "scale", Vector3(1, 0.02, 1), 0.4)
	tw.tween_callback(root.queue_free)
	var gz = pj.gp(at)
	if w * 0.5 >= 1.5:
		GroundFX.add(gz, "cracked", w * 0.5 * 0.6, clampf(dur, 3.0, 5.0))
	root.rotation.x = deg_to_rad(-12.0)
	var g = pj.gp(at)
	if not v.is_empty():
		_levha(pj, v, g, d)
	var hd := {"c": c, "root": root}   # sonra çalışan lambda silinmiş düğümü doğrudan tutmaz
	pj.every(4.3, 0.1, func(_i, _k):
		var rt = hd["root"]
		var cc = hd["c"]
		if not is_instance_valid(rt) or not is_instance_valid(cc):
			return
		for pr in rt.get_tree().get_nodes_in_group("projectiles"):
			if is_instance_valid(pr) and pr.get("shooter") != cc and pr.global_position.distance_to(rt.global_position + Vector3.UP * 1.5) < 2.4:
				if not v.is_empty():
					_pul(v, pr.global_position, d)
				pr.queue_free(), Callable())
	Sfx.play("earth", c.global_position, 1.0)


## Levha menteşede döner (-90 -> -12 derece, 0.3 sn, sona doğru hafif aşar), 4.0 sn durur, 0.4 sn'de toprağa iner
static func _levha(pj, v: Dictionary, g: Vector3, d: Vector3) -> void:
	var S := O.tas("S")
	var yon := Basis.looking_at(d, Vector3.UP)
	# kalktığı yerde kalan çukur (önde 0..3 m)
	var ck := O.mi(v, "tas_cukur", S, {}, false)
	O.sahne().add_child(ck)
	ck.global_basis = yon
	ck.global_position = g
	# avuç darbesi: dikdörtgen sınır boyunca alçak toz çizgisi
	if O.kamera_uzak(g) < 35.0:
		for k in 4:
			var q: Vector3 = g + yon * Vector3([-1.8, 1.8, 0.0, 0.0][k], 0.05, [-1.5, -1.5, 0.0, -3.0][k])
			var tz := O.toz(6, 0.6, Vector3.UP, 70.0, 1.0, 2.2, TOZ, true, 0.4)
			O.sahne().add_child(tz)
			tz.global_position = q
			tz.get_tree().create_timer(0.6).timeout.connect(tz.queue_free)
	var mn := Node3D.new()
	O.sahne().add_child(mn)
	mn.global_basis = yon
	mn.global_position = g - Vector3.UP * 0.6
	var lv := O.mi(v, "tas_levha", S, {"titre": 0.0})
	mn.add_child(lv)
	mn.rotation.x = -PI * 0.5
	var tak := [false]
	var hk := {"ck": ck}
	O.surec(mn, 4.7, func(x: float):
		if x < 0.3:
			var u := x / 0.3
			var e := 1.0 + 2.70158 * pow(u - 1.0, 3.0) + 1.70158 * pow(u - 1.0, 2.0)   # geri tepmeli (aşıp oturur)
			mn.rotation.x = lerpf(-PI * 0.5, deg_to_rad(-12.0), e)
			mn.global_position = g - Vector3.UP * 0.6 * (1.0 - clampf(x / 0.2, 0.0, 1.0))
		else:
			mn.rotation.x = deg_to_rad(-12.0)
			if not tak[0]:
				tak[0] = true
				_oturdu(v, g, yon)
			var inis := clampf((x - 4.3) / 0.4, 0.0, 1.0)
			mn.global_position = g - Vector3.UP * 3.4 * inis * inis
			if is_instance_valid(hk["ck"]):
				hk["ck"].global_position = g - Vector3.UP * 0.12 * inis
		lv.set_instance_shader_parameter("titre", 0.03 * clampf(1.0 - absf(x - 0.32) / 0.12, 0.0, 1.0)))
	mn.tree_exiting.connect(func():
		if is_instance_valid(hk["ck"]):
			hk["ck"].queue_free())


## Dikleşme anı: yerel tak + üst kenardan dökülen pullar ve ince kırıntı
static func _oturdu(v: Dictionary, g: Vector3, yon: Basis) -> void:
	Sfx.play("hit_heavy", g, 0.75, 0.6)
	var uz := O.kamera_uzak(g)
	if uz > 40.0:
		return
	var S := O.tas("S")
	var ust: Vector3 = g + yon * Vector3(0, 2.9, -0.65)
	for i in (6 if uz < 20.0 else 3):
		var p := O.mi(v, "tas_pul%d" % (i % 2), S)
		O.sahne().add_child(p)
		var p0: Vector3 = ust + yon * Vector3(randf_range(-1.6, 1.6), 0, 0)
		var hv: Vector3 = yon * Vector3(randf_range(-0.5, 0.5), 0, randf_range(0.3, 1.2))   # kullanıcı tarafına değil, levha önüne dökülür
		var dn := Vector3(randf_range(-8, 8), randf_range(-8, 8), randf_range(-8, 8))
		var yer := g.y
		_dus(p, p0, hv + Vector3.UP * randf_range(0.5, 1.5), dn, yer, 1.4)
	var tz := O.toz(10, 0.4, Vector3.DOWN, 35.0, 0.5, 1.5, TOZ, true, 0.8)
	(tz.process_material as ParticleProcessMaterial).emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	(tz.process_material as ParticleProcessMaterial).emission_box_extents = Vector3(1.6, 0.1, 0.2)
	O.sahne().add_child(tz)
	tz.global_basis = yon
	tz.global_position = ust
	tz.get_tree().create_timer(1.2).timeout.connect(tz.queue_free)


## Engellenen atış: çarpma noktasından küçük pullar düşer + az kırıntı
static func _pul(v: Dictionary, at: Vector3, d: Vector3) -> void:
	Sfx.play("block", at, 0.7, 0.5)
	if O.kamera_uzak(at) > 35.0:
		return
	var S := O.tas("S")
	var yer: float = Game.jutsu_floor_at(at).y
	for i in 3:
		var p := O.mi(v, "tas_pul%d" % (i % 2), S)
		O.sahne().add_child(p)
		var hv: Vector3 = -d * randf_range(0.8, 2.0) + d.cross(Vector3.UP) * randf_range(-1.0, 1.0)
		_dus(p, at, hv + Vector3.UP * randf_range(0.5, 2.0), Vector3(randf_range(-10, 10), randf_range(-10, 10), 0), yer, 1.2)
	var tz := O.toz(8, 0.15, -d, 70.0, 1.5, 3.5, TOZ, true, 0.5)
	O.sahne().add_child(tz)
	tz.global_position = at
	tz.get_tree().create_timer(0.7).timeout.connect(tz.queue_free)


## Basit düşüş (her kare): yere değince durur, sonunda toprağa çekilir
static func _dus(p: Node3D, p0: Vector3, v0: Vector3, dn: Vector3, yer: float, sure: float) -> void:
	var st := [p0, v0, 0.0]
	p.global_position = p0
	O.surec(p, sure, func(x: float):
		var dt := clampf(x - float(st[2]), 0.0, 0.1)
		st[2] = x
		var q: Vector3 = st[0]
		if q.y > yer + 0.03:
			st[1] = (st[1] as Vector3) + Vector3.DOWN * 20.0 * dt
			q += (st[1] as Vector3) * dt
			p.rotation += dn * dt
		else:
			q.y = yer + 0.03 - 0.2 * clampf((x - sure + 0.3) / 0.3, 0.0, 1.0)
		st[0] = q
		p.global_position = q)
