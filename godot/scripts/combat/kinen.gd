extends "res://scripts/combat/kuyruk_mod.gd"
const KM := preload("res://scripts/combat/kuyruk_mod.gd")
## Kin'en (altın alev): dokuz kuyruklu (Kurama) modun özgün görünüşü ve dokuz el vuruşu. Altın alev örtü, kara mühürler, dokuz alev kuyruk.

func alev_boya(kuy: bool) -> ShaderMaterial:
	var s := boya("kmod_alev")
	s.set_shader_parameter("kuy", kuy)
	if kuy:
		kmat.append(s)
	else:
		pmat["alev"] = s
	return s


func _yap() -> void:
	KOMBO = [["kamci", 1], ["kamci", 2], ["sap", 2], ["yukari", 3], ["kamci", 3], ["sap", 4], ["supur", 9], ["sap", 9]]
	iz_renk = Color(1.0, 0.66, 0.16)
	ZAYIF = ["sealed", "Mühür alevi kıstı!"]
	_isik_guc = 0.9
	var dr := _ortu(9, Vector3(0.90, 0.33, 0.012), Vector3(1.0, 0.62, 0.10), 1.3, Color(1.0, 0.66, 0.18), Color(1.0, 0.34, 0.03), Color(1.0, 0.30, 0.08), 0.42)
	parca(91)
	alev_boya(false)
	_kuyruklar([["kyubi_kuyruk", alev_boya(true)]])
	_basa("kyubi_kulak", pmat["alev"], 0.05)
	var CL = LazyFx.g("CloakLook")
	var h: Vector3 = CL._rest(m, "Hips").origin
	CL._skin_on(m, st["nodes"], _etek(h + Vector3(0, 0.05, dip.z)), pmat["alev"])
	_yuzeye(dr)


## Alev kaftanın eteği: örgü kalça yerine taşınır (kemiklere CloakLook derilemesi bağlar)
static var _etek_on := {}
static func _etek(o: Vector3) -> ArrayMesh:
	var k := str(o.snapped(Vector3.ONE * 0.01))
	if not _etek_on.has(k):
		var a: Array = orgu("kyubi_etek").surface_get_arrays(0)
		var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
		for i in v.size():
			v[i] += o
		a[Mesh.ARRAY_VERTEX] = v
		var am := ArrayMesh.new()
		am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
		_etek_on[k] = am
	return _etek_on[k]


static func _parca_is(Y, yer: Dictionary) -> Array:
	var D := yeni()
	var S := yeni()
	var r: RandomNumberGenerator = Y.r
	var ny: float = yer["Neck"].y
	var ek := func(kac: int, ara: float, sart: Callable, uz: float, gen: float, kalk: float, kiv: Vector3) -> void:
		for i in Y.sec(kac, ara, sart):
			var n: Vector3 = Y.N[i]
			var d := Vector3(0, 1, -0.25)
			d = (d - n * d.dot(n)).normalized() + n * kalk * r.randf_range(0.6, 1.3) + Vector3(r.randfn(0, 0.12), 0, r.randfn(0, 0.12))
			tutam(D, Y, i, d, kiv, uz * r.randf_range(0.6, 1.3), gen * r.randf_range(0.75, 1.3), 1.0, r.randf(), 6, 5, 0.4)
	ek.call(46, 0.03, func(i): return Y.bolge[i] == 1 and Y.V[i].y > ny - 0.10 and absf(Y.V[i].x) > 0.06, 0.20, 0.024, 0.55, Vector3(0, 0.40, -0.10))
	ek.call(60, 0.03, func(i): return Y.bolge[i] == 4, 0.12, 0.016, 0.35, Vector3(0, 0.25, -0.12))
	ek.call(60, 0.03, func(i): return Y.bolge[i] == 5, 0.13, 0.018, 0.30, Vector3(0, 0.22, -0.12))
	ek.call(50, 0.04, func(i): return Y.bolge[i] in [1, 2] and Y.N[i].z < -0.2, 0.15, 0.020, 0.45, Vector3(0, 0.35, -0.15))
	for u in uzuvlar(yer):   # kol ve baldırda kara mühür halkaları
		for q in [[u[3], u[4], 0.15], [u[3], u[4], 0.28], [u[3], u[4], 0.86], [u[5], u[6], 0.12], [u[5], u[6], 0.24], [u[5], u[6], 0.88]]:
			var x: Vector3 = (q[1] as Vector3).normalized()
			var e := x.cross(Vector3(0.1, 0.2, 1)).normalized()
			var f := x.cross(e)
			var o: Vector3 = q[0] + q[1] * q[2]
			var G: Array = []
			var K: Array = []
			var B := PackedInt32Array()
			var son := 0.06
			for a in 33:
				var d := e * cos(a * TAU / 32.0) + f * sin(a * TAU / 32.0)
				var h: float = Y.isin(o, d, 0.13)
				son = lerpf(son, h, 0.6) if h > 0.0 else son
				var p := o + d * (son + 0.007)
				if absf(o.x) > 0.015 and p.x * o.x < 0.0:   # öteki bacağın yanına taşma
					p.x = 0.0
				var i: int = Y.yakin(p, o)
				if i < 0:
					i = B[B.size() - 1] if not B.is_empty() else 0
				G.append(PackedVector3Array([p - x * 0.0055, p + d * 0.002, p + x * 0.0055]))
				K.append(PackedColorArray([Color.WHITE, Color.WHITE, Color.WHITE]))
				B.append(i)
			izgara(S, Y, G, K, B, false)
	return [[D, "alev"], [S, "91"]]


