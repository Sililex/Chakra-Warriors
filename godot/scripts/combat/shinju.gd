extends "res://scripts/combat/kuyruk_mod.gd"
const KM := preload("res://scripts/combat/kuyruk_mod.gd")
## Shinju (tanrı ağacı): on kuyruklu (Jūbi) modun özgün görünüşü ve kök vuruşu. Bedene sarılan kökler, kök boynuzlar, alında kızıl göz, on Gudōdama.

var gudo: Array = []

func _yap() -> void:
	KOMBO = [["sap", 2], ["kamci", 3], ["supur", 10], ["sap", 4], ["yukari", 4], ["cekic", 10]]
	iz_renk = Color(0.66, 0.42, 1.0)
	ZAYIF = ["sealed", "Kökler kurudu!"]
	var dr := _ortu(10, Vector3(0.050, 0.042, 0.055), Vector3(0.62, 0.45, 1.0), 0.35, Color(0.66, 0.50, 1.0), Color(0.36, 0.12, 0.85), Color(0.82, 0.55, 1.0), 0.20)
	parca(100)
	_kuyruklar([["jubi_kuyruk", parca(100, true)]])
	_basa("jubi_boynuz", pmat["100"])
	_basa("jubi_alin", parca(101))
	_gudo_kur()
	_yuzeye(dr)


func _bary_ek() -> void:
	_gudo_kur()


func _gudo_kur() -> void:
	var gm := boya("shinju_gudo")
	for i in 10:
		var mi := MeshInstance3D.new()
		var s := SphereMesh.new()
		s.radius = 0.06
		s.height = 0.12
		s.radial_segments = 24
		s.rings = 12
		mi.mesh = s
		mi.material_override = gm
		mi.top_level = true
		add_child(mi)
		gudo.append(mi)


func _gudo_yer(i: int) -> Vector3:   # sırttaki halka (dünya)
	var a := i / 10.0 * TAU + PI / 10.0 + t * 0.35
	return m.global_transform * Vector3(sin(a) * 0.56, 1.30 + cos(a) * 0.56, 0.52 if bary == "" else 0.44)


func _kare(dt: float) -> void:
	if evre == 1:
		gerili(1.35, 1.10, 0.1)
	elif evre in [2, 3]:   # on kök toprağa dalar
		oran4 = 22.0
		for k in NT:
			var u := (k - 4.5) / 4.5
			hedef4.append(kol(k, Vector3(u * 0.95, -1.25, 0.75 - 0.35 * u * u), 1.15, 0.9))
	for i in 10:   # Gudōdama: boşta sırtta döner; yağmurda hedefin üstüne çıkar, sırayla iner
		var h := _gudo_yer(i)
		if _yag >= 0.0 and i < _yag_n:
			var z := _yag - 0.42 - 0.085 * i
			var a := i * TAU / _yag_n + _yag * 2.0
			var ust := _yag_at + Vector3(cos(a) * 0.95, 3.6, sin(a) * 0.95)
			if z < 0.0:
				h = ust
			elif z < 0.13:
				h = ust.lerp(_yag_at + Vector3(cos(a) * 0.35, 0.5, sin(a) * 0.35), z / 0.13)
				gudo[i].global_position = h
				continue
			elif not _vuran.has(i):
				_vuran[i] = true
				_kure_in(i, h if z < 0.13 else _yag_at + Vector3(cos(a) * 0.35, 0.5, sin(a) * 0.35))
				gudo[i].visible = false
			if _vuran.has(i):
				continue
		gudo[i].global_position = gudo[i].global_position.lerp(h, minf(1.0, dt * (12.0 if _yag >= 0.0 else 9.0)))
	if _yag >= 0.0:
		_yag += dt
		if _yag > 0.42 + 0.085 * _yag_n + 0.9:
			_yag = -1.0
			for x in gudo:
				if not x.visible:
					x.visible = true
					x.global_position = m.global_transform * Vector3(0, 1.3, 0.5)


static func _parca_is(Y, yer: Dictionary) -> Array:
	var D := yeni()
	var r: RandomNumberGenerator = Y.r
	var hy: float = yer["Hips"].y
	var ek := func(kac: int, ara: float, sart: Callable, yon: Callable, uz: float, gen: float) -> void:
		for i in Y.sec(kac, ara, sart):
			serit(D, Y, i, yon.call(Y.V[i]), uz * r.randf_range(0.7, 1.2), gen * r.randf_range(0.7, 1.25), 0.6, 1, 0.06, float(i % 7))
	ek.call(24, 0.055, func(i): return Y.bolge[i] in [1, 2] and Y.N[i].z < 0.0 and Y.V[i].y > hy, func(p): return Vector3(signf(p.x) * 0.45, 1, -0.1), 0.42, 0.0135)
	ek.call(16, 0.070, func(i): return Y.bolge[i] in [1, 2] and Y.N[i].z >= 0.0 and Y.V[i].y > hy, func(p): return Vector3(signf(p.x) * 0.55, 1, 0), 0.36, 0.0115)
	ek.call(20, 0.040, func(i): return Y.bolge[i] == 4, func(p): return Vector3(-signf(p.x), 0.4, -0.2), 0.24, 0.0095)
	ek.call(24, 0.045, func(i): return Y.bolge[i] == 5, func(p): return Vector3(signf(p.x) * 0.35, 1, -0.1), 0.30, 0.0110)
	return [[D, "100"]]


