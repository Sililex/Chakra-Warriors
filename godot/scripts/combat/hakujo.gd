extends "res://scripts/combat/kuyruk_mod.gd"
const KM := preload("res://scripts/combat/kuyruk_mod.gd")
## Hakujō (ak buhar): beş kuyruklu (Kokuō) modun özgün görünüşü ve buhar basınçlı atılışı. Ak plaka zırh, kahve uçlu boynuz ve kuyruklar.

func _yap() -> void:
	ZAYIF = ["chill", "Buhar dondu!"]
	KOMBO = [["sap", 2], ["kamci", 2], ["sap", 3], ["kamci", 2], ["supur", 5]]
	iz_renk = Color(1.0, 0.82, 0.74)
	var dr := _ortu(5, Vector3(0.085, 0.012, 0.016), Vector3(1.0, 0.42, 0.26), 0.5, Color(1.0, 0.72, 0.58), Color(0.75, 0.88, 0.95), Color(0.45, 0.92, 1.0), 0.24)
	parca(50)
	_kuyruklar([["gobi_kuyruk", parca(52, true)]])
	_basa("gobi_boynuz", parca(51), 0.05)
	_yuzeye(dr)
	_buhar_kur()


var bacalar: Array = []
func _buhar_kur() -> void:   # kuyruk uçlarından ve omuzdan sızan ince buhar
	for i in 3:
		var p := CPUParticles3D.new()
		p.mesh = QuadMesh.new()
		p.mesh.size = Vector2(0.34, 0.34)
		p.material_override = boya("hakujo_buhar")
		p.amount = 12
		p.lifetime = 1.3
		p.local_coords = false
		p.direction = Vector3.UP
		p.spread = 16.0
		p.gravity = Vector3(0, 0.35, 0)
		p.initial_velocity_min = 0.35
		p.initial_velocity_max = 0.8
		p.color_ramp = omur_renk()
		p.scale_amount_curve = buyu()
		p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(p)
		bacalar.append(p)


static func omur_renk() -> Gradient:
	var g := Gradient.new()
	g.offsets = PackedFloat32Array([0.0, 0.15, 1.0])
	g.colors = PackedColorArray([Color(1, 1, 1, 0.0), Color(1, 1, 1, 1.0), Color(1, 1, 1, 0.0)])
	return g


static func buyu() -> Curve:
	var c := Curve.new()
	c.add_point(Vector2(0, 0.25))
	c.add_point(Vector2(1, 1.0))
	return c


static func _parca_is(Y, yer: Dictionary) -> Array:
	var D := yeni()
	var hy: float = yer["Hips"].y
	var ny: float = yer["Neck"].y
	for q in [[0.88, 3, 0.11], [0.66, 4, 0.14], [0.44, 3, 0.11], [0.22, 4, 0.12]]:
		for k in int(q[1]):
			var x: float = (k - (q[1] - 1) / 2.0) * 2.0 * q[2] / (q[1] - 1)
			plak(D, Y, Vector3(x, lerpf(hy, ny, q[0]), 0.02), Vector3(x * 1.5, 0.05, -1), Vector3(0, -1, -0.12), 0.078, 0.066, 0.020, 0.35 + 0.5 * (k % 2), 0.8)
	for u in uzuvlar(yer):
		var y: float = u[0]
		for q in [[0.58, 0.062, 0.066], [0.28, 0.072, 0.080], [0.0, 0.072, 0.078]]:
			plak(D, Y, u[1] + u[2] * q[0], Vector3(y * 0.12, 1, -0.05), u[2], q[1], q[2], 0.030, 0.4 + 0.4 * q[0], 0.8)
		for yo in [Vector3(0, 0.8, -0.6), Vector3(0, 0.35, 0.95)]:
			for k in 3:
				plak(D, Y, u[3] + u[4] * [0.80, 0.48, 0.16][k], yo, u[4], 0.058, 0.044 + 0.006 * k, 0.014, 0.35 + 0.2 * k, 0.7)
		for yo in [Vector3(y * 0.3, 0, 1), Vector3(y, 0, -0.3)]:
			for k in 3:
				plak(D, Y, u[5] + u[6] * [0.14, 0.46, 0.78][k], yo, u[6], 0.078, 0.054 + 0.006 * k, 0.016, 0.35 + 0.2 * k, 0.7)
	return [[D, "50"]]


func _duz_iz(at: Vector3, fin: bool) -> void:
	puf(who, at, 26 if fin else 7, 0.7, 1.2 if fin else 0.7, ileri() * (3.5 if fin else 1.8), 60.0)
	if fin:
		Halka.koy(who, at, ileri(), 1.2)


