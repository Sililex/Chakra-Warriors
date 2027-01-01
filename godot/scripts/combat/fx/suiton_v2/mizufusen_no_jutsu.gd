extends RefCounted
## Mizufūsen no Jutsu v2 (Suiton rehberi kart 095): esnek boyunlu su balonu.
## Oynanış eskisiyle birebir (suiton_g8.mizufusen_no_jutsu): meşguliyet 0.5, hedef menzili 22, sağ elden hafif yukarı atış (hız 18,
## güdümlü, dönüş 2.0, ömür 1.8, yarıçap 0.35; 0.8 hasar savurma 9 ağır); çarpınca 3 m alana 0.4 hasar (savurma 9); yere yakınsa ıslak iz.
## Görsel: plan/blender/suiton/v2/mizufusen_no_jutsu.py → data/fx_mizufusen_no_jutsu.bin. Balon avuçta kabarır, uçuşta salınımı söner,
## içindeki su öne yığılır, tepede tek düğüm; temasta yassılaşır, zar yanlardan açılır, su itiş yönüne saçılır (Teppōdama'dan elastik kabuğuyla ayrılır).

const ID := "mizufusen_no_jutsu"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 0.5)
	var tt = pj.tg(c, t, 22.0)
	var from: Vector3 = pj.hand_pos(c, true)
	var B := O.su("B", 0.6)
	var S := O.su(["5BAECC", "B9F4FF", "E1FFFF"])
	var H := {"c": c}   # çarpma kapanışı yapanı doğrudan tutmaz (silinmiş yakalama)
	var kok := Node3D.new()
	var g := Node3D.new()
	g.name = "g"
	kok.add_child(g)
	g.add_child(O.mi(v, "balon", B, {"akis": 0.6, "dalga": 0.03, "kopuk": 1.0}))
	var dg := O.mi(v, "dugum", B, {"salinim": 0.04, "dalga": 0.0})
	g.add_child(dg)
	g.scale = Vector3.ONE * 0.35
	var d: Vector3 = (pj.aim_at(c, tt, from) + Vector3.UP * 0.25).normalized()
	var pr = pj.shot(c, from, d, 18.0, kok, pj.inf(c, ID, 0.8, {"knock": 9.0, "kind": "heavy", "element": "suiton"}), tt, false, 1.8, func(p, _h):
		var gz: Vector3 = pj.gp(p)
		var yakin: bool = p.y - gz.y < 3.5
		var yer: Vector3 = gz if yakin else p - Vector3.UP * 1.0
		_patla(pj, v, B, S, p, yer, yakin, d)
		if is_instance_valid(H["c"]):
			pj.hit(H["c"], p, 3.0, pj.inf(H["c"], ID, 0.4, {"knock": 9.0, "kind": "heavy", "element": "suiton"})))
	pr.homing_turn = 2.0
	var yas := [0.0]
	var wk: WeakRef = weakref(kok)
	pr.on_tick = func(p, dt: float) -> void:
		yas[0] += dt
		var k = wk.get_ref()
		if k != null and is_instance_valid(k):
			_ucus(p, k, yas[0])
	Sfx.play("water", c.global_position, 1.3)
	Sfx.play("throw", c.global_position, 0.8, 0.5)


## Her kare: ilk 0.12 sn avuçtan kabarır; elastik salınım zamanla söner (yassılaş / uza), içteki su öne yığılır (ön hafif şişkin)
static func _ucus(_p, kok: Node3D, t: float) -> void:
	var g: Node3D = kok.get_node_or_null("g")
	if g == null:
		return
	var b := 1.0 - pow(1.0 - clampf(t / 0.12, 0.0, 1.0), 3.0)
	var s := lerpf(0.35, 1.0, b)
	var w := 0.2 * exp(-t * 3.5) * sin(t * 26.0)
	g.scale = Vector3(s * (1.0 + w), s * (1.0 + w), s * (1.0 - w * 1.4 + 0.06 * b))
	g.rotation.z = 0.25 * exp(-t * 2.5) * sin(t * 9.0)


