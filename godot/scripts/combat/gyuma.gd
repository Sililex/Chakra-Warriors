extends "res://scripts/combat/kuyruk_mod.gd"
const KM := preload("res://scripts/combat/kuyruk_mod.gd")
## Gyūma (öküz iblis): sekiz kuyruklu (Gyūki) modun özgün görünüşü ve ahtapot kolu vuruşu. Çizgili kas örtüsü, dört boynuz, vantuzlu sekiz kol.

func _yap() -> void:
	KOMBO = [["kamci", 2], ["sap", 3], ["kamci", 3], ["cekic", 4], ["supur", 8]]
	iz_renk = Color(1.0, 0.34, 0.44)
	ZAYIF = ["burn", "Kollar yandı!"]
	var dr := _ortu(8, Vector3(0.070, 0.024, 0.042), Vector3(1.0, 0.22, 0.30), 0.55, Color(1.0, 0.30, 0.38), Color(0.62, 0.05, 0.14), Color(1.0, 0.90, 0.95), 0.24)
	parca(80)
	_kuyruklar([["hachibi_kol", parca(80, true)], ["hachibi_vantuz", parca(82, true)]])
	_basa("hachibi_boynuz", parca(81))
	_yuzeye(dr)


static func _parca_is(Y, yer: Dictionary) -> Array:   # yüzeyde yürüyen kalın kas lifleri
	var D := yeni()
	var r: RandomNumberGenerator = Y.r
	var ek := func(b: Array, kac: int, ara: float, yon: Callable, uz: float, gen: float) -> void:
		for i in Y.sec(kac, ara, func(i): return Y.bolge[i] in b):
			serit(D, Y, i, yon.call(Y.V[i]), uz * r.randf_range(0.7, 1.2), gen * r.randf_range(0.8, 1.2), r.randf_range(0.6, 1.0), 0)
	ek.call([1], 130, 0.024, func(p): return Vector3(signf(p.x) * 0.55, 0.9, -0.1), 0.22, 0.0100)
	ek.call([2], 80, 0.026, func(p): return Vector3(signf(p.x) * 0.15, -1, 0), 0.20, 0.0100)
	for u in uzuvlar(yer):
		var y: float = u[0]
		for q in [[3, u[2], 42, 0.0100], [4, u[4], 42, 0.0088]]:
			for i in Y.sec(q[2], 0.021, func(i): return Y.bolge[i] == q[0] and Y.V[i].x * y > 0.0):
				serit(D, Y, i, q[1], 0.16 * r.randf_range(0.7, 1.2), q[3], r.randf_range(0.6, 1.0), 0)
	ek.call([5, 6], 110, 0.024, func(_p): return Vector3(0, -1, 0), 0.20, 0.0098)
	return [[D, "80"]]


func _duz_iz(at: Vector3, fin: bool) -> void:
	var dm := boya("gyuma_murekkep")
	dm.set_shader_parameter("damla", true)
	sac(who, at, damla_orgu(0.034), dm, 44 if fin else 13, 0.7, Vector2(1.0, 5.5 if fin else 3.4), 100.0, Vector3(0, -11.0, 0), Vector2(0.5, 1.5))


# ------------------------------------------------------------------ vuruş: sekiz kol yakalar, kaldırır, yere çalar
const KALDIR := 0.34
const CAL := 0.72
var tutulan: Array = []
var _cal := false

func ger() -> bool:
	T_VUR = 0.20
	T_TUT = 1.15
	return _gerdir([C.t(0.0, 0.35, 0, 4, C.R_GUARD, C.L_GUARD, F.FIGHT), C.t(0.30, 0.80, 0, 18, C.R_SPREAD, C.L_SPREAD, F.LOW), C.t(GER_MAX, 0.95, 0, 26, C.R_SPREAD, C.L_SPREAD, F.LOW),
		C.t(60.0, 0.95, 0, 26, C.R_SPREAD, C.L_SPREAD, F.LOW)], "th_ink", 0.8)


func vur(dmg: float) -> void:
	_cal = false
	tutulan = []
	if _savur(dmg, [C.t(0.0, 0.95, 0, 26, C.R_SPREAD, C.L_SPREAD, F.LOW), C.t(0.20, 0.60, 0, 24, C.R_REACH, C.L_REACH, F.STEPIN), C.t(0.20 + KALDIR, 0.15, 0, -22, C.R_SKY, C.L_SKY, F.FIGHT),
			C.t(0.20 + CAL - 0.12, 0.10, 0, -28, C.R_HIGH, C.L_HIGH, F.FIGHT), C.t(0.20 + CAL, 1.10, 0, 46, C.R_GROUND, C.L_GROUND, F.LOW), C.t(0.20 + CAL + 0.35, 1.05, 0, 42, C.R_GROUND, C.L_GROUND, F.LOW),
			C.t(1.7, 0.35, 0, 4, C.R_GUARD, C.L_GUARD, F.FIGHT)], 1.7):
		kurban = rakip(3.5 + 2.5 * guc)
		Sfx.play("whoosh", who.global_position, 0.7)