# ------------------------------------------------------------------ vuruş: basınç birikir, buharla fırlar, uçan tekme
var _yon := Vector3.FORWARD
var _kalan := 0.0

func ger() -> bool:
	T_TUT = 0.42
	return _gerdir([C.t(0.0, 0.35, 0, 4, C.R_GUARD, C.L_GUARD, F.FIGHT), C.t(0.35, 0.85, 14, 30, C.R_BACK, C.L_GROUND, F.SHIFT), C.t(GER_MAX, 1.15, 18, 44, C.R_BACK, C.L_GROUND, F.SHIFT),
		C.t(60.0, 1.15, 18, 44, C.R_BACK, C.L_GROUND, F.SHIFT)], "th_steam", 0.9)


func vur(dmg: float) -> void:
	kurban = rakip(4.0 + 6.0 * guc)
	_yon = ileri()
	var uz := 4.0 + 6.0 * guc
	if kurban != null and is_instance_valid(kurban):
		var v: Vector3 = kurban.global_position - who.global_position
		v.y = 0.0
		if v.length() > 0.2:
			_yon = v.normalized()
		uz = maxf(0.2, v.length() - 1.1)
	T_VUR = clampf(uz / 30.0, 0.10, 0.36)
	_kalan = uz
	if _savur(dmg, [C.t(0.0, 0.9, 10, 34, C.R_BACK, C.L_GROUND, F.SHIFT), C.t(T_VUR * 0.5, 0.15, -10, -8, C.R_BACK, C.L_GUARD, F.HOP), C.t(T_VUR, 0.05, -28, -26, C.R_BACK, C.L_BACK, C.KICK_FRONT_R),
			C.t(T_VUR + 0.24, 0.10, -28, -22, C.R_BACK, C.L_BACK, C.KICK_FRONT_R), C.t(T_VUR + 0.7, 0.35, 0, 4, C.R_GUARD, C.L_GUARD, F.FIGHT)], T_VUR + 0.7):
		who.set("facing", atan2(-_yon.x, -_yon.z))
		Sfx.play("th_steam", who.global_position, 1.3)
		Sfx.play("whoosh", who.global_position, 0.8)
		puf(who, who.global_position - _yon * 0.4 + Vector3.UP * 0.9, 46, 0.9, 1.3, -_yon * 5.0, 34.0)


func _kare(dt: float) -> void:
	var gt := m.global_transform as Transform3D
	for i in bacalar.size():
		var k: int = [0, 2, 4][i]
		bacalar[i].global_position = gt * (kalca + ham4[k][NP - 1]) if (ham4[k] as PackedVector3Array).size() == NP else gt * kalca
		bacalar[i].speed_scale = 1.0 + 1.6 * guc * float(evre == 1)
	if evre in [1, 2, 3]:   # kuyruklar geriye bakan beş boru
		oran4 = 9.0 if evre == 1 else 20.0
		var a := t * (3.0 + 9.0 * guc) if evre == 1 else t * 16.0
		for k in NT:
			var L: Array = []
			for i in 6:
				var s := i / 5.0
				var q := a * 0.0 + k * TAU / 5.0 + s * (2.6 if evre > 1 else 0.6)
				var R := (0.10 + 0.40 * sin(s * PI * 0.8)) * (1.0 if evre == 1 else 0.62)
				L.append(Vector3(cos(q) * R * float(i > 0), sin(q) * R * float(i > 0) + 0.12 * s, -(1.15 if evre == 1 else 1.7) * s) + Vector3(sin(t * 60.0 + k), cos(t * 57.0 + k), 0) * 0.010 * guc * s * float(evre == 1))
			hedef4.append(egri(L))
	if evre == 2:   # gerçekten yol alır; duvarda durur
		var on = Combat.nearest_enemy(who, 1.5, _yon, 0.5) if et > 0.03 else null   # yolda rakibe değince durur, içinden geçmez
		if on != null:
			_kalan = 0.0
		var ad := minf(30.0 * dt, _kalan)
		_kalan -= ad
		if who is CharacterBody3D:
			who.velocity = Vector3.ZERO
		var c = who.move_and_collide(_yon * ad + Vector3.UP * 0.02)
		if on != null and et < T_VUR and et > 0.06:
			et = T_VUR
		var y := Game.ground_height(who.global_position.x, who.global_position.z)
		if who.global_position.y < y:
			who.global_position.y = y
		if randf() < dt * 60.0:
			puf(who, who.global_position + Vector3.UP * 0.8, 5, 0.8, 1.0, -_yon * 1.5, 60.0)
		if c != null and et < T_VUR and et > 0.06:
			et = T_VUR


