extends RefCounted
## Fūton: Toppa v2 (Fūton rehberi kart 013, palet H): ağızdan dar ve kuvvetli itiş.
## Oynanış eskisiyle birebir (futon_g2.futon_toppa): meşguliyet 0.9, yön = hedef / nişangâh, ağızdan saç-kumaş savruluşu
## (10 m önde, 28 güç, 12 m, 0.7 sn), anında koni vuruş (20 m, yarım açı 28°, 4 m yükseklik, hasar 1.0, savurma 26, kaldırma 5,
## ağır), sarsıntı 0.6. Görsel: plan/blender/futon/v2/futon_toppa.py → data/fx_futon_toppa.bin.
## Kısa boğazdan çıkan akım öne az genişler (0.22 sn'de 20 m'ye ulaşır), iki uzun çizgi yönü anlatır, ilk yüzeyde yayvan
## basınç yastığı açılır. Yerde gecikmeli, tehlike alanından soluk çimen yatışı / toz (Daitoppa gibi toz duvarı yok).

const ID := "futon_toppa"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/futon_v2/f11_20_yer.gd")


static func _yatay(d: Vector3) -> Vector3:
	var y := Vector3(d.x, 0.0, d.z)
	return y.normalized() if y.length() > 0.05 else Vector3.FORWARD


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.9)
	var d = pj.fwd(c, t)
	var from = pj._mouth_pos(c)
	var yd := _yatay(d)
	Dangle.gust(from + d * 10.0, d * 28.0, 12.0, 0.7)
	_akim(pj, v, from, yd)
	pj.after(0.22, func():
		_yastik(v, pj.gp(from + d * 20.0) + Vector3.UP * 1.1, yd))
	Combat.hit_zone(c, c.global_position, d, 20.0, 28.0, 4.0, pj.inf(c, ID, 1.0, {"knock": 26.0, "launch": 5.0, "kind": "heavy", "element": "fuuton", "dir": d}))
	pj.shake(0.6)
	Sfx.play("wind", c.global_position, 0.6)
	Sfx.play("whoosh", from, 1.5, 0.5)   # keskin nefes


## Akım + iki çizgi: kökten uca açılır (0.22 sn), kesik çizgiler hızla akar, uçtan söner (0.9 sn)
static func _akim(pj, v: Dictionary, from: Vector3, yd: Vector3) -> void:
	Y.mercek(from + yd * 0.5, 0.7, 0.14, 1.3)
	if v.is_empty():
		return
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = from
	Y.yonle(kok, yd)
	var n := O.mi(v, "nefes", O.akim("H"), {"yuru": 0.0, "akis": 14.0, "bosluk": 0.4})
	var cz := O.mi(v, "cizgi", O.akim("H"), {"yuru": 0.0, "akis": 18.0, "bosluk": 0.15})
	kok.add_child(n)
	kok.add_child(cz)
	O.surec(kok, 0.9, func(x: float):
		n.set_instance_shader_parameter("yuru", minf(2.0, x / 0.22 * 1.05))
		cz.set_instance_shader_parameter("yuru", minf(2.0, x / 0.17 * 1.05))
		n.set_instance_shader_parameter("sonum", clampf((x - 0.35) / 0.5, 0.0, 1.0))
		cz.set_instance_shader_parameter("sonum", clampf((x - 0.5) / 0.4, 0.0, 1.0))
		n.scale = Vector3(1.0, 1.0 + 0.08 * clampf(x / 0.3, 0.0, 1.0), 1.0))
	# yol boyunca gecikmeli zemin tepkisi: akım o noktaya varınca (yalnız yere yakınsa)
	for k in 5:
		pj.after(0.04 + k * 0.035, func():
			Y.tepki(from + yd * (3.0 + k * 4.0), yd, 2.2 + k * 0.4, 0.3, 2.6))


## İlk yüzeyde yayvan basınç yastığı: 0.08 sn'de açılır, yüzeye basıklaşır, kesik halkalar dışa kayıp söner
static func _yastik(v: Dictionary, at: Vector3, yd: Vector3) -> void:
	Sfx.play("wind", at, 0.8, 0.7)
	Y.mercek(at, 3.0, 0.2, 1.4)
	Y.tepki(at, yd, 3.5, 0.55, 2.6)
	if v.is_empty():
		return
	var n := Node3D.new()
	O.sahne().add_child(n)
	n.global_position = at
	Y.yonle(n, yd)
	var m := O.mi(v, "yastik", O.akim("H"), {"akis": 5.0, "bosluk": 0.1})
	n.add_child(m)
	O.surec(n, 0.6, func(x: float):
		var u := clampf(x / 0.08, 0.0, 1.0)
		var e := 1.0 - pow(1.0 - u, 3.0)
		var yay := clampf((x - 0.08) / 0.52, 0.0, 1.0)
		m.scale = Vector3(2.6 * e + 1.6 * yay, 2.0 * e + 0.6 * yay, 1.0 - 0.6 * yay)
		m.rotation.z = x * 1.5
		m.set_instance_shader_parameter("sonum", clampf((x - 0.2) / 0.4, 0.0, 1.0)))
