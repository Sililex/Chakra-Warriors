extends "res://scripts/combat/kuyruk_mod.gd"
const KM := preload("res://scripts/combat/kuyruk_mod.gd")
## Rinpun (pul tozu): yedi kuyruklu (Chōmei) modun özgün görünüşü ve pul tozu fırtınası. Yanardöner böcek zırhı, altı kanat + bölmeli kuyruk.

var kanat: ShaderMaterial
var kanat_mi: MeshInstance3D
var cirp := 0.10
var supur := 0.0
var kfaz := 0.0

func _yap() -> void:
	KOMBO = [["sap", 1], ["kamci", 1], ["cekic", 1], ["kamci", 1], ["yukari", 1]]
	iz_renk = Color(0.55, 1.0, 0.50)
	ZAYIF = ["wet", "Kanatlar ıslandı!"]
	var dr := _ortu(7, Vector3(0.020, 0.050, 0.034), Vector3(0.25, 1.0, 0.62), 0.55, Color(0.45, 1.0, 0.55), Color(0.10, 0.75, 0.45), Color(1.0, 0.42, 0.20), 0.24)
	parca(70)
	_kuyruklar([["nanabi_kuyruk", parca(70, true)]])
	_basa("nanabi_boynuz", pmat["70"], 0.05)
	kanat = boya("kmod_kanat")
	var CL = LazyFx.g("CloakLook")
	var u: Vector3 = CL._rest(m, "UpperChest").origin
	var h: Vector3 = CL._rest(m, "Hips").origin
	var xf := Transform3D(Basis.IDENTITY, Vector3(h.x, u.y + 0.06, h.z + dip.z + 0.09))
	kanat_mi = _kemige("UpperChest", "nanabi_kanat", xf, kanat)
	kanat_mi.extra_cull_margin = 1.0
	_kemige("UpperChest", "nanabi_kin", xf, pmat["70"])
	pmat["kanat"] = kanat
	_yuzeye(dr)


static func _parca_is(Y, yer: Dictionary) -> Array:
	var D := yeni()
	var hy: float = yer["Hips"].y
	var ny: float = yer["Neck"].y
	for k in 6:
		plak(D, Y, Vector3(0, lerpf(ny - 0.11, hy, k / 5.0), -0.02), Vector3(0, 0.05, 1), Vector3(0, -1, 0), 0.046, 0.115 - 0.008 * k, 0.012, 0.25 + 0.15 * (k % 3), 0.8, 5.0)
	for k in 2:
		plak(D, Y, Vector3(0, hy + 0.12 - 0.09 * k, 0.02), Vector3(0, 0.1, -1), Vector3(0, -1, 0), 0.06, 0.12, 0.02, 0.5, 0.8)
	for u in uzuvlar(yer):
		var y: float = u[0]
		for q in [[0.60, 0.070, 0.074, 0.35], [0.30, 0.085, 0.088, 0.65], [0.0, 0.090, 0.092, 0.95]]:
			plak(D, Y, u[1] + u[2] * q[0], Vector3(y * 0.12, 1, 0), u[2], q[1], q[2], 0.040, q[3], 0.8, 3.2)
		for yo in [Vector3(0, 0.85, -0.5), Vector3(0, 0.3, 0.95)]:
			for k in 4:
				plak(D, Y, u[3] + u[4] * [0.86, 0.62, 0.38, 0.14][k], yo, u[4], 0.046, 0.050, 0.020, 0.3 + 0.2 * k, 0.7)
		for k in 4:   # kolda böcek bacağı dikenleri
			var p: Vector3 = u[3] + u[4] * (0.22 + 0.2 * k)
			var d := Vector3(0, 0.5, -1).normalized()
			var s: float = Y.isin(p, d, 0.14)
			var i: int = Y.yakin(p + d * maxf(0.0, s), p)
			if i >= 0:
				diken(D, Y, i, p + d * (s - 0.004), d + u[4].normalized() * 0.7, u[4].normalized() * 0.15, 0.075, 0.0085, 0.5)
		for yo in [Vector3(y * 0.25, 0, 1), Vector3(y, 0, -0.3), Vector3(0, 0, -1)]:
			for k in 4:
				plak(D, Y, u[5] + u[6] * [0.12, 0.38, 0.64, 0.90][k], yo, u[6], 0.062, 0.056, 0.018, 0.3 + 0.2 * k, 0.7)
	return [[D, "70"]]


