extends RefCounted
## Raiton kart 011 · Kiri Ikazuchi v2 (palet F): koyu sis sırtı görüş hizasına yükselir, iç lobları yavaşça kayar; sisteki rakiplerden birine
## gökten şimşek iner (vuruştan hemen önce yalnız en yakın lob içten parlar), kanal sisin içinde kısa bir boşluk açar, pus geri dolar.
## Oynanış eskisiyle birebir (raiton_g16.kiri_ikazuchi): meşguliyet 0.8, menzil 20, alan R 6 m, 4.5 sn, 0.3 sn'de bir: içindekiler
## hedefini kaybeder (0.5), çift adımda rastgele birine 0.45 hasar (knock 1, sersem 0.3, hitstop 0.04), aksi halde 3'te 1 adımda boş çıtırtı.
## Görsel: plan/blender/raiton/v2/kiri_ikazuchi.py → data/fx_kiri_ikazuchi.bin (sis0-2 opak bulut lobu, inis0-1 iniş kanalı, cak çıtırtı).
## Sis opak (yarı saydam katman yok), çözülme alfa kesmeyle. Atanın yerini ışıkla işaretlemez (ışık yalnız gerçek iniş noktasında).

const ID := "kiri_ikazuchi"
const RO := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const RY := preload("res://scripts/combat/fx/raiton_v2/r1120_yardim.gd")

const SU := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
static var _sis_mat: ShaderMaterial


static func _sis() -> ShaderMaterial:
	if _sis_mat == null:
		var sh := Shader.new()
		# yumuşak pus + yalnız vuruştan önce içten parlama
		sh.code = Game.sh(SU.SIS_SH.replace("instance uniform float evre = 0.0;", "instance uniform float evre = 0.0; instance uniform float parla = 0.0;") \
			.replace("	// boyanmış his", "	ALPHA = min(1.0, ALPHA * (1.0 + parla));\n	// boyanmış his") \
			.replace("	ALBEDO = mix(c, c2,", "	c += vec3(0.75, 0.85, 1.0) * 1.6 * parla * smoothstep(0.35, 0.60, f);\n	ALBEDO = mix(c, c2,"))
		_sis_mat = ShaderMaterial.new()
		_sis_mat.shader = sh
		var rk := [Color("1E2438"), Color("343E5C"), Color("5F6E94")]   # koyu mavi-gri fırtına pusu
		for k in 3:
			_sis_mat.set_shader_parameter("c%d" % k, rk[k])
		_sis_mat.set_shader_parameter("opak", 0.92)
	return _sis_mat


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := RO.yukle(ID)
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 20.0)
	var d: Vector3 = pj._face(c, tt)
	pj._yama_seal(c)
	var cw: WeakRef = weakref(c)
	var at: Vector3 = pj.gp(tt.global_position if tt else c.global_position + d * 7.0)
	const R := 6.0
	const DUR := 4.5
	var sis: Array = _sis_kur(v, at, R, DUR) if not v.is_empty() else []
	Sfx.play("thunder", at, 0.55, 0.35)   # uzak gümbürtü
	pj.every(DUR, 0.3, func(i, _k):
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var foes = pj.enemies_near(cc, at, R)
		for f in foes:
			if f.has_method("lose_target"):
				f.lose_target(0.5)
		if i % 2 == 0 and not foes.is_empty():   # sisin içinde birine yıldırım iner
			var e = foes[randi() % foes.size()]
			var p: Vector3 = e.global_position + Vector3.UP
			if not v.is_empty():
				_inis(v, sis, e, pj.gp(e.global_position))
			Sfx.play("thunder", p, 1.1)
			e.take_hit(pj.inf(cc, ID, 0.45, {"knock": 1.0, "kind": "heavy", "element": "raiton", "stun": 0.3, "hitstop": 0.04}))
		elif i % 3 == 1:
			var a := randf() * TAU
			if not v.is_empty():
				_cak(v, sis, at + Vector3(cos(a), 0.0, sin(a)) * randf_range(1.0, R * 0.8) + Vector3.UP * randf_range(0.5, 1.5)))


