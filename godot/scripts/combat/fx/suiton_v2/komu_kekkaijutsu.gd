extends RefCounted
## Kōmu Kekkaijutsu v2 (Suiton rehberi kart 055): sınırı hissedilen kızıl algı sisi.
## Oynanış eskisiyle birebir (suiton_g19.komu_kekkai): meşguliyet 0.7; alan kullanıcının 5 m önünde; 7 sn boyunca 0.25 sn'de bir 7 m içindeki
## düşmanlar 0.6 sn yavaşlar ve 1 sn hedefini kaybeder; ses genjutsu.
## Görsel: plan/blender/suiton/v2/komu_kekkaijutsu.py → data/fx_komu_kekkaijutsu.bin. Ağızdan kızıl üfürük; 0.25 sn'de alan kurulur:
## zemine oturan sis eteği (12 parça, her biri kendi zemin yüksekliğinde: basamak / yokuşta taşmaz), sınırda ters yönde akan iki kesik
## şerit katı, içerde süzülen yatay koyu pembe şeritler (opak, aralarında boşluk; ekran / kamera renklendirilmez). Bitişte iki sınır katı
## birleşir, kızıllık uçlardan söner.

const ID := "komu_kekkaijutsu"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const R_ := 7.0


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.7)
	var d = _duz(pj.fwd(c, t))
	var at = c.global_position + pj.fwd(c, t) * 5.0
	var g: Vector3 = pj.gp(at)
	_nefes(v, pj._mouth_pos(c), d)
	pj.after(0.25, func():
		_alan(v, g))
	var hc := {"c": c}   # sonra çalışan lambda düğüm yakalamasın
	pj.every(7.0, 0.25, func(_i, _k):
		var cc = hc["c"]
		if not is_instance_valid(cc):
			return
		for e in pj.enemies_near(cc, at, 7.0):
			pj.st(e, "slow", 0.6)
			if e.has_method("lose_target"):
				e.lose_target(1.0), Callable())
	Sfx.play("genjutsu", at, 0.6)


static func _duz(v: Vector3) -> Vector3:
	v.y = 0.0
	return v.normalized() if v.length() > 0.01 else Vector3.FORWARD


static func _nefes(v: Dictionary, agiz: Vector3, d: Vector3) -> void:
	if O.kamera_uzak(agiz) > 50.0:
		return
	var n := O.mi(v, "nefes", O.su("R"), {"dalga": 0.01, "akis": 3.0, "salinim": 0.04, "kopuk": 0.6})
	O.sahne().add_child(n)
	n.global_position = agiz
	n.look_at(agiz + d, Vector3.UP)
	O.surec(n, 0.55, func(x: float):
		var u := clampf(x / 0.18, 0.0, 1.0)
		n.scale = Vector3(0.6 + 0.6 * u, 0.6 + 0.6 * u, 0.3 + 1.2 * u)
		n.set_instance_shader_parameter("sonum", clampf((x - 0.2) / 0.35, 0.0, 1.0)))


## Alan: 0.5 sn kurulur, ~6.6 sn durur, 0.5 sn söner (eski sis ömrü 6.6 + 0.5)
static func _alan(v: Dictionary, g: Vector3) -> void:
	var uzak := O.kamera_uzak(g)
	if uzak > 120.0:
		return
	var M := O.su("R", 0.66)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = g
	var parca: Array = []   # [düğüm, tür, açı, yarıçap, taban yük., hız, ölçek y]
	for k in 12:
		var e := O.mi(v, "kiyi", M, {"dalga": 0.04, "akis": 0.6, "kopuk": 0.5})
		kok.add_child(e)
		parca.append([e, 0, k * TAU / 12.0, R_, 0.0, 0.0, 1.6])
	for s in 2:
		for k in 12:
			if uzak > 60.0 and k % 2 == 1:
				continue
			var b := O.mi(v, "kusak%d" % s, M, {"dalga": 0.05, "akis": 1.2 * (1 - 2 * s), "kopuk": 0.8})
			kok.add_child(b)
			parca.append([b, 1 + s, k * TAU / 12.0 + s * 0.13, R_ + (0.35 if s == 0 else -0.35), 0.45 + 0.75 * s, 0.22 * (1 - 2 * s), 2.6])
	var ic_say := 9 if uzak < 40.0 else 4
	for k in ic_say:
		var b := O.mi(v, "ic%d" % (k % 3), M, {"dalga": 0.05, "akis": 0.8, "kopuk": 0.6})
		kok.add_child(b)
		parca.append([b, 3, randf() * TAU, randf_range(1.8, 6.0), randf_range(0.5, 2.6), randf_range(-0.12, 0.12), randf_range(1.6, 3.0)])
	O.surec(kok, 7.1, func(x: float):
		var gir := clampf(x / 0.5, 0.0, 1.0)
		var bit := clampf((x - 6.6) / 0.5, 0.0, 1.0)
		var birles := clampf((x - 6.3) / 0.4, 0.0, 1.0)
		for e in parca:
			var n: MeshInstance3D = e[0]
			var tur: int = e[1]
			var a: float = e[2] + float(e[5]) * x
			var r: float = e[3]
			if tur == 1 or tur == 2:
				r = lerpf(r, R_, birles)
			var ys: float = e[6] * (0.3 + 0.7 * gir)
			var lx := cos(a) * r
			var lz := sin(a) * r
			var yer := Game.terrain_height(g.x + lx, g.z + lz) - g.y
			n.position = Vector3(0, yer + float(e[4]) * (0.6 + 0.4 * gir), 0)
			n.rotation = Vector3(0, -a, 0)
			n.scale = Vector3(r, ys, r)
			n.set_instance_shader_parameter("sonum", maxf(0.9 * (1.0 - gir), bit)))
	Sfx.play("wind", g, 0.4, 0.35)   # yönü belirsiz yumuşak uğultu
