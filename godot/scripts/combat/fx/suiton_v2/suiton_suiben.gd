extends RefCounted
## Suiton: Suiben v2 (Suiton rehberi kart 060): elden tek yayla uzayan ince su kırbacı.
## Oynanış eskisiyle birebir (suiton_g4.suiben): hedef 9 m, yön hedefe; meşguliyet 0.7; 0.2 sn'de yapanın önünde 7 m, ±90°, 2.5 m yükseklik
## bölge vuruşu hasar 0.9 (itme 9, ağır, suiton, kanama 1); şaklama 0.33 sn'de hedefin üstünde (yoksa 7 m, 2-7 m arası).
## Görsel: plan/blender/suiton/v2/suiton_suiben.py → data/fx_suiton_suiben.bin. Kırbaç her kare kökten uca yürüyen eğriye dizilen
## 14 parça + sivri uçtan kurulur: önce yukarı-geri kalkar, dalga kökten uca yürüyerek öne savrulur, uç şaklama noktasında ışınsal su
## dikenleri ve küçük taçla çatlar, sonra kırbaç gevşeyip ele geri çekilir. Bağ / elektrik yok.

const ID := "suiton_suiben"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const NP := 14


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var tt = pj.tg(c, t, 9.0)
	var d = pj._face(c, tt)
	pj.busy(c, 0.7)
	var f := _duz(d)
	var dist := clampf(Vector3(tt.global_position - c.global_position).length() if tt else 7.0, 2.0, 7.0)
	var h := {"c": c}   # sonra çalışan lambdalar düğüm yakalamasın
	_kirbac(pj, v, h, f, dist)
	pj.after(0.33, func():
		var cc = h["c"]
		if not is_instance_valid(cc):
			return
		_sak(v, cc.global_position + Vector3.UP * 1.2 + f * dist, f))
	pj.after(0.2, func():
		var cc = h["c"]
		if not is_instance_valid(cc):
			return
		Combat.hit_zone(cc, cc.global_position, d, 7.0, 90.0, 2.5, pj.inf(cc, "suiton_suiben", 0.9, {"knock": 9.0, "kind": "heavy", "element": "suiton", "bleed": 1.0})))
	Sfx.play("whoosh", c.global_position, 1.2)


static func _duz(v: Vector3) -> Vector3:
	v.y = 0.0
	return v.normalized() if v.length() > 0.01 else Vector3.FORWARD


static func _kirbac(pj, v: Dictionary, h: Dictionary, f: Vector3, dist: float) -> void:
	var c0 = h["c"]
	if O.kamera_uzak(c0.global_position) > 70.0:
		return
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	var J := O.su("J")
	var P: Array = []
	for i in NP:
		var m := O.mi(v, "parca", J, {"dalga": 0.0, "akis": 3.0, "sonum": 0.0})
		kok.add_child(m)
		P.append(m)
	var uc := O.mi(v, "uc", J, {"dalga": 0.0, "akis": 3.0, "sonum": 0.0})
	kok.add_child(uc)
	O.surec(kok, 0.62, func(x: float):
		var cc = h["c"]
		if not is_instance_valid(cc):
			kok.visible = false
			return
		var el: Vector3 = pj.hand_pos(cc, true)
		var hedef: Vector3 = cc.global_position + Vector3.UP * 1.2 + f * dist
		var L := (hedef - el).length() + 0.15
		var uza := clampf(x / 0.3, 0.0, 1.0)
		var geri := clampf((x - 0.36) / 0.26, 0.0, 1.0)
		var boy := L * (0.35 + 0.65 * (1.0 - pow(1.0 - uza, 2.0))) * (1.0 - 0.85 * geri * geri)
		var yon := (hedef - el).normalized()
		var yan := yon.cross(Vector3.UP).normalized()
		if yan.length() < 0.1:
			yan = f.cross(Vector3.UP).normalized()
		var ust := yan.cross(yon).normalized()
		var pts: Array = []
		for i in NP + 2:
			var s := float(i) / float(NP + 1)
			# dalga kökten uca yürür: uç daha geç iner (açı yukarı-geriden ileriye)
			var gx := clampf((x - 0.1 * s) / 0.3, 0.0, 1.0)
			gx = gx * gx * (3.0 - 2.0 * gx)
			var th := lerpf(deg_to_rad(115.0), 0.0, gx) + deg_to_rad(18.0) * geri * s
			var dalga := 0.12 * sin(s * 7.0 - x * 30.0) * (1.0 - gx * 0.7) * s
			pts.append(el + (yon * cos(th) + ust * sin(th)) * boy * s + yan * dalga - Vector3.UP * 0.4 * geri * s * s)
		var sn := clampf((x - 0.5) / 0.12, 0.0, 1.0)
		for i in NP:
			var a: Vector3 = pts[i]
			var b: Vector3 = pts[i + 1]
			var m: MeshInstance3D = P[i]
			var r := lerpf(0.075, 0.03, float(i) / NP)
			_diz(m, a, b, r)
			m.set_instance_shader_parameter("sonum", sn)
		_diz(uc, pts[NP], pts[NP + 1] + (pts[NP + 1] - pts[NP]) * 0.6, 0.03 / 1.0)
		uc.set_instance_shader_parameter("sonum", sn))


## Parçayı a → b arasına diz: yerel -Z eksen boyu, X/Y yarıçap
static func _diz(m: Node3D, a: Vector3, b: Vector3, r: float) -> void:
	var dv := b - a
	var l := dv.length()
	if l < 0.001:
		m.visible = false
		return
	m.visible = true
	var up := Vector3.UP if absf(dv.normalized().y) < 0.95 else Vector3.RIGHT
	m.global_transform = Transform3D(Basis.looking_at(dv / l, up) * Basis.from_scale(Vector3(r, r, l * 0.9)), a)


static func _sak(v: Dictionary, p: Vector3, f: Vector3) -> void:
	var uzak := O.kamera_uzak(p)
	if uzak > 70.0:
		return
	var s := O.mi(v, "sak", O.su("J"), {"dalga": 0.0, "akis": 2.0, "kopuk": 1.0})
	O.sahne().add_child(s)
	s.global_position = p
	s.look_at(p + f, Vector3.UP)
	s.rotate_object_local(Vector3.FORWARD, randf() * TAU)
	O.surec(s, 0.32, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.08, 0.0, 1.0), 3.0)
		s.scale = Vector3.ONE * (0.3 + 1.2 * u)
		s.set_instance_shader_parameter("sonum", clampf((x - 0.1) / 0.22, 0.0, 1.0)))
	if uzak < 35.0:
		var dm := O.damla(14, 0.2, Vector3.UP, 80.0, 2.0, 5.0, ["E1FFFF", "40C5DE"])
		O.sahne().add_child(dm)
		dm.global_position = p
		dm.get_tree().create_timer(1.0).timeout.connect(dm.queue_free)
	Sfx.play("water", p, 1.7, 0.5)