## Sis lobları: alana sarmal dağılım; durum dizisi [düğüm, mesh, açı, yarıçap, dönüş hızı, gecikme, itme, parlama]
static func _sis_kur(v: Dictionary, at: Vector3, R: float, DUR: float) -> Array:
	var uzak := RO.kamera_uzak(at)
	var n := 15 if uzak < 30.0 else (10 if uzak < 60.0 else 6)
	var kok := Node3D.new()
	RO.sahne().add_child(kok)
	kok.global_position = at
	var sis: Array = []
	var m := _sis()
	for i in n:
		var r := R * sqrt((i + 0.5) / n) * 0.92
		var a := i * 2.39996 + randf_range(-0.2, 0.2)
		var mi := RO.mi(v, "sis%d" % (i % 3), m)
		mi.rotation.y = randf() * TAU
		var s := randf_range(0.95, 1.3) * (1.1 if r > R * 0.6 else 0.9)
		mi.set_meta("s", s)
		mi.scale = Vector3(s, 0.02, s)
		kok.add_child(mi)
		# iç katmanlar dış halkadan farklı yöne, yavaşça
		var w := (0.09 if r < R * 0.55 else -0.05) * randf_range(0.7, 1.2)
		mi.visible = false                                                   # düğüm yalnız yer tutar; görünen sis aşağıdaki hacimli sürüdür
		sis.append([mi, a, r, w, r / R * 0.25, [0.0, Vector3.ZERO], [0.0], s])
	var sure := DUR + 0.6
	var KT := 5                                                              # her öbek: altta yayvan etek, üstte daralan tepe
	LazyFx.g("IburiV2").duman(LazyFx.g("PathJutsu").get_pinst(), n * KT, sure, func(i: int, el: float) -> Array:
		var e: Array = sis[int(float(i) / KT)]
		if not is_instance_valid(e[0]):
			return [at, Vector3.ONE * 0.01, Vector3.ZERO, 0.3, 1.0, 0.0]
		var k := i % KT
		var yuk := clampf((el - float(e[4]) - 0.05 * k) / 0.45, 0.0, 1.0)
		yuk = 1.0 - pow(1.0 - yuk, 3.0)
		var f := i * 2.39996
		var yy: float = [0.30, 0.55, 0.95, 1.45, 1.95][k]
		var yr: float = [0.95, 0.80, 0.55, 0.40, 0.22][k]
		var son := clampf((el - DUR) / 0.6, 0.0, 1.0)
		var p: Vector3 = (e[0] as Node3D).global_position + Vector3(cos(f), 0, sin(f)) * yr + Vector3.UP * (yy * yuk + 0.10 * sin(el * 0.8 + i))
		var s: float = float(e[7]) * ([0.92, 0.88, 0.80, 0.66, 0.46][k] as float) * (0.25 + 0.75 * yuk) * (1.0 + 0.25 * son)
		var pr: float = float((e[6] as Array)[0])                                          # vuruştan hemen önce yalnız bu öbek içten ağarır
		return [p, Vector3(s * 1.25, s * 0.72, s * 1.25), Vector3.ZERO, clampf(0.12 + 0.15 * k + pr * 0.75, 0.0, 1.0), smoothstep(0.1, 1.0, son), 0.0], [Color("1A2136"), Color("3A4768"), Color("8B9CC4")])
	var onceki := [0.0]
	RO.surec(kok, sure, func(x: float):
		var dt := clampf(x - float(onceki[0]), 0.0, 0.1)
		onceki[0] = x
		var son := clampf((x - DUR) / 0.6, 0.0, 1.0)
		for e in sis:
			var mi: MeshInstance3D = e[0]
			var it: Array = e[5]
			var pl: Array = e[6]
			var s: float = e[7]
			var aa: float = float(e[1]) + float(e[3]) * x
			var rr: float = float(e[2])
			var p := Vector3(cos(aa) * rr, 0.0, sin(aa) * rr)
			# boşluk: kanalın açtığı itme ağır ağır geri dolar
			it[0] = maxf(0.0, float(it[0]) - dt * 1.6)
			p += (it[1] as Vector3) * ease(float(it[0]), 0.6)
			mi.position = Vector3(p.x, -0.15 * son, p.z)
			var yuk := clampf((x - float(e[4])) / 0.35, 0.0, 1.0)
			yuk = yuk * yuk * (3.0 - 2.0 * yuk)
			mi.scale = Vector3(s, maxf(0.02, s * 1.2 * yuk * (1.0 - 0.3 * son)), s)
			pl[0] = maxf(0.0, float(pl[0]) - dt * 3.5)
			mi.set_instance_shader_parameter("parla", float(pl[0]))
			mi.set_instance_shader_parameter("sonum", son))
	return sis


