extends "res://scripts/combat/kuyruk_mod.gd"
const KM := preload("res://scripts/combat/kuyruk_mod.gd")
## Shabon (sabun köpüğü): altı kuyruklu (Saiken) modun özgün görünüşü ve köpük hapsi. Damlayan eflatun sümük, saplı duyarga, sedef köpük.

func _yap() -> void:
	KOMBO = [["sap", 2], ["kamci", 2], ["kamci", 2], ["cekic", 3], ["supur", 6]]
	iz_renk = Color(0.66, 0.60, 1.0)
	ZAYIF = ["burn", "Sümük kurudu!"]
	var dr := _ortu(6, Vector3(0.20, 0.17, 0.34), Vector3(0.62, 0.55, 1.0), 0.9, Color(0.62, 0.55, 1.0), Color(0.40, 0.75, 0.95), Color(0.55, 1.0, 0.85), 0.22)
	parca(60)
	_kuyruklar([["rokubi_kuyruk", parca(60, true)]])
	_basa("rokubi_duyarga", pmat["60"])
	_yuzeye(dr)


static func _parca_is(Y, yer: Dictionary) -> Array:   # örtünün alt kenarlarından sarkan damlalar
	var D := yeni()
	var r: RandomNumberGenerator = Y.r
	var hy: float = yer["Hips"].y
	for i in Y.sec(120, 0.032, func(i): return (Y.bolge[i] in [3, 4] and Y.N[i].y < -0.35) or (Y.bolge[i] == 2 and Y.V[i].y < hy + 0.06) or (Y.bolge[i] == 5 and r.randf() < 0.35)):
		var p: Vector3 = Y.V[i] + Y.N[i] * 0.010
		var g := r.randf_range(0.007, 0.015)
		var uz := r.randf_range(0.03, 0.13)
		var G: Array = []
		var K: Array = []
		var B := PackedInt32Array()
		for j in 9:
			var q := j / 8.0
			var w := g * (0.45 * pow(1.0 - q, 1.2) + 0.20 + (1.0 * sqrt(maxf(0.0, 1.0 - pow((q - 0.80) / 0.21, 2.0))) if q > 0.59 else 0.0)) * (1.0 - pow(q, 14.0)) + 0.0003
			var s := PackedVector3Array()
			var c := PackedColorArray()
			for a in 7:
				s.append(p + Vector3(cos(a * TAU / 7.0) * w, -q * (uz + 2.0 * g), sin(a * TAU / 7.0) * w))
				c.append(Color(q, 0, 0.8))
			G.append(s)
			K.append(c)
			B.append(i)
		izgara(D, Y, G, K, B, true)
	return [[D, "60"]]


func _duz_iz(at: Vector3, fin: bool) -> void:
	var am := boya("shabon_asit")
	am.set_shader_parameter("damla", true)
	sac(who, at, damla_orgu(0.03), am, 40 if fin else 13, 0.7, Vector2(1.0, 5.0 if fin else 3.2), 120.0, Vector3(0, -10.0, 0), Vector2(0.5, 1.5))


# ------------------------------------------------------------------ vuruş: köpük hapsi
var kopuk: MeshInstance3D

func ger() -> bool:
	T_VUR = 0.22
	T_TUT = 0.45
	if not _gerdir([C.t(0.0, 0.35, 0, 4, C.R_GUARD, C.L_GUARD, F.FIGHT), C.t(0.30, 0.40, 10, -6, C.R_MOUTH, C.L_HIP, F.SHIFT), C.t(GER_MAX, 0.50, 16, -14, C.R_MOUTH, C.L_HIP, F.SHIFT),
			C.t(60.0, 0.50, 16, -14, C.R_MOUTH, C.L_HIP, F.SHIFT)], "water", 1.4):
		return false
	var s := SphereMesh.new()
	s.radius = 1.0
	s.height = 2.0
	s.radial_segments = 48
	s.rings = 24
	kopuk = orgu_ekle(self, s, boya("shabon_kopuk"))
	return true