func _duz_iz(at: Vector3, fin: bool) -> void:
	Sil_.koy(who, at, 0.8 if fin else 0.26)


# ------------------------------------------------------------------ vuruş: kök kafesi chakrayı emer, Gudōdama yağar
var _yag := -1.0
var _yag_n := 4
var _yag_at := Vector3.ZERO
var _vuran := {}

func ger() -> bool:
	if _yag >= 0.0:   # küreler sırta dönmeden yenisi başlamaz
		return false
	T_VUR = 0.30
	T_TUT = 1.0
	return _gerdir([C.t(0.0, 0.35, 0, 4, C.R_GUARD, C.L_GUARD, F.FIGHT), C.t(0.30, 0.45, 0, -4, C.R_SEAL, C.L_SEAL, F.FIGHT), C.t(GER_MAX, 0.55, 0, -10, C.R_SEAL, C.L_SEAL, F.FIGHT),
		C.t(60.0, 0.55, 0, -10, C.R_SEAL, C.L_SEAL, F.FIGHT)], "th_growth", 0.7)


func vur(dmg: float) -> void:
	if _savur(dmg, [C.t(0.0, 0.55, 0, -10, C.R_SEAL, C.L_SEAL, F.FIGHT), C.t(0.14, 0.30, 0, -14, C.R_HIGH, C.L_SEAL, F.SHIFT), C.t(0.30, 1.30, -10, 48, C.R_GROUND, C.L_BACK, F.LOW),
			C.t(0.85, 1.28, -10, 46, C.R_GROUND, C.L_BACK, F.LOW), C.t(1.10, 0.40, 0, -6, C.R_SKY, C.L_LOW, F.FIGHT), C.t(1.60, 0.35, 0, 4, C.R_GUARD, C.L_GUARD, F.FIGHT)], 1.6):
		kurban = rakip(6.0 + 5.0 * guc)


func _carp() -> void:
	var at: Vector3 = yere(kurban.global_position) if kurban != null and is_instance_valid(kurban) else one(3.5 + 2.0 * guc)
	Sfx.play("earth", who.global_position, 0.7)
	sars(0.25)
	sonra(0.18, func():
		var L := vurus(at + Vector3.UP * 0.9, 1.1 + 0.4 * guc, {"dmg": hasar * 0.30, "knock": 0.0, "launch": 0.0, "kind": "light", "element": "mokuton", "melee": false})
		var k := Kok.new()
		k.cek = 1.0 + 1.1 * guc
		k.emen = L if catlak < 0.5 else []
		k.koy(who, at, 0.95 + 0.25 * guc, hasar, 90.0)
		for f in L:
			if tutulur(f):
				f.apply_status("bind", k.cek)
		Sfx.play("th_growth", at, 0.8)
		sars(0.3 + 0.2 * guc)
		_yag = 0.0
		_yag_n = 4 + int(6.01 * guc)
		_yag_at = at
		_vuran = {})


func _kure_in(_i: int, at: Vector3) -> void:
	vurus(at, 0.9, {"dmg": hasar * 0.95 / _yag_n, "knock": 1.0, "launch": 0.5, "kind": "light", "hitstop": 0.02, "melee": false, "gudo": true})
	Sil_.koy(who, at)
	Sfx.play("hit_heavy", at, 0.7, 0.6)
	sars(0.12)


## Gudōdama'nın değdiği yer: içe çöken mor-kara oyuk (bir an)
class Sil_ extends MeshInstance3D:
	var t := 0.0
	var k := 1.0
	static func koy(kim: Node3D, at: Vector3, boy := 1.0) -> void:
		var d := Sil_.new()
		d.k = boy
		var s := SphereMesh.new()
		s.radius = 1.0
		s.height = 2.0
		s.radial_segments = 32
		s.rings = 16
		d.mesh = s
		d.material_override = KM.boya("shinju_oyuk")
		d.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		kim.get_parent().add_child(d)
		d.global_position = at
		d.scale = Vector3.ONE * 0.1
	func _process(dt: float) -> void:
		t += dt
		scale = Vector3.ONE * k * (0.05 + 0.62 * (1.0 - exp(-t * 14.0)) * (1.0 - smoothstep(0.22, 0.42, t)))
		material_override.set_shader_parameter("sol", 1.0 - smoothstep(0.1, 0.42, t))
		if t > 0.42:
			queue_free()