func _carp() -> void:
	var at := who.global_position + _yon * 1.2 + Vector3.UP * 0.95
	var L := vurus(at, 1.35 + 0.5 * guc, {"knock": 13.0 + 11.0 * guc, "launch": 3.0 + 2.0 * guc, "element": "futton", "dir": _yon, "hitstop": 0.09})
	durum(L, "burn", 1.5)
	Halka.koy(who, at, _yon, 1.6 + 1.1 * guc)
	puf(who, at, int(50 + 50 * guc), 1.4, 2.0, _yon * 5.0, 70.0)
	Sfx.play("hit_heavy", at, 0.85)
	Sfx.play("th_steam", at, 0.7)
	sars(0.35 + 0.35 * guc)
	if catlak < 0.5:
		Buhar.new().koy(who, yere(at + _yon * 1.6), 2.0 + 1.2 * guc, hasar * 0.06, 6.0 + 4.0 * guc)


## Buhar yumakları (geçici)
static func puf(kim: Node3D, at: Vector3, n: int, sn: float, boy: float, hz: Vector3, ac: float) -> void:
	var q := QuadMesh.new()
	q.size = Vector2.ONE * boy
	var p := sac(kim, at, q, boya("hakujo_buhar"), n, sn, Vector2(0.3, 1.0) * hz.length(), ac, Vector3(0, 0.6, 0), Vector2(0.6, 1.2))
	p.direction = hz.normalized()
	p.explosiveness = 0.85
	p.damping_min = 2.0
	p.damping_max = 4.0
	p.color_ramp = omur_renk()
	p.scale_amount_curve = buyu()
	p.particle_flag_align_y = false


## Tekmenin önünde açılan basınç halkası
class Halka extends MeshInstance3D:
	var t := 0.0
	var r := 2.0
	static func koy(kim: Node3D, at: Vector3, yon: Vector3, yari: float) -> void:
		var h := Halka.new()
		var tm := TorusMesh.new()
		tm.inner_radius = 0.86
		tm.outer_radius = 1.0
		tm.rings = 64
		tm.ring_segments = 8
		h.mesh = tm
		h.r = yari
		h.material_override = KM.boya("hakujo_halka")
		h.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		kim.get_parent().add_child(h)
		var e := yon.cross(Vector3.UP).normalized()
		h.global_transform = Transform3D(Basis(e, yon, e.cross(yon)), at)
		h.scale = Vector3.ONE * 0.2
	func _process(dt: float) -> void:
		t += dt
		var u := t / 0.42
		scale = Vector3(1, 0.5, 1) * r * (0.2 + 1.0 - exp(-4.5 * u))
		material_override.set_shader_parameter("sol", clampf(1.0 - u, 0.0, 1.0))
		if u >= 1.0:
			queue_free()


## Kaynar buhar bulutu: haşlar, göz gözü görmez; rüzgâr dağıtır, soğuk suya çevirir (herkesi ıslatır)
class Buhar extends Yer:
	var p: CPUParticles3D
	func _kur() -> void:
		ara = 900
		var q := QuadMesh.new()
		q.size = Vector2(2.4, 2.4)
		p = CPUParticles3D.new()
		p.mesh = q
		p.material_override = KM.boya("hakujo_buhar")
		p.amount = 34
		p.lifetime = 2.6
		p.preprocess = 0.6
		p.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
		p.emission_box_extents = Vector3(r * 0.7, 0.5, r * 0.7)
		p.position.y = 0.9
		p.direction = Vector3.UP
		p.spread = 80.0
		p.gravity = Vector3(0, 0.12, 0)
		p.initial_velocity_max = 0.5
		p.color_ramp = LazyFx.g("Hakujo").omur_renk()
		p.scale_amount_curve = LazyFx.g("Hakujo").buyu()
		p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(p)
	func _yukseklik() -> float: return 2.4
	func _her(_dt: float) -> void:
		if omur < 2.4:
			p.emitting = false
	func _dokun(f) -> void:
		if dost(f) or omur < 1.2:
			return
		yak(f, "futton")
		KM.kor_et(f, 0.9)
	func _el(e: String, _h: float, _i: Dictionary) -> void:
		if e == "fuuton":
			omur = minf(omur, 0.7)
			p.emitting = false
		elif e in ["hyoton", "suiton"] and omur > 1.0:
			omur = 0.9
			p.emitting = false
			for f in get_tree().get_nodes_in_group("fighters"):
				if is_instance_valid(f) and f.global_position.distance_to(global_position) < r:
					f.apply_status("wet", 5.0)