func _duz_iz(at: Vector3, fin: bool) -> void:
	supur = 1.0   # kanatlar da vuruşla birlikte çarpar
	var p := toz_ps(120 if fin else 36, 0.9)
	p.one_shot = true
	p.explosiveness = 0.9
	p.direction = ileri()
	p.spread = 55.0
	p.initial_velocity_min = 1.0
	p.initial_velocity_max = 5.0
	p.damping_max = 4.0
	p.gravity = Vector3(0, -0.8, 0)
	who.get_parent().add_child(p)
	p.global_position = at
	p.emitting = true
	who.get_tree().create_timer(1.6).timeout.connect(p.queue_free)


# ------------------------------------------------------------------ vuruş: havalanır, kanat çırpar; pul tozu
var _y0 := 0.0
var _n := 1

func ger() -> bool:
	T_VUR = 0.16
	T_TUT = 0.75
	_y0 = who.global_position.y
	return _gerdir([C.t(0.0, 0.35, 0, 4, C.R_GUARD, C.L_GUARD, F.FIGHT), C.t(0.30, 0.0, 0, -8, C.R_SPREAD, C.L_SPREAD, F.HOP), C.t(GER_MAX, 0.0, 0, -20, C.R_BACK, C.L_BACK, F.HOP),
		C.t(60.0, 0.0, 0, -20, C.R_BACK, C.L_BACK, F.HOP)], "th_bugs", 1.1)


func vur(dmg: float) -> void:
	_n = 1 + int(guc * 2.01)
	T_TUT = 0.35 + 0.22 * _n
	var L := [C.t(0.0, 0.0, 0, -20, C.R_BACK, C.L_BACK, F.HOP)]
	for i in _n:   # her çırpışta kollar da savrulur
		var a := 0.16 + 0.22 * i
		L.append(C.t(a, 0.0, 0, 22, C.R_SWEEP_IN, C.L_REACH, F.HOP) if i % 2 == 0 else C.t(a, 0.0, 0, 24, C.R_REACH, C.L_REACH, F.HOP))
		L.append(C.t(a + 0.12, 0.0, 0, -8, C.R_SPREAD, C.L_SPREAD, F.HOP))
	L.append(C.t(0.16 + 0.22 * _n + 0.45, 0.35, 0, 4, C.R_GUARD, C.L_GUARD, F.FIGHT))
	if _savur(dmg, L, 0.16 + 0.22 * _n + 0.45):
		kurban = rakip(8.0 + 6.0 * guc)


func _kare(dt: float) -> void:
	if bary != "":   # altı ışık kanadı: gerilirken titreşerek kalkar, vuruşta birlikte öne çarpar
		if evre in [1, 2, 3]:
			var y2 := maxf(_y0, Game.ground_height(who.global_position.x, who.global_position.z)) + 0.35 + 1.0 * minf(1.0, guc * 1.6)
			who.velocity.y = clampf((y2 - who.global_position.y) * 7.0, -4.0, 4.0)
			var z := 0.0 if evre == 1 else 0.95 * absf(sin(PI * clampf((et + (T_VUR if evre == 3 else 0.0)) / 0.22, 0.0, float(_n))))
			oran4 = 16.0 if evre == 1 else 30.0
			for k in NT:
				var L := PackedVector3Array()
				for i in NP:
					var s := i / (NP - 1.0)
					var h: Vector3 = yol[k * NP + i] - yol[k * NP] * maxf(0.0, 1.0 - 2.5 * s)
					if k < 6:
						h.y += (0.16 * sin(t * 34.0 + k % 2) * float(evre == 1) + 0.25) * s
						h = h.lerp(Vector3(h.x * 0.45, h.y * 0.45 - 0.2, 1.25 * s), z)
					L.append(h)
				hedef4.append(L)
		return
	var c0 := 0.10
	var hz := 5.0
	var sp := 0.0
	if evre in [1, 2, 3]:
		c0 = 0.45 if evre == 1 else 0.75
		hz = 34.0
		sp = 0.0 if evre == 1 else 0.95 * absf(sin(PI * clampf((et + (T_VUR if evre == 3 else 0.0)) / 0.22, 0.0, float(_n)) ))
		var y := maxf(_y0, Game.ground_height(who.global_position.x, who.global_position.z)) + 0.35 + 1.0 * minf(1.0, guc * 1.6)
		who.velocity.y = clampf((y - who.global_position.y) * 7.0, -4.0, 4.0)
		hedef4.append(egri([Vector3.ZERO, Vector3(0.05, -0.05, -0.35), Vector3(0.12, -0.25, -0.75), Vector3(0.05, -0.65, -0.95), Vector3(-0.08, -0.95, -0.75), Vector3(-0.12, -0.95, -0.35)]))
	cirp = lerpf(cirp, c0, minf(1.0, dt * 8.0))
	kfaz += dt * hz
	supur = lerpf(supur, sp, minf(1.0, dt * 26.0))
	kanat.set_shader_parameter("cirp", cirp)
	kanat.set_shader_parameter("faz", kfaz)
	kanat.set_shader_parameter("supur", supur)