func vur(dmg: float) -> void:
	if _savur(dmg, [C.t(0.0, 0.50, 16, -14, C.R_MOUTH, C.L_HIP, F.SHIFT), C.t(0.10, 0.45, 18, -6, C.R_COCK, C.L_COCK, F.SHIFT), C.t(0.22, 0.60, -8, 20, C.R_PALM, C.L_PALM, F.STEPIN),
			C.t(0.60, 0.58, -8, 16, C.R_PALM, C.L_PALM, F.STEPIN), C.t(0.95, 0.35, 0, 4, C.R_GUARD, C.L_GUARD, F.FIGHT)], 0.95):
		kurban = rakip(7.0 + 6.0 * guc)
		Sfx.play("whoosh", who.global_position, 1.3, 0.7)


func birak() -> void:
	super.birak()
	_sil()


func _sil() -> void:
	if kopuk != null and is_instance_valid(kopuk):
		kopuk.queue_free()
	kopuk = null


func _yari() -> float:
	return 0.30 + 0.55 * guc


func _kare(_dt: float) -> void:
	if evre in [1, 2, 3]:   # altı kuyruk köpüğün çevresinde toplanır
		oran4 = 7.0 if evre == 1 else 18.0
		var one_ := 0.95 if evre == 1 else 1.45
		for k in NT:
			var a := k * TAU / 6.0 + t * 0.7
			var R := (_yari() + 0.10) * (1.0 if evre == 1 else 0.7)
			hedef4.append(kol(k, Vector3(cos(a) * R, 0.42 + sin(a) * R, one_), 1.05, 0.85))
	if kopuk != null and is_instance_valid(kopuk):
		var r := _yari() * (0.25 + 0.75 * minf(1.0, et * 2.0) if evre == 1 else 1.0)
		var q := kalca + Vector3(0, 0.42, -0.95 - 0.5 * float(evre == 2) * et / T_VUR) * _boyk()
		kopuk.transform = Transform3D(Basis.from_scale(Vector3(1.0 + 0.05 * sin(t * 7.0), 1.0 + 0.05 * cos(t * 7.0), 1.0) * r), q)


func _carp() -> void:
	var at: Vector3 = m.global_transform * (kalca + Vector3(0, 0.42, -1.45) * _boyk())
	var yon := ileri()
	if kurban != null and is_instance_valid(kurban):
		yon = (kurban.global_position + Vector3.UP * minf(1.0, Combat.body_height(kurban) * 0.5) - at).normalized()
	Kopuk.koy(self, at, yon, _yari())
	_sil()
	Sfx.play("pop", at, 0.6)