func _duz_iz(at: Vector3, fin: bool) -> void:
	_patla(at, 1.15 if fin else 0.42, fin)


func _patla(at: Vector3, r: float, buyuk: bool) -> void:
	if bary != "":
		Yarik.koy(who, at, ileri(), r, 5 if buyuk else 3)
	else:
		Patla.koy(who, at, r, buyuk)


# ------------------------------------------------------------------ vuruş: alev kuyruklar dokuz yumruk olur, sonuncusu patlar
const ARA_ := 0.105
var _n := 3
var _son_v := -1

func ger() -> bool:
	T_VUR = 0.16
	return _gerdir([C.t(0.0, 0.35, 0, 4, C.R_GUARD, C.L_GUARD, F.FIGHT), C.t(0.30, 0.65, 24, -6, C.R_COCK, C.L_GUARD, F.SHIFT), C.t(GER_MAX, 0.85, 40, -14, C.R_COCK, C.L_PUNCH, F.SHIFT),
		C.t(60.0, 0.85, 40, -14, C.R_COCK, C.L_PUNCH, F.SHIFT)], "fire", 0.8)


func vur(dmg: float) -> void:
	guc = clampf(et / GER_MAX, 0.0, 1.0)
	_n = 3 + int(guc * 6.01)
	T_TUT = _n * ARA_ + 0.42
	_son_v = -1
	var L := [C.t(0.0, 0.8, 36, -12, C.R_COCK, C.L_GUARD, F.SHIFT)]
	for i in _n - 1:   # kuyruklarla aynı vuruşta sağ - sol yumruk
		L.append(C.t(T_VUR + i * ARA_, 0.55, -26, 12, C.R_PUNCH, C.L_COCK, F.PIVOT) if i % 2 == 0 else C.t(T_VUR + i * ARA_, 0.55, 26, 12, C.R_COCK, C.L_PUNCH, F.PIVOT_L))
	var s := T_VUR + (_n - 1) * ARA_
	L.append(C.t(s + 0.06, 0.45, 40, -18, C.R_BACK, C.L_GUARD, F.SHIFT))
	L.append(C.t(s + 0.16, 0.70, -34, 24, C.R_PUNCH, C.L_BACK, F.STEPIN))
	L.append(C.t(s + 0.42, 0.68, -34, 22, C.R_PUNCH, C.L_BACK, F.STEPIN))
	L.append(C.t(s + 0.8, 0.35, 0, 4, C.R_GUARD, C.L_GUARD, F.FIGHT))
	if _savur(dmg, L, s + 0.8):
		kurban = rakip(3.6 + 2.0 * guc)
		Sfx.play("roar", who.global_position, 1.4, 0.5)


func _yer_v() -> Vector3:
	return kurban.global_position + Vector3.UP * minf(1.05, 0.55 * maxf(1.4, Combat.body_height(kurban))) if kurban != null and is_instance_valid(kurban) else one(2.6) + Vector3.UP