func _carp() -> void:
	for i in _n:
		sonra(0.22 * i + 0.001, _cirp.bind(i))


func _cirp(i: int) -> void:
	var at := who.global_position + Vector3.UP * 1.1 + ileri() * 0.8
	var yon := ileri()
	var uz := 7.0 + 5.0 * guc
	if kurban != null and is_instance_valid(kurban):
		var d: Vector3 = kurban.global_position + Vector3.UP * 0.9 - at
		uz = minf(uz + 2.0, d.length() + 0.6)
		yon = d.normalized()
	Hilal.koy(self, at, yon, uz, i == _n - 1, (0.35 if i % 2 == 0 else -0.35))
	Sfx.play("wind", at, 1.2 + 0.1 * i)
	Sfx.play("swing_heavy", at, 1.3, 0.6)


static func toz_ps(n: int, sn: float) -> CPUParticles3D:
	var p := CPUParticles3D.new()
	var q := QuadMesh.new()
	q.size = Vector2(0.07, 0.07)
	p.mesh = q
	p.material_override = boya("rinpun_toz")
	p.amount = n
	p.lifetime = sn
	p.local_coords = false
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	p.color_ramp = LazyFx.g("Hakujo").omur_renk()
	return p


## Kanat rüzgârı: altın kenarlı hilal, ardında pul tozu bırakır; son hilal dağılınca toz bulutu kalır
class Hilal extends Node3D:
	static var ag: ArrayMesh
	var k_who: Node3D
	var v := Vector3.ZERO
	var kalan := 8.0
	var dmg := 5.0
	var g := 0.0
	var son := false
	var t := 0.0
	var mat: ShaderMaterial
	var ps: CPUParticles3D
	var vurdu: Array = []
	var tozlu := true
	static func koy(k, at: Vector3, yon: Vector3, uz: float, son_: bool, yat: float) -> void:
		var d := Hilal.new()
		d.k_who = k.who
		d.v = yon * 21.0
		d.kalan = uz
		d.dmg = k.hasar * (0.62 if k._n == 1 else 0.95 / k._n)
		d.g = k.guc
		d.son = son_
		d.tozlu = k.catlak < 0.5
		k.who.get_parent().add_child(d)
		d.global_transform = Transform3D(Basis.looking_at(yon, Vector3.UP).rotated(yon, yat), at)
		if ag == null:
			var D := KM.yeni()
			var G: Array = []
			var K: Array = []
			for i in 41:
				var a := (i / 40.0 - 0.5) * 2.5
				var en := 0.30 * pow(cos(a / 2.5 * PI), 0.7) + 0.002
				var p := PackedVector3Array()
				var q := PackedColorArray()
				for w in 6:
					var rr := 1.0 - en * w / 5.0
					p.append(Vector3(sin(a) * rr, 0.0, 0.75 - cos(a) * rr))
					q.append(Color(w / 5.0, i / 40.0, 0))
				G.append(p)
				K.append(q)
			var B := PackedInt32Array()
			B.resize(41)
			KM.izgara(D, null, G, K, B, false)
			ag = KM._orgu4(D)
		d.mat = KM.boya("rinpun_hilal")
		var mi := KM.orgu_ekle(d, ag, d.mat, 1.0)
		mi.scale = Vector3.ONE * (0.9 + 0.7 * d.g)
		d.ps = LazyFx.g("Rinpun").toz_ps(90, 1.3)
		d.ps.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
		d.ps.emission_box_extents = Vector3(0.8, 0.12, 0.2)
		d.ps.initial_velocity_max = 0.9
		d.ps.spread = 180.0
		d.ps.gravity = Vector3(0, -0.35, 0)
		d.add_child(d.ps)
	func _physics_process(dt: float) -> void:
		t += dt
		if v == Vector3.ZERO:
			if t > 1.4:
				queue_free()
			return
		if not is_instance_valid(k_who):
			queue_free()
			return
		global_position += v * dt
		kalan -= v.length() * dt
		mat.set_shader_parameter("sol", clampf(kalan * 0.8, 0.0, 1.0))
		mat.set_shader_parameter("u", t)
		var L: Array = Combat.hit_sphere(k_who, global_position, 0.95 + 0.45 * g, {"dmg": dmg, "knock": 5.0 + 4.0 * g, "launch": 1.5, "kind": "heavy", "element": "fuuton", "dir": v.normalized(), "kmod": true, "ninjutsu": true, "hitstop": 0.03}, vurdu)
		vurdu.append_array(L)
		if tozlu:
			for f in L:
				KM.kor_et(f, 1.6 + 1.2 * g)
				f.apply_status("slow", 2.0)
		if kalan <= 0.0:
			v = Vector3.ZERO
			t = 0.0
			ps.emitting = false
			get_child(0).visible = false
			var y := Game.ground_height(global_position.x, global_position.z)
			if son and tozlu and global_position.y - y < 5.0:
				Toz.new().koy(k_who, Vector3(global_position.x, y, global_position.z), 2.2 + 1.3 * g, dmg, 9.0 + 6.0 * g)