## Uçan köpük: değdiğini içine alır, kaldırır, patlayınca asit saçar. Dev gövdeyi alamaz (değince patlar); keskin / ateşli darbe erken patlatır.
class Kopuk extends Node3D:
	var sahip: Node3D
	var v := Vector3.ZERO
	var r := 0.6
	var dmg := 10.0
	var g := 0.0
	var t := 0.0
	var yol_ := 0.0
	var ic = null
	var kal := 0.0
	var mi: MeshInstance3D
	var asitli := true
	static func koy(k, at: Vector3, yon: Vector3, yari: float) -> void:
		var d := Kopuk.new()
		d.sahip = k.who
		d.g = k.guc
		d.dmg = k.hasar
		d.asitli = k.catlak < 0.5
		d.v = yon * (13.0 + 5.0 * d.g)
		d.r = yari
		k.who.get_parent().add_child(d)
		d.global_position = at
		var s := SphereMesh.new()
		s.radius = 1.0
		s.height = 2.0
		s.radial_segments = 56
		s.rings = 28
		d.mi = KM.orgu_ekle(d, s, KM.boya("shabon_kopuk"))
		d.mi.scale = Vector3.ONE * yari
	func _physics_process(dt: float) -> void:
		t += dt
		if not is_instance_valid(sahip):
			queue_free()
			return
		var R := r
		if ic == null:
			global_position += v * dt
			yol_ += v.length() * dt
			for f in get_tree().get_nodes_in_group("fighters"):
				if not is_instance_valid(f) or f.is_dead() or not Combat.hostile(sahip, f):
					continue
				var h := Combat.body_height(f)
				var p: Vector3 = f.global_position + Vector3.UP * clampf(global_position.y - f.global_position.y, 0.0, maxf(h, 1.0))
				if p.distance_to(global_position) < r + 0.45 + h * 0.08:
					if h >= Combat.GIANT_H:
						_patla()
						return
					ic = f
					kal = 0.85 + 0.75 * g
					f.take_hit({"dmg": dmg * 0.25, "kind": "light", "knock": 0.0, "element": "suiton", "attacker": sahip, "kmod": true, "ninjutsu": true})
					Sfx.play("water", global_position, 1.2)
					break
			var ye := Game.ground_height(global_position.x, global_position.z)
			if ic == null and (yol_ > 8.0 + 7.0 * g or global_position.y < ye + r * 0.35):
				_patla()
				return
		else:
			if not is_instance_valid(ic) or ic.is_dead():
				_patla()
				return
			kal -= dt
			var h := maxf(1.2, Combat.body_height(ic))
			R = lerpf(r, h * 0.62 + 0.15, minf(1.0, (t * 0.0 + (0.85 + 0.75 * g - kal)) * 5.0))
			var yu := minf(1.0, (0.85 + 0.75 * g - kal) * 2.0) * 0.8
			ic.move_and_collide(Vector3.UP * maxf(0.0, Game.ground_height(ic.global_position.x, ic.global_position.z) + yu - ic.global_position.y))
			if ic is CharacterBody3D:
				ic.velocity = Vector3.ZERO
			ic.apply_status("bind", 0.25)
			global_position = global_position.lerp(ic.global_position + Vector3.UP * h * 0.5, minf(1.0, dt * 16.0))
			if kal <= 0.0:
				_patla()
				return
		var q := 0.045 * sin(t * 9.0) + (0.06 * sin(t * 46.0) if ic != null and kal < 0.3 else 0.0)
		mi.scale = Vector3(1.0 + q, 1.0 - q, 1.0 + q * 0.6) * R
	func _patla() -> void:
		var at := global_position
		var R := 1.5 + 0.8 * g
		var L: Array = Combat.hit_sphere(sahip, at, R, {"dmg": dmg * 0.75, "knock": 5.0 + 4.0 * g, "launch": 3.0, "kind": "heavy", "element": "suiton", "acid": true, "kmod": true, "ninjutsu": true, "hitstop": 0.05})
		if asitli:
			KM.durum(L, "armor_break", 4.0 + 3.0 * g)
		Sfx.play("pop", at, 0.55)
		Sfx.play("water", at, 0.8)
		var am := KM.boya("shabon_asit")
		am.set_shader_parameter("damla", true)
		KM.sac(sahip, at, KM.damla_orgu(0.05), am, int(70 + 70 * g), 1.0, Vector2(2.0, 7.0), 180.0, Vector3(0, -12.0, 0), Vector2(0.5, 1.7))
		var y := Game.ground_height(at.x, at.z)
		if asitli and at.y - y < 3.5:
			Asit.new().koy(sahip, Vector3(at.x, y, at.z), R, dmg * 0.08, 16.0 + 12.0 * g)
		queue_free()


## Asit gölü: basanın zırhını eritir; su / yağmur seyreltir, ateş kurutur
class Asit extends Yer:
	var mat: ShaderMaterial
	func _kur() -> void:
		mat = KM.boya("shabon_asit")
		teker(r * 1.15, mat, 0.03)
	func _tuketim() -> float: return 4.0 if yagmur() else 1.0
	func _her(_dt: float) -> void:
		mat.set_shader_parameter("u", minf(1.0, t * 3.0))
		mat.set_shader_parameter("sey", clampf(omur / (ilk * 0.4), 0.0, 1.0))
	func _dokun(f) -> void:
		if f != sahip:
			yak(f, "suiton", {"acid": true})
			f.apply_status("armor_break", 1.5)
	func _el(e: String, _h: float, _i: Dictionary) -> void:
		if e in ["suiton", "katon", "youton", "hyoton"]:
			omur -= 9.0