## Kökler: hedefi saran kafes; sararken chakrasını sahibine taşır. Sonra gevşeyip yerde kalır, KIRILANA dek geçeni ağırlaştırır
class Kok extends Yer:
	static var ag: ArrayMesh
	var cek := 1.5
	var emen: Array = []
	var can := 40.0
	var mat: ShaderMaterial
	var mi: MeshInstance3D
	var kirik := -1.0
	func _kur() -> void:
		can = dmg * 1.2
		if ag == null:
			ag = _orgu()
		mat = KM.boya("shinju_kok")
		mi = KM.orgu_ekle(self, ag, mat, 1.0)
		mi.scale = Vector3(r, 1.0 + (r - 0.95) * 0.6, r)
		mi.rotation.y = randf() * TAU
		isik(Color(0.62, 0.40, 1.0), 3.5).light_energy = 0.6
	static func _orgu() -> ArrayMesh:
		var D := KM.yeni()
		var R := RandomNumberGenerator.new()
		R.seed = 10
		for i in 40:
			var kaf := i < 15   # 15 kafes kökü + 25 yerden çıkıp dalan kıvrım
			var a0 := i * TAU / 15.0 + R.randfn(0, 0.08) if kaf else R.randf() * TAU
			var ra := (0.62 + 0.16 * (i % 3)) if kaf else 0.0
			var yk := 1.75 + 0.45 * R.randf() if kaf else R.randf_range(0.18, 0.55)
			var uz := R.randf_range(0.7, 1.4)
			var gb := R.randf_range(0.045, 0.075) if kaf else R.randf_range(0.02, 0.036)
			var yn := 1.0 if i % 2 == 0 else -0.55
			var L := PackedVector3Array()
			for j in 22:
				var q := j / 21.0
				if kaf:
					var ro := ra * (1.0 - pow(q, 2.2) * 0.80)
					var bu := a0 + 1.35 * pow(q, 1.3) * yn
					L.append(Vector3(cos(bu) * ro, -0.1 + yk * sin(q * PI * 0.5), sin(bu) * ro))
				else:
					L.append(Vector3(cos(a0 + q * 0.5) * (0.5 + uz * q * 0.8), -0.05 + yk * sin(q * 2.6), sin(a0 + q * 0.5) * (0.5 + uz * q * 0.8)))
			var G: Array = []
			var K: Array = []
			var B := PackedInt32Array()
			for j in 22:
				var q := j / 21.0
				var T := (L[mini(j + 1, 21)] - L[maxi(j - 1, 0)]).normalized()
				var e := T.cross(Vector3(0.2, 0.3, 0.9)).normalized()
				var h := T.cross(e)
				var g := gb * (1.0 - 0.75 * q) * (1.0 + 0.2 * maxf(0.0, sin(q * 21.0 + i)))
				var p := PackedVector3Array()
				var c := PackedColorArray()
				for w in 8:
					var a := w * TAU / 8.0
					var y := sin(a * 3.0 + q * 6.0 + i)
					p.append(L[j] + (e * cos(a) + h * sin(a)) * g * (1.0 + 0.17 * y))
					c.append(Color(q, 1.0 if kaf else 0.0, y * 0.5 + 0.5, 1.0))
				G.append(p)
				K.append(c)
				B.append(0)
			KM.izgara(D, null, G, K, B, true)
		return KM._orgu4(D)
	func _yukseklik() -> float: return 1.0
	func _her(dt: float) -> void:
		var e_ := t > 0.25 and t < cek + 0.2
		mat.set_shader_parameter("u", clampf(t / 0.26, 0.0, 1.0))
		mat.set_shader_parameter("cek", lerpf(float(mat.get_shader_parameter("cek") if mat.get_shader_parameter("cek") != null else 0.0), float(e_ and not emen.is_empty()), minf(1.0, dt * 6.0)))
		mat.set_shader_parameter("gev", smoothstep(cek + 0.2, cek + 1.4, t))
		if kirik >= 0.0:
			kirik += dt * 1.6
			mat.set_shader_parameter("kirik", kirik)
			if kirik > 1.0:
				omur = 0.0
			return
		if not e_ or not is_instance_valid(sahip):
			return
		for f in emen:
			if is_instance_valid(f) and not f.is_dead() and f.get("chakra") != null and f.get("max_chakra") != null:
				var al := minf(float(f.get("chakra")), float(f.get("max_chakra")) * 0.10 * dt)
				f.set("chakra", float(f.get("chakra")) - al)
				sahip.set("chakra", minf(float(sahip.get("max_chakra")), float(sahip.get("chakra")) + al))
	func _dokun(f) -> void:
		if kirik < 0.0 and t > cek and not dost(f):
			f.apply_status("slow", 0.8)
	func _el(e: String, h: float, _i: Dictionary) -> void:
		can -= h * (2.0 if e in ["katon", "youton", "enton"] else 1.0)
		if can <= 0.0 and kirik < 0.0:
			kirik = 0.0
			Sfx.play("hit_heavy", global_position, 1.3, 0.6)