func _kare(_dt: float) -> void:
	if evre == 1:
		gerili(1.30, 1.05, 0.15)
		return
	if not evre in [2, 3]:
		return
	oran4 = 34.0
	gerili(1.30, 1.05, 0.0)
	oran4 = 34.0
	var h := tablo(_yer_v())
	var z := et if evre == 3 else et - T_VUR
	var son_t := (_n - 1) * ARA_ + 0.16
	for i in _n:
		var a := z - i * ARA_
		if i == _n - 1:
			a = z - son_t
		if a > -0.09 and a < 0.10 or (i == _n - 1 and a > -0.09):
			var k := (i * 4) % NT
			var q := Vector3(sin(i * 2.4) * 0.22, cos(i * 1.9) * 0.28, 0.0)
			hedef4[k] = kol(k, h + (q if i < _n - 1 else Vector3.ZERO), 1.0 + 0.25 * cos(i * 2.0), 0.95)
	if evre == 3:
		while _son_v < _n - 1 and z >= ((_son_v + 1) * ARA_ if _son_v + 1 < _n - 1 else son_t):
			_son_v += 1
			_yumruk(_son_v)


func _yumruk(i: int) -> void:
	var at := _yer_v()
	if i < _n - 1:
		vurus(at, 0.95, {"dmg": hasar * 0.65 / (_n - 1), "knock": 0.6, "launch": 0.4, "kind": "light", "hitstop": 0.02, "element": "katon"})
		_patla(at + Vector3(sin(i * 2.4) * 0.2, cos(i * 1.9) * 0.25, 0), 0.55, false)
		Sfx.play("hit_heavy", at, 1.15 + 0.04 * i, 0.6)
		sars(0.10)
		return
	var r := 1.5 + 1.1 * guc
	var L := vurus(at, r, {"dmg": hasar * 0.65, "knock": 11.0 + 9.0 * guc, "launch": 5.0 + 3.0 * guc, "hitstop": 0.10, "element": "katon"})
	durum(L, "burn", 2.0 + 2.0 * guc)
	_patla(at, r * 1.25, true)
	Sfx.play("boom", at, 0.8)
	Sfx.play("fire", at, 0.7)
	sars(0.5 + 0.35 * guc)
	var y := yere(at)
	if catlak < 0.5 and at.y - y.y < 2.5 and Game.water_level(y.x, y.z) < y.y + 0.02:
		Kor.new().koy(who, y, r * 1.1, hasar * 0.08, 16.0 + 14.0 * guc)


func _carp() -> void:
	pass


func _guc_yaz(k: float) -> void:   # oyuncuda dokuz kuyruklu mod kendi adıyla durur
	super._guc_yaz(k)
	var tab: Dictionary = Buffs.active if who == Game.player else (who.get("buffs") if who.get("buffs") is Dictionary else {})
	var kay = tab.get("barion" if bary != "" else "kyubi_chakura")
	if kay is Dictionary and kay.get("mods") is Dictionary:
		for x in ([["melee", 5.0], ["speed", 2.8], ["jutsu", 2.0]] if bary != "" else [["melee", 1.8], ["speed", 1.5], ["jutsu", 1.5]]):
			if kay["mods"].has(x[0]):
				kay["mods"][x[0]] = 1.0 + (x[1] - 1.0) * k


## Alev patlaması: merkezden fırlayan kıvrık diller (altın öz -> turuncu uç), diller ucundan erir
class Yarik extends Node3D:   # Baryon: hedefin üstünde açılan paralel / çapraz pençe yarıkları
	static var ag: ArrayMesh
	var t := 0.0
	var sure := 0.3
	var mat: ShaderMaterial
	static func koy(kim: Node3D, at: Vector3, yon: Vector3, r: float, n: int) -> void:
		if ag == null:
			var s := SurfaceTool.new()
			s.begin(Mesh.PRIMITIVE_TRIANGLES)
			for i in 25:
				for j in 5:
					var x := i / 24.0
					s.set_uv(Vector2(x, j / 4.0))
					s.add_vertex(Vector3((x - 0.5) * 2.0, (j / 4.0 - 0.5) * 0.34, -0.55 * pow((x - 0.5) * 2.0, 2.0)))
			for i in 24:
				for j in 4:
					var k := i * 5 + j
					for q in [k, k + 5, k + 1, k + 1, k + 5, k + 6]:
						s.add_index(q)
			ag = s.commit()
		var d := Yarik.new()
		kim.get_parent().add_child(d)
		d.mat = KM.boya("bary_yarik")
		d.sure = 0.42 if n > 3 else 0.24
		d.global_transform = Transform3D(Basis.looking_at(yon, Vector3.UP), at)
		var a0 := randf_range(-1.1, 1.1)
		for i in n:
			var mi: MeshInstance3D = KM.orgu_ekle(d, ag, d.mat, 1.0)
			var o := i - (n - 1) / 2.0
			var a := a0 + o * 0.10 if n <= 3 else i * PI / n + a0   # hafif vuruş: üç paralel pençe; bitiriş: çapraz yıldız
			mi.transform = Transform3D(Basis(Vector3.BACK, a).scaled(Vector3.ONE * r * (1.15 if n > 3 else 1.5)), Vector3(-sin(a0), cos(a0), 0) * o * 0.20 * float(n <= 3) + Vector3(0, 0, 0.25))
	func _process(dt: float) -> void:
		t += dt
		mat.set_shader_parameter("u", t / sure)
		if t >= sure:
			queue_free()


