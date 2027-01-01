extends RefCounted
## Suiton: Kokuu no Jutsu v2 (Suiton rehberi kart 057): koyu, ağır ve yanabilir yağmur.
## Oynanış eskisiyle birebir (suiton_g19.kokuu): meşguliyet 0.8; hedef 22 m (yoksa 10 m ön); 0.4-1.6 sn arasında 60 damla ±6 m alana
## 8 m'den düşer (0.45 sn); 1. sn'de yerde yağ gölü: 8 sn boyunca 0.45 sn'de bir 6 m içindeki düşmanlar 1 sn yavaşlar.
## Görsel: plan/blender/suiton/v2/suiton_kokuu_no_jutsu.py → data/fx_suiton_kokuu_no_jutsu.bin. Ağızdan göğe kara sıvı sütunu; alanın
## tepesinde kararmış, altından iri damla memeleri sarkan ağır kütle; kalın kesik izli damlalar, yere düşen her damla yassı yağ lekesi;
## sonra birleşen koyu yağ adaları (kenarı yanardöner açık şerit). Ateş / kıvılcım YOK: eski oynanışta tutuşma olayı yok, bu yüzden
## sıcak renk de hiç görünmez.

const ID := "suiton_kokuu_no_jutsu"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const YAG := ["14121A", "282433", "7E6FA0"]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 22.0)
	var at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 10.0)
	_fiskir(v, pj._mouth_pos(c))
	_bulut(v, at + Vector3.UP * 8.5)
	var uzak := O.kamera_uzak(at)
	for k in 60:
		pj.after(0.4 + randf() * 1.2, func():
			var q = at + Vector3(randf_range(-6, 6), 8.0, randf_range(-6, 6))
			var g = pj.gp(q)
			_damla(v, q, g, k, uzak))
	var hc := {"c": c}   # sonra çalışan lambdalar düğüm yakalamasın
	pj.after(1.0, func():
		_gol(v, at)
		pj.every(8.0, 0.15, func(i, _k):
			var cc = hc["c"]
			if not is_instance_valid(cc):
				return
			if i % 3 == 0:
				for e in pj.enemies_near(cc, at, 6.0):
					pj.st(e, "slow", 1.0), Callable()))
	Sfx.play("water", at, 0.5)


static func _yag() -> ShaderMaterial:
	return O.su(YAG, 0.62)


## Ağızdan göğe fışkıran kara sütun: 0.15 sn'de 7 m uzar, 0.15 sn durur, 0.3 sn'de yukarı kopup incelir
static func _fiskir(v: Dictionary, agiz: Vector3) -> void:
	if O.kamera_uzak(agiz) > 70.0:
		return
	var f := O.mi(v, "fiskir", _yag(), {"dalga": 0.03, "akis": 5.0, "salinim": 0.05})
	O.sahne().add_child(f)
	f.global_position = agiz
	O.surec(f, 0.6, func(x: float):
		var u := clampf(x / 0.15, 0.0, 1.0)
		var kop := clampf((x - 0.3) / 0.3, 0.0, 1.0)
		f.scale = Vector3(1.0 - 0.4 * kop, 7.0 * (1.0 - u) * 0.02 + 7.0 * u * (1.0 - 0.7 * kop), 1.0 - 0.4 * kop)
		f.global_position = agiz + Vector3.UP * 7.0 * kop * kop
		f.set_instance_shader_parameter("sonum", kop * 0.9))
	Sfx.play("water", agiz, 0.7, 0.5)


## Tepedeki ağır kütle: 0.3 sn'de kabarır, 2 sn damlar sarkar, 0.4 sn söner
static func _bulut(v: Dictionary, p: Vector3) -> void:
	if O.kamera_uzak(p) > 120.0:
		return
	var b := O.mi(v, "bulut", _yag(), {"dalga": 0.12, "akis": 0.6, "salinim": 0.1})
	O.sahne().add_child(b)
	b.global_position = p
	b.rotation.y = randf() * TAU
	O.surec(b, 2.7, func(x: float):
		var u := clampf(x / 0.3, 0.0, 1.0)
		var sark := clampf((x - 0.3) / 1.6, 0.0, 1.0)
		b.scale = Vector3(5.5 * (0.4 + 0.6 * u), 2.2 * u * (1.0 + 0.35 * sark) + 0.01, 5.5 * (0.4 + 0.6 * u))
		b.set_instance_shader_parameter("sonum", clampf((x - 2.3) / 0.4, 0.0, 1.0)))


