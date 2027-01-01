extends RefCounted
## Suiton: Mizu Shuriken v2 (Suiton rehberi kart 059): içi boş yıldız biçimli su bıçakları.
## Oynanış eskisiyle birebir (suiton_g13.mizu_shuriken): hedef 24 m, meşguliyet 0.5; 0.12 + k·0.08 sn'de 4 şuriken sağ elden,
## yönler ±0.09 rad yelpaze, hız 34, hedefe güdümlü, ömür 1.3, hasar 0.3 (itme 2, hafif, suiton, kanama 1).
## Görsel: plan/blender/suiton/v2/suiton_mizu_shuriken.py → data/fx_suiton_mizu_shuriken.bin. Elde düz su merceği, sivri uçlar ondan
## ayrılır; uçuşta merkez deliği sabit, kollar kıvrık, yatay düzlemde döner (60 kare/sn'de 4 kare bir kol aralığı: daireye erimez), uçlardan
## kısa damlalar; temasta kırılma ilk değen uçtan merkeze, sonra öbür uçlara geçer.

const ID := "suiton_mizu_shuriken"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var tt = pj.tg(c, t, 24.0)
	pj.busy(c, 0.5)
	var h := {"c": c, "tt": tt}   # sonra çalışan lambdalar düğüm yakalamasın
	_mercek(pj, v, h)
	for k in 4:
		pj.after(0.12 + k * 0.08, func():
			var cc = h["c"]
			if not is_instance_valid(cc) or not pj.live(cc):
				return
			var hd = h["tt"] if is_instance_valid(h["tt"]) else null
			var from: Vector3 = pj.hand_pos(cc, true)
			var dir: Vector3 = pj.aim_at(cc, hd, from).rotated(Vector3.UP, (k - 1.5) * 0.06)
			var kok := _govde(v, k, O.kamera_uzak(from))
			var pr = pj.shot(cc, from, dir, 34.0, kok, pj.inf(cc, ID, 0.3, {"knock": 2.0, "kind": "light", "element": "suiton", "bleed": 1.0}), hd, false, 1.3, func(p, _h):
				_kir(v, p, dir))
			var y: Node3D = kok.get_node("y")
			var y_kutu := [y]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
			pr.on_tick = func(_p, dt: float) -> void:
				var y_can = VFX.canli(y_kutu)
				if is_instance_valid(y_can):
					y_can.rotate_object_local(Vector3.UP, 18.0 * dt)
			Sfx.play("whoosh", from, 1.8, 0.3))
	Sfx.play("water", c.global_position, 1.6)


static func _govde(v: Dictionary, k: int, uzak: float) -> Node3D:
	var kok := Node3D.new()
	var y := O.mi(v, "yildiz", O.su("J"), {"dalga": 0.004, "akis": 3.0, "kopuk": 1.0})
	y.name = "y"
	y.rotation.y = k * 0.7
	kok.add_child(y)
	if uzak < 40.0:
		var dm := O.damla(10, 0.3, Vector3.RIGHT, 180.0, 0.6, 1.6, ["E1FFFF", "40C5DE"], false)
		dm.lifetime = 0.25
		(dm.process_material as ParticleProcessMaterial).gravity = Vector3(0, -3.0, 0)
		(dm.process_material as ParticleProcessMaterial).scale_min = 0.25
		(dm.process_material as ParticleProcessMaterial).scale_max = 0.45
		kok.add_child(dm)
	return kok


## Elde düz mercek: açılır, her çıkışta uçlar ayrılınca küçülür, son atışla söner (0.42 sn)
static func _mercek(pj, v: Dictionary, h: Dictionary) -> void:
	var cc = h["c"]
	if O.kamera_uzak(cc.global_position) > 50.0:
		return
	var m := O.mi(v, "mercek", O.su("J"), {"dalga": 0.006, "akis": 2.0, "kopuk": 0.8})
	O.sahne().add_child(m)
	m.scale = Vector3.ONE * 0.01
	O.surec(m, 0.42, func(x: float):
		var c2 = h["c"]
		if not is_instance_valid(c2):
			m.visible = false
			return
		m.global_position = pj.hand_pos(c2, true) + c2.face_dir() * 0.15
		var u := clampf(x / 0.1, 0.0, 1.0)
		var kal := 1.0 - 0.18 * floorf(maxf(0.0, x - 0.12) / 0.08 + 1.0) * float(x > 0.12)
		m.scale = Vector3.ONE * maxf(0.01, u * maxf(0.3, kal))
		m.rotation.y = x * 6.0
		m.set_instance_shader_parameter("sonum", clampf((x - 0.36) / 0.06, 0.0, 1.0)))


## Temas: kırılma ilk değen uçtan merkeze, sonra öbür uçlara (0.25 sn) + kısa damlalar
static func _kir(v: Dictionary, p: Vector3, dir: Vector3) -> void:
	var uzak := O.kamera_uzak(p)
	if uzak > 80.0:
		return
	var k := O.mi(v, "kirik", O.su("J"), {"dalga": 0.006, "akis": 2.0, "kopuk": 1.0})
	O.sahne().add_child(k)
	k.global_position = p
	var d := Vector3(dir.x, 0.0, dir.z)
	if d.length() < 0.05:
		d = Vector3.FORWARD
	k.look_at(p + d.normalized(), Vector3.UP)
	k.rotate_object_local(Vector3.UP, -0.42)   # ilk değen uç vuruş yönüne
	O.surec(k, 0.3, func(x: float):
		k.scale = Vector3.ONE * (1.0 + 0.5 * x / 0.3)
		k.set_instance_shader_parameter("sonum", clampf(x / 0.25, 0.0, 1.0)))
	if uzak < 35.0:
		var dm := O.damla(8, 0.15, -dir + Vector3.UP * 0.3, 70.0, 2.0, 4.5, ["E1FFFF", "40C5DE"])
		O.sahne().add_child(dm)
		dm.global_position = p
		dm.get_tree().create_timer(1.0).timeout.connect(dm.queue_free)
	Sfx.play("water", p, 1.8, 0.3)