func _hedefler() -> Array:   # bu an uzanılan yerler (dünya)
	var R: Array = []
	if evre == 2:
		R.append(kurban.global_position + Vector3.UP * 0.95 if kurban != null and is_instance_valid(kurban) else one(2.6) + Vector3.UP * 0.9)
	else:
		for f in tutulan:
			if is_instance_valid(f):
				R.append(f.global_position + Vector3.UP * 0.95)
		if R.is_empty():
			var u := smoothstep(0.0, KALDIR, et) * (1.0 - smoothstep(CAL - 0.10, CAL, et))
			R.append(one(2.4) + Vector3.UP * (0.25 + 2.7 * u) - ileri() * 1.4 * u)
	return R


func _kare(dt: float) -> void:
	if evre == 1:
		gerili(1.20, 1.05, 0.0)
		return
	if not evre in [2, 3]:
		tutulan = []
		return
	oran4 = 24.0
	if evre == 3 and not _cal:
		for f in tutulan.duplicate():
			if not is_instance_valid(f) or f.is_dead() or who.is_dead():
				tutulan.erase(f)
				continue
			var i := tutulan.find(f)
			var yan := ileri().cross(Vector3.UP) * (i - (tutulan.size() - 1) / 2.0) * 0.9
			var yer_ := one(2.3) + yan
			var h := yer_ + Vector3.UP * 2.7 - ileri() * 1.2
			if et > CAL - 0.12:
				h = yer_ + Vector3.UP * 0.05
			var v: Vector3 = (h - f.global_position) * minf(1.0, dt * (9.0 if et < CAL - 0.12 else 26.0))
			f.move_and_collide(v)
			f.velocity = Vector3.ZERO
			f.apply_status("bind", 0.25)
		if et >= CAL:
			_cal = true
			_yere_cal()
	var H := _hedefler()
	for k in NT:
		var c: Vector3 = tablo(H[k % H.size()])
		var a := k * TAU / 8.0 + 0.4
		var K := kol(k, c, maxf(1.0, c.y * 0.85 + 0.5), 0.75)
		for j in 4:   # uçlar avın çevresine dolanır
			var q := a + j * 0.9
			K[8 + j] = c + Vector3(cos(q) * 0.34, (k % 4 - 1.5) * 0.16, sin(q) * 0.34)
		hedef4.append(K)


func _carp() -> void:
	var at: Vector3 = _hedefler()[0]
	var L := vurus(at, 1.2 + 0.6 * guc, {"dmg": hasar * 0.25, "knock": 0.0, "launch": 0.0, "kind": "light"})
	var enc := 1 + int(guc * 3.01)
	for f in L:
		if tutulan.size() < enc and tutulur(f) and f is CharacterBody3D:
			tutulan.append(f)
	Sfx.play("hit_heavy", at, 1.2, 0.7)


func _yere_cal() -> void:
	var at := one(2.3)
	var r := 1.7 + 0.8 * guc
	vurus(at + Vector3.UP * 0.6, r, {"dmg": hasar * 0.85, "knock": 5.0 + 4.0 * guc, "launch": 5.0, "hitstop": 0.11})
	tutulan = []
	Sfx.play("boom", at, 0.7)
	Sfx.play("th_ink", at, 0.7)
	sars(0.5 + 0.35 * guc)
	var dm := boya("gyuma_murekkep")
	dm.set_shader_parameter("damla", true)
	sac(who, at + Vector3.UP * 0.15, damla_orgu(0.055), dm, int(80 + 70 * guc), 1.0, Vector2(2.5, 8.0), 72.0, Vector3(0, -13.0, 0), Vector2(0.5, 1.8))
	if catlak < 0.5:
		Murekkep.new().koy(who, at, r * 1.15, hasar * 0.03, 26.0 + 16.0 * guc)


## Mürekkep gölü: basanı ağırlaştırır, düşen gözünden olur; su / yağmur seyreltir
class Murekkep extends Yer:
	var mat: ShaderMaterial
	func _kur() -> void:
		mat = KM.boya("gyuma_murekkep")
		teker(r * 1.2, mat, 0.028, 64, 10)
	func _tuketim() -> float: return 4.0 if yagmur() else 1.0
	func _her(_dt: float) -> void:
		mat.set_shader_parameter("u", minf(1.0, t * 4.0))
		mat.set_shader_parameter("sey", clampf(omur / (ilk * 0.4), 0.0, 1.0))
	func _dokun(f) -> void:
		if dost(f):
			return
		f.apply_status("slow", 1.2)
		if t < 1.2:
			KM.kor_et(f, 1.5)
	func _el(e: String, _h: float, _i: Dictionary) -> void:
		if e in ["suiton", "hyoton"]:
			omur -= 12.0
