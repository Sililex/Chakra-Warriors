extends "res://scripts/combat/kuyruk_mod.gd"
const KM := preload("res://scripts/combat/kuyruk_mod.gd")
## Enkō (alev maymunu): dört kuyruklu (Son Gokū) modun özgün görünüşü ve lav vuruşu. Kor uçlu kızıl yele, kemik taç, dikenli dört kuyruk.

func _yap() -> void:
	KOMBO = [["kamci", 1], ["kamci", 2], ["cekic", 2], ["yukari", 2], ["cekic", 4]]
	iz_renk = Color(1.0, 0.36, 0.06)
	var dr := _ortu(4, Vector3(0.075, 0.006, 0.004), Vector3(1.0, 0.16, 0.02), 1.0, Color(1.0, 0.40, 0.08), Color(1.0, 0.12, 0.01), Color(1.0, 0.62, 0.10))
	parca(41)
	_kuyruklar([["son_kuyruk_yele", parca(41, true)], ["son_kuyruk_govde", parca(40, true)], ["son_kuyruk_diken", parca(42, true)]])
	_basa("son_tac", parca(42))
	_yuzeye(dr)


static func _parca_is(Y, yer: Dictionary) -> Array:
	var D := yeni()
	var r: RandomNumberGenerator = Y.r
	var hy: float = yer["Hips"].y
	var ny: float = yer["Neck"].y
	var ek := func(kac: int, ara: float, sart: Callable, yon: Callable, uz: float, kalk: float, isi_: float, kiv: Vector3) -> void:
		for i in Y.sec(kac, ara, sart):
			var n: Vector3 = Y.N[i]
			var d: Vector3 = yon.call(Y.V[i])
			d = (d - n * d.dot(n)).normalized() + n * kalk * r.randf_range(0.7, 1.3) + Vector3(r.randfn(0, 0.14), r.randfn(0, 0.14), r.randfn(0, 0.14))
			tutam(D, Y, i, d, kiv + n * 0.1, uz * r.randf_range(0.65, 1.3), 0.014 * r.randf_range(0.75, 1.25), isi_ * r.randf_range(0.5, 1.0), r.randf(), 4, 3, 0.45)
	ek.call(230, 0.020, func(i): return Y.bolge[i] == 1 and Y.N[i].z < -0.15 and Y.V[i].y > lerpf(hy, ny, 0.25), func(_p): return Vector3(0, -1, -0.10), 0.150, 0.55, 0.9, Vector3(0, 0.30, -0.10))
	ek.call(170, 0.018, func(i): return Y.bolge[i] == 1 and Y.V[i].y > ny - 0.10 and Y.N[i].z < 0.35 and absf(Y.V[i].x) > 0.05, func(p): return Vector3(signf(p.x) * 0.9, 0.15, -0.55), 0.175, 0.75, 1.0, Vector3(0, 0.42, -0.12))
	ek.call(150, 0.020, func(i): return Y.bolge[i] == 4, func(p): return Vector3(signf(p.x), 0, -0.25), 0.085, 0.45, 1.0, Vector3(0, 0.10, -0.06))
	ek.call(90, 0.022, func(i): return Y.bolge[i] == 3, func(p): return Vector3(signf(p.x), 0, -0.1), 0.075, 0.35, 0.7, Vector3(0, 0.05, 0))
	ek.call(150, 0.022, func(i): return Y.bolge[i] == 5, func(_p): return Vector3(0, -1, -0.22), 0.090, 0.42, 0.95, Vector3(0, 0.12, -0.08))
	ek.call(110, 0.022, func(i): return Y.bolge[i] == 2 and absf(Y.V[i].y - hy - 0.02) < 0.06, func(_p): return Vector3(0, -1, -0.05), 0.115, 0.30, 0.8, Vector3(0, 0.06, -0.04))
	return [[D, "41"]]


func _duz_iz(at: Vector3, fin: bool) -> void:
	sac(who, at, damla_orgu(0.035), lav_boya(2), 26 if fin else 9, 0.7, Vector2(1.5, 5.5 if fin else 3.5), 75.0, Vector3(0, -11.0, 0), Vector2(0.5, 1.4))
	if fin:
		Catlak.koy(who, who.global_position + ileri() * 0.5, who.global_position + ileri() * 3.0)


