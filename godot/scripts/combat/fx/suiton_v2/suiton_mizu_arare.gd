extends RefCounted
## Suiton: Mizu Arare v2 (Suiton rehberi kart 101): seri küçük dolu mermileri. Palet J.
## Oynanış eskisiyle birebir (suiton_g14.mizu_arare): hedef menzili 26, meşguliyet 1.2, "push" hareketi, 0.2 sn sonra 0.9 sn boyunca
## 0.06 sn'de bir mermi; çıkış iki elin ortası + 0.35 ileri, ±0.14 rad yatay / -0.05..0.07 dikey saçılma, hız 36, ömür 1.0,
## hasar 0.085, savurma 1.5, hafif; güdümsüz. Görsel: plan/blender/suiton/v2/suiton_mizu_arare.py → data/fx_suiton_mizu_arare.bin
## Her çıkışta kaynakta bir boncuk parlar; taneler ayrı, iz kısa ve kesik (tek lazer çizgisi gibi görünmez); temas: küçük nokta tacı.

const ID := "suiton_mizu_arare"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var tt = pj.tg(c, t, 26.0)
	pj.busy(c, 1.2)
	pj.anim(c, "push", 1.0)
	var h := {"c": c, "tt": tt}   # sonra çalışan işlevler düğümü doğrudan tutmaz (silinmiş yakalama hatası)
	pj.after(0.2, func():
		var c0 = h["c"]
		if not is_instance_valid(c0) or not pj.live(c0):
			return
		Sfx.play("water", c0.global_position, 1.5)
		pj.every(0.9, 0.06, func(i, _k):
			var cc = h["c"]
			if not is_instance_valid(cc) or not pj.live(cc):
				return
			var t2 = h["tt"]
			if t2 != null and not is_instance_valid(t2):
				t2 = null
				h["tt"] = null
			var from: Vector3 = (pj.hand_pos(cc, true) + pj.hand_pos(cc, false)) * 0.5 + cc.face_dir() * 0.35
			var dn: Vector3 = (pj.aim_at(cc, t2, from).rotated(Vector3.UP, randf_range(-0.14, 0.14)) + Vector3.UP * randf_range(-0.05, 0.07)).normalized()
			var uzak := O.kamera_uzak(from)
			if not v.is_empty() and uzak < 45.0:
				_boncuk(v, from, dn)
			if i % 2 == 0:
				Sfx.play("step_water", from, randf_range(1.7, 2.4), 0.22)   # hızlı düzensiz tıklar
			var kok := _tane(v, uzak)
			var pr = pj.shot(cc, from, dn, 36.0, kok, pj.inf(cc, ID, 0.085, {"knock": 1.5, "kind": "light", "element": "suiton"}), null, false, 1.0, func(p, hd):
				_tac(v, p, dn, hd))
			_bagla(pr, kok), Callable()))


static func _bagla(pr, kok: Node3D) -> void:
	var yas := [0.0]
	var hk := {"k": kok}
	pr.on_tick = func(_p, dt: float) -> void:
		yas[0] += dt
		var kk = hk["k"]
		if is_instance_valid(kk):
			_ucus(kk, yas[0])


## Kaynakta 0.1 sn parlayan tane: hızla açılır, daralıp söner (parmağı örtmez: Ø 0.12)
static func _boncuk(v: Dictionary, at: Vector3, dn: Vector3) -> void:
	var b := O.mi(v, "boncuk", O.su("J", 0.55), {"dalga": 0.0, "kopuk": 1.0})
	O.sahne().add_child(b)
	b.global_position = at
	b.look_at(at + dn, Vector3.UP if absf(dn.y) < 0.95 else Vector3.RIGHT)
	O.surec(b, 0.1, func(x: float):
		var u := x / 0.1
		b.scale = Vector3.ONE * (0.4 + 1.1 * sin(u * PI)) * (1.0 - 0.3 * u)
		b.set_instance_shader_parameter("sonum", clampf((u - 0.6) / 0.4, 0.0, 1.0)))


## Tane: baş (önü kör, kısa beyaz ön kenar) + kısa kesik iz; ileri -Z
static func _tane(v: Dictionary, uzak: float) -> Node3D:
	var kok := Node3D.new()
	if v.is_empty():
		return kok
	var g := Node3D.new()
	g.name = "g"
	kok.add_child(g)
	var m := O.su("J", 0.6)
	g.add_child(O.mi(v, "bas", m, {"dalga": 0.006, "akis": 4.0, "kopuk": 1.0}))
	if uzak < 30.0:
		var iz := O.mi(v, "iz", m, {"dalga": 0.004, "akis": 6.0, "salinim": 0.02, "kopuk": 0.0})
		iz.name = "iz"
		iz.scale = Vector3(1, 1, 0.01)
		g.add_child(iz)
	g.scale = Vector3.ONE * 1.1
	return kok


## İz ilk 0.08 sn'de uzar (kaynağa bağlı uzun çizgi olmaz), sonra boyu kısa kalır ve hafif titrer
static func _ucus(kok: Node3D, t: float) -> void:
	var g: Node3D = kok.get_node_or_null("g")
	if g == null:
		return
	var iz: Node3D = g.get_node_or_null("iz")
	if iz:
		var u := clampf(t / 0.08, 0.0, 1.0)
		iz.scale = Vector3(1.0, 1.0, maxf(0.01, u) * (0.9 + 0.12 * sin(t * 47.0)))
	g.scale = Vector3(1.0 + 0.05 * sin(t * 31.0), 1.0 - 0.04 * sin(t * 31.0), 1.0) * 1.1


## Temas: küçük nokta tacı (yüzey normaline açılır), 0.25 sn; birkaç sekme damlası. Üst üste büyük patlama yok.
static func _tac(v: Dictionary, p: Vector3, dn: Vector3, h) -> void:
	if v.is_empty():
		return
	var uzak := O.kamera_uzak(p)
	if uzak > 60.0:
		return
	var yer := Game.terrain_height(p.x, p.z)
	var n := Vector3.UP if (h == null and p.y - yer < 0.5) else -dn
	var tc := O.mi(v, "tac", O.su("J", 0.6), {"dalga": 0.0, "kopuk": 1.0, "salinim": 0.01})
	O.sahne().add_child(tc)
	tc.global_position = p + n * 0.03
	var x := n.cross(Vector3.FORWARD if absf(n.z) < 0.9 else Vector3.RIGHT).normalized()
	tc.global_basis = Basis(x, n, x.cross(n)).rotated(n, randf() * TAU)
	var s := randf_range(0.65, 1.0)
	O.surec(tc, 0.26, func(x2: float):
		var u := clampf(x2 / 0.06, 0.0, 1.0)
		tc.scale = Vector3(s * (0.3 + 0.8 * u), s * (0.2 + 0.8 * u) * (1.0 - 0.4 * clampf((x2 - 0.1) / 0.16, 0.0, 1.0)), s * (0.3 + 0.8 * u))
		tc.set_instance_shader_parameter("sonum", clampf((x2 - 0.08) / 0.18, 0.0, 1.0)))
	if uzak < 25.0:
		var d := O.damla(4, 0.05, n, 55.0, 1.5, 3.2, ["E1FFFF", "40C5DE"])
		(d.process_material as ParticleProcessMaterial).scale_min = 0.25
		(d.process_material as ParticleProcessMaterial).scale_max = 0.45
		O.sahne().add_child(d)
		d.global_position = p + n * 0.05
		d.get_tree().create_timer(1.0).timeout.connect(d.queue_free)
	if randf() < 0.35:
		Sfx.play("step_water", p, randf_range(2.0, 2.6), 0.2)
