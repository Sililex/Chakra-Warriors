extends RefCounted
## Fūton: Shinkū Renpa v2 (Fūton rehberi kart 019, palet B): başın savruluşuyla farklı düzlemlerde art arda ağız bıçakları (Danzō).
## Oynanış eskisiyle birebir (futon_g6.futon_shinku_renpa): meşguliyet 0.9, hedef 26 m, beş mermi k*0.12 sn arayla ağızdan,
## yön sapması [0, -0.22, 0.22, -0.11, 0.11] rad, eğim [0.25, -0.9, 0.95, -0.5, 0.55] rad, hız 40, ömür 1.0, hasar 0.6,
## savurma 6, ağır, kanama 1.0, isabette sarsıntı 0.4. Görsel: plan/blender/futon/v2/futon_shinku_renpa.py → data/fx_futon_shinku_renpa.bin.
## Her bıçak çıkış anındaki bakışın düzleminde (eğim) kalır; iz ayrı kökte dünyada sabit (yeni baş hareketiyle dönmez);
## temasta yüzeyde aynı eğimde eğik çizik. Sağ / sol ardışık ıslık.

const ID := "futon_shinku_renpa"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/futon_v2/f11_20_yer.gd")
const SAP := [0.0, -0.22, 0.22, -0.11, 0.11]
const EGIM := [0.25, -0.9, 0.95, -0.5, 0.55]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.9)
	var h := {"c": c, "tt": pj.tg(c, t, 26.0)}   # gecikmeli işlerde düğüm doğrudan yakalanmaz
	for k in 5:
		pj.after(k * 0.12, func():
			var cc = Y.al(h, "c")
			if cc == null or not pj.live(cc):
				return
			var from = pj._mouth_pos(cc)
			var dk: Vector3 = pj.aim_at(cc, Y.al(h, "tt"), from).rotated(Vector3.UP, SAP[k])
			var roll: float = EGIM[k]
			var kok := _govde(v, roll)
			var pr = pj.shot(cc, from, dk, 40.0, kok, pj.inf(cc, ID, 0.6, {"knock": 6.0, "kind": "heavy", "element": "fuuton", "bleed": 1.0}), null, false, 1.0, func(pp, _h):
				_kesik(v, pp, dk, roll)
				pj.shake(0.4))
			_iz(pr, v, from, roll)
			Y.mercek(from + dk * 0.4, 0.5, 0.08, 1.2)
			var yan: Vector3 = dk.cross(Vector3.UP).normalized() * (1.0 if SAP[k] >= 0.0 else -1.0)
			Sfx.play("whoosh", from + yan * 1.5, 1.6 + 0.1 * k, 0.55))
	Sfx.play("wind", c.global_position, 1.2)


## Bıçak gövdesi (-Z ileri): eğim (roll) ileri eksen etrafında; hilal kökten (orta) uçlara ilk 3 karede açılır
static func _govde(v: Dictionary, roll: float) -> Node3D:
	var kok := Node3D.new()
	if v.is_empty():
		return kok
	var b := O.mi(v, "bicak", O.akim("B"), {"yuru": 0.0, "akis": 9.0, "bosluk": 0.0, "salinim": 0.02})
	b.rotation.z = roll
	kok.add_child(b)
	O.surec(b, 1.9, func(x: float):
		b.set_instance_shader_parameter("yuru", minf(2.0, x / 0.05 * 2.0))
		b.scale = Vector3.ONE * (0.6 + 0.4 * minf(1.0, x / 0.06)))
	return kok


## İz: ayrı kök, çıkış noktasından bıçağa kadar uzar (en çok 2.4 m), dünyada aynı düzlemde; mermi bitince son yerinde söner
static func _iz(pr, v: Dictionary, from: Vector3, roll: float) -> void:
	if v.is_empty() or O.kamera_uzak(from) > 60.0:
		return
	var iz := O.mi(v, "iz", O.akim("B"), {"bosluk": 0.45, "akis": 12.0})
	O.sahne().add_child(iz)
	iz.visible = false
	var h := {"iz": iz, "t": 0.0}
	pr.on_tick = func(p, dt: float) -> void:
		var z = Y.al(h, "iz")
		if z == null:
			return
		var L: float = clampf(p.global_position.distance_to(from) - 0.4, 0.0, 2.4)
		z.global_transform = p.global_transform
		z.global_basis = z.global_basis.orthonormalized() * Basis(Vector3.BACK, roll)
		z.scale = Vector3(1.0, 1.0, maxf(0.01, L))
		z.visible = L > 0.02
		h["t"] += dt
		if h["t"] > 0.1:
			h["t"] = 0.0
			Y.tepki(p.global_position, p.vel, 0.9, 0.2, 1.0)
	pr.tree_exiting.connect(func():
		var z = Y.al(h, "iz")
		if z and z.is_inside_tree():
			O.surec(z, 0.18, func(x: float):
				z.set_instance_shader_parameter("sonum", x / 0.18)))


## Temas: yüzeyde bıçağın eğiminde ince eğik çizik, ortadan uçlara açılır (0.05 sn), 0.55 sn'de söner
static func _kesik(v: Dictionary, p: Vector3, dk: Vector3, roll: float) -> void:
	Sfx.play("whoosh", p, 2.0, 0.4)
	Y.tepki(p, dk, 1.2, 0.35, 1.0)
	if v.is_empty():
		return
	var n := Node3D.new()
	O.sahne().add_child(n)
	n.global_position = p - dk * 0.15
	Y.yonle(n, dk)
	var m := O.mi(v, "kesik", O.akim("B"), {"yuru": 0.0, "akis": 3.0, "bosluk": 0.0})
	m.rotation.z = roll
	n.add_child(m)
	O.surec(n, 0.55, func(x: float):
		m.set_instance_shader_parameter("yuru", minf(2.0, x / 0.05 * 2.0))
		m.scale = Vector3(1.0 + 0.25 * minf(1.0, x / 0.1), 1.0, 1.0)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.25) / 0.3, 0.0, 1.0)))