# ------------------------------------------------------------------ vuruş: kuyruklar toprağa dalar, lav hedefin altından fışkırır
func ger() -> bool:
	T_VUR = 0.30
	T_TUT = 0.95
	return _gerdir([C.t(0.0, 0.35, 0, 4, C.R_GUARD, C.L_GUARD, F.FIGHT), C.t(0.30, 0.75, 0, 14, C.R_SPREAD, C.L_SPREAD, F.LOW), C.t(GER_MAX, 0.95, 0, -14, C.R_HIGH, C.L_HIGH, F.LOW),
		C.t(60.0, 0.95, 0, -14, C.R_HIGH, C.L_HIGH, F.LOW)], "th_lava", 0.8)


func vur(dmg: float) -> void:
	if _savur(dmg, [C.t(0.0, 0.8, 0, -16, C.R_HIGH, C.L_HIGH, F.LOW), C.t(0.12, 0.2, 0, -6, C.R_SKY, C.L_SKY, F.HOP), C.t(0.30, 1.25, 0, 50, C.R_GROUND, C.L_GROUND, F.LOW),
			C.t(1.0, 1.2, 0, 46, C.R_GROUND, C.L_GROUND, F.LOW), C.t(1.5, 0.35, 0, 4, C.R_GUARD, C.L_GUARD, F.FIGHT)], 1.5):
		kurban = rakip(5.0 + 5.0 * guc)
		Sfx.play("swing_heavy", who.global_position, 0.6)


func _kare(_dt: float) -> void:
	if evre == 1:
		gerili(1.25, 0.85, 0.2)
	elif evre in [2, 3]:
		oran4 = 24.0
		for k in NT:
			var x := [-0.75, -0.28, 0.28, 0.75][k] as float
			hedef4.append(kol(k, Vector3(x, -1.25, 0.72 - absf(x) * 0.3), 1.05, 0.7))


func _carp() -> void:
	var at: Vector3 = yere(kurban.global_position) if kurban != null and is_instance_valid(kurban) else one(3.2 + 2.0 * guc)
	var g := guc
	Sfx.play("earth", who.global_position, 0.8)
	sars(0.25)
	Catlak.koy(who, who.global_position, at)
	sonra(0.24, func():
		var r := 1.2 + 0.8 * g
		var L := vurus(at + Vector3.UP * 0.9, r, {"dmg": hasar * 0.85, "knock": 3.0, "launch": 8.0 + 5.0 * g, "element": "youton", "melee": false})
		durum(L, "burn", 3.0 + 2.0 * g)
		Sutun.koy(who, at, r, 2.6 + 2.4 * g)
		Sfx.play("th_lava", at, 0.7)
		Sfx.play("boom", at, 0.75, 0.7)
		sars(0.4 + 0.3 * g)
		if catlak < 0.5:
			Lav.new().koy(who, at, r * 1.25, hasar * 0.10, 22.0 + 16.0 * g))


static func lav_boya(tur: int) -> ShaderMaterial:
	var s := boya("enko_lav")
	s.set_shader_parameter("tur", tur)
	return s


## Toprağın altından hedefe koşan kor çatlak (geçici)
class Catlak extends Node3D:
	var t := 0.0
	var mat: ShaderMaterial
	static func koy(kim: Node3D, a: Vector3, b: Vector3) -> void:
		var d := Catlak.new()
		kim.get_parent().add_child(d)
		d.global_position = a
		d.mat = LazyFx.g("Enko").lav_boya(3)
		var s := SurfaceTool.new()
		s.begin(Mesh.PRIMITIVE_TRIANGLES)
		var v := b - a
		v.y = 0.0
		var e := v.cross(Vector3.UP).normalized()
		for i in 25:
			var u := i / 24.0
			var p := v * u + e * (sin(u * 13.0) * 0.16 + sin(u * 31.0) * 0.07) * sin(u * PI)
			var y := clampf(Game.ground_height(a.x + p.x, a.z + p.z) - a.y, -2.0, 2.0) + 0.035
			for w in [-1.0, 1.0]:
				s.set_uv(Vector2(u, w))
				s.set_normal(Vector3.UP)
				s.add_vertex(Vector3(p.x, y, p.z) + e * w * 0.30)
		for i in 24:
			for k in [0, 1, 2, 1, 3, 2]:
				s.add_index(i * 2 + k)
		KM.orgu_ekle(d, s.commit(), d.mat)
	func _process(dt: float) -> void:
		t += dt
		mat.set_shader_parameter("u", t)
		if t > 3.0:
			queue_free()