class Patla extends Node3D:
	static var ag := {}
	var t := 0.0
	var sure := 0.25
	var mat: ShaderMaterial
	var l: OmniLight3D
	static func koy(kim: Node3D, at: Vector3, r: float, buyuk: bool) -> void:
		var d := Patla.new()
		kim.get_parent().add_child(d)
		d.global_position = at
		d.rotation = Vector3(randf() * TAU, randf() * TAU, 0)
		d.scale = Vector3.ONE * r
		d.sure = 0.62 if buyuk else 0.24
		d.mat = KM.boya("kinen_alev")
		if not ag.has(buyuk):
			ag[buyuk] = _diller(150 if buyuk else 34)
		KM.orgu_ekle(d, ag[buyuk], d.mat, 2.0)
		if buyuk:
			d.l = OmniLight3D.new()
			d.l.light_color = Color(1.0, 0.62, 0.18)
			d.l.omni_range = 5.0
			d.add_child(d.l)
	static func _diller(n: int) -> ArrayMesh:
		var D := KM.yeni()
		var r := RandomNumberGenerator.new()
		r.seed = n
		for i in n:
			var z := 1.0 - 2.0 * (i + 0.5) / n
			var a := i * 2.39996
			var d := Vector3(cos(a) * sqrt(1.0 - z * z), z, sin(a) * sqrt(1.0 - z * z))
			var e := d.cross(Vector3(0.3, 0.8, 0.5)).normalized()
			var h := e.cross(d)
			var uz := r.randf_range(0.6, 1.15)
			var gen := r.randf_range(0.09, 0.17)
			var kv := (e * r.randfn(0, 0.3) + h * r.randfn(0, 0.3))
			var rs := r.randf()
			var G: Array = []
			var K: Array = []
			var B := PackedInt32Array()
			for j in 8:
				var q := j / 7.0
				var o := d * uz * q + kv * q * q
				var g := gen * sin(PI * clampf(0.12 + 0.88 * q, 0.0, 1.0)) * (1.0 - pow(q, 5.0)) + 0.001
				var p := PackedVector3Array()
				var c := PackedColorArray()
				for w in 5:
					var b := w * TAU / 5.0
					p.append(o + e * cos(b) * g + h * sin(b) * g * 0.55)
					c.append(Color(q, 1.0, rs))
				G.append(p)
				K.append(c)
				B.append(0)
			KM.izgara(D, null, G, K, B, true)
		return KM._orgu4(D)
	func _process(dt: float) -> void:
		t += dt
		mat.set_shader_parameter("u", t / sure)
		if l != null:
			l.light_energy = 7.0 * exp(-t * 5.0)
		if t >= sure:
			queue_free()


## Yerde kalan altın korlar: yakıt bitince söner; rüzgâr harlar, su söndürür
class Kor extends Yer:
	var mat: ShaderMaterial
	var harla := 0.0
	var l: OmniLight3D
	func _kur() -> void:
		mat = KM.boya("kinen_kor")
		teker(r, mat)
		l = isik(Color(1.0, 0.55, 0.12), r * 2.6)
	func _tuketim() -> float: return (5.0 if yagmur() else 1.0) * (2.2 if harla > 0.0 else 1.0)
	func _her(dt: float) -> void:
		harla = maxf(0.0, harla - dt)
		var k := clampf(omur / (ilk * 0.6), 0.0, 1.0)
		mat.set_shader_parameter("u", t)
		mat.set_shader_parameter("sey", k)
		mat.set_shader_parameter("harla", minf(1.0, harla))
		l.light_energy = (1.0 + harla * 0.4) * k * (1.0 + 0.12 * sin(t * 11.0))
	func _dokun(f) -> void:
		if f != sahip:
			yak(f, "katon")
			f.apply_status("burn", 1.5 + minf(1.5, harla))
	func _el(e: String, _h: float, _i: Dictionary) -> void:
		if e in ["suiton", "hyoton", "doton"]:
			omur = minf(omur, 0.4)
		elif e == "fuuton":
			harla = 4.0
