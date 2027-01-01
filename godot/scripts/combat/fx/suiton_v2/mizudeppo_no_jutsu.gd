extends RefCounted
## 090 Mizudeppō no Jutsu v2 (Suiton rehberi): sıkıştırılmış tek su çekirdeği ve ani geri tepme (water_gun / Nichō'dan ayrı).
## Oynanış eskisiyle birebir (suiton_g3.mizudeppo): meşguliyet 0.4, menzil 24; elden güdümlü tek mermi (hız 40, ömür 1.0, yarıçap 0.5,
## dönüş 2.0, hasar 1.0, itme 4, ağır). Görsel: plan/blender/suiton/v2/mizudeppo_no_jutsu.py → data/fx_mizudeppo_no_jutsu.bin.
## Küçük kama neredeyse izsiz hızlanır (yalnız kısa ince iz), kaynakta kısa kesik buğu kalır; hedefte küçük ileri yelpaze ve ince
## dairesel basınç izi; yere yakınsa kısa ıslak leke.

const ID := "mizudeppo_no_jutsu"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const AW := preload("res://scripts/combat/fx/suiton_v2/s081_awa.gd")
const J := "J"


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 0.4)
	var tt = pj.tg(c, t, 24.0)
	var from = pj.hand_pos(c, true)
	var dir = pj.aim_at(c, tt, from)
	_bugu(v, from, dir)
	var head := Node3D.new()
	var km := O.mi(v, "kama", O.su(J, 0.55), {"dalga": 0.006, "akis": 5.0})
	head.add_child(km)
	var iz := O.mi(v, "iz", O.su(J, 0.55), {"dalga": 0.004, "akis": 6.0, "salinim": 0.01})
	head.add_child(iz)
	iz.scale = Vector3(1, 1, 0.05)
	var info = pj.inf(c, "mizudeppo_no_jutsu", 1.0, {"knock": 4.0, "kind": "heavy", "element": "suiton"})
	var pr = pj.shot(c, from, dir, 40.0, head, info, tt, false, 1.0, func(p, _h):
		_vur(pj, v, p, dir))
	pr.radius = maxf(0.5, 0.2)
	pr.homing_turn = 2.0
	var yas := [0.0]
	pr.on_tick = func(_p, dt: float) -> void:
		yas[0] += dt
		# iz ilk 0.08 sn'de uzar, sonra kısa kalır; kama hafifçe titrer
		iz.scale = Vector3(1, 1, minf(1.0, 0.05 + yas[0] * 12.0))
		km.scale = Vector3(1.0 + 0.06 * sin(yas[0] * 60.0), 1.0 - 0.06 * sin(yas[0] * 60.0), 1.0)
	Sfx.play("water", c.global_position, 1.8)
	Sfx.play("whoosh", from, 1.9, 0.35)


## Kaynakta kısa buğu: 0.35 sn kabarır, yavaşça geriye kayarak söner
static func _bugu(v: Dictionary, from: Vector3, dir: Vector3) -> void:
	if O.kamera_uzak(from) > 30.0:
		return
	var b := O.mi(v, "bugu", O.su(["425F73", "8BAFBF", "D9ECEE"], 0.95), {"dalga": 0.01, "akis": 0.5})
	O.sahne().add_child(b)
	b.global_position = from
	if dir.length() > 0.01:
		b.look_at(from + dir, Vector3.UP if absf(dir.normalized().y) < 0.95 else Vector3.RIGHT)
	O.surec(b, 0.45, func(x: float):
		b.scale = Vector3.ONE * (0.5 + 0.9 * clampf(x / 0.2, 0.0, 1.0))
		b.global_position = from - dir * 0.15 * x + Vector3.UP * 0.1 * x
		b.set_instance_shader_parameter("sonum", clampf((x - 0.15) / 0.3, 0.0, 1.0)))


## Hedefte: küçük ileri yelpaze (0.04 sn açılır) + ince dairesel basınç izi; yere yakınsa ıslak leke
static func _vur(pj, v: Dictionary, p: Vector3, dir: Vector3) -> void:
	var uzak := O.kamera_uzak(p)
	var g: Vector3 = pj.gp(p)
	var yerde := p.y - g.y < 1.4
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = p
	var fd := Vector3(dir.x, 0.0, dir.z)
	fd = fd.normalized() if fd.length() > 0.05 else Vector3.FORWARD
	kok.rotation.y = atan2(-fd.x, -fd.z)
	var y := O.mi(v, "yelpaze", O.su(J, 0.55), {"dalga": 0.01, "salinim": 0.02, "akis": 3.0})
	kok.add_child(y)
	var hk := Node3D.new()
	O.sahne().add_child(hk)
	var h := O.mi(v, "halka", O.su(J, 0.55), {"dalga": 0.0, "akis": 4.0})
	hk.add_child(h)
	if yerde:
		hk.global_position = g + Vector3.UP * 0.04
	else:
		hk.global_position = p
		var n := -dir.normalized() if dir.length() > 0.01 else Vector3.BACK
		var yan := n.cross(Vector3.UP if absf(n.y) < 0.9 else Vector3.RIGHT).normalized()
		hk.global_basis = Basis(yan, n, yan.cross(n))
	O.surec(kok, 0.4, func(x: float):
		var b := 1.0 - pow(1.0 - clampf(x / 0.06, 0.0, 1.0), 3.0)
		y.scale = Vector3.ONE * (0.3 + 0.8 * b)
		y.set_instance_shader_parameter("sonum", clampf((x - 0.08) / 0.3, 0.0, 1.0)))
	O.surec(hk, 0.35, func(x: float):
		var b := 1.0 - pow(1.0 - clampf(x / 0.3, 0.0, 1.0), 2.0)
		h.scale = Vector3.ONE * (0.15 + 0.85 * b)
		h.set_instance_shader_parameter("sonum", clampf((x - 0.15) / 0.2, 0.0, 1.0)))
	if uzak < 30.0:
		var d := O.damla(8, 0.1, -dir + Vector3.UP * 0.8, 60.0, 3.0, 7.0, ["E1FFFF", "40C5DE"])
		O.sahne().add_child(d)
		d.global_position = p
		d.get_tree().create_timer(0.8).timeout.connect(d.queue_free)
	if yerde:
		AW.islat(g, 0.8, 4.0)
	Sfx.play("water", p, 2.2, 0.5)