## Düşen damla (0.45 sn, hızlanarak) → yassı yağ lekesi (7 sn)
static func _damla(v: Dictionary, q: Vector3, g: Vector3, k: int, uzak: float) -> void:
	if uzak > 90.0 or (uzak > 45.0 and k % 2 == 1):
		return
	var dr := O.mi(v, "damla", _yag(), {"dalga": 0.0, "akis": 4.0})
	O.sahne().add_child(dr)
	dr.global_position = q
	dr.scale = Vector3(2.2, 1.6, 2.2)
	var tw := dr.create_tween()
	tw.tween_property(dr, "global_position", g, 0.45).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
	tw.tween_callback(func():
		_leke(v, g, uzak)
		dr.queue_free())


static func _leke(v: Dictionary, g: Vector3, uzak: float) -> void:
	if WaterWaves.ground_on_water(g, 0.5, "decal"):
		return
	var l := O.mi(v, "leke", _yag(), {"dalga": 0.0, "akis": 0.3, "kopuk": 1.0})
	O.sahne().add_child(l)
	l.global_position = g + Vector3.UP * 0.02
	l.rotation.y = randf() * TAU
	var s := randf_range(0.25, 0.45)
	O.surec(l, 7.0, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.1, 0.0, 1.0), 3.0)
		l.scale = Vector3(s * (0.4 + 0.6 * u + 0.15 * clampf(x / 2.0, 0.0, 1.0)), 1.0, s * (0.4 + 0.6 * u + 0.15 * clampf(x / 2.0, 0.0, 1.0)))
		l.set_instance_shader_parameter("sonum", clampf((x - 6.0) / 1.0, 0.0, 1.0)))
	if uzak < 30.0 and randf() < 0.35:
		Sfx.play("water", g, 0.6, 0.15)


## Yağ gölü: 0.8 sn'de birleşip yayılır (6 m), 7.4 sn kalır, 0.6 sn'de kıyıdan söner; zemin eğimine yatar
static func _gol(v: Dictionary, at: Vector3) -> void:
	if O.kamera_uzak(at) > 120.0:
		return
	var gl := O.mi(v, "gol", _yag(), {"dalga": 0.01, "akis": 0.25, "kopuk": 1.0})
	O.sahne().add_child(gl)
	var h0 := Game.terrain_height(at.x, at.z)
	var hx := Game.terrain_height(at.x + 3.0, at.z) - Game.terrain_height(at.x - 3.0, at.z)
	var hz := Game.terrain_height(at.x, at.z + 3.0) - Game.terrain_height(at.x, at.z - 3.0)
	var n := Vector3(-hx / 6.0, 1.0, -hz / 6.0).normalized()
	var yan := n.cross(Vector3.FORWARD).normalized()
	gl.global_transform = Transform3D(Basis(yan, n, yan.cross(n)), Vector3(at.x, maxf(h0, at.y) + 0.03, at.z))
	var b0 := gl.global_basis
	O.surec(gl, 8.8, func(x: float):
		var u := clampf(x / 0.8, 0.0, 1.0)
		var s := 6.2 * (0.25 + 0.75 * (1.0 - pow(1.0 - u, 2.0)))
		gl.global_basis = b0 * Basis.from_scale(Vector3(s, 1.0, s))
		gl.set_instance_shader_parameter("sonum", clampf((x - 8.2) / 0.6, 0.0, 1.0)))
	if not WaterWaves.ground_on_water(at, 6.0, "decal"):
		O.YI.ekle(at, 6.0, O.YI.SU, 8.8)