static func _yakin_lob(sis: Array, p: Vector3) -> Array:
	var en: Array = []
	var bd := 1e9
	for e in sis:
		var mi: MeshInstance3D = e[0] if is_instance_valid(e[0]) else null
		if not is_instance_valid(mi):
			continue
		var dd := mi.global_position.distance_to(Vector3(p.x, mi.global_position.y, p.z))
		if dd < bd:
			bd = dd
			en = e
	return en


## Gerçek vuruş: en yakın lob içten parlar → 0.05 sn sonra kanal gökten iner; yakın loblar dışa itilir (boşluk), pus geri dolar
static func _inis(v: Dictionary, sis: Array, e: Node3D, yer: Vector3) -> void:
	var lob := _yakin_lob(sis, yer)
	if not lob.is_empty():
		(lob[6] as Array)[0] = 1.0
	var ew: WeakRef = weakref(e)
	(Engine.get_main_loop() as SceneTree).create_timer(0.05).timeout.connect(func():
		var mi := RO.mi(v, "inis%d" % randi_range(0, 1), RO.simsek("F", 1.8))
		RO.sahne().add_child(mi)
		RY.dik(mi, yer, 10.0, 10.0, randf() * TAU)
		RY.oynat(mi, 0.04, 0.09, 0.16, 0.09, 22.0)
		RY.flas(yer + Vector3.UP * 1.5, 6.0, 9.0, 0.15, Color(0.75, 0.82, 1.0))
		RY.kivil(yer + Vector3.UP * 0.1, 10, Vector3.UP, 75.0, Vector2(2.0, 6.0), ["DDEBFF", "8497BF"])
		for l in sis:
			var mm: MeshInstance3D = l[0] if is_instance_valid(l[0]) else null
			if not is_instance_valid(mm):
				continue
			var fark := mm.global_position - yer
			fark.y = 0.0
			var dd := fark.length()
			if dd < 2.8:
				var it: Array = l[5]
				it[0] = 1.0
				it[1] = (fark / maxf(dd, 0.1)) * (2.8 - dd) * 0.45
		var x = ew.get_ref()
		if x != null and is_instance_valid(x):   # gövdede kısa çıtırtı
			var cz := RO.mi(v, "cak", RO.simsek("F", 1.6))
			x.add_child(cz)
			cz.position = Vector3(0, 1.0, 0)
			cz.rotation = Vector3(randf_range(-0.5, 0.5), randf() * TAU, randf_range(-0.4, 0.4))
			cz.scale = Vector3.ONE * 0.7
			RY.oynat(cz, 0.0, 0.18, 0.15, 0.05, 26.0))


## Boş adım: sis içinde kısa çıtırtı, yakın lob hafifçe parlar (ışık yok)
static func _cak(v: Dictionary, sis: Array, p: Vector3) -> void:
	var lob := _yakin_lob(sis, p)
	if not lob.is_empty():
		(lob[6] as Array)[0] = maxf(float((lob[6] as Array)[0]), 0.55)
	var mi := RO.mi(v, "cak", RO.simsek("F", 1.5))
	RO.sahne().add_child(mi)
	mi.global_position = p
	mi.rotation = Vector3(randf_range(-0.3, 0.3), randf() * TAU, randf_range(-0.3, 0.3))
	RY.oynat(mi, 0.03, 0.12, 0.08, 0.06, 24.0)
	Sfx.play("zap", p, 1.3, 0.3)