## Lav sütunu: yerden fışkırır, tepesinde ağırlaşıp geri düşer; kaya parçaları savrulur
class Sutun extends Node3D:
	static var tas: ArrayMesh
	var t := 0.0
	var mat: ShaderMaterial
	var isi_: OmniLight3D
	static func koy(kim: Node3D, at: Vector3, r: float, h: float) -> void:
		var d := Sutun.new()
		kim.get_parent().add_child(d)
		d.global_position = at
		d.mat = LazyFx.g("Enko").lav_boya(0)
		d.mat.set_shader_parameter("boy", h)
		d.mat.set_shader_parameter("yari", r)
		var c := CylinderMesh.new()
		c.top_radius = 1.0
		c.bottom_radius = 1.0
		c.height = 1.0
		c.cap_bottom = false
		c.radial_segments = 40
		c.rings = 40
		KM.orgu_ekle(d, c, d.mat, 8.0)
		d.isi_ = OmniLight3D.new()
		d.isi_.light_color = Color(1.0, 0.42, 0.10)
		d.isi_.omni_range = 9.0
		d.isi_.position.y = 1.6
		d.add_child(d.isi_)
		if tas == null:
			var D := KM.yeni()
			var G: Array = []
			var K: Array = []
			for j in 6:
				var p := PackedVector3Array()
				var q := PackedColorArray()
				for i in 7:
					var a := i * TAU / 7.0
					var g := sin(j / 5.0 * PI) * 0.09 * (1.0 + 0.35 * sin(a * 3.0 + j * 2.0))
					p.append(Vector3(cos(a) * g, (j / 5.0 - 0.5) * 0.18, sin(a) * g))
					q.append(Color(j / 5.0, 0, 0))
				G.append(p)
				K.append(q)
			KM.izgara(D, null, G, K, PackedInt32Array([0, 0, 0, 0, 0, 0]), true)
			tas = KM._orgu4(D)
		KM.sac(kim, at + Vector3.UP * 0.5, tas, LazyFx.g("Enko").lav_boya(2), 34, 1.5, Vector2(5.0, 6.0 + h * 1.4), 34.0, Vector3(0, -13.0, 0), Vector2(0.5, 1.7))
	func _process(dt: float) -> void:
		t += dt
		mat.set_shader_parameter("u", t)
		isi_.light_energy = 5.0 * exp(-t * 2.2)
		if t > 1.25:
			queue_free()


## Yerde lav: basanı yakar, sahibi yanmaz; kendi kendine soğur, su / yağmur taşa çevirir (taş basılabilir, yakmaz)
class Lav extends Yer:
	var mat: ShaderMaterial
	var l: OmniLight3D
	var soguk := 0.0
	var sondu := false
	func _kur() -> void:
		mat = LazyFx.g("Enko").lav_boya(1)
		teker(r * 1.15, mat)
		l = isik(Color(1.0, 0.36, 0.06), r * 3.0)
	func _tuketim() -> float: return 1.0 if not sondu else 0.6
	func _her(dt: float) -> void:
		if yagmur():
			soguk = minf(1.0, soguk + dt * 0.08)
		soguk = maxf(soguk, clampf(1.0 - omur / (ilk * 0.45), 0.0, 1.0)) if not sondu else minf(1.0, soguk + dt * 1.5)
		mat.set_shader_parameter("u", t)
		mat.set_shader_parameter("soguk", soguk)
		l.light_energy = 1.6 * (1.0 - soguk)
	func _dokun(f) -> void:
		if f != sahip and soguk < 0.7:
			yak(f, "youton")
			f.apply_status("burn", 2.0)
	func _el(e: String, _h: float, _i: Dictionary) -> void:
		if e in ["suiton", "hyoton"] and not sondu:
			sondu = true
			omur = minf(omur, 20.0)
			Sfx.play("th_steam", global_position, 0.9)