## Temas: +0-0.06 yassılaşır; zar dört yandan açılır, su itiş yönüne yelpaze gibi saçılır; damlalar; yerde ıslak iz (5.5 m)
static func _patla(pj, v: Dictionary, B: Material, S: Material, p: Vector3, yer: Vector3, yakin: bool, d: Vector3) -> void:
	var ileri := Vector3(d.x, 0.0, d.z)
	ileri = ileri.normalized() if ileri.length() > 0.05 else Vector3.FORWARD
	var uzak := O.kamera_uzak(p)
	# yassılaşan balon + açılan zar
	var k := Node3D.new()
	O.sahne().add_child(k)
	k.global_position = p
	k.look_at(p + ileri, Vector3.UP)
	var bl := O.mi(v, "balon", B, {"dalga": 0.05})
	k.add_child(bl)
	var zarlar: Array = []
	for i in 4:
		var pv := Node3D.new()
		pv.rotation.z = i * TAU / 4.0 + 0.4
		k.add_child(pv)
		var z := O.mi(v, "zar", B, {"dalga": 0.03, "salinim": 0.05})
		pv.add_child(z)
		zarlar.append([pv, z])
	O.surec(k, 0.45, func(x: float):
		var u := clampf(x / 0.06, 0.0, 1.0)
		bl.scale = Vector3(1.0 + 0.6 * u, 1.0 + 0.6 * u, 1.0 - 0.7 * u)
		bl.visible = x < 0.08
		var a := 1.0 - pow(1.0 - clampf((x - 0.05) / 0.22, 0.0, 1.0), 2.0)
		for e in zarlar:
			(e[0] as Node3D).scale = Vector3.ONE * (0.6 + 0.9 * a)
			(e[1] as Node3D).rotation.x = -1.2 * a
			(e[1] as MeshInstance3D).set_instance_shader_parameter("sonum", clampf((x - 0.15) / 0.3, 0.0, 1.0)))
	# itiş yönüne saçılan su yelpazesi (yerde ise yere yatık)
	var sc := O.mi(v, "sacilma", S, {"akis": 2.0, "dalga": 0.03, "kopuk": 1.0})
	O.sahne().add_child(sc)
	sc.global_position = yer + Vector3(0, 0.05, 0) if yakin else p
	sc.rotation.y = atan2(-ileri.x, -ileri.z)
	if not yakin:
		sc.rotation.x = -0.6
	O.surec(sc, 0.7, func(x: float):
		var u := 1.0 - pow(1.0 - clampf((x - 0.03) / 0.3, 0.0, 1.0), 2.0)
		sc.scale = Vector3(0.4 + 1.3 * u, 1.0 - 0.5 * clampf((x - 0.3) / 0.4, 0.0, 1.0), 0.4 + 1.6 * u)
		sc.set_instance_shader_parameter("sonum", clampf((x - 0.25) / 0.45, 0.0, 1.0)))
	if uzak < 45.0:
		var dm := O.damla(24 if uzak < 18.0 else 10, 0.3, (Vector3.UP + ileri).normalized(), 70.0, 3.0, 7.0, ["E1FFFF", "5BAECC"])
		(dm.process_material as ParticleProcessMaterial).gravity = Vector3(0, -14.0, 0)
		O.sahne().add_child(dm)
		dm.global_position = p
		dm.get_tree().create_timer(1.2).timeout.connect(dm.queue_free)
	if yakin:
		O.YI.ekle(yer, 2.75, O.YI.SU, 5.0, ileri)
		if not WaterWaves.ground_on_water(yer, 2.75, "water"):
			var dc := Decal.new()
			dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
			dc.texture_albedo = (v.get("t", {}) as Dictionary).get("islak")
			dc.size = Vector3(5.5, 3.0, 5.5)
			dc.upper_fade = 0.5
			dc.lower_fade = 0.5
			O.sahne().add_child(dc)
			dc.global_position = yer + Vector3(0, 0.4, 0)
			dc.rotation.y = atan2(-ileri.x, -ileri.z)
			var tw := dc.create_tween()
			tw.tween_interval(3.0)
			tw.tween_property(dc, "modulate:a", 0.0, 2.0)
			tw.tween_callback(dc.queue_free)
	Sfx.play("water", p, 1.1, 1.0)
	Sfx.play("punch", p, 0.6, 0.4)