## Pul tozu bulutu: içindekinin gözünü alır; ateş değerse PATLAR (sahibi dahil), rüzgâr ve su dağıtır
class Toz extends Yer:
	var p: CPUParticles3D
	func _kur() -> void:
		ara = 800
		p = LazyFx.g("Rinpun").toz_ps(420, 2.8)
		p.preprocess = 0.8
		p.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
		p.emission_sphere_radius = r * 0.85
		p.position.y = 1.1
		p.direction = Vector3.UP
		p.spread = 180.0
		p.gravity = Vector3(0, -0.10, 0)
		p.initial_velocity_max = 0.35
		add_child(p)
		isik(Color(0.55, 1.0, 0.55), r * 2.0).light_energy = 0.5
	func _yukseklik() -> float: return 2.8
	func _tuketim() -> float: return 5.0 if yagmur() else 1.0
	func _her(_dt: float) -> void:
		if omur < 2.6:
			p.emitting = false
	func _dokun(f) -> void:
		if not dost(f) and omur > 1.0:
			KM.kor_et(f, 1.0)
			f.apply_status("slow", 1.0)
	func _el(e: String, _h: float, _i: Dictionary) -> void:
		if omur < 1.0:
			return
		if e in ["katon", "youton", "enton", "bakuton"]:
			omur = 0.05
			var at := global_position + Vector3.UP * 1.1
			var kim: Node3D = sahip if is_instance_valid(sahip) else null
			Parla.koy(get_parent(), at, r)
			Sfx.play("boom", at, 0.9)
			for f in get_tree().get_nodes_in_group("fighters"):
				if is_instance_valid(f) and not f.is_dead() and f.global_position.distance_to(at) < r + 1.0:
					yak(f, "katon", {"dmg": dmg * 2.2, "kind": "heavy", "knock": 9.0, "launch": 5.0, "dir": ((f.global_position - at) * Vector3(1, 0, 1)).normalized(), "attacker": kim if kim != f else null})
					f.apply_status("burn", 3.0)
		elif e in ["fuuton", "suiton"]:
			omur = minf(omur, 0.8)
			p.emitting = false


## Tutuşan toz: bulutun her tanesi aynı anda parlar (içten dışa koşan yeşil-altın alev kabuğu değil, tane tane)
class Parla extends Node3D:
	var t := 0.0
	var l: OmniLight3D
	static func koy(ust: Node, at: Vector3, r: float) -> void:
		var d := Parla.new()
		ust.add_child(d)
		d.global_position = at
		var p: CPUParticles3D = LazyFx.g("Rinpun").toz_ps(700, 0.7)
		(p.mesh as QuadMesh).size = Vector2(0.30, 0.30)
		p.one_shot = true
		p.explosiveness = 0.75
		p.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
		p.emission_sphere_radius = r
		p.direction = Vector3.UP
		p.spread = 180.0
		p.initial_velocity_max = 5.0
		p.damping_max = 5.0
		p.gravity = Vector3(0, 2.0, 0)
		p.material_override.set_shader_parameter("ates", 1.0)
		d.add_child(p)
		d.l = OmniLight3D.new()
		d.l.light_color = Color(1.0, 0.72, 0.25)
		d.l.omni_range = r * 4.0
		d.add_child(d.l)
	func _process(dt: float) -> void:
		t += dt
		l.light_energy = 8.0 * exp(-t * 5.0)
		if t > 1.5:
			queue_free()
