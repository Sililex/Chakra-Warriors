extends RefCounted
## Mizudeppō: Nichō v2 (Suiton rehberi kart 051): iki parmak namlusundan çift ince iz.
## Oynanış eskisiyle birebir (suiton_g5.mizudeppo_nicho): meşguliyet 0.9; 0.9 sn boyunca 0.11 sn arayla 8 atış, sırayla sağ / sol
## (gövde yanı ±0.35 m, 1.3 m yükseklik, 0.5 m önde), nişan Jutsu._aim, hız 46, delip geçer, ömür 1.2, hasar 0.2 (itme 3, hafif).
## Görsel: plan/blender/suiton/v2/mizudeppo_nicho.py → data/fx_mizudeppo_nicho.bin. Gövde, iz ve temas tacı ayrı köklerde:
## namlu tacı parmak ucunda açılıp söner; mermi ilk karelerde boyun gibi uzar; iz gerçek merminin konumlarını izler, mermi bitince
## kendi yerinde uçtan çözülür; her temasta ayrı küçük düz yıldız sıçrama (havada atıcıya döner, yerde yatay; havadaki temas yere iz bırakmaz).

const ID := "mizudeppo_nicho"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.9)
	var hc := {"c": c, "t": t}   # sonra çalışan lambda düğüm yakalamasın (serbest kalan yakalama hatası)
	pj.every(0.9, 0.11, func(i, _k):
		var cc = hc["c"]
		if not is_instance_valid(cc):
			return
		var tt = hc["t"] if is_instance_valid(hc["t"]) else null
		var side = cc.global_transform.basis.x * (0.35 if i % 2 == 0 else -0.35)
		var from = cc.global_position + Vector3.UP * 1.3 + side + cc.face_dir() * 0.5
		var d = Jutsu._aim(cc, tt)
		_at(pj, cc, v, from, d, i))


static func _yon(n: Node3D, d: Vector3) -> void:
	if d.length() > 0.01:
		n.look_at(n.global_position + d, Vector3.UP if absf(d.normalized().y) < 0.95 else Vector3.RIGHT)


static func _at(pj, c: Node3D, v: Dictionary, from: Vector3, d: Vector3, i: int) -> void:
	var uzak := O.kamera_uzak(from)
	var J := O.su("J")
	# namlu: parmak ucunda öne açılan küçük taç (0.05 sn açılır, 0.12 sn'de uçtan söner)
	if uzak < 45.0:
		var nm := O.mi(v, "namlu", J, {"dalga": 0.005, "akis": 3.0})
		O.sahne().add_child(nm)
		nm.global_position = from
		_yon(nm, d)
		nm.rotate_object_local(Vector3.BACK, randf() * TAU)
		O.surec(nm, 0.17, func(x: float):
			var u := clampf(x / 0.05, 0.0, 1.0)
			nm.scale = Vector3(0.5 + 0.5 * u, 0.5 + 0.5 * u, 0.3 + 0.9 * u)
			nm.set_instance_shader_parameter("sonum", clampf((x - 0.05) / 0.12, 0.0, 1.0)))
	Sfx.play("water", from, 1.6, 0.4)
	# mermi gövdesi (merminin kendi çocuğu; mermiyle biter)
	var kok := Node3D.new()
	var g := O.mi(v, "govde", J, {"dalga": 0.006, "akis": 5.0, "kopuk": 1.0})
	kok.add_child(g)
	g.scale = Vector3(0.7, 0.7, 0.35)
	var pr = pj.shot(c, from, d, 46.0, kok, pj.inf(c, "mizudeppo_nicho", 0.2, {"knock": 3.0, "kind": "light"}), null, true, 1.2, func(p, h):
		_tac(v, p, d, h))
	# iz: sahnede ayrı kök, gerçek merminin konumunu izler; mermi bitince yerinde uçtan çözülür
	var iz: MeshInstance3D = null
	if uzak < 70.0:
		iz = O.mi(v, "iz", J, {"dalga": 0.004, "akis": 6.0, "salinim": 0.01})
		O.sahne().add_child(iz)
		iz.global_transform = pr.global_transform
		iz.scale = Vector3(1, 1, 0.02)
	var yas := [0.0, 0.0]
	var hn := {"g": g, "iz": iz}
	pr.on_tick = func(p, dt: float) -> void:
		yas[0] += dt
		var a := clampf(yas[0] / 0.05, 0.0, 1.0)   # ilk 3 kare: boyun uzar, sonra basık ön
		var gg = hn["g"]
		if is_instance_valid(gg):
			gg.scale = Vector3(0.7 + 0.3 * a, 0.7 + 0.3 * a, 0.35 + 0.65 * a)
		var z = hn["iz"]
		if z != null and is_instance_valid(z):
			z.global_transform = p.global_transform
			yas[1] += 46.0 * dt
			z.scale = Vector3(1, 1, clampf(yas[1] / 1.9, 0.02, 1.0))
	if iz:
		pr.tree_exiting.connect(func():
			var z = hn["iz"]
			if z != null and is_instance_valid(z) and z.is_inside_tree() and not z.is_queued_for_deletion():
				var s0: Vector3 = z.scale
				O.surec(z, 0.2, func(x: float):
					z.scale = Vector3(s0.x, s0.y, s0.z * (1.0 - 0.4 * x / 0.2))
					z.set_instance_shader_parameter("sonum", x / 0.2)))


## Temas: ayrı küçük düz yıldız sıçrama (+0-0.06 açılır, sonra kollar uçtan söner) + birkaç ağır damla
static func _tac(v: Dictionary, p: Vector3, d: Vector3, h) -> void:
	var uzak := O.kamera_uzak(p)
	if uzak > 80.0:
		return
	var yer := Game.terrain_height(p.x, p.z)
	var yerde: bool = h == null and p.y - yer < 0.35
	var tc := O.mi(v, "tac%d" % randi_range(0, 1), O.su("J"), {"dalga": 0.01, "akis": 2.0})
	O.sahne().add_child(tc)
	tc.global_position = p + (Vector3.UP * 0.03 if yerde else -d * 0.1)
	_yon(tc, Vector3.UP if yerde else -d)
	tc.rotate_object_local(Vector3.BACK, randf() * TAU)
	var s1 := randf_range(0.8, 1.05)
	O.surec(tc, 0.32, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.06, 0.0, 1.0), 3.0)
		tc.scale = Vector3.ONE * s1 * (0.25 + 0.75 * u + 0.2 * clampf((x - 0.06) / 0.26, 0.0, 1.0))
		tc.set_instance_shader_parameter("sonum", clampf((x - 0.08) / 0.24, 0.0, 1.0)))
	if uzak < 35.0:
		var dm := O.damla(6, 0.05, (Vector3.UP if yerde else -d + Vector3.UP * 0.4), 50.0, 2.0, 4.5, ["E1FFFF", "40C5DE"])
		O.sahne().add_child(dm)
		dm.global_position = p
		dm.get_tree().create_timer(1.0).timeout.connect(dm.queue_free)
	if yerde:
		O.YI.ekle(Vector3(p.x, yer, p.z), 0.6, O.YI.SU, 3.0)
	Sfx.play("water", p, 1.9, 0.25)
